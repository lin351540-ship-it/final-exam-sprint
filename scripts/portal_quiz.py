"""Offline assessment controls and exam-format review."""

JS = r"""
function orderNumberedDiagrams(questions) {
  const diagrams=questions.filter(item=>item.type==='识图题')
    .map(item=>({item,ordinal:Number(item.q.match(/^识图题\s*([1-9]\d*)\s*[:：]/)?.[1])}));
  if (diagrams.some(({ordinal})=>!Number.isSafeInteger(ordinal)) ||
      new Set(diagrams.map(({ordinal})=>ordinal)).size!==diagrams.length) return questions;
  diagrams.sort((a,b)=>a.ordinal-b.ordinal);
  let index=0;
  return questions.map(item=>item.type==='识图题'?diagrams[index++].item:item);
}
function quiz(root) {
  quizEvents.abort();quizEvents=new AbortController();
  titleFor(root,labels.quiz);
  root.append(pinnedMode([
    ['quiz-chapter-mode','按章节自测',()=>setQuizMode('chapter')],
    ['quiz-format-mode','按题型模拟',()=>setQuizMode('format')]
  ],quizMode==='chapter'?'quiz-chapter-mode':'quiz-format-mode','自测模拟方式'));
  const essays=Array.isArray(course.essay_zone)?course.essay_zone:course.essay_zone?.questions||course.essay_zone?.items||[];
  if (essays.length) root.append(row(button('压轴大题专区',()=>selectPage('essay'),{id:'essay-open'})));
  const blueprint=course.exam_type_resolution.question_types||[];
  if(quizMode!=='chapter'&&!blueprint.length) {
    paragraph(root,'题型尚未确认。可先按章节自测，确定题型后再做专项或仿真模拟。','muted');
    return;
  }
  if(quizMode!=='chapter') {
    const controls=row(button('单题型专项',()=>setQuizMode('format'),{id:'quiz-regular-types',pressed:quizMode==='format'}),
      button('全书仿真模拟卷',()=>makeMock(),{id:'quiz-mock',pressed:quizMode==='mock'}));
    if(quizMode==='mock') controls.append(button('重新抽题组卷',()=>makeMock(),{id:'quiz-mock-repeat'}),
      button('开启限时模拟',startTimedMock,{id:'quiz-mock-timer',disabled:!mockQuestions.length||Boolean(mockTimerIds)}));
    root.append(controls);
    if(quizMode==='mock'&&mockShortages.length) paragraph(root,'可用题量不足：'+mockShortages.join('、')+'。本卷仅从已有题库抽题。','muted');
  }
  const chapterChoices=course.chapters.filter(chapter=>chapter.quiz.length);
  const known=new Set(blueprint.map(item=>item.type));
  const byChapter=quizMode==='mock'?mockQuestions:quizMode==='format'?allQuizzes.filter(item=>known.has(item.type)):
    allQuizzes.filter(item=>quizUnit==='!high' ?
    chapterChoices.some(chapter=>chapter.high&&chapter.id===item.chapter) : !quizUnit||quizUnit===item.chapter);
  if (quizType&&!byChapter.some(item=>item.type===quizType)) quizType='';
  const ofType=byChapter.filter(item=>!quizType||item.type===quizType);
  const selected=ofType.filter(item=>quizStatus==='star' ? isStarred(item.id,'quiz') :
    quizStatus==='miss' ? quizResult(item)==='miss' : quizStatus==='new' ? !quizResult(item) : true);
  const controls=row();
  if(quizMode==='chapter') controls.append(options('quiz-unit','章节',[['','全部章节'],['!high','仅看高频章'],
      ...chapterChoices.map(chapter=>[chapter.id,chapter.title])],quizUnit,value=>{
      quizUnit=value;resetQuizFilter();render();by('quiz-unit').focus();
    }));
  if(quizMode!=='mock') controls.append(options('quiz-status','进度',
    [['','全部进度'],['miss','仅看错题'],['new','仅看未做'],['star','仅看已标星']],quizStatus,value=>{
      quizStatus=value;resetQuizFilter();render();by('quiz-status').focus();
    }));
  if(controls.children.length) root.append(controls);
  const types=row(), counts=new Map();
  for (const item of byChapter) counts.set(item.type,(counts.get(item.type)||0)+1);
  types.setAttribute('role','group');types.setAttribute('aria-label','题型筛选');
  for (const [index,type] of ['',...course.quizTypes].entries()) {
    if (quizMode==='mock'||(type&&!counts.has(type))) continue;
    const id='quiz-type-'+index;
    const control=button((type||'全部题型')+' '+(type?counts.get(type)||0:byChapter.length),()=>{
      quizType=type;resetQuizFilter();render();by(id).focus();
    },{id,className:'qtype-pill',pressed:type===quizType});
    control.dataset.type=type;
    types.append(control);
  }
  const stats=node('div','','quiz-stats');
  const activeLabel=node('strong'),meter=node('progress');
  const preview=node('output','','muted');preview.id='quiz-preview-score';
  meter.setAttribute('aria-label','答题进度');
  const queue=retryQuestions?ofType.filter(item=>retryQuestions.has(item.id)):selected;
  const cards=queue.map((item,index)=>makeQuestion(item,index));
  const dots=row();
  dots.classList.add('quiz-numbers');
  dots.setAttribute('aria-label','题号与作答进度');
  const dotButtons=queue.map((item,index)=>{
    const control=button(String(index+1),()=>{cards[index].scrollIntoView({block:'start'});focusNavigation(cards[index]);});
    dots.append(control);
    return control;
  });
  const sheet=node('section','','panel quiz-sheet');
  sheet.id='quiz-score';
  sheet.setAttribute('aria-live','polite');
  function paint() {
    const answered=queue.filter(item=>attempts.has(item.id)||hasDraft(item)).length;
    activeLabel.textContent='已答 '+answered+' / '+queue.length+' 题';
    meter.max=queue.length||1;meter.value=answered;
    const tracked=queue.filter(item=>attempts.has(item.id)||writtenMarks.has(item.id));
    const points=tracked.reduce((sum,item)=>sum+(attempts.get(item.id)?.score??scoreMarks(writtenMarks.get(item.id))),0);
    preview.textContent=tracked.length?'当前得分 '+points.toFixed(1)+' / '+tracked.length:'';
    stats.replaceChildren(...[
      '已答 '+ofType.filter(quizResult).length,
      '答对 '+ofType.filter(item=>quizResult(item)==='pass').length,
      '错题待复盘 '+ofType.filter(item=>quizResult(item)==='miss').length,
      '已标星 '+ofType.filter(item=>isStarred(item.id,'quiz')).length,
      '当前 '+queue.length+' 题'
    ].map(part=>node('span',part)));
    queue.forEach((item,i)=>{
      const grade=attempts.get(item.id);
      const status=grade ? grade.status : hasDraft(item) ? 'answered' : 'new';
      dotButtons[i].dataset.status=status;
      dotButtons[i].setAttribute('aria-label','第 '+(i+1)+' 题，'+
        ({pass:'答对',miss:'待复盘',answered:'已作答',new:'未作答'})[status]);
    });
    if (submitted) {
      const graded=queue.map(item=>attempts.get(item.id)).filter(Boolean);
      const correct=graded.filter(grade=>grade.status==='pass').length;
      const breakdown=new Map();
      let score=0,maxScore=0;
      for (const item of queue) {
        const grade=attempts.get(item.id);
        if (!grade) continue;
        const tally=breakdown.get(item.type)||{correct:0,total:0,score:0,maxScore:0};
        const points=quizMode==='mock'?(mockWeights.get(item.id)??1):1;
        tally.correct+=grade.status==='pass';tally.total++;
        tally.score+=grade.score*points;tally.maxScore+=points;
        score+=grade.score*points;maxScore+=points;
        breakdown.set(item.type,tally);
      }
      const detail=[...breakdown].map(([kind,tally])=>kind+' '+tally.correct+'/'+tally.total+
        (quizMode==='mock'?'（'+tally.score.toFixed(1)+'/'+tally.maxScore.toFixed(1)+' 分）':'')).join(' · ');
      sheet.replaceChildren(node('h2','交卷成绩单'),node('p',
        '得分 '+score.toFixed(1)+' / '+Number(maxScore.toFixed(1))+' · 正确率 '+
        (graded.length?Math.round(100*correct/graded.length):0)+'%'), node('p',detail));
      if (queue.length!==graded.length) paragraph(sheet,'另有 '+(queue.length-graded.length)+' 题需要自行核对，未计入自动成绩。','muted');
    }
    sheet.hidden=!submitted;
  }
  const reset=(items,onlyWrong)=>{
    retryQuestions=onlyWrong?new Set(items.map(item=>item.id)):null;
    for (const item of items) {quizNotes.delete(item.id);attempts.delete(item.id);writtenMarks.delete(item.id);}
    submitted=false;render();focusNavigation(by('quiz-submit'));
  };
  const submit=glassSlideToConfirm({
    id:'quiz-submit',
    label:'向右滑动交卷并自动批改',
    pendingLabel:'正在批改全卷…',
    successLabel:'✓ 已交卷并生成成绩单',
    disabled:!queue.length,
    onConfirm:()=>{
      if(mockTimerIds&&quizMode==='mock'){mockTimerIds=null;resetTimer();}
      submitQuestions(queue);
      render();focusNavigation(by('quiz-score'));
    }
  });
  const wrong=queue.filter(item=>quizResult(item)==='miss');
  const dock=node('section','','quiz-progress-dock');
  dock.append(row(activeLabel,preview),meter,dots);
  root.append(types,stats,dock);
  sheet.tabIndex=-1;
  if (!queue.length) paragraph(root,'当前筛选下没有题目。','muted');
  root.append(...cards,row(submit,button('只重做错题',()=>reset(wrong,true),{id:'quiz-retry',disabled:!wrong.length}),
    button('重新作答',()=>reset(selected,false),{id:'quiz-reset',disabled:!selected.length})),sheet);
  root.addEventListener('input',paint,{signal:quizEvents.signal});
  root.addEventListener('change',paint,{signal:quizEvents.signal});
  paint();
  const sizeDock=()=>root.style.setProperty('--quiz-dock-height',dock.offsetHeight+'px');
  const dockObserver=new ResizeObserver(sizeDock);
  sizeDock();
  dockObserver.observe(dock);
  quizEvents.signal.addEventListener('abort',()=>{dockObserver.disconnect();root.style.removeProperty('--quiz-dock-height');});
}

const attempts=new Map(), writtenMarks=new Map();
let quizMode='chapter',mockQuestions=[],mockShortages=[],mockWeights=new Map(),mockTimerIds=null;
function setQuizMode(next) {
  quizMode=next;quizType='';quizStatus='';resetQuizFilter();render();
  by(next==='chapter'?'quiz-chapter-mode':'quiz-format-mode')?.focus();
}
function makeMock() {
  if(mockTimerIds){mockTimerIds=null;resetTimer();}
  const keys=new Set(),questions=[],shortages=[];
  mockWeights=new Map();
  for(const type of course.exam_type_resolution.question_types||[]) {
    const eligible=allQuizzes.filter(item=>item.type===type.type&&
      (course.authoredExamBank?!item.generated:item.spec.kind!=='review'));
    const preferred=new Set(type.target_chapters||[]);
    const candidates=eligible.map(item=>{
      const chapter=course.chapters.find(row=>row.id===item.chapter);
      return {item,rank:(preferred.has(chapter?.unit)||preferred.has(chapter?.id)?0:1)+Math.random()};
    }).sort((a,b)=>a.rank-b.rank).map(row=>row.item);
    const count=type.count||candidates.length||1;
    const selected=candidates.filter(item=>!keys.has(item.id)).slice(0,count);
    if(selected.length<count) shortages.push(type.type+' '+selected.length+'/'+count);
    const perQuestion=type.points?type.points/count:1;
    for(const item of selected){keys.add(item.id);questions.push(item);mockWeights.set(item.id,perQuestion);}
  }
  for(const item of questions){quizNotes.delete(item.id);attempts.delete(item.id);writtenMarks.delete(item.id);}
  mockQuestions=questions;mockShortages=shortages;
  setQuizMode('mock');
  by('quiz-mock')?.focus();
}
function submitQuestions(questions){
  for(const item of questions) if(!attempts.has(item.id)&&item.spec.kind!=='review') gradeQuestion(item,null,false);
  saveQuizProgress();submitted=true;
}
function startTimedMock(){
  if(!mockQuestions.length||mockTimerIds)return;
  if(timerDeadline){notice('请先暂停正在运行的计时，再开始限时模拟。');return;}
  mockTimerIds=mockQuestions.slice();
  timerPhase='focus';timerRemaining=null;
  unlockTimerTone();timerDeadline=Date.now()+timerTarget();tickTimer();
  notice('限时模拟已开始，到点自动交卷。');
  render();
}
function finishTimedMock(){
  if(!mockTimerIds)return false;
  const queue=mockTimerIds;mockTimerIds=null;
  submitQuestions(queue);
  if(screen==='quiz'&&quizMode==='mock'){render();focusNavigation(by('quiz-score'));}
  return true;
}
let retryQuestions=null, submitted=false, quizEvents=new AbortController(), selectedFormat='';
function resetQuizFilter() {retryQuestions=null;submitted=false;}
const normalizeAnswer=value=>plain(value??'').normalize('NFKC').toLowerCase().replace(/[\p{P}\s]/gu,'');
function hasDraft(item) {
  return writtenMarks.has(item.id)||[quizNotes.get(item.id)].flat().some(value=>typeof value==='string'&&value.trim());
}
const scoreMarks=checks=>checks?.length?checks.filter(Boolean).length/checks.length:0;
function keywordMarks(spec,draft) {
  const actual=normalizeAnswer(draft);
  return spec.points.map(points=>points.some(point=>{
    const expected=normalizeAnswer(point);
    return Boolean(expected)&&actual.includes(expected);
  }));
}
function gradeQuestion(item,manual,persistNow=true) {
  const spec=item.spec, draft=quizNotes.get(item.id), prior=attempts.get(item.id);
  const checks=[];
  if (spec.kind==='single'||spec.kind==='multiple')
    checks.push(Array.isArray(draft)&&draft.length===spec.correct.length&&spec.correct.every(choice=>draft.includes(choice)));
  else if (spec.kind==='fill')
    checks.push(...spec.blanks.map((answers,index)=>{
      const actual=normalizeAnswer(draft?.[index]);
      return Boolean(actual)&&answers.some(answer=>normalizeAnswer(answer)===actual);
    }));
  else if (spec.kind==='written')
    checks.push(...(writtenMarks.get(item.id)||keywordMarks(spec,draft)));
  if (!checks.length&&!manual) return;
  const score=manual ? (manual==='pass'?1:0) : scoreMarks(checks);
  const status=manual||(score===1?'pass':'miss');
  const grade={score,status,checks:manual&&prior?prior.checks:checks};
  attempts.set(item.id,grade);
  rateQuiz(item,status,score,persistNow);
}
function makeQuestion(item,index) {
  const panel=node('article','','panel quiz-card'), grade=attempts.get(item.id), spec=item.spec;
  panel.id='question-'+item.id;panel.tabIndex=-1;
  const badge=node('small',item.type,'qtype-pill');
  badge.dataset.type=item.type;
  const image=item.picture?figure(item.picture.id,item.picture):null;
  const head=image?node('div','','quiz-question-head'):panel;
  const response=image?node('div','','quiz-response'):panel;
  head.append(row(node('small','第 '+(index+1)+' 题'),node('small',chapterTitle(item.chapter),'flash-chapter'),
    badge,cited(item.source,item.sourceRef)),node('h2',item.q.replace(/\r?\n\s*[A-HＡ-Ｈ]\s*[.．、:：)）][\s\S]*$/,'')));
  if (image) {
    panel.classList.add('quiz-diagram-layout');
    image.classList.add('quiz-figure');
    image.querySelector('.picture-tools').prepend(node('small','课堂原图'));
    panel.append(head,image,response);
  }
  const draft=quizNotes.get(item.id);
  const inputs=node('fieldset','','quiz-inputs');
  const update=(fn,target=panel.id)=>{fn();render();focusNavigation(by(target)||by('quiz-status'));};
  inputs.append(node('legend',spec.kind==='multiple'?'可选择多项':spec.kind==='single'?'选择一项':'写下你的答案'));
  if (spec.kind==='single'||spec.kind==='multiple') {
    for (const [i,choice] of spec.options.entries()) {
      const label=node('label','','quiz-option'), input=node('input');
      input.type=spec.kind==='multiple'?'checkbox':'radio';
      input.name=item.id;input.id='option-'+item.id+'-'+i;input.value=choice.id;
      input.checked=draft?.includes(choice.id)||false;input.disabled=Boolean(grade);
      if (grade&&spec.correct.includes(choice.id)) label.dataset.verdict='pass';
      else if (grade&&input.checked) label.dataset.verdict='miss';
      input.onchange=()=>{
        quizNotes.set(item.id,[...inputs.querySelectorAll('input:checked')].map(control=>control.value));
        if (spec.kind==='single') update(()=>gradeQuestion(item));
      };
      label.append(input,node('span',(['T','F'].includes(choice.id)?'':choice.id+' · ')+choice.text));
      inputs.append(label);
    }
  } else if (spec.kind==='fill') {
    for (const [i,answers] of spec.blanks.entries()) {
      const label=node('label','','quiz-blank'), input=node('input');
      input.type='text';input.value=draft?.[i]||'';input.readOnly=Boolean(grade);
      input.oninput=()=>{
        quizNotes.set(item.id,[...inputs.querySelectorAll('input')].map(control=>control.value));
      };
      label.append(node('span','第 '+(i+1)+' 空'),input);
      if (grade) label.append(node('span',(grade.checks[i]?'✓ 正确 · ':'✗ 待复盘 · ')+'参考：'+answers.join(' / '),
        grade.checks[i]?'quiz-correct':'quiz-incorrect'));
      inputs.append(label);
    }
  } else {
    const field=node('textarea');
    field.setAttribute('aria-label','第 '+(index+1)+' 题的作答');
    field.rows=3;field.value=typeof draft==='string'?draft:'';
    field.readOnly=Boolean(grade);field.oninput=()=>quizNotes.set(item.id,field.value);
    inputs.append(field);
  }
  response.append(inputs);
  if (spec.kind==='written'&&spec.points.length) {
    const rubric=node('details','','quiz-rubric');
    rubric.open=openQuizDetails.has(item.id+'-rubric')||writtenMarks.has(item.id);
    rubric.ontoggle=()=>{if(rubric.open)openQuizDetails.add(item.id+'-rubric');else openQuizDetails.delete(item.id+'-rubric');};
    rubric.append(node('summary','逐条勾选采分点自评'));
    const checks=writtenMarks.get(item.id)||grade?.checks||keywordMarks(spec,draft);
    const points=node('fieldset'), result=node('output','','muted');
    points.append(node('legend','自评清单'));
    for (const [i,words] of spec.points.entries()) {
      const field=node('label','','row'), tick=node('input');
      tick.type='checkbox';tick.checked=checks[i];tick.id='rubric-'+item.id+'-'+i;
      tick.onchange=()=>{
        const values=[...points.querySelectorAll('input')].map(item=>item.checked);
        writtenMarks.set(item.id,values);
        if (attempts.has(item.id)) update(()=>gradeQuestion(item),tick.id);
        else result.textContent='自评得分 '+scoreMarks(values).toFixed(2)+' / 1';
      };
      field.append(tick,node('span',words[0]));points.append(field);
    }
    result.textContent='自评得分 '+scoreMarks(checks).toFixed(2)+' / 1';
    rubric.append(points,result);response.append(rubric);
  }
  if (item.hint&&!grade) response.append(quizDetails(item.id+'-hint','查看提示',item.hint));
  if (grade) {
    const verdict=node('section','','quiz-feedback');
    verdict.dataset.verdict=grade.status;
    verdict.append(node('h3',grade.status==='pass'?'✓ 回答正确':'✗ 待复盘'));
    if (spec.kind==='written'&&grade.checks.length) {
      const hits=spec.points.filter((_,i)=>grade.checks[i]).map(point=>point[0]);
      const missing=spec.points.filter((_,i)=>!grade.checks[i]).map(point=>point[0]);
      paragraph(verdict,'已答出要点 '+hits.length+'/'+spec.points.length+(hits.length?' · '+hits.join('、'):''),'quiz-hits');
      if (missing.length) paragraph(verdict,'漏答采分点 · '+missing.join('、'),'quiz-incorrect');
    }
    if (item.a) paragraph(verdict,'参考答案：'+item.a);
    if (item.explanation||item.hint) paragraph(verdict,'解析：'+(item.explanation||item.hint));
    verdict.append(button(item.anchor?'回看对应小节':'回看本章正文',()=>{
      view='full';selectPage('study',{id:item.chapter,point:item.anchor});
    }));
    response.append(verdict);
  } else if (spec.kind==='review') {
    paragraph(response,'这题的资料缺少可自动核对的答案。可对照参考答案后自行标记。','muted');
    if (item.a) response.append(quizDetails(item.id+'-answer','展开参考答案',item.a));
  }
  const controls=row();
  if (!grade&&spec.kind!=='review') controls.append(button('提交本题',()=>update(()=>gradeQuestion(item)),
    {id:'submit-'+item.id}));
  if (spec.kind==='review'||(grade&&spec.kind==='written')) {
    controls.append(button('我已答到',()=>update(()=>gradeQuestion(item,'pass')),{id:'pass-'+item.id}),
      button('记入错题',()=>update(()=>gradeQuestion(item,'miss')),{id:'miss-'+item.id}));
  }
  controls.append(starButton(item.id,'quiz',value=>update(()=>change('stars',item.id,{value,kind:'quiz'}),'star-'+item.id),'star-'+item.id),
    button('问 AI 这题',()=>ask({id:item.chapter,kind:'题目',excerpt:[item.q,...(item.spec?.options||[]).map(option=>option.id+'. '+option.text),[draft].flat().join('、')].filter(Boolean).join('\n')})));
  response.append(controls);
  return panel;
}

function formatReview(root) {
  titleFor(root,'按题型考前速记');
  root.append(cramControls('memory-formats'));
  const groups=course.cram_by_type;
  if(!groups.length) {
    paragraph(root,'还未确定考什么题型，可先按章节顺序突击。','muted');
    root.append(cloakToggle());
    appendSprintAid(root);
    return;
  }
  const rawLabel=course.exam_type_resolution.source_label;
  const label=rawLabel;
  if(label) root.append(node('span','来源：'+label,'type-origin'));
  root.append(row(cloakToggle()));
  const tabs=row();
  tabs.classList.add('tabs');
  for (const name of ['',...groups.map(group=>group.type)]) {
    const group=groups.find(entry=>entry.type===name);
    const tab=button(group?name+' '+group.count:'全部题型',()=>{selectedFormat=name;render();},
      {pressed:selectedFormat===name,className:'format-tab'});
    tab.dataset.type=name;
    tabs.append(tab);
  }
  root.append(tabs);
  for (const group of groups) {
    if (selectedFormat&&selectedFormat!==group.type) continue;
    const panel=node('section','','panel format-review');
    if (cloakMode) panel.classList.add('cloak-mode');
    panel.append(node('h2',group.type+' '+group.count));
    if(group.focus) paragraph(panel,group.focus,'muted');
    if(group.samples?.length) paragraph(panel,'预测方向：'+group.samples.join('、'),'muted');
    if (!group.items.length) paragraph(panel,'资料列出了这类题型，尚未附示例或答案。','muted');
    const entries=group.type==='识图题'?orderNumberedDiagrams(group.items):group.items;
    for (const item of entries) {
      const line=node('article','','format-item'), id=checkId('format','note',group.type,item.q);
      line.append(node('h3',item.q));
      if (item.picture) {
        const illustration=figure(item.picture.id,item.picture);
        if (illustration) line.append(illustration);
      }
      if (!appendRecall(line,item)) {
        if (item.a) studyLines(line,item.a.split('\n').map(text=>(item.reference_only?'复习要点：':'采分点：')+text).join('\n'));
        else paragraph(line,'资料未附参考答案。','muted');
        if (item.source) line.append(cited(item.source));
      }
      const saved=Boolean(state.receipts[id]&&!state.receipts[id].deleted);
      line.append(button(saved?'★ 已加入复习重点':'☆ 加入复习重点',()=>{
        change('receipts',id,saved?{deleted:true}:{raw:item.q+'\n'+item.a,conclusion:item.q+'\n'+item.a,
          unit:item.chapter,provider:'按题型速记'});
        render();
      },{pressed:saved}));
      panel.append(line);
    }
    if (group.sources.length) paragraph(panel,'题型来源 · '+group.sources.join('、'),'muted');
    root.append(panel);
  }
  appendSprintAid(root);
}
"""
