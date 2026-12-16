"""Offline reading preferences, v6.3 Tomato Scholar Timer + Miniature Study Room + 4-Track Offline White Noise Mixer."""

BODY = """
<dialog id="timer-panel" class="tool-panel pomo-panel" aria-labelledby="timer-title">
  <div class="row panel-head">
    <h2 id="timer-title">🍅 番茄学习时钟 · 小人书房</h2>
    <button data-close autofocus>关闭</button>
  </div>
  <div class="pomo-top-tabs" role="tablist" aria-label="番茄时钟视图">
    <button type="button" id="pomo-tab-clock" role="tab" aria-selected="true">⏱️ 专注计时</button>
    <button type="button" id="pomo-tab-room" role="tab" aria-selected="false">🏠 小人书房 · 白噪音</button>
  </div>
  <div id="pomo-pane-clock" class="pomo-pane">
    <div class="pomo-stage" data-mood="idle">
      <div class="pomo-dial-wrap">
        <svg class="pomo-ring" viewBox="0 0 180 180" aria-hidden="true">
          <circle class="pomo-ring-bg" cx="90" cy="90" r="80"/>
          <circle id="pomo-ring-fg" class="pomo-ring-fg" cx="90" cy="90" r="80"/>
        </svg>
        <div class="pomo-mascot-box">
          <img id="pomo-mascot-img" alt="番茄学习小人" />
        </div>
      </div>
      <p id="pomo-speech" class="pomo-speech">小番茄已背好书包，点「开始专注」一起啃下一节！</p>
      <div id="timer-display" role="timer" aria-live="off">25:00</div>
      <div class="row pomo-modes" role="group" aria-label="计时模式">
        <button id="timer-focus">专注冲刺</button>
        <button id="timer-break">喝茶休息</button>
      </div>
      <div class="row timer-actions">
        <button id="timer-start" class="primary">开始专注</button>
        <button id="timer-reset">重置</button>
        <button id="timer-skip" hidden>切到休息</button>
      </div>
    </div>
    <div class="pomo-harvest">
      <div class="pomo-harvest-head">
        <strong>今日番茄果实墙</strong>
        <span id="timer-stats" class="muted"></span>
      </div>
      <div id="pomo-orchard" class="pomo-orchard" aria-label="今日完成番茄徽章"></div>
    </div>
    <label class="tool-field"><span>计时方案</span><select id="timer-preset">
      <option value="25/5">25/5 经典番茄</option><option value="45/10">45/10 深度冲刺</option>
      <option value="15/3">15/3 考前速背</option><option value="custom">自定义</option>
    </select></label>
    <form id="timer-custom" hidden>
      <label>专注分钟<input id="focus-minutes" type="number" min="1" max="120" required></label>
      <label>休息分钟<input id="break-minutes" type="number" min="1" max="120" required></label>
      <button>应用</button>
    </form>
    <div class="row pomo-footer-row">
      <label class="tool-switch"><input data-timer-sound type="checkbox">到点提示音</label>
      <button type="button" id="pomo-tarot-link" class="quiet">✨ 去创意工坊</button>
    </div>
  </div>
  <div id="pomo-pane-room" class="pomo-pane" hidden>
    <div id="room-diorama" class="room-diorama">
      <img id="room-scene-img" alt="番茄小人暮光微缩书房" />
      <span id="room-progress-pill" class="room-progress-pill">✨ 书房摆件 1 / 6 已点亮</span>
      <span id="room-dust-badge" class="room-dust-badge">⭐ 星尘 0</span>
    </div>
    <div id="room-decor-grid" class="room-decor-grid" aria-label="可点亮的书房摆件"></div>
    <section class="ambient-mixer">
      <div class="row ambient-head">
        <strong>🎧 离线白噪音调音台</strong>
        <button type="button" id="ambient-toggle-btn" class="primary">开启伴学白噪音</button>
      </div>
      <div class="ambient-tracks">
        <label class="ambient-track"><span>🌧️ 窗外细雨</span><input type="range" min="0" max="100" value="35" data-amb="rain"><output data-amb-out="rain">35%</output></label>
        <label class="ambient-track"><span>🔥 壁炉柴火</span><input type="range" min="0" max="100" value="20" data-amb="fire"><output data-amb-out="fire">20%</output></label>
        <label class="ambient-track"><span>📖 深夜书馆</span><input type="range" min="0" max="100" value="15" data-amb="library"><output data-amb-out="library">15%</output></label>
        <label class="ambient-track"><span>🍃 轻柔夜风</span><input type="range" min="0" max="100" value="10" data-amb="wind"><output data-amb-out="wind">10%</output></label>
      </div>
    </section>
  </div>
</dialog>
<dialog id="reader-settings" class="tool-panel" aria-labelledby="settings-title">
  <div class="row panel-head"><h2 id="settings-title">阅读与界面设置</h2><button data-close autofocus>关闭</button></div>
  <fieldset><legend>正文字号</legend><div id="font-presets" class="row"></div>
    <label class="tool-field"><span>微调字号 <output id="font-value" for="reader-font">16px</output></span>
      <input id="reader-font" type="range" min="13" max="22" value="16"></label>
  </fieldset>
  <fieldset><legend>行距</legend><div id="line-presets" class="row"></div></fieldset>
  <fieldset id="width-setting"><legend>桌面阅读栏宽</legend><div id="width-presets" class="row"></div></fieldset>
  <fieldset><legend>外观</legend><div id="theme-presets" class="row"></div></fieldset>
  <fieldset><legend>中文书刊排版</legend>
    <label class="tool-switch"><input id="zh-indent-toggle" type="checkbox">正文段落首行缩进 2 字符（两端对齐）</label>
    <label class="tool-switch"><input id="zh-serif-toggle" type="checkbox">使用书宋衬线体阅读正文</label>
  </fieldset>
  <fieldset><legend>专注提醒</legend>
    <label class="tool-switch"><input data-timer-sound type="checkbox">番茄钟到点提示音</label>
  </fieldset>
  <fieldset id="studio-atmosphere-settings"><legend>学科视觉与动效</legend>
    <label class="tool-field"><span>整页学科氛围（默认自动识别）</span>
      <select id="settings-discipline-select">
        <option value="">自动匹配本课学科</option>
        <option value="earth">地学与自然</option>
        <option value="humanities">语文与文史哲</option>
        <option value="language">外语与语言</option>
        <option value="stem">数理与逻辑</option>
        <option value="bio">生物与医学</option>
        <option value="law_econ">法学与经管</option>
        <option value="cs_arch">计工与建筑</option>
        <option value="editorial">艺术与通识</option>
      </select>
    </label>
    <label class="tool-switch"><input id="settings-motion3d-toggle" type="checkbox">开启 3D 景深转场与整页氛围微粒</label>
  </fieldset>
  <button id="settings-reset">恢复默认设置</button>
</dialog>
<output id="timer-notice" role="status" hidden></output>
"""

