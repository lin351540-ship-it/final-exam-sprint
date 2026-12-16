"""Debounced course search, reading progress, and reversible actions."""

JS = r"""
const palette=by('command-palette'), paletteInput=by('palette-input'), paletteResults=by('palette-results');
let paletteIndex, paletteOptions=[], paletteChoice=0, paletteTimer, paletteTrigger=null;
const paletteCommands=[
  {title:'打开思维导图',action:()=>selectPage('map')},
  {title:'打开使用说明',action:()=>selectPage('guide')},
  {title:'切换暗夜模式',action:()=>by('theme').click()},
  {title:'打开考前要点',action:()=>selectPage('cram')}
].map(item=>({...item,type:'快捷命令',label:plain(item.title).toLowerCase(),search:plain(item.title).toLowerCase()}));

function makePaletteIndex() {
  const index=[];
  function add(type,title,body,action,context='') {
    if (!title) return;
    index.push({type,title,context,action,label:plain(title).toLowerCase(),search:plain([title,context,body].filter(Boolean).join(' ')).toLowerCase()});
  }
  const study=(id,point='',topic='full')=>()=>{view=topic;selectPage('study',{id,point});};
  const placedPictures=new Set();
  for (const chapter of course.chapters) {
    add('章节',chapter.title,chapter.summary,study(chapter.id));
    if (chapter.must) add('提要',chapter.title+' · 本章提要',chapter.must,study(chapter.id,'chapter-must'));
    for (const [i,part] of chapter.full.entries()) {
      const anchor='point-'+i;
      add('小节',part.heading||'考点', [part.body,part.warn,...part.points].join(' '),
        study(chapter.id,anchor),chapter.title);
      for (const picture of part.pictures) {
        placedPictures.add(picture.id);
        add('教材图',picture.caption||course.pictures[picture.id]?.caption,'',study(chapter.id,anchor),chapter.title);
      }
    }
    for (const [i,item] of chapter.concepts.entries())
      add('核心概念',item.title,[item.answer,item.definition,item.body].join(' '),
        study(chapter.id,'concept-'+i,'concepts'),chapter.title);
  }
  for (const [i,item] of course.concepts.entries())
    add('核心概念',item.title,[item.answer,item.definition,item.body].join(' '),study('','concept-global-'+i,'concepts'));
  for (const [i,card] of course.cards.entries())
    add('闪卡',card.title,[card.hint,card.fullAnswer].join(' '),()=>{
      cardUnit='';cardType='';cardStatus='';cardIndex=i;flipped=false;selectPage('cards');
    },course.chapters.find(chapter=>chapter.id===card.chapter)?.title||'');
  for (const [id,picture] of Object.entries(course.pictures)) if (!placedPictures.has(id))
    add('教材图',picture.caption,picture.source,()=>openImage(id));
  return index;
}
function paintPalette() {
  paletteTimer=null;
  const query=plain(paletteInput.value).toLowerCase().trim();
  const terms=query.split(/\s+/).filter(Boolean);
  const rank=item=>item.label===query?0:item.label.includes(query)?1:2;
  paletteOptions=query?[...paletteCommands,...(paletteIndex||=makePaletteIndex())]
    .filter(item=>terms.every(term=>item.search.includes(term))).sort((a,b)=>rank(a)-rank(b)).slice(0,18):paletteCommands;
  paletteChoice=0;
  paletteResults.replaceChildren();
  for (const [i,item] of paletteOptions.entries()) {
    const control=button('',()=>activatePalette(i),{id:'palette-result-'+i});
    control.tabIndex=-1;
    control.setAttribute('role','option');
    control.append(node('small',item.type),node('span',item.title));
    if (item.context) control.append(node('small',item.context,'muted'));
    paletteResults.append(control);
  }
  if (!paletteOptions.length) paletteResults.append(node('p','没有找到相关内容。','muted'));
  paintPaletteChoice();
}
function paintPaletteChoice(scroll=false) {
  [...paletteResults.querySelectorAll('[role=option]')].forEach((control,i)=>{
    control.setAttribute('aria-selected',String(i===paletteChoice));
  });
  const active=by('palette-result-'+paletteChoice);
  if (active) {
    paletteInput.setAttribute('aria-activedescendant',active.id);
    if (scroll) active.scrollIntoView({block:'nearest'});
  } else paletteInput.removeAttribute('aria-activedescendant');
}
function openPalette() {
  if (palette.open) return;
  paletteTrigger=document.activeElement;
  paletteInput.value='';
  paintPalette();
  palette.showModal();
  paletteInput.focus();
}
function activatePalette(index) {
  const item=paletteOptions[index];
  if (!item) return;
  paletteTrigger=null;
  palette.close();
  item.action();
}
by('palette-open').onclick=openPalette;
by('palette-close').onclick=()=>palette.close();
palette.addEventListener('close',()=>{clearTimeout(paletteTimer);if (paletteTrigger?.isConnected) focusNavigation(paletteTrigger);});
paletteInput.oninput=()=>{
  clearTimeout(paletteTimer);
  paletteTimer=setTimeout(paintPalette,150);
};
paletteInput.onkeydown=event=>{
  if (['ArrowDown','ArrowUp'].includes(event.key)&&paletteOptions.length) {
    event.preventDefault();
    paletteChoice=(paletteChoice+(event.key==='ArrowDown'?1:-1)+paletteOptions.length)%paletteOptions.length;
    paintPaletteChoice(true);
  } else if (event.key==='Enter') {
    event.preventDefault();
    const pending=paletteTimer;
    if (pending) {clearTimeout(pending);paintPalette();}
    activatePalette(paletteChoice);
  }
};
document.addEventListener('keydown',event=>{
  if (event.isComposing) return;
  if ((event.ctrlKey||event.metaKey)&&!event.altKey&&!event.shiftKey&&event.key.toLowerCase()==='s') {
    event.preventDefault();if(!event.repeat) void saveCurrentHTML();return;
  }
  if ((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==='k'&&!by('lightbox').open) {
    event.preventDefault();openPalette();
  }
});

let readingFrame=0;
function paintReadingProgress() {
  if (readingFrame) return;
  readingFrame=requestAnimationFrame(()=>{
    readingFrame=0;
    const reading=screen==='study'?(drill?$('#study-main .reading'):by('study-main')):null;
    let percent=0;
    if (reading&&!reading.hidden) {
      const {top,height}=reading.getBoundingClientRect();
      const header=by('topbar').offsetHeight;
      if (top<header) percent=Math.max(0,Math.min(100,100*(header-top)/Math.max(1,height-(innerHeight-header))));
    }
    by('topbar').style.setProperty('--reading-progress',percent+'%');
  });
}
addEventListener('scroll',paintReadingProgress,{passive:true});
addEventListener('resize',paintReadingProgress,{passive:true});

let undoTimer, undoAction=null;
const undoToast=by('undo-toast');
function showUndo(message,restore) {
  clearTimeout(undoTimer);
  undoAction=restore;
  by('undo-message').textContent=message;
  undoToast.hidden=false;
  const box=by('lightbox');
  (box.open?box:document.body).append(undoToast);
  undoTimer=setTimeout(dismissUndo,4000);
}
function dismissUndo() {
  clearTimeout(undoTimer);
  undoToast.hidden=true;
  undoAction=null;
}
by('undo-action').onclick=()=>{
  const action=undoAction;
  dismissUndo();
  if (action) {action();notice('已撤销。');}
};
by('lightbox').addEventListener('close',()=>{if (!undoToast.hidden) document.body.append(undoToast);});
"""
