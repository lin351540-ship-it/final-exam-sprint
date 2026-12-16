"""Browser-side state merge, receipt parsing, and shareable copies."""

JS = r"""
const $ = selector => document.querySelector(selector);
const by = id => document.getElementById(id);
const course = JSON.parse(by('qimo-course').textContent);
const stateNode = 'qimo-embedded-state';
const androidReader=globalThis.QimoAndroid;
const storageKey = 'qimo-portal-v1:'+course.id;
const legacyDirectKey = storageKey+':direct';
const blank = {updated_at:0, chapters:{}, checks:{}, cards:{}, stars:{}, quizzes:{}, receipts:{}, sites:{}, preferences:{}, annotations:{}};
const cleanText = (value,max=16000) => typeof value === 'string' ? value.slice(0,max) : '';
const idPattern = /^[\w.-]{1,100}$/u;
const plainObject = value => value && typeof value==='object' && !Array.isArray(value);
const own = (obj,key) => Object.hasOwn(obj,key);
const domains = new Set(Object.keys({...course.providers.domestic,...course.providers.international}));
const knownChapter = id => course.chapters.some(chapter=>chapter.id===id);
const safeStamp = value => Number.isSafeInteger(value) && value>0 ? value : 0;
const states = {mastered:'已吃透',review:'待复盘',unseen:'未学'};
const studioCounterLimits={studioStardust:999999,matchBestSec:9999,feynmanCount:99999,gachaCount:99999,clozeBestStreak:9999};
const studioIdLimits={unlockedDecor:16,claimedSeals:24,bossDefeated:12,coveredChapters:64,reciteDone:200};
const studioIdPattern=/^[\w.-]{1,64}$/i;
let state = merge(blank, readEmbedded());

function tarotEntry(value) {
  if (!plainObject(value) || ![Object.prototype,null].includes(Object.getPrototypeOf(value))) return [];
  const {date,cardId,reversed,checked,blessed}=value;
  if (typeof date!=='string' || !/^\d{4}-\d{2}-\d{2}$/.test(date) ||
      typeof cardId!=='string' || !cardId.trim() ||
      ![reversed,checked,blessed].every(flag=>typeof flag==='boolean')) return [];
  const day=new Date(date+'T00:00:00Z');
  if (!Number.isFinite(day.getTime()) || day.toISOString().slice(0,10)!==date) return [];
  return [{date,cardId,reversed,checked,blessed}];
}

function publicSite(input) {
  try {
    const raw=input.trim();
    if (!/^https:\/\//i.test(raw) || /[\s\\\u0000-\u001f]/.test(raw)) return '';
    const url=new URL(raw), host=url.hostname.replace(/\.$/,'');
    if (url.username || url.password || host.length>253) return '';
    if (/^\d+(?:\.\d+){3}$/.test(host)) {
      const [a,b,c]=host.split('.').map(Number);
      if (!a || a===10 || a===127 || a>=224 || (a===100 && b>=64 && b<=127) ||
          (a===169 && b===254) || (a===172 && b>=16 && b<=31) ||
          (a===192 && (b===168 || (b===0 && (c===0||c===2)))) ||
          (a===198 && (b===18 || b===19 || (b===51&&c===100))) || (a===203&&b===0&&c===113)) return '';
    } else if (/^\[/.test(host)) {
      if (!/^\[[23][0-9a-f]{3}:/.test(host) || /^\[2001:db8:/.test(host)) return '';
    } else if (!/^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]{1,62}$/.test(host) ||
        /\.(?:localhost|local|internal|test|invalid|example|onion|lan|home|arpa)$/.test(host)) return '';
    return url.href;
  } catch { return ''; }
}
function normalized(group, key, row) {
  if (!plainObject(row) || !idPattern.test(key) || ['__proto__','constructor','prototype'].includes(key)) return null;
  const updated_at=safeStamp(row.updated_at);
  if (group==='annotations') {
    if (!updated_at) return null;
    if (row.deleted===true) return {updated_at,deleted:true};
    const colored=['amber','mint','rose','sky'].includes(row.color);
    const note=cleanText(row.note,500);
    const normalized={updated_at,color:colored?row.color:'',note};
    if (row.kind==='image'&&!colored||row.kind==='text'&&!colored&&!row.underline&&!note) return null;
    if (row.kind==='image' && own(course.pictures,row.image) &&
        [row.x,row.y,row.w,row.h].every(n=>Number.isFinite(n)&&n>=0&&n<=100) &&
        row.w>0&&row.h>0&&row.x+row.w<=100.01&&row.y+row.h<=100.01)
      return {...normalized,kind:'image',image:row.image,x:row.x,y:row.y,w:row.w,h:row.h,
        chapterId:cleanText(row.chapterId,100),anchor:cleanText(row.anchor,100),view:cleanText(row.view,20)};
    if (row.kind==='text' && (!row.chapterId||knownChapter(row.chapterId)) &&
        ['full','zero','teacher','cram','concepts'].includes(row.view) &&
        Number.isSafeInteger(row.start)&&row.start>=0&&Number.isSafeInteger(row.end)&&row.end>row.start&&row.end<=1000000 &&
        typeof row.text==='string'&&row.text.length===row.end-row.start&&row.text.length<=4000)
      return {...normalized,kind:'text',underline:row.underline===true,chapterId:cleanText(row.chapterId,100),view:row.view,
        sectionId:cleanText(row.sectionId,100),anchor:cleanText(row.anchor,100),
        block:cleanText(row.block,100),start:row.start,end:row.end,text:row.text,
        before:cleanText(row.before,32),after:cleanText(row.after,32)};
    return null;
  }
  if (group==='chapters') return own(states,row.value) ? {updated_at,value:row.value} : null;
  if (group==='checks') return typeof row.value==='boolean' ? {updated_at,value:row.value} : null;
  if (group==='cards') return ['known','again'].includes(row.value) ? {updated_at,value:row.value} : null;
  if (group==='stars') return updated_at && typeof row.value==='boolean' && ['card','quiz'].includes(row.kind) ?
    {updated_at,value:row.value,kind:row.kind} : null;
  if (group==='quizzes') return updated_at && ['pass','miss'].includes(row.value) ?
    {updated_at,value:row.value,...(Number.isFinite(row.score)&&row.score>=0&&row.score<=1?{score:row.score}:{})} : null;
  if (group==='preferences') {
    const value=row.value;
    if (own(studioCounterLimits,key))
      return Number.isInteger(value) && value>=0 && value<=studioCounterLimits[key] ? {updated_at,value} : null;
    if (own(studioIdLimits,key)) {
      if (!Array.isArray(value)) return null;
      const ids=new Set();
      for (const id of value) {
        if (typeof id==='string' && studioIdPattern.test(id)) ids.add(id);
        if (ids.size===studioIdLimits[key]) break;
      }
      return {updated_at,value:[...ids]};
    }
    if (key==='petPos') {
      if (!plainObject(value) || ![Object.prototype,null].includes(Object.getPrototypeOf(value)) ||
          Reflect.ownKeys(value).length!==2) return null;
      const x=Object.getOwnPropertyDescriptor(value,'x')?.value;
      const y=Object.getOwnPropertyDescriptor(value,'y')?.value;
      return [x,y].every(n=>Number.isFinite(n) && n>=0 && n<=100) ? {updated_at,value:{x,y}} : null;
    }
    if (key==='ambientMix') {
      if (!plainObject(value) || ![Object.prototype,null].includes(Object.getPrototypeOf(value))) return null;
      const mix={};
      for (const track of ['rain','fire','library','wind']) {
        const volume=value[track];
        if (own(value,track) && Number.isInteger(volume) && volume>=0 && volume<=100) mix[track]=volume;
      }
      return {updated_at,value:mix};
    }
    if (key==='disciplineTheme' && ['', 'earth','humanities','language','stem','bio','law_econ','cs_arch','editorial'].includes(row.value))
      return {updated_at,value:row.value};
    if ((key==='motion3d' || key==='quoteHidden' || key==='petCollapsed') && typeof row.value==='boolean')
      return {updated_at,value:row.value};
    if (key==='favoriteQuotes' && Array.isArray(row.value) && row.value.every(id=>typeof id==='string'))
      return {updated_at,value:row.value.slice()};
    if (key==='tarotHistory' && Array.isArray(row.value))
      return {updated_at,value:row.value.flatMap(tarotEntry).sort((a,b)=>b.date.localeCompare(a.date)).slice(0,30)};
    if (key==='tarotBlessing' && Number.isInteger(row.value) && row.value>=0 && row.value<=100)
      return {updated_at,value:row.value};
    if (key==='theme' && ['light','dark','system'].includes(row.value)) return {updated_at,value:row.value};
    if ((key==='font'&&Number.isInteger(row.value)&&row.value>=13&&row.value<=22) ||
        (key==='line'&&[1.6,1.85,2.1].includes(row.value)) ||
        (key==='width'&&[720,860,1080].includes(row.value)) ||
        (key==='aiWidth'&&Number.isInteger(row.value)&&row.value>=360&&row.value<=680) ||
        (key==='timerSound'&&typeof row.value==='boolean') ||
        ((['focusMinutes','breakMinutes'].includes(key)||/^focus-\d{4}-\d{2}-\d{2}-[a-f0-9-]{32,36}$/.test(key))&&
          Number.isInteger(row.value)&&row.value>=1&&row.value<=120))
      return {updated_at,value:row.value};
    if (key==='aiMarks' && typeof row.value==='boolean') return {updated_at,value:row.value};
    if (['zhIndent','zhSerif'].includes(key) && typeof row.value==='boolean') return {updated_at,value:row.value};
    if (key==='high' && typeof row.value==='boolean') return {updated_at,value:row.value};
    if (key==='examDate'&&(row.value===''||/^\d{4}-\d{2}-\d{2}$/.test(row.value))) return {updated_at,value:row.value};
    if (key==='examTime'&&(row.value===''||/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(row.value))) return {updated_at,value:row.value};
    if (key==='studyRoute'&&['deep','quick'].includes(row.value)) return {updated_at,value:row.value};
    if (key==='backupAt'&&safeStamp(row.value)) return {updated_at,value:row.value};
    if (key==='lastAI'&&domains.has(row.value)) return {updated_at,value:row.value};
    if (key==='resume'&&updated_at&&plainObject(row.value)&&['study','cram','formats','quiz','cards','map','essay'].includes(row.value.page)) {
      const {page,chapter,point,view}=row.value;
      return {updated_at,value:{page,chapter:knownChapter(chapter)?chapter:'',point:/^point-\d+$/.test(point)?point:'',
        view:['full','zero','teacher','cram','concepts'].includes(view)?view:'full'}};
    }
    return null;
  }
  if (group==='sites') {
    if (row.deleted===true) return {updated_at,deleted:true};
    const url=publicSite(cleanText(row.url,2048)), name=cleanText(row.name,80).trim();
    return url && name && !domains.has(name) ? {updated_at,name,url} : null;
  }
  if (group==='receipts') {
    if (row.deleted===true) return {updated_at,deleted:true};
    const unit=cleanText(row.unit,100), provider=cleanText(row.provider,100), raw=cleanText(row.raw);
    return raw.trim() ? {updated_at,unit,provider,raw,structured:row.structured===true,
      mastered:cleanText(row.mastered,2000),stuck:cleanText(row.stuck,2000),conclusion:cleanText(row.conclusion,4000)} : null;
  }
  return null;
}
function merge(...statesToMerge) {
  const result={updated_at:0};
  for (const group of Object.keys(blank).filter(key=>key!=='updated_at')) result[group]=Object.create(null);
  for (const incoming of statesToMerge) {
    if (!plainObject(incoming)) continue;
    for (const group of Object.keys(result).filter(key=>key!=='updated_at')) {
      if (!plainObject(incoming[group])) continue;
      for (const [key,row] of Object.entries(incoming[group])) {
        const safe=normalized(group,key,row);
        if (!safe) continue;
        const present=result[group][key];
        if (!present || safe.updated_at>present.updated_at ||
            (safe.updated_at===present.updated_at && winsTie(group,safe,present))) result[group][key]=safe;
        result.updated_at=Math.max(result.updated_at,safe.updated_at);
      }
    }
  }
  // Defaults come last so old records (even those without a timestamp) keep their value.
  for (const [key,value] of Object.entries({disciplineTheme:'',motion3d:true,quoteHidden:false,favoriteQuotes:[]}))
    result.preferences[key] ??= {updated_at:0,value};
  return result;
}
function winsTie(group, incoming, current) {
  if (group==='stars' && incoming.value!==current.value) return incoming.value===false;
  if (Boolean(incoming.deleted)!==Boolean(current.deleted)) return incoming.deleted===true;
  return JSON.stringify(incoming)>JSON.stringify(current);
}
function readEmbedded() {
  try { return JSON.parse(by(stateNode).textContent); } catch { return {}; }
}
function readLocal(key) {
  try { return JSON.parse(localStorage.getItem(key)); } catch { return null; }
}
function setLocal(key,value) {
  try { localStorage.setItem(key,JSON.stringify(value)); return true; } catch { return false; }
}
function openStore() {
  return new Promise(resolve=>{
    let finished = false;
    const finish = value => {
      if (finished) { value?.close(); return; }
      finished=true; clearTimeout(timer); resolve(value);
    };
    const timer=setTimeout(()=>finish(null),1500);
    try {
      const request=indexedDB.open('qimo-portal',1);
      request.onupgradeneeded=()=>request.result.createObjectStore('courses');
      request.onsuccess=()=>finish(request.result);
      request.onerror=request.onblocked=()=>finish(null);
    } catch { finish(null); }
  });
}
let database=null;
function indexedMerge(incoming) {
  return new Promise((resolve,reject)=>{
    if (!database) { reject(new Error('存储不可用')); return; }
    const tx=database.transaction('courses','readwrite'), store=tx.objectStore('courses');
    const request=store.get(storageKey);
    let combined;
    request.onsuccess=()=>{
      combined=withCardMemories(merge(request.result,incoming));
      store.put(combined,storageKey);
    };
    tx.oncomplete=()=>resolve(combined);
    tx.onerror=tx.onabort=()=>reject(new Error('存储不可用'));
  });
}
let queue=Promise.resolve(), storageMessage='正在检查本机自动保存状态…';
function storageStatus(message) {
  storageMessage=message;
  if (by('storage-status')) paintSavedStatus();
}
function persist() {
  const revision=++capsuleRevision;
  const resume=state.preferences.resume?.value;
  // WebView can be stopped before its asynchronous IndexedDB commit.
  if (androidReader&&androidReader.storeProgress(JSON.stringify(state))) {
    persistedResume=resume;
    storageStatus('已自动保存在这台 Android 设备');
  }
  if (capsuleHandle) {
    clearTimeout(capsuleTimer);
    capsuleStatus('正在更新本地进度备份…');
  }
  queue=queue.then(async()=>{
    try {
      const stored=await indexedMerge(state);
      state=withCardMemories(merge(state,stored));
      persistedResume=state.preferences.resume?.value;
      if (Object.keys(state.annotations).length||Object.keys(state.preferences).length) setLocal(storageKey,state);
      storageStatus(androidReader?'已自动保存在这台 Android 设备':'已自动保存在这台设备的浏览器');
    } catch {
      state=withCardMemories(merge(state,readLocal(storageKey)));
      const saved=setLocal(storageKey,state);
      if (saved) persistedResume=state.preferences.resume?.value;
      storageStatus(saved ? '已自动保存在这台设备的浏览器' :
        '浏览器无法自动保存。离开前请下载进度备份文件，或另存带进度的复习网页。');
    }
    if (by('continue-study')) by('continue-study').hidden=!validResume();
    if (revision===capsuleRevision) {
      autoSyncCapsule();
      if (typeof window.scheduleAutoOverwriteHTML==='function') window.scheduleAutoOverwriteHTML();
    }
  });
  return queue;
}
function change(group,key,value) {
  const stamp=Math.max(Date.now(),state.updated_at+1);
  state=merge(state,{[group]:{[key]:{...value,updated_at:stamp}}});
  if (group==='annotations') setLocal(storageKey,state);
  return persist();
}
async function resetCourseStudyState() {
  await queue;
  const keptPrefs={};
  for (const k of ['theme','font','line','width','aiWidth','timerSound','zhIndent','zhSerif','examDate','examTime','studyRoute',
                   'disciplineTheme','motion3d','quoteHidden','favoriteQuotes',
                   'studioStardust','unlockedDecor','claimedSeals','ambientMix','petCollapsed','petPos']) {
    if (state.preferences[k]) keptPrefs[k]=state.preferences[k];
  }
  const updated_at=Math.max(Date.now(),state.updated_at+1);
  if (state.preferences.matchBestSec) keptPrefs.matchBestSec={updated_at,value:0};
  state={...merge(blank),updated_at,preferences:keptPrefs};
  persistedResume=null;
  if (typeof attempts!=='undefined') attempts.clear();
  if (typeof writtenMarks!=='undefined') writtenMarks.clear();
  if (typeof quizNotes!=='undefined') quizNotes.clear();
  setLocal(storageKey,state);
  if (androidReader) try { androidReader.storeProgress(JSON.stringify(state)); } catch {}
  if (database) {
    await new Promise(resolve=>{
      try {
        const tx=database.transaction('courses','readwrite');
        tx.objectStore('courses').put(state,storageKey);
        tx.oncomplete=tx.onerror=tx.onabort=()=>resolve();
      } catch {resolve();}
    });
  }
  if (by('continue-study')) by('continue-study').hidden=true;
  if (typeof window.scheduleAutoOverwriteHTML==='function') window.scheduleAutoOverwriteHTML();
}

function isStarred(id,kind) {
  return state.stars[id]?.kind===kind && state.stars[id].value===true;
}
function withCardMemories(snapshot) {
  const receipts=Object.create(null);
  for (const card of course.cards) {
    const {id,chapter,title,qtype}=card;
    const star=snapshot.stars[id], rating=snapshot.cards[id];
    for (const [key,record,provider] of [
      ['star-'+id,star?.kind==='card' ? star : null,'已标星闪卡'],
      ['card-mem-'+id,rating,rating?.value==='again'?'没熟闪卡':'已会闪卡']
    ]) {
      if (!record) continue;
      const updated_at=record.updated_at, deleted=record.value===false;
      const existing=snapshot.receipts[key];
      if (existing?.updated_at===updated_at && Boolean(existing.deleted)===deleted) continue;
      const summary=[qtype,title,card.reciteItems||card.fullAnswer||card.plainLogic||card.hint].filter(Boolean).join(' · ');
      const raw=readableSources(summary);
      receipts[key]=deleted ? {updated_at,deleted:true} : {updated_at,unit:chapter,provider,raw,conclusion:raw};
    }
  }
  if (!Object.keys(receipts).length) return snapshot;
  // Card status is authoritative for its companion receipts, including on imports.
  return merge({...snapshot,receipts:{...snapshot.receipts,...receipts}});
}
function syncCardToMemory(card,{starred,rating}={}) {
  const updated_at=Math.max(Date.now(),state.updated_at+1);
  const patch={};
  if (typeof starred==='boolean') patch.stars={[card.id]:{updated_at,kind:'card',value:starred}};
  if (rating) patch.cards={[card.id]:{updated_at,value:rating}};
  if (rating==='again' && knownChapter(card.chapter))
    patch.chapters={[card.chapter]:{updated_at,value:'review'}};
  state=withCardMemories(merge(state,patch));
  return persist();
}
function importFlaggedCardsToMemory() {
  state=withCardMemories(state);
  return persist();
}

const embeddedDocument=document.documentElement.cloneNode(true);
function exportStamp(date=new Date()) {
  const pad=value=>String(value).padStart(2,'0');
  return date.getFullYear()+pad(date.getMonth()+1)+pad(date.getDate())+'-'+pad(date.getHours())+pad(date.getMinutes());
}
const fileBase=course.course.replace(/[<>:"/\\|?*\u0000-\u001f]/g,'_').replace(/[ .]+$/g,'').slice(0,100)||'课程';
function download(blob,name) {
  if (androidReader) {
    if (blob.size>48*1024*1024) {notice('文件超过 Android 版导出上限（48 MB）。');return;}
    const reader=new FileReader();
    reader.onerror=()=>notice('无法准备导出文件。');
    reader.onload=()=>androidReader.save(name,blob.type||'application/octet-stream',String(reader.result).split(',')[1]);
    reader.readAsDataURL(blob);
    return;
  }
  const href=URL.createObjectURL(blob), link=document.createElement('a');
  link.href=href;
  link.download=name;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(()=>URL.revokeObjectURL(href),30000);
}
function serial(value) {
  return JSON.stringify(value).replace(/<\//g,'<\\/').replace(/[\u2028\u2029]/g, c=>c==='\u2028'?'\\u2028':'\\u2029');
}
function exportState() {
  const keys = [readLocal(legacyDirectKey)?.key]
    .filter(key=>typeof key==='string' && key.trim()).sort((a,b)=>b.length-a.length);
  const snapshot=merge(state);
  // Only the schema's own fields are serialized. Also remove keys accidentally pasted as notes.
  for (const group of ['receipts','sites','annotations']) {
    for (const row of Object.values(snapshot[group])) {
      for (const field of Object.keys(row)) {
        if (typeof row[field]!=='string') continue;
        if (group==='receipts' && field!=='unit') row[field]=readableSources(row[field]);
        for (const key of keys) if (row[field].includes(key)) {
          row[field]=field==='url' ? '' : row[field].replaceAll(key,'[已移除]');
        }
      }
    }
  }
  return merge(snapshot);
}
function progressHTML(identity=newFileIdentity()) {
  const copy=embeddedDocument.cloneNode(true);
  copy.querySelector('meta[name=qimo-file]').content=identity;
  copy.querySelector('#'+stateNode).textContent=serial(exportState());
  return new Blob(['<!doctype html>\n',copy.outerHTML],{type:'text/html;charset=utf-8'});
}
const htmlSaveOptions=suggestedName=>({suggestedName,
  types:[{description:'期末复习总册',accept:{'text/html':['.html']}}]});
const newFileIdentity=()=>makeId().replaceAll('-','')+'.0';
const pageIdentity=by('qimo-course').ownerDocument.querySelector('meta[name=qimo-file]').content;
let diskIdentity=pageIdentity, diskStamp=null;
const htmlCopyName=()=>fileBase+'-带进度复习总册-'+exportStamp()+'.html';
const htmlHandleKey=course.id+'|'+location.origin+location.pathname;
let savedHtmlHandle=null,htmlSaving=false;
let htmlHandleStore=null;
function openHtmlHandleStore() {
  return new Promise(resolve=>{
    let finished=false;
    const finish=store=>{
      if (finished) {store?.close();return;}
      finished=true;clearTimeout(timer);resolve(store);
    };
    const timer=setTimeout(()=>finish(null),1500);
    try {
      const request=indexedDB.open('qimo_handles',1);
      request.onupgradeneeded=()=>request.result.createObjectStore('html');
      request.onsuccess=()=>finish(request.result);
      request.onerror=request.onblocked=()=>finish(null);
    } catch {finish(null);}
  });
}
function accessHtmlHandle(method,handle) {
  return new Promise(resolve=>{
    try {
      if(!htmlHandleStore) {resolve(null);return;}
      const tx=htmlHandleStore.transaction('html',method==='get'?'readonly':'readwrite');
      const store=tx.objectStore('html');
      const request=method==='put'?store.put(handle,htmlHandleKey):store[method](htmlHandleKey);
      tx.oncomplete=()=>resolve(request.result??null);
      tx.onerror=tx.onabort=()=>resolve(null);
    } catch {resolve(null);}
  });
}
async function restoreHtmlHandle() {
  htmlHandleStore=await openHtmlHandleStore();
  const handle=await accessHtmlHandle('get');
  if (handle&&!savedHtmlHandle&&handle.kind==='file') savedHtmlHandle=handle;
}
async function writeProgressHTML(handle,identity,verify) {
  let writer;
  try {
    writer=await handle.createWritable({mode:'exclusive'});
    if (verify) await verify(handle);
    await writer.write(progressHTML(identity));
    await writer.close();
  } catch(error) {
    if(writer) await writer.abort().catch(()=>{});
    throw error;
  }
}
function htmlSourceName() {
  try {
    const name=decodeURIComponent(location.pathname.split('/').pop());
    if(name&&/\.html$/i.test(name)&&!/[\\/]/.test(name)) return name;
  } catch {}
  return fileBase+'-期末复习总册.html';
}
let saveStatusTimer;
function saveResult(message) {
  const status=by('save-result');
  status.textContent=message;status.hidden=false;
  clearTimeout(saveStatusTimer);
  saveStatusTimer=setTimeout(()=>{status.hidden=true;},9000);
}
async function verifyCurrentFile(handle) {
  if (handle.name!==htmlSourceName()) throw new Error('请选择同名原文件：'+htmlSourceName()+'。');
  const file=await handle.getFile();
  const head=await file.slice(0,65536).text();
  // The marker is placed before the course data; it distinguishes copies created by Save As.
  const match=head.match(/<meta name="qimo-file" content="([a-f0-9]{32}\.\d+)">/i);
  const initialStamp=Date.parse(document.lastModified);
  const changed=diskStamp!==null ? file.lastModified!==diskStamp :
    diskIdentity===pageIdentity && Number.isFinite(initialStamp) &&
      Math.floor(file.lastModified/1000)!==Math.floor(initialStamp/1000);
  if (match?.[1]!==diskIdentity || changed) {
    throw new Error('所选文件与当前页面不一致，或文件已在别处更新。请重新打开需要保存的 HTML。');
  }
  diskStamp=file.lastModified;
}
async function saveCurrentHTML() {
  if (htmlSaving) return;
  if (androidReader||location.protocol!=='file:'||typeof window.showOpenFilePicker!=='function') {
    saveResult('此处不能原地写入。可到「保存与备份」下载带进度的 HTML 或进度备份。');return;
  }
  htmlSaving=true;
  try {
    let handle=savedHtmlHandle;
    const mode={mode:'readwrite'};
    if (!handle) {
      saveResult('请选择当前打开的原文件：'+htmlSourceName()+'。');
      [handle]=await window.showOpenFilePicker({multiple:false,types:htmlSaveOptions('').types});
      await verifyCurrentFile(handle);
    }
    if (await handle.queryPermission(mode)!=='granted'&&await handle.requestPermission(mode)!=='granted')
      throw new Error('写入授权已拒绝。可再次选择原文件，或下载进度备份。');
    await verifyCurrentFile(handle);
    const [id,revision]=diskIdentity.split('.');
    const identity=id+'.'+(Number(revision)+1);
    await writeProgressHTML(handle,identity,verifyCurrentFile);
    diskIdentity=identity;
    diskStamp=(await handle.getFile()).lastModified;
    savedHtmlHandle=handle;
    void accessHtmlHandle('put',handle);
    saveResult('已保存到原文件「'+handle.name+'」。');
  } catch (error) {
    if (error.name!=='AbortError') {
      savedHtmlHandle=null;
      void accessHtmlHandle('delete');
    }
    saveResult(error.name==='AbortError'?'已取消原文件保存。当前学习记录仍在本页。':
      error.constructor===Error?error.message:'未能写入原文件。当前学习记录仍在本页，可下载备份。');
  } finally {htmlSaving=false;}
}
function downloadHTMLCopy() {
  download(progressHTML(),htmlCopyName());
  markBackup();
  saveResult(androidReader?'请选择复习网页副本的保存位置。':'已请求下载带进度的 HTML。可在浏览器下载列表中找到文件。');
}
async function saveHTML() {
  if (htmlSaving) return;
  if (androidReader||typeof window.showSaveFilePicker!=='function') {
    saveResult('此浏览器无法直接选桌面。可在「保存与备份」下载 HTML 副本，再在保存窗口选桌面，或从下载文件夹移过去。');
    return;
  }
  htmlSaving=true;
  try {
    const handle=await window.showSaveFilePicker({...htmlSaveOptions(htmlCopyName()),startIn:'desktop'});
    if (savedHtmlHandle&&await handle.isSameEntry(savedHtmlHandle) || (await handle.getFile()).size)
      throw new Error('请选择一个新的文件名，已有文件未被覆盖。');
    await writeProgressHTML(handle,newFileIdentity());
    markBackup();
    saveResult('已保存到所选位置：「'+handle.name+'」。此标签页仍绑定原文件。');
  } catch (error) {
    saveResult(error.name==='AbortError'?'已取消另存。当前学习记录仍在本页。':
      error.constructor===Error?error.message:'未能另存 HTML。当前学习记录仍在本页，可下载备份。');
  } finally {htmlSaving=false;}
}
function capsuleContents() {
  return serial({version:1,course_id:course.id,course:course.course,state:exportState()});
}
const backupName=()=>fileBase+'-复习进度-'+exportStamp()+'.qimo.json';
const backupType='application/json';
function paintBackupTime() {
  const status=by('last-backup');
  if (!status) return;
  const last=state.preferences.backupAt?.value;
  const days=last?Math.max(0,Math.floor((Date.now()-last)/86400000)):0;
  status.textContent='上次备份：'+(!last?'尚未备份':days?days+' 天前':
    Date.now()-last<60000?'刚刚':'今天 '+new Date(last).toLocaleTimeString('zh-CN',{hour:'2-digit',minute:'2-digit'}));
}
function markBackup() {
  change('preferences','backupAt',{value:Date.now()});
  paintBackupTime();
}
function saveCapsule() {
  markBackup();
  download(new Blob([capsuleContents()],{type:backupType}),backupName());
  notice(androidReader?'请在系统文件选择器选保存位置。':'已下载进度备份文件。');
}
async function shareProgress() {
  if (androidReader) {saveCapsule();return;}
  const file=new File([capsuleContents()],backupName(),{type:backupType});
  const title=course.course+'复习进度';
  const text='这是我的期末复习进度备份，打开总册导入即可接着学';
  const payload={title,text,files:[file]};
  try {
    if (typeof navigator.share==='function'&&navigator.canShare?.({files:[file]})) {
      await navigator.share(payload);
      markBackup();
      notice('已交给系统分享。');
      return;
    }
  } catch (error) {
    if (error.name==='AbortError') {notice('已取消分享。');return;}
  }
  download(file,file.name);
  markBackup();
  void copyPrompt(file.name+'\n'+text);
  notice('此浏览器暂不支持分享文件。已下载「'+file.name+
    '」，可用文件传输功能移到新设备。');
}
let capsuleHandle=null, capsuleTimer, capsuleWrites=Promise.resolve(), capsuleBinding=false, capsuleRevision=0;
let capsuleMessage='';
const canBindCapsule=()=>!androidReader&&!narrow.matches && typeof window.showSaveFilePicker==='function';
function capsuleStatus(message) {
  capsuleMessage=message;
  const status=by('capsule-sync-status');
  if (status) status.textContent=message || (canBindCapsule()?'可以下载备份，或选择本地文件自动保存。':'进度保存在本机浏览器，可手动导出备份文件。');
}
function autoSyncCapsule() {
  if (!capsuleHandle) return;
  clearTimeout(capsuleTimer);
  const handle=capsuleHandle, revision=capsuleRevision;
  const current=()=>capsuleHandle===handle && capsuleRevision===revision;
  capsuleTimer=setTimeout(()=>{
    capsuleWrites=capsuleWrites.then(async()=>{
      if (!current()) return;
      let writer;
      try {
        if (await handle.queryPermission({mode:'readwrite'})!=='granted') throw new Error('文件权限已失效');
        if (!current()) return;
        writer=await handle.createWritable();
        if (!current()) { await writer.abort(); return; }
        await writer.write(capsuleContents());
        await writer.close();
        if (current()) capsuleStatus('已自动保存到本地进度文件（'+new Date().toLocaleTimeString('zh-CN',{hour12:false})+'）');
      } catch {
        if (writer) await writer.abort().catch(()=>{});
        if (current()) {
          unbindCapsuleSync('本地文件暂时写不进去，可重新选择文件或手动下载备份。');
        }
      }
    });
  },300);
}
async function bindCapsuleSync() {
  if (!canBindCapsule() || capsuleBinding) return;
  capsuleBinding=true;
  try {
    const handle=await window.showSaveFilePicker({suggestedName:backupName(),
      types:[{description:'复习进度备份 (.qimo.json)',accept:{'application/json':['.qimo.json']}}]});
    await capsuleWrites;
    if (!handle.name.toLowerCase().endsWith('.qimo.json')) throw new Error('请选择 .qimo.json 文件。');
    const file=await handle.getFile();
    // Preserve progress from both devices before overwriting the selected file.
    if (file.size) {
      const stored=await readCapsule(file);
      state=withCardMemories(merge(state,stored));
      if (Object.keys(state.annotations).length||Object.keys(state.preferences).length) setLocal(storageKey,state);
    }
    clearTimeout(capsuleTimer);
    capsuleHandle=handle;
    await persist();
    updateTheme();
    render();
    renderSites();
    by('unbind-capsule')?.focus();
  } catch (error) {
    if (error.name!=='AbortError') notice(error instanceof SyntaxError ?
      '无法读取这份进度备份文件，请选择其他文件。' : error.message);
  } finally {
    capsuleBinding=false;
  }
}
function unbindCapsuleSync(message='已取消本地文件自动保存，仍可手动下载进度备份。') {
  clearTimeout(capsuleTimer);
  capsuleHandle=null;
  capsuleRevision++;
  capsuleStatus(message);
  if (by('unbind-capsule')) {
    by('unbind-capsule').hidden=true;
    by('bind-capsule').hidden=!canBindCapsule();
  }
}
async function readCapsule(file) {
  if (file.size>32*1024*1024) throw new Error('备份文件文件超过 32 MB。');
  const box=JSON.parse(await file.text());
  if (box?.version!==1 || !plainObject(box.state)) throw new Error('无法识别这份进度备份文件。');
  if (box.course_id!==course.id) throw new Error('请选择从本课总册下载的进度备份文件。');
  return box.state;
}
function restoreAndroidCapsule(text) {
  return importCapsule(new Blob([text],{type:'application/json'}));
}
async function importCapsule(file) {
  if (!file) return;
  try {
    const imported=await readCapsule(file);
    state=withCardMemories(merge(state,imported));
    await persist();
    updateTheme();
    render();
    renderSites();
    notice('已恢复并合并复习进度。');
  } catch (error) {
    notice(error instanceof SyntaxError ? '无法读取这份进度备份文件。' : error.message);
  }
}

function makeId() {
  if (globalThis.crypto?.randomUUID) return crypto.randomUUID();
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), byte=>byte.toString(16).padStart(2,'0')).join('');
}
function receiptsFor(id) {
  return Object.entries(state.receipts).filter(([,row])=>!row.deleted && (id===undefined||row.unit===id))
    .sort(([,a],[,b])=>b.updated_at-a.updated_at);
}
function parseReceipt(raw, fallback, provider) {
  const lines=raw.split(/\r?\n/).map(line=>line.trim().replace(/^(?:[-*+]|\d+\.)\s+|^>\s*/,'').replace(/\*\*/g,''));
  let index=-1,legacy=-1;
  lines.forEach((line,i)=>{
    if (line==='【复习回执】') legacy=index=i;
    if (line==='【复习结论】') index=i;
  });
  const fields=Object.create(null);
  if (index!==-1) {
    const aliases={'已吃透':'已掌握','仍易错':'仍卡壳','考场采分句':'核心结论'};
    const metadata=legacy>=0&&legacy<index?lines.slice(legacy+1,index)
      .filter(line=>/^(章节|AI)\s*[:：]/i.test(line)):[];
    for (const line of [...lines.slice(index+1),...metadata]) {
      const field=line.match(/^(章节|AI|已掌握|仍卡壳|核心结论|已吃透|仍易错|考场采分句)\s*[：:]\s*(.*)$/i);
      const name=field&&(aliases[field[1]]||field[1].toUpperCase());
      if (name&&!own(fields,name)) fields[name]=field[2].trim();
    }
  }
  const structured=own(fields,'已掌握')||own(fields,'仍卡壳')||own(fields,'核心结论');
  const requested=fields['章节']||'';
  const legacyId=requested.match(/^[^\s：:｜]+/)?.[0];
  const ordinal=requested.match(/^第\s*(\d+)\s*单元/)?.[1];
  const chapter=course.chapters.find(row=>row.id===legacyId||row.unit===legacyId||row.title===requested)||
    (ordinal&&course.chapters.find(row=>Number(String(row.unit||'').match(/^[CU](\d+)$/)?.[1])===Number(ordinal)));
  const unit=structured ? chapter?.id||fallback : fallback;
  return {raw,unit,provider:cleanText(fields.AI||provider||'通用笔记',100),structured,
    mastered:fields['已掌握']||'',stuck:fields['仍卡壳']||'',conclusion:fields['核心结论']||''};
}
function addReceipt(raw, fallback, provider) {
  const trimmed=cleanText(raw).trim();
  if (!trimmed) { notice('请先粘贴 AI 学习总结或写一条笔记。'); return false; }
  const row=parseReceipt(trimmed,fallback,provider);
  row.raw=plain(row.raw);
  // Do not count repeated clicks/pastes as additional progress.
  if (!receiptsFor(row.unit).some(([,saved])=>plain(saved.raw)===row.raw && saved.provider===row.provider)) {
    const updated_at=Math.max(Date.now(),state.updated_at+1);
    const value=/^(?:无|没有|无卡壳|已解决|暂无|none)?[。.!！\s]*$/i.test(row.stuck)?'mastered':'review';
    state=merge(state,{receipts:{[makeId()]:{...row,updated_at}},
      chapters:row.structured&&knownChapter(row.unit)?{[row.unit]:{value,updated_at}}:{}});
    persist();
  }
  render();
  notice(row.structured ? '已保存学习总结并更新章节进度。' : '已保存为本章笔记。');
  return true;
}
"""
