"""v6.5 Creative Workshop & Full-Chapter Companion Suite:
- Unified All-Chapter Coverage Cockpit (All / High-Freq / Single Chapter + live chapter completion strip)
- Creative Workshop Hub (6 built-ins plus registered games):
  1) Tarot Oracle & Chapter Spot-Check
  2) Exam Boss Battle (3 Nano Banana 3D Bosses + buffered shield HP + 3A golden sword slash + victory foil rain)
  3) Keyword Blitz Cloze (auto-extracted real course keywords + 4 magnetic word tiles + combo streak)
  4) Speed Match Combo (chapter-scoped terms & defs + Fever border)
  5) Wax Seal Achievement Journal + 1080x1920 PNG Poster Export
  6) Vintage Brass Emergency Gacha Machine (chapter-scoped pills + 3D crack VFX)
- Feynman Speak-to-Tomato Modal (offline MediaRecorder + silent timer fallback + red rubric checklist)
- Floating Frosted Scratchpad Canvas (3 inks + eraser + undo + save PNG)
100% offline, zero external assets, strict Hash-CSP compliant (zero static inline style attributes).
"""

BODY = """
<dialog id="feynman-dialog" class="tool-panel feynman-modal" aria-labelledby="feynman-title">
  <div class="row panel-head">
    <h2 id="feynman-title">🎤 讲给小番茄听 · 费曼口述自检</h2>
    <button data-close autofocus>关闭</button>
  </div>
  <div class="feynman-stage">
    <div class="feynman-mascot-wrap">
      <img id="feynman-mascot-img" alt="托腮认真听讲的番茄小人" />
    </div>
    <div class="feynman-meta">
      <span class="feynman-badge">费曼学习法 · 能讲清才是真记住</span>
      <h3 id="feynman-topic">选择一个考点开始口述</h3>
      <p id="feynman-hint" class="muted">假装对面坐着零基础的小番茄，用大白话把核心逻辑和采分点讲一遍。</p>
    </div>
  </div>
  <div class="feynman-recorder">
    <canvas id="feynman-wave" width="460" height="52" aria-hidden="true"></canvas>
    <div class="row feynman-controls">
      <button type="button" id="feynman-rec-btn" class="primary">开始口述录音</button>
      <span id="feynman-timer" class="feynman-timer">00:00</span>
      <audio id="feynman-audio" controls hidden></audio>
    </div>
    <p id="feynman-rec-status" class="muted">纯本机离线录音（不上传任何音频）；无麦克风时自动切静默计时模式。</p>
  </div>
  <div class="feynman-rubric-box">
    <div class="row feynman-row-between">
      <strong>对照红色采分点自评（讲到就打勾）</strong>
      <button type="button" id="feynman-reveal-ref" class="quiet">显示参考原文</button>
    </div>
    <div id="feynman-points" class="feynman-points"></div>
    <div id="feynman-ref-text" class="feynman-ref-text" hidden></div>
  </div>
  <div class="row feynman-row-end">
    <span id="feynman-progress-count" class="muted">已自评 0 / 0 项</span>
    <button type="button" id="feynman-complete-btn" class="primary">✨ 讲顺了！打卡 +15 星尘</button>
  </div>
</dialog>

<div id="scratchpad-overlay" class="scratchpad-overlay" hidden role="dialog" aria-label="悬浮磨砂演草纸">
  <div class="scratchpad-toolbar">
    <strong class="scratchpad-brand">✍️ 悬浮演草纸</strong>
    <div class="scratchpad-colors" role="group" aria-label="画笔颜色">
      <button type="button" class="sp-color" data-sp-color="#18202c" aria-pressed="true" title="墨黑"><span></span></button>
      <button type="button" class="sp-color" data-sp-color="#c22938" aria-pressed="false" title="重点红"><span></span></button>
      <button type="button" class="sp-color" data-sp-color="#1d5bd6" aria-pressed="false" title="批注蓝"><span></span></button>
    </div>
    <div class="scratchpad-tools">
      <button type="button" id="sp-peek" aria-pressed="true" title="切换透视题面或专注磨砂">透视题面</button>
      <button type="button" id="sp-pen" aria-pressed="true">钢笔</button>
      <button type="button" id="sp-eraser" aria-pressed="false">橡皮</button>
      <button type="button" id="sp-undo">撤销</button>
      <button type="button" id="sp-clear">清空</button>
      <button type="button" id="sp-export" class="primary">保存草稿图</button>
      <button type="button" id="sp-close">收起</button>
    </div>
  </div>
  <canvas id="scratchpad-canvas"></canvas>
</div>
"""