CSS = """
#timer-open,#settings-open,#scratchpad-open{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-width:42px}
#timer-open,#timer-display{font-variant-numeric:tabular-nums}
#timer-open[data-running=true]{border-color:var(--ring);color:var(--link);background:var(--wash)}
#timer-open[data-phase=break]{background:var(--sub)}
.tool-panel{position:fixed;inset:calc(var(--bar) + 8px) clamp(10px,3vw,40px) auto auto;
  margin:0;width:min(460px,calc(100vw - 24px));max-height:calc(100dvh - var(--bar) - 24px);
  overflow:auto;padding:18px;gap:14px;overscroll-behavior:contain;
  color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:18px;box-shadow:var(--shadow)}
.tool-panel.pomo-panel{inset:0;margin:auto;height:fit-content;width:min(520px,calc(100vw - 24px));max-height:calc(100dvh - 28px)}
.tool-panel::backdrop{background:rgba(17,24,39,.26);backdrop-filter:blur(4px)}
.tool-panel[open]{display:grid}
.tool-panel fieldset{min-width:0;padding:0;border:0;margin:0;display:grid;gap:8px}
.tool-panel legend{font-weight:700;padding:0 0 6px}
.tool-panel .row{gap:6px}
.tool-panel [aria-pressed=true]{border-color:var(--ring);color:var(--link);background:var(--wash)}
.tool-field{display:grid;gap:4px;min-width:0}
.tool-field>span{display:flex;justify-content:space-between}
.tool-field select{
  min-height:38px;padding:6px 34px 6px 12px;border-radius:10px;border:1px solid var(--line);
  background:var(--surface) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%2364748b' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E") no-repeat right 12px center;
  appearance:none;-webkit-appearance:none;color:var(--ink);cursor:pointer;
}
.tool-switch{display:flex;align-items:center;gap:8px}
.tool-switch input,.tool-field input{accent-color:var(--accent)}

/* Pomodoro Top Tabs */
.pomo-top-tabs{
  display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px;padding:4px;border-radius:12px;
  background:var(--sub);border:1px solid var(--line);
}
.pomo-top-tabs button{border:0;border-radius:9px;min-height:34px;background:transparent;font-size:.84rem;font-weight:650;color:var(--muted)}
.pomo-top-tabs button[aria-selected=true]{background:var(--surface);color:var(--ink);box-shadow:0 2px 8px -3px rgba(15,23,42,.2)}
.pomo-pane{display:grid;gap:12px}
.pomo-pane[hidden]{display:none!important}

/* Pomodoro Mascot Stage */
.pomo-stage{
  display:grid;justify-items:center;gap:10px;padding:16px 14px;border-radius:16px;
  background:radial-gradient(120% 90% at 50% 0%,color-mix(in srgb,var(--accent-soft,var(--wash)) 75%,var(--surface)),var(--sub));
  border:1px solid var(--line);text-align:center;
}
.pomo-dial-wrap{position:relative;width:162px;height:162px;display:grid;place-items:center}
.pomo-ring{position:absolute;inset:0;width:100%;height:100%;transform:rotate(-90deg)}
.pomo-ring-bg{fill:none;stroke:rgba(217,78,59,.15);stroke-width:7}
.pomo-stage[data-mood="break"] .pomo-ring-bg{stroke:rgba(47,143,107,.16)}
.pomo-ring-fg{
  fill:none;stroke:#d94e3b;stroke-width:7.5;stroke-linecap:round;
  stroke-dasharray:502.65;stroke-dashoffset:0;transition:stroke-dashoffset .45s ease,stroke .3s ease;
}
.pomo-stage[data-mood="break"] .pomo-ring-fg{stroke:#2f8f6b}
.pomo-stage[data-mood="celebrate"] .pomo-ring-fg{stroke:#d89c2c}
.pomo-mascot-box{
  width:126px;height:126px;border-radius:50%;display:grid;place-items:center;
  background:radial-gradient(circle at 50% 42%,color-mix(in srgb,var(--accent-soft,var(--wash)) 55%,var(--surface)),color-mix(in srgb,var(--sub) 90%,transparent));
  box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--line) 75%,transparent);overflow:hidden;
}
:root[data-theme=dark] .pomo-mascot-box{
  background:radial-gradient(circle at 50% 42%,rgba(255,248,240,.14),rgba(20,26,38,.48));
}
#pomo-mascot-img{
  width:112px;height:112px;object-fit:contain;display:block;
  filter:drop-shadow(0 6px 10px rgba(15,23,42,.16));
  transition:transform .42s var(--spring-ease,cubic-bezier(.22,1,.36,1));
}
.pomo-stage[data-mood="focus"] #pomo-mascot-img{animation:pomo-breathe 3.4s ease-in-out infinite}
.pomo-stage[data-mood="celebrate"] #pomo-mascot-img{animation:pomo-bounce .85s ease-in-out infinite}
@keyframes pomo-breathe{0%,100%{transform:translateY(0) scale(1)}50%{transform:translateY(-3px) scale(1.03)}}
@keyframes pomo-bounce{0%,100%{transform:translateY(0) rotate(0deg)}50%{transform:translateY(-7px) rotate(-2deg)}}
.pomo-speech{
  margin:0;padding:6px 12px;border-radius:999px;font-size:.82rem;line-height:1.45;
  background:var(--surface);border:1px solid var(--line);color:var(--ink);
}
#timer-display{font-size:38px;line-height:1.06;font-weight:750;letter-spacing:.03em;padding:2px 0;color:var(--ink)}
.pomo-modes{
  display:inline-grid;grid-template-columns:repeat(2,minmax(0,1fr));padding:3px;border-radius:999px;
  background:color-mix(in srgb,var(--line) 42%,var(--sub));border:1px solid var(--line);gap:3px;
}
.pomo-modes button{border:0;border-radius:999px;min-height:32px;padding:4px 16px;background:transparent;font-size:.84rem}
.pomo-modes button[aria-pressed=true]{background:var(--surface);color:var(--ink);box-shadow:0 2px 6px -2px rgba(15,23,42,.22)}
.timer-actions{justify-content:center}
.pomo-harvest{
  padding:11px 13px;border-radius:12px;background:var(--sub);border:1px solid var(--line);display:grid;gap:8px;
}
.pomo-harvest-head{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:.82rem}
.pomo-orchard{display:flex;flex-wrap:wrap;gap:6px;min-height:28px;align-items:center}
.pomo-fruit{
  width:28px;height:28px;border-radius:50%;object-fit:contain;
  background:var(--surface);border:1px solid var(--line);padding:2px;
}
.pomo-footer-row{justify-content:space-between;align-items:center}

/* Miniature Study Room + Compact 2x2 White Noise Mixer (100% fits in viewport without clipping!) */
.room-diorama{
  position:relative;border-radius:14px;overflow:hidden;height:164px;background:#1c1714;
  border:1px solid var(--line);
}
.room-diorama>img{width:100%;height:100%;object-fit:cover;display:block;transition:filter .45s ease}
.room-diorama.warm-lit>img{filter:brightness(1.06) saturate(1.08)}
.room-progress-pill{
  position:absolute;bottom:9px;left:10px;padding:4px 10px;border-radius:999px;font-size:.73rem;font-weight:700;
  background:rgba(18,22,34,.78);color:#f7ecd6;border:1px solid rgba(255,235,196,.28);backdrop-filter:blur(8px);
}
.room-dust-badge{
  position:absolute;top:9px;right:10px;padding:4px 10px;border-radius:999px;font-size:.75rem;font-weight:750;
  background:rgba(18,22,34,.82);color:#f6d995;border:1px solid rgba(226,194,126,.42);backdrop-filter:blur(8px);
}
.room-decor-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}
.room-decor-card{
  display:grid;justify-items:center;gap:3px;padding:6px 5px;border-radius:11px;text-align:center;
  background:var(--sub);border:1px solid var(--line);cursor:pointer;font-size:.74rem;
}
.room-decor-card img{width:38px;height:38px;object-fit:contain;display:block;transition:filter .25s ease}
.room-decor-card.locked img{filter:grayscale(1) opacity(.35)}
.room-decor-card.unlocked{border-color:color-mix(in srgb,var(--accent) 44%,var(--line));background:color-mix(in srgb,var(--accent-soft,var(--wash)) 55%,var(--surface))}
.room-decor-card small{color:var(--muted);font-size:.68rem}
.ambient-mixer{
  display:grid;gap:9px;padding:11px 13px;border-radius:14px;background:var(--sub);border:1px solid var(--line);
}
.ambient-head{justify-content:space-between;align-items:center;flex-wrap:nowrap}
.ambient-head strong{font-size:.86rem;white-space:nowrap}
.ambient-head button{min-height:32px;padding:4px 12px;font-size:.78rem;white-space:nowrap}
.ambient-tracks{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 14px}
.ambient-track{
  display:grid;grid-template-columns:5.2rem minmax(0,1fr) 2.2rem;align-items:center;gap:6px;font-size:.77rem;
}
.ambient-track input{width:100%;accent-color:var(--accent);height:4px}
.ambient-track output{text-align:end;font-variant-numeric:tabular-nums;color:var(--muted);font-size:.74rem}

#timer-custom:not([hidden]){display:grid;grid-template-columns:1fr 1fr auto;align-items:end;gap:8px}
#timer-custom label{display:grid;gap:4px;min-width:0}
#timer-custom input{width:100%;min-width:0}
#settings-reset{justify-self:start}
#timer-notice:not([hidden]){position:fixed;inset:calc(var(--bar) + 8px) 12px auto;margin-inline:auto;
  width:max-content;max-width:calc(100vw - 24px);z-index:9;color:var(--ink);background:var(--wash);
  border:1px solid var(--ring-wait);border-radius:12px;padding:8px 12px}
#work :is(.reading,.quiz-card,.format-review,.callout,.flash-card){font-size:var(--reader-font,16px);line-height:var(--reader-line,1.85)}
#work :is(.reading,.quiz-card,.format-review,.callout,.flash-card) :is(p,li,textarea,.quiz-option,.quiz-blank){font-size:inherit;line-height:inherit}
#content[data-screen=overview]:not(:has(.overview-exams)) .overview-recents{grid-column:1/-1}
@media(min-width:769px){#work{width:min(100%,var(--reader-width,860px))}}
@media(max-width:768px){
  .tool-panel,.tool-panel.pomo-panel{inset:auto 0 0;margin:0;width:100%;max-width:none;max-height:calc(100dvh - 12px);
    border-radius:18px 18px 0 0;padding:16px 16px calc(18px + env(safe-area-inset-bottom))}
  #width-setting,#settings-open .tool-label,#timer-open .glyph,#topbar #save-html,#topbar #save-desktop{display:none!important}
  #work{padding-bottom:96px}
  #ai-open{width:46px;height:46px;right:14px;bottom:14px;padding:0;justify-content:center}
  #topbar{padding-inline:8px}
  #topbar .bar-end{gap:5px}
  #topbar :is(#theme,#guide-open,#nav-toggle,#palette-open,#timer-open,#settings-open,#scratchpad-open){padding-inline:8px;min-height:36px}
  #topbar #settings-open{min-width:36px}
}
@media(max-width:430px){
  #topbar #brand .glyph,#topbar #brand .ui-art-icon{display:none}
  #topbar #brand{font-size:12px}
  #topbar #guide-open{display:none}
}
@media(prefers-reduced-motion:reduce){
  .pomo-stage #pomo-mascot-img{animation:none!important}
}
"""

