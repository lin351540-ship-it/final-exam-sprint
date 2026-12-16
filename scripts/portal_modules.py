"""Guided reading and chapter-first memory controls for the course portal."""

JS = r"""
function appendHandoutTable(root,value) {
  if (!value) return;
  const {title='',headers,rows}=value;
  if (!Array.isArray(headers)||!headers.length||!Array.isArray(rows)||!rows.length) return;
  const wrap=node('div','','handout-table-wrap');
  wrap.tabIndex=0;
  wrap.setAttribute('role','region');
  wrap.setAttribute('aria-label',plain(readableSources(title||headers.join('、'))));
  const table=node('table','','handout-table'),head=node('thead'),heading=node('tr'),body=node('tbody');
  if (title) table.append(node('caption',title));
  for (const label of headers) {
    const cell=node('th',label);
    cell.scope='col';
    heading.append(cell);
  }
  head.append(heading);
  for (const values of rows) {
    if (!Array.isArray(values)||values.length!==headers.length) continue;
    const line=node('tr');
    for (const [index,value] of values.entries()) {
      const cell=node(index===0?'th':'td',String(value??''));
      if (index===0) cell.scope='row';
      line.append(cell);
    }
    body.append(line);
  }
  if (!body.children.length) return;
  table.append(head,body);
  wrap.append(table);
  root.append(wrap);
}
function appendFlow(root,steps) {
  if (!Array.isArray(steps)||!steps.length) return;
  const flow=node('ol','','flow');
  flow.setAttribute('aria-label','演化顺序');
  for (const [index,step] of steps.entries()) {
    const item=node('li');
    item.append(node('span',step,'flow-step'));
    if (index<steps.length-1) {
      const arrow=node('span','→','flow-arrow');
      arrow.setAttribute('aria-hidden','true');
      item.append(arrow);
    }
    flow.append(item);
  }
  root.append(flow);
}
function appendGridCards(root,group) {
  if (!group?.items?.length) return;
  const grid=node('div','','classification-grid');
  for (const item of group.items) {
    const card=node('div','','classification-card');
    if (item.title) card.append(node('h4',item.title));
    paragraph(card,item.desc);
    if (card.children.length) grid.append(card);
  }
  if (!grid.children.length) return;
  if (group.title) root.append(node('h4',group.title));
  root.append(grid);
}
function appendInlineChecks(root,checks) {
  root.append(node('h3','随堂自检'));
  for (const check of checks) {
    const detail=node('details','','inline-quiz');
    detail.append(node('summary',check.q));
    paragraph(detail,check.a,'inline-answer');
    if (check.source) detail.append(node('p',check.source,'handout-source'));
    root.append(detail);
  }
}
function plainList(value) {
  return (Array.isArray(value)?value:[value]).map(item=>typeof item==='object'&&item?
    item.point||item.text||item.title||'':item).filter(Boolean);
}
function hasRecall(item) {
  return Boolean(item.plain_logic||item.mnemonic||item.recite_skeleton?.length);
}
function fullRecall(item) {
  return item.full_analysis||item.model_answer||item.sample_answer||item.full_answer||item.a||'';
}
function recallTrace(item) {
  const trace=item.source_trace||{};
  return [
    ['设问出处',trace.prompt_origin],
    ['教材页码',trace.book_pages],
    ['口径差异与补充',trace.diff_note],
    ['参考来源',item.source]
  ].filter(([,value])=>value);
}
function recallLine(list,title,value) {
  const item=node('li','','memo-item');
  if (title) item.append(node('strong',title,'hl-red'),document.createTextNode('　'));
  const answer=node('span','','hl-answer-zone');
  appendRuns(answer,readableSources(value));
  item.append(answer);
  if (cloakMode) {
    item.tabIndex=0;
    item.onclick=()=>item.classList.toggle('revealed');
    item.onkeydown=event=>{
      if (event.key==='Enter'||event.key===' ') {event.preventDefault();item.click();}
    };
  }
  list.append(item);
}
function appendRecall(root,item,rubric) {
  if (!hasRecall(item)) return false;
  const card=node('div','','recall-card');
  if (item.plain_logic) {
    card.append(node('h4','一、大白话秒懂'));
    paragraph(card,item.plain_logic);
  }
  if (item.mnemonic||item.recite_skeleton?.length) {
    card.append(node('h4','二、极简背诵骨架'));
    paragraph(card,item.mnemonic,'recall-mnemonic');
    const list=node('ul','','memo-list');
    for (const part of item.recite_skeleton||[]) recallLine(list,part.title,part.one_line||'');
    if (list.children.length) card.append(list);
  }
  if (item.linked_small_questions?.length) {
    card.append(node('h4','顺手秒杀关联小题'));
    studyLines(card,plainList(item.linked_small_questions).join('\n'));
  }
  const detail=node('details','','recall-detail');
  detail.append(node('summary','展开原书完整解析、精确页码与口径差异'));
  for (const text of [...new Set([...plainList(item.model_answer),...plainList(fullRecall(item))])]) {
    paragraph(detail,text,'recall-analysis');
  }
  if (rubric) detail.append(rubric);
  else if (item.scoring_points?.length) {
    detail.append(node('h4','采分点'));
    studyLines(detail,plainList(item.scoring_points).join('\n'));
  }
  callout(detail,'易错提醒',plainList(item.common_traps||item.common_mistakes).join('\n'),'warn');
  for (const [label,value] of recallTrace(item)) detail.append(node('p',label+' · '+value,'handout-source'));
  if (detail.children.length>1) card.append(detail);
  root.append(card);
  return true;
}
const conflictHeaders=['位置 / 主题','课堂口径','教材正文','考场答题建议'];
function conflictRows() {
  const conflicts=[...(course.conflicts||[]),...course.chapters.flatMap(chapter=>chapter.conflicts||[])];
  const rows=conflicts.map(item=>[[item.location,item.topic].filter(Boolean).join(' · '),
    item.slide_view,item.book_view,item.exam_advice]).filter(values=>values.some(Boolean));
  return [...new Map(rows.map(values=>[JSON.stringify(values),values])).values()];
}
function appendSprintAid(root) {
  const audit=course.source_audit||{}, conflicts=conflictRows();
  function panel(id,title) {
    const section=node('section','','panel sprint-aid');
    section.id=id;
    section.append(node('h2',title));
    root.append(section);
    return section;
  }
  if (conflicts.length||audit.missing_definitions?.length||audit.cross_chapter_refs?.length) {
    const section=panel('sprint-conflicts','口径冲突与差异急救总表');
    appendHandoutTable(section,{headers:conflictHeaders,rows:conflicts});
    for (const [title,entries,fields] of [
      ['教材未单列的定义',audit.missing_definitions,['term','pages','note']],
      ['跨章页码',audit.cross_chapter_refs,['topic','main_chapter','scattered_pages','note']]
    ]) if (entries?.length) {
      section.append(node('h3',title));
      studyLines(section,entries.map(item=>fields.map(key=>item[key]).filter(Boolean).join(' · ')).join('\n'));
    }
  }
  if (course.one_sentence_list?.length) {
    const section=panel('sprint-sentences','简答必背一句'),list=node('ol','','sprint-sentences');
    if (cloakMode) section.classList.add('cloak-mode');
    for (const item of course.one_sentence_list) recallLine(list,item.topic,item.sentence);
    section.append(list);
  }
  const cross=course.cross_summary_structured;
  if (cross?.main_line||cross?.blocks?.length||course.cross_summary?.length) {
    const section=panel('sprint-cross','跨章串联总网');
    callout(section,'总主线',cross?.main_line,'key chapter-key');
    if (cross?.blocks?.length) for (const block of cross.blocks) {
      if (block.title) section.append(node('h3',block.title));
      paragraph(section,block.body);
      if (block.table) appendHandoutTable(section,block.table);
      studyLines(section,plainList(block.bullets).join('\n'));
      callout(section,'判读提示',block.hint,'hint');
    }
    else studyLines(section,plainList(course.cross_summary).join('\n'));
  }
  const priority=audit.sprint_priority?.length?audit.sprint_priority:course.sprint_priority;
  if (audit.excluded_scope?.length||priority?.length) {
    const section=panel('sprint-scope','考纲体检与不考范围');
    if (audit.excluded_scope?.length) appendHandoutTable(section,{headers:['范围','明确不考','仍需掌握的例外'],
      rows:audit.excluded_scope.map(item=>[item.topic,item.scope_note,item.exception])});
    if (priority?.length) {
      section.append(node('h3','抢分顺序'));
      const list=node('ol');
      for (const item of plainList(priority)) list.append(node('li',item));
      section.append(list);
    }
  }
}
function studyGuidance(prompts,heading,body,id,anchor='') {
  const questions=(prompts||[]).filter(Boolean);
  if(!questions.length&&!body) return null;
  const card=node('aside','','study-guidance');
  card.append(node('h4','名师导学思考题'));
  for(const prompt of questions.length?questions:['怎样用自己的话讲清「'+(heading||'本节要点')+'」？先说依据，再举一个例子。']) {
    const line=row(node('p',prompt),button('问 AI',()=>ask({id,excerpt:'导学思考题：'+prompt+
      '\n课堂资料：'+cleanText(body,1100),anchor,copy:true})));
    card.append(line);
  }
  return card;
}
function studyArtCard(id) {
  const art=course.pictures[id],card=node('figure','','study-art');
  card.dataset.asset=id;
  const img=node('img'),enlarge=button('',()=>openImage(id),{className:'study-art-zoom'});
  img.alt=plain(art.title||art.caption||'AI 助记示意图');
  img.src=art.src;img.loading='lazy';
  enlarge.setAttribute('aria-label','放大助记图：'+img.alt);
  enlarge.append(img);
  card.append(node('span','助记插画 · 点图放大','study-art-badge'),enlarge);
  if(art.title||art.caption) card.append(node('figcaption',art.title||art.caption));
  paragraph(card,art.memory_hook,'study-hook');
  return card;
}
const loadCoverage=new WeakMap();
function appendCoverage(root) {
  const sheets=course.coverage_appendix||[];
  if(!sheets.length) return;
  const box=node('details','','panel coverage-appendix');
  box.append(node('summary','核对源资料全文与原图'));
  const report=course.coverage_report;
  paragraph(box,'覆盖 '+report.covered_count+' / '+report.source_total+' 份 · '+report.direct_chapter_mapping_count+' 份已直接映射到学习内容。','muted');
  for(const sheet of sheets) {
    const item=node('details','','coverage-source');
    item.append(node('summary',sheet.title));
    function load() {
      if(!item.open||item.dataset.loaded) return;
      item.dataset.loaded='true';
      for(const [location,text] of sheet.text) {
        item.append(node('h4',location||'提取文本'));
        paragraph(item,text);
      }
      for(const id of sheet.images) {
        const illustration=figure(id);
        if(illustration) item.append(illustration);
      }
    }
    item.addEventListener('toggle',load);
    loadCoverage.set(item,load);
    box.append(item);
  }
  root.append(box);
}
function pinnedMode(entries,selected,label) {
  const group=row();
  group.classList.add('module-switch');
  group.setAttribute('role','group');
  group.setAttribute('aria-label',label);
  for(const [key,title,action] of entries) group.append(button(title,action,{id:key,pressed:key===selected}));
  return group;
}
function cramControls(mode) {
  return pinnedMode([
    ['memory-chapters','考前要点',()=>{selectPage('cram');by('memory-chapters')?.focus();}],
    ['memory-formats','按题型速记',()=>{selectPage('formats');by('memory-formats')?.focus();}]
  ],mode,'突击记忆视图');
}
function cramModule(root) {
  titleFor(root,labels.cram,'看题目回想，再逐条揭晓。');
  recallAssessment(root);
  root.append(row(button('按题型速记',()=>selectPage('formats')),
    button('冲刺闪卡',()=>selectPage('cards')),button('开始自测',()=>selectPage('quiz'))));
}
"""