CSS = """
/* A single illustrated chapter selector and live player banner. */
.pg-hub{
  --pg-gold:#f7d994;--pg-aqua:#9af9f2;
  display:grid;grid-template-columns:minmax(0,1fr);gap:10px;container-type:inline-size;
}
.pg-hub,.pg-cockpit,.pg-tab-body,.pg-ch-strip,.pg-scope-select,.pg-tabs{min-width:0;max-width:100%;box-sizing:border-box}
.pg-cockpit{
  position:relative;isolation:isolate;overflow:hidden;border-radius:20px 6px;
  color:#fff6df;background:radial-gradient(ellipse at 72% 36%,#395a88,#171c3b 68%);
  border:1px solid #b4955c;
}
.pg-cockpit .pg-hall-art{
  position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 39%;
  z-index:-2;pointer-events:none;
}
.pg-cockpit::before{
  content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;
  background:linear-gradient(90deg,#090d23f7,#101531cf 29%,#0e16372e 66%,#11173555),
    linear-gradient(0deg,#090e27b8,transparent 48%);
  box-shadow:inset 0 0 0 3px #16192a87,inset 0 0 0 4px #ffedbb4f;
}
.pg-cockpit-top{position:relative;display:grid;gap:10px;padding:20px 26px;max-width:100%}
.pg-cockpit-left{display:grid;gap:10px;min-width:0;width:65%;justify-items:start}
.pg-cockpit .pg-cockpit-title{
  margin:0;color:#ffefc9;font:900 clamp(20px,3.6cqi,34px)/1.25 var(--font-serif,"Songti SC",serif);
  letter-spacing:.035em;text-shadow:0 2px 4px #090c22;
}
.pg-cockpit-title::after{
  content:"";display:block;width:100%;height:1px;margin-top:6px;
  background:linear-gradient(90deg,var(--pg-gold),#d9c18970 68%,transparent);
}
.pg-cockpit .pg-scope-select{
  width:min(100%,260px);min-height:33px;padding:4px 8px;border-radius:4px;cursor:pointer;
  background:#111833da;border:1px solid #efcd8466;color:#fff5d9;color-scheme:dark;
  font-size:.8rem;font-weight:620;text-overflow:ellipsis;
}
.pg-scope-select option{background:#141932;color:#fff5d9}
.pg-cockpit-right{
  display:flex;flex-wrap:wrap;gap:4px 15px;width:68%;
  font-size:.83rem;font-weight:730;line-height:1.3;font-variant-numeric:tabular-nums;
}
.pg-stardust-pill,.pg-medals{display:inline-flex;align-items:center;gap:4px;white-space:nowrap;color:var(--pg-gold)}
.pg-medals{color:#fff6df}
.pg-medals img,.pg-tab-group img{width:23px;height:23px;object-fit:contain}
.pg-hall-companion{position:absolute;inset:4% 5% 0 auto;width:28%;pointer-events:none}
.pg-hall-companion img{
  display:block;width:100%;height:100%;object-fit:contain;object-position:50% 100%;
  filter:drop-shadow(0 3px 6px #101632bd);
}
.pg-coverage{display:flex;align-items:center;min-width:0;background:#090e23db;border-top:1px solid #fbd89455}
.pg-cov-pill{
  flex:none;padding:0 15px;color:var(--pg-aqua);font:700 .75rem/1.4 var(--font-sans,sans-serif);
  border-inline-end:1px solid #93eadd55;white-space:nowrap;
}
.pg-ch-strip,.pg-tabs{
  display:flex;align-items:center;overflow-x:auto;overscroll-behavior-x:contain;scrollbar-width:thin;
  scrollbar-color:#d6bd8373 transparent;-webkit-overflow-scrolling:touch;
}
.pg-ch-strip{gap:5px;padding:6px 11px}
.pg-ch-strip .pg-ch-chip{
  flex:none;min-height:27px;padding:2px 9px;border-radius:5px;font-size:.73rem;font-weight:650;
  border:1px solid #c7d5ff42;background:#172040cc;color:#d6e2ff;cursor:pointer;font-variant-numeric:tabular-nums;
}
.pg-ch-strip .pg-ch-chip:hover{border-color:var(--pg-gold);color:#fff}
.pg-ch-strip .pg-ch-chip.covered{border-color:#70edde7d;color:var(--pg-aqua)}
.pg-ch-strip .pg-ch-chip.active{background:var(--pg-gold);color:#1b192a;border-color:#fff1cf}
.pg-hub .pg-tabs{
  gap:6px;padding:6px 10px;border-radius:7px 16px;scroll-snap-type:x proximity;
  background:linear-gradient(170deg,#222d50,#10162f 68%);border:1px solid #8e7a57;
}
.pg-tab-group{
  flex:none;display:flex;gap:3px;align-items:center;color:var(--pg-gold);font-size:.74rem;
  font-weight:740;letter-spacing:.08em;white-space:nowrap;margin-right:2px;
}
.pg-tab-group:not(:first-child){margin-left:7px;border-left:1px solid #ffda9691;padding-left:12px}
.pg-hub .pg-tabs .pg-tab{
  flex:1 0 auto;scroll-snap-align:center;min-height:40px;padding:7px 14px;border-radius:999px;
  white-space:nowrap;cursor:pointer;font-size:.84rem;font-weight:700;
  color:#e0ecff;background:linear-gradient(#30446a8c,#18244373);border:1px solid #a4bcea61;
  box-shadow:inset 0 1px 0 #dde9ff20;transition:color .18s,border-color .18s,transform .18s;
}
.pg-hub .pg-tabs .pg-tab:hover{color:var(--pg-aqua);border-color:#82dfddaa}
.pg-hub .pg-tabs .pg-tab[aria-selected="true"]{
  background:linear-gradient(165deg,#fff6d7,#f7d897 53%,#e6bd73);color:#241a33;border-color:#fff0c6;
  box-shadow:inset 0 0 0 2px #503c252c;
}
.pg-hub :is(.pg-tab,.pg-ch-chip,.pg-scope-select):focus-visible{outline:2px solid var(--pg-aqua);outline-offset:1px}
.pg-tab:active{transform:scale(.96)}
.pg-game-hero .tarot-deck-slot.is-tilting{
  z-index:7;transform:perspective(780px) rotateX(var(--qfx-rx)) rotateY(var(--qfx-ry)) translateY(-12px) scale(1.05);
}
.pg-game-hero .tarot-flip-wrap.qfx-tilt-card,.pg-game-hero .tarot-deck-slot{border-radius:13px}
.pg-game-hero .gacha-capsule-stage.qfx-tilt-card{border-color:#cda45f}
@container (max-width:570px){
  .pg-cockpit::before{background:linear-gradient(90deg,#080d23f5,#0b112ac9 45%,#090e2222 85%)}
  .pg-cockpit-top{padding:12px 11px 9px;gap:7px}
  .pg-cockpit-left{width:69%;gap:7px}
  .pg-cockpit .pg-cockpit-title{font-size:clamp(15px,5.4cqi,24px);letter-spacing:0}
  .pg-cockpit .pg-scope-select{font-size:.75rem;min-height:32px}
  .pg-cockpit-right{width:70%;font-size:.73rem;gap:4px 9px}
  .pg-medals img,.pg-tab-group img{width:19px;height:19px}
  .pg-hall-companion{right:1%;width:30%}
  .pg-cov-pill{font-size:.71rem;padding:0 9px}
  .pg-ch-strip,.pg-hub .pg-tabs{gap:4px;padding:5px 7px;scrollbar-width:none}
  .pg-ch-strip::-webkit-scrollbar,.pg-tabs::-webkit-scrollbar{display:none}
  .pg-hub .pg-tabs .pg-tab{font-size:.79rem;padding:6px 10px;min-height:38px}
}
/* A chapter crest, a short rule and a live counter share each built-in stage. */
.pg-game-hero{
  --pg-a:var(--skin-grad-a,var(--accent));--pg-b:var(--skin-grad-b,var(--accent));
  display:grid;grid-template-columns:minmax(0,1fr);gap:12px;overflow-wrap:anywhere;
  padding:clamp(8px,1.3vw,18px);border-radius:24px;isolation:isolate;
  border:1px solid color-mix(in srgb,var(--pg-a) 42%,var(--line));
  background:radial-gradient(ellipse at 0 0,color-mix(in srgb,var(--pg-a) 19%,transparent),transparent 58%),
    radial-gradient(ellipse at 100% 25%,color-mix(in srgb,var(--pg-b) 16%,transparent),transparent 55%),
    color-mix(in srgb,var(--surface) 82%,transparent);
  box-shadow:inset 0 1px 0 #ffffff57;
}
.pg-stage-head,.pg-stage-hud{display:flex;align-items:center;flex-wrap:wrap;gap:8px}
.pg-stage-head{justify-content:space-between;padding:2px 5px;color:var(--ink)}
.pg-stage-head h2{display:flex;gap:10px;align-items:center;font-size:1rem;margin:0}
.pg-stage-head h2:before{
  content:"";width:13px;height:13px;transform:rotate(45deg);border:1px solid currentColor;
  background:linear-gradient(45deg,var(--pg-a) 50%,var(--pg-b) 50%);box-shadow:inset 0 0 0 2px var(--surface);
}
.pg-stage-hud{font-size:.78rem;font-weight:680;font-variant-numeric:tabular-nums}
.pg-stage-hud span{padding:4px 10px;border-radius:999px;background:var(--surface);border:1px solid var(--line)}
.pg-stage-hud .pg-score{background:var(--ink);color:var(--surface)}
.pg-game-hero :is(.boss-battle-panel,.cloze-arena,.match-col,.wax-card,.gacha-capsule-stage,.tarot-stage-card){min-width:0}
.pg-game-hero :is(.boss-opt-btn,.cloze-tile,.match-card,.wax-card,.gacha-crank-btn,.tarot-deck-slot){
  box-shadow:0 5px 14px -10px #07081888;transition-timing-function:cubic-bezier(.2,1.35,.38,1);
}
.pg-game-hero button:not(:disabled):active{scale:.96}
.pg-game-hero button:focus-visible{outline:2px solid currentColor;outline-offset:2px}
.pg-game-hero :is(.match-card,.cloze-tile,.boss-opt-btn,.wax-card button){white-space:normal;min-width:0;max-width:100%}
:root[data-theme=dark] .pg-game-hero [data-state="wrong"]{color:#ffb8bf;background:#461d31}
:root[data-theme=dark] .pg-game-hero [data-state="correct"]{color:#abf7d8;background:#113e36}
.pg-game-hero [data-state]:disabled{opacity:1}
@media(prefers-reduced-motion:no-preference){
  .pg-score,.pg-game-hero [data-state="correct"]{animation:pg-rise .26s cubic-bezier(.2,1.42,.4,1)}
  @keyframes pg-rise{from{opacity:.6;transform:translateY(4px) scale(.96)}}
}

/* ===== 1. Exam Boss Battle (3A Dark-Gold Arena) ===== */
.boss-layout{display:grid;grid-template-columns:minmax(300px,358px) minmax(0,1fr);gap:16px;align-items:stretch}
.boss-stage-card{
  position:relative;overflow:hidden;border-radius:20px;padding:16px;
  background:radial-gradient(125% 88% at 50% 8%,#281e18 0%,#14111b 66%,#0c0d14 100%);
  border:1px solid rgba(226,188,112,.38);color:#f7ebd6;
  display:grid;gap:12px;align-content:space-between;
  box-shadow:0 20px 38px -22px rgba(0,0,0,.68);
}
.boss-selector{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.boss-pick-btn{
  min-height:32px;padding:4px 6px;border-radius:999px;font-size:.73rem;font-weight:700;cursor:pointer;
  background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);color:rgba(248,236,214,.82);
  white-space:nowrap;transition:all .2s ease;
}
.boss-pick-btn:hover{background:rgba(245,197,99,.16);border-color:rgba(245,197,99,.45);color:#fff}
.boss-pick-btn.active{
  background:linear-gradient(135deg,#f1cf81,#c78b2a);color:#1d1305;border-color:#fde6a6;
}
.boss-sprite-stage{
  position:relative;height:218px;border-radius:16px;display:grid;place-items:center;
  background:radial-gradient(circle at 50% 72%,rgba(245,186,74,.22),rgba(196,120,30,.05) 54%,transparent 76%);
  border:1px solid rgba(226,188,112,.16);overflow:hidden;
}
.boss-sprite-stage::after{
  content:'';position:absolute;bottom:14px;width:142px;height:22px;border-radius:50%;
  background:radial-gradient(ellipse at center,rgba(0,0,0,.65),transparent 72%);pointer-events:none;
}
.boss-sprite-img{
  position:relative;z-index:2;max-height:192px;max-width:86%;object-fit:contain;display:block;
  filter:drop-shadow(0 14px 22px rgba(0,0,0,.72));
  -webkit-mask-image:linear-gradient(to bottom,#000 88%,transparent 100%);
  mask-image:linear-gradient(to bottom,#000 88%,transparent 100%);
  animation:boss-hover 3.2s ease-in-out infinite;
  transition:filter .25s ease,opacity .35s ease,transform .25s ease;
}
html[data-motion3d="off"] .boss-sprite-img{animation:none}
.boss-sprite-stage.is-hurt .boss-sprite-img{
  animation:boss-hit .42s cubic-bezier(.16,1,.3,1);
  filter:brightness(1.55) drop-shadow(0 0 24px rgba(251,191,36,.85));
}
.boss-sprite-stage.is-defeated .boss-sprite-img{
  animation:none;opacity:.34;filter:grayscale(.85) blur(.5px);transform:scale(.92);
}
@keyframes boss-hover{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
@keyframes boss-hit{0%,100%{transform:translateX(0) scale(1)}22%{transform:translateX(-11px) rotate(-4deg) scale(.95)}55%{transform:translateX(10px) rotate(3deg) scale(1.04)}}
.boss-dmg-float{
  position:absolute;top:18px;right:18px;z-index:5;padding:4px 12px;border-radius:999px;
  font-weight:900;font-size:1rem;letter-spacing:.03em;pointer-events:none;
  background:linear-gradient(135deg,#fef08a,#f59e0b);color:#1f1304;
  box-shadow:0 8px 20px -4px rgba(245,158,11,.75);
  animation:boss-dmg-pop .82s ease-out forwards;
}
.boss-dmg-float.crit{background:linear-gradient(135deg,#fffbeb,#f97316);font-size:1.12rem}
.boss-dmg-float.miss{background:linear-gradient(135deg,#fca5a5,#dc2626);color:#fff}
@keyframes boss-dmg-pop{0%{opacity:0;transform:translateY(14px) scale(.82)}20%{opacity:1;transform:translateY(0) scale(1.12)}100%{opacity:0;transform:translateY(-28px) scale(.95)}}
.boss-victory-ribbon{
  position:absolute;inset-inline:16px;z-index:4;padding:9px 14px;border-radius:12px;text-align:center;
  background:linear-gradient(135deg,rgba(245,205,112,.94),rgba(196,133,34,.94));color:#1c1204;
  font-weight:850;font-size:.9rem;letter-spacing:.06em;box-shadow:0 12px 28px rgba(0,0,0,.55);
}
.boss-meta{display:grid;gap:7px}
.boss-name-row{display:flex;align-items:baseline;justify-content:space-between;gap:8px}
.boss-name-row h3{margin:0;font-size:1.02rem;color:#fff6e5}
.boss-hp-num{font-size:.82rem;font-weight:750;color:#fcd34d;font-variant-numeric:tabular-nums}
.boss-hp-track{
  position:relative;height:12px;border-radius:999px;overflow:hidden;
  background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.16);
}
.boss-hp-buffer{
  position:absolute;inset-block:0;left:0;border-radius:999px;
  background:rgba(254,240,138,.78);transition:width .55s ease .14s;
}
.boss-hp-fill{
  position:absolute;inset-block:0;left:0;border-radius:999px;
  background:linear-gradient(90deg,#dc2626,#f59e0b);transition:width .24s cubic-bezier(.22,1,.36,1);
}
.boss-player-bar{
  display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;
  padding-top:8px;border-top:1px solid rgba(255,255,255,.12);font-size:.8rem;color:rgba(247,235,214,.84);
}
.boss-hearts{display:inline-flex;gap:4px;font-size:.96rem;letter-spacing:.06em}
.boss-battle-panel{
  border-radius:20px;padding:20px;background:var(--surface);border:1px solid var(--line);
  display:flex;flex-direction:column;justify-content:space-between;gap:14px;
}
.boss-battle-head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px}
.boss-ch-tag{
  display:inline-flex;align-items:center;gap:6px;padding:4px 11px;border-radius:999px;
  font-size:.76rem;font-weight:700;background:var(--accent-soft,var(--wash));color:var(--accent,var(--link));
}
.boss-atk-hint{font-size:.78rem;color:var(--muted);font-variant-numeric:tabular-nums}
.boss-q-stem{margin:0;font-size:1.02rem;line-height:1.68;font-weight:620;color:var(--ink)}
.boss-opts{display:grid;gap:8px}
.boss-opt-btn{
  text-align:left;padding:11px 14px;border-radius:12px;border:1.5px solid var(--line);
  background:var(--sub);color:var(--ink);font-size:.9rem;line-height:1.5;cursor:pointer;
  transition:all .2s var(--spring-ease,cubic-bezier(.22,1,.36,1));
}
.boss-opt-btn:hover:not(:disabled){border-color:var(--accent);transform:translateY(-1px);background:var(--surface)}
.boss-opt-btn[data-state="correct"]{border-color:#16a34a;background:color-mix(in srgb,#16a34a 14%,var(--surface));color:#15803d;font-weight:650}
.boss-opt-btn[data-state="wrong"]{border-color:var(--red);background:var(--red-bg);color:var(--red)}
:root[data-theme=dark] .boss-opt-btn[data-state="correct"]{color:#86efac}
.boss-feedback-box{
  padding:12px 14px;border-radius:12px;background:var(--sub);border-inline-start:3px solid var(--accent);
  font-size:.86rem;line-height:1.62;white-space:pre-line;color:var(--ink-2);
}
.boss-end-box{display:grid;gap:12px;padding:14px 16px;border-radius:14px;background:var(--sub);border:1px solid var(--line)}
.boss-end-box h3{margin:0;font-size:1.08rem}
.boss-end-box p{margin:0;font-size:.88rem;line-height:1.6}

/* ===== 2. Keyword Blitz Cloze ===== */
.cloze-arena{display:grid;gap:14px}
.cloze-hud{
  display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;
  padding:12px 16px;border-radius:15px;background:var(--surface);border:1px solid var(--line);
}
.cloze-card{
  border-radius:18px;padding:22px;background:var(--surface);border:1px solid var(--line);
  display:grid;gap:16px;
}
.cloze-sentence{
  margin:0;font-size:1.12rem;line-height:1.9;color:var(--ink);font-weight:520;
}
.cloze-blank{
  display:inline-block;min-width:86px;padding:1px 12px;margin:0 4px;border-radius:8px;text-align:center;
  border-bottom:2.5px solid var(--accent);background:color-mix(in srgb,var(--accent-soft,var(--wash)) 72%,var(--surface));
  color:var(--accent);font-weight:750;transition:all .24s ease;
}
.cloze-blank.ok{
  border-bottom-color:#16a34a;background:color-mix(in srgb,#16a34a 16%,var(--surface));color:#15803d;
}
.cloze-blank.bad{
  border-bottom-color:var(--red);background:var(--red-bg);color:var(--red);
}
:root[data-theme=dark] .cloze-blank.ok{color:#86efac}
.cloze-tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.cloze-tile{
  min-height:52px;padding:10px 14px;border-radius:13px;border:1.5px solid var(--line);
  background:var(--sub);color:var(--ink);font-size:.94rem;font-weight:650;cursor:pointer;
  transition:transform .2s var(--spring-ease,cubic-bezier(.22,1,.36,1)),border-color .18s ease,background .18s ease;
}
.cloze-tile:hover:not(:disabled){transform:translateY(-2px);border-color:var(--accent);background:var(--surface)}
.cloze-tile[data-state="correct"]{border-color:#16a34a;background:color-mix(in srgb,#16a34a 15%,var(--surface));color:#15803d}
.cloze-tile[data-state="wrong"]{border-color:var(--red);background:var(--red-bg);animation:pg-shake .32s ease}
:root[data-theme=dark] .cloze-tile[data-state="correct"]{color:#86efac}

/* ===== 3. Speed Match Game ===== */
.match-arena{display:grid;gap:16px}
.match-hud{
  display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;
  padding:14px 18px;border-radius:16px;background:var(--surface);border:1px solid var(--line);
}
.match-metrics{display:flex;flex-wrap:wrap;gap:16px;align-items:center;font-variant-numeric:tabular-nums}
.match-metric{display:grid;gap:2px}
.match-metric span{font-size:.72rem;color:var(--muted);letter-spacing:.04em}
.match-metric strong{font-size:1.18rem;color:var(--ink)}
.match-combo-badge{
  padding:4px 12px;border-radius:999px;font-weight:800;font-size:.84rem;
  background:linear-gradient(135deg,#e5a93c,#c97a16);color:#1a1205;
  transition:transform .24s var(--spring-ease,cubic-bezier(.22,1,.36,1));
}
.match-combo-badge.pop{transform:scale(1.18)}
.match-columns{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.match-col{display:grid;gap:9px;align-content:start}
.match-col-head{font-size:.78rem;font-weight:700;letter-spacing:.08em;color:var(--muted);padding-inline:4px}
.match-card{
  display:flex;align-items:center;justify-content:space-between;gap:10px;
  text-align:left;padding:12px 15px;border-radius:13px;min-height:76px;
  background:var(--surface);border:1.5px solid var(--line);color:var(--ink);
  font-size:.89rem;line-height:1.48;cursor:pointer;
  transition:transform .22s var(--spring-ease,cubic-bezier(.22,1,.36,1)),border-color .18s ease,opacity .28s ease,background .2s ease;
}
.match-card:hover:not(:disabled){transform:translateY(-2px);border-color:color-mix(in srgb,var(--accent) 55%,var(--line))}
.match-card.selected{
  border-color:var(--accent);background:color-mix(in srgb,var(--accent-soft,var(--wash)) 75%,var(--surface));
  box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 18%,transparent);
}
.match-card.matched{
  opacity:.78;border-color:rgba(42,138,94,.46);background:color-mix(in srgb,#2a8a5e 10%,var(--surface));
  color:#2b6647;cursor:default;
}
:root[data-theme=dark] .match-card.matched{color:#86efac;border-color:rgba(134,239,172,.35)}
.match-card.matched .match-card-txt{text-decoration:line-through;text-decoration-color:rgba(42,138,94,.42)}
.match-done-pill{
  flex:none;font-size:.72rem;font-weight:750;padding:2px 8px;border-radius:999px;
  background:rgba(42,138,94,.16);color:#1f6b46;border:1px solid rgba(42,138,94,.32);
}
:root[data-theme=dark] .match-done-pill{color:#86efac;background:rgba(42,138,94,.26)}
.match-card.wrong{
  border-color:var(--red);background:var(--red-bg);animation:pg-shake .32s ease;
}
@keyframes pg-shake{0%,100%{transform:translateX(0)}25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}

/* ===== 4. Wax Seal Journal ===== */
.wax-journal-head{
  display:flex;flex-wrap:nowrap;justify-content:space-between;align-items:center;gap:16px;
  padding:14px 18px;border-radius:16px;
  background:linear-gradient(135deg,color-mix(in srgb,var(--surface) 90%,#efe3cb),var(--surface));
  border:1px solid color-mix(in srgb,#c59a4a 32%,var(--line));
}
.wax-journal-head h2{margin:0 0 3px;font-size:1.08rem}
.wax-journal-head p{margin:0;font-size:.82rem}
.wax-journal-head>button{flex:none;white-space:nowrap}
:root[data-theme=dark] .wax-journal-head{
  background:linear-gradient(135deg,rgba(40,34,26,.82),rgba(20,24,36,.90));
  border-color:rgba(218,184,116,.28);
}
.wax-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.wax-card{
  position:relative;display:grid;justify-items:center;text-align:center;gap:6px;
  padding:14px 12px 13px;border-radius:16px;background:var(--surface);border:1px solid var(--line);
  transition:transform .28s var(--spring-ease,cubic-bezier(.22,1,.36,1)),border-color .22s ease;
}
.wax-card.stamped{border-color:color-mix(in srgb,#c99640 48%,var(--line))}
.wax-card.ready{border-style:dashed;border-color:var(--accent)}
.wax-seal-stage{
  width:96px;height:96px;border-radius:50%;display:grid;place-items:center;
  background:radial-gradient(circle,color-mix(in srgb,#d9b46d 16%,transparent),transparent 72%);
}
.wax-seal-stage img{
  width:88px;height:88px;object-fit:contain;display:block;
  filter:drop-shadow(0 6px 12px rgba(15,23,42,.26));
  transition:transform .42s var(--spring-ease,cubic-bezier(.22,1,.36,1)),filter .3s ease,opacity .3s ease;
}
.wax-card:not(.stamped) .wax-seal-stage img{filter:grayscale(1) opacity(.28)}
.wax-card.just-stamped .wax-seal-stage img{animation:wax-thump .52s cubic-bezier(.16,1,.3,1)}
@keyframes wax-thump{0%{transform:scale(1.65) rotate(-14deg);opacity:.2}55%{transform:scale(.92) rotate(3deg);opacity:1}100%{transform:scale(1) rotate(0deg)}}
.wax-card h3{margin:0;font-size:.96rem;color:var(--ink)}
.wax-card p{margin:0;font-size:.8rem;color:var(--muted);line-height:1.45}
.wax-status-pill{
  font-size:.73rem;font-weight:700;padding:3px 10px;border-radius:999px;
  background:var(--sub);color:var(--muted);border:1px solid var(--line);
}
.wax-card.stamped .wax-status-pill{
  background:color-mix(in srgb,#c59746 18%,var(--surface));color:#9e6d1c;border-color:rgba(197,151,70,.42);
}
:root[data-theme=dark] .wax-card.stamped .wax-status-pill{color:#f3d692}

/* ===== 5. Vintage Brass Emergency Gacha Machine ===== */
.gacha-layout{
  display:grid;grid-template-columns:minmax(296px,332px) minmax(0,1fr);gap:18px;align-items:stretch;
}
.gacha-machine-card{
  position:relative;overflow:hidden;border-radius:20px;padding:16px;
  background:radial-gradient(120% 90% at 50% 0%,#261d17,#120f15);
  border:1px solid rgba(224,186,110,.38);color:#f7ebd6;
  display:grid;justify-items:center;gap:11px;text-align:center;
}
.gacha-art-frame{
  width:100%;max-width:254px;aspect-ratio:4/4.5;max-height:305px;border-radius:14px;overflow:hidden;
  border:1.5px solid rgba(224,186,110,.46);box-shadow:0 18px 34px -16px rgba(0,0,0,.72);
}
.gacha-art-frame img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .45s ease}
.gacha-machine-card.cranking .gacha-art-frame img{animation:gacha-shake .55s ease}
@keyframes gacha-shake{0%,100%{transform:rotate(0) scale(1)}20%{transform:rotate(-3.5deg) scale(1.03)}50%{transform:rotate(3.5deg) scale(1.04)}80%{transform:rotate(-2deg) scale(1.02)}}
.gacha-crank-btn{
  width:100%;min-height:42px;padding:8px 16px;border-radius:999px;font-weight:800;font-size:.88rem;cursor:pointer;
  white-space:nowrap;
  background:linear-gradient(135deg,#f0d28b,#c68e34);color:#1c1306;border:1px solid #fae2a5;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.45),0 10px 24px -12px rgba(224,186,110,.6);
}
.gacha-sub-note{font-size:.77rem;color:rgba(245,232,205,.76);white-space:nowrap}
.gacha-capsule-stage{
  border-radius:20px;padding:22px;background:var(--surface);border:1px solid var(--line);
  display:flex;flex-direction:column;justify-content:space-between;gap:16px;
}
.gacha-capsule-main{display:grid;gap:12px}
.gacha-pool-foot{
  display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;
  padding:11px 14px;border-radius:12px;background:var(--sub);border:1px dashed color-mix(in srgb,var(--line) 90%,var(--accent));
  font-size:.8rem;color:var(--muted);
}
:root[data-theme=dark] .gacha-pool-foot{
  color:rgba(226,232,240,.82);border-color:rgba(148,163,184,.36);background:rgba(255,255,255,.04);
}
:root[data-theme=dark] .gacha-pool-foot button{
  color:#e2e8f0;border-color:rgba(148,163,184,.42);background:rgba(255,255,255,.06);
}
.gacha-pill-tag{
  display:inline-flex;align-items:center;gap:6px;width:fit-content;padding:4px 12px;border-radius:999px;
  font-size:.76rem;font-weight:750;background:var(--accent-soft,var(--wash));color:var(--accent,var(--link));
}
.gacha-capsule-body{
  padding:16px 18px;border-radius:14px;background:var(--sub);border:1px solid var(--line);
  display:grid;gap:10px;line-height:1.72;font-size:.96rem;
}
.gacha-capsule-img{max-height:240px;width:auto;max-width:100%;border-radius:10px;object-fit:contain;margin-inline:auto;display:block}

/* ===== Feynman Speak-to-Tomato Modal ===== */
.feynman-modal{inset:0;margin:auto;height:fit-content;width:min(540px,calc(100vw - 24px))}
.feynman-stage{
  display:grid;grid-template-columns:108px minmax(0,1fr);gap:14px;align-items:center;
  padding:12px 14px;border-radius:14px;background:var(--sub);border:1px solid var(--line);
}
.feynman-mascot-wrap{
  width:104px;height:104px;border-radius:50%;overflow:hidden;display:grid;place-items:center;
  background:radial-gradient(circle,color-mix(in srgb,var(--accent-soft,var(--wash)) 42%,transparent),transparent 74%);
}
.feynman-mascot-wrap img{width:98px;height:98px;object-fit:contain;display:block;mix-blend-mode:multiply}
:root[data-theme=dark] .feynman-mascot-wrap{
  background:radial-gradient(circle,rgba(255,244,228,.16),rgba(22,28,42,.38));border:1px solid rgba(255,255,255,.12);
}
:root[data-theme=dark] .feynman-mascot-wrap img{mix-blend-mode:normal}
.feynman-row-end{justify-content:space-between;align-items:center}
.feynman-badge{font-size:.72rem;font-weight:750;color:var(--accent);letter-spacing:.04em}
.feynman-meta h3{margin:3px 0 4px;font-size:1.02rem;line-height:1.35}
.feynman-meta p{margin:0;font-size:.82rem;line-height:1.45}
.feynman-recorder{display:grid;gap:8px;padding:12px;border-radius:12px;background:var(--sub);border:1px solid var(--line)}
#feynman-wave{width:100%;height:48px;border-radius:8px;background:color-mix(in srgb,var(--surface) 72%,transparent);display:block}
.feynman-timer{font-variant-numeric:tabular-nums;font-weight:750;font-size:1.02rem;color:var(--ink)}
.feynman-rubric-box{display:grid;gap:8px}
.feynman-row-between{justify-content:space-between;align-items:center}
.feynman-points{display:grid;gap:6px;max-height:180px;overflow:auto}
.feynman-point-row{
  display:flex;align-items:flex-start;gap:8px;padding:8px 10px;border-radius:10px;
  background:var(--sub);border:1px solid var(--line);font-size:.86rem;line-height:1.5;cursor:pointer;
}
.feynman-point-row input{margin-top:3px;accent-color:var(--red)}
.feynman-ref-text{
  padding:10px 12px;border-radius:10px;background:var(--sub);border-inline-start:3px solid var(--accent);
  font-size:.85rem;line-height:1.62;white-space:pre-line;max-height:140px;overflow:auto;
}
.feynman-trigger-btn{font-size:.82rem!important;min-height:32px!important;padding:4px 11px!important}

/* ===== Floating Frosted Scratchpad ===== */
.scratchpad-overlay{
  position:fixed;inset:0;z-index:120;display:grid;grid-template-rows:auto minmax(0,1fr);
  background:color-mix(in srgb,var(--paper) 36%,transparent);
  backdrop-filter:blur(1.2px);-webkit-backdrop-filter:blur(1.2px);
  transition:backdrop-filter .22s ease,background .22s ease;
}
.scratchpad-overlay.frosted-heavy{
  background:color-mix(in srgb,var(--paper) 78%,transparent);
  backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);
}
.scratchpad-overlay[hidden]{display:none!important}
.scratchpad-toolbar{
  display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;
  padding:10px 16px;background:color-mix(in srgb,var(--surface) 94%,transparent);
  border-bottom:1px solid var(--line);box-shadow:0 8px 24px -16px rgba(15,23,42,.3);
}
.scratchpad-brand{font-size:.94rem;color:var(--ink)}
.scratchpad-colors{display:flex;gap:8px;align-items:center}
.sp-color{
  width:30px;height:30px;min-height:30px;padding:3px;border-radius:50%;
  border:2px solid var(--line);background:var(--surface);display:grid;place-items:center;cursor:pointer;
}
.sp-color span{width:18px;height:18px;border-radius:50%;display:block}
.sp-color[data-sp-color="#18202c"] span{background:#18202c}
.sp-color[data-sp-color="#c22938"] span{background:#c22938}
.sp-color[data-sp-color="#1d5bd6"] span{background:#1d5bd6}
.sp-color[aria-pressed="true"]{border-color:var(--accent);transform:scale(1.12)}
.scratchpad-tools{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.scratchpad-tools button{min-height:34px;padding:5px 12px;font-size:.82rem}
.scratchpad-tools button[aria-pressed="true"]{background:var(--wash);border-color:var(--ring);color:var(--link)}
#scratchpad-canvas{width:100%;height:100%;display:block;touch-action:none;cursor:crosshair}

@media(max-width:1024px){
  .boss-layout,.gacha-layout{grid-template-columns:minmax(0,1fr)}
}
@media(max-width:768px){
  .pg-hub{gap:8px;padding-bottom:calc(88px + env(safe-area-inset-bottom,0px))}
  .pg-game-hero{border-radius:18px;gap:9px}
  .pg-stage-head,.pg-stage-hud{gap:5px}
  .pg-stage-hud span{padding:3px 7px}
  .pg-game-hero .wax-card{padding:10px 5px}
  .pg-game-hero .wax-journal-head>button{white-space:normal;max-width:100%}
  .pg-game-hero .match-columns{grid-template-columns:minmax(0,2fr) minmax(0,3fr);gap:6px}
  .pg-game-hero .match-card{font-size:.8rem;padding:8px;flex-wrap:wrap;gap:3px}
  .pg-game-hero .gacha-art-frame{max-height:180px;width:auto;max-width:100%}
  .boss-stage-card{padding:10px 12px;gap:8px}
  .boss-sprite-stage{height:122px}
  .boss-sprite-img{max-height:110px}
  .boss-player-bar{padding-right:0}
  .boss-battle-panel{padding:13px}
  .match-columns,.cloze-tiles{grid-template-columns:minmax(0,1fr)}
  .wax-journal-head{flex-wrap:wrap}
  .wax-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .feynman-stage{grid-template-columns:76px minmax(0,1fr)}
  .feynman-mascot-wrap{width:74px;height:74px}
  .feynman-mascot-wrap img{width:68px;height:68px}
  #topbar #scratchpad-open .tool-label{display:none}
}
"""

