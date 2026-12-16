"""The flagship reader's planning, resume, and essay views."""

JS = r"""
const resumable=new Set(['study','cram','formats','quiz','cards','map','essay']);
let resumeScrollTimer=0, lastScrollY=0, persistedResume=null;
function validResume(item=persistedResume) {
  if (!item||!resumable.has(item.page)) return null;
  if (item.page==='study') {
    if (['teacher','cram'].includes(item.view)) return {...item,page:'cram'};
    const chapter=course.chapters.find(ch=>ch.id===item.chapter);
    if (!chapter) return ['full','zero','concepts'].includes(item.view)&&!item.point?item:null;
    const match=String(item.point||'').match(/^point-(\d+)$/);
    if (match&&!chapter.full[Number(match[1])]) return {...item,point:''};
  }
  if (item.page==='quiz'&&!allQuizzes.length||item.page==='cards'&&!course.cards.length||
      item.page==='essay'&&!essayItems().length||item.page==='formats'&&!practiceTypes().length) return null;
  return item;
}
function rememberStudy(point=chosenPoint) {
  if (!resumable.has(screen)) return;
  const value={page:screen,chapter:screen==='study'&&drill?chapterId:screen==='quiz'?quizUnit:'',point,view};
  if (validResume(value)&&JSON.stringify(state.preferences.resume?.value)!==JSON.stringify(value)) {
    change('preferences','resume',{value});
  }
}
function continueStudy() {
  const item=validResume();
  if (!item) {startRoute();return;}
  view=own(views,item.view)?item.view:'full';
  if (item.page==='quiz') quizUnit=knownChapter(item.chapter)?item.chapter:'';
  selectPage(item.page,{id:item.page==='study'?item.chapter:'',point:item.point});
}
function calendarDay(value) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value||'')) return null;
  const [year,month,day]=value.split('-').map(Number);
  const date=new Date(Date.UTC(year,month-1,day));
  return date.getUTCFullYear()===year&&date.getUTCMonth()===month-1&&date.getUTCDate()===day ? +date : null;
}
function notationBadge(label) {
  if (/录音|课堂|老师/.test(label)) return '课堂';
  if (/教[材科]|课本|原件第/.test(label)) return '教材';
  if (/AI|人工智能/i.test(label)) return '补充资料';
  if (/课件/.test(label)) return '课件';
  return '资料';
}
function sourceDisclosure(root,detail) {
  const panel=node('details','','source-disclosure');
  panel.open=!narrow.matches;
  panel.append(node('summary','ⓘ 课堂口径与资料说明'),node('p',detail));
  root.append(panel);
}
function mapConceptGroups(root) {
  const raw=course.concept_map;
  const groups=Array.isArray(raw)?raw:raw?.groups||raw?.systems||[];
  if (!groups.length) return;
  const panel=node('section','','map-concepts');
  panel.append(node('h2','概念关系'));
  const strip=node('ol');
  for (const group of groups) {
    const name=typeof group==='string'?group:group.title||group.label||group.name||group.group;
    if (!name) continue;
    const current=node('li');
    const relation=node('details');relation.append(node('summary',name));
    const summary=group.description||group.summary||group.relation;
    if (summary) paragraph(relation,summary,'muted');
    if (group.next_link) paragraph(relation,group.next_link,'muted');
    const members=typeof group==='string'?[]:group.chapter_ids||group.units||group.chapters||[];
    const chapters=(Array.isArray(members)?members:[]).map(item=>course.chapters.find(chapter=>
      [chapter.id,chapter.unit].includes(typeof item==='string'?item:item.id||item.unit_id)));
    for (const chapter of chapters.filter(Boolean))
      relation.append(button(chapter.title,()=>selectPage('study',{id:chapter.id}),{className:'quiet'}));
    current.append(relation);strip.append(current);
  }
  if(strip.children.length){panel.append(strip);root.append(panel);}
}
function essayItems() {
  const raw=course.essay_zone;
  return Array.isArray(raw)?raw:raw?.questions||raw?.items||[];
}
function essayZone(root) {
  titleFor(root,'压轴大题专区','先列答题框架，再对照采分点检查漏答。');
  root.append(row(button('← 返回自测',()=>selectPage('quiz')),cloakToggle()));
  for (const [index,item] of essayItems().entries()) {
    const question=item.q||item.question||item.prompt||item.title;
    if (!question) continue;
    const card=node('article','','panel essay-card');
    if (cloakMode) card.classList.add('cloak-mode');
    const words=item.suggested_words||item.word_count||item.word_limit||item.suggested_length;
    const points=item.scoring_points||item.key_points||item.rubric||[];
    const outline=item.framework||item.answer_framework||item.outline;
    const model=item.sample_answer||item.model_answer||item.full_answer||item.a;
    const mistakes=item.common_mistakes||item.common_traps||item.pitfalls||item.common_errors;
    const prose=value=>Array.isArray(value)?value.map(part=>typeof part==='string'?part:part.point||part.text||part.title).filter(Boolean).join('\n'):value;
    card.append(node('h2',question));
    if (item.type==='识图题') {
      card.append(node('small',item.type,'qtype-pill'));
      const image=item.picture&&figure(item.picture.id,item.picture);
      if (image) card.append(image);
    }
    if (words) paragraph(card,'建议字数 · '+(Array.isArray(words)?words.join('–'):words),'muted');
    let rubric;
    if (Array.isArray(points)&&points.length) {
      const list=node('fieldset','','essay-rubric');
      list.append(node('legend','逐条检查采分点'));
      for (const [i,point] of points.entries()) {
        const caption=typeof point==='string'?point:point.point||point.text||point.title;
        if (caption) list.append(checkItem(checkId('essay',String(index),String(i),question),caption));
      }
      if (list.querySelector('input')) rubric=list;
    }
    if (!appendRecall(card,item,rubric)) {
      callout(card,'答题框架',prose(outline),'key');
      const answer=node('details');answer.append(node('summary','展开满分示范'));
      studyLines(answer,prose(model));
      if (model) card.append(answer);
      if (rubric) card.append(rubric);
      callout(card,'常见丢分点',prose(mistakes),'danger');
    }
    const chapter=course.chapters.find(ch=>[ch.id,ch.unit].includes(item.chapter_id||item.unit_id||item.chapter));
    card.append(button('问 AI 这道大题',()=>ask({id:chapter?.id,excerpt:question}),{className:'primary'}));
    root.append(card);
  }
}
addEventListener('scroll',()=>{
  if (narrow.matches&&by('ai-open')) {
    const y=window.scrollY;
    if (Math.abs(y-lastScrollY)>8||y<56) {
      by('ai-open').classList.toggle('scroll-compact',y>120&&y>lastScrollY);
      lastScrollY=y;
    }
  }
  if (screen!=='study'||!drill) return;
  clearTimeout(resumeScrollTimer);
  resumeScrollTimer=setTimeout(()=>{
    if (screen!=='study'||!drill) return;
    const limit=by('topbar').offsetHeight+90;
    const nodes=[...document.querySelectorAll('#study-main [id^="point-"]')];
    const point=nodes.findLast(node=>node.getBoundingClientRect().top<=limit&&node.getClientRects().length);
    if (point) rememberStudy(point.id);
  },450);
},{passive:true});
"""

