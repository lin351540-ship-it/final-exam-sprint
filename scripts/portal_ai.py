"""AI companion drawer for official web chat and local learning notes."""

JS = r"""
const webShell=new URLSearchParams(location.search).get('embed')==='1' &&
  new URLSearchParams(location.search).get('shell')==='webview2';
const aiMobile=matchMedia('(max-width:1023px)');
const embeddedProviders=new Set(['豆包','Kimi','腾讯元宝','智谱清言','文心一言','讯飞星火']);
let requestContext=null,lastProvider='',dockWindow=null,dockUrl='',companion=null,folded=false;
function companionWidth(width) {
  return Math.max(360,Math.min(680,Math.round(width)));
}
function renderCompanionControls() {
  by('ai-fold').hidden=!companion||folded;
  by('ai-expand').hidden=!folded;
  by('ai-workbench').hidden=folded;
  by('ai-drawer').inert=aiMobile.matches&&Boolean(companion);
  by('ai-frame-close').textContent=aiMobile.matches?'返回提问区':'关闭聊天栏';
  by('layout').classList.toggle('ai-folded',folded);
  by('ai-fold').setAttribute('aria-expanded',String(!folded));
  by('ai-expand').setAttribute('aria-expanded',String(!folded));
  by('ai-resize').setAttribute('aria-valuenow',preference('aiWidth',440));
}
function closeCompanion() {
  const panel=by('ai-companion');
  if (!companion) return;
  companion=null;folded=false;panel.hidden=true;
  by('ai-frame-host').replaceChildren();
  for (const control of by('domestic').children)
    if (control.dataset?.provider) control.setAttribute('aria-pressed','false');
  by('layout').classList.remove('ai-embedded');
  renderCompanionControls();
}
function embedCompanion(name,url) {
  const panel=by('ai-companion');
  if (!companion) navOpen=false;
  if (companion?.url!==url) {
    const frame=node('iframe');
    frame.title=name+'官网聊天';
    frame.referrerPolicy='no-referrer';
    const trusted=embeddedProviders.has(name)&&new URL(url).origin!==location.origin;
    const sandbox='allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox';
    frame.setAttribute('sandbox',sandbox+(trusted?' allow-same-origin':''));
    frame.src=url;
    by('ai-frame-host').replaceChildren(frame);
  }
  companion={name,url};
  by('ai-frame-title').textContent=name;
  by('ai-external').href=url;
  for (const control of by('ai-frame-sites').children)
    control.setAttribute('aria-pressed',String(control.dataset.frameProvider===name));
  for (const control of by('domestic').children)
    if (control.dataset?.provider) control.setAttribute('aria-pressed',String(control.dataset.provider===name));
  panel.hidden=false;
  by('layout').classList.add('ai-embedded');
  renderCompanionControls();
  showPanels();
}
function popupGeometry() {
  const {availLeft=0,availTop=0,availHeight,availWidth}=window.screen;
  const workWidth=availWidth||innerWidth,height=availHeight||innerHeight;
  const outerWidth=Math.min(workWidth,460,Math.max(360,Math.floor(workWidth*.34)));
  const width=Math.max(1,outerWidth-16), innerHeightAvailable=Math.max(1,height-104);
  const edge=Math.min(availLeft+workWidth,window.screenX+(window.outerWidth||workWidth));
  const left=Math.max(availLeft,Math.min(availLeft+workWidth-outerWidth,edge-outerWidth));
  return {width,height:innerHeightAvailable,left,top:availTop};
}
function openDock(url) {
  const {width,height,left,top}=popupGeometry();
  const features='popup=yes,width='+width+',height='+height+',left='+left+',top='+top;
  try {
    if (!dockWindow||dockWindow.closed) {
      dockWindow=window.open(url,'qimo_ai_companion_dock',features);
      if (dockWindow) dockWindow.opener=null;
    } else {
      try {dockWindow.moveTo?.(left,top);} catch {}
      if (dockUrl!==url) dockWindow.location.replace(url);
    }
    if (!dockWindow) return false;
    dockWindow.focus();dockUrl=url;
    return true;
  } catch {dockWindow=null;dockUrl='';return false;}
}
function paintAskReference() {
  const text=questionReference(requestContext);
  by('ai-reference').hidden=!text;
  by('ask-context').textContent=text;
  paintBundleSize();
}
function ask({id='',excerpt='',memories,fromSelection=false,kind='引用'}={}) {
  if (!aiOpen) lastDrawerTrigger=document.activeElement;
  requestContext={id,excerpt,memories,kind:fromSelection?'选文':kind};
  lastProvider=companion?.name||'';
  paintAskReference();
  by('popup-link').hidden=true;
  aiOpen=true;
  if (aiMobile.matches) navOpen=false;
  closeAnnotationBar();
  by('ai-status').hidden=true;
  showPanels();
  by('ai-workbench').scrollTop=0;
  if (!companion) focusNavigation(by('ai-close'));
}
async function copyPrompt(text) {
  if (androidReader) return androidReader.copy(text);
  try {
    if (navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(text);
      return true;
    }
  } catch {}
  const fallback=node('textarea');
  fallback.value=text;
  by('clipboard-fallback').append(fallback);
  fallback.select();
  let copied=false;
  try { copied=document.execCommand('copy'); } catch {}
  fallback.remove();
  return copied;
}
function launchSite(name,url,official) {
  if (official) {
    change('preferences','lastAI',{value:name});
    markLastAI();
  }
  const prompt=buildPrompt();
  lastProvider=name;
  const link=by('popup-link');
  link.hidden=true;
  if (webShell&&official&&parent!==window&&location.origin!=='null') {
    parent.postMessage({type:'qimo:book-ask',provider:name,prompt},location.origin);
    notice('已把提示词送到双栏工作台。');
    return;
  }
  const copied=prompt?copyPrompt(prompt):Promise.resolve(false);
  link.href=url;
  if (androidReader) {
    androidReader.openExternal(url);
    copied.then(ok=>notice(ok?'已复制提问词，可在浏览器里的 AI 对话框粘贴。':'请手动复制提问词。'));
    return;
  }
  if (aiMobile.matches&&official&&!embeddedProviders.has(name)) {
    link.hidden=false;
    link.click();
    copied.then(ok=>notice(ok?'已复制提问词，在 AI 对话框粘贴即可。':'如未打开新标签，点「直接打开 AI 官网」。'));
    return;
  }
  if (!official||embeddedProviders.has(name)) {
    embedCompanion(name,url);
    if(aiMobile.matches) by('ai-frame-close').focus();
    copied.then(ok=>notice(ok?'已复制提问词，点右侧对话框粘贴。':'请手动复制提问词。'));
    return;
  }
  const opened=openDock(url);
  link.hidden=opened;
  copied.then(ok=>notice((ok?'已复制提问词。':'浏览器未允许自动复制，请手动复制。')+
    (opened?'已请求在右侧打开 '+name+' 独立小窗。':'点「直接打开 AI 官网」继续。')));
}
function renderSites() {
  const group=by('sites');
  group.replaceChildren();
  for (const [key,site] of Object.entries(state.sites).filter(([,item])=>!item.deleted)) {
    group.append(row(providerButton(site.name,()=>launchSite(site.name,site.url,false),'custom'),
      button('移除',()=>{change('sites',key,{deleted:true});renderSites();notice('已移除该网站。');})));
  }
}
function markLastAI() {
  const name=state.preferences.lastAI?.value;
  for (const item of document.querySelectorAll('[data-provider],[data-frame-provider]')) {
    const chosen=(item.dataset.provider||item.dataset.frameProvider)===name;
    item.querySelector('.last-ai-label')?.remove();
    if (chosen) {
      const badge=node('small','上次使用','last-ai-label');
      item.append(badge);
    }
  }
}
function initProviders() {
  const sites={...course.providers.domestic,...course.providers.international};
  const groups=[['domestic',[...embeddedProviders]],['domestic-extra',['DeepSeek','通义千问']],
    ['international',['ChatGPT','Claude','Gemini']]];
  for (const [target,names] of groups) for (const name of names) {
    const launch=()=>launchSite(name,sites[name],true);
    const item=providerButton(name,launch);
    item.dataset.provider=name;
    if (embeddedProviders.has(name)) {
      item.setAttribute('aria-pressed','false');
      const shortcut=providerButton(name,launch);
      shortcut.dataset.frameProvider=name;
      shortcut.setAttribute('aria-pressed','false');
      by('ai-frame-sites').append(shortcut);
    } else {
      item.title=name+'在独立小窗打开';
      const mark=node('span',target==='domestic-extra'?'独立窗':'↗','provider-external');
      mark.setAttribute('aria-hidden','true');
      item.append(mark);
    }
    by(target).append(item);
  }
  renderSites();
  markLastAI();
}
function addSite() {
  const name=by('site-name').value.trim(), url=publicSite(by('site-url').value);
  if (!name||domains.has(name)||!url) {
    notice('请填写新名称和以 https:// 开头的 AI 网站地址。');
    return;
  }
  const existing=Object.entries(state.sites).find(([,site])=>!site.deleted&&site.name===name);
  change('sites',existing?.[0]||makeId(),{name,url});
  by('site-name').value=by('site-url').value='';
  renderSites();
  notice('已保存自定义 AI。');
}
by('nav-toggle').onclick=()=>{
  navOpen=!navOpen;
  if (navOpen&&narrow.matches) {aiOpen=false;closeCompanion();}
  showPanels();
};
by('brand').onclick=()=>selectPage('overview');
by('theme').onclick=()=>{
  setPreferences({theme:document.documentElement.dataset.theme==='dark'?'light':'dark'});
  updateTheme();
};
by('save-html').onclick=saveCurrentHTML;
by('save-desktop').onclick=saveHTML;
by('clear-ask-context').onclick=()=>{requestContext=null;paintAskReference();by('prompt').focus();};
by('guide-open').onclick=()=>selectPage('guide');
by('close-image').onclick=()=>by('lightbox').close();
by('ai-open').onclick=()=>ask({id:screen==='study'&&drill?chapterId:''});
by('ai-close').onclick=closeDrawer;
by('ai-sheet-handle').onclick=closeDrawer;
by('overlay').onclick=()=>{
  if (aiOpen) closeDrawer();
  else {navOpen=false;showPanels();by('nav-toggle').focus();}
};
by('copy-prompt').onclick=async()=>{
  const text=buildPrompt();
  if (!text) {by('prompt').focus();notice('写下问题，或从正文、章节和题目添加引用。');return;}
  const copied=await copyPrompt(text);
  if (!copied) {by('manual-copy').value=text;by('manual-copy-dialog').showModal();by('manual-copy').select();}
  notice(copied?'已复制问题与引用。':'请手动复制这段文字。');

};
by('copy-chapter-progress').onclick=()=>{
  const chapter=activeStudyChapter();
  if(chapter) copyStudyBundle(chapter); else notice('还没有可复制的章节。');
};
by('copy-course-progress').onclick=()=>copyStudyBundle();
by('save-study-bundle').onclick=()=>saveStudyProgress(true);
by('save-chapter-bundle').onclick=()=>{const chapter=studyChapter(requestContext?.id);if(chapter) saveStudyProgress(true,chapter);};
by('save-study-progress').onclick=()=>saveStudyProgress();
by('add-site').onclick=addSite;
by('paste-receipt').onclick=async()=>{
  try {by('receipt').value=cleanText(await navigator.clipboard.readText());}
  catch {notice('浏览器未允许读取剪贴板，请手动粘贴。');}
  by('receipt').focus();
};
by('apply-receipt').onclick=()=>{
  if (addReceipt(by('receipt').value,requestContext?.id||chapterId,lastProvider)) by('receipt').value='';
};
document.addEventListener('keydown',event=>{
  if (event.key==='Escape'&&!document.querySelector('dialog[open]')) {
    if (aiOpen) closeDrawer();
    else if (navOpen&&narrow.matches) {navOpen=false;showPanels();by('nav-toggle').focus();}
  }
});
narrow.addEventListener('change',()=>{
  navOpen=!narrow.matches;
  if (screen==='map') render(); else showPanels();
});
if (webShell&&parent!==window&&location.origin!=='null') {
  window.addEventListener('message',event=>{
    if (event.source!==parent||event.origin!==location.origin||event.data?.type!=='qimo:theme') return;
    if (['light','dark'].includes(event.data.theme)) updateTheme(event.data.theme);
  });
}

function initCompanion() {
  by('ai-fold').onclick=()=>{folded=true;renderCompanionControls();by('ai-expand').focus();};
  by('ai-expand').onclick=()=>{folded=false;renderCompanionControls();by('ai-fold').focus();};
  by('ai-frame-close').onclick=()=>{closeCompanion();by('ai-close').focus();};
  by('ai-refresh').onclick=()=>{if(companion) by('ai-frame-host').firstElementChild.src=companion.url;};
  const handle=by('ai-resize'),root=document.documentElement;
  let drag=null;
  const paint=width=>{
    const next=companionWidth(width);
    root.style.setProperty('--ai-frame-width',next+'px');
    handle.setAttribute('aria-valuenow',next);
    return next;
  };
  handle.onpointerdown=event=>{
    if (event.button!==0) return;
    const width=by('ai-companion').offsetWidth;
    drag={pointer:event.pointerId,x:event.clientX,width,current:width};
    handle.setPointerCapture(event.pointerId);
    event.preventDefault();
  };
  handle.onpointermove=event=>{
    if(drag?.pointer===event.pointerId) drag.current=paint(drag.width+drag.x-event.clientX);
  };
  handle.onlostpointercapture=()=>{
    if(drag) {setPreferences({aiWidth:companionWidth(drag.current)});drag=null;}
  };
  handle.onkeydown=event=>{
    const adjustment={ArrowLeft:16,ArrowRight:-16}[event.key];
    if (!adjustment) return;
    event.preventDefault();
    setPreferences({aiWidth:paint(by('ai-companion').offsetWidth+adjustment)});
  };
  aiMobile.addEventListener('change',()=>{renderCompanionControls();showPanels();});
}
async function start() {
  database=await openStore();
  if (!androidReader) await restoreHtmlHandle();
  let nativeProgress;
  try { if (androidReader) nativeProgress=JSON.parse(androidReader.readProgress()); } catch {}
  state=merge(state,readLocal(storageKey),nativeProgress);
  persistedResume=state.preferences.resume?.value;
  await persist();
  initStudyTools();
  const topbar=by('topbar');
  const syncBar=()=>document.documentElement.style.setProperty('--reader-topbar-size',topbar.offsetHeight+'px');
  syncBar();
  if (typeof ResizeObserver==='function') new ResizeObserver(syncBar).observe(topbar);
  initCompanion();
  updateTheme();
  initProviders();
  let requested='';
  try { requested=decodeURIComponent(location.hash.slice(1)); } catch {}
  if (['teacher','cram','must','老师讲的必考','考前速背','考前必备','考前速背/必备','考前突击记忆'].includes(requested)) selectPage('cram',{focus:false});
  else if (knownChapter(requested)) selectPage('study',{id:requested,focus:false});
  else render();
  document.documentElement.dataset.ready='true';
}
start();
"""