JS = r"""
(() => {
  /* Shared synthesizer owns mute state and pet-specific voicing. */
  function playTone(eventName, opts) {
    window.__QIMO_AUDIO__?.play?.(eventName, opts);
  }
  function playComboTone(combo) { playTone('combo', { combo }); }
  function playWaxThump() { playTone('wax_stamp'); }
  function playGachaCrank() { playTone('gacha_crank'); }

  /* ===== Shared Studio Assets, Stardust & All-Chapter Scope Engine ===== */
  const GAME_ART = window.__QIMO_THEME_BUNDLE__?.gameArt || {};
  function addHallImage(host, src, cls = '', alt = '') {
    if (!/^data:image\/(?:webp|png|jpeg|gif);base64,/i.test(src)) return;
    const image = node('img', '', cls);
    image.alt = alt;
    image.src = src;
    host.append(image);
  }
  function syncHallPet(hub) {
    const slot = hub.querySelector('.pg-hall-companion');
    if (!slot) return;
    const pet = window.__QIMO_GET_ACTIVE_PET__?.();
    slot.replaceChildren();
    addHallImage(slot, pet?.sprites?.cheer || pet?.sprites?.idle, 'pg-hall-pet', pet?.name || '伴学伙伴');
  }
  function studioArt() {
    return (window.__QIMO_THEME_BUNDLE__ || course?.themeBundle || {}).studioArt || {};
  }
  function studyChapters() {
    return (course?.chapters || []).filter(ch => ch && !ch.gallery);
  }
  function getCoveredChapters() {
    const arr = state?.preferences?.coveredChapters?.value;
    return Array.isArray(arr) ? arr : [];
  }
  let refreshCockpit = null;
  function markChapterCovered(chId) {
    if (!chId) return;
    const valid = studyChapters().some(c => c.id === chId);
    if (!valid) return;
    const cur = getCoveredChapters();
    if (cur.includes(chId)) return;
    const next = [...cur, chId].slice(0, 64);
    if (typeof change === 'function') change('preferences', 'coveredChapters', { value: next });
    refreshCockpit?.();
  }
  function getDefeatedBosses() {
    const arr = state?.preferences?.bossDefeated?.value;
    return Array.isArray(arr) ? arr : [];
  }
  function computeEarnedStardust() {
    const quizzesPassed = Object.values(state?.quizzes || {}).filter(r => r?.value === 'pass').length;
    const cardsKnown = Object.values(state?.cards || {}).filter(r => r?.value === 'known').length;
    const pomos = Object.keys(state?.preferences || {}).filter(k => k.startsWith('focus-')).length;
    const tarotDays = Array.isArray(state?.preferences?.tarotHistory?.value) ? state.preferences.tarotHistory.value.length : 0;
    const feynman = Number(state?.preferences?.feynmanCount?.value || 0);
    const bosses = getDefeatedBosses().length;
    return 20 + quizzesPassed * 5 + cardsKnown * 3 + pomos * 25 + tarotDays * 10 + feynman * 15 + bosses * 40;
  }
  function getStardust() {
    const stored = state?.preferences?.studioStardust?.value;
    return Math.max(Number.isInteger(stored) ? stored : 0, computeEarnedStardust());
  }
  function addStardust(delta) {
    const next = Math.min(999999, getStardust() + delta);
    if (typeof change === 'function') change('preferences', 'studioStardust', { value: next });
    refreshCockpit?.();
    return next;
  }
  window.__QIMO_STARDUST__ = { get: getStardust, add: addStardust, art: studioArt };

  let pgScope = 'all'; // 'all' | 'high' | chapter.id
  function scopedChapters() {
    const chs = studyChapters();
    if (pgScope === 'high') {
      const hi = chs.filter(c => c.high);
      return hi.length ? hi : chs;
    }
    if (pgScope !== 'all') {
      const one = chs.filter(c => c.id === pgScope);
      if (one.length) return one;
    }
    return chs;
  }
  function resolveChapterId(item) {
    if (!item) return '';
    if (item.chapterId) return item.chapterId;
    if (item.unit) return item.unit;
    const chs = studyChapters();
    if (item.chapter) {
      const m = chs.find(c => c.id === item.chapter || c.title === item.chapter || c.title.includes(item.chapter));
      if (m) return m.id;
    }
    return '';
  }
  function getScopedQuizzes() {
    const chs = scopedChapters();
    const out = [];
    for (const ch of chs) {
      for (const q of (ch.quiz || [])) out.push({ ...q, _chId: ch.id, _chTitle: ch.title });
    }
    if (!out.length) {
      for (const ch of studyChapters()) {
        for (const q of (ch.quiz || [])) out.push({ ...q, _chId: ch.id, _chTitle: ch.title });
      }
    }
    return out;
  }
  function getScopedCards() {
    const allowed = new Set(scopedChapters().map(c => c.id));
    const cards = Array.isArray(course?.cards) ? course.cards : [];
    const filtered = cards.filter(c => {
      const cid = resolveChapterId(c);
      return !cid || allowed.has(cid);
    });
    return filtered.length ? filtered : cards;
  }
  window.__QIMO_PG_SCOPE__ = {
    getScope: () => pgScope,
    setScope: (s) => { pgScope = s || 'all'; onScopeChanged(); },
    chapters: studyChapters,
    scopedChapters,
    markCovered: markChapterCovered,
    getCovered: getCoveredChapters,
    getScopedQuizzes,
    getScopedCards,
    resolveChapterId
  };

  function onScopeChanged() {
    unmountGame();
    buildMatchDeck();
    buildClozeDeck();
    resetBossQuestionPool();
    if (typeof window.__QIMO_TAROT_REFRESH_CHECKS__ === 'function') window.__QIMO_TAROT_REFRESH_CHECKS__();
  }

  /* ===== 1. Exam Boss Battle (3A Dark-Gold Arena) ===== */
  const BOSS_ROSTER = [
    { id: 'boss_slime', short: '史莱姆', name: '迷雾史莱姆 · 基础概念守卫', maxHp: 100, tier: '基础热身', atkDmg: 25, critDmg: 38, intro: '专吞模糊定义！连续答对触发金光暴击斩。' },
    { id: 'boss_golem', short: '魔像', name: '混淆魔像 · 易错陷阱石像', maxHp: 140, tier: '进阶排雷', atkDmg: 28, critDmg: 42, intro: '藏着大量相似概念干扰项，稳住连击击碎护甲！' },
    { id: 'boss_dragon', short: '巨龙', name: '压轴巨龙 · 期末终极领主', maxHp: 180, tier: '压轴终战', atkDmg: 30, critDmg: 48, intro: '全书压轴大关，击败它收获 +40 星尘与金箔雨礼赞！' }
  ];
  let bossIdx = 0, bossHp = 100, bossBufHp = 100, playerHearts = 3, bossCombo = 0;
  let bossPool = [], bossQ = null, bossQState = null; // { done, passed, chosenIdx, revealed }
  let bossHurtFlag = false, bossFloatDmg = null, bossResult = ''; // '' | 'win' | 'lose'

  function currentBoss() { return BOSS_ROSTER[bossIdx] || BOSS_ROSTER[0]; }

  function buildBossPool() {
    const missedIds = new Set(Object.entries(state?.quizzes || {}).filter(([, r]) => r?.value === 'miss').map(([k]) => k));
    const covered = new Set(getCoveredChapters());
    const qs = getScopedQuizzes();
    const list = [];
    for (const q of qs) {
      const spec = q.spec || {};
      const hasOpts = (Array.isArray(spec.options) && spec.options.length >= 2) || (Array.isArray(q.options) && q.options.length >= 2);
      let weight = Math.random() * 5 + (hasOpts ? 4 : 1);
      if (missedIds.has(q.id)) weight += 5;
      if (q._chId && !covered.has(q._chId)) weight += 4;
      list.push({ kind: 'quiz', item: q, chId: q._chId || '', chTitle: q._chTitle || '', weight });
    }
    for (const c of getScopedCards()) {
      const cid = resolveChapterId(c);
      list.push({ kind: 'card', item: c, chId: cid, chTitle: chapterTitle(cid), weight: Math.random() * 3 + (cid && !covered.has(cid) ? 3 : 0) });
    }
    list.sort((a, b) => b.weight - a.weight);
    return list;
  }

  function nextBossQuestion() {
    if (!bossPool.length) bossPool = buildBossPool();
    bossQ = bossPool.shift() || null;
    bossQState = { done: false, passed: false, chosenIdx: -1, revealed: false };
  }

  function resetBossQuestionPool() {
    bossPool = buildBossPool();
    if (!bossResult) nextBossQuestion();
  }

  function startBossBattle(idx = bossIdx) {
    bossIdx = idx;
    const b = currentBoss();
    bossHp = b.maxHp; bossBufHp = b.maxHp;
    playerHearts = 3; bossCombo = 0; bossResult = ''; bossHurtFlag = false; bossFloatDmg = null;
    bossPool = buildBossPool();
    nextBossQuestion();
  }

  function resolveBossAttack(isHit) {
    const b = currentBoss();
    if (bossQ?.chId) markChapterCovered(bossQ.chId);
    if (isHit) {
      bossCombo++;
      const isCrit = bossCombo >= 2;
      const dmg = isCrit ? b.critDmg : b.atkDmg;
      if (bossQState) bossQState.lastDmg = dmg;
      bossBufHp = bossHp;
      bossHp = Math.max(0, bossHp - dmg);
      bossHurtFlag = true;
      bossFloatDmg = { text: isCrit ? `-${dmg} CRIT!` : `-${dmg}`, cls: isCrit ? 'crit' : '' };
      if (gameFx) {
        playTone('card_slash', { crit: isCrit });
        bossFloatDmg = null;
        afterDraw = (fx, stage) => {
          const target = stage.querySelector('.boss-sprite-stage');
          fx.slash(target, { color:isCrit ? '#ffe099' : '#8ff7ff', radius:isCrit ? 65 : 48 });
          fx.popup(target, `-${dmg}`, isCrit ? 'crit' : 'dmg');
          fx.shake();
        };
      } else {
        window.__QIMO_VFX__?.playSwordSlash?.(document.getElementById('boss-sprite-stage'), isCrit);
      }
      gameTimeout(() => {
        bossBufHp = bossHp;
        bossHurtFlag = false;
        const bufEl = document.getElementById('boss-hp-buffer');
        if (bufEl) bufEl.style.width = `${Math.round((bossBufHp / b.maxHp) * 100)}%`;
      }, 240);
      if (bossHp <= 0) {
        bossResult = 'win';
        const prev = getDefeatedBosses();
        if (!prev.includes(b.id) && typeof change === 'function') {
          change('preferences', 'bossDefeated', { value: [...prev, b.id] });
        }
        addStardust(40);
        window.__QIMO_VFX__?.playVictoryRain?.();
        window.__QIMO_PET_SAY__?.('celebrate', `太帅了！一举斩落「${b.short}」，+40 星尘已入账！`, 5000);
        if (typeof window.__QIMO_PARTICLE_PULSE__ === 'function') window.__QIMO_PARTICLE_PULSE__();
        if (typeof notice === 'function') notice(`⚔️ 斩落「${b.short}」！获得 +40 专注星尘，考点已稳稳拿下！`);
      }
    } else {
      bossCombo = 0;
      playerHearts = Math.max(0, playerHearts - 1);
      if (gameFx) {
        afterDraw = (fx, stage) => {
          const target = stage.querySelector('.boss-hearts');
          fx.slash(target, { color:'#ff8599', radius:30 });
          fx.popup(target, '护盾 -1', 'dmg');
          fx.shake();
        };
      } else bossFloatDmg = { text:'护盾 -1', cls:'miss' };
      playTone('quiz_miss');
      if (playerHearts <= 0) {
        bossResult = 'lose';
        if (typeof notice === 'function') notice('🛡️ 护盾耗尽！已把失分考点记入错题本，回血再战！');
      }
    }
    gameTimeout(() => { bossFloatDmg = null; }, 880);
  }

  function renderBossTab(host) {
    if (!bossQ && !bossResult) startBossBattle(bossIdx);
    const b = currentBoss();
    const art = studioArt();
    const defeated = getDefeatedBosses();
    const layout = node('div', '', 'boss-layout');

    // Left 3A Arena Stage
    const stageCard = node('section', '', 'boss-stage-card');
    const picker = node('div', '', 'boss-selector');
    BOSS_ROSTER.forEach((item, i) => {
      const done = defeated.includes(item.id);
      const btn = button((done ? '👑 ' : '') + item.short, () => {
        startBossBattle(i);
        if (typeof render === 'function') render();
      }, { className: 'boss-pick-btn' + (i === bossIdx ? ' active' : ''), id: 'boss-pick-' + item.id });
      picker.append(btn);
    });

    const spriteStage = node('div', '', 'boss-sprite-stage' + (bossHurtFlag ? ' is-hurt' : '') + (bossResult === 'win' ? ' is-defeated' : ''));
    spriteStage.id = 'boss-sprite-stage';
    if (art[b.id]) {
      const im = document.createElement('img');
      im.className = 'boss-sprite-img'; im.src = art[b.id]; im.alt = b.name;
      spriteStage.append(im);
    }
    if (bossFloatDmg) {
      spriteStage.append(node('span', bossFloatDmg.text, 'boss-dmg-float ' + bossFloatDmg.cls));
    }
    if (bossResult === 'win') {
      spriteStage.append(node('div', '✦ VICTORY · 考场领主已斩落', 'boss-victory-ribbon'));
    }

    const meta = node('div', '', 'boss-meta');
    const nRow = node('div', '', 'boss-name-row');
    nRow.append(node('h3', b.name), node('span', `HP ${bossHp} / ${b.maxHp}`, 'boss-hp-num'));
    const track = node('div', '', 'boss-hp-track');
    const buf = node('div', '', 'boss-hp-buffer'); buf.id = 'boss-hp-buffer';
    buf.style.width = `${Math.round((bossBufHp / b.maxHp) * 100)}%`;
    const fill = node('div', '', 'boss-hp-fill');
    fill.style.width = `${Math.round((bossHp / b.maxHp) * 100)}%`;
    track.append(buf, fill);
    const pBar = node('div', '', 'boss-player-bar');
    const hearts = node('span', '❤️'.repeat(playerHearts) + '🖤'.repeat(3 - playerHearts), 'boss-hearts');
    hearts.setAttribute('aria-label', `剩余护盾 ${playerHearts} 颗`);
    pBar.append(
      hearts,
      node('span', bossCombo >= 2 ? `🔥 暴击连斩 ×${bossCombo}` : `已攻破 ${defeated.length}/3 位领主`)
    );
    meta.append(nRow, track, pBar);
    stageCard.append(picker, spriteStage, meta);

    // Right Battle Control Panel
    const panel = node('section', '', 'boss-battle-panel');
    const main = node('div', '', 'gacha-capsule-main');
    if (bossResult === 'win') {
      const end = node('div', '', 'boss-end-box');
      end.append(
        node('span', '🏆 斩落成功 · +40 专注星尘', 'boss-ch-tag'),
        node('h3', `已彻底击败「${b.name}」`),
        node('p', '本场命中的所有章节已自动点亮上方「全章节覆盖条」。点击下方挑战下一位更强领主，或切换单章专项继续刷！'),
        row(
          button(bossIdx < BOSS_ROSTER.length - 1 ? '挑战下一位 Boss →' : '再战压轴巨龙', () => {
            startBossBattle(bossIdx < BOSS_ROSTER.length - 1 ? bossIdx + 1 : 0);
            if (typeof render === 'function') render();
          }, { className: 'primary', id: 'boss-next-btn' }),
          button('重开本场决斗', () => { startBossBattle(bossIdx); if (typeof render === 'function') render(); })
        )
      );
      main.append(end);
    } else if (bossResult === 'lose') {
      const end = node('div', '', 'boss-end-box');
      end.append(
        node('span', '🛡️ 护盾归零 · 考前排雷成功', 'boss-ch-tag'),
        node('h3', '这波陷阱提前帮你踩出来了'),
        node('p', '答错的题已自动登记到「错题本」，满血重开后再斩它一次！'),
        row(button('满血重开决斗', () => { startBossBattle(bossIdx); if (typeof render === 'function') render(); }, { className: 'primary', id: 'boss-retry-btn' }))
      );
      main.append(end);
    } else if (bossQ) {
      const head = node('div', '', 'boss-battle-head');
      const chBadge = bossQ.chTitle ? bossQ.chTitle.slice(0, 18) : '综合考点';
      const atkLabel = bossQState.done
        ? (bossQState.passed ? `本招命中 -${bossQState.lastDmg || b.atkDmg} HP` : '本招受击 · 护盾 -1')
        : `本招命中 -${bossCombo >= 1 ? b.critDmg : b.atkDmg} HP`;
      head.append(
        node('span', `${chBadge} · ${bossQ.kind === 'quiz' ? (bossQ.item.type || '真题招式') : '闪卡快答'}`, 'boss-ch-tag'),
        node('span', atkLabel, 'boss-atk-hint')
      );
      main.append(head);

      if (bossQ.kind === 'quiz') {
        const q = bossQ.item;
        const spec = q.spec || {};
        const rawStem = String(q.prompt || q.q || q.question || '');
        const cleanStem = (spec.options && spec.options.length)
          ? rawStem.replace(/\r?\n\s*[A-HＡ-Ｈ]\s*[.．、:：)）][\s\S]*$/, '')
          : rawStem;
        main.append(node('p', plain(readableSources(cleanStem)), 'boss-q-stem'));

        const specOpts = Array.isArray(spec.options) && spec.options.length ? spec.options : null;
        const plainOpts = !specOpts && Array.isArray(q.options) && q.options.length ? q.options : null;
        const opts = specOpts
          ? specOpts.map((o, oi) => ({
              id: String(o.id || String.fromCharCode(65 + oi)).toUpperCase(),
              label: ['T', 'F'].includes(String(o.id)) ? String(o.text || '') : `${o.id || String.fromCharCode(65 + oi)}. ${o.text || ''}`
            }))
          : plainOpts
            ? plainOpts.map((txt, oi) => ({
                id: String.fromCharCode(65 + oi),
                label: /^[A-Z][.、\s]/.test(String(txt)) ? String(txt) : `${String.fromCharCode(65 + oi)}. ${txt}`
              }))
            : [];
        const correctSet = new Set(
          (Array.isArray(spec.correct) && spec.correct.length
            ? spec.correct
            : String(q.answer || q.a || '').trim().toUpperCase().replace(/[^A-Z]/g, '').split('')
          ).map(s => String(s).toUpperCase()).filter(Boolean)
        );

        if (opts.length >= 2) {
          const optWrap = node('div', '', 'boss-opts');
          opts.forEach((optObj, oi) => {
            const btn = document.createElement('button');
            btn.type = 'button'; btn.className = 'boss-opt-btn';
            btn.textContent = optObj.label;
            btn.disabled = bossQState.done;
            if (bossQState.done) {
              if (correctSet.has(optObj.id)) btn.dataset.state = 'correct';
              else if (bossQState.chosenIdx === oi) btn.dataset.state = 'wrong';
            }
            btn.addEventListener('click', () => {
              if (bossQState.done) return;
              const isAns = correctSet.has(optObj.id);
              bossQState = { done: true, passed: isAns, chosenIdx: oi, revealed: true };
              if (typeof change === 'function' && q.id) change('quizzes', q.id, { value: isAns ? 'pass' : 'miss' });
              resolveBossAttack(isAns);
              if (typeof render === 'function') render();
            });
            optWrap.append(btn);
          });
          main.append(optWrap);
        } else {
          if (!bossQState.revealed) {
            main.append(row(button('亮出标答核对出招', () => {
              bossQState.revealed = true; if (typeof render === 'function') render();
            }, { className: 'primary', id: 'boss-reveal-btn' })));
          } else if (!bossQState.done) {
            main.append(row(
              button('⚔️ 答对了！金光斩击', () => {
                bossQState.done = true; bossQState.passed = true;
                if (typeof change === 'function' && q.id) change('quizzes', q.id, { value: 'pass' });
                resolveBossAttack(true);
                if (typeof render === 'function') render();
              }, { className: 'primary', id: 'boss-hit-btn' }),
              button('🛡️ 没答全（受击记错题）', () => {
                bossQState.done = true; bossQState.passed = false;
                if (typeof change === 'function' && q.id) change('quizzes', q.id, { value: 'miss' });
                resolveBossAttack(false);
                if (typeof render === 'function') render();
              })
            ));
          }
        }
        if (bossQState.revealed) {
          const ansText = [q.answer || q.a ? `参考答案：${q.answer || q.a}` : '', q.analysis || q.explain || ''].filter(Boolean).join('\n');
          if (ansText) main.append(node('div', plain(readableSources(ansText)).slice(0, 320), 'boss-feedback-box'));
        }
      } else {
        const c = bossQ.item;
        main.append(node('p', plain(readableSources(c.title || '核心概念快答')), 'boss-q-stem'));
        if (!bossQState.revealed) {
          main.append(row(button('翻开闪卡核对出招', () => {
            bossQState.revealed = true; if (typeof render === 'function') render();
          }, { className: 'primary', id: 'boss-reveal-btn' })));
        } else {
          const body = [c.plainLogic, c.reciteItems, c.hint].filter(Boolean).join('\n');
          main.append(node('div', plain(readableSources(body || '已翻转')).slice(0, 280), 'boss-feedback-box'));
          if (!bossQState.done) {
            main.append(row(
              button('⚔️ 精准背出！斩击 Boss', () => {
                bossQState.done = true; bossQState.passed = true;
                if (typeof syncCardToMemory === 'function') syncCardToMemory(c, { rating: 'known' });
                resolveBossAttack(true);
                if (typeof render === 'function') render();
              }, { className: 'primary', id: 'boss-hit-btn' }),
              button('🛡️ 记混了（受击标待巩固）', () => {
                bossQState.done = true; bossQState.passed = false;
                if (typeof syncCardToMemory === 'function') syncCardToMemory(c, { rating: 'again', starred: true });
                resolveBossAttack(false);
                if (typeof render === 'function') render();
              })
            ));
          }
        }
      }

      if (bossQState.done && !bossResult) {
        main.append(row(button('下一招继续追击 →', () => {
          nextBossQuestion(); if (typeof render === 'function') render();
        }, { className: 'primary', id: 'boss-next-move' })));
      }
    }

    const foot = node('div', '', 'gacha-pool-foot');
    foot.append(
      node('span', b.intro),
      button('重置本场', () => { startBossBattle(bossIdx); if (typeof render === 'function') render(); })
    );
    panel.append(main, foot);
    layout.append(stageCard, panel);
    host.append(layout);
  }

  /* ===== 2. Keyword Blitz Cloze Game (极速关键词填词台) ===== */
  let clozeDeck = [], clozeIdx = 0, clozeStreak = 0, clozeDoneCount = 0;
  let clozePicked = null; // { value, correct }

  function collectAllCourseTerms() {
    const terms = new Set();
    const pushTerm = (raw) => {
      const t = plain(readableSources(String(raw || ''))).replace(/[（）()【】\[\]《》「」“”"'\s:：；;，,。、]/g, '').trim();
      if (t.length >= 2 && t.length <= 10 && !/^\d+$/.test(t) && !/^(?:定义|概念|考点|特点|作用|分类|原理|总结)$/.test(t)) {
        terms.add(t);
      }
    };
    for (const ch of studyChapters()) {
      for (const s of (ch.crash?.skeleton || [])) {
        for (const k of (s.keywords || [])) pushTerm(k);
        pushTerm(s.heading);
      }
    }
    for (const c of (course?.cards || [])) pushTerm(c.title);
    return [...terms];
  }

  function buildClozeDeck() {
    const allTerms = collectAllCourseTerms();
    const rawItems = [];
    const usedSentences = new Set();

    const tryAdd = (chId, chTitle, rawSent, candidateKeywords) => {
      const sent = plain(readableSources(String(rawSent || ''))).replace(/\s+/g, ' ').trim();
      if (sent.length < 14 || sent.length > 150 || usedSentences.has(sent)) return;
      let answer = '';
      for (const kw of candidateKeywords) {
        const cleanKw = plain(readableSources(String(kw || ''))).trim();
        if (cleanKw.length >= 2 && cleanKw.length <= 10 && sent.includes(cleanKw) && cleanKw.length < sent.length * 0.45) {
          answer = cleanKw; break;
        }
      }
      if (!answer) {
        const m = sent.match(/[「“]([^」”]{2,10})[」”]/);
        if (m) answer = m[1];
      }
      if (!answer) {
        for (const t of allTerms) {
          if (t.length >= 2 && t.length <= 9 && sent.includes(t) && t.length < sent.length * 0.4) {
            answer = t; break;
          }
        }
      }
      if (!answer) return;
      usedSentences.add(sent);
      const distractors = allTerms
        .filter(t => t !== answer && !sent.includes(t) && Math.abs(t.length - answer.length) <= 4)
        .sort(() => Math.random() - 0.5)
        .slice(0, 3);
      while (distractors.length < 3) {
        const fallback = allTerms.find(t => t !== answer && !distractors.includes(t));
        if (!fallback) break;
        distractors.push(fallback);
      }
      if (distractors.length < 2) return;
      const options = [answer, ...distractors].sort(() => Math.random() - 0.5);
      rawItems.push({ chId, chTitle, sentence: sent, answer, options });
    };

    const chs = scopedChapters();
    const covered = new Set(getCoveredChapters());
    const orderedChs = [...chs].sort((a, b) => (covered.has(a.id) ? 1 : 0) - (covered.has(b.id) ? 1 : 0) + (Math.random() - 0.5) * 0.4);
    for (const ch of orderedChs) {
      for (const s of (ch.crash?.skeleton || [])) {
        tryAdd(ch.id, ch.title, s.core || s.oneLine, s.keywords || []);
      }
      if (ch.crash?.oneLineTakeaway) {
        tryAdd(ch.id, ch.title, ch.crash.oneLineTakeaway, (ch.crash.skeleton || []).flatMap(x => x.keywords || []));
      }
    }
    if (rawItems.length < 8) {
      for (const c of getScopedCards()) {
        const cid = resolveChapterId(c);
        tryAdd(cid, chapterTitle(cid), c.plainLogic || c.reciteItems || c.fullAnswer, [c.title]);
      }
    }
    clozeDeck = rawItems.sort(() => Math.random() - 0.5).slice(0, 8);
    clozeIdx = 0; clozePicked = null; clozeDoneCount = 0;
  }

  function renderClozeTab(host) {
    if (!clozeDeck.length) buildClozeDeck();
    const best = Number(state?.preferences?.clozeBestStreak?.value || 0);
    const wrap = node('section', '', 'cloze-arena');

    const hud = node('div', '', 'cloze-hud');
    const metrics = node('div', '', 'match-metrics');
    for (const [lab, val] of [
      ['本轮进度', `${Math.min(clozeIdx + 1, Math.max(1, clozeDeck.length))} / ${Math.max(1, clozeDeck.length)}`],
      ['当前连击', `×${clozeStreak}`],
      ['最高连击纪录', best ? `×${best}` : '待刷新']
    ]) {
      const m = node('div', '', 'match-metric');
      m.append(node('span', lab), node('strong', val));
      metrics.append(m);
    }
    hud.append(metrics, button('换一组新词题', () => {
      clozeStreak = 0; buildClozeDeck(); if (typeof render === 'function') render();
    }, { className: 'primary', id: 'cloze-restart-btn' }));
    wrap.append(hud);

    if (!clozeDeck.length) {
      wrap.append(node('p', '当前所选范围暂无足够的核心术语句面，请切换为「全书智能轮巡」。', 'muted'));
      host.append(wrap); return;
    }

    const item = clozeDeck[clozeIdx % clozeDeck.length];
    const card = node('article', '', 'cloze-card');
    const top = node('div', '', 'boss-battle-head');
    top.append(
      node('span', `🧩 ${(item.chTitle || '全书高频').slice(0, 22)} · 关键术语精准填空`, 'boss-ch-tag'),
      node('span', '点选下方磁吸词砖填入空缺', 'boss-atk-hint')
    );
    card.append(top);

    const p = node('p', '', 'cloze-sentence');
    const splitAt = item.sentence.indexOf(item.answer);
    const before = splitAt >= 0 ? item.sentence.slice(0, splitAt) : item.sentence;
    const after = splitAt >= 0 ? item.sentence.slice(splitAt + item.answer.length) : '';
    const blankText = clozePicked ? item.answer : '　　？　　';
    const blankCls = 'cloze-blank' + (clozePicked ? (clozePicked.correct ? ' ok' : ' bad') : '');
    p.append(document.createTextNode(before), node('span', blankText, blankCls), document.createTextNode(after));
    card.append(p);

    const tiles = node('div', '', 'cloze-tiles');
    item.options.forEach((opt, oi) => {
      const btn = document.createElement('button');
      btn.type = 'button'; btn.className = 'cloze-tile';
      let tileText = opt;
      if (clozePicked) {
        if (opt === item.answer) { btn.dataset.state = 'correct'; tileText = opt + '  ✓'; }
        else if (clozePicked.value === opt) { btn.dataset.state = 'wrong'; tileText = opt + '  ✕'; }
      }
      btn.textContent = tileText;
      btn.dataset.clozeIdx = String(oi);
      btn.disabled = Boolean(clozePicked);
      btn.addEventListener('click', (ev) => {
        if (clozePicked) return;
        const ok = opt === item.answer;
        clozePicked = { value: opt, correct: ok };
        if (item.chId) markChapterCovered(item.chId);
        if (ok) {
          clozeStreak++;
          clozeDoneCount++;
          playComboTone(clozeStreak);
          comboEffect(clozeStreak, '.cloze-blank.ok', ev.currentTarget);
          const prevBest = Number(state?.preferences?.clozeBestStreak?.value || 0);
          if (clozeStreak > prevBest && typeof change === 'function') {
            change('preferences', 'clozeBestStreak', { value: clozeStreak });
          }
          if (clozeDoneCount > 0 && clozeDoneCount % clozeDeck.length === 0) {
            addStardust(25);
            window.__QIMO_PET_SAY__?.('celebrate', `极速填词通关！连击 ×${clozeStreak}，专业术语全拿捏！`, 4600);
            if (typeof notice === 'function') notice(`🧩 极速填词通关一轮！当前连击 ×${clozeStreak}，奖励 +25 星尘！`);
          }
        } else {
          clozeStreak = 0;
          playTone('quiz_miss');
        }
        if (typeof render === 'function') render();
      });
      tiles.append(btn);
    });
    card.append(tiles);

    if (clozePicked) {
      const foot = node('div', '', 'row feynman-row-between');
      foot.append(
        node('span', clozePicked.correct ? `✨ 精准命中「${item.answer}」！连击 ×${clozeStreak}` : `正确答案应为「${item.answer}」，已标明完整原句`, 'muted'),
        button('下一题 →', () => {
          clozeIdx = (clozeIdx + 1) % clozeDeck.length;
          clozePicked = null;
          if (typeof render === 'function') render();
        }, { className: 'primary', id: 'cloze-next-btn' })
      );
      card.append(foot);
    }

    wrap.append(card);
    host.append(wrap);
  }

  /* ===== 3. Speed Match Combo Game (All-Chapter Scoped) ===== */
  let pgTab = 'tarot';
  let matchPairs = [], matchLeft = [], matchRight = [];
  let matchSelLeft = null, matchSelRight = null, matchMatched = new Set();
  let matchCombo = 0, matchMaxCombo = 0, matchStartAt = 0, matchElapsed = 0, matchTimerId = 0, matchWrongPair = null;

  function buildMatchDeck() {
    const raw = [];
    const seen = new Set();
    const cleanSnippet = (s, max = 56) => plain(readableSources(String(s || ''))).replace(/\s+/g, ' ').trim().slice(0, max);
    for (const c of getScopedCards()) {
      const term = cleanSnippet(c.title, 26);
      const def = cleanSnippet(c.plainLogic || c.reciteItems || c.hint || c.fullAnswer, 58);
      if (term.length >= 2 && def.length >= 6 && !seen.has(term) && term !== def) {
        seen.add(term); raw.push({ id: 'c-' + c.id, term, def, chId: resolveChapterId(c) });
      }
    }
    for (const ch of scopedChapters()) {
      for (const p of (ch.crash?.skeleton || [])) {
        const term = cleanSnippet(p.heading, 24);
        const def = cleanSnippet(p.core || p.oneLine, 56);
        if (term.length >= 2 && def.length >= 6 && !seen.has(term)) {
          seen.add(term); raw.push({ id: 'k-' + ch.id + '-' + raw.length, term, def, chId: ch.id });
        }
      }
    }
    if (raw.length < 6) {
      for (const c of (course?.cards || [])) {
        const term = cleanSnippet(c.title, 26);
        const def = cleanSnippet(c.plainLogic || c.reciteItems || c.hint || c.fullAnswer, 58);
        if (term.length >= 2 && def.length >= 6 && !seen.has(term) && term !== def) {
          seen.add(term); raw.push({ id: 'fb-' + c.id, term, def, chId: resolveChapterId(c) });
        }
      }
    }
    const shuffled = raw.sort(() => Math.random() - 0.5).slice(0, 6);
    matchPairs = shuffled;
    matchLeft = shuffled.map(p => ({ id: p.id, text: p.term })).sort(() => Math.random() - 0.5);
    matchRight = shuffled.map(p => ({ id: p.id, text: p.def })).sort(() => Math.random() - 0.5);
    matchSelLeft = null; matchSelRight = null; matchMatched = new Set();
    stopMatchClock();
    matchCombo = 0; matchMaxCombo = 0; matchElapsed = 0; matchWrongPair = null;
    matchPausedMs = 0;
  }

  let matchPausedMs = 0;
  function stopMatchClock() {
    if (!matchTimerId) return;
    matchPausedMs = Date.now() - matchStartAt;
    clearInterval(matchTimerId);
    matchTimerId = 0;
  }
  function resumeMatchClock() {
    if (matchTimerId || matchMatched.size >= matchPairs.length) return;
    matchStartAt = Date.now() - matchPausedMs;
    matchTimerId = setInterval(() => {
      if (pgTab !== 'match' || screen !== 'tarot' || matchMatched.size >= matchPairs.length) {
        stopMatchClock(); return;
      }
      matchElapsed = Math.floor((Date.now() - matchStartAt) / 1000);
      const el = document.getElementById('match-clock');
      if (el) el.textContent = matchElapsed + 's';
    }, 300);
  }

  function tryResolveMatch() {
    if (!matchSelLeft || !matchSelRight) return;
    if (matchSelLeft === matchSelRight) {
      const pairObj = matchPairs.find(p => p.id === matchSelLeft);
      if (pairObj?.chId) markChapterCovered(pairObj.chId);
      const hitSelector = `.match-card[data-match-side="right"][data-match-id="${CSS.escape(matchSelRight)}"]`;
      matchMatched.add(matchSelLeft);
      matchCombo++;
      matchMaxCombo = Math.max(matchMaxCombo, matchCombo);
      playComboTone(matchCombo);
      comboEffect(matchCombo, hitSelector, activeHub?.querySelector(hitSelector));
      matchSelLeft = null; matchSelRight = null;
      if (matchMatched.size >= matchPairs.length) {
        stopMatchClock();
        const sec = Math.max(1, Math.round((Date.now() - matchStartAt) / 1000));
        matchElapsed = sec;
        const prevBest = Number(state?.preferences?.matchBestSec?.value || 0);
        if (!prevBest || sec < prevBest) {
          if (typeof change === 'function') change('preferences', 'matchBestSec', { value: sec });
        }
        addStardust(20);
        if (typeof window.__QIMO_PARTICLE_PULSE__ === 'function') window.__QIMO_PARTICLE_PULSE__();
        if (typeof notice === 'function') notice(`🎉 全组配对通关！用时 ${sec} 秒，最高 ${matchMaxCombo} 连击，获得 +20 专注星尘！`);
      }
      if (typeof render === 'function') render();
    } else {
      const wl = matchSelLeft, wr = matchSelRight;
      matchWrongPair = { l: wl, r: wr };
      matchCombo = 0;
      playTone('quiz_miss');
      matchSelLeft = null; matchSelRight = null;
      if (typeof render === 'function') render();
      gameTimeout(() => { matchWrongPair = null; if (pgTab === 'match' && typeof render === 'function') render(); }, 360);
    }
  }

  function renderMatchTab(host) {
    if (!matchPairs.length) buildMatchDeck();
    resumeMatchClock();
    const wrap = node('section', '', 'match-arena' + (matchCombo >= 3 ? ' combo-fever' : ''));
    const best = Number(state?.preferences?.matchBestSec?.value || 0);
    const hud = node('div', '', 'match-hud');
    const metrics = node('div', '', 'match-metrics');
    for (const [lab, val, id] of [
      ['已配对', `${matchMatched.size} / ${matchPairs.length}`, ''],
      ['本轮用时', `${matchElapsed}s`, 'match-clock'],
      ['本课纪录', best ? `${best}s` : '待刷新', '']
    ]) {
      const m = node('div', '', 'match-metric');
      const strong = node('strong', val); if (id) strong.id = id;
      m.append(node('span', lab), strong);
      metrics.append(m);
    }
    if (matchCombo >= 1) {
      const badge = node('span', '', 'match-combo-badge' + (matchCombo >= 2 ? ' pop' : ''));
      badge.innerHTML = `<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2l2.4 7.2L22 12l-7.6 2.8L12 22l-2.4-7.2L2 12l7.6-2.8z"/></svg><span>COMBO ×${matchCombo}</span>`;
      metrics.append(badge);
    }
    hud.append(metrics, button('换一组新考点', () => { buildMatchDeck(); if (typeof render === 'function') render(); }, { className: 'primary', id: 'match-restart-btn' }));
    wrap.append(hud);

    if (!matchPairs.length) {
      wrap.append(node('p', '当前课程暂无闪卡或核心概念用于配对。', 'muted'));
      host.append(wrap); return;
    }

    const cols = node('div', '', 'match-columns');
    const colL = node('div', '', 'match-col'), colR = node('div', '', 'match-col');
    colL.append(node('div', '① 先点左侧核心概念 / 术语', 'match-col-head'));
    colR.append(node('div', '② 再点右侧对应的一句话解释', 'match-col-head'));

    for (const item of matchLeft) {
      const done = matchMatched.has(item.id);
      const cls = 'match-card' + (done ? ' matched' : '') + (matchSelLeft === item.id ? ' selected' : '') + (matchWrongPair?.l === item.id ? ' wrong' : '');
      const btn = button('', () => {
        if (done) return;
        matchSelLeft = matchSelLeft === item.id ? null : item.id;
        tryResolveMatch();
        if (matchSelLeft) if (typeof render === 'function') render();
      }, { className: cls, disabled: done });
      btn.append(node('span', item.text, 'match-card-txt'));
      if (done) btn.append(node('span', '✓ 已配对', 'match-done-pill'));
      btn.dataset.matchSide = 'left'; btn.dataset.matchId = item.id;
      colL.append(btn);
    }
    for (const item of matchRight) {
      const done = matchMatched.has(item.id);
      const cls = 'match-card' + (done ? ' matched' : '') + (matchSelRight === item.id ? ' selected' : '') + (matchWrongPair?.r === item.id ? ' wrong' : '');
      const btn = button('', () => {
        if (done) return;
        matchSelRight = matchSelRight === item.id ? null : item.id;
        tryResolveMatch();
        if (matchSelRight) if (typeof render === 'function') render();
      }, { className: cls, disabled: done });
      btn.append(node('span', item.text, 'match-card-txt'));
      if (done) btn.append(node('span', '✓ 已配对', 'match-done-pill'));
      btn.dataset.matchSide = 'right'; btn.dataset.matchId = item.id;
      colR.append(btn);
    }
    cols.append(colL, colR);
    wrap.append(cols);
    host.append(wrap);
  }

  /* ===== 4. Wax Seal Achievement Journal + 1080x1920 Poster Export ===== */
  const WAX_SEALS = [
    { id: 'seal_start', name: '首日启程印', desc: '翻开总册开始备考即可盖印', check: () => true },
    { id: 'seal_crash', name: '零基础破壁印', desc: '累计答对 3 道题或吃透 1 章', check: () => Object.values(state?.quizzes || {}).filter(r => r?.value === 'pass').length >= 3 || Object.values(state?.chapters || {}).some(c => c?.value === 'mastered') },
    { id: 'seal_zero_miss', name: '错题清零印', desc: '答对 ≥ 5 题且当前无遗留错题', check: () => { const qs = Object.values(state?.quizzes || {}); return qs.filter(r => r?.value === 'pass').length >= 5 && !qs.some(r => r?.value === 'miss'); } },
    { id: 'seal_cards', name: '闪卡连击印', desc: '累计点亮 6 张“已会”冲刺闪卡', check: () => Object.values(state?.cards || {}).filter(r => r?.value === 'known').length >= 6 },
    { id: 'seal_pomo', name: '番茄专注印', desc: '完成至少 1 轮番茄学习时钟', check: () => Object.keys(state?.preferences || {}).some(k => k.startsWith('focus-')) },
    { id: 'seal_tarot', name: '塔罗天选印', desc: '在学运塔罗抽取今日运势签', check: () => (state?.preferences?.tarotHistory?.value || []).length >= 1 },
    { id: 'seal_match', name: '极速配对王印', desc: '通关 1 轮概念配对或斩落 1 位 Boss', check: () => Number(state?.preferences?.matchBestSec?.value || 0) > 0 || getDefeatedBosses().length >= 1 },
    { id: 'seal_feynman', name: '费曼讲师印', desc: '完成 1 次费曼口述或填词连击 ≥ 3', check: () => Number(state?.preferences?.feynmanCount?.value || 0) >= 1 || Number(state?.preferences?.clozeBestStreak?.value || 0) >= 3 },
    { id: 'seal_master', name: '全册通关金印', desc: '已盖齐 5 枚及以上火漆印章', check: (claimed) => claimed.length >= 5 }
  ];
  let justStampedId = '';

  function getClaimedSeals() {
    const arr = state?.preferences?.claimedSeals?.value;
    return Array.isArray(arr) ? arr : [];
  }

  function exportWaxJournalPng() {
    const W = 1080, H = 1920, canvas = document.createElement('canvas');
    canvas.width = W; canvas.height = H;
    const ctx = canvas.getContext('2d'); if (!ctx) return;
    const art = studioArt();
    const claimed = getClaimedSeals();
    const pomos = Object.keys(state?.preferences || {}).filter(k => k.startsWith('focus-')).length;
    const mastered = studyChapters().filter(c => (state?.chapters?.[c.id]?.value === 'mastered')).length;
    const totalCh = Math.max(1, studyChapters().length);
    const quizPass = Object.values(state?.quizzes || {}).filter(r => r?.value === 'pass').length;

    const loadImg = (src) => new Promise(res => {
      if (!src) { res(null); return; }
      const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = src;
    });

    Promise.all(WAX_SEALS.map(s => loadImg(art[s.id]))).then(imgs => {
      const bg = ctx.createLinearGradient(0, 0, 0, H);
      bg.addColorStop(0, '#f7f1e6'); bg.addColorStop(0.5, '#f2e8d7'); bg.addColorStop(1, '#e9dcc6');
      ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
      ctx.strokeStyle = 'rgba(154,116,50,0.45)'; ctx.lineWidth = 4; ctx.strokeRect(42, 42, W - 84, H - 84);
      ctx.strokeStyle = 'rgba(154,116,50,0.22)'; ctx.lineWidth = 1.5; ctx.strokeRect(56, 56, W - 112, H - 112);

      ctx.textAlign = 'center';
      ctx.fillStyle = '#8b6227'; ctx.font = '700 24px system-ui,"PingFang SC",sans-serif';
      ctx.fillText('FINAL EXAM STUDIO · WAX SEAL CHRONICLE', W / 2, 128);
      ctx.fillStyle = '#1f1a14'; ctx.font = '700 54px "Songti SC","Noto Serif CJK SC",Georgia,serif';
      ctx.fillText(course?.course || '期末复习总册', W / 2, 206);
      ctx.fillStyle = '#5c4d3b'; ctx.font = '500 26px system-ui,"PingFang SC",sans-serif';
      ctx.fillText(`期末备考通关火漆手账  ·  已盖印 ${claimed.length} / ${WAX_SEALS.length} 枚`, W / 2, 260);

      const statY = 310, boxW = 220, gap = 24, startX = (W - (boxW * 4 + gap * 3)) / 2;
      const stats = [
        ['已吃透章节', `${mastered}/${totalCh}`],
        ['累计答对题', `${quizPass}题`],
        ['收获番茄', `${pomos}颗`],
        ['专注星尘', `${getStardust()}`]
      ];
      stats.forEach(([label, val], idx) => {
        const bx = startX + idx * (boxW + gap);
        ctx.fillStyle = 'rgba(255,252,246,0.85)'; ctx.fillRect(bx, statY, boxW, 114);
        ctx.strokeStyle = 'rgba(154,116,50,0.32)'; ctx.lineWidth = 1.5; ctx.strokeRect(bx, statY, boxW, 114);
        ctx.fillStyle = '#241c13'; ctx.font = '700 36px system-ui,"PingFang SC",sans-serif';
        ctx.fillText(val, bx + boxW / 2, statY + 56);
        ctx.fillStyle = '#75644f'; ctx.font = '500 21px system-ui,"PingFang SC",sans-serif';
        ctx.fillText(label, bx + boxW / 2, statY + 94);
      });

      const gridTop = 472, cellW = 300, cellH = 382, gx0 = (W - cellW * 3) / 2;
      WAX_SEALS.forEach((seal, idx) => {
        const r = Math.floor(idx / 3), c = idx % 3;
        const cx = gx0 + c * cellW + cellW / 2, cy = gridTop + r * cellH + 140;
        const isClaimed = claimed.includes(seal.id);
        ctx.save();
        if (!isClaimed) {
          ctx.globalAlpha = 0.22;
        } else {
          ctx.shadowColor = 'rgba(56,36,12,0.32)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 8;
        }
        if (imgs[idx]) ctx.drawImage(imgs[idx], cx - 104, cy - 104, 208, 208);
        ctx.restore();
        ctx.fillStyle = isClaimed ? '#241c13' : '#9c8c79';
        ctx.font = '700 26px "Songti SC","Noto Serif CJK SC",serif';
        ctx.fillText(seal.name, cx, cy + 148);
        ctx.fillStyle = isClaimed ? '#9a6822' : '#ab9b88';
        ctx.font = '500 20px system-ui,"PingFang SC",sans-serif';
        ctx.fillText(isClaimed ? '✦ 已盖印珍藏' : '待解锁', cx, cy + 184);
      });

      ctx.fillStyle = '#8b6227'; ctx.font = 'italic 26px "Songti SC","Noto Serif CJK SC",Georgia,serif';
      ctx.fillText('「 每一枚火漆印记，都是考场落笔时的底气。」', W / 2, H - 196);
      ctx.strokeStyle = 'rgba(154,116,50,0.30)'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(100, H - 148); ctx.lineTo(W - 100, H - 148); ctx.stroke();
      ctx.fillStyle = '#5c4d3b'; ctx.font = '500 24px system-ui,"PingFang SC",sans-serif';
      ctx.fillText(`生成于 ${new Date().toLocaleDateString('zh-CN')} · 期末复习官离线手账`, W / 2, H - 96);

      const a = document.createElement('a');
      a.download = `${course?.course || '期末复习'}-火漆手账战报.png`;
      a.href = canvas.toDataURL('image/png');
      a.click();
      if (typeof notice === 'function') notice('已导出 1080×1920 高清「期末备考火漆手账」长图 PNG！');
    });
  }

  function renderWaxTab(host) {
    const art = studioArt();
    const claimed = getClaimedSeals();
    const head = node('div', '', 'wax-journal-head');
    const left = node('div');
    left.append(
      node('h2', `📮 我的复习火漆手账（已盖印 ${claimed.length} / ${WAX_SEALS.length} 枚）`),
      node('p', '每达成一项备考里程碑即可亲手压下一枚复古火漆章，全部随本册 HTML 自动保存。', 'muted')
    );
    head.append(left, button('导出 1080×1920 手账长图 PNG', exportWaxJournalPng, { className: 'primary', id: 'wax-export-png' }));
    host.append(head);

    const grid = node('div', '', 'wax-grid');
    for (const seal of WAX_SEALS) {
      const isClaimed = claimed.includes(seal.id);
      const canClaim = !isClaimed && seal.check(claimed);
      const card = node('article', '', 'wax-card' + (isClaimed ? ' stamped' : canClaim ? ' ready' : '') + (justStampedId === seal.id ? ' just-stamped' : ''));
      const stage = node('div', '', 'wax-seal-stage');
      if (art[seal.id]) {
        const im = document.createElement('img'); im.src = art[seal.id]; im.alt = seal.name;
        stage.append(im);
      }
      card.append(stage, node('h3', seal.name), node('p', seal.desc));
      if (isClaimed) {
        card.append(node('span', '✦ 已盖印珍藏', 'wax-status-pill'));
      } else if (canClaim) {
        const btn = button('啪！亲手盖章 (+15 星尘)', (ev) => {
          const next = [...new Set([...claimed, seal.id])];
          if (typeof change === 'function') change('preferences', 'claimedSeals', { value: next });
          addStardust(15);
          justStampedId = seal.id;
          playWaxThump();
          if (gameFx) {
            afterDraw = (fx, stage) => {
              const seal = stage.querySelector('.just-stamped .wax-seal-stage');
              fx.burst(seal, { count:30, colors:['#ffd583','#ff627e','#fff6d5'], stars:true, ringRadius:86 });
              fx.popup(seal, '+15 星尘', 'crit');
              fx.shake();
            };
          } else window.__QIMO_VFX__?.playWaxBurst?.(ev.currentTarget.closest('.wax-card'));
          if (typeof window.__QIMO_PARTICLE_PULSE__ === 'function') window.__QIMO_PARTICLE_PULSE__();
          if (typeof render === 'function') render();
          if (typeof notice === 'function') notice(`啪！成功盖下「${seal.name}」火漆章！`);
          gameTimeout(() => { justStampedId = ''; }, 900);
        }, { className: 'primary' });
        btn.dataset.waxStamp = seal.id;
        card.append(btn);
      } else {
        card.append(node('span', '待达成解锁', 'wax-status-pill'));
      }
      grid.append(card);
    }
    host.append(grid);
  }

  /* ===== 5. Vintage Brass Emergency Gacha Machine (All-Chapter Scoped) ===== */
  let currentCapsule = null, gachaCranking = false;

  function drawGachaCapsule() {
    const candidates = [];
    const allowedCh = new Set(scopedChapters().map(c => c.id));
    for (const s of (course?.one_sentence_list || [])) {
      const cid = resolveChapterId(s);
      if (pgScope === 'all' || !cid || allowedCh.has(cid)) {
        candidates.push({ tag: '🔥 高频必背一句口诀', title: s.topic || '考前必背', body: s.sentence || '', chId: cid });
      }
    }
    const quizzes = getScopedQuizzes();
    for (const q of quizzes) {
      if (q.picture && course?.pictures?.[q.picture.id]?.src) {
        candidates.push({
          tag: '🖼️ 原图识图快闪',
          title: plain(readableSources(q.q || '识图考点')),
          body: plain(readableSources(q.a || q.analysis || '')),
          imgSrc: course.pictures[q.picture.id].src,
          chId: q._chId || ''
        });
      }
    }
    const missedIds = new Set(Object.entries(state?.quizzes || {}).filter(([, r]) => r?.value === 'miss').map(([k]) => k));
    for (const q of quizzes.filter(x => missedIds.has(x.id))) {
      candidates.push({
        tag: '💣 错题排雷急诊',
        title: plain(readableSources(q.q || '')),
        body: plain(readableSources(q.a || q.analysis || '')),
        chId: q._chId || ''
      });
    }
    for (const c of getScopedCards()) {
      candidates.push({
        tag: '⚡ 30 秒核心闪卡快背',
        title: plain(readableSources(c.title || '核心考点')),
        body: plain(readableSources([c.plainLogic, c.reciteItems, c.hint].filter(Boolean).join('\n'))),
        chId: resolveChapterId(c)
      });
    }
    const picked = candidates.length
      ? candidates[Math.floor(Math.random() * candidates.length)]
      : { tag: '✨ 考前定心丸', title: '深呼吸，先拿稳基础分', body: '回到「速成学习」花 3 分钟扫一遍每章一句话直觉。', chId: '' };

    gachaCranking = true;
    const prevCount = Number(state?.preferences?.gachaCount?.value || 0);
    if (typeof change === 'function') change('preferences', 'gachaCount', { value: prevCount + 1 });
    if (typeof render === 'function') render();
    const generation = gameGeneration;
    const finishGacha = () => {
      if (generation !== gameGeneration || !gachaCranking) return;
      gachaCranking = false;
      currentCapsule = { ...picked, revealed: false };
      afterDraw = (fx, stage) => {
        const card = stage.querySelector('.gacha-capsule-stage');
        fx.burst(card, { count:34, stars:true, colors:['#ffcf60','#fff6dd','#99f6ef'], ringRadius:110 });
        fx.popup(card, '抽取成功', 'crit');
        fx.shake();
      };
      if (picked.chId) markChapterCovered(picked.chId);
      if (typeof window.__QIMO_PARTICLE_PULSE__ === 'function') window.__QIMO_PARTICLE_PULSE__();
      if (typeof render === 'function') render();
    };
    if (typeof window.__QIMO_VFX__?.playGachaCrack === 'function') {
      window.__QIMO_VFX__.playGachaCrack(finishGacha);
    } else {
      playGachaCrank();
      gameTimeout(finishGacha, 480);
    }
  }

  function renderGachaTab(host) {
    const art = studioArt();
    const grid = node('div', '', 'gacha-layout');
    const left = node('section', '', 'gacha-machine-card' + (gachaCranking ? ' cranking' : ''));
    const frame = node('div', '', 'gacha-art-frame');
    if (art.gacha_machine) {
      const im = document.createElement('img'); im.src = art.gacha_machine; im.alt = '复古黄铜玻璃急救扭蛋机';
      frame.append(im);
    }
    const cnt = Number(state?.preferences?.gachaCount?.value || 0);
    left.append(
      frame,
      button(gachaCranking ? '咔哒咔哒…出蛋中！' : '🎰 拧动摇杆 · 扭一颗急救蛋', drawGachaCapsule, { className: 'gacha-crank-btn', id: 'gacha-crank-btn', disabled: gachaCranking }),
      node('span', `已扭出 ${cnt} 颗急救彩蛋 · 专治考前焦虑`, 'gacha-sub-note')
    );

    const right = node('section', '', 'gacha-capsule-stage');
    const main = node('div', '', 'gacha-capsule-main');
    if (!currentCapsule) {
      main.append(
        node('span', '考前 5 分钟急救', 'gacha-pill-tag'),
        node('h2', '进考场前不知道翻哪页？直接扭一颗！'),
        node('p', '黄铜扭蛋机会按上方所选章节范围，从「必背口诀 / 原图识图 / 你的错题 / 高频闪卡」中随机掉出一颗彩蛋，30 秒背完一颗立刻心里有底。', 'muted')
      );
    } else {
      main.append(
        node('span', currentCapsule.tag, 'gacha-pill-tag'),
        node('h2', currentCapsule.title)
      );
      if (currentCapsule.imgSrc) {
        const im = document.createElement('img'); im.className = 'gacha-capsule-img'; im.src = currentCapsule.imgSrc; im.alt = '识图原图';
        main.append(im);
      }
      const body = node('div', '', 'gacha-capsule-body');
      if (!currentCapsule.revealed) {
        body.append(
          node('p', '先在脑中默念 5 秒答案，再点下方拆开彩蛋核对！', 'muted'),
          row(button('拆开看答案', () => { currentCapsule.revealed = true; if (typeof render === 'function') render(); }, { className: 'primary' }))
        );
      } else {
        body.append(node('div', currentCapsule.body || '已掌握该要点！'));
        body.append(row(
          button('✨ 记牢了 (+5 星尘，再扭一颗)', () => { addStardust(5); drawGachaCapsule(); }, { className: 'primary' })
        ));
      }
      main.append(body);
    }
    const poolFoot = node('div', '', 'gacha-pool-foot');
    poolFoot.append(
      node('span', '奖池：高频口诀 · 课堂识图原图 · 本人错题 · 冲刺闪卡'),
      node('strong', `每拆熟 1 颗 +5 星尘 · 累计 ${cnt} 颗`)
    );
    right.append(main, poolFoot);
    grid.append(left, right);
    host.append(grid);
  }

  /* ===== Creative Workshop Hub: six built-ins and registered games ===== */
  const gameTimers = new Set();
  let activeGame = null, activeHub = null, gameGeneration = 0;
  function gameTimeout(callback, delay) {
    const id = setTimeout(() => {
      gameTimers.delete(id);
      callback();
    }, delay);
    gameTimers.add(id);
  }

  // render() replaces the entire hub after an answer. Play each hit once on the new stage.
  let gameFx = null, afterDraw = null;
  function comboEffect(combo, selector, previousTarget) {
    if (!gameFx) {
      window.__QIMO_VFX__?.playComboBurst?.(combo, previousTarget);
      return;
    }
    afterDraw = (fx, stage) => {
      const target = stage.querySelector(selector);
      const fever = combo >= 3;
      fx.burst(target, { count:fever ? 28 : 12, stars:true, ringRadius:fever ? 72 : 38 });
      fx.popup(target, `连击 ×${combo}`, fever ? 'crit' : 'chip');
      if (fever) fx.shake();
    };
  }

  function mountGameFx(body) {
    const play = afterDraw;
    afterDraw = null;
    const stage = body.querySelector('.tarot-stage-card,.boss-stage-card,.cloze-arena,.match-arena,.wax-grid,.gacha-layout');
    if (!stage || document.documentElement.dataset.motion3d === 'off' ||
        window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) return;
    gameFx = window.__QIMO_GAME_FX__?.attach(stage);
    if (!gameFx) return;
    if (pgTab === 'tarot' || pgTab === 'gacha') {
      stage.querySelectorAll('.tarot-deck-slot,.tarot-flip-wrap,.gacha-capsule-stage').forEach(card => {
        card.classList.add('qfx-tilt-card');
      });
      window.__QIMO_GAME_FX__?.bindTilt(stage);
    }
    if (pgTab === 'tarot') {
      // The tarot renderer commits the draw after its cinematic; watch the original click in capture.
      stage.addEventListener('click', event => {
        if (!event.target.closest('.tarot-deck-slot,#tarot-redraw-btn')) return;
        afterDraw = (fx, nextStage) => {
          const card = nextStage.querySelector('.tarot-flip-wrap');
          if (card) fx.burst(card, { colors:['#ffe5a6','#abbeff','#ffffff'], count:28, stars:true, ringRadius:96 });
        };
      }, true);
    }
    play?.(gameFx, stage);
  }

  // Ordinary answer renders replace the hub. Only tear down if no new hub took its place.
  const hubObserver = new MutationObserver(records => {
    if (!activeHub) return;
    if (!activeHub.isConnected) unmountGame();
    else if (records.some(record => record.attributeName === 'data-pet')) syncHallPet(activeHub);
  });
  function unmountGame() {
    if (!activeHub) return;
    hubObserver.disconnect();
    gameFx?.destroy();
    gameFx = afterDraw = null;
    activeHub = null;
    refreshCockpit = null;
    gameGeneration++;
    for (const id of gameTimers) clearTimeout(id);
    gameTimers.clear();
    stopMatchClock();
    matchWrongPair = null;
    bossHurtFlag = false;
    bossBufHp = bossHp;
    bossFloatDmg = null;
    justStampedId = '';
    if (gachaCranking) {
      gachaCranking = false;
      window.__QIMO_VFX__?.close?.();
    }
    activeGame?.unmount?.();
    activeGame = null;
  }
  function switchGame(key) {
    if (key === pgTab) return;
    unmountGame();
    pgTab = key;
  }

  function stageHeader() {
    const head = node('header', '', 'pg-stage-head');
    const hud = node('div', '', 'pg-stage-hud');
    const [title, rule, score] = {
      tarot: ['学运塔罗', '抽牌后做一次抽查', `累计 ${state.preferences?.tarotHistory?.value?.length || 0} 天`],
      boss: ['考官攻防', currentBoss().tier, `连击 ×${bossCombo}`],
      cloze: ['极速填词', `答对 ${clozeDoneCount} 题`, `连击 ×${clozeStreak}`],
      match: ['概念配对', `配对 ${matchMatched.size}/${matchPairs.length}`, `连击 ×${matchCombo}`],
      wax: ['火漆手账', '达成目标后盖章', `印章 ${getClaimedSeals().length}/${WAX_SEALS.length}`],
      gacha: ['急救扭蛋', '先回忆，再拆封', `已抽 ${state.preferences?.gachaCount?.value || 0} 颗`]
    }[pgTab];
    hud.append(node('span', rule), node('span', score, 'pg-score'));
    head.append(node('h2', title), hud);
    return head;
  }

  const origTarotPanel = window.__QIMO_TAROT_PANEL__;
  window.__QIMO_PLAYGROUND_OPEN_TAB__ = function(tabKey) {
    switchGame(tabKey);
    if (typeof selectPage === 'function') selectPage('tarot');
    else if (typeof render === 'function') render();
  };

  window.__QIMO_TAROT_PANEL__ = function playgroundHubPanel(root) {
    gameFx?.destroy();
    gameFx = null;
    const hub = node('div', '', 'pg-hub');

    // All-Chapter Coverage Cockpit
    const chs = studyChapters();

    const cockpit = node('section', '', 'pg-cockpit');
    const cTop = node('div', '', 'pg-cockpit-top');
    const cLeft = node('div', '', 'pg-cockpit-left');
    addHallImage(cockpit, GAME_ART.workshop_hall_bg, 'pg-hall-art');
    cLeft.append(node('h2', '星穹奇境 · 动漫桌游大厅', 'pg-cockpit-title'));

    const sel = document.createElement('select');
    sel.id = 'pg-scope-select'; sel.className = 'pg-scope-select';
    sel.setAttribute('aria-label', '选择创意工坊覆盖章节范围');
    const optAll = document.createElement('option'); optAll.value = 'all'; optAll.textContent = `全书智能轮巡（全部 ${chs.length} 章）`;
    const optHigh = document.createElement('option'); optHigh.value = 'high';
    optHigh.textContent = chs.some(ch => ch.high) ? '仅高频必考章节' : '暂无高频标记 · 全书轮巡';
    sel.append(optAll, optHigh);
    chs.forEach((ch, idx) => {
      const o = document.createElement('option');
      o.value = ch.id;
      o.textContent = `CH${String(idx + 1).padStart(2, '0')} · ${ch.title.slice(0, 18)}`;
      sel.append(o);
    });
    sel.value = pgScope;
    sel.addEventListener('change', () => {
      pgScope = sel.value;
      onScopeChanged();
      if (typeof render === 'function') render();
    });
    cLeft.append(sel);

    const cRight = node('div', '', 'pg-cockpit-right');
    const coverage = node('span', '', 'pg-cov-pill');
    const dust = node('span', '', 'pg-stardust-pill');
    const medals = node('span', '', 'pg-medals');
    addHallImage(medals, GAME_ART.badge_shield);
    const medalCount = node('span');
    medals.append(medalCount);
    cRight.append(dust, medals);
    cTop.append(cLeft, cRight, node('div', '', 'pg-hall-companion'));
    const progress = node('div', '', 'pg-coverage');

    const strip = node('div', '', 'pg-ch-strip');
    strip.setAttribute('aria-label', '各章节考点覆盖进度');
    chs.forEach(ch => {
      const isAct = pgScope === ch.id;
      const chip = button('', () => {
        pgScope = (pgScope === ch.id) ? 'all' : ch.id;
        onScopeChanged();
        if (typeof render === 'function') render();
      }, { className: 'pg-ch-chip' + (isAct ? ' active' : '') });
      chip.dataset.pgChapter = ch.id;
      strip.append(chip);
    });
    // Games update their own boards without a full portal render.
    refreshCockpit = () => {
      const covered = new Set(getCoveredChapters());
      let count = 0;
      chs.forEach((ch, idx) => {
        const chip = strip.children[idx], isCov = covered.has(ch.id);
        if (isCov) count++;
        chip.classList.toggle('covered', isCov);
        chip.textContent = `CH${String(idx + 1).padStart(2, '0')}${isCov ? ' ✓' : ''}`;
        chip.title = `${ch.title}${isCov ? '（已覆盖）' : '（点击进入本章专项）'}`;
      });
      coverage.textContent = `已覆盖 ${count}/${chs.length} 章`;
      coverage.title = `章节覆盖率 ${Math.round(count * 100 / (chs.length || 1))}%`;
      dust.textContent = `✦ 星尘 ${getStardust()}`;
      const wins = BOSS_ROSTER.filter(b => getDefeatedBosses().includes(b.id));
      medalCount.textContent = `通关勋章 ${wins.length}/${BOSS_ROSTER.length}`;
      medals.title = wins.length ? wins.map(b => b.short).join(' · ') : '击败考场领主领取勋章';
    };
    refreshCockpit();
    progress.append(coverage, strip);
    cockpit.append(cTop, progress);

    const tabs = node('div', '', 'pg-tabs');
    tabs.setAttribute('role', 'tablist');
    const extraGames = Array.isArray(window.__QIMO_EXTRA_GAMES__) ? window.__QIMO_EXTRA_GAMES__ : [];
    tabs.setAttribute('aria-label', '工坊玩法');
    const boardKeys = ['balatro', 'cardduel', 'towerdef'];
    const board = [], arcade = [];
    for (const {key, label} of extraGames) {
      (boardKeys.includes(key) ? board : arcade).push([key, label.replace(/^\S+\s+/, '')]);
    }
    const groups = [
      ['修习', GAME_ART.badge_compass, [['tarot', '学运塔罗'], ['boss', 'Boss 攻防'], ['cloze', '极速填词'], ['match', '概念配对']]],
      ['桌游', GAME_ART.badge_flame, board],
      ['挑战', GAME_ART.badge_bolt, arcade],
      ['典藏', GAME_ART.badge_shield, [['wax', '火漆手账'], ['gacha', '急救扭蛋']]]
    ];
    function appendTab(key, label) {
      const tb = button(label, () => {
        if (key === pgTab) return;
        switchGame(key);
        playTone('ui_click');
        const nEl = by('notice'); if (nEl) nEl.hidden = true;
        if (typeof window.__QIMO_PARTICLE_PULSE__ === 'function') window.__QIMO_PARTICLE_PULSE__();
        if (typeof render === 'function') render();
      }, { className: 'pg-tab', id: 'pg-tab-' + key });
      tb.setAttribute('role', 'tab');
      tb.setAttribute('aria-selected', String(pgTab === key));
      tb.setAttribute('aria-controls', 'pg-tab-body');
      tabs.append(tb);
    }
    for (const [group, badge, entries] of groups) {
      if (!entries.length) continue;
      const mark = node('span', '', 'pg-tab-group');
      mark.setAttribute('aria-hidden', 'true');
      addHallImage(mark, badge);
      mark.append(group);
      tabs.append(mark);
      for (const [key, label] of entries) appendTab(key, label);
    }

    const body = node('div', '', 'pg-tab-body');
    body.id = 'pg-tab-body';
    body.setAttribute('role', 'tabpanel');
    body.setAttribute('aria-labelledby', 'pg-tab-' + pgTab);
    hub.append(cockpit, tabs, body);
    root.append(hub);
    syncHallPet(hub);
    for (const selected of [tabs.querySelector('[aria-selected="true"]'), strip.querySelector('.active')]) {
      if (!selected) continue;
      const rail = selected.parentElement;
      const item = selected.getBoundingClientRect(), bounds = rail.getBoundingClientRect();
      rail.scrollLeft = item.left - bounds.left + (item.width - bounds.width) / 2;
    }
    const extraMatch = extraGames.find(g => g.key === pgTab);
    activeHub = hub;
    activeGame = extraMatch;
    hubObserver.observe(root, { childList: true });
    hubObserver.observe(document.documentElement, { attributes:true, attributeFilter:['data-pet'] });
    if (extraMatch && typeof extraMatch.render === 'function') {
      extraMatch.render(body);
    } else if (pgTab === 'tarot' && typeof origTarotPanel === 'function') {
      origTarotPanel(body);
    } else if (pgTab === 'boss') {
      renderBossTab(body);
    } else if (pgTab === 'cloze') {
      renderClozeTab(body);
    } else if (pgTab === 'match') {
      renderMatchTab(body);
    } else if (pgTab === 'wax') {
      renderWaxTab(body);
    } else if (pgTab === 'gacha') {
      renderGachaTab(body);
    }
    if (!extraMatch && body.childElementCount) {
      body.classList.add('pg-game-hero');
      body.prepend(stageHeader());
      mountGameFx(body);
    }
  };

  /* ===== 6. Feynman Speak-to-Tomato Modal ===== */
  let feyRecording = false, feyRecorder = null, feyChunks = [], feyStream = null;
  let feyTimerInt = 0, feyStartMs = 0, feyWaveRaf = 0, feyAnalyser = null, feyAudioUrl = '';

  function stopFeynmanMedia() {
    feyRecording = false;
    clearInterval(feyTimerInt);
    cancelAnimationFrame(feyWaveRaf);
    if (feyRecorder && feyRecorder.state !== 'inactive') {
      try { feyRecorder.stop(); } catch {}
    }
    if (feyStream) {
      feyStream.getTracks().forEach(t => t.stop());
      feyStream = null;
    }
    feyAnalyser = null;
    const btn = by('feynman-rec-btn');
    if (btn) btn.textContent = '重新开始口述';
  }

  function drawFeynmanWave() {
    const cvs = by('feynman-wave'); if (!cvs) return;
    const ctx = cvs.getContext('2d'); if (!ctx) return;
    const W = cvs.width, H = cvs.height;
    ctx.clearRect(0, 0, W, H);
    const bars = 36, bw = (W - 24) / bars;
    let data = null;
    if (feyAnalyser) {
      data = new Uint8Array(feyAnalyser.frequencyBinCount);
      feyAnalyser.getByteFrequencyData(data);
    }
    const t = Date.now() / 160;
    for (let i = 0; i < bars; i++) {
      const idleH = 0.14 + 0.14 * Math.abs(Math.sin(i * 0.72));
      const amp = feyRecording
        ? (data ? (data[i * 2] || 20) / 255 : (0.28 + 0.52 * Math.abs(Math.sin(t + i * 0.45))))
        : idleH;
      const bh = Math.max(5, amp * (H - 12));
      ctx.fillStyle = feyRecording ? '#d94e3b' : 'rgba(148,163,184,0.42)';
      ctx.fillRect(12 + i * bw + 2, (H - bh) / 2, Math.max(3, bw - 5), bh);
    }
    if (feyRecording) feyWaveRaf = requestAnimationFrame(drawFeynmanWave);
  }

  window.__QIMO_OPEN_FEYNMAN__ = function openFeynmanModal(topic, points, refText) {
    const dlg = by('feynman-dialog'); if (!dlg) return;
    stopFeynmanMedia();
    const art = studioArt();
    const img = by('feynman-mascot-img');
    if (img) {
      const src = art.pomo_feynman || (window.__QIMO_THEME_BUNDLE__?.pomodoroArt?.idle) || '';
      if (src) img.src = src;
    }
    by('feynman-topic').textContent = plain(readableSources(topic || '核心考点口述'));
    by('feynman-timer').textContent = '00:00';
    by('feynman-rec-btn').textContent = '开始口述录音';
    by('feynman-audio').hidden = true;
    by('feynman-ref-text').textContent = plain(readableSources(refText || '请对照教材与笔记核心采分点复述。'));
    by('feynman-ref-text').hidden = true;
    by('feynman-reveal-ref').textContent = '显示参考原文';

    const ptsHost = by('feynman-points');
    ptsHost.replaceChildren();
    const list = (Array.isArray(points) && points.length
      ? points
      : String(refText || '').split(/[。\n；;]+/).map(s => s.trim()).filter(s => s.length >= 6 && !/^(?:翻看答案|已会|没熟|上一张|下一张|标星)/.test(s))
    ).slice(0, 5);
    if (!list.length) list.push('用大白话准确说出核心概念的定义与边界', '讲清楚因果逻辑或形成机理', '点出考场最容易混淆的 1 处易错点');
    const updateCount = () => {
      const cbs = [...ptsHost.querySelectorAll('input[type=checkbox]')];
      const checked = cbs.filter(c => c.checked).length;
      const el = by('feynman-progress-count');
      if (el) el.textContent = `已自评 ${checked} / ${cbs.length} 项`;
    };
    for (const pt of list) {
      const lab = node('label', '', 'feynman-point-row');
      const cb = document.createElement('input'); cb.type = 'checkbox';
      cb.addEventListener('change', updateCount);
      lab.append(cb, node('span', plain(readableSources(pt)).slice(0, 72)));
      ptsHost.append(lab);
    }
    updateCount();
    drawFeynmanWave();
    if (!dlg.open) dlg.showModal();
  };

  function initFeynmanAndScratchpad() {
    const dlg = by('feynman-dialog');
    if (dlg) {
      dlg.querySelector('[data-close]').addEventListener('click', () => { stopFeynmanMedia(); dlg.close(); });
      by('feynman-reveal-ref').addEventListener('click', () => {
        const ref = by('feynman-ref-text');
        ref.hidden = !ref.hidden;
        by('feynman-reveal-ref').textContent = ref.hidden ? '显示参考原文' : '收起参考原文';
      });
      by('feynman-rec-btn').addEventListener('click', async () => {
        if (feyRecording) { stopFeynmanMedia(); return; }
        feyRecording = true; feyStartMs = Date.now(); feyChunks = [];
        by('feynman-rec-btn').textContent = '停止口述';
        by('feynman-audio').hidden = true;
        feyTimerInt = setInterval(() => {
          const s = Math.floor((Date.now() - feyStartMs) / 1000);
          by('feynman-timer').textContent = String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
        }, 250);
        try {
          if (navigator.mediaDevices?.getUserMedia && typeof MediaRecorder !== 'undefined') {
            feyStream = await navigator.mediaDevices.getUserMedia({ audio: true });
            const actx = window.__QIMO_AUDIO__?.unlock?.();
            if (actx) {
              const srcNode = actx.createMediaStreamSource(feyStream);
              feyAnalyser = actx.createAnalyser(); feyAnalyser.fftSize = 128;
              srcNode.connect(feyAnalyser);
            }
            feyRecorder = new MediaRecorder(feyStream);
            feyRecorder.ondataavailable = e => { if (e.data.size) feyChunks.push(e.data); };
            feyRecorder.onstop = () => {
              if (!feyChunks.length) return;
              if (feyAudioUrl) URL.revokeObjectURL(feyAudioUrl);
              feyAudioUrl = URL.createObjectURL(new Blob(feyChunks, { type: 'audio/webm' }));
              const aud = by('feynman-audio'); aud.src = feyAudioUrl; aud.hidden = false;
            };
            feyRecorder.start();
            by('feynman-rec-status').textContent = '🎙️ 正在本地离线录音，讲完点「停止口述」即可回放自检！';
          } else {
            throw new Error('no-mic');
          }
        } catch {
          by('feynman-rec-status').textContent = '⏱️ 未开启麦克风，已自动切换为「静默口述计时模式」，放心开口讲即可！';
        }
        drawFeynmanWave();
      });
      by('feynman-complete-btn').addEventListener('click', () => {
        stopFeynmanMedia();
        const prev = Number(state?.preferences?.feynmanCount?.value || 0);
        if (typeof change === 'function') change('preferences', 'feynmanCount', { value: prev + 1 });
        addStardust(15);
        playComboTone(4);
        dlg.close();
        if (typeof notice === 'function') notice(`🎤 费曼口述打卡完成（累计 ${prev + 1} 次）！已奖励 +15 专注星尘`);
      });
    }

    /* ===== 7. Floating Frosted Scratchpad ===== */
    const spOverlay = by('scratchpad-overlay'), spCanvas = by('scratchpad-canvas');
    const spBtn = by('scratchpad-open');
    if (spOverlay && spCanvas && spBtn) {
      const ctx = spCanvas.getContext('2d');
      let drawing = false, spColor = '#18202c', spMode = 'pen', strokes = [], currentStroke = null;

      function resizeSp() {
        const rect = spCanvas.getBoundingClientRect();
        if (!rect.width || !rect.height) return;
        const dpr = Math.min(2, window.devicePixelRatio || 1);
        spCanvas.width = Math.round(rect.width * dpr);
        spCanvas.height = Math.round(rect.height * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        redrawSp();
      }
      function redrawSp() {
        const rect = spCanvas.getBoundingClientRect();
        ctx.clearRect(0, 0, rect.width, rect.height);
        for (const s of strokes) {
          if (s.pts.length < 2) continue;
          ctx.save();
          ctx.lineCap = 'round'; ctx.lineJoin = 'round';
          if (s.mode === 'eraser') {
            ctx.globalCompositeOperation = 'destination-out';
            ctx.lineWidth = 22;
          } else {
            ctx.globalCompositeOperation = 'source-over';
            ctx.strokeStyle = s.color;
            ctx.lineWidth = 2.8;
          }
          ctx.beginPath();
          ctx.moveTo(s.pts[0][0], s.pts[0][1]);
          for (let i = 1; i < s.pts.length; i++) ctx.lineTo(s.pts[i][0], s.pts[i][1]);
          ctx.stroke();
          ctx.restore();
        }
      }
      function pos(e) {
        const r = spCanvas.getBoundingClientRect();
        return [e.clientX - r.left, e.clientY - r.top];
      }
      spCanvas.addEventListener('pointerdown', e => {
        drawing = true; spCanvas.setPointerCapture(e.pointerId);
        currentStroke = { mode: spMode, color: spColor, pts: [pos(e)] };
        strokes.push(currentStroke);
      });
      spCanvas.addEventListener('pointermove', e => {
        if (!drawing || !currentStroke) return;
        currentStroke.pts.push(pos(e));
        redrawSp();
      });
      const endDraw = () => { drawing = false; currentStroke = null; };
      spCanvas.addEventListener('pointerup', endDraw);
      spCanvas.addEventListener('pointercancel', endDraw);

      spBtn.addEventListener('click', () => {
        spOverlay.hidden = false;
        requestAnimationFrame(resizeSp);
      });
      const peekBtn = by('sp-peek');
      if (peekBtn) {
        peekBtn.addEventListener('click', () => {
          const heavy = spOverlay.classList.toggle('frosted-heavy');
          peekBtn.textContent = heavy ? '磨砂专注' : '透视题面';
          peekBtn.setAttribute('aria-pressed', String(!heavy));
        });
      }
      by('sp-close').addEventListener('click', () => { spOverlay.hidden = true; });
      by('sp-pen').addEventListener('click', () => { spMode = 'pen'; by('sp-pen').setAttribute('aria-pressed', 'true'); by('sp-eraser').setAttribute('aria-pressed', 'false'); });
      by('sp-eraser').addEventListener('click', () => { spMode = 'eraser'; by('sp-pen').setAttribute('aria-pressed', 'false'); by('sp-eraser').setAttribute('aria-pressed', 'true'); });
      by('sp-undo').addEventListener('click', () => { strokes.pop(); redrawSp(); });
      by('sp-clear').addEventListener('click', () => { strokes = []; redrawSp(); });
      by('sp-export').addEventListener('click', () => {
        const a = document.createElement('a');
        a.download = `${course?.course || '复习'}-演草纸-${Date.now()}.png`;
        a.href = spCanvas.toDataURL('image/png');
        a.click();
        if (typeof notice === 'function') notice('已保存当前演草纸手写笔记 PNG！');
      });
      for (const cb of spOverlay.querySelectorAll('.sp-color')) {
        cb.addEventListener('click', () => {
          spColor = cb.dataset.spColor; spMode = 'pen';
          by('sp-pen').setAttribute('aria-pressed', 'true'); by('sp-eraser').setAttribute('aria-pressed', 'false');
          for (const x of spOverlay.querySelectorAll('.sp-color')) x.setAttribute('aria-pressed', String(x === cb));
        });
      }
      window.addEventListener('resize', () => { if (!spOverlay.hidden) resizeSp(); });
    }
  }

  /* ===== Auto-inject "🎤 讲给小番茄听" using CLEAN course data ===== */
  function extractCleanCardData(domCard) {
    const titleEl = domCard.querySelector('h2,h3');
    const rawTitle = plain(titleEl?.textContent || '').replace(/^问[:：]\s*/, '').trim();
    const cards = Array.isArray(course?.cards) ? course.cards : [];
    const matched = cards.find(c => {
      const ct = plain(readableSources(c.title || '')).trim();
      return ct && rawTitle && (ct === rawTitle || rawTitle.includes(ct) || ct.includes(rawTitle));
    }) || cards[typeof cardIndex === 'number' ? cardIndex : 0] || null;
    if (matched) {
      const refParts = [matched.plainLogic, matched.reciteItems, matched.fullAnswer, matched.hint].filter(Boolean);
      const refText = refParts.join('\n');
      const pts = String(matched.reciteItems || matched.plainLogic || matched.fullAnswer || '')
        .split(/[。\n；;•·]+/)
        .map(s => plain(readableSources(s)).replace(/^\d+[.、)\s]+/, '').trim())
        .filter(s => s.length >= 6)
        .slice(0, 4);
      return { title: matched.title || rawTitle || '当前冲刺闪卡', pts, refText };
    }
    return { title: rawTitle || '当前冲刺闪卡', pts: [], refText: '请结合核心定义、关键机理与易错点口述一遍。' };
  }

  function extractCleanQuizData(qc) {
    const qid = (qc.id || '').replace(/^question-/, '');
    const q = (typeof allQuizzes !== 'undefined' ? allQuizzes : []).find(x => x.id === qid) || null;
    if (q) {
      const refText = [q.a, q.analysis, q.explain].filter(Boolean).join('\n');
      const pts = (Array.isArray(q.spec?.points) && q.spec.points.length
        ? q.spec.points.map(p => Array.isArray(p) ? p.join(' / ') : String(p))
        : String(refText).split(/[。\n；;]+/)
      ).map(s => plain(readableSources(s)).trim()).filter(s => s.length >= 4).slice(0, 5);
      return { title: plain(readableSources(q.q || '简答/论述题')), pts, refText };
    }
    return { title: qc.querySelector('h2')?.textContent || '简答/论述题', pts: [], refText: '' };
  }

  function attachFeynmanButtons() {
    for (const card of document.querySelectorAll('.flash-card')) {
      if (card.querySelector('.feynman-trigger-btn')) continue;
      const host = card.querySelector('.row') || card;
      host.append(button('🎤 讲给小番茄听', () => {
        const d = extractCleanCardData(card);
        window.__QIMO_OPEN_FEYNMAN__(d.title, d.pts, d.refText);
      }, { className: 'feynman-trigger-btn' }));
    }
    for (const qc of document.querySelectorAll('.quiz-card')) {
      if (qc.querySelector('.feynman-trigger-btn')) continue;
      if (qc.querySelector('input[type=radio],input[type=checkbox]')) continue;
      const actions = qc.querySelector('.quiz-response .row') || qc.querySelector('.row');
      if (actions) actions.append(button('🎤 讲给小番茄听', () => {
        const d = extractCleanQuizData(qc);
        window.__QIMO_OPEN_FEYNMAN__(d.title, d.pts, d.refText);
      }, { className: 'feynman-trigger-btn' }));
    }
  }

  const prevRender = typeof window.render === 'function' ? window.render : null;
  if (prevRender) {
    window.render = function v65Render() {
      if (activeHub && screen !== 'tarot') unmountGame();
      prevRender();
      attachFeynmanButtons();
    };
  }
  initFeynmanAndScratchpad();
  attachFeynmanButtons();
})();
"""
