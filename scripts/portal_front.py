"""Study entry, local exam countdown, and evidence-based recall."""
JS = r"""
const routeSteps={
  deep:['从第一章开始，按小节读正文和插图。','读完做章节自测，把不熟的题留到错题本。','用闪卡复习，再回到原文查漏。'],
  crash:course.crashOverview.steps,
  quick:['逐条遮住考前要点，先自己背，再揭晓。','切到按题型速记，补做薄弱题型。','用限时模拟检验，最后重做错题。']
};
// The v6.0 progress format accepts only deep and quick. Keep the new radio choice
// local to this book, while resume still travels with the existing zero bookmark.
const crashRouteKey=storageKey+':crash-route';
let crashSelected=readLocal(crashRouteKey)===true;
function startRoute() {
  if (crashSelected) {selectTopic('zero');return;}
  if (state.preferences.studyRoute?.value==='quick') {selectPage('cram');return;}
  const chapter=course.chapters.find(row=>!row.gallery&&!row.pending)||course.chapters.find(row=>!row.gallery);
  view='full';
  selectPage('study',chapter?{id:chapter.id,point:chapter.full.length?'point-0':''}:{});
}
function studyEntry() {
  const hero=node('section','','hero study-entry'), intro=node('div','','hero-intro');
  const eyebrow=course.has_teacher_audio?'老师课堂录音 · 复习重点':
    course.has_teacher_highlights?'老师划重点':'期末复习总册';
  intro.append(node('p',eyebrow,'hero-eyebrow'));
  titleFor(intro,course.course,course.subtitle||'以任课老师课件、教材和课堂口径为准。');
  const form=node('fieldset','','entry-paths'),legend=node('legend','选一条学习路线');
  const steps=node('ol','','entry-steps');
  function paintSteps(key) {steps.replaceChildren(...routeSteps[key].map(text=>node('li',text)));}
  form.append(legend);
  const choices=node('div','','entry-choices');
  const saved=crashSelected?'crash':state.preferences.studyRoute?.value||'deep';
  for (const [key,title] of [['deep','详细学习'],['crash','速成学习'],['quick','考前突击']]) {
    const choice=node('div','','entry-choice'), input=node('input'), label=node('label',title);
    input.type='radio';input.name='study-path';input.id='study-path-'+key;input.value=key;
    input.checked=key===saved;label.htmlFor=input.id;
    input.onchange=()=>{
      crashSelected=key==='crash';
      setLocal(crashRouteKey,crashSelected);
      if (!crashSelected) change('preferences','studyRoute',{value:key});
      paintSteps(key);
    };
    choice.append(input,label);choices.append(choice);
  }
  form.append(choices,steps);paintSteps(saved);
  const primary=button('开始学习',startRoute,{id:'start-study',className:'primary'});
  const resume=button('继续上次学习',continueStudy,{id:'continue-study'});
  resume.hidden=!validResume();
  intro.append(form,row(primary,resume,highToggle()));
  hero.append(intro,statsPanel());
  return hero;
}
function studyMetrics() {
  const counts=node('dl','','entry-metrics');
  for (const [name,n] of [['章',course.chapters.filter(ch=>!ch.gallery).length],['张闪卡',course.cards.length],['道章节题',allQuizzes.length]]) {
    const item=node('div');item.append(node('dd',String(n)),node('dt',name));counts.append(item);
  }
  return counts;
}
function examDeadline(date,time) {
  if (calendarDay(date)===null) return null;
  const value=new Date(date+'T'+(time||'23:59')+':'+(time?'00':'59'));
  return Number.isFinite(+value)?+value:null;
}
function countdown(now=Date.now()) {
  const clock=by('exam-clock');
  if (!clock) return;
  const date=state.preferences.examDate?.value??course.examDate??'';
  const deadline=examDeadline(date,state.preferences.examTime?.value||'');
  const seconds=deadline===null?null:Math.max(0,Math.ceil((deadline-now)/1000));
  clock.hidden=seconds===null;
  by('exam-planner').dataset.scheduled=String(seconds!==null);
  by('exam-ended').hidden=seconds!==0;
  const caption=by('exam-settings-toggle');
  const label=seconds===null?'设置考试时间':'修改考试时间';
  if (caption.textContent!==label) caption.textContent=label;
  if (seconds===null) return;
  [Math.floor(seconds/86400),Math.floor(seconds/3600)%24,Math.floor(seconds/60)%60,seconds%60]
    .forEach((n,i)=>{const part=clock.children[i].firstElementChild, value=String(n).padStart(2,'0');
      if (part.textContent!==value) part.textContent=value;});
}
function examPlanner() {
  const section=node('section','','exam-planner'),head=node('h2','距考试'),clock=node('div','','exam-clock');
  section.id='exam-planner';
  clock.id='exam-clock';clock.setAttribute('role','timer');
  for (const unit of ['天','小时','分钟','秒']) {
    const pair=node('div');pair.append(node('strong'),node('span',unit));clock.append(pair);
  }
  const end=node('p','考试时间已到','exam-ended');end.id='exam-ended';end.hidden=true;
  const settings=node('details','','exam-settings'),caption=node('summary');
  caption.id='exam-settings-toggle';
  const controls=node('div','','exam-controls');
  const fields=[];
  for (const [key,type,label,fallback] of [['examDate','date','考试日期',course.examDate||''],['examTime','time','考试时间','']]) {
    const field=node('div'), id=type==='date'?'exam-date':'exam-time';
    const caption=node('label',label),input=node('input');
    input.id=id;caption.htmlFor=id;input.type=type;input.value=state.preferences[key]?.value??fallback;
    input.onchange=()=>{change('preferences',key,{value:input.value});countdown();};
    fields.push(input);field.append(caption,input);controls.append(field);
  }
  controls.append(button('清除',()=>{
    for (const input of fields) input.value='';
    setPreferences({examDate:'',examTime:''});countdown();
    settings.open=false;caption.focus();
  }));
  const help=node('p','按这台设备的当地时间计算。只选日期时，倒计时到当天结束。','muted exam-hint');
  settings.append(caption,controls,help);
  section.append(head,clock,end,settings);
  return section;
}
setInterval(countdown,1000);
document.addEventListener('visibilitychange',()=>countdown());
addEventListener('pageshow',()=>countdown());
addEventListener('focus',()=>countdown());

function recallAssessment(root) {
  const bundle=course.examRecall||{};
  const explicit=bundle.teacher||[];
  const inferred=bundle.textbook||[];
  const rows=explicit.length?explicit:inferred;
  const panel=node('section','','exam-recall');
  if (!rows.length) {
    panel.append(node('p','暂无可核对的教师点名或教材要点。可继续按题型速记或做自测。','muted'));
    root.append(panel);return;
  }
  const bar=node('div','','recall-toolbar');
  const note=node('p',explicit.length?'教师点名与课堂考纲。各条沿用资料里的范围、重点和不考表述，并附出处。':'以下由于并无来源，以下由根据教材内容推测',
    explicit.length?'recall-provenance':'recall-provenance recall-inferred');
  const actions=row(button('全部遮住',()=>{for(const it of items.querySelectorAll('details')) it.open=false;}),
    button('全部揭晓',()=>{for(const it of items.querySelectorAll('details')) it.open=true;},{className:'primary'}));
  bar.append(note,actions);
  const items=node('div','','recall-items');
  let group='';
  for (const item of rows) {
    if (item.group && item.group!==group) {
      group=item.group;
      items.append(node('h3',group,'recall-group'));
    }
    if (item.note||item.always) {
      const context=node('div','',item.always?'recall-exclusion':'recall-context');
      context.append(node('p',item.answer,'recall-note'),node('p',item.source,'muted recall-note-source'));
      items.append(context);
      continue;
    }
    const detail=node('details','','recall-item'), summary=node('summary');
    summary.append(node('span',item.title,'recall-title'),node('span','揭晓','recall-action'));
    const body=node('div','','recall-body');
    const ans=node('p','','recall-answer');
    appendStudyLine(ans,item.answer);
    body.append(ans);
    if (item.solution) {
      const sol=node('p','','recall-solution');
      appendStudyLine(sol,item.solution);
      body.append(sol);
    }
    body.append(node('p',item.source,'muted recall-source'));
    if (item.quote) body.append(node('blockquote',item.quote));
    detail.append(summary,body);
    detail.ontoggle=()=>{summary.lastElementChild.textContent=detail.open?'遮住':'揭晓';};
    if (item.picture&&course.pictures[item.picture]?.src) {
      const figure=node('figure','','recall-figure'),img=node('img');
      img.src=course.pictures[item.picture].src;img.alt=item.pictureLabel;img.loading='lazy';
      figure.append(img,node('figcaption',item.pictureLabel,'muted'));
      items.append(figure);
    }
    items.append(detail);
  }
  panel.append(bar,items);
  root.append(panel);
}
"""
CSS = """
/* Style C (v5.3) paper & Linear midnight surfaces + restrained frosted glass & micro-motion */
:root{
  --glass-topbar:color-mix(in srgb,var(--paper) 84%,transparent);
  --glass-frost:color-mix(in srgb,var(--surface) 84%,transparent);
  --glass-drawer:color-mix(in srgb,var(--surface) 94%,transparent);
  --glass-ring:color-mix(in srgb,var(--line) 88%,transparent);
}
:root[data-theme=dark]{
  --glass-topbar:color-mix(in srgb,var(--paper) 84%,transparent);
  --glass-frost:color-mix(in srgb,var(--surface) 82%,transparent);
  --glass-drawer:color-mix(in srgb,var(--surface) 92%,transparent);
  --glass-ring:rgba(255,255,255,.10);
}
#topbar{
  background:var(--glass-topbar);
  backdrop-filter:blur(16px) saturate(140%);
  -webkit-backdrop-filter:blur(16px) saturate(140%);
  border-bottom:1px solid var(--glass-ring);
}
#ai-drawer,#annotation-tools,#highlight-selection,dialog,#save-result,#undo-toast{
  background:var(--glass-frost);
  backdrop-filter:blur(16px) saturate(140%);
  -webkit-backdrop-filter:blur(16px) saturate(140%);
}
#ai-drawer{background:var(--glass-drawer)}
#ai-drawer>.panel-head{
  position:relative;flex:none;
  background:var(--glass-drawer);
  backdrop-filter:blur(14px);
  -webkit-backdrop-filter:blur(14px);
  padding:11px 16px;
}
#breadcrumb{background:transparent;border:0;box-shadow:none;backdrop-filter:none;padding:0}
#topbar #save-desktop{
  background:transparent;border:1px solid transparent;color:var(--ink-2);font-weight:600;
}
#topbar #save-desktop:hover{background:var(--sub);color:var(--ink);border-color:var(--line)}
#content[data-screen=overview]{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr);gap:20px}
#content[data-screen=overview]>:is(.exam-planner,.hero,.primary-modules){grid-column:1/-1}
.exam-planner{
  display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px 22px;
  padding:14px 20px;border:1px solid var(--glass-ring);border-radius:var(--panel-radius);
  background:var(--glass-frost);backdrop-filter:blur(16px) saturate(140%);
  -webkit-backdrop-filter:blur(16px) saturate(140%);
  box-shadow:var(--shadow);
}
.exam-planner[data-scheduled=false]{
  padding:2px 0 0;border:0;border-radius:0;background:transparent;
  backdrop-filter:none;-webkit-backdrop-filter:none;box-shadow:none;
}
.exam-planner[data-scheduled=false] h2{display:none}
.exam-planner h2{
  margin:0;font:600 .86rem var(--font-sans);color:var(--muted);letter-spacing:.08em;
}
.exam-clock:not([hidden]){
  display:inline-grid;grid-template-columns:repeat(4,minmax(0,auto));gap:4px clamp(14px,2vw,24px);
  align-items:baseline;flex:0 1 auto;
}
.exam-clock div{
  display:flex;align-items:baseline;gap:4px;
  padding-inline-start:clamp(10px,2vw,22px);border-inline-start:1px solid var(--line);
}
.exam-clock div:first-child{padding-inline-start:0;border:0}
.exam-clock strong{
  color:var(--accent);
  font:700 clamp(1.65rem,3.6vw,2.75rem)/1.05 var(--font-serif);
  font-variant-numeric:tabular-nums;letter-spacing:-.03em;white-space:nowrap;
}
.exam-clock span,.exam-hint{color:var(--muted);font-size:.86rem}
.exam-ended{font-weight:700;color:var(--red);margin:0}
.exam-settings{margin-inline-start:auto}
.exam-planner[data-scheduled=false] .exam-settings{margin-inline-start:0}
.exam-settings summary{
  color:var(--link);font-weight:600;cursor:pointer;padding:4px 10px;min-height:34px;
  border-radius:999px;display:inline-flex;align-items:center;gap:5px;
  background:var(--wash);list-style:none;font-size:.86rem;
}
.exam-settings summary::-webkit-details-marker{display:none}
.exam-settings summary::before{content:'⏱';font-size:.9em}
.exam-settings[open]{width:100%;padding-top:10px;border-top:1px solid var(--line);margin-top:4px}
.exam-planner[data-scheduled=false] .exam-settings[open]{
  padding:14px 16px;border:1px solid var(--line);border-radius:var(--panel-radius);
  background:var(--glass-frost);backdrop-filter:blur(14px);box-shadow:var(--shadow);
}
.exam-settings[open] summary{margin-bottom:10px}
.exam-controls{display:flex;align-items:end;gap:10px;flex-wrap:wrap}
.exam-controls>div{display:grid;gap:3px;min-width:0}
.exam-controls label{font-size:.84rem;color:var(--muted)}
.exam-controls input{max-width:100%;color:var(--ink);background:var(--surface);min-height:38px}
.exam-controls button{min-height:38px}
.exam-hint{margin:8px 0 0}

/* Hero study path selector (borderless editorial control inside Style C Hero) */
.entry-paths{
  border:0;padding:10px 0 2px;margin:2px 0 0;min-inline-size:0;width:100%;max-width:36rem;
  border-top:1px solid var(--line);background:transparent;
}
.entry-paths legend{
  float:left;width:100%;padding:0;margin:0 0 8px;
  font:650 .95rem/1.4 var(--font-sans);color:var(--ink);
}
.entry-choices{
  clear:both;display:inline-grid;grid-template-columns:repeat(3,minmax(0,1fr));
  gap:4px;padding:3px;border-radius:10px;background:var(--sub);border:1px solid var(--line);
  width:min(100%,32rem);
}
.entry-choice{
  display:flex;align-items:center;position:relative;border-radius:8px;
  border:1px solid transparent;background:transparent;
}
.entry-choice:has(input:checked){
  background:var(--surface);border-color:color-mix(in srgb,var(--accent) 40%,var(--line));
  box-shadow:var(--shadow-soft);
}
.entry-choice input{margin-inline:10px 0;accent-color:var(--accent);min-height:0;width:15px;height:15px}
.entry-choice label{
  padding:6px 10px 6px 7px;flex:1;cursor:pointer;font-weight:650;font-size:.9rem;color:var(--ink-2);
}
.entry-choice:has(input:checked) label{color:var(--link)}
.entry-steps{
  margin:9px 0 0;padding-inline-start:1.35em;color:var(--ink-2);
  font-size:.88rem;line-height:1.58;display:grid;gap:2px;
}
.entry-steps li::marker{color:var(--accent);font-weight:700}

/* Use the active discipline palette, with red reserved for short recall cues. */
#content .primary-modules{grid-template-columns:repeat(2,minmax(0,1fr))}
@container (min-width:980px){
  #content .primary-modules{grid-template-columns:repeat(4,minmax(0,1fr))}
}
@container (max-width:620px){
  #content .primary-modules{gap:8px}
  #content .primary-modules .module-entry{padding:12px;display:flex;flex-direction:column;align-items:flex-start;gap:6px}
  #content .primary-modules .module-title{font-size:1rem}
  #content .module-entry small{flex:1}
  .entry-choice input{margin-inline:5px 0;width:13px;flex-shrink:0}
  .entry-choice label{display:flex;align-items:center;padding:6px 2px 6px 4px;font-size:.85rem}
}
@container (max-width:350px){
  .entry-choices{grid-template-columns:1fr}
}
.crash-overview,.crash-skeleton-list{display:grid;gap:14px;grid-template-columns:minmax(0,1fr)}
@container (min-width:740px){
  .crash-overview{grid-template-columns:repeat(2,minmax(0,1fr))}
}
.crash-overview .topic-chapter{display:flex;flex-direction:column;align-items:stretch;gap:10px}
.crash-overview .topic-chapter p{flex:1}
.crash-meta,.crash-index{color:var(--link);font-weight:650;font-variant-numeric:tabular-nums}
.crash-badge,.crash-keyword{padding:2px 9px;border-radius:1em;font-size:.85rem;overflow-wrap:anywhere}
.crash-badge{color:var(--link);background:var(--wash)}
.crash-keyword{color:var(--red);background:var(--red-bg);font-weight:650}
.crash-hero-card,.crash-skeleton-item,.crash-pitfalls-card,.crash-quickcheck-card{
  min-width:0;display:grid;gap:10px;grid-template-columns:minmax(0,1fr);overflow-wrap:anywhere
}
.crash-hero-card{padding:16px;border-inline-start:3px solid var(--accent);background:var(--sub)}
.crash-hero-card p,.crash-skeleton-item>p,.crash-pitfalls-card ul{margin:0}
.crash-hero-card strong{margin-inline-end:.6em;color:var(--link)}
.crash-skeleton-item{border-block-start:1px solid var(--line);padding-block-start:14px;scroll-margin-top:calc(var(--bar) + 12px)}
.crash-index{margin-inline-end:.65em}
.crash-expand-detail>summary{color:var(--link);font-weight:600}
.crash-expand-detail>summary,.crash-quickcheck-card summary{padding-block:9px;cursor:pointer}
.crash-quickcheck-card details{border-block-start:1px solid var(--line)}
.crash-quickcheck-card details p{padding:8px 12px;background:var(--sub)}
.crash-pitfalls-card li::marker{color:var(--red)}
.crash-actions{padding-block-start:12px;border-block-start:1px solid var(--line)}

/* Evidence-based recall view (borderless editorial print on warm paper) */
.exam-recall{display:grid;gap:14px;min-inline-size:0}
.recall-toolbar{
  display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px 16px;
  padding-block-end:12px;border-block-end:1px solid var(--line);
}
.recall-provenance{margin:0;color:var(--ink-2);font-size:.94rem;flex:1 1 280px}
.recall-inferred{
  padding:8px 12px;border-inline-start:3px solid var(--handout-warn-line);
  background:var(--handout-warn);border-radius:0 8px 8px 0;color:var(--ink);font-weight:600;
}
.recall-items{display:grid;gap:0}
.recall-group{
  font:700 1.15rem/1.35 var(--font-serif);margin:20px 0 8px;padding-block-end:6px;
  color:var(--ink);border-block-end:1.5px solid var(--rule-strong);
}
.recall-items>.recall-group:first-child{margin-top:4px}
.recall-note{margin:2px 0;color:var(--ink);font-size:.94rem;line-height:1.68}
.recall-note-source{font-size:.84rem;margin:3px 0 0}
.recall-context{
  padding:9px 14px;border-inline-start:3px solid var(--line);
  background:var(--sub);border-radius:0 9px 9px 0;margin-block:6px;
}
.recall-exclusion{
  padding:10px 14px;border-inline-start:3.5px solid var(--red);
  margin-block:6px;background:var(--red-bg);border-radius:0 9px 9px 0;
}
.recall-exclusion .recall-note{color:var(--red);font-weight:650}
.recall-figure{
  margin:12px 0 6px;padding:10px;border-radius:12px;background:var(--surface);box-shadow:var(--shadow);
  width:fit-content;max-width:100%;
}
.recall-figure img{
  display:block;max-height:380px;max-width:100%;width:auto;object-fit:contain;border-radius:8px;
  outline:1px solid var(--image-outline);outline-offset:-1px;
}
.recall-figure figcaption{margin-top:6px;font-size:.84rem}
.recall-item{padding:6px 0;border-bottom:1px solid var(--line)}
.recall-item summary{
  display:flex;justify-content:space-between;align-items:baseline;gap:12px;
  padding:7px 2px;color:var(--ink);font-weight:650;list-style:none;border-radius:8px;
}
.recall-item summary::-webkit-details-marker{display:none}
.recall-item summary:hover{color:var(--link)}
.recall-title{flex:1;min-inline-size:0}
.recall-action{
  white-space:nowrap;color:var(--link);background:var(--wash);
  padding:2px 10px;border-radius:999px;font-size:.8rem;font-weight:650;flex:none;
}
.recall-item[open] .recall-action{color:var(--muted);background:var(--sub)}
.recall-body{
  padding:8px 0 10px 14px;margin:2px 0 6px;
  border-inline-start:2.5px solid var(--red);display:grid;gap:6px;
}
.recall-body p{margin:0;white-space:pre-line;line-height:1.72}
.recall-source{font-size:.84rem}
.recall-item blockquote{
  margin:4px 0 0;padding:4px 12px;border-inline-start:2px solid var(--accent);
  color:var(--ink-2);background:var(--sub);border-radius:0 8px 8px 0;font-size:.9rem;
}

/* AI drawer polish */
#ai-drawer:not([hidden]){display:flex;flex-direction:column;overflow:clip}
@media(min-width:1024px){
  #ai-drawer:not([hidden]){top:var(--reader-topbar-size,var(--bar));height:calc(100dvh - var(--reader-topbar-size,var(--bar)))}
}
#ai-workbench{overflow-y:auto;min-height:0;overscroll-behavior:contain;gap:10px;padding:12px 16px 20px}
#ai-workbench .companion-section{padding-block:6px 11px;gap:7px}
#ai-reference{
  padding:8px 10px;border-radius:10px;background:var(--sub);border:1px solid var(--line);
  display:grid;gap:5px;
}
#ai-reference h3{margin:0;font-size:.84rem;color:var(--muted)}
#ai-reference #clear-ask-context{justify-self:start;min-height:30px;padding:2px 10px;font-size:.8rem}
#ask-context{white-space:pre-wrap;line-height:1.55;max-height:4.75em;overflow:auto;overflow-wrap:anywhere;font-size:.86rem}
#study-actions .primary-ai-actions #copy-prompt{grid-column:1/-1}
#sidebar .nav-point{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
.export-summary p{border:0;background:var(--sub)}
#ai-question label{display:block;font-weight:650;font-size:.9rem;margin-top:2px}
#prompt{margin-top:2px;font-size:.95rem;min-height:84px}

/* Save result toast & underline mark in Style C academic blue */
#save-result:not([hidden]){
  position:fixed;top:calc(var(--topbar-h,60px) + 10px);right:14px;z-index:95;
  max-width:min(35rem,calc(100vw - 28px));padding:10px 14px;
  border:1px solid var(--glass-ring);border-radius:12px;box-shadow:var(--shadow-hover);
}
.reader-mark.mark-none{background:transparent;color:inherit}
.reader-mark.reader-underline{
  text-decoration:underline;text-decoration-color:var(--accent);
  text-underline-offset:.24em;text-decoration-thickness:.11em;
}
#annotation-tools[data-mode=erase] button{white-space:nowrap}

/* Restrained motion (no button background-color transitions to avoid dark-mode flash) */
@media(prefers-reduced-motion:no-preference){
  #annotation-tools:not([hidden]),#highlight-selection:not([hidden]),#save-result:not([hidden]){
    animation:glass-pop .16s cubic-bezier(.22,1,.36,1);
  }
  .recall-item[open] .recall-body{animation:glass-pop .16s cubic-bezier(.22,1,.36,1)}
  @keyframes glass-pop{from{opacity:0;transform:translateY(4px) scale(.985)}to{opacity:1;transform:none}}
  .exam-planner,.entry-paths{transition:box-shadow .18s ease,border-color .18s ease}
}
@media(max-width:768px){
  #content[data-screen=overview]{grid-template-columns:minmax(0,1fr);gap:16px}
  .exam-planner{padding:12px 14px;gap:8px 12px}
  .exam-clock:not([hidden]){width:100%;justify-content:space-between;gap:6px}
  .exam-clock div{padding-inline-start:8px}
  .exam-clock strong{font-size:clamp(1.45rem,7vw,2.2rem)}
  .exam-settings{margin-inline-start:0}
  .entry-paths{padding:10px 12px}
  .entry-choices{width:100%}
  #topbar #save-desktop{padding:6px 8px;font-size:12.5px}
}
@media(max-width:440px){
  .bar-start .mobile-brand{display:none}
  #topbar .bar-end{gap:3px}
  #topbar #save-desktop{padding:5px 7px;font-size:12px}
}
@media(pointer:coarse){
  .entry-choice label,.exam-controls button,.recall-item summary,#annotation-tools button{min-height:44px}
}
@media(prefers-reduced-motion:reduce){
  *,*::before,*::after{animation-duration:.001s!important;transition-duration:.001s!important;scroll-behavior:auto!important}
}
"""
