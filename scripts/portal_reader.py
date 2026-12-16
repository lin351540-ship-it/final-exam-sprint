"""Read, review, navigate, and export the course inside the browser."""

JS = r"""
const narrow=matchMedia('(max-width:768px)');
const labels={overview:'总览',study:'详细学习',cram:'考前要点',quiz:'考前自测模拟',cards:'冲刺闪卡',map:'思维导图',
  memory:'我的重点与错题本',tarot:'创意工坊',mfocus:'重点记背',formats:'按题型速记',export:'导出打印',guide:'使用说明',save:'保存与备份',essay:'压轴大题专区'};
const views={full:'详细学习',zero:'速成学习',concepts:'核心概念'};
let screen='overview', view='full', chapterId=course.chapters[0]?.id||'', drill=false, search='', cloakMode=false;
let navOpen=!narrow.matches, aiOpen=false, systemOpen=false,memoryOpen=false, chosenPoint='', openChapters=new Set();
let cardIndex=0, flipped=false, zoom=100, noticeTimer;
let quizUnit='', quizType='', quizStatus='', cardUnit='', cardType='', cardStatus='';
const quizNotes=new Map(), openQuizDetails=new Set();
const allQuizzes=orderNumberedDiagrams(course.chapters.flatMap(chapter=>chapter.quiz));
const readerScope=/严格区分|绝不编造|请(?:生成|输出)|口径审计/.test(course.scope||'')?
  '课堂范围、教材要点与资料出处见相应章节。':course.scope;
const readerMarkdown=course.scope&&readerScope!==course.scope?course.markdown.replace(course.scope,readerScope):course.markdown;
let filterUnit='', filterProvider='', chosenMemories=new Set(), mdText=readerMarkdown, mdName='';
let lastDrawerTrigger=null;
let keyboardActivation=false;
document.addEventListener('click',event=>{
  keyboardActivation=event.isTrusted&&event.detail===0;
  queueMicrotask(()=>{keyboardActivation=false;});
},true);
document.addEventListener('keydown',event=>{
  if (event.key==='Tab') document.activeElement?.classList.remove('quiet-focus');
},true);
function focusNavigation(target) {
  if (!target) return;
  target.classList.toggle('quiet-focus',!keyboardActivation);
  target.addEventListener('blur',()=>target.classList.remove('quiet-focus'),{once:true});
  target.focus({preventScroll:true});
}
const editorMarkdown=value=>value.replace(/\*\*([^*\n]+)\*\*/g,'__$1__').replace(/\*{2,}/g,'');
const current=()=>course.chapters.find(row=>row.id===chapterId);
const chapterTitle=id=>course.chapters.find(row=>row.id===id)?.title||'未归属章节';
const mastery=chapter=>state.chapters[chapter.id]?.value || chapter.status;
const isHigh=()=>state.preferences.high?.value===true;
const activeChapters=()=>course.chapters.filter(chapter=>!isHigh()||chapter.high);
function node(tag, value='', cls='') {
  const item=document.createElement(tag);
  if (value) {
    const text=readableSources(value);
    if (['P','LI','SPAN','DIV','TD','TH','STRONG'].includes(item.tagName)) appendRuns(item,text);
    else item.textContent=plain(text);
  }
  if (cls) item.className=cls;
  return item;
}
function button(label,fn,options={}) {
  const item=node('button',label,options.className||'');
  item.type='button';
  item.onclick=fn;
  if (options.id) item.id=options.id;
  if (options.disabled) item.disabled=true;
  if (options.pressed!==undefined) item.setAttribute('aria-pressed',String(options.pressed));
  return item;
}
function row(...children) {
  const item=node('div','','row');
  item.append(...children);
  return item;
}
function appendStudyInline(parent, text, {mask=false}={}) {
  const clean=readableSources(text);
  const pattern=/(\*\*[^*\n]{1,40}\*\*|「[^」\n]{1,48}」|“[^”\n]{1,48}”|——[^；;。\n]{1,18}|(?:单位常考|常考|必考|易错|贫化|最容易|关键|唯一|核心考点|不能|绝不)|(?:\d+(?:\.\d+)?\s*)?(?:mg\/t|g\/t|ct\/t|g\/m³|kg\/m³|mol\/L|MPa|GPa|kPa|℃|m³|%)|（[^（）\n]{1,36}）)/g;
  let last=0, redMarks=0;
  const pushPlain=part=>{
    if (!part) return;
    if (mask) parent.append(node('span',part,'hl-mask'));
    else appendRuns(parent,part);
  };
  for (const m of clean.matchAll(pattern)) {
    if (m.index>last) pushPlain(clean.slice(last,m.index));
    const tok=m[0];
    if (tok.startsWith('**') && tok.endsWith('**')) parent.append(node('strong',tok.slice(2,-2),redMarks++<3?'hl-red':'hl-unit'));
    else if (tok.startsWith('「') || tok.startsWith('“')) parent.append(node('span',tok,'hl-quote'));
    else if (tok.startsWith('——') || /^(?:单位常考|常考|必考|易错|贫化|最容易|关键|唯一|核心考点|不能|绝不)$/.test(tok)) parent.append(node('span',tok,redMarks++<3?'hl-alert':''));
    else if (tok.startsWith('（')) parent.append(node('span',tok,'hl-note'));
    else parent.append(node('span',tok,'hl-unit'));
    last=m.index+tok.length;
  }
  if (last<clean.length) pushPlain(clean.slice(last));
}
function appendStudyLine(parent, line) {
  const clauses=readableSources(line).split(/([；;])/);
  for (let i=0; i<clauses.length; i++) {
    const part=clauses[i];
    if (!part) continue;
    if (part==='；' || part===';') { parent.append(node('span',part,'hl-sep')); continue; }
    const eq=part.trimStart().match(/^([^=＝：:\n]{1,16})([=＝])(.*)$/);
    const col=!eq && part.trimStart().match(/^([^=＝：:\n]{1,14})([：:])(.*)$/);
    if (eq && eq[3].trim()) {
      const ans=node('span','','hl-answer-zone');
      appendStudyInline(ans,eq[3].trim(),{mask:false});
      parent.append(node('strong',eq[1].trim(),'hl-term'),node('span',' = ','hl-eq'),ans);
    } else if (col && col[3].trim()) {
      const ans=node('span','','hl-answer-zone');
      appendStudyInline(ans,col[3].trim(),{mask:false});
      parent.append(node('strong',col[1].trim(),'hl-term'),node('span',col[2]+' ','hl-eq'),ans);
    } else {
      appendStudyInline(parent,part,{mask:false});
    }
  }
}
function studyLines(parent, value, cls='memo-list') {
  if (!value) return;
  const raw=readableSources(String(value)).split(/\r?\n/).map(s=>s.trim()).filter(Boolean);
  if (!raw.length) return;
  const list=node('ul','',cls);
  for (const line of raw) {
    const item=node('li','','memo-item');
    item.onclick=()=>{ if (cloakMode) item.classList.toggle('revealed'); };
    appendStudyLine(item,line.replace(/^(?:[-•·]|\d+[.、])\s+/,''));
    list.append(item);
  }
  parent.append(list);
}
function stateBadge(chapter) {
  const status=chapter.pending ? 'pending' : mastery(chapter);
  return node('span',chapter.pending?'书稿待补充':states[status],'state-badge '+status);
}
function cloakToggle() {
  return button(cloakMode?'👁️ 显示黑字答案':'🙈 遮黑背红',()=>{
    cloakMode=!cloakMode;
    render();
    by('cloak-toggle')?.focus();
  },{id:'cloak-toggle',pressed:cloakMode});
}
function paragraph(parent,value,cls='') {
  if (!value) return;
  parent.append(node('p',value,cls));
}
function options(id,label,entries,selected,fn) {
  const field=node('label',label,'filter'), menu=node('select');
  menu.id=id;
  for (const [value,name] of entries) {
    const choice=node('option',name);
    choice.value=value;
    menu.append(choice);
  }
  menu.value=selected;
  menu.onchange=()=>fn(menu.value);
  field.append(menu);
  return field;
}
function notice(text) {
  text=readableSources(text);
  by('notice').textContent=text;
  const status=by('ai-status');
  const inDrawer=aiOpen&&!(companion&&(aiMobile.matches||folded));
  by('notice').hidden=inDrawer;
  if (inDrawer) {status.textContent=text;status.hidden=false;}
  clearTimeout(noticeTimer);
  noticeTimer=setTimeout(()=>{by('notice').hidden=true;status.hidden=true;},3200);
}
function updateTheme(theme=state.preferences.theme?.value || 
    (new URLSearchParams(location.search).get('theme')==='dark' ? 'dark' : 'light')) {
  const effective=theme==='system'?(themeMedia.matches?'dark':'light'):theme;
  document.documentElement.dataset.theme=effective;
  by('theme').textContent=effective==='dark'?'日间':'暗夜';
  paintPreferences();
}
function showPanels() {
  by('sidebar').hidden=!navOpen;
  by('ai-drawer').hidden=!aiOpen;
  by('ai-open').hidden=aiOpen;
  const overlay=(narrow.matches&&navOpen)||(aiMobile.matches&&aiOpen);
  by('overlay').hidden=!overlay;
  by('work').inert=overlay;
  by('layout').classList.toggle('no-nav',!navOpen);
  by('layout').classList.toggle('ai-visible',aiOpen);
  by('nav-toggle').setAttribute('aria-expanded',String(navOpen));
  by('nav-toggle').setAttribute('aria-label',navOpen?'收起目录':'展开目录');
  by('nav-toggle').title=navOpen?'收起目录':'展开目录';
  by('ai-open').setAttribute('aria-expanded',String(aiOpen));
}
function closeDrawer() {
  aiOpen=false;
  closeCompanion();
  showPanels();
  const trigger=lastDrawerTrigger;
  focusNavigation(trigger?.isConnected && !trigger.hidden ? trigger : by('ai-open'));
}
function selectPage(name,{id,point='',focus=true}={}) {
  if (name==='teacher'||(name==='study'&&['teacher','cram'].includes(view))) {name='cram';view='full';id='';}
  if(name==='study') systemOpen=true;
  if (id) {
    chapterId=id;
    if (name==='study' && view==='zero') {
      const chapter=current();
      // Old point bookmarks may refer to a section omitted from the short track.
      if (chapter?.gallery || (point && !chapter?.crash?.skeleton.some(s=>'point-'+s.sourceSectionIdx===point)))
        view='full';
    }
    drill=true;
    systemOpen=true;
    openChapters.add(id);
  } else if (name==='study') drill=false;
  if (screen!=='study'||id||name!=='study'||!drill) search='';
  chosenPoint=point;
  screen=name;
  if (['cram','formats','cards'].includes(name)) memoryOpen=true;
  if (narrow.matches) navOpen=false;
  closeAnnotationBar();
  by('notice').hidden=true;
  if (by('timer-notice')) by('timer-notice').hidden=true;
  render();
  window.scrollTo(0,0);
  const target=chosenPoint?(by(chosenPoint)||by('crash-'+chosenPoint)):null;
  if (target) {
    const disclosure=target.closest('.topic-points');
    if (disclosure) disclosure.open=true;
    target.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
    target.classList.add('spotlight');
    setTimeout(()=>target.classList.remove('spotlight'),2000);
  }
  if (focus) rememberStudy();
  if (focus) focusNavigation(target||$('#content h1'));
}
function selectTopic(key) {
  if (['teacher','cram'].includes(key)) {selectPage('cram');return;}
  view=key;
  systemOpen=true;
  if (['teacher','cram','concepts'].includes(key)) memoryOpen=true;
  selectPage('study');
}
function titleFor(root,title,description='',glyph='') {
  const head=node('header','','head'), heading=node('h1',title);
  heading.tabIndex=-1;
  if (glyph) {heading.classList.add('heading-icon');heading.prepend(icon(glyph));}
  head.append(heading);
  paragraph(head,description,'muted');
  root.append(head);
  return head;
}
const iconPaths={
  overview:'M3 10l9-7 9 7v10H3z M9 20v-7h6v7',
  study:'M3 4h6a3 3 0 013 3v14a4 4 0 00-4-3H3z M21 4h-6a3 3 0 00-3 3v14a4 4 0 014-3h5z',
  quiz:'M4 3h16v18H4z M8 8h8 M8 12h8 M8 16h5',
  cards:'M3 7h14v12H3z M7 4h14v12 M7 11h6 M7 15h4',
  map:'M3 10h5v4H3z M16 3h5v5h-5z M16 16h5v5h-5z M8 12h4V5h4 M12 12v7h4',
  memory:'M4 4h16v16H4z M8 8h8 M8 12h8 M8 16h5',
  export:'M12 3v12m-4-4 4 4 4-4 M4 16v5h16v-5',
  save:'M5 3h12l3 3v15H4V3z M8 3v6h8V3 M8 21v-7h8v7',
  full:'M4 3h16v18H4z M8 8h8 M8 12h8 M8 16h5',
  zero:'M12 3v3 M5 6l2 2 M19 6l-2 2 M8 13a4 4 0 118 0l-2 3v2h-4v-2z M10 21h4',
  teacher:'M12 2l3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1z',
  cram:'M13 2L5 14h6l-1 8 9-12h-6z',
  concepts:'M3 6h18 M3 12h18 M3 18h18 M8 3v18',
  guide:'M4 5h16v14H4z M8 9h8 M8 13h8',
  zoom:'M16 16l5 5 M18 10a8 8 0 11-16 0 8 8 0 0116 0 M10 6v8 M6 10h8',
  mastered:'M5 12l5 5L20 7',review:'M12 7v6l3 2 M21 12a9 9 0 11-18 0 9 9 0 0118 0',
  unseen:'M21 12a9 9 0 11-18 0 9 9 0 0118 0'
};
function icon(key) {
  if (typeof window.__QIMO_ART_ICON__==='function') {
    const art=window.__QIMO_ART_ICON__(key);
    if (art) return art;
  }
  const glyph=svg('svg',{viewBox:'0 0 24 24',class:'glyph','aria-hidden':'true'});
  glyph.append(svg('path',{d:iconPaths[key]||iconPaths.study,fill:'none',stroke:'currentColor',
    'stroke-width':1.6,'stroke-linecap':'round','stroke-linejoin':'round'}));
  return glyph;
}
function topicButton(key,label) {
  const item=button(label,()=>selectTopic(key),{className:'topic-button topic-'+key});
  item.prepend(icon(key));
  return item;
}
function paintSidebar() {
  const nav=by('sidebar');
  nav.replaceChildren();
  const handle=button('',()=>{navOpen=false;showPanels();focusNavigation(by('nav-toggle'));},{className:'sheet-handle'});
  handle.setAttribute('aria-label','收起目录');
  nav.append(handle);
  const mainButton=name=>{
    const item=button(labels[name],()=>selectPage(name));
    item.prepend(icon(name));
    item.dataset.page=name;
    if (screen===name) item.setAttribute('aria-current','page');
    return item;
  };
  nav.append(mainButton('overview'));
  const system=node('details'), summary=node('summary',labels.study);
  summary.prepend(icon('study'));
  system.className='study-nav';
  system.open=systemOpen;
  system.ontoggle=()=>{ if (system.isConnected) systemOpen=system.open; };
  const topics=node('div','','topic-nav');
  const memoryTopics=node('div','','topic-nav');
  for (const key of Object.keys(views)) {
    const control=topicButton(key,views[key]);
    control.dataset.topic=key;
    if (key==='full') control.dataset.page='study';
    if (screen==='study' && !drill && view===key) control.setAttribute('aria-current','page');
    (['full','zero'].includes(key)?topics:memoryTopics).append(control);

  }
  system.append(summary,topics,node('p','章节目录','topic-chapters'));
  for (const chapter of activeChapters()) {
    const branch=node('details'), title=node('summary');
    branch.open=openChapters.has(chapter.id);
    branch.dataset.chapter=chapter.id;
    branch.ontoggle=()=>{
      if (!branch.isConnected) return;
      if (branch.open) openChapters.add(chapter.id); else openChapters.delete(chapter.id);
    };
    const value=mastery(chapter), dot=node('span','','dot '+value);
    dot.setAttribute('aria-hidden','true');
    title.title=plain(chapter.title)+' · '+states[value];
    title.className='chapter-direct';
    title.onclick=event=>{event.preventDefault();selectPage('study',{id:chapter.id});};
    if(screen==='study'&&drill&&chapter.id===chapterId&&!chosenPoint) title.setAttribute('aria-current','location');
    title.append(dot,node('span',plain(chapter.title),'chapter-nav-title'),node('span',states[value],'sr-only'));
    branch.append(title);
    chapter.full.forEach((point,i)=>{
      if (!point.heading) return;
      const item=button(point.heading,()=>selectPage('study',{id:chapter.id,point:'point-'+i}),{className:'nav-point'});
      if (screen==='study' && drill && chapter.id===chapterId && chosenPoint==='point-'+i)
        item.setAttribute('aria-current','location');
      branch.append(item);
    });
    system.append(branch);
  }
  const raid=node('details','','study-nav memory-nav'),raidTitle=node('summary','背诵与闪卡');
  raidTitle.prepend(icon('cram'));
  raid.open=memoryOpen;
  raid.ontoggle=()=>{if(raid.isConnected) memoryOpen=raid.open;};
  const chapterMemory=mainButton('formats');
  memoryTopics.prepend(chapterMemory);
  memoryTopics.append(mainButton('cards'));
  raid.append(raidTitle,memoryTopics);
  const quizEntry=mainButton('quiz');
  const mobileSettings=button('阅读与外观设置',()=>{
    navOpen=false;showPanels();by('settings-open').click();
  },{className:'mobile-settings'});
  mobileSettings.prepend(icon('guide'));
  nav.append(system,mainButton('cram'),raid,quizEntry,...(essayItems().length?[mainButton('essay')]:[]),node('p','学习工具','topic-chapters'),
    ...['tarot','map','memory','save','export','guide'].map(mainButton),mobileSettings);
}
function paintBreadcrumb() {
  const bar=by('breadcrumb');
  bar.replaceChildren();
  const crumb=element=>{element.classList.add('crumb');bar.append(element);};
  if(screen==='overview') crumb(node('span',labels.overview));
  else {
    crumb(button(labels.overview,()=>selectPage('overview')));
    if(screen==='study'&&drill) {
      crumb(button(views[view],()=>selectPage('study')));
      crumb(node('span',current()?.title||'章节'));
    } else crumb(node('span',screen==='study'?views[view]:labels[screen]));
  }
  bar.lastElementChild.setAttribute('aria-current','page');
}
function statsPanel() {
  const summary=node('section','','hero-progress');
  const chapters=course.chapters.filter(chapter=>!chapter.gallery);
  const mastered=chapters.filter(chapter=>mastery(chapter)==='mastered').length;
  const review=chapters.filter(chapter=>mastery(chapter)==='review').length;
  const quizDone=allQuizzes.filter(quizResult), quizRight=quizDone.filter(item=>quizResult(item)==='pass');
  const cardsKnown=course.cards.filter(card=>cardRating(card)==='known');
  const pct=(count,total)=>Math.round(count*100/(total||1));
  const metrics=[['章节吃透',mastered,chapters.length],['自测正确率',quizRight.length,quizDone.length],
                 ['闪卡掌握度',cardsKnown.length,course.cards.length]];
  const available=metrics.filter(([, ,total])=>total);
  const percent=Math.round(available.reduce((sum,[,count,total])=>sum+count*100/total,0)/(available.length||1));
  const progress=node('progress','','sr-only');
  progress.id='mastery';progress.max=chapters.length||1;progress.value=mastered;
  progress.setAttribute('aria-label','已吃透 '+mastered+' 章，待复盘 '+review+' 章');
  const meter=node('progress','','mastery-ring');
  meter.max=100;meter.value=percent;
  meter.setAttribute('aria-label','综合掌握度 '+percent+'%');
  const heading=node('div','','mastery-heading');
  heading.append(node('h2','综合掌握度'),node('strong',percent+'%','ring-value'));
  const breakdown=node('ul','','mastery-breakdown');
  for (const [name,count,total] of metrics) {
    const item=node('li');item.append(node('span',name),node('strong',total?pct(count,total)+'% · '+count+'/'+total:'暂无记录'));
    breakdown.append(item);
  }
  const legacy=node('span','','sr-only');
  for (const [key,count] of Object.entries({mastered,review,unseen:chapters.length-mastered-review})) {
    const cell=node('span',String(count));cell.id='count-'+key;legacy.append(cell);
  }
  summary.append(heading,progress,meter,breakdown,legacy);
  return summary;
}
function matrixTable(rows,headers) {
  const table=node('table','','matrix'), head=node('thead'), headings=node('tr'), body=node('tbody');
  for (const label of headers) headings.append(node('th',label));
  head.append(headings);
  for (const values of rows) {
    const line=node('tr');
    values.forEach((value,index)=>{
      const cell=node('td');
      cell.dataset.label=headers[index];
      cell.append(value);
      line.append(cell);
    });
    body.append(line);
  }
  table.append(head,body);
  return table;
}
function highToggle() {
  return button('仅看高频章节',()=>{
    change('preferences','high',{value:!isHigh()});
    render();
    by('high-toggle')?.focus();
  },{id:'high-toggle',pressed:isHigh()});
}
function overview(root) {
  const paths=node('nav','','primary-modules');
  paths.setAttribute('aria-label','四大核心学习模块');
  for (const [key,title,desc,action,launch] of [
    ['study',views.full,'逐章精讲与插图','开始学习',()=>selectTopic('full')],
    ['zero','速成学习（零基础）','看主干，抓易错点','开始速成',()=>selectTopic('zero')],
    ['cram',labels.cram,'遮挡回背与题型速记','打开速记',()=>selectPage('cram')],
    ['quiz','章节自测','按章练习与限时模拟','开始自测',()=>selectPage('quiz')]
  ]) {
    const control=button('',launch,{className:'module-entry'});
    control.dataset.module=key;
    control.append(icon(key),node('span',title,'module-title'),node('small',desc),node('span',action+' →','module-action'));
    paths.append(control);
  }
  root.append(examPlanner(),studyEntry(),paths);
  countdown();
  if (course.has_past_exams) {
    const matrix=node('section','','panel');
    matrix.classList.add('overview-exams');
    matrix.append(node('h2','真题考频矩阵'),node('p',course.matrixNote,'muted'));
    const rows=activeChapters().map(chapter=>{
      const examples=node('div');
      for (const hit of chapter.exams.slice(0,3)) {
        const excerpt=node('p'),label=node('span',hit.label,'exam-label');
        label.title=readableSources(hit.anchor);
        excerpt.append(label,node('span',' '+hit.snippet));
        examples.append(excerpt);
      }
      if (!chapter.exams.length) examples.textContent='暂无匹配';
      return [button(chapter.title,()=>selectPage('study',{id:chapter.id})),String(chapter.exams.length),examples];
    });
    if (rows.length) matrix.append(matrixTable(rows,['章节','命中','真题原文']));
    else paragraph(matrix,'当前没有高频章节。','muted');
    root.append(matrix);
  }
  const recent=node('section','','panel');
  recent.classList.add('overview-recents');
  recent.append(node('h2','最近复习与标星记录'));
  const updates=receiptsFor().slice(0,3);
  if (!updates.length) paragraph(recent,'还没有复习笔记。标星重点、划句荧光笔或保存 AI 解答后，都能在这里回看。','muted');
  for (const [,item] of updates) {
    const entry=node('div','','memory-entry');
    entry.append(node('strong',chapterTitle(item.unit)+' · '+item.provider),node('p',cleanText(item.conclusion||item.raw,200)));
    recent.append(entry);
  }
  recent.append(row(button('打开复习笔记',()=>selectPage('memory'))));
  root.append(recent);
}
function checkItem(id,label) {
  const field=node('label','','row'), input=node('input');
  input.type='checkbox';
  input.checked=state.checks[id]?.value===true;
  input.onchange=()=>change('checks',id,{value:input.checked});
  field.append(input,label);
  return field;
}
function cited(label,ref) {
  if (!label) return node('span');
  const source=readableSources(label);
  const item=node('small',notationBadge(source),'source-chip source-badge');
  item.title=source;
  item.setAttribute('aria-label','来源：'+source);
  item.tabIndex=0;item.setAttribute('role','button');
  item.onclick=()=>notice(source);
  item.onkeydown=event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();notice(source);}};
  return item;
}
function callout(parent,title,value,kind) {
  if (!value) return;
  const item=node('aside','','callout '+kind);
  if (title) item.append(node('strong',title));
  if (['key','positive','danger'].includes(kind.split(' ')[0])) {
    for (const line of readableSources(String(value)).split(/\r?\n/).filter(Boolean)) {
      const p=node('p');
      appendStudyLine(p,line);
      item.append(p);
    }
  } else paragraph(item,value);
  parent.append(item);
}
function displaySection(section,index) {
  const article=node('article');
  article.id=section.anchorId||'point-'+index;
  article.dataset.sectionId=section.checkKey;
  article.tabIndex=-1;
  const head=row(node('h3',section.heading||'考点'),button('问 AI',()=>ask({
    id:chapterId, excerpt:[section.heading,section.body,...section.points].filter(Boolean).join('\n')
  })));
  head.classList.add('between');
  article.append(head);
  const art=section.studyArt||[];
  if(art.length) {
    const split=node('div','','guided-split'),narrative=node('div');
    paragraph(article,section.body);
    if(article.lastElementChild?.tagName==='P') narrative.append(article.lastElementChild);
    const images=node('div','','study-arts');
    for(const id of art) images.append(studyArtCard(id));
    split.append(narrative,images);
    article.append(split);
  } else paragraph(article,section.body);
  if (section.points.length) {
    const list=node('ul');
    for (const point of section.points) list.append(node('li',point));
    article.append(list);
  }
  appendFlow(article,section.flow_chain);
  if (Array.isArray(section.tables)) for (const table of section.tables) appendHandoutTable(article,table);
  appendGridCards(article,section.grid_cards);
  if (section.hint) callout(article,'理解提示 / 记忆锚点',section.hint,'hint');
  if (section.warn) callout(article,'易错提醒 / 口径纠偏',section.warn,'danger warn');
  if(view==='full') {
    const guided=studyGuidance(section.guidedPrompts,section.heading,section.body,chapterId,section.anchorId);
    if(guided) article.append(guided);
  }
  for (const picture of section.pictures) {
    const illustration=figure(picture.id,picture);
    if (illustration) article.append(illustration);
  }
  if (section.source) article.append(cited(section.source,section.sourceRef));
  article.append(checkItem(section.checkKey||checkId(chapterId,'point',section.heading,section.body,section.source),'标为已复习'));
  return article;
}
function checkId(id,type,...parts) {
  let hash=2166136261;
  for (const char of parts.join('\0')) hash=Math.imul(hash^char.codePointAt(0),16777619)>>>0;
  return id+'.'+type+'.'+hash.toString(16);
}
function figure(id,details={}) {
  const source=course.pictures[id];
  if (!source) return null;
  const rawCap=details.question_caption||details.caption||source.caption||'';
  const caption=String(rawCap).replace(/\.(?:jpe?g|png|webp|gif)$/i,'');
  const label=details.source||source.source;
  const ref=details.source ? details.sourceRef : source.sourceRef;
  const fig=node('figure','','gallery-card illustration');
  fig.dataset.asset=id;
  const wide=details.layout==='detail-wide'||source.layout==='detail-wide';
  const image=node('img'), stage=node('div','','picture-stage');
  image.src=source.src;image.loading='lazy';image.alt=plain(caption||'教材原图');
  const enlarge=button('🔍 放大细看',()=>openImage(id));
  enlarge.setAttribute('aria-label','放大原图：'+image.alt);
  const ai=button('原图荧光高亮',()=>{
    const key=pictureToggleKey(id,stage);
    pictureToggles.set(key,!showPictureAI(id,stage));paintPictureLayers();
  });
  const controls=row(enlarge,ai);
  controls.classList.add('picture-tools');
  ai.hidden=!source.highlights?.length;
  ai.classList.add('picture-toggle');
  const description=node('figcaption');
  if (caption&&caption!==label) description.append(node('span',caption));
  if (label) description.append(cited(label,ref));
  stage.append(image);
  stage.dataset.picture=id;
  if (wide) fig.classList.add('detail-wide');
  else image.addEventListener('load',()=>{
    if (image.naturalWidth/image.naturalHeight>=1.35 &&
        (/细节|放大|局部|示意|剖面|要素图/.test(caption||'')||source.role==='detail'))
      fig.classList.add('detail-wide');
  },{once:true});
  fig.append(controls,stage,description);
  return fig;
}
function displayConcepts(parent,concepts,anchor='') {
  for (const [index,concept] of concepts.entries()) {
    const item=node('article');
    if (anchor) {item.id=anchor+index;item.tabIndex=-1;}
    item.append(node('h3',concept.title||'概念'));
    item.className='concept-card';
    studyLines(item,concept.answer||concept.definition||concept.body,'memo-list compact');
    callout(item,'助记',concept.example,'positive');
    callout(item,'易错排雷',concept.warn,'danger');
    if (concept.source) item.append(cited(concept.source,concept.sourceRef));
    parent.append(item);
  }
}
function chapterPoints(reading,chapter) {
  const details=node('details','','topic-points');
  details.append(node('summary','查阅本章考点'));
  chapter.full.forEach((section,index)=>details.append(displaySection(section,index)));
  if (chapter.full.length) reading.append(details);
}
function compareSources(root,conflicts,{empty=false}={}) {
  if (!conflicts.length && !empty) return;
  const panel=node('section','','panel topic-compare');
  panel.append(node('h2','教材与课件口径对照'));
  if (!conflicts.length) paragraph(panel,'本课暂无已录入的口径差异；作答以课程资料和课堂要求为准。','muted');
  for (const item of conflicts) {
    const entry=node('article','','stack');
    if (item.topic) entry.append(node('h3',item.topic));
    if (item.slide_view) paragraph(entry,'课件：'+item.slide_view);
    if (item.book_view) paragraph(entry,'教材：'+item.book_view);
    if (item.exam_advice) paragraph(entry,'作答提示：'+item.exam_advice);
    if (item.source) entry.append(cited(item.source,item.sourceRef));
    panel.append(entry);
  }
  root.append(panel);
}
function crashSaving(crash) {
  if (!crash.fullCharCount || crash.crashCharCount>=crash.fullCharCount) return '本章提要';
  return '精简 '+Math.round((1-crash.compressionRatio)*100)+'%';
}
function crashOverview(root) {
  const overview=course.crashOverview, list=node('div','','crash-overview');
  const route=node('section','','stack');
  route.append(node('h2','零基础速成路线 · 全课约 '+overview.estMinutes+' 分钟'));
  appendFlow(route,overview.steps);
  route.querySelector('ol')?.setAttribute('aria-label','速成学习三步');
  root.append(route,list);
  for (const chapter of activeChapters()) {
    if (chapter.gallery || chapter.pending) continue;
    const crash=chapter.crash, panel=node('article','','panel topic-chapter');
    panel.dataset.topic='zero';
    panel.dataset.readingChapter=chapter.id;
    const start=()=>selectPage('study',{id:chapter.id});
    panel.append(row(button(chapter.title,start,{className:'topic-title-btn'}),stateBadge(chapter)),
      row(node('span',crash.estMinutes+' 分钟速通','crash-meta'),node('span',crashSaving(crash),'crash-badge'),
        node('small',crash.skeleton.length+' 条主干','muted')),
      node('p',crash.plainHook),button('开始本章速成',start,{className:'crash-start'}));
    list.append(panel);
  }
  if (!list.children.length) paragraph(list,isHigh()?'没有可速成的高频章节，可关闭高频筛选。':'暂无可速成的章节。','muted');
}
function crashChapter(reading,chapter) {
  const crash=chapter.crash, hero=node('section','','crash-hero-card');
  const saving=crashSaving(crash);
  hero.append(node('small','零基础速成 · 预计 '+crash.estMinutes+' 分钟 · '+
    (saving.startsWith('精简')?'比详细版 ':'')+saving,'crash-meta'),node('h2',crash.plainHook));
  if (crash.oneLineTakeaway && crash.oneLineTakeaway!==crash.plainHook) {
    const line=node('p',crash.oneLineTakeaway);
    line.prepend(node('strong','一句话必背'));
    hero.append(line);
  }
  const list=node('section','','crash-skeleton-list'), sections=new Map(), anchors=new Set();
  list.append(node('h2','本章主干'));
  for (const item of crash.skeleton) {
    const index=item.sourceSectionIdx, part=node('section','','crash-skeleton-item');
    if (!anchors.has(index)) {
      anchors.add(index);
      part.id='crash-point-'+index;
      part.tabIndex=-1;
    }
    const title=node('h3',item.heading);
    title.prepend(node('span',item.index,'crash-index'));
    part.append(title,node('p',item.core));
    if (item.keywords.length) part.append(row(...item.keywords.map(term=>node('span',term,'crash-keyword'))));
    if (item.warn) paragraph(part,'易错 · '+item.warn,'muted');
    const detail=node('details','','crash-expand-detail');
    detail.append(node('summary','没看懂？展开本节详细精讲'));
    detail.ontoggle=()=>{
      if (!detail.open || !detail.isConnected || detail.children.length>1) return;
      // Two distinct ideas may share one source. Keep one article, anchor and checkbox.
      const existing=sections.get(index);
      if (existing) {
        existing.parentElement.open=false;
        detail.append(existing);
      } else {
        const article=displaySection(chapter.full[index],index);
        sections.set(index,article);
        detail.append(article);
        for (const mark of by('study-main').querySelectorAll('mark.reader-mark')) mark.replaceWith(...mark.childNodes);
        paintAnnotations();
      }
      paintPictureLayers();
      paintReadingProgress();
    };
    part.append(detail);
    list.append(part);
  }
  reading.append(hero);
  if (crash.skeleton.length) reading.append(list);
  if (crash.pitfalls.length) {
    const panel=node('section','','crash-pitfalls-card'), warnings=node('ul');
    warnings.append(...crash.pitfalls.map(text=>node('li',text)));
    panel.append(node('h2','考场防踩坑红线'),warnings);
    reading.append(panel);
  }
  if (crash.quickChecks.length) {
    const panel=node('section','','crash-quickcheck-card');
    panel.append(node('h2','30 秒速通快测'),node('small','先想答案，再点题目揭晓。','muted'));
    for (const check of crash.quickChecks) {
      const detail=node('details');
      detail.append(node('summary',check.type+' · '+check.q),node('p',check.a));
      panel.append(detail);
    }
    reading.append(panel);
  }
  const next=course.chapters.slice(course.chapters.indexOf(chapter)+1)
    .find(c=>!c.gallery&&!c.pending&&(!isHigh()||c.high));
  const actions=row(button('切到详细精讲',()=>{view='full';selectPage('study',{id:chapter.id});}),
    button('做本章完整自测',()=>openChapterQuiz(chapter.id),{disabled:!chapter.quiz.length}),
    next?button('下一章速成',()=>selectPage('study',{id:next.id}),{className:'primary'}):
      button('返回速成总览',()=>selectTopic('zero'),{className:'primary'}));
  actions.classList.add('crash-actions');
  reading.append(actions);
}
function showStudyChapter(root,chapter) {
  titleFor(root,chapter.title,chapter.pending?'这章的书稿待补充。':'').classList.add('chapter-heading');
  if (!chapter.pending) sourceDisclosure(root,readerScope||'课程资料与出处见正文。');
  const grade=options('chapter-status','章节状态',Object.entries(states),mastery(chapter),value=>{
    change('chapters',chapter.id,{value});
    paintSidebar();
    paintProgress();
  });
  const header=row(button('← 返回上级',()=>selectPage('study')),grade,button('问 AI',()=>ask({id:chapter.id}),{id:'ask-chapter'}));
  if (chapter.quiz.length) header.append(button('做本章自测',()=>openChapterQuiz(chapter.id),{id:'study-quiz'}));
  header.classList.add('between');
  root.append(header);
  const reading=node('section','','reading');
  reading.dataset.view=view;
  if (!chapter.pending) {
    if (view==='zero') {
      crashChapter(reading,chapter);
      root.append(reading);
      return;
    } else if (view==='full') {
      callout(reading,'先懂这个',chapter.intro,'intuition');
      if (chapter.must) callout(reading,'本章提要',chapter.must,'key');
      const mustBlock=chapter.must?reading.lastElementChild:null;
      if (mustBlock) {mustBlock.id='chapter-must';mustBlock.tabIndex=-1;}
      if(chapter.guidedPrompts?.length) reading.append(studyGuidance(chapter.guidedPrompts,chapter.title,chapter.must||chapter.summary,chapter.id));
      for (const [i,section] of chapter.full.entries()) reading.append(displaySection(section,i));
      if (chapter.exam_table.length) reading.append(matrixTable(chapter.exam_table.map(item=>
        [item.point,item.exam_pattern,item.must_remember]),['考点',course.has_past_exams?'真题考法':'答题提示','必记结论']));
    } else if (view==='concepts') {
      reading.append(node('h2','核心概念'));
      if (chapter.concepts.length) displayConcepts(reading,chapter.concepts,'concept-');
      else paragraph(reading,chapter.summary||chapter.must||chapter.full.find(section=>section.body)?.body||'本章暂无独立概念标答。');
      if (course.concepts.length) {
        const extra=node('details');
        extra.append(node('summary','全课补充概念'));
        displayConcepts(extra,course.concepts);
        reading.append(extra);
      }
      chapterPoints(reading,chapter);
    }
    if (view!=='concepts') for (const quiz of chapter.quiz) {
      const detail=node('details');
      detail.append(node('summary',quiz.q));
      paragraph(detail,quiz.a);
      paragraph(detail,quiz.hint,'muted');
      detail.append(checkItem(quiz.checkKey||checkId(chapter.id,'quiz',quiz.q),'这题能独立作答'));
      reading.append(detail);
    }
    if (view==='full' && chapter.inline_checks?.length) {
      appendInlineChecks(reading,chapter.inline_checks);
    }
  }
  if (reading.children.length) root.append(reading);
  if(view==='full') appendCoverage(root);
  const ordered=activeChapters().some(item=>item===chapter)?activeChapters():course.chapters;
  const n=ordered.indexOf(chapter);
  root.append(row(button('上一节',()=>selectPage('study',{id:ordered[n-1].id}),{disabled:n<1}),
    button('下一节',()=>selectPage('study',{id:ordered[n+1].id}),{disabled:n>=ordered.length-1})));
}
function highlight(element,value,keyword) {
  value=plain(value);
  const q=keyword.toLowerCase(), folded=value.toLowerCase();
  let previous=0, found=folded.indexOf(q);
  while (found!==-1) {
    element.append(value.slice(previous,found),node('mark',value.slice(found,found+keyword.length)));
    previous=found+keyword.length;
    found=folded.indexOf(q,previous);
  }
  element.append(value.slice(previous));
}
const searchable=[...course.chapters.map(chapter=>{
  const text=[chapter.title,chapter.intro,chapter.summary,chapter.must,chapter.cram,
    ...chapter.full.flatMap(section=>[section.heading,section.body,section.warn,section.source,...section.points,
      ...section.pictures.map(pic=>pic.caption)]),...chapter.concepts.flatMap(Object.values),
    ...chapter.quiz.flatMap(Object.values),...chapter.exams.flatMap(Object.values),...chapter.exam_table.flatMap(Object.values)]
    .filter(Boolean).join('\n');
  return {chapter,text,folded:plain(text).toLowerCase()};
}),...[...course.concepts,...course.links,...course.conflicts].map(item=>{
  const text=Object.values(item).filter(Boolean).join('\n');
  return {concept:{title:item.title||item.topic},text,folded:plain(text).toLowerCase()};
})];
function paintSearch(root) {
  const value=search.trim();
  root.replaceChildren();
  const main=by('study-main');
  main.hidden=!!value;
  if (!value) return;
  const hits=searchable.filter(item=>item.folded.includes(value.toLowerCase()));
  root.append(node('h2','找到 '+hits.length+' 条结果'));
  for (const item of hits) {
    const entry=node('div','','panel'), excerpt=node('p');
    const at=item.folded.indexOf(value.toLowerCase()), start=Math.max(0,at-55), end=at+value.length+90;
    highlight(excerpt,(start?'…':'')+item.text.slice(start,end)+(end<item.text.length?'…':''),value);
    if (item.chapter) entry.append(button(item.chapter.title,()=>{
      if (view==='zero') view='full';
      selectPage('study',{id:item.chapter.id});
    }));
    else entry.append(node('h3',item.concept.title));
    entry.append(excerpt);
    root.append(entry);
  }
}
function study(root) {
  const toolbar=node('section','','stack'), tabs=node('div','','row tabs');
  for (const [key,value] of Object.entries(views)) tabs.append(button(value,()=>{
    view=key;
    if (view==='zero' && current()?.gallery) drill=false;
    if (chosenPoint) chosenPoint='';
    rememberStudy();render();
    by('view-'+key).focus();
  },{id:'view-'+key,pressed:view===key}));
  const field=node('input'), result=node('div','','stack'), main=node('div','','stack');
  field.id='search';
  field.type='search';
  field.placeholder='全文搜索章节、考点、出处';
  field.setAttribute('aria-label',field.placeholder);
  field.value=search;
  field.oninput=()=>{search=field.value;paintSearch(result);};
  main.id='study-main';
  if (cloakMode && view==='concepts') main.classList.add('cloak-mode');
  const controls=[field,highToggle(),button('显示原图荧光高亮',()=>{
    const next=state.preferences.aiMarks?.value===false;
    change('preferences','aiMarks',{value:next});pictureToggles.clear();render();
  },{pressed:state.preferences.aiMarks?.value!==false})];
  if (view==='concepts') controls.push(cloakToggle());
  toolbar.append(tabs,row(...controls));
  root.append(toolbar,result,main);
  if (drill&&current()) showStudyChapter(main,current());
  else {
    titleFor(main,views[view]);
    if (view==='zero') {
      crashOverview(main);
      paintSearch(result);
      return;
    }
    const list=node('div','','stack');
    for (const chapter of activeChapters()) {
      if (chapter.gallery && view!=='full') continue;
      const item=row(button(chapter.title,()=>selectPage('study',{id:chapter.id}),{className:'topic-title-btn'}),
        stateBadge(chapter));
      item.classList.add('between');
      if (view==='full') list.append(item);
      else {
        const panel=node('article','','panel topic-chapter');
        panel.dataset.topic=view;
        panel.dataset.readingChapter=chapter.id;
        panel.append(item);
        displayConcepts(panel,chapter.concepts);
        list.append(panel);
      }
    }
    if (!activeChapters().length) paragraph(list,'没有可显示的章节。','muted');
    main.append(list);
    if (view==='concepts' && course.concepts.length) {
      const panel=node('section','','panel topic-chapter');
      panel.append(node('h2','全课补充概念'));
      displayConcepts(panel,course.concepts,'concept-global-');
      main.append(panel);
    }
    if (view==='full' && (course.conflicts.length || course.links.length || course.gallery.length || course.inboxAppendix?.length)) {
      const supplement=node('section','','reading');
      supplement.append(node('h2','资料附录'));
      displayConcepts(supplement,course.conflicts.map(item=>({title:item.topic,answer:[item.slide_view,item.book_view,item.exam_advice].filter(Boolean).join('\n')})));
      displayConcepts(supplement,course.links.map(item=>({title:item.title,answer:[item.why,item.formula_chain,item.trap_tip].filter(Boolean).join('\n'),source:item.source,sourceRef:item.sourceRef})));
      if (course.gallery.length) {
        const gallery=node('div','','gallery-grid');
        for (const id of course.gallery) gallery.append(figure(id));
        supplement.append(gallery);
      }
      for (const item of course.inboxAppendix || []) {
        const details=node('details');
        details.append(node('summary',item.title));
        for (const section of item.sections) {
          const excerpt=node('article');
          paragraph(excerpt,section.body);
          excerpt.append(cited(section.source,section.sourceRef));
          details.append(excerpt);
        }
        supplement.append(details);
      }
      main.append(supplement);
    }
  }
  paintSearch(result);
}
function openChapterQuiz(id) {
  quizMode='chapter';quizUnit=id;quizType='';quizStatus='';resetQuizFilter();
  selectPage('quiz');
}
function quizResult(question) {
  return state.quizzes[question.id]?.value || (state.checks[question.checkKey]?.value===true?'pass':'');
}
function rateQuiz(question,value,score,persistNow=true) {
  const updated_at=Math.max(Date.now(),state.updated_at+1), unit=question.chapter;
  const chapter=course.chapters.find(chapter=>chapter.id===unit);
  const mastered=value==='pass' && chapter.quiz.every(item=>item===question||quizResult(item)==='pass') &&
    !course.cards.some(card=>card.chapter===unit && state.cards[card.id]?.value==='again');
  const chapters=value==='miss'||mastered ? {[unit]:{updated_at,value:mastered?'mastered':'review'}} : {};
  state=merge(state,{quizzes:{[question.id]:{updated_at,value,score}},
    checks:{[question.checkKey]:{updated_at,value:value==='pass'}},chapters});
  if (persistNow) saveQuizProgress();
}
function saveQuizProgress() {
  setLocal(storageKey,state);
  persist();
}
function starButton(id,kind,update,buttonId) {
  const starred=isStarred(id,kind);
  const control=button(starred?'★ 已标星':'☆ 标星',()=>update(!starred),
    {id:buttonId,className:'star-btn',pressed:starred});
  control.setAttribute('aria-label','标星');
  return control;
}
function quizDetails(id,label,value) {
  const detail=node('details');
  detail.open=openQuizDetails.has(id);
  detail.ontoggle=()=>{
    if (!detail.isConnected) return;
    if (detail.open) openQuizDetails.add(id); else openQuizDetails.delete(id);
  };
  detail.append(node('summary',label),node('p',value));
  return detail;
}
function capsuleControls(exportId) {
  const panel=node('section','','sync-strip'), status=node('p');
  status.id='capsule-sync-status';
  status.setAttribute('role','status');
  const bind=button('选一个本地文件自动存进度',bindCapsuleSync,{id:'bind-capsule'});
  const unbind=button('停止自动同步',()=>{unbindCapsuleSync();by('bind-capsule').focus();},{id:'unbind-capsule'});
  bind.hidden=Boolean(capsuleHandle)||!canBindCapsule();
  unbind.hidden=!capsuleHandle;
  panel.append(row(bind,unbind,button('下载进度备份文件',saveCapsule,{id:exportId})),status);
  return panel;
}
async function importCards() {
  await importFlaggedCardsToMemory();
  notice('已更新标星和复习记录。');
}
function cardRating(card) {
  return state.cards[card.id]?.value || (card.mastered?'known':'');
}
let cardsUnlearned=false, shuffledCards=null;
function shuffleCards() {
  const ids=course.cards.map(card=>card.id);
  for(let i=ids.length-1;i>0;i--){
    const j=Math.floor(Math.random()*(i+1));
    [ids[i],ids[j]]=[ids[j],ids[i]];
  }
  return new Map(ids.map((id,index)=>[id,index]));
}
function cardViewAction(id) {
  const controls=by(id);
  if(controls) controls.click();
}
document.addEventListener('keydown',event=>{
  if(screen!=='cards'||event.ctrlKey||event.altKey||event.metaKey||event.shiftKey||
      event.defaultPrevented||event.target.closest('input,textarea,select,button,a,[contenteditable]')||
      document.querySelector('dialog[open]')||(aiOpen&&aiMobile.matches)) return;
  const action={'ArrowLeft':'prev-card','ArrowRight':'next-card',' ':'flip-card'}[event.key];
  if(action){event.preventDefault();cardViewAction(action);}
});
function flash(root) {
  titleFor(root,labels.cards);
  const changeFilter=(id,apply)=>value=>{
    apply(value);cardIndex=0;flipped=false;render();by(id).focus();
  };
  const types=[...new Set(course.cards.map(card=>card.qtype).filter(Boolean))];
  root.append(row(
    options('card-unit','章节',[['','全部章节'],...course.chapters.map(chapter=>[chapter.id,chapter.title])],
      cardUnit,changeFilter('card-unit',value=>{cardUnit=value;})),
    options('card-type','题型',[['','全部题型'],...types.map(type=>[type,type])],
      cardType,changeFilter('card-type',value=>{cardType=value;})),
    options('card-status','进度',[['','全部进度'],['star','已标星'],['again','没熟错题'],['new','未评']],
      cardStatus,changeFilter('card-status',value=>{cardStatus=value;}))
  ));
  root.append(row(button('只刷没熟的',()=>{
    cardsUnlearned=!cardsUnlearned;flipped=false;render();by('cards-unlearned')?.focus();
  },{id:'cards-unlearned',pressed:cardsUnlearned}),button('随机顺序',()=>{
    shuffledCards=shuffledCards?null:shuffleCards();
    cardIndex=shuffledCards?course.cards.findIndex(card=>shuffledCards.get(card.id)===0):0;
    flipped=false;render();by('cards-shuffle')?.focus();
  },{id:'cards-shuffle',pressed:Boolean(shuffledCards)})));
  const visible=course.cards.filter(card=>(!cardsUnlearned||cardRating(card)!=='known')&&(!cardUnit||card.chapter===cardUnit)&&(!cardType||card.qtype===cardType)&&
    (!cardStatus||(cardStatus==='star'?isStarred(card.id,'card'):cardStatus==='new'?!cardRating(card):cardRating(card)==='again')));
  if(shuffledCards) visible.sort((a,b)=>shuffledCards.get(a.id)-shuffledCards.get(b.id));
  const selected=visible.indexOf(course.cards[cardIndex]), position=Math.max(0,selected);
  const card=visible[position];
  const footer=()=>{
    root.append(row(button('更新标星复习记录',importCards,{id:'import-card-memory'})),capsuleControls('export-card-capsule'));
    capsuleStatus(capsuleMessage);
  };
  if (!card) { paragraph(root,'当前筛选下没有闪卡。','muted');footer();return; }
  if (selected<0) {cardIndex=course.cards.indexOf(card);flipped=false;}
  const panel=node('section','','reading flash-card');
  const rating=cardRating(card);
  const meta=node('div','','row between');
  meta.append(node('small','第 '+(position+1)+' 张 / 共 '+visible.length+' 张 · 状态：'+(rating==='known'?'已会':'未熟'),'card-progress'));
  meta.prepend(node('small',chapterTitle(card.chapter),'flash-chapter'),node('small',card.qtype,'qtype-pill'));
  const page=card.pageLabel||card.page;
  panel.append(meta,node('h2','问：'+(card.q||card.title)));
  panel.tabIndex=0;panel.setAttribute('aria-label','复习闪卡');
  if (page) panel.append(cited(page,card.pageRef));
  if (card.asset_id) {
    const image=figure(card.asset_id,{caption:card.imageCaption,source:page,sourceRef:card.pageRef});
    if (image) panel.append(image);
  }
  paragraph(panel,card.hint,'muted');
  if (flipped) {
    const answer=node('section','','flash-answer');
    answer.append(node('h3','参考答案'));
    paragraph(answer,card.plainLogic);
    callout(answer,'背诵要点',card.reciteItems,'positive');
    paragraph(answer,(card.fullAnswer||'').replace(/^#{1,6}\s+/gm,''));
    callout(answer,'易错排雷',card.diffNote,'danger');
    panel.append(answer);
  }
  const rate=value=>{
    syncCardToMemory(card,{rating:value});
    render();
    notice(value==='again'?'已加入错题本与待复盘清单。':'已标为会做。');
    by('card-'+value)?.focus();
  };
  const step=amount=>{
    cardIndex=course.cards.indexOf(visible[(position+amount+visible.length)%visible.length]);
    flipped=false;
    render();
    $('.flash-card')?.focus({preventScroll:true});
  };
  panel.append(row(button(flipped?'收起答案':'翻看答案',()=>{flipped=!flipped;render();by('flip-card').focus();},{id:'flip-card',className:'primary'}),
    button('已会',()=>rate('known'),{id:'card-known',pressed:rating==='known'}),
    button('没熟',()=>rate('again'),{id:'card-again',pressed:rating==='again'}),
    starButton(card.id,'card',starred=>{
      syncCardToMemory(card,{starred});render();
      if (starred) notice('已标星，进度已更新。');
      else {
        const removedAt=state.stars[card.id].updated_at;
        showUndo('已取消闪卡标星。',()=>{
          if (state.stars[card.id]?.updated_at===removedAt) syncCardToMemory(card,{starred:true});
          render();
        });
      }
      (by('card-star')||by('card-status')).focus();
    },'card-star'),
    button('问 AI',()=>ask({id:card.chapter,excerpt:[card.title,card.fullAnswer,card.diffNote].filter(Boolean).join('\n')}),{id:'ask-card'})));
  const paging=row(button('上一张',()=>step(-1),{id:'prev-card',disabled:visible.length<2}),
    button('下一张',()=>step(1),{id:'next-card',disabled:visible.length<2}));
  paging.classList.add('flash-pagination');panel.append(paging);
  let start;
  panel.addEventListener('touchstart',event=>{
    if(!event.target.closest('button,a,input')&&event.touches.length===1)
      start=[event.touches[0].clientX,event.touches[0].clientY];
  },{passive:true});
  panel.addEventListener('touchend',event=>{
    if (!start) return;
    const {clientX,clientY}=event.changedTouches[0], dx=clientX-start[0], dy=clientY-start[1];
    start=null;
    if (visible.length>1 && Math.abs(dx)>=45&&Math.abs(dx)>Math.abs(dy)*1.4) step(dx<0?1:-1);
  },{passive:true});
  panel.addEventListener('touchcancel',()=>{start=null;},{passive:true});
  root.append(panel);
  footer();
}
function svg(tag,attrs={},text='') {
  const item=document.createElementNS('http://www.w3.org/2000/svg',tag);
  for (const [key,value] of Object.entries(attrs)) item.setAttribute(key,value);
  if (text) item.textContent=text;
  return item;
}
const mapExpanded=new Set();
function knowledgeMap(root) {
  titleFor(root,labels.map,'展开大章查看小节，点标题跳到正文。');
  const frame=node('div','','map-scroll map-stage'), track=node('div','','map-track');
  frame.tabIndex=0;
  frame.setAttribute('aria-label','课程思维导图，可拖动浏览');
  const canvas=node('div','','map-tree');
  track.append(canvas);frame.append(track);
  const scale=node('output',zoom+'%');
  let wires, connections=[];
  function setZoom(value) {
    zoom=Math.max(50,Math.min(250,value));
    canvas.style.zoom=zoom+'%';
    scale.textContent=zoom+'%';
    paintWires();
  }
  const tools=row(button('全部展开',()=>{course.map.children.forEach(chapter=>mapExpanded.add(chapter.id));draw();}),
    button('只看大章',()=>{mapExpanded.clear();draw();}),
    button('放大',()=>setZoom(zoom+25),{id:'map-zoom'}),button('缩小',()=>setZoom(zoom-25)),
    button('居中复位',()=>{setZoom(100);center();}),scale);
  tools.classList.add('map-tools');
  function center() {
    const viewport=frame.getBoundingClientRect(), trunk=canvas.querySelector('.map-course').getBoundingClientRect();
    const offset=Math.max(0,frame.scrollLeft+trunk.left-viewport.left-16);
    frame.scrollTo(narrow.matches?0:offset,0);
  }
  function draw(focusId) {
    const tree=node('ul','','map-branches');
    connections=[];
    const trunk=node('div',course.map.title,'map-card map-course');
    for (const chapter of course.map.children) {
      const branch=node('li','','map-branch'), card=row();
      card.classList.add('map-card','map-chapter',mastery(currentChapter(chapter.id)));
      const go=(point='')=>{view='full';selectPage('study',{id:chapter.id,point});};
      const chapterButton=button(chapter.title,()=>go());
      chapterButton.dataset.node=chapter.id;
      card.append(chapterButton);
      const expanded=mapExpanded.has(chapter.id);
      if (chapter.sectionCount) {
        const toggle=button((expanded?'▾ ':'▸ ')+chapter.sectionCount,()=>{
          if (expanded) mapExpanded.delete(chapter.id); else mapExpanded.add(chapter.id);
          draw(chapter.id);
        },{id:'expand-'+chapter.id});
        toggle.setAttribute('aria-label',(expanded?'收起':'展开')+plain(chapter.title));
        toggle.setAttribute('aria-expanded',String(expanded));
        card.append(toggle);
      }
      branch.append(card);connections.push([trunk,card]);
      if (expanded) {
        const leaves=node('ul','','map-leaves');
        for (const section of chapter.children) {
          const leaf=node('li');
          const link=button(section.title,()=>go(section.anchorId),{className:'map-card map-leaf'});
          link.dataset.anchor=section.anchorId;
          link.title=plain(section.summary||section.title);
          if (section.isKey) link.classList.add('map-key');
          leaf.append(link);leaves.append(leaf);connections.push([card,link]);
        }
        branch.append(leaves);
      }
      tree.append(branch);
    }
    wires=svg('svg',{'class':'map-wires','aria-hidden':'true'});
    canvas.replaceChildren(wires,trunk,tree);
    paintWires();
    if (narrow.matches) frame.scrollLeft=0;
    if (focusId) focusNavigation(by('expand-'+focusId));
  }
  function paintWires() {
    if (!wires) return;
    wires.replaceChildren();
    const origin=canvas.getBoundingClientRect(), ratio=zoom/100;
    for (const [from,to] of connections) {
      const a=from.getBoundingClientRect(), b=to.getBoundingClientRect();
      const x=(a.right-origin.left)/ratio,y=(a.top+a.height/2-origin.top)/ratio;
      const u=(b.left-origin.left)/ratio,v=(b.top+b.height/2-origin.top)/ratio, middle=(x+u)/2;
      wires.append(svg('path',{class:'map-connector',d:'M '+x+' '+y+' C '+middle+' '+y+' '+middle+' '+v+' '+u+' '+v}));
    }
  }
  const currentChapter=id=>course.chapters.find(chapter=>chapter.id===id);
  frame.onwheel=event=>{
    event.preventDefault();
    setZoom(zoom+(event.deltaY<0?10:-10));
  };
  enablePan(frame);
  mapConceptGroups(root);
  root.append(tools,frame);
  setZoom(zoom);draw();center();
}
function enablePan(frame) {
  let drag;
  frame.addEventListener('pointerdown',event=>{
    if (event.button!==0||event.pointerType!=='mouse'||event.target.closest('button,input')) return;
    drag={x:event.clientX,y:event.clientY,left:frame.scrollLeft,top:frame.scrollTop};
    frame.setPointerCapture(event.pointerId);
  });
  frame.addEventListener('pointermove',event=>{
    if (drag) frame.scrollTo(drag.left+drag.x-event.clientX,drag.top+drag.y-event.clientY);
  });
  for (const event of ['pointerup','pointercancel','lostpointercapture']) frame.addEventListener(event,()=>{drag=null;});
}
function memory(root) {
  titleFor(root,labels.memory);
  const list=receiptsFor(), providers=[...new Set(list.map(([,item])=>item.provider))];
  const filters=row(
    options('filter-unit','章节',[['','全部章节'],...course.chapters.map(chapter=>[chapter.id,chapter.title])],filterUnit,value=>{
      filterUnit=value;render();by('filter-unit').focus();
    }),
    options('filter-provider','AI 来源',[['','全部来源'],...providers.map(name=>[name,name])],filterProvider,value=>{
      filterProvider=value;render();by('filter-provider').focus();
    }));
  root.append(filters);
  const reviews=node('section','','panel');
  reviews.append(node('h2','AI 辅导总结与我的笔记'));
  const rated=node('section','','panel'), starred=node('section','','panel');
  rated.append(node('h2','闪卡复习记录'));
  starred.id='starred-memories';
  starred.append(node('h2','已标星闪卡'));
  const filtered=list.filter(([,item])=>(!filterUnit||item.unit===filterUnit)&&(!filterProvider||item.provider===filterProvider));
  for (const [id,item] of filtered) {
    const entry=node('div','','memory-entry'), label=node('label','','row'), checkbox=node('input');
    checkbox.type='checkbox';checkbox.checked=chosenMemories.has(id);
    checkbox.onchange=()=>checkbox.checked?chosenMemories.add(id):chosenMemories.delete(id);
    label.append(checkbox,node('strong',chapterTitle(item.unit)+' · '+item.provider));
    entry.append(label);
    paragraph(entry,item.conclusion||item.raw);
    if (item.stuck) paragraph(entry,'仍卡壳：'+item.stuck,'muted');
    if (item.conclusion) {
      const raw=node('details');
      raw.append(node('summary','查看 AI 原文'),node('p',item.raw));
      entry.append(raw);
    }
    (id.startsWith('star-')?starred:id.startsWith('card-mem-')?rated:reviews).append(entry);
  }
  if (starred.children.length===1) paragraph(starred,'暂无已标星闪卡。','muted');
  if (Object.values(state.stars).some(item=>item.kind==='card'&&item.value))
    starred.append(row(button('更新标星复习记录',importCards,{id:'import-memory-stars'})));
  if (reviews.children.length===1) paragraph(reviews,'还没有相关笔记。问完 AI 或写下笔记后会出现在这里。','muted');
  reviews.append(row(button('带上勾选笔记，继续问下一位 AI',()=>{
    const selected=list.filter(([id])=>chosenMemories.has(id)).map(([,item])=>item);
    if (!selected.length) {notice('请先勾选想带给 AI 参考的笔记。');return;}
    ask({id:filterUnit||selected[0].unit,memories:selected});
  },{id:'relay'})));
  const mistakes=node('section','','panel');
  mistakes.append(node('h2','错题与待复盘'));
  const cards=course.cards.map((card,index)=>({card,index})).filter(({card})=>
    state.cards[card.id]?.value==='again'&&(!filterUnit||card.chapter===filterUnit));
  const chapters=course.chapters.filter(chapter=>mastery(chapter)==='review'&&(!filterUnit||chapter.id===filterUnit));
  for (const chapter of chapters) {
    const line=node('div','','mistake-row');
    line.append(node('small','待复盘章节','source-chip'),button('复盘：'+chapter.title,()=>selectPage('study',{id:chapter.id})));
    mistakes.append(line);
  }
  for (const {card,index} of cards) {
    const line=node('div','','mistake-row');
    line.append(node('small','闪卡','qtype-pill'),button(card.title,()=>{
      cardUnit='';cardType='';cardStatus='';cardIndex=index;flipped=false;selectPage('cards');
    }));
    mistakes.append(line);
  }
  const missed=allQuizzes.filter(item=>quizResult(item)==='miss'&&(!filterUnit||item.chapter===filterUnit));
  if (missed.length) mistakes.append(button('只重做错题',()=>{
    quizUnit='';quizType='';quizStatus='';resetQuizFilter();
    retryQuestions=new Set(missed.map(item=>item.id));
    for (const id of retryQuestions) {attempts.delete(id);quizNotes.delete(id);}
    selectPage('quiz');
  }));
  for (const item of missed) {
    const line=node('div','','mistake-row');
    const tag=node('small',item.type,'qtype-pill');tag.dataset.type=item.type;
    const jump=button(item.q,()=>{
      quizUnit=item.chapter;quizType=item.type;quizStatus='miss';resetQuizFilter();selectPage('quiz');
      const question=by('question-'+item.id);question?.scrollIntoView({block:'start'});focusNavigation(question);
    });
    line.append(tag,jump);
    mistakes.append(line);
  }
  if (!cards.length&&!chapters.length&&!missed.length) paragraph(mistakes,'暂无错题或待复盘章节。','muted');
  annotationSummary(root);
  root.append(starred,mistakes,reviews);
  if (rated.children.length>1) root.append(rated);
}
function appendRuns(element,text) {
  for (const run of bits(text)) {
    const tag=run.bold?'strong':run.italic?'em':run.code?'code':'';
    const child=tag?document.createElement(tag):document.createTextNode(run.text);
    if (tag) {child.textContent=run.text; if (run.bold) child.className='term-emphasis';}
    element.append(child);
  }
}
async function printDocument(blocks,name) {
  const target=by('print-view');
  target.replaceChildren();
  if (!blocks.some(block=>block.kind==='heading'&&block.level===1)) target.append(node('h1',name));
  let list=null, ordered=null;
  const pictures=[];
  for (const block of blocks) {
    if (block.kind==='item') {
      const number=block.order!==null;
      if (!list||number!==ordered) {
        list=node(number?'ol':'ul');ordered=number;
        if (number) list.start=block.order;
        target.append(list);
      }
      const entry=node('li');
      if (number) entry.value=block.order;
      appendRuns(entry,block.text);list.append(entry);
      continue;
    }
    list=null;
    if (block.kind==='table') {
      const table=node('table'), head=node('thead'), body=node('tbody');
      block.rows.forEach((cells,i)=>{
        const tr=node('tr');
        for (const text of cells) {const td=node(i?'td':'th');appendRuns(td,text);tr.append(td);}
        (i?body:head).append(tr);
      });
      table.append(head,body);
      target.append(table);
    } else if (block.kind==='image') {
      if (!block.src) {paragraph(target,flattened(block));continue;}
      const figure=node('figure','','print-fig'), image=node('img');
      image.src=block.src;image.alt=block.text;
      figure.append(image,node('figcaption',block.text));target.append(figure);
      pictures.push(image.decode().catch(()=>{throw new Error('无法读取插图「'+block.text+'」，请检查图片数据。');}));
    } else if (block.kind==='code') target.append(node('pre',plain(block.text)));
    else {
      const entry=node(block.kind==='heading'?'h'+block.level:block.kind==='quote'?'blockquote':'p');
      let printText=block.text;
      if (entry.tagName==='P') {
        const trimmed=plain(block.text||'').trim();
        if (zhSourceMetaLine.test(trimmed)) {
          entry.className='print-source';
          if (!trimmed.startsWith('【')) printText='【出处】'+block.text;
        }
        else if (zhCalloutLine.test(trimmed)) entry.className='print-callout';
      }
      appendRuns(entry,printText);
      target.append(entry);
    }
  }
  await Promise.all(pictures);
  document.body.classList.add('print-document');
  window.print();
}
let printDetails=[];
addEventListener('beforeprint',()=>{
  if (document.body.classList.contains('print-document')) return;
  printDetails=[...by('content').querySelectorAll('details:not([open])')];
  for (const detail of printDetails) {
    detail.open=true;
    loadCoverage.get(detail)?.();
  }
});
addEventListener('afterprint',()=>{
  document.body.classList.remove('print-document');
  for (const detail of printDetails) detail.open=false;
  printDetails=[];
});
let printScope='',printChapter='',practiceType='';
function workshop(root) {
  titleFor(root,labels.export,'选好内容，预览后再生成文件。');
  const scope=node('section','','panel'), preview=node('section','','panel'), output=node('section','','panel');
  const practice=node('section','','panel'), practiceCount=node('p','','muted'), practiceActions=row();
  const types=practiceTypes();
  const typeOptions=[['','按所选范围'],...(types.length?[['locked','按已确定题型'],...types.map(type=>[type,type])]:[])];
  const practiceFilter=options('practice-filter','刷题题型',typeOptions,practiceType,value=>{
    practiceType=value;paintPractice();
  });
  for (const answers of [false,true]) {
    const label=answers?'答案解析版':'题目版';
    practiceActions.append(button(label+' · Word',async()=>{
      const rows=practiceBookRows(printScope,printChapter,practiceType);
      if (!rows.length) return;
      try {
        download(await practiceWord(rows,answers),label+'.docx');
        notice('已生成 '+label+'。');
      } catch (error) {notice(error.message||'导出未完成。');}
    },{id:answers?'practice-answers':'practice-questions'}));
  }
  practiceCount.setAttribute('aria-live','polite');
  practice.append(node('h2','Word 刷题双册'),practiceFilter,practiceCount,practiceActions);
  function paintPractice() {
    const count=practiceBookRows(printScope,printChapter,practiceType).length;
    practiceCount.textContent=count?count+' 道题 · 题目版留空作答，两册题号一致。':'所选范围暂无可导出的题目。';
    for (const action of practiceActions.children) action.disabled=!count;
  }
  scope.append(node('h2','1. 选范围'));
  const choice=options('export-scope','范围',[['','全书'],['chapter','指定章'],['must','仅必背'],['wrong','我的错题本']],
    printScope,value=>{printScope=value;mdName='';update();});
  const chapters=course.chapters.filter(chapter=>!chapter.gallery);
  printChapter=chapters.some(chapter=>chapter.id===printChapter)?printChapter:chapters[0]?.id||'';
  const unit=options('export-chapter','章节',chapters.map(chapter=>[chapter.id,chapter.title]),printChapter,value=>{
    printChapter=value;mdName='';update();
  });
  scope.append(row(choice,unit));
  const metrics=node('div','','export-summary');metrics.setAttribute('aria-live','polite');
  const digest=node('p','','muted');preview.append(node('h2','2. 看预览'),metrics,digest);
  const drop=node('div','','stack drop-zone'), picker=node('input'), input=node('textarea');
  const advanced=node('details','','export-advanced');
  advanced.append(node('summary','高级选项 · 导入或编辑 Markdown'));
  picker.type='file';picker.accept='.md,.markdown,text/markdown';picker.id='local-md';picker.hidden=true;
  picker.setAttribute('aria-label','导入本地笔记文件');
  input.id='export-source';input.rows=12;
  input.setAttribute('aria-label','导出内容预览（可直接增删文字）');
  input.oninput=()=>{mdText=input.value;paint();};
  const note=node('small');
  function replaceText(text) {
    input.value=editorMarkdown(imageMarkdown(text));
    mdText=input.value;paint();
  }
  function update() {
    unit.hidden=printScope!=='chapter';
    paintPractice();
    const chapter=chapters.find(item=>item.id===printChapter);
    if (mdName) return replaceText(mdText);
    const header='# '+course.course+'\n\n';
    if (printScope==='chapter'&&chapter) {
      const part=readerMarkdown.split(/(?=^## )/m).find(value=>value.startsWith('## '+chapter.title+'\n'));
      return replaceText(header+(part||studyMaterial(chapter)));
    }
    if (printScope==='must') return replaceText(header+chapters.filter(item=>item.must||item.summary)
      .map(item=>'## '+item.title+'\n\n'+(item.must||item.summary)).join('\n\n'));
    if (printScope==='wrong') {
      const wrong=allQuizzes.filter(item=>quizResult(item)==='miss');
      return replaceText(header+wrong.map(item=>'## '+chapterTitle(item.chapter)+'\n\n'+item.q+'\n\n'+(item.a||'')).join('\n\n'));
    }
    replaceText(readerMarkdown);
  }
  function paint() {
    const source=input.value;
    const imageCount=(source.match(/!\[[^\]]*\]\(/g)||[]).length;
    const headingCount=new Set((source.match(/^## .+$/gm)||[])).size;
    const chapterCount=mdName?headingCount:printScope==='chapter'?Number(Boolean(printChapter)):
      printScope==='must'?chapters.filter(item=>item.must||item.summary).length:
      printScope==='wrong'?new Set(allQuizzes.filter(item=>quizResult(item)==='miss').map(item=>item.chapter)).size:chapters.length;
    const compact=source.replace(/!\[[^\]]*\]\([^\n]+\)/g,'').replace(/\s/g,'');
    metrics.replaceChildren(...[chapterCount+' 章',imageCount+' 张插图',[...compact].length.toLocaleString('zh-CN')+' 字']
      .map(text=>node('p',text)));
    const excerpt=plain(source.split('\n').slice(1).find(line=>line.trim()&&!line.startsWith('!'))||'');
    const empty=printScope==='wrong'&&chapterCount===0&&!mdName;
    digest.textContent=empty?'错题本还没有可导出的题目。':excerpt.slice(0,105);
    note.textContent=mdName||'可编辑当前范围，或选择本地笔记。';
    output.querySelectorAll('button').forEach(button=>{button.disabled=empty;});
  }
  async function load(file) {
    if (!file) return;
    if (!/\.(?:md|markdown)$/i.test(file.name)||file.size>16*1024*1024) {notice('请选择 16 MB 以内的 .md 笔记文件。');return;}
    try {mdName=readableSources(file.name);replaceText(await file.text());}
    catch {notice('无法读取所选文件。');}
  }
  picker.onchange=()=>{load(picker.files[0]);picker.value='';};
  drop.ondragover=event=>{event.preventDefault();drop.classList.add('active');};
  drop.ondragleave=()=>drop.classList.remove('active');
  drop.ondrop=event=>{event.preventDefault();drop.classList.remove('active');load(event.dataTransfer.files[0]);};
  drop.append(note,picker,row(button('选择 Markdown 文件',()=>picker.click()),
    button('恢复此范围默认内容',()=>{mdName='';update();})),input);
  advanced.append(drop);
  const actions=node('div','','export-format-grid');
  const formatSpecs=[
    ['docx','精装讲义 · Word','书宋首行缩进 2 字符 · 学术三线表',true],
    ['pdf','出版级讲义 · PDF 打印','中式双页排版 · 楷体眉注与易错框',false],
    ['pptx','复习提纲 · PPT','16:9 暖纸学术蓝演示幻灯片',false],
    ['md','笔记源码 · Markdown','带目录锚点与内嵌插图，适配笔记软件',false],
    ['txt','纯文本 · TXT','极简无格式考前速览纯文字稿',false]
  ];
  for (const [format,label,desc,isPrimary] of formatSpecs) {
    const btn=button('',async()=>{
      const name=(mdName.replace(/\.(?:md|markdown)$/i,'')||fileBase).replace(/[<>:"/\\|?*]/g,'_');
      const source=input.value;
      if (!source.trim()) {notice('请先输入要导出的内容。');return;}
      try {
        const blocks=format==='md'?null:markdown(source);
        if (format==='pdf') {await printDocument(blocks,name);return;}
        const blob=format==='docx'?wordPackage(await officeImages(blocks)):
          format==='pptx'?slidePackage(await officeImages(blocks),name):
          new Blob([format==='md'?markdownDocument(source):blocks.map(flattened).join('\n\n')],{type:'text/plain;charset=utf-8'});
        download(blob,name+'.'+format);
        notice('已生成 '+label+' 文件。');
      } catch (error) {notice(error.message||'导出未完成。');}
    },{id:'export-'+format,className:'export-format-btn'+(isPrimary?' primary':'')});
    btn.append(node('strong',label),node('small',desc));
    actions.append(btn);
  }
  output.append(node('h2','3. 精装讲义全格式导出'),
    node('p','全部格式均按上方所选范围实时排版生成，内嵌高清插图与中文书刊级段落缩进。','muted'),actions);
  root.append(scope,practice,preview,output,advanced);update();
}
function savePanel(root) {
  titleFor(root,labels.save);
  const storage=node('output',storageMessage,'panel save-status');
  storage.id='storage-status';
  const backupStatus=node('p','','muted');backupStatus.id='last-backup';
  root.append(storage,backupStatus);paintBackupTime();
  const transfer=node('section','','panel save-card');
  transfer.append(node('h2','换手机 / 换电脑接着学'));
  const steps=node('ol');
  for (const text of ['分享或下载进度备份文件。','把文件发到新设备。','在新设备打开本课总册，选这份文件恢复进度。']) steps.append(node('li',text));
  const input=node('input');
  input.type='file';input.accept='.json,.qimo.json,application/json';input.id='import-capsule';
  input.hidden=true;
  input.onchange=()=>{importCapsule(input.files[0]);input.value='';};
  transfer.append(steps,row(...(androidReader?[]:[button('系统分享',shareProgress,{id:'share-progress',className:'primary'})]),
    button(androidReader?'保存进度备份文件':'下载进度备份文件',saveCapsule,{id:'export-capsule'}),
    button('从备份文件恢复进度',()=>androidReader?androidReader.chooseProgress():input.click(),{id:'restore-capsule'})),input);
  const copy=node('section','','panel save-card');
  copy.append(node('h2','原文件自动覆盖（零启动器）'),
    node('p','无需任何启动器。首次点「开启自动覆盖」选一次当前总册 HTML 后，后续每次做题、标星、划重点、抽塔罗都会自动静默覆盖原文件。'),
    row(button('开启 / 立即覆盖原文件',saveCurrentHTML,{id:'save-current-copy',className:'primary'}),
      button('保存到桌面',saveHTML,{id:'save-copy'}),
      button('下载 HTML 副本',downloadHTMLCopy,{id:'download-html-copy'})));
  const local=capsuleControls('export-local-capsule');
  local.prepend(node('h2','电脑端自动同步到本地文件（进阶）'),
    node('p','选好文件后，每次更新进度都会自动写入这份文件。'));
  local.querySelector('#export-local-capsule').remove();
  const scenarios=node('div','','save-bento');
  scenarios.append(transfer,copy);if (!androidReader) scenarios.append(local);
  const danger=node('section','','panel save-card');
  danger.append(node('h2','开启新一轮刷题（清空本课记录）'),
    node('p','向右滑动到底可清空本课当前的答题、标星、高亮与上次位置（建议清空前先下载一份进度备份）。','muted'),
    glassSlideToConfirm({
      id:'reset-course-progress',
      label:'向右滑动清空本课记录',
      pendingLabel:'正在清空记录…',
      successLabel:'✓ 已清空，可重新开始',
      variant:'danger',
      resetAfter:2600,
      onConfirm:async()=>{
        await resetCourseStudyState();
        paintSavedStatus();
        notice('已清空本课学习记录。');
      }
    }));
  scenarios.append(danger);
  root.append(scenarios);
  capsuleStatus(capsuleMessage);
  paintSavedStatus();
}
function paintSavedStatus() {
  const status=by('storage-status');
  if (!status) return;
  const stars=Object.values(state.stars).filter(item=>item.value&&item.kind==='card').length;
  const highlights=Object.values(state.annotations).filter(item=>!item.deleted).length;
  const missed=Object.values(state.quizzes).filter(item=>item.value==='miss').length;
  status.textContent=storageMessage+' · '+stars+' 张标星闪卡 · '+highlights+' 处高亮 · '+missed+' 道错题';
}
function guide(root) {
  titleFor(root,labels.guide,'','guide');
  root.append(by('guide-template').content.cloneNode(true));
  for (const control of root.querySelectorAll('[data-guide-page]')) control.onclick=()=>selectPage(control.dataset.guidePage);
}
const panels={overview,study,cram:cramModule,quiz,formats:formatReview,cards:flash,map:knowledgeMap,memory,tarot:root=>window.__QIMO_TAROT_PANEL__?.(root),mfocus:root=>window.__QIMO_MOBILE_FOCUS_PANEL__?.(root),export:workshop,save:savePanel,guide,essay:essayZone};
function paintProgress() {
  const graded=course.chapters.filter(chapter=>!chapter.gallery);
  const learned=graded.filter(chapter=>mastery(chapter)==='mastered').length;
  by('topbar').style.setProperty('--mastered',learned*100/(graded.length||1)+'%');
}
function render() {
  document.body.classList.remove('print-document');
  showPanels();
  paintSidebar();
  paintBreadcrumb();
  paintProgress();
  closeAnnotationBar();hideSelectionActions();
  const content=by('content');
  content.replaceChildren();
  content.dataset.screen=screen;
  panels[screen](content);
  paintAnnotations();
  paintPictureLayers();
  paintReadingProgress();
}
"""