CSS = r"""
#content .hero{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(252px,.9fr);
  gap:clamp(18px,3vw,36px);align-items:end;padding:8px 0 28px;border-block-end:1.5px solid var(--rule-strong)}
.hero-intro{display:grid;justify-items:start;gap:14px;min-inline-size:0}
.hero-intro .muted{color:var(--ink-2);font-size:1rem}
.hero-intro .row button{border-radius:var(--radius)}
.hero-eyebrow{font-size:.8rem;font-weight:700;color:var(--red);border-block-end:1.5px solid var(--red)}
.hero-progress{display:grid;gap:12px;min-inline-size:0;padding:18px 20px;background:var(--surface);
  border-radius:var(--panel-radius);box-shadow:var(--shadow)}
.mastery-heading{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.mastery-heading h2{font:600 .86rem var(--font-sans);color:var(--muted)}
.mastery-ring{display:block;width:100%;height:6px;border:0;border-radius:999px;overflow:hidden;
  appearance:none;background:var(--sub)}
.mastery-ring::-webkit-progress-bar{background:var(--sub)}
.mastery-ring::-webkit-progress-value{background:var(--accent);border-radius:999px}
.mastery-ring::-moz-progress-bar{background:var(--accent);border-radius:999px}
.mastery-breakdown{margin:0;padding:10px 0 0;border-block-start:1px solid var(--line);list-style:none;display:grid;gap:5px}
.mastery-breakdown li{display:flex;flex-wrap:wrap;justify-content:space-between;gap:2px 8px;font-size:.82rem}
.mastery-breakdown li span{color:var(--muted)}
.primary-modules{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.primary-modules .module-entry{display:grid;gap:6px;justify-items:start;grid-template-rows:auto auto 1fr auto;
  min-inline-size:0;text-align:start;padding:16px 18px;border:0;border-radius:var(--panel-radius);
  background:var(--surface);box-shadow:var(--shadow)}
.module-entry .glyph,.module-action{color:var(--link)}
.module-entry .glyph{width:20px;height:20px}
.module-title{font:700 1.2rem/1.4 var(--font-serif)}
.module-entry small{font-weight:400}
.module-action{font-size:.85rem}
@media (hover:hover) and (prefers-reduced-motion:no-preference){
  .primary-modules .module-entry:hover{transform:translateY(-2px);box-shadow:var(--shadow-hover)}
}
@container (max-width:620px){
  #content .hero,.primary-modules{grid-template-columns:minmax(0,1fr)}
}
.chapter-heading{padding-block-end:14px;border-block-end:1.5px solid var(--rule-strong)}
#content[data-screen=formats]>.head,#content[data-screen=quiz]>.head{
  padding-block-end:14px;border-block-end:1.5px solid var(--rule-strong)
}
.today-plan{display:grid;gap:7px;width:100%;padding-top:11px;border-top:1px solid var(--line)}
.today-plan h2,.today-plan p{margin:0;font-size:.94rem}
.today-plan ul{list-style:none;padding:0;margin:0}
.today-plan li{display:flex;justify-content:space-between;align-items:center;gap:8px;border-top:1px solid var(--line);padding:3px 0}
.today-plan label{font-size:.9rem}
.today-plan input[type=date]{min-inline-size:135px}
#sidebar [data-page] .glyph,#sidebar .topic-button .glyph,#sidebar summary .glyph{color:currentColor;background:none}
#sidebar .mobile-settings{display:none}
#sidebar .chapter-direct{display:flex;align-items:center;gap:7px;font-weight:600;list-style:none;min-inline-size:0}
#sidebar .chapter-direct::-webkit-details-marker{display:none}
#sidebar .chapter-direct .chapter-nav-title{overflow:hidden;white-space:nowrap;text-overflow:ellipsis;min-inline-size:0}
#sidebar .chapter-direct .dot{flex:none;margin:0}
#sidebar [aria-current=location]{background:var(--wash);color:var(--link);font-weight:650}
#sidebar [aria-current=page]{box-shadow:none}
#sidebar .chapter-direct .dot{width:7px;height:7px}
#breadcrumb .crumb:not(:first-child)::before{content:'/';color:var(--muted);padding-right:.25rem}
#breadcrumb .crumb{display:inline-flex;align-items:baseline;gap:.15rem;min-width:0}
.source-disclosure{background:transparent;border:0;border-block-end:1px solid var(--line);border-radius:0;margin:0}
.source-disclosure p{margin:2px 0 10px}
.reading[data-view=zero] .hl-alert{color:inherit;font-weight:inherit;background:transparent}
.source-chip.source-badge{font-size:.78rem;padding:2px 7px;color:var(--muted);background:var(--surface);border:1px solid var(--line)}
.map-track{padding-top:28px}
.map-course{align-self:flex-start;margin-top:55px}
.map-concepts{border:1px solid var(--line);border-radius:14px;padding:12px;margin-block:12px}
.map-concepts h2{margin:0;font-size:1rem}
.map-concepts ol{padding:0;margin:.5rem 0 0;list-style:none;display:flex;flex-wrap:wrap;gap:8px}
.map-concepts li{border:1px solid var(--line);border-radius:10px;min-width:100px;max-width:100%}
.map-concepts li details{background:none;border:0}
.map-concepts li summary{padding:6px 9px;font-size:.88rem}
.map-concepts li:not(:last-child) summary::after{content:' →';color:var(--link)}
.map-concepts li p{margin:3px 0;font-size:.82rem}
.flash-card{touch-action:pan-y}
.flash-pagination{border-top:1px solid var(--line);padding-top:10px;margin-top:12px}
.quiz-progress-dock{position:sticky;top:var(--bar);z-index:4;background:var(--surface);border:1px solid var(--line);
  border-radius:11px;padding:7px 10px;margin-block:10px}
.quiz-progress-dock progress{display:block;width:100%;height:7px}
.quiz-progress-dock .quiz-numbers{max-height:80px;padding-block:1px;overflow-y:auto}
.quiz-card{scroll-margin-top:calc(var(--bar) + var(--quiz-dock-height, 0px) + 14px)}
.quiz-rubric fieldset,.essay-rubric{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0 6px;background:var(--sub);display:grid;gap:6px}
.quiz-rubric legend,.essay-rubric legend{padding:0 6px;font-weight:600;color:var(--ink);font-size:.9rem}
.quiz-rubric label,.essay-rubric label{font-size:.92rem;display:flex;align-items:flex-start;gap:8px;line-height:1.5;cursor:pointer}
.quiz-rubric input[type=checkbox],.essay-rubric input[type=checkbox]{margin:3px 0 0;flex:0 0 auto;width:16px;height:16px}
.export-summary{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin:8px 0}
.export-summary p{border:1px solid var(--line);padding:8px;border-radius:10px;margin:0}
.export-advanced{margin-top:16px}
.export-advanced:not([open]) .drop-zone,.mobile-brand{display:none}
#study-bundle-size{margin:5px 0;font-size:.8rem}
.last-ai-label{font-size:.64rem;color:var(--link);white-space:nowrap}
.provider-button:has(.last-ai-label){flex-wrap:wrap}
.provider-button .last-ai-label{flex-basis:100%;text-align:left;padding-inline-start:20px}
.primary-ai-actions{flex-wrap:wrap}
select{appearance:none;padding-right:34px;background-image:linear-gradient(45deg,transparent 49%,var(--muted) 51%),
  linear-gradient(135deg,var(--muted) 49%,transparent 51%);background-repeat:no-repeat;
  background-position:calc(100% - 15px) 52%,calc(100% - 10px) 52%;background-size:5px 5px}
@media (min-width:769px){
  #sidebar:not([hidden]){min-height:calc(100dvh - var(--bar));border-right:1px solid var(--line)}
}
@media(max-width:768px){
  #topbar :is(#guide-open,#settings-open,#theme){display:none}
  #topbar #brand{display:none}
  .mobile-brand{display:block;font-weight:650;font-size:.85rem;white-space:nowrap}
  #topbar #timer-open .glyph{display:inline;width:13px;height:13px}
  #sidebar .mobile-settings{display:flex;align-items:center;gap:8px}
  #content .hero{padding-block:6px 22px}
  #sidebar{background:var(--glass-side)}
  .primary-modules .module-entry{grid-template-columns:20px minmax(0,1fr);grid-template-rows:auto auto auto;
    align-items:center;column-gap:10px;padding:11px 14px}
  .module-entry :is(small,.module-action){grid-column:2}
  #ai-open.scroll-compact{opacity:.7;transform:translateX(6px) scale(.83);transform-origin:right bottom}
  #ai-open.scroll-compact:is(:hover,:focus-visible){opacity:1;transform:none}
  #work{padding-bottom:max(102px,calc(68px + env(safe-area-inset-bottom)))}
  #breadcrumb{row-gap:3px}
  #work:has(#content[data-screen=overview]) #breadcrumb{display:none}
}
@media(prefers-reduced-motion:no-preference){#ai-open{transition:opacity .18s,transform .18s}}
"""
