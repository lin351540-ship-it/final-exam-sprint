"""Self-contained intake page. The generated document has no external assets."""

PAGE = r"""<!doctype html>
<html lang="zh-CN" data-serving="__SERVING__">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="light dark">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>资料投递箱</title>
<style>
:root{color-scheme:light;--paper:#f4f6fa;--white:#ffffff;--glass:rgba(255,255,255,.78);--glass-border:rgba(255,255,255,.75);
--ink:#18202c;--muted:#525e6e;--line:#dce3ee;--control:#9aa8bd;
--green:#1a664c;--green-bg:#e9f7f1;--red:#913535;--red-bg:#fdeeee;--blue:#0f56ad;--wash:#e7f1fd;--amber:#7a4e0b;--amber-bg:#fef5e4;
--sub:#edf1f7;--primary:linear-gradient(135deg,#1a73e8 0%,#2e5bff 55%,#1284b8 100%);--on-primary:#fff;
--command:#edf2fa;--command-text:#18202c;--command-border:#cfd9e8;--hover:#e6edf8;
--shadow:0 1px 2px rgba(20,35,60,.05),0 12px 30px -10px rgba(24,48,88,.11),inset 0 1px 0 rgba(255,255,255,.88);
font:16px/1.68 "HarmonyOS Sans SC","MiSans","PingFang SC","Hiragino Sans GB","Microsoft YaHei UI",system-ui,sans-serif;
font-feature-settings:"kern" 1,"palt" 1;-webkit-font-smoothing:antialiased}
:root[data-theme=dark]{color-scheme:dark;--paper:#0b0f17;--white:#141a24;--glass:rgba(21,28,40,.76);--glass-border:rgba(180,205,245,.15);
--ink:#eef2f8;--muted:#9faac0;--line:#2b3548;--control:#55627a;
--green:#9ce0c1;--green-bg:#142e25;--red:#f4b2ae;--red-bg:#381e21;--blue:#95c8ff;--wash:#19314d;--amber:#f2cf88;--amber-bg:#322615;
--sub:#1b2230;--primary:linear-gradient(135deg,#257af0 0%,#3b6ef6 55%,#1e95c8 100%);--on-primary:#fff;
--command:#0d121c;--command-text:#e6edf8;--command-border:rgba(148,163,184,.28);--hover:#222c3d;
--shadow:inset 0 1px 0 rgba(255,255,255,.07),0 14px 32px -12px rgba(0,0,0,.55)}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);overflow-wrap:anywhere;position:relative;min-height:100dvh}
body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;
background:
  radial-gradient(52vmax 42vmax at 8% 8%,rgba(96,175,255,.22),transparent 65%),
  radial-gradient(46vmax 38vmax at 92% 10%,rgba(74,218,186,.17),transparent 64%),
  radial-gradient(48vmax 40vmax at 12% 92%,rgba(156,142,255,.14),transparent 66%),
  radial-gradient(42vmax 36vmax at 90% 90%,rgba(255,202,140,.14),transparent 65%)}
:root[data-theme=dark] body::before{
background:
  radial-gradient(46vmax 38vmax at 12% 10%,rgba(48,125,245,.19),transparent 66%),
  radial-gradient(42vmax 36vmax at 88% 14%,rgba(32,196,178,.14),transparent 65%),
  radial-gradient(44vmax 38vmax at 18% 88%,rgba(128,96,245,.14),transparent 66%),
  radial-gradient(38vmax 32vmax at 85% 86%,rgba(235,164,78,.10),transparent 65%)}
[hidden]{display:none!important}header,main{width:min(100% - 32px,900px);margin-inline:auto}
header{height:66px;display:flex;align-items:center;justify-content:space-between;gap:8px;
border-bottom:1px solid var(--glass-border)}
header span{font-size:.9rem;font-weight:650;letter-spacing:-.01em}
main{padding-block:36px 56px}
h1{font-size:clamp(2rem,5.5vw,2.9rem);letter-spacing:-.035em;line-height:1.18;font-weight:650;margin:0}
h2{font-size:1.05rem;font-weight:650;margin:0}p{margin:0;color:var(--muted)}.intro{margin-block:10px 24px}
form{display:grid;gap:18px;padding:clamp(18px,3vw,28px);background:var(--glass);backdrop-filter:blur(18px) saturate(165%);
border:1px solid var(--glass-border);border-radius:22px;box-shadow:var(--shadow)}
.field{display:grid;gap:6px}.toolbar,.actions{display:flex;align-items:end;flex-wrap:wrap;gap:10px}
.toolbar .field{flex:1 1 245px;min-width:0}label{font-weight:600;font-size:14.5px}input,button,select,textarea{font:inherit;color:inherit;min-width:0;max-width:100%}
input,button,select,textarea{background:var(--white);min-height:46px;border:1px solid var(--line);border-radius:12px;padding:8px 14px}
input:focus,select:focus,textarea:focus{border-color:var(--blue)}
input,textarea{width:100%}textarea{resize:vertical}button{cursor:pointer;font-weight:600;border-radius:12px}
button:hover{background:var(--hover);border-color:var(--control)}button:disabled{opacity:.55;cursor:default}
.primary{color:var(--on-primary);background:var(--primary);border-color:transparent;border-radius:999px;padding-inline:22px;
box-shadow:0 4px 14px -4px rgba(25,113,214,.42)}
.primary:hover:not(:disabled){filter:brightness(1.06);background:var(--primary)}
.quiet{background:var(--glass);border-color:var(--line);border-radius:999px;padding-inline:15px}
:focus-visible{outline:2px solid var(--blue);outline-offset:3px}
#drop{background:linear-gradient(135deg,var(--glass),var(--wash));border:1.5px dashed var(--control);border-radius:18px;min-height:190px;display:grid;
justify-items:center;align-content:center;gap:8px;padding:22px;text-align:center}
#drop.active{border-color:var(--blue);box-shadow:0 0 0 4px var(--wash);background:var(--wash)}
.slot-icon{width:46px;height:46px;padding:10px;border-radius:14px;background:var(--wash);color:var(--blue)}
.steps{list-style:none;margin:0 0 22px;padding:6px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
gap:6px;background:var(--glass);backdrop-filter:blur(16px);border:1px solid var(--glass-border);border-radius:16px;box-shadow:var(--shadow)}
.steps li{display:flex;align-items:center;gap:9px;padding:9px 12px;font-size:14px;color:var(--muted);font-weight:500}
.steps span{display:grid;place-items:center;flex:none;width:24px;height:24px;border-radius:50%;background:var(--wash);
color:var(--blue);font-variant-numeric:tabular-nums;font-weight:700;font-size:13px}
#queue{list-style:none;padding:0;margin:0;border-top:1px solid var(--line)}
#queue:empty{display:none}#queue li{display:grid;grid-template-columns:minmax(0,1fr) auto auto;
gap:10px;align-items:center;padding-block:10px;border-bottom:1px solid var(--line)}
small,#mode,#status{font-size:.875rem}small{color:var(--muted)}.warning{color:var(--red)}.success{color:var(--green)}
.file-name{display:block;font-weight:600}.file-meta{display:flex;align-items:center;gap:7px;flex-wrap:wrap;margin-top:3px}
.file-tag,.slice-tag{border-radius:999px;padding:2px 10px;font-size:13px;font-weight:600;background:var(--sub);color:var(--muted)}
.file-tag[data-role=textbook],.file-tag[data-role=image]{color:var(--green);background:var(--green-bg)}
.file-tag[data-role=slides],.slice-tag{color:var(--blue);background:var(--wash)}
.file-tag[data-role=exam]{color:var(--red);background:var(--red-bg)}
.file-tag[data-role=audio]{color:var(--amber);background:var(--amber-bg)}
#handoff{display:grid;gap:10px;padding:18px 20px;border:1px solid var(--glass-border);border-radius:18px;
background:var(--glass);backdrop-filter:blur(18px);box-shadow:var(--shadow);margin-top:18px;scroll-margin:16px}
#handoff button{justify-self:start;border-radius:999px;padding-inline:18px}
#prompt{font:14px/1.65 "Cascadia Code","JetBrains Mono",Consolas,"Microsoft YaHei UI",monospace;background:var(--command);
color:var(--command-text);border:1px solid var(--command-border);border-radius:12px;min-height:68px;padding:12px 14px}
#theme{margin-left:auto;min-height:40px;font-size:14px}#copy[data-copied]{color:var(--green);background:var(--green-bg);border-color:var(--green)}
@media(prefers-reduced-motion:no-preference){
  button,#drop{transition:transform .16s ease,background-color .16s ease,border-color .16s ease,box-shadow .16s ease}
}
@media(max-width:520px){
header{height:56px}main{padding-block:20px 30px}.intro{margin-bottom:14px}form{gap:12px;padding:14px;border-radius:18px}
.steps{margin-bottom:14px}.steps li{align-items:center;justify-content:center;padding:6px 4px;font-size:12px;gap:4px;white-space:nowrap}
.steps span{width:18px;height:18px;font-size:11px}#drop{min-height:148px;padding:14px}
#queue li{grid-template-columns:minmax(0,1fr) auto}#queue li>div{grid-column:1/-1}
.actions button{flex:1 1 auto}
}
#exam-types-panel{background:var(--white);border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin:0;min-width:0}
#exam-types-panel legend{font-weight:700;padding:0 6px}
#exam-types-panel textarea{min-width:0;width:100%;min-height:88px;resize:vertical;margin-top:5px}
#exam-chips,#exam-actions{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
#exam-chips button,#exam-actions button{min-height:36px;padding:5px 11px;font-size:.85rem}
#exam-types-help,#exam-types-status{font-size:.85rem;margin:4px 0;color:var(--muted)}
</style>
</head>
<body>
<header><span>期末复习官</span><button type="button" id="theme" class="quiet" aria-label="切换明暗主题">暗夜</button><button type="button" id="shutdown" class="quiet" hidden>关闭投递服务</button><span id="offline">本地投递</span></header>
<main>
<h1>资料投递箱</h1>
<p class="intro">把课本、课件、真题、课堂录音和笔记放进同一个课程投递箱。</p>
<ol class="steps" id="steps-bar" aria-label="投递步骤"><li><span aria-hidden="true">1</span>填课名绑目录</li><li><span aria-hidden="true">2</span>拖入课程资料</li><li><span aria-hidden="true">3</span>复制召唤指令</li></ol>
<form id="intake" method="post">
<div class="toolbar">
<div class="field"><label for="course">课程名</label><input id="course" name="course" required maxlength="100" list="courses" placeholder="例如 构造地质学"></div>
<datalist id="courses"></datalist>
<button type="button" id="bind" class="quiet" hidden>绑定投递箱文件夹</button>
</div>
<p id="mode"></p>
<fieldset id="exam-types-panel"><legend>已知考试题型 / 往年考法（选填）</legend>
<label for="exam-types">已知题型或老师提过的考法</label>
<textarea id="exam-types" name="exam-types" maxlength="16000" rows="3" aria-describedby="exam-types-help" placeholder="例如：单选 20 分、名词解释 5 题、填空 10 空、简答 4 题、读图分析 2 题……如果往年试卷或老师课堂录音里提过考法，也可以顺手写在这里；完全不清楚就留空，后续可由 AI 帮你预测。"></textarea>
<p id="exam-types-help">可以写题量或分值。不清楚时留空，整理资料后再确认。</p>
<div id="exam-chips" aria-label="常用题型"></div>
<div id="exam-actions"><button id="save-exam-types" type="button" class="quiet">保存题型草稿</button><button id="clear-exam-types" type="button" class="quiet">清空</button></div>
<p id="exam-types-status" role="status"></p>
</fieldset>
<div id="drop">
<svg class="slot-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 16V3m-5 5 5-5 5 5M4 15v5h16v-5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>
<h2>拖入资料</h2>
<p>PDF、PPTX、DOCX、图片、音频或文本</p>
<p class="small">支持把 PDF 教材、PPT、划重点照片、往年卷与课堂录音（.m4a/.mp3/.wav 自动离线转写）分批或整批拖进来，系统自动按类型归档。</p>
<button type="button" id="pick">选择文件</button>
<input id="files" name="files" type="file" multiple hidden>
</div>
<ul id="queue" aria-label="待投递文件"></ul>
<div class="actions"><button class="primary" id="send" type="submit">打包导出投递包</button>
<button type="button" class="quiet" id="stage-more" hidden>+ 先传这批，继续拖下一批</button>
<button type="button" class="quiet" id="zip" hidden>导出 ZIP</button></div>
<p id="status" role="status"></p>
</form>
<section id="done-banner" hidden style="display:grid;gap:10px;padding:22px 24px;border-radius:20px;background:var(--green-bg);border:1.5px solid var(--green);color:var(--green);margin-top:18px">
<h2 style="font-size:1.22rem;margin:0">✅ 资料已喂饱并自动交接给 AI Agent！</h2>
<p id="done-summary" style="color:var(--ink);margin:0"></p>
<p style="color:var(--muted);font-size:.9rem;margin:0">你可以直接关闭这个浏览器标签页，切回 AI Agent 对话查看自动扫描、录音转写与复习总册生成进度。</p>
</section>
<section id="handoff" hidden>
<label for="prompt">给 AI Agent 的召唤指令</label>
<textarea id="prompt" readonly rows="2"></textarea>
<button type="button" id="copy">一键复制</button>
</section>
</main>
<script>
'use strict';
const get=id=>document.getElementById(id);
const serving=document.documentElement.dataset.serving==='true';
const supportsFolder=!serving&&typeof window.showDirectoryPicker==='function'&&!matchMedia('(pointer:coarse)').matches;
const manifestName='inbox-manifest.json';
const typeFile='exam-types-input.json',typeNote='已知题型说明.txt';
const typeChoices=['单选','多选','填空','判断','名词解释','简答','论述','读图分析','计算分析'];
const examField=get('exam-types');
let typeCourse='',typeTouched=false;
const draftKey=()=> 'qimo-intake-types:'+get('course').value.trim();
function syncTypes(){
  const name=get('course').value.trim();
  if(typeCourse===name)return;
  if(typeCourse){examField.value='';typeTouched=false;}
  typeCourse=name;
  try{
    const saved=localStorage.getItem(draftKey());
    if(saved!==null){examField.value=saved;typeTouched=true;}
    else if(examField.value){stashTypes();}
  }catch{}
}
function stashTypes(){
  typeTouched=true;
  try{localStorage.setItem(draftKey(),examField.value);return true;}catch{return false;}
}
function typeRecord(){
  if(!typeTouched&&!examField.value.trim())return null;
  const raw=examField.value;
  return {schema:'qimo-exam-types-v1',source:'student_input',raw_text:raw,
    question_types:typeChoices.filter(type=>raw.includes(type)).map(type=>({type}))};
}
get('course').addEventListener('change',syncTypes);
examField.addEventListener('input',stashTypes);
get('save-exam-types').onclick=()=>{get('exam-types-status').textContent=stashTypes()?'题型草稿已保存，将随本次资料投递。':'本地草稿不可用，本次投递仍会包含已填题型。';};
get('clear-exam-types').onclick=()=>{examField.value='';stashTypes();get('exam-types-status').textContent='已清空题型说明。';};
for(const name of typeChoices){
  const control=document.createElement('button');
  control.type='button';control.className='quiet';control.textContent=name;control.dataset.examType=name;
  control.onclick=()=>{
    if(!examField.value.includes(name))examField.value+=(examField.value.trim()?'、':'')+name;
    stashTypes();examField.focus();
  };
  get('exam-chips').append(control);
}
const roles={textbook:'电子课本',slides:'课件',exam:'真题',audio:'课堂录音 / 音频',notes:'笔记图片 / 文本'};
const encoder=new TextEncoder();
const items=[];
const sizeLimit=2*1024**3;
const large=10*1024**2;
const audioExt=/\.(mp3|wav|m4a|aac|ogg|flac|opus|wma)$/i;
const extensions=/\.(pdf|pptx|docx|md|txt|png|jpe?g|gif|webp|bmp|svg|mp3|wav|m4a|aac|ogg|flac|opus|wma|srt|vtt|transcript\.json)$/i;
const presetCourse=(()=>{try{return new URLSearchParams(location.search).get('course')||''}catch{return ''}})();
let root=null,busy=false,token=serving?location.hash.slice(1):'';
if(serving&&token) history.replaceState(null,'',location.pathname);
function message(text,state=''){get('status').textContent=text;get('status').className=state}
function safe(value){
  const normalized=value.normalize('NFKC');
  const bad=/[<>:"/\\|?*\x00-\x1f\x7f]|^[ .]|[ .]$/;
  const device=/^(?:con|prn|aux|nul|com[1-9]|lpt[1-9]|conin\$|conout\$)(?: *\.|$)/i;
  if(!value||encoder.encode(value).length>200||bad.test(value)||bad.test(normalized)||device.test(normalized))
    throw Error('课程名或文件名含路径符号、保留设备名或超长字符。');
  return value;
}
function classify(name){
  if(audioExt.test(name))return 'audio';
  if(/真题|考题|往年|试卷|exam/i.test(name))return 'exam';
  if(/\.pptx$/i.test(name))return 'slides';
  if(/\.(pdf|docx)$/i.test(name))return 'textbook';
  return 'notes';
}
function control(tag,text){
  const item=document.createElement(tag);item.textContent=text;return item;
}
function paint(){
  get('queue').replaceChildren();
  for(const item of items){
    const {file}=item;
    const row=document.createElement('li'),label=document.createElement('div');
    const filename=control('span',file.name);
    filename.className='file-name';
    const metadata=control('div','');
    metadata.className='file-meta';
    const badge=control('span','');
    badge.className='file-tag';
    function paintBadge(){
      const kind=item.role==='notes' ? (/\.(png|jpe?g|gif|webp|bmp|svg)$/i.test(file.name)?'image':'text') : item.role;
      badge.dataset.role=kind;
      badge.textContent={textbook:'课本',slides:'课件',exam:'真题',audio:'音频',image:'图片',text:'文本'}[kind];
    }
    paintBadge();
    const mb=new Intl.NumberFormat('zh-CN',{maximumFractionDigits:1}).format(file.size/1024**2);
    metadata.append(badge,control('small',file.size>=1024**2?mb+' MiB':Math.ceil(file.size/1024)+' KiB'));
    if (/\.pdf$/i.test(file.name)&&file.size>large) {
      const hint=control('small','将自动按章节或每 20 页切片');
      hint.className='slice-tag';
      metadata.append(hint);
    } else if (audioExt.test(file.name)) {
      const hint=control('small','优先复用同名转写稿');
      hint.className='slice-tag';
      metadata.append(hint);
    }
    label.append(filename,metadata);
    const select=document.createElement('select');
    select.name='role';select.setAttribute('aria-label',file.name+' 分类');
    for(const [value,name] of Object.entries(roles))select.add(new Option(name,value));
    select.value=item.role;select.disabled=busy;
    select.onchange=()=>{item.role=select.value;paintBadge()};
    const remove=control('button','移除');remove.type='button';remove.disabled=busy;
    remove.setAttribute('aria-label','移除 '+file.name);
    remove.onclick=()=>{items.splice(items.indexOf(item),1);paint();message('')};
    row.append(label,select,remove);get('queue').append(row);
  }
}
function add(files){
  if(busy)return;
  let accepted=0,skipped=0;
  for(const file of files){
    try{
      safe(file.name);
      if(!extensions.test(file.name)||!file.size||file.size>sizeLimit||items.length>=4000)throw Error();
      items.push({file,role:classify(file.name)});accepted++;
    }catch{skipped++}
  }
  paint();
  message((accepted?'已加入 '+accepted+' 份资料。':'')+
    (skipped?'有 '+skipped+' 份资料未加入，请检查格式、文件名和大小（每份不超过 2 GiB）。':''),
    skipped?'warning':'');
}
const SHA_K=new Uint32Array([
  0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
  0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
  0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
  0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
  0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
  0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
  0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
  0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2
]);
const rotate=(word,bits)=>(word>>>bits)|(word<<(32-bits));
class SHA256 {
  constructor(){
    this.hash=new Uint32Array([0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]);
    this.words=new Uint32Array(64);
  }
  block(view,offset){
    const w=this.words;
    for(let i=0;i<16;i++)w[i]=view.getUint32(offset+4*i);
    for(let i=16;i<64;i++){
      const x=w[i-15],y=w[i-2];
      w[i]=w[i-16]+(rotate(x,7)^rotate(x,18)^(x>>>3))+w[i-7]+(rotate(y,17)^rotate(y,19)^(y>>>10));
    }
    let [a,b,c,d,e,f,g,h]=this.hash;
    for(let i=0;i<64;i++){
      const t1=(h+(rotate(e,6)^rotate(e,11)^rotate(e,25))+((e&f)^(~e&g))+SHA_K[i]+w[i])|0;
      const t2=((rotate(a,2)^rotate(a,13)^rotate(a,22))+((a&b)^(a&c)^(b&c)))|0;
      h=g;g=f;f=e;e=(d+t1)|0;d=c;c=b;b=a;a=(t1+t2)|0;
    }
    const hash=this.hash;
    hash[0]+=a;hash[1]+=b;hash[2]+=c;hash[3]+=d;
    hash[4]+=e;hash[5]+=f;hash[6]+=g;hash[7]+=h;
  }
  finish(tail,size){
    const padded=new Uint8Array(tail.length<56?64:128);
    padded.set(tail);padded[tail.length]=0x80;
    const view=new DataView(padded.buffer),bits=size*8;
    view.setUint32(padded.length-8,Math.floor(bits/2**32));view.setUint32(padded.length-4,bits>>>0);
    for(let i=0;i<padded.length;i+=64)this.block(view,i);
    return Array.from(this.hash,x=>x.toString(16).padStart(8,'0')).join('');
  }
}
const crcTable=Uint32Array.from({length:256},(_,n)=>{
  for(let i=0;i<8;i++)n=(n>>>1)^((n&1)?0xedb88320:0);
  return n;
});
function crcUpdate(crc,bytes){
  for(const byte of bytes)crc=(crc>>>8)^crcTable[(crc^byte)&255];
  return crc;
}
async function checksum(file){
  const sha=new SHA256(),step=1024**2;
  let tail=new Uint8Array(),crc=0xffffffff;
  for(let start=0;start<file.size;start+=step){
    const buffer=await file.slice(start,start+step).arrayBuffer();
    const view=new DataView(buffer),bytes=new Uint8Array(buffer);
    const end=buffer.byteLength-buffer.byteLength%64;
    for(let pos=0;pos<end;pos+=64)sha.block(view,pos);
    tail=bytes.subarray(end);
    crc=crcUpdate(crc,bytes);
  }
  return {digest:sha.finish(tail,file.size),crc:(crc^0xffffffff)>>>0};
}
function binary(length,apply){const view=new DataView(new ArrayBuffer(length));apply(view);return view.buffer}
function zipStore(entries){
  const bodies=[],central=[];
  let offset=0,centralLength=0;
  for(const {name,body,crc} of entries){
    const key=encoder.encode(name), before=offset;
    const header=binary(30,view=>{
      view.setUint32(0,0x04034b50,true);view.setUint16(4,20,true);view.setUint16(6,0x800,true);
      view.setUint16(12,0x21,true);view.setUint32(14,crc,true);
      view.setUint32(18,body.size,true);view.setUint32(22,body.size,true);view.setUint16(26,key.length,true);
    });
    const index=binary(46,view=>{
      view.setUint32(0,0x02014b50,true);view.setUint16(4,20,true);view.setUint16(6,20,true);
      view.setUint16(8,0x800,true);view.setUint16(14,0x21,true);view.setUint32(16,crc,true);
      view.setUint32(20,body.size,true);view.setUint32(24,body.size,true);view.setUint16(28,key.length,true);
      view.setUint32(42,before,true);
    });
    bodies.push(header,key,body);central.push(index,key);
    offset+=30+key.length+body.size;centralLength+=46+key.length;
  }
  if(offset+centralLength+22>=2**32)throw Error('投递包超过 4 GiB，请分批投递。');
  const footer=binary(22,view=>{
    view.setUint32(0,0x06054b50,true);view.setUint16(8,entries.length,true);view.setUint16(10,entries.length,true);
    view.setUint32(12,centralLength,true);view.setUint32(16,offset,true);
  });
  return new Blob([...bodies,...central,footer],{type:'application/zip'});
}
function download(blob,name){
  const url=URL.createObjectURL(blob),link=control('a','');
  link.href=url;link.download=name;document.body.append(link);link.click();link.remove();
  setTimeout(()=>URL.revokeObjectURL(url),60000);
}
function handleStore(handle){
  return new Promise((resolve,reject)=>{
    const request=indexedDB.open('qimo-drop-adapter',1);
    request.onupgradeneeded=()=>request.result.createObjectStore('handles');
    request.onerror=()=>reject(request.error);
    request.onsuccess=()=>{
      const db=request.result,tx=db.transaction('handles',handle?'readwrite':'readonly'),store=tx.objectStore('handles');
      const operation=handle?store.put(handle,'root'):store.get('root');
      tx.oncomplete=()=>{db.close();resolve(operation.result)};
      tx.onabort=()=>{db.close();reject(tx.error)};
    };
  });
}
let uploadedCount=0;
async function showMode(){
  get('bind').hidden=!supportsFolder;
  get('zip').hidden=!root;
  get('stage-more').hidden=!serving;
  if(serving){
    const bar=get('steps-bar');
    if(bar)bar.innerHTML='<li><span aria-hidden="true">1</span>确认课程名</li><li><span aria-hidden="true">2</span>拖入全部资料</li><li><span aria-hidden="true">3</span>点「喂饱开始」自动继续</li>';
    get('send').textContent='🚀 资料已喂饱，开始制作复习总册';
    get('mode').textContent=uploadedCount
      ? '已喂入 '+uploadedCount+' 份资料。可继续拖下一批，或直接点蓝色按钮自动交接给 AI Agent 开始制作！'
      : '已与 AI Agent 自动连通：拖入全部资料（支持分批从多个文件夹拖入）后，点下方蓝色按钮即可自动进入下一步。';
    return;
  }
  get('send').textContent=root?'投递入箱':'打包导出投递包';
  get('mode').textContent=root?'已绑定 '+root.name+'。PDF 会在导入课程时切片。':
    'ZIP 模式。打包后可将投递包放进电脑上的投递箱。';
  if(!root)return;
  try{
    const options=[];
    for await(const entry of root.values()){
      if(entry.kind!=='directory')continue;
      try{await entry.getFileHandle(manifestName);options.push(new Option(entry.name,entry.name))}
      catch(error){if(error.name!=='NotFoundError')throw error}
    }
    get('courses').replaceChildren(...options);
  }catch{get('courses').replaceChildren()}
}
async function writeFile(folder,name,body){
  const handle=await folder.getFileHandle(name,{create:true}),writer=await handle.createWritable();
  await body.stream().pipeTo(writer);
}
async function saveFolder(course,entries,types){
  const folder=await root.getDirectoryHandle(course,{create:true});
  const raw=await folder.getDirectoryHandle('raw',{create:true});
  const manifest={version:1,course,files:[]};
  try{
    const handle=await folder.getFileHandle(manifestName);
    const existing=JSON.parse(await (await handle.getFile()).text());
    if(existing.course!==course||existing.version!==1||!Array.isArray(existing.files))
      throw Error('已有交接单格式有误，请核对后重试。');
    Object.assign(manifest,existing);
  }catch(error){if(error.name!=='NotFoundError')throw error}
  const hashes=new Set(manifest.files.map(row=>row.sha256));
  if(new Set([...hashes,...entries.map(({row})=>row.sha256)]).size>4000)throw Error('课程投递文件数量超限。');
  for(const {row,file} of entries){
    if(hashes.has(row.sha256))continue;
    await writeFile(raw,row.path.slice(4),file);
    manifest.files.push(row);hashes.add(row.sha256);
  }
  if(types){
    await writeFile(folder,typeFile,new Blob([JSON.stringify(types,null,2)]));
    await writeFile(folder,typeNote,new Blob([types.raw_text]));
  }
  manifest.updated_at=new Date().toISOString();
  await writeFile(folder,manifestName,new Blob([JSON.stringify(manifest,null,2)]));
}
async function post(path,headers,body){
  if(!token)throw Error('请用终端中这次启动生成的完整投递链接打开页面。');
  const response=await fetch(path,{method:'POST',headers:{...headers,Authorization:'Bearer '+token},body});
  token=response.headers.get('X-Next-Token')||'';
  const result=await response.json();
  if(!response.ok)throw Error(result.error||'投递失败');
  return result;
}
async function submit(forceZip,finishAfter=true){
  if(busy)return;
  const field=get('course');
  if(!field.reportValidity())return;
  let course;
  try{course=safe(field.value.trim())}
  catch(error){field.setCustomValidity(error.message);field.reportValidity();return}
  if(!items.length&&!(serving&&finishAfter&&uploadedCount>0)){message('请先选择或拖入要投递的资料。','warning');get('pick').focus();return}
  const types=typeRecord();
  busy=true;
  for(const id of ['course','bind','pick','send','stage-more','zip','shutdown'])if(get(id))get(id).disabled=true;
  paint();
  get('handoff').hidden=true;
  get('copy').textContent='一键复制';
  delete get('copy').dataset.copied;
  try{
    let direct=!forceZip&&root;
    if(direct&&await root.queryPermission({mode:'readwrite'})!=='granted')
      direct=await root.requestPermission({mode:'readwrite'})==='granted';
    const entries=[],seen=new Set();
    for(const [index,{file,role}] of items.entries()){
      message('正在校验 '+(index+1)+' / '+items.length+' 份资料…');
      const {digest,crc}=await checksum(file);
      if(seen.has(digest))continue;
      seen.add(digest);
      const row={name:file.name,path:'raw/'+digest+file.name.match(extensions)[0].toLowerCase(),
        role,sha256:digest,size:file.size};
      entries.push({row,file,crc});
    }
    if(serving){
      for(const {row,file} of entries){
        message('正在投递 '+row.name+'…');
        const result=await post('/upload',{'X-Course':encodeURIComponent(course),'X-Filename':encodeURIComponent(row.name),
          'X-Role':row.role,'X-Sha256':row.sha256},file);
        uploadedCount=result.files_count;
        field.readOnly=true;
      }
      if(types)await post('/exam-types',{'X-Course':encodeURIComponent(course)},new Blob([JSON.stringify(types)]));
      items.length=0;
      paint();
      if(finishAfter){
        message('正在交接给 AI Agent 开始制作…');
        await post('/finish',{'X-Course':encodeURIComponent(course)});
        message('已完成投递并交接给 AI Agent（共 '+uploadedCount+' 份资料）。','success');
        get('done-summary').textContent='《'+course+'》共收到 '+uploadedCount+' 份课程资料，AI Agent 正在自动扫描、转写录音并生成复习总册。';
        get('done-banner').hidden=false;
        get('intake').hidden=true;
        get('shutdown').hidden=true;
        return;
      }
      await showMode();
      message('本批 '+entries.length+' 份已安全入箱（累计 '+uploadedCount+' 份）。可继续拖下一批，或点蓝色按钮开始制作。','success');
      return;
    }else if(direct){
      if(navigator.locks)await navigator.locks.request('qimo-inbox-'+root.name+'-'+course,()=>saveFolder(course,entries,types));
      else await saveFolder(course,entries,types);
      await showMode();message('已投递 '+entries.length+' 份资料。重复文件只保留一份。','success');
    }else{
      const manifest=encoder.encode(JSON.stringify({version:1,course,updated_at:new Date().toISOString(),
        files:entries.map(entry=>entry.row)},null,2));
      const extra=types?[[typeFile,JSON.stringify(types,null,2)],[typeNote,types.raw_text]]:[];
      const archive=zipStore([{name:manifestName,body:new Blob([manifest]),crc:(crcUpdate(0xffffffff,manifest)^0xffffffff)>>>0},
        ...entries.map(({row,file,crc})=>({name:row.path,body:file,crc})),...extra.map(([name,text])=>{
          const bytes=encoder.encode(text);return {name,body:new Blob([bytes]),crc:(crcUpdate(0xffffffff,bytes)^0xffffffff)>>>0};
        })]);
      download(archive,course+'-投递包.zip');
      message('已生成 '+course+'-投递包.zip，将它放入电脑上的投递箱。','success');
    }
    get('prompt').value='请用期末复习官直接读取投递箱里的《'+course+'》，自动转写录音并一键编译电脑版 HTML 与签名 Android APK。';
    get('handoff').hidden=false;
  }catch(error){message(error.message||'投递中断，请重试。','warning')}
  finally{
    busy=false;
    for(const id of ['course','bind','pick','send','stage-more','zip','shutdown'])if(get(id))get(id).disabled=false;
    paint();
  }
}
get('bind').onclick=async()=>{
  try{
    root=await showDirectoryPicker({id:'qimo-inbox',mode:'readwrite'});
    await showMode();
    try{await handleStore(root);message('文件夹已绑定。','success')}
    catch{message('本次已绑定，浏览器无法记住该文件夹。','warning')}
  }catch(error){if(error.name!=='AbortError')message('无法绑定文件夹，可继续导出 ZIP。','warning')}
};
get('course').oninput=()=>get('course').setCustomValidity('');
get('pick').onclick=()=>get('files').click();
get('files').onchange=event=>{add(event.target.files);event.target.value=''};
for(const event of ['dragenter','dragover','dragleave','drop']){
  get('drop').addEventListener(event,action=>{
    action.preventDefault();get('drop').classList.toggle('active',!busy&&['dragenter','dragover'].includes(event));
    if(event==='drop')add(action.dataTransfer.files);
  });
}
get('intake').onsubmit=event=>{event.preventDefault();if(!event.isComposing)submit(false,true)};
get('stage-more').onclick=()=>submit(false,false);
get('zip').onclick=()=>submit(true,false);
if(presetCourse&&!get('course').value){get('course').value=presetCourse;syncTypes();}
get('copy').onclick=async()=>{
  const field=get('prompt');
  try{
    await navigator.clipboard.writeText(field.value);
    get('copy').textContent='已复制 ✓';get('copy').dataset.copied='';
    message('已复制召唤指令。','success');
  }
  catch{field.focus();field.select();message('已选中召唤指令，请手动复制。')}
};
get('shutdown').hidden=!serving;get('offline').hidden=serving;
get('shutdown').onclick=async()=>{
  try{await post('/shutdown');message('投递服务已关闭。','success');get('shutdown').hidden=true;get('send').disabled=true;get('mode').textContent='投递服务已停止。'}
  catch(error){message(error.message,'warning')}
};
const rootElement=document.documentElement;
const systemTheme=matchMedia('(prefers-color-scheme: dark)');
let chosenTheme;
try{chosenTheme=localStorage.getItem('qimo-drop-theme')}catch{}
function applyTheme(){
  rootElement.dataset.theme=chosenTheme||(systemTheme.matches?'dark':'light');
  get('theme').textContent=rootElement.dataset.theme==='dark'?'亮色':'暗夜';
}
systemTheme.addEventListener('change',applyTheme);
get('theme').onclick=()=>{
  chosenTheme=rootElement.dataset.theme==='dark'?'light':'dark';
  try{localStorage.setItem('qimo-drop-theme',chosenTheme)}catch{}
  applyTheme();
};
applyTheme();
showMode();
if(supportsFolder)handleStore().then(handle=>{if(!root){root=handle||null;return showMode()}}).catch(()=>{});
document.documentElement.dataset.ready='true';
</script>
</body>
</html>"""


def html(serving=False):
    return PAGE.replace("__SERVING__", "true" if serving else "false")