JS = r"""
const readerDefaults={font:16,line:1.85,width:860,theme:'light',timerSound:true,zhIndent:true,zhSerif:false};
const themeMedia=matchMedia('(prefers-color-scheme: dark)');
const preference=(key,fallback=readerDefaults[key])=>state.preferences[key]?.value??fallback;
const timerBaseTitle=document.title;
let timerPhase='focus',timerDeadline=0,timerRemaining=null,timerNotice=0,timerAudio=null,pomoCelebrateUntil=0;
const timerDurations=()=>[preference('focusMinutes',25),preference('breakMinutes',5)];
const POMO_RING_CIRC=2*Math.PI*80;
const POMO_SPEECH={
  idle:'小番茄已背好书包，点「开始专注」一起啃下一节！',
  focus:'台灯已点亮，这轮专注只盯眼前这一小节，冲！',
  break:'辛苦啦！捧杯热茶伸个懒腰，大脑正在整理刚刚背过的考点。',
  celebrate:'太稳了！拿下一颗黄金番茄🏆，快去小人书房点亮新摆件吧！'
};
const ROOM_DECOR=[
  {id:'decor_lamp',name:'绿罩台灯',cost:20},
  {id:'decor_latte',name:'热拿铁',cost:35},
  {id:'decor_cat',name:'打盹橘猫',cost:55},
  {id:'decor_plant',name:'雨窗绿植',cost:75},
  {id:'decor_vinyl',name:'黑胶唱机',cost:100},
  {id:'decor_charm',name:'考神御守',cost:130}
];

function pomoArtMap() {
  return (window.__QIMO_THEME_BUNDLE__ || course?.themeBundle || {}).pomodoroArt || {};
}
function studioArtMap() {
  return (window.__QIMO_THEME_BUNDLE__ || course?.themeBundle || {}).studioArt || {};
}

/* ===== Pure Offline 4-Track Web Audio Ambient White Noise Synthesizer ===== */
let ambCtx=null, ambNodes=null, ambRunning=false;
function getAmbientMix() {
  const saved=state?.preferences?.ambientMix?.value;
  return {
    rain:Number.isInteger(saved?.rain)?saved.rain:35,
    fire:Number.isInteger(saved?.fire)?saved.fire:20,
    library:Number.isInteger(saved?.library)?saved.library:15,
    wind:Number.isInteger(saved?.wind)?saved.wind:10
  };
}
function createNoiseBuffer(ctx, kind) {
  const len=ctx.sampleRate*3, buf=ctx.createBuffer(1,len,ctx.sampleRate), out=buf.getChannelData(0);
  let b0=0,b1=0,b2=0,last=0;
  for (let i=0;i<len;i++) {
    const white=Math.random()*2-1;
    if (kind==='rain') {
      b0=0.997*b0+white*0.029; b1=0.985*b1+white*0.032; b2=0.950*b2+white*0.048;
      out[i]=(b0+b1+b2+white*0.055)*0.65;
    } else if (kind==='fire') {
      last=(last+0.02*white)/1.02;
      const crackle=Math.random()<0.0018?(Math.random()*0.9):0;
      out[i]=last*2.6+crackle;
    } else if (kind==='library') {
      b0=0.96*b0+white*0.04;
      const pageRustle=Math.random()<0.0005?(white*0.35):0;
      out[i]=b0*0.42+pageRustle;
    } else {
      last=(last+0.014*white)/1.014;
      out[i]=last*2.2*Math.sin(i/(ctx.sampleRate*1.5)*Math.PI);
    }
  }
  return buf;
}
function startAmbientAudio() {
  if (window.__QIMO_AUDIO__?.isMuted?.()) {
    if (typeof notice==='function') notice('全局静音已开启，请先解除静音再开启伴学白噪音。');
    paintAmbientUI();
    return;
  }
  try {
    ambCtx=ambCtx||new (window.AudioContext||window.webkitAudioContext)();
    if (ambCtx.state==='suspended') ambCtx.resume().catch(()=>{});
    if (!ambNodes) {
      ambNodes={};
      const filters={rain:['bandpass',1400,0.6],fire:['lowpass',420,0.8],library:['bandpass',760,0.9],wind:['lowpass',340,0.7]};
      for (const [k,[ftype,freq,q]] of Object.entries(filters)) {
        const src=ambCtx.createBufferSource();
        src.buffer=createNoiseBuffer(ambCtx,k); src.loop=true;
        const flt=ambCtx.createBiquadFilter(); flt.type=ftype; flt.frequency.value=freq; flt.Q.value=q;
        const gain=ambCtx.createGain(); gain.gain.value=0;
        src.connect(flt).connect(gain).connect(ambCtx.destination);
        src.start();
        ambNodes[k]=gain;
      }
    }
    ambRunning=true;
    applyAmbientVolumes();
  } catch {}
}
function stopAmbientAudio() {
  ambRunning=false;
  if (ambNodes&&ambCtx) {
    for (const g of Object.values(ambNodes)) g.gain.setTargetAtTime(0,ambCtx.currentTime,0.08);
  }
  if (ambCtx&&ambCtx.state==='running'&&window.__QIMO_AUDIO__?.isMuted?.()) {
    ambCtx.suspend().catch(()=>{});
  }
  paintAmbientUI();
}
function applyAmbientVolumes() {
  const mix=getAmbientMix();
  if (ambRunning&&ambNodes&&ambCtx) {
    for (const [k,g] of Object.entries(ambNodes)) {
      g.gain.setTargetAtTime((mix[k]||0)/100*0.18,ambCtx.currentTime,0.08);
    }
  }
  paintAmbientUI();
}
function paintAmbientUI() {
  const mix=getAmbientMix();
  for (const [k,v] of Object.entries(mix)) {
    const inp=document.querySelector(`[data-amb="${k}"]`);
    const out=document.querySelector(`[data-amb-out="${k}"]`);
    if (inp&&Number(inp.value)!==v) inp.value=String(v);
    if (out) out.textContent=v+'%';
  }
  const btn=by('ambient-toggle-btn');
  if (btn) btn.textContent=ambRunning?'🔇 暂停白噪音':'🎧 开启伴学白噪音';
}
function renderStudyRoom() {
  const art=studioArtMap();
  const scene=by('room-scene-img');
  if (scene&&art.study_room&&scene.getAttribute('src')!==art.study_room) scene.src=art.study_room;
  const dust=window.__QIMO_STARDUST__?.get?.()??20;
  const badge=by('room-dust-badge');
  if (badge) badge.textContent='⭐ 专注星尘 '+dust;
  const unlocked=Array.isArray(state?.preferences?.unlockedDecor?.value)?state.preferences.unlockedDecor.value:['decor_lamp'];
  const diorama=by('room-diorama');
  if (diorama) diorama.classList.toggle('warm-lit',unlocked.includes('decor_lamp'));
  const prog=by('room-progress-pill');
  if (prog) prog.textContent=`✨ 书房摆件 ${unlocked.length} / ${ROOM_DECOR.length} 已点亮`;
  const grid=by('room-decor-grid');
  if (grid) {
    grid.replaceChildren();
    for (const item of ROOM_DECOR) {
      const isOwned=unlocked.includes(item.id);
      const card=document.createElement('button');
      card.type='button'; card.className='room-decor-card '+(isOwned?'unlocked':'locked');
      card.dataset.decorId=item.id;
      if (art[item.id]) {
        const im=document.createElement('img'); im.src=art[item.id]; im.alt=item.name;
        card.append(im);
      }
      card.append(node('strong',item.name),node('small',isOwned?'已摆上书桌':`需 ${item.cost} 星尘`));
      card.onclick=()=>{
        if (isOwned) { notice(`「${item.name}」已在番茄小人的书桌上啦～`); return; }
        if (dust<item.cost) { notice(`还差 ${item.cost-dust} 专注星尘，跑一轮番茄钟或玩一局极速配对即可点亮！`); return; }
        const next=[...new Set([...unlocked,item.id])];
        setPreferences({unlockedDecor:next});
        renderStudyRoom();
        notice(`✨ 已点亮书房摆件「${item.name}」！`);
      };
      grid.append(card);
    }
  }
  paintAmbientUI();
}

function paintPomoMascot(remainingMs) {
  const stage=document.querySelector('.pomo-stage');
  const img=by('pomo-mascot-img');
  const speech=by('pomo-speech');
  const ring=by('pomo-ring-fg');
  const art=pomoArtMap();
  const now=Date.now();
  let mood='idle';
  if (now<pomoCelebrateUntil) mood='celebrate';
  else if (timerPhase==='break') mood='break';
  else if (timerDeadline) mood='focus';
  else mood='idle';
  if (stage) stage.dataset.mood=mood;
  if (img) {
    const src=art[mood]||art.idle||'';
    if (src && img.getAttribute('src')!==src) img.src=src;
    img.hidden=!src;
  }
  if (speech) speech.textContent=POMO_SPEECH[mood];
  if (ring) {
    const total=Math.max(1,timerTarget());
    const ratio=Math.max(0,Math.min(1,(remainingMs??total)/total));
    ring.style.strokeDashoffset=String(POMO_RING_CIRC*(1-ratio));
  }
}
function setPreferences(values) {
  const updated_at=Math.max(Date.now(),state.updated_at+1);
  const preferences=Object.fromEntries(Object.entries(values).map(([key,value])=>[key,{value,updated_at}]));
  state=merge(state,{preferences});
  setLocal(storageKey,state);
  persist();
}
function dayKey(date=new Date()) {
  return [date.getFullYear(),date.getMonth()+1,date.getDate()].map(v=>String(v).padStart(2,'0')).join('-');
}
function timerStats() {
  const prefix='focus-'+dayKey()+'-';
  const entries=Object.entries(state.preferences).filter(([key])=>key.startsWith(prefix));
  const mins=entries.reduce((total,[,entry])=>total+entry.value,0);
  by('timer-stats').textContent='今日 '+entries.length+' 颗番茄 · 专注 '+mins+' 分钟';
  const orchard=by('pomo-orchard');
  if (orchard) {
    const art=pomoArtMap();
    orchard.replaceChildren();
    if (!entries.length) {
      orchard.append(node('span','完成本轮专注，即可种下今日第 1 颗小番茄徽章 (+25 星尘)','muted'));
    } else {
      const iconSrc=art.celebrate||art.idle||'';
      for (let i=0;i<Math.min(entries.length,12);i++) {
        if (iconSrc) {
          const im=document.createElement('img');
          im.className='pomo-fruit';im.src=iconSrc;im.alt='番茄徽章';
          orchard.append(im);
        } else orchard.append(node('span','🍅'));
      }
      if (entries.length>12) orchard.append(node('span',`+${entries.length-12}`,'muted'));
    }
  }
}
function timerTarget() {return timerDurations()[timerPhase==='focus'?0:1]*60000;}
function formatTimer(ms) {
  const seconds=Math.max(0,Math.ceil(ms/1000));
  return String(Math.floor(seconds/60)).padStart(2,'0')+':'+String(seconds%60).padStart(2,'0');
}
function playTimerTone() {
  if (window.__QIMO_AUDIO__?.isMuted?.()) return;
  if (!preference('timerSound')||timerAudio?.state!=='running') return;
  for (const [delay,pitch] of [[0,523.25],[.22,659.25]]) {
    const start=timerAudio.currentTime+delay;
    const tone=timerAudio.createOscillator(),gain=timerAudio.createGain();
    tone.type='sine';tone.frequency.value=pitch;
    gain.gain.setValueAtTime(.001,start);
    gain.gain.exponentialRampToValueAtTime(.075,start+.035);
    gain.gain.exponentialRampToValueAtTime(.001,start+.19);
    tone.connect(gain).connect(timerAudio.destination);
    tone.start(start);tone.stop(start+.2);
  }
}
function tickTimer(now=Date.now()) {
  if (timerDeadline&&now>=timerDeadline) {
    const mock=finishTimedMock();
    const focus=timerPhase==='focus'&&!mock;
    if (focus) {
      setPreferences({['focus-'+dayKey(new Date(timerDeadline))+'-'+makeId()]:timerDurations()[0]});
      window.__QIMO_STARDUST__?.add?.(25);
      pomoCelebrateUntil=now+12000;
    }
    playTimerTone();
    timerDeadline=0;timerRemaining=null;timerPhase=focus?'break':'focus';
    timerStats();
    const message=by('timer-notice');
    if (by('notice')) by('notice').hidden=true;
    message.textContent=mock?'模拟时间到，已自动交卷。':focus?'本轮专注完成！小番茄举杯庆祝 +25 星尘，休息 '+timerDurations()[1]+' 分钟吧。':'休息结束，小番茄已就位，开始下一轮专注！';
    message.hidden=false;
    clearTimeout(timerNotice);
    timerNotice=setTimeout(()=>{message.hidden=true;},6200);
  }
  const remainMs=timerDeadline?timerDeadline-now:timerRemaining??timerTarget();
  paintPomoMascot(remainMs);
  const text=formatTimer(remainMs);
  if (by('timer-clock').textContent===text&&by('timer-open').dataset.running===String(Boolean(timerDeadline))&&
      by('timer-open').dataset.phase===timerPhase&&by('timer-start').textContent===(timerDeadline?'暂停':timerRemaining!==null?'继续':'开始专注')) return;
  by('timer-clock').textContent=text;
  by('timer-display').textContent=text;
  document.title=timerDeadline?'['+text+'] '+timerBaseTitle:timerBaseTitle;
  by('timer-open').dataset.running=String(Boolean(timerDeadline));
  by('timer-open').dataset.phase=timerPhase;
  by('timer-open').setAttribute('aria-label','番茄学习时钟 '+text);
  by('timer-start').textContent=timerDeadline?'暂停':timerRemaining!==null?'继续':'开始专注';
  by('timer-skip').textContent=timerPhase==='focus'?'切到休息':'切到专注';
  for (const [id,phase] of [['timer-focus','focus'],['timer-break','break']])
    by(id).setAttribute('aria-pressed',String(phase===timerPhase));
}
function resetTimer(phase=timerPhase) {mockTimerIds=null;timerDeadline=0;timerRemaining=null;pomoCelebrateUntil=0;timerPhase=phase;tickTimer();}
function unlockTimerTone() {
  if (!preference('timerSound')||window.__QIMO_AUDIO__?.isMuted?.()) return;
  try {
    timerAudio??=new AudioContext();
    if (timerAudio.state==='suspended') timerAudio.resume().catch(()=>{});
  } catch {}
}
function paintPreferences() {
  const root=document.documentElement;
  const font=preference('font'),line=preference('line'),width=preference('width');
  root.style.setProperty('--reader-font',font+'px');
  root.style.setProperty('--reader-line',line);
  root.style.setProperty('--reader-width',width+'px');
  root.style.setProperty('--ai-frame-width',preference('aiWidth',440)+'px');
  by('reader-font').value=font;
  by('font-value').value=font+'px';
  for (const item of document.querySelectorAll('[data-reader-pref]'))
    item.setAttribute('aria-pressed',String(String(preference(item.dataset.readerPref))===item.dataset.value));
  for (const item of document.querySelectorAll('[data-timer-sound]')) item.checked=preference('timerSound');
  const zhIndent=Boolean(preference('zhIndent',true)), zhSerif=Boolean(preference('zhSerif',false));
  root.dataset.zhIndent=String(zhIndent);
  root.dataset.zhSerif=String(zhSerif);
  if (by('zh-indent-toggle')) by('zh-indent-toggle').checked=zhIndent;
  if (by('zh-serif-toggle')) by('zh-serif-toggle').checked=zhSerif;
  if (by('settings-discipline-select')) by('settings-discipline-select').value=state.preferences.disciplineTheme?.value||'';
  if (by('settings-motion3d-toggle')) by('settings-motion3d-toggle').checked=state.preferences.motion3d?.value!==false;
  const durations=timerDurations(),preset=durations.join('/');
  by('timer-preset').value=['25/5','45/10','15/3'].includes(preset)?preset:'custom';
  by('timer-custom').hidden=by('timer-preset').value!=='custom';
  by('focus-minutes').value=durations[0];by('break-minutes').value=durations[1];
  timerStats();tickTimer();renderStudyRoom();
}
function openTool(dialog) {
  if (!dialog.open) dialog.showModal();
}
function initStudyTools() {
  for (const [id,dialog] of [['timer-open','timer-panel'],['settings-open','reader-settings']]) {
    by(id).onclick=()=>{paintPreferences();openTool(by(dialog));};
    $('#'+dialog+' [data-close]').onclick=()=>by(dialog).close();
  }
  const switchPomoTab=(tab)=>{
    const isRoom=tab==='room';
    by('pomo-tab-clock').setAttribute('aria-selected',String(!isRoom));
    by('pomo-tab-room').setAttribute('aria-selected',String(isRoom));
    by('pomo-pane-clock').hidden=isRoom;
    by('pomo-pane-room').hidden=!isRoom;
    if (isRoom) renderStudyRoom();
  };
  by('pomo-tab-clock').onclick=()=>switchPomoTab('clock');
  by('pomo-tab-room').onclick=()=>switchPomoTab('room');
  by('ambient-toggle-btn').onclick=()=>{if(ambRunning) stopAmbientAudio(); else startAmbientAudio();};
  for (const sl of document.querySelectorAll('[data-amb]')) {
    sl.oninput=()=>{
      const mix=getAmbientMix();
      mix[sl.dataset.amb]=Number(sl.value);
      setPreferences({ambientMix:mix});
      applyAmbientVolumes();
    };
  }
  const tarotLink=by('pomo-tarot-link');
  if (tarotLink) tarotLink.onclick=()=>{by('timer-panel')?.close();if(typeof selectPage==='function') selectPage('tarot');};
  const groups=[
    ['font-presets','font',[[14,'小'],[16,'标准'],[18,'大'],[20,'超大']]],
    ['line-presets','line',[[1.6,'紧凑'],[1.85,'舒适'],[2.1,'宽松']]],
    ['width-presets','width',[[720,'专注窄栏'],[860,'标准'],[1080,'宽屏铺开']]],
    ['theme-presets','theme',[['light','纯白亮色'],['dark','暗夜护眼'],['system','跟随系统']]]
  ];
  for (const [id,key,choices] of groups) for (const [value,label] of choices) {
    const control=button(label,()=>{setPreferences({[key]:value});updateTheme();});
    control.dataset.readerPref=key;control.dataset.value=value;
    by(id).append(control);
  }
  by('reader-font').oninput=event=>{setPreferences({font:Number(event.target.value)});paintPreferences();};
  by('zh-indent-toggle').onchange=event=>{setPreferences({zhIndent:event.target.checked});paintPreferences();};
  by('zh-serif-toggle').onchange=event=>{setPreferences({zhSerif:event.target.checked});paintPreferences();};
  const discSel=by('settings-discipline-select');
  if (discSel) discSel.onchange=event=>{
    setPreferences({disciplineTheme:event.target.value});
    if (typeof window.__QIMO_REFRESH_THEME__==='function') window.__QIMO_REFRESH_THEME__(true);
  };
  const m3d=by('settings-motion3d-toggle');
  if (m3d) m3d.onchange=event=>{
    setPreferences({motion3d:event.target.checked});
    if (typeof window.__QIMO_REFRESH_THEME__==='function') window.__QIMO_REFRESH_THEME__(false);
  };
  by('settings-reset').onclick=()=>{setPreferences({...readerDefaults,disciplineTheme:'',motion3d:true});updateTheme();if(typeof window.__QIMO_REFRESH_THEME__==='function') window.__QIMO_REFRESH_THEME__(false);};
  by('timer-focus').onclick=()=>{if(timerPhase!=='focus') resetTimer('focus');};
  by('timer-break').onclick=()=>{if(timerPhase!=='break') resetTimer('break');};
  by('timer-reset').onclick=()=>resetTimer();
  by('timer-skip').onclick=()=>resetTimer(timerPhase==='focus'?'break':'focus');
  by('timer-start').onclick=()=>{
    const now=Date.now();
    pomoCelebrateUntil=0;
    if (timerDeadline&&now>=timerDeadline) {tickTimer(now);return;}
    if (timerDeadline) {timerRemaining=Math.max(1,timerDeadline-now);timerDeadline=0;}
    else {unlockTimerTone();timerDeadline=now+(timerRemaining??timerTarget());}
    tickTimer(now);
  };
  const applyDurations=(focusMinutes,breakMinutes)=>{
    setPreferences({focusMinutes,breakMinutes});
    resetTimer();paintPreferences();
  };
  by('timer-preset').onchange=event=>{
    by('timer-custom').hidden=event.target.value!=='custom';
    if (by('timer-custom').hidden) applyDurations(...event.target.value.split('/').map(Number));
    else by('focus-minutes').focus();
  };
  by('timer-custom').onsubmit=event=>{
    event.preventDefault();
    applyDurations(by('focus-minutes').valueAsNumber,by('break-minutes').valueAsNumber);
  };
  for (const item of document.querySelectorAll('[data-timer-sound]')) item.onchange=()=>{
    setPreferences({timerSound:item.checked});unlockTimerTone();paintPreferences();
  };
  themeMedia.addEventListener('change',()=>{if(preference('theme')==='system') updateTheme();});
  document.addEventListener('visibilitychange',()=>{if(!document.hidden){tickTimer();timerStats();}});
  window.addEventListener('qimo:audio-mute-changed',(ev)=>{
    const muted=Boolean(ev?.detail?.muted??window.__QIMO_AUDIO__?.isMuted?.());
    if (muted) {
      if (ambRunning) stopAmbientAudio();
      else if (ambCtx&&ambCtx.state==='running') ambCtx.suspend().catch(()=>{});
      if (timerAudio&&timerAudio.state==='running') timerAudio.suspend().catch(()=>{});
    }
  });
  setInterval(()=>{if(timerDeadline||pomoCelebrateUntil) tickTimer();},250);
  paintPreferences();
}
"""
