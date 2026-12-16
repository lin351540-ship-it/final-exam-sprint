"""Personal highlights for the offline reader."""

JS = r"""
const annotationColors={amber:'黄',mint:'绿',rose:'粉',sky:'蓝'};
const annotationRows=()=>Object.entries(state.annotations).filter(([,item])=>!item.deleted);
const annotationBar=by('annotation-tools');
const askSelection=by('ask-selection'), highlightSelection=by('highlight-selection');
let activeSelection=null, mouseSelecting=false, selectionFrame=0, editAnchor=null;
let annotationFilter='', selectedAnnotations=[], annotationQuestion=null;
annotationBar.addEventListener('pointerdown',event=>event.preventDefault());

function annotationOffset(text,item) {
  const fits=start=>text.slice(start,start+item.text.length)===item.text &&
    text.slice(Math.max(0,start-item.before.length),start)===item.before &&
    text.slice(start+item.text.length,start+item.text.length+item.after.length)===item.after;
  if (fits(item.start)) return item.start;
  const matches=[];
  for (let index=text.indexOf(item.text);index>=0;index=text.indexOf(item.text,index+1)) {
    if (fits(index)) matches.push(index);
  }
  return matches.length===1?matches[0]:-1;
}
function paintAnnotations() {
  const main=by('study-main');
  if (!main) return;
  const counts=new Map(), active=annotationRows();
  for (const block of main.querySelectorAll('p,li,td,dd')) {
    if (block.closest('figure,nav,.study-guidance,.coverage-appendix')||block.querySelector('p,li,td,dd,button,input')) continue;
    const section=block.closest('[data-section-id]'), scope=section||block.closest('[data-reading-chapter]')||main;
    const index=(counts.get(scope)||0)+1;counts.set(scope,index);
    const chapter=drill?chapterId:block.closest('[data-reading-chapter]')?.dataset.readingChapter||'';
    Object.assign(block.dataset,{annotationBlock:(drill?'chapter':'overview')+'-'+index,
      annotationChapter:chapter,annotationSection:section?.dataset.sectionId||'',annotationAnchor:section?.id||''});
    const text=block.textContent;
    const marks=active.filter(([,item])=>item.kind==='text'&&item.view===view&&item.chapterId===chapter&&
      item.sectionId===block.dataset.annotationSection&&item.block===block.dataset.annotationBlock)
      .map(([id,item])=>({id,item,start:annotationOffset(text,item)})).filter(mark=>mark.start>=0);
    const walker=document.createTreeWalker(block,NodeFilter.SHOW_TEXT), parts=[];
    let cursor=0;
    for (let leaf=walker.nextNode();leaf;leaf=walker.nextNode()) {
      const end=cursor+leaf.length;
      const spans=marks.filter(mark=>mark.start<end&&mark.start+mark.item.text.length>cursor);
      if (spans.length) parts.push({leaf,cursor,end,spans});
      cursor=end;
    }
    for (const {leaf,cursor,end,spans} of parts) {
      const cuts=[...new Set([cursor,end,...spans.flatMap(({item,start})=>
        [Math.max(start,cursor),Math.min(start+item.text.length,end)])])].sort((a,b)=>a-b);
      for (let i=cuts.length-2;i>=0;i--) {
        const low=cuts[i],high=cuts[i+1];
        const matching=spans.filter(span=>span.start<=low&&span.start+span.item.text.length>=high)
          .sort((a,b)=>b.item.updated_at-a.item.updated_at);
        if (!matching.length) continue;
        const color=matching.find(({item})=>item.color)?.item.color||'none';
        const underline=matching.some(({item})=>item.underline);
        const mark=node('mark','','reader-mark mark-'+color+(underline?' reader-underline':''));
        const notes=matching.filter(({item})=>item.note);
        mark.dataset.annotation=matching[0].id;mark.tabIndex=0;
        mark.title=[...new Set(notes.map(({item})=>item.note))].join('\n');
        mark.onclick=event=>{
          event.stopPropagation();
          if (!readSelection()) openAnnotationBar(notes.length?notes:[matching[0]],mark.getBoundingClientRect(),null,mark);
        };
        mark.onkeydown=event=>{if (event.key==='Enter') mark.click();};
        const range=document.createRange();
        range.setStart(leaf,low-cursor);range.setEnd(leaf,high-cursor);range.surroundContents(mark);
      }
    }
  }
}
function openAnnotationBar(items,rect,question=null,anchor=null) {
  closeAnnotationBar();
  selectedAnnotations=items;
  annotationQuestion=question||{id:items[0]?.item.chapterId,excerpt:items.map(({item})=>item.text).join('\n')};
  editAnchor=anchor;
  annotationBar.dataset.mode='mark';
  for (const control of annotationBar.querySelectorAll('[data-mark-action]')) control.hidden=!items.length;
  for (const control of annotationBar.querySelectorAll('[data-eraser]')) control.hidden=true;
  by('copy-selection').hidden=Boolean(items.length);
  placeSelectionControl(annotationBar,rect,[rect, ...selectionObstacles()],'above');
}
function closeAnnotationBar() {
  selectedAnnotations=[];annotationQuestion=null;annotationBar.hidden=true;editAnchor=null;
}
function hideSelectionActions() {
  activeSelection=null;
  askSelection.hidden=highlightSelection.hidden=true;
}
function selectionObstacles() {
  return ['topbar','ai-open','quiz-progress-dock','ai-drawer','ai-companion','sidebar']
    .map(id=>by(id)).filter(el=>el?.getClientRects().length)
    .map(el=>el.getBoundingClientRect());
}
function placeSelectionControl(control,anchor,obstacles,side,gap=8,preferX=null) {
  const viewport=window.visualViewport;
  const left=(viewport?.offsetLeft||0)+8, top=(viewport?.offsetTop||0)+8;
  const right=left+(viewport?.width||innerWidth)-16, bottom=top+(viewport?.height||innerHeight)-16;
  control.style.maxWidth=Math.max(0,right-left)+'px';
  control.hidden=false;
  const width=control.offsetWidth,height=control.offsetHeight;
  const clamp=x=>Math.min(Math.max(x,left),Math.max(left,right-width));
  const center=anchor.left+(anchor.width-width)/2;
  const nearX=[...new Set([preferX,anchor.left,center,anchor.right-width].filter(v=>v!==null&&Number.isFinite(v)).map(clamp))];
  const sideX=[...new Set(obstacles.flatMap(rect=>[rect.right+gap,rect.left-width-gap])
    .map(clamp)
    .filter(x=>Math.abs(x-anchor.left)<Math.max(200,anchor.width+width+32))
    .sort((a,b)=>Math.abs(a-anchor.left)-Math.abs(b-anchor.left)))];
  const above=anchor.top-height-gap, below=anchor.bottom+gap;
  const ys=side==='above'?[above,below]:[below,above];
  const collides=(x,y,list)=>list.some(r=>x<r.right+2&&x+width>r.left-2&&y<r.bottom+2&&y+height>r.top-2);
  for (const xList of [nearX,sideX]) for (const y of ys) for (const x of xList) {
    if (y<top||y+height>bottom||x<left||x+width>right+1) continue;
    if (collides(x,y,obstacles)) continue;
    control.style.left=x+'px';control.style.top=y+'px';
    return control.getBoundingClientRect();
  }
  const fallbackY=Math.min(Math.max(side==='above'?(above>=top?above:below):(below+height<=bottom?below:above),top),Math.max(top,bottom-height));
  const fallbackX=nearX[0]??clamp(anchor.left);
  control.style.left=fallbackX+'px';control.style.top=fallbackY+'px';
  return control.getBoundingClientRect();
}
function applyAnnotation(patch) {
  const items=selectedAnnotations;
  closeAnnotationBar();hideSelectionActions();
  getSelection()?.removeAllRanges();
  for (const {id,item} of items) change('annotations',id||makeId(),{...item,...patch});
  render();
}
function markAction(control) {
  control.dataset.markAction='';
  return control;
}
for (const [color,label] of Object.entries(annotationColors))
  annotationBar.append(markAction(button(label,()=>applyAnnotation({color}),{className:'mark-'+color})));
annotationBar.append(markAction(button('加下划线',()=>applyAnnotation({underline:true}),{id:'add-underline'})),
  markAction(button('橡皮擦',()=>showEraser(currentSelectionAction()||annotationQuestion,
    annotationBar.getBoundingClientRect()),{id:'open-eraser'})));
annotationBar.append(button('复制',async()=>{
  const text=privateStudyText(annotationQuestion?.excerpt||'');
  if (text&&await copyPrompt(text)) notice('已复制选中的文字。');
},{id:'copy-selection'}),markAction(button('批注',()=>{
  const first=selectedAnnotations[0]?.item;
  if (!first) return;
  const note=prompt('写一句复习批注',first.note||'');
  if (note!==null) applyAnnotation({note});
})));
function sameBlock(a,b) {
  return ['chapterId','sectionId','block','view'].every(key=>a[key]===b[key]);
}
function eraseSelection(entries,layer) {
  const updates={};
  let stamp=Math.max(Date.now(),state.updated_at+1);
  for (const [id,item] of annotationRows()) {
    if (item.kind!=='text'||!item[layer]) continue;
    const cut=entries.find(({item:part})=>sameBlock(item,part));
    if (!cut) continue;
    const text=cut.block.textContent,start=annotationOffset(text,item);
    if (start<0) continue;
    const end=start+item.text.length, low=Math.max(cut.item.start,start), high=Math.min(cut.item.end,end);
    if (low>=high) continue;
    updates[id]={deleted:true,updated_at:stamp++};
    for (const [a,b,erase] of [[start,low,false],[low,high,true],[high,end,false]]) {
      if (a>=b) continue;
      const patch=erase?{[layer]:layer==='color'?'':false}:{};
      const part={...item,...patch,start:a,end:b,text:text.slice(a,b),updated_at:stamp++,
        before:text.slice(Math.max(0,a-32),a),after:text.slice(b,b+32)};
      if (part.color||part.underline||part.note) updates[makeId()]=part;
    }
  }
  if (Object.keys(updates).length) {
    state=merge(state,{annotations:updates});
    setLocal(storageKey,state);
    void persist();
  }
  closeAnnotationBar();hideSelectionActions();getSelection()?.removeAllRanges();render();
}
let eraserSelection=null;
for (const [key,title] of [['underline','清除下划线'],['color','清除高光']]) {
  const action=button(title,()=>eraseSelection(eraserSelection?.entries||[],key));
  action.dataset.eraser='';action.hidden=true;annotationBar.append(action);
}
function showEraser(context,rect) {
  if (!context?.entries?.length) return;
  askSelection.hidden=highlightSelection.hidden=true;
  eraserSelection=context;
  annotationBar.dataset.mode='erase';
  for (const control of annotationBar.querySelectorAll('button')) control.hidden=!own(control.dataset,'eraser');
  const nearbyHeadings=[];
  for (const heading of by('content').querySelectorAll('h1,h2,h3,h4')) {
    const bounds=heading.getBoundingClientRect();
    if (bounds.bottom<rect.top-90||bounds.top>rect.bottom+90) continue;
    nearbyHeadings.push(bounds);
  }
  const placed=placeSelectionControl(annotationBar,rect,[...selectionObstacles(),...nearbyHeadings],'above',10);
  if (!placed) {
    annotationBar.style.left='8px';annotationBar.style.top=Math.max(0,innerHeight-84)+'px';
    annotationBar.hidden=false;
  }
  annotationBar.querySelector('[data-eraser]').focus({preventScroll:true});
}
document.addEventListener('contextmenu',event=>{
  const context=readSelection();
  if (!context?.entries.length || !Array.from(context.range.getClientRects()).some(rect=>
      event.clientX>=rect.left&&event.clientX<=rect.right&&event.clientY>=rect.top&&event.clientY<=rect.bottom)) return;
  event.preventDefault();
  activeSelection={...context,range:context.range.cloneRange()};
  const {clientX:left,clientY:top}=event;
  showEraser(context,{left,right:left,top,bottom:top});
});
function readSelection() {
  const selection=getSelection();
  if (!selection?.rangeCount||selection.isCollapsed) return null;
  const range=selection.getRangeAt(0), entries=[], reading=by('content');
  const start=range.startContainer.parentElement,end=range.endContainer.parentElement;
  const isControl=element=>element?.closest('input,textarea,select,button,a,[contenteditable=true],.pg-hub,.mfocus-shell,.starpet-dock,.mobile-app-dock,.m-sheet-backdrop');
  const excerpt=selection.toString().trim();
  if (!excerpt||!reading.contains(range.startContainer)||!reading.contains(range.endContainer)||
      isControl(start)||isControl(end)) return null;
  for (const block of document.querySelectorAll('#study-main [data-annotation-block]')) {
    if (!range.intersectsNode(block)||!block.getClientRects().length) continue;
    const clip=document.createRange();
    clip.selectNodeContents(block);
    if (range.compareBoundaryPoints(Range.START_TO_START,clip)>0) clip.setStart(range.startContainer,range.startOffset);
    if (range.compareBoundaryPoints(Range.END_TO_END,clip)<0) clip.setEnd(range.endContainer,range.endOffset);
    const text=clip.toString();
    if (!text.trim()||text.length>4000) continue;
    const prefix=document.createRange();prefix.selectNodeContents(block);prefix.setEnd(clip.startContainer,clip.startOffset);
    const start=prefix.toString().length,end=start+text.length;
    entries.push({block,item:{kind:'text',view,chapterId:block.dataset.annotationChapter,sectionId:block.dataset.annotationSection,
      anchor:block.dataset.annotationAnchor,block:block.dataset.annotationBlock,start,end,text,
      before:block.textContent.slice(Math.max(0,start-32),start),after:block.textContent.slice(end,end+32)}});
  }
  const anchor=start?.closest('[data-reading-chapter]');
  const item=allQuizzes.find(question=>start?.closest('.quiz-card')?.id==='question-'+question.id);
  const id=entries.find(({item})=>item.chapterId)?.item.chapterId||anchor?.dataset.readingChapter||
    item?.chapter||(screen==='cards'?course.cards[cardIndex]?.chapter:'')||(drill?chapterId:'');
  return {range,entries,id,excerpt};
}
function sameSelection(a,b) {
  return a&&b&&a.startContainer===b.startContainer&&a.endContainer===b.endContainer&&
    a.startOffset===b.startOffset&&a.endOffset===b.endOffset;
}
function refreshSelectionActions() {
  if (mouseSelecting||(!annotationBar.hidden&&annotationBar.dataset.mode==='erase')) return;
  const current=readSelection();
  if (!current) {
    hideSelectionActions();
    if (editAnchor?.isConnected) {
      const rect=editAnchor.getBoundingClientRect();
      if (rect.bottom<=by('topbar').getBoundingClientRect().bottom||rect.top>=innerHeight) closeAnnotationBar();
      else placeSelectionControl(annotationBar,rect,[rect,...selectionObstacles()],'above');
    }
    return;
  }
  const rects=Array.from(current.range.getClientRects()).filter(r=>r.width&&r.height);
  const visible=rects.filter(r=>r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth);
  const readingTop=by('topbar').getBoundingClientRect().bottom;
  if (!visible.some(r=>r.bottom>readingTop)) {closeAnnotationBar();hideSelectionActions();return;}
  const keepEditor=sameSelection(activeSelection?.range,current.range)&&!annotationBar.hidden;
  if (!keepEditor) closeAnnotationBar();
  activeSelection={...current,range:current.range.cloneRange()};
  const touch=matchMedia('(pointer: coarse)').matches;
  const anchor=visible[touch?visible.length-1:0];
  const side=touch?'below':'above';
  const gap=touch?28:10;
  const nearbyHeadings=[];
  for (const heading of by('content').querySelectorAll('h1,h2,h3,h4')) {
    const bounds=heading.getBoundingClientRect();
    if (bounds.bottom<anchor.top-90||bounds.top>anchor.bottom+90) continue;
    nearbyHeadings.push(bounds);
  }
  const obstacles=[...rects,...selectionObstacles(),...nearbyHeadings];
  const aiRect=placeSelectionControl(askSelection,anchor,obstacles,side,gap);
  if (aiRect) obstacles.push(aiRect);
  highlightSelection.textContent=current.entries.length?'荧光笔':'复制文字';
  const preferHighlightX=aiRect?aiRect.right+8:anchor.left;
  const highlightRect=placeSelectionControl(highlightSelection,anchor,obstacles,side,gap,preferHighlightX);
  if (keepEditor) {
    if (highlightRect) obstacles.push(highlightRect);
    placeSelectionControl(annotationBar,highlightRect||anchor,obstacles,'above',8);
  }
}
function scheduleSelectionActions() {
  cancelAnimationFrame(selectionFrame);
  selectionFrame=requestAnimationFrame(refreshSelectionActions);
}
function currentSelectionAction() {
  const current=readSelection();
  return sameSelection(activeSelection?.range,current?.range)?current:null;
}
for (const control of [askSelection,highlightSelection]) {
  control.addEventListener('pointerdown',event=>event.preventDefault());
}
askSelection.onclick=()=>{
  const context=currentSelectionAction();
  if (!context) {hideSelectionActions();return;}
  hideSelectionActions();
  getSelection()?.removeAllRanges();
  ask({id:context.id,excerpt:context.excerpt,fromSelection:true});
};
highlightSelection.onclick=()=>{
  const context=currentSelectionAction();
  if (!context) {hideSelectionActions();return;}
  if (!context.entries.length) {
    copyPrompt(privateStudyText(context.excerpt)).then(ok=>{if (ok) notice('已复制选中的文字。');});
    return;
  }
  openAnnotationBar(context.entries,highlightSelection.getBoundingClientRect(),context);
  refreshSelectionActions();
  if (document.activeElement===highlightSelection) annotationBar.querySelector('button:not([hidden])')?.focus();
};
document.addEventListener('selectionchange',scheduleSelectionActions);
document.addEventListener('pointerdown',event=>{
  if (event.target.closest('#annotation-tools,#ask-selection,#highlight-selection')) return;
  if (!event.target.closest('.reader-mark')) closeAnnotationBar();
  if (event.pointerType==='mouse'&&event.button===0) {
    mouseSelecting=true;
    hideSelectionActions();
  }
});
for (const type of ['pointerup','pointercancel']) document.addEventListener(type,()=>{
  mouseSelecting=false;
  scheduleSelectionActions();
});
addEventListener('blur',()=>{mouseSelecting=false;closeAnnotationBar();hideSelectionActions();});
addEventListener('scroll',()=>{
  scheduleSelectionActions();
},{passive:true,capture:true});
addEventListener('resize',scheduleSelectionActions);
for (const type of ['resize','scroll']) visualViewport?.addEventListener(type,scheduleSelectionActions);
document.addEventListener('keydown',event=>{
  if (event.key==='Escape'&&(activeSelection||!annotationBar.hidden)) {
    event.preventDefault();
    closeAnnotationBar();hideSelectionActions();
    getSelection()?.removeAllRanges();
  } else if (event.key==='Tab'&&!event.shiftKey&&activeSelection&&!askSelection.hidden) {
    const controls=[askSelection,highlightSelection].filter(control=>!control.hidden);
    const index=controls.indexOf(document.activeElement);
    if (index<controls.length-1&&!annotationBar.contains(document.activeElement)) {
      event.preventDefault();
      controls[index+1].focus({preventScroll:true});
    }
  }
});

function annotationSummary(root) {
  const panel=node('section','','panel');
  panel.append(node('h2','我的划线和批注'),
    options('annotation-filter','按颜色筛选',[['','全部颜色'],...Object.entries(annotationColors)],annotationFilter,value=>{
      annotationFilter=value;render();by('annotation-filter')?.focus();
    }));
  const results=annotationRows().filter(([,item])=>item.kind==='text'&&(!annotationFilter||item.color===annotationFilter));
  if (!results.length) paragraph(panel,'这里会显示你用荧光笔划过的文字。','muted');
  for (const [id,item] of results) {
    const title=item.text;
    panel.append(row(button(title,()=>{
      view=own(views,item.view)?item.view:'full';
      const chapter=item.block?.startsWith('overview-')?'':item.chapterId;
      selectPage('study',{id:chapter,point:chapter?item.anchor:''});
      const mark=$('[data-annotation="'+id+'"]');
      if (mark) {const detail=mark.closest('details');if (detail) detail.open=true;
        mark.scrollIntoView({block:'center'});mark.focus();}
      else notice('这段正文已更新，请在本章里查找原句。');
    },{className:'mark-'+(item.color||'none')}),node('span',item.note)));
  }
  root.append(panel);
}

const pictureToggles=new Map();
const pictureToggleKey=(id,stage)=>stage?.closest?.('.quiz-card')?'quiz:'+id:id;
const showPictureAI=(id,stage=null)=>{
  const key=pictureToggleKey(id,stage);
  if (pictureToggles.has(key)) return pictureToggles.get(key);
  return stage?.closest?.('.quiz-card')?false:state.preferences.aiMarks?.value!==false;
};
let lightScale=100, magnifying=false;
const lightFrame=by('light-scroll'), lightStage=by('light-stage'), lightImage=by('light-image');
enablePan(lightFrame);
const magnifier=node('span','','image-magnifier');
magnifier.hidden=true;
magnifier.setAttribute('aria-hidden','true');
lightStage.append(magnifier);
lightStage.addEventListener('pointermove',event=>{
  if (!magnifying||event.pointerType!=='mouse') return;
  const box=lightStage.getBoundingClientRect(), diameter=144, zoom=2.2;
  const x=event.clientX-box.left, y=event.clientY-box.top;
  const clamp=(value,end)=>Math.max(0,Math.min(value,Math.max(0,end-diameter)));
  magnifier.hidden=false;
  const left=clamp(x-diameter/2,box.width),top=clamp(y-diameter/2,box.height);
  magnifier.style.left=left+'px';magnifier.style.top=top+'px';
  magnifier.style.backgroundSize=box.width*zoom+'px '+box.height*zoom+'px';
  magnifier.style.backgroundPosition=(x-left-x*zoom)+'px '+(y-top-y*zoom)+'px';
});
lightStage.addEventListener('pointerleave',()=>{magnifier.hidden=true;});


function positionMark(element,{x,y,w,h}) {
  for (const [key,value] of Object.entries({x,y,w,h})) element.style.setProperty('--m'+key,value+'%');
}
function paintPictureLayers() {
  for (const [stageIndex,stage] of [...document.querySelectorAll('[data-picture]')].entries()) {
    const id=stage.dataset.picture, source=course.pictures[id];
    stage.querySelector('.picture-layer')?.remove();
    if (!source) continue;
    const layer=node('div','','picture-layer');
    const aiVisible=showPictureAI(id,stage);
    if (aiVisible) for (const [index,mark] of (source.highlights||[]).entries()) {
      const title=[mark.label,mark.note].filter(Boolean).join(' · ')||'原图重点';
      const tooltip=node('span',title,'picture-note');
      tooltip.id='image-tip-'+id+'-'+index+'-'+(stage===lightStage?'zoom':stageIndex);
      tooltip.setAttribute('role','tooltip');
      const control=button('',()=>{
        const pinned=control.getAttribute('aria-pressed')==='true';
        for (const selected of layer.querySelectorAll('[aria-pressed=true]')) selected.setAttribute('aria-pressed','false');
        control.setAttribute('aria-pressed',String(!pinned));
      },{className:'picture-mark ai mark-'+mark.color,pressed:false});
      control.setAttribute('aria-label',plain(mark.label||'原图重点'));
      control.setAttribute('aria-describedby',tooltip.id);
      positionMark(control,mark);
      positionMark(tooltip,{...mark,x:Math.min(mark.x,40)});
      layer.append(control,tooltip);
    }
    stage.append(layer);
    const toggle=stage.closest('figure')?.querySelector('.picture-toggle');
    if (toggle) {
      toggle.setAttribute('aria-pressed',String(aiVisible));
      toggle.textContent='原图荧光笔：'+(aiVisible?'开':'关');
    }
  }
}
function resizeLight() {
  const natural=lightImage.naturalWidth||lightFrame.clientWidth;
  const base=Math.min(natural,lightFrame.clientWidth);
  lightStage.style.width=Math.max(1,base*lightScale/100)+'px';
}
function openImage(id) {
  const source=course.pictures[id];
  if (!source) return;
  lightScale=100;
  lightStage.dataset.picture=id;
  lightImage.onload=resizeLight;
  lightImage.src=source.src;lightImage.alt=plain(source.caption||'教材原图');
  magnifying=false;magnifier.hidden=true;
  magnifier.style.backgroundImage='url("'+lightImage.src+'")';
  const related=source.detailOf||id;
  const files=[related,...Object.keys(course.pictures).filter(key=>course.pictures[key].detailOf===related)];
  const tools=by('light-tools'), slider=node('input'), meter=node('output','100%');
  slider.type='range';slider.min='50';slider.max='300';slider.value='100';slider.step='1';
  slider.setAttribute('aria-label','放大比例');
  slider.oninput=()=>{lightScale=Number(slider.value);meter.textContent=lightScale+'%';resizeLight();};
  const label=node('label','缩放');label.append(slider,meter);
  const toggle=button('原图荧光笔：'+(showPictureAI(id)?'开':'关'),()=>{
    pictureToggles.set(id,!showPictureAI(id));
    toggle.setAttribute('aria-pressed',String(showPictureAI(id)));
    toggle.textContent='原图荧光笔：'+(showPictureAI(id)?'开':'关');
    paintPictureLayers();
  },{pressed:showPictureAI(id)});
  const magnifierButton=button('放大镜',()=>{
    magnifying=!magnifying;
    magnifierButton.setAttribute('aria-pressed',String(magnifying));
    if (!magnifying) magnifier.hidden=true;
  },{id:'image-magnifier-toggle',pressed:false});
  tools.replaceChildren(label,magnifierButton);
  if (source.highlights?.length) tools.append(toggle);
  if (files.length>1) tools.append(options('light-file','查看',files.filter(key=>course.pictures[key]).map((key,index)=>
    [key,index?'细节图 '+index:'教材原图']),id,value=>openImage(value)));
  by('light-caption').replaceChildren(node('span',source.caption),cited(source.source||'',source.sourceRef));
  if (!by('lightbox').open) {
    const close=by('close-image');
    close.classList.toggle('quiet-focus',!keyboardActivation);
    by('lightbox').showModal();
    focusNavigation(close);
  }
  resizeLight();paintPictureLayers();lightFrame.scrollTo(0,0);
}
"""
