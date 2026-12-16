"""v7.2 Pluggable Companion Pet + Rock-Solid Mobile Native App Shell:
- 10 switchable 128px anime companion pets with per-pet CSS aura/orbit variables:
  * Continuous 60fps alive animations: orbiting star particles, breathing aura ring, subtle alive sway
  * Full-screen free drag with velocity-based physics tilt sway, flying/landing reactions, viewport edge clamping,
    smart left/right speech bubble flip, and `petPos` persistence across HTML auto-overwrites
  * Per-pet voice lines + 4-item live quest checklist + 1-click Appearance Studio switcher
- Mobile / APK Native App Shell (<= 768px & Android WebView) — All 4 real-device issues permanently solved:
  1) Explicit one-tap Dark/Light mode toggle button right in mobile topbar + Appearance Studio in "全部" sheet
  2) Quadruple horizontal scroll-lock (`overflow-x: clip` + `overscroll-behavior-x: none` + isolated `touch-action` on strips) so pages like Creative Workshop NEVER slide away!
  3) Full 390px adaptation for all sub-pages (Focus swipe cards, 6 Creative Workshop tabs, Quiz, Reading/Crash, Guide)
  4) Crisp mobile topbar (no overflow/wrapping) + 5-Tab frosted liquid-glass bottom dock + cinematic launch splash
- v7.2 audio & topbar coordination: pet SFX delegate to `window.__QIMO_AUDIO__` (respects global mute), `#audio-mute-btn` stays
  on the 390px topbar row beside `.mobile-brand`/`#theme`/`.m-topbar-pet` (zero wrap/crop/overflow), `.pg-tabs` joins the
  `.pg-ch-strip` horizontal-swipe whitelist.
100% offline, zero external assets, strict Hash-CSP compliant (zero static inline style attributes).
"""

BODY = """
<aside id="starpet-dock" class="starpet-dock" aria-label="伴学桌宠">
  <div id="starpet-bubble" class="starpet-bubble" role="status" aria-live="polite">
    <div class="starpet-bubble-head">
      <span id="starpet-status-tag" class="starpet-status-tag">小星光 · 护考中</span>
      <div class="starpet-bubble-acts">
        <button type="button" id="starpet-switch-btn" class="starpet-mini-btn" title="切换二次元伴学桌宠与皮肤">换宠</button>
        <button type="button" id="starpet-tasks-toggle" class="starpet-mini-btn" aria-expanded="false" title="查看任务清单">任务</button>
        <button type="button" id="starpet-collapse-btn" class="starpet-mini-btn" title="收起桌宠">−</button>
      </div>
    </div>
    <p id="starpet-speech" class="starpet-speech">快来戳我，或者拖着我到处逛逛～</p>
    <div class="starpet-prog-track" aria-hidden="true"><div id="starpet-prog-fill" class="starpet-prog-fill"></div></div>
    <div id="starpet-quest-list" class="starpet-quest-list" hidden></div>
  </div>
  <div id="starpet-avatar-wrap" class="starpet-avatar-wrap">
    <span class="starpet-aura" aria-hidden="true"></span>
    <span class="starpet-orbit" aria-hidden="true"><i class="starpet-orb-dot a">✦</i><i class="starpet-orb-dot b">✦</i></span>
    <button type="button" id="starpet-avatar-btn" class="starpet-avatar-btn" aria-label="戳一戳或拖动伴学桌宠" title="点击互动 · 按住可全屏自由拖动">
      <img id="starpet-img" alt="二次元伴学桌宠" draggable="false" />
    </button>
  </div>
</aside>

<nav id="mobile-app-dock" class="mobile-app-dock" aria-label="手机端底部导航">
  <button type="button" class="m-dock-btn" data-mdock="overview">
    <span class="m-dock-ico" aria-hidden="true">🏠</span>
    <span class="m-dock-txt">首页</span>
  </button>
  <button type="button" class="m-dock-btn" data-mdock="mfocus">
    <span class="m-dock-ico" aria-hidden="true">🔥</span>
    <span class="m-dock-txt">重点</span>
  </button>
  <button type="button" class="m-dock-btn" data-mdock="tarot">
    <span class="m-dock-ico" aria-hidden="true">🎮</span>
    <span class="m-dock-txt">工坊</span>
  </button>
  <button type="button" class="m-dock-btn" data-mdock="quiz">
    <span class="m-dock-ico" aria-hidden="true">📝</span>
    <span class="m-dock-txt">刷题</span>
  </button>
  <button type="button" class="m-dock-btn" data-mdock="more">
    <span class="m-dock-ico" aria-hidden="true">📚</span>
    <span class="m-dock-txt">全部</span>
  </button>
</nav>

<div id="mobile-more-sheet" class="m-sheet-backdrop" hidden role="dialog" aria-modal="true" aria-label="更多功能与伴学桌宠">
  <div class="m-sheet-card">
    <div class="m-sheet-handle" aria-hidden="true"></div>
    <div id="m-sheet-content" class="m-sheet-content"></div>
  </div>
</div>

<div id="m-launch-splash" class="m-launch-splash" hidden aria-label="期末复习官入场欢迎动画" role="dialog" aria-modal="true">
  <div class="m-splash-aurora" aria-hidden="true">
    <span class="m-splash-orb a"></span>
    <span class="m-splash-orb b"></span>
    <span class="m-splash-spark s1">✦</span>
    <span class="m-splash-spark s2">✦</span>
    <span class="m-splash-spark s3">✦</span>
  </div>
  <header class="m-splash-top">
    <div class="m-splash-brand">
      <span class="m-splash-dot" aria-hidden="true"></span>
      <span id="m-splash-brand-txt">FINAL EXAM STUDIO · UNIVERSAL</span>
    </div>
    <button type="button" id="m-splash-skip" class="m-splash-skip">跳过 ›</button>
  </header>
  <figure class="m-splash-stage" aria-hidden="true">
    <div class="m-splash-torn-frame">
      <img id="m-splash-img-light" class="m-splash-torn-img is-light" alt="" decoding="async" />
      <img id="m-splash-img-dark" class="m-splash-torn-img is-dark" alt="" decoding="async" />
      <div class="m-splash-torn-glint"></div>
      <div class="m-splash-torn-feather"></div>
    </div>
  </figure>
  <section class="m-splash-copy">
    <div class="m-splash-kicker">
      <span class="m-splash-kicker-bar" aria-hidden="true"></span>
      <span id="m-splash-vol">FINAL EXAM STUDIO · EDITION</span>
    </div>
    <div id="m-splash-wordmark" class="m-splash-wordmark">FINAL EXAM STUDIO</div>
    <h1 id="m-splash-course" class="m-splash-course">期末复习总册</h1>
    <p id="m-splash-sub" class="m-splash-sub">Curated Exam Companion · Offline Edition</p>
    <div id="m-splash-pill" class="m-splash-pill">✦ 离线伴学引擎 · 就绪</div>
  </section>
  <footer class="m-splash-foot">
    <div class="m-splash-bar-track" aria-hidden="true"><i class="m-splash-bar-fill"></i></div>
    <span class="m-splash-credit">UNIVERSAL STUDY ENGINE · LIQUID GLASS EDITION</span>
  </footer>
</div>
"""

CSS = """
/* ===== Large Draggable Animated Pluggable Companion Pet (Desktop 128px) ===== */
.starpet-dock{
  position:fixed;right:18px;bottom:78px;z-index:48;
  display:flex;align-items:flex-end;gap:10px;pointer-events:none;
  touch-action:none;user-select:none;
}
.starpet-dock.is-flipped{flex-direction:row-reverse}
.starpet-dock > *{pointer-events:auto}
/* By default keep speech bubble elegantly tucked until hover/poke/drag/quest-open so Hero Chapter 4 is 100% unobstructed! */
.starpet-bubble{
  width:274px;max-width:calc(100vw - 168px);box-sizing:border-box;padding:10px 13px;border-radius:18px 18px 4px 18px;
  background:rgba(255,255,255,.98);
  border:1px solid color-mix(in srgb,var(--accent,#2f7bff) 32%,var(--line));
  box-shadow:inset 0 1px 0 rgba(255,255,255,1),0 14px 32px -12px rgba(15,23,42,.26),0 2px 8px rgba(15,23,42,.08);
  backdrop-filter:blur(22px) saturate(165%);-webkit-backdrop-filter:blur(22px) saturate(165%);
  display:grid;grid-template-columns:minmax(0,1fr);gap:6px;overflow:hidden;
  opacity:0;transform:translateY(8px) scale(.95);pointer-events:none;
  transition:transform .24s var(--spring-ease,cubic-bezier(.22,1,.36,1)),opacity .2s ease;
}
.starpet-dock:hover .starpet-bubble,
.starpet-dock.bubble-open .starpet-bubble,
.starpet-dock.is-dragging .starpet-bubble{
  opacity:1;transform:translateY(0) scale(1);pointer-events:auto;
}
.starpet-dock.is-flipped .starpet-bubble{border-radius:18px 18px 18px 4px}
:root[data-theme=dark] .starpet-bubble{
  background:rgba(14,19,36,.97);border-color:rgba(100,175,240,.34);
  box-shadow:inset 0 1px 0 rgba(160,200,240,.20),0 16px 38px -12px rgba(0,0,0,.78);
}
.starpet-bubble-head{display:flex;align-items:center;justify-content:space-between;gap:6px;min-width:0;width:100%}
.starpet-status-tag{
  font-size:.73rem;font-weight:780;letter-spacing:.01em;flex:1 1 0;min-width:0;display:block;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
  color:var(--accent,#1d5bd6);
}
:root[data-theme=dark] .starpet-status-tag{color:var(--accent,#56d2ff)}
.starpet-bubble-acts{display:inline-flex;gap:4px;flex:none}
.starpet-mini-btn{
  min-height:22px!important;padding:1px 7px!important;border-radius:999px!important;
  font-size:.7rem!important;line-height:1.3!important;white-space:nowrap!important;flex:none!important;
  border:1px solid var(--line)!important;
  background:color-mix(in srgb,var(--surface) 76%,var(--sub))!important;color:var(--ink-2)!important;cursor:pointer;
}
.starpet-mini-btn:hover{border-color:var(--accent,#2f7bff)!important;color:var(--ink)!important}
.starpet-speech{margin:0;min-width:0;font-size:.81rem;line-height:1.52;color:var(--ink);text-wrap:pretty;overflow-wrap:anywhere;word-break:break-word}
.starpet-prog-track{height:4px;border-radius:999px;background:color-mix(in srgb,var(--line) 85%,transparent);overflow:hidden}
.starpet-prog-fill{
  height:100%;border-radius:999px;width:12%;
  background:linear-gradient(90deg,#38d0ff 0%,#2f7bff 58%,#8b85ff 100%);
  transition:width .45s cubic-bezier(.22,1,.36,1);
}
.starpet-quest-list{display:grid;gap:5px;padding-top:4px;border-top:1px dashed var(--line)}
.starpet-quest-item{
  display:flex;align-items:center;justify-content:space-between;gap:8px;
  padding:6px 8px;border-radius:10px;border:1px solid var(--line);
  background:var(--sub);color:var(--ink);font-size:.76rem;cursor:pointer;text-align:left;
  transition:border-color .18s ease,transform .18s ease;
}
.starpet-quest-item:hover{border-color:#2f7bff;transform:translateX(-2px)}
.starpet-quest-item strong{font-size:.75rem;color:#1d5bd6;font-variant-numeric:tabular-nums;white-space:nowrap}
:root[data-theme=dark] .starpet-quest-item strong{color:#56d2ff}

.starpet-avatar-wrap{
  position:relative;width:136px;height:136px;display:grid;place-items:center;flex:none;
}
.starpet-aura{
  position:absolute;inset:12px 10px 6px;border-radius:50%;pointer-events:none;
  background:radial-gradient(circle,var(--pet-aura-a,rgba(56,208,255,.30)) 0%,var(--pet-aura-b,rgba(139,133,255,.16)) 46%,transparent 72%);
  filter:blur(6px);animation:starpet-aura-pulse 3.6s ease-in-out infinite;
}
.starpet-orbit{
  position:absolute;inset:2px;pointer-events:none;border-radius:50%;
  border:1.5px dashed color-mix(in srgb,var(--pet-orbit,#2f7bff) 52%,transparent);
  box-shadow:0 0 12px var(--pet-aura-a,rgba(56,208,255,.22)),inset 0 0 10px var(--pet-aura-b,rgba(139,133,255,.16));
  animation:starpet-orbit-spin 11s linear infinite;
}
:root[data-theme=dark] .starpet-orbit{
  border-color:color-mix(in srgb,var(--pet-orbit,#56d2ff) 62%,transparent);
  box-shadow:0 0 16px var(--pet-aura-a,rgba(56,208,255,.32)),inset 0 0 12px var(--pet-aura-b,rgba(139,133,255,.22));
}
.starpet-orb-dot{
  position:absolute;font-style:normal;font-size:.92rem;line-height:1;
  text-shadow:0 0 10px var(--pet-orbit,rgba(47,123,255,.95)),0 0 4px #ffffff;
}
.starpet-orb-dot.a{top:-7px;left:50%;transform:translateX(-50%);color:var(--pet-orbit,#2f7bff);animation:starpet-twinkle 2.2s ease-in-out infinite}
.starpet-orb-dot.b{bottom:-6px;left:50%;transform:translateX(-50%);color:var(--skin-grad-c,#8b85ff);font-size:.76rem;animation:starpet-twinkle 2.8s ease-in-out .9s infinite}
:root[data-theme=dark] .starpet-orb-dot.a{color:var(--pet-orbit,#56e0ff)}
:root[data-theme=dark] .starpet-orb-dot.b{color:var(--skin-grad-c,#b4aaff)}
.starpet-avatar-btn{
  position:relative;z-index:2;width:128px;height:128px;min-height:128px;padding:0;border:0;
  background:transparent;cursor:grab;display:grid;place-items:center;
  transition:transform .24s var(--spring-ease,cubic-bezier(.22,1,.36,1));
}
.starpet-dock.is-dragging .starpet-avatar-btn{cursor:grabbing;transition:none}
.starpet-avatar-btn:hover{transform:translateY(-4px) scale(1.04)}
.starpet-avatar-btn img{
  width:126px;height:126px;object-fit:contain;display:block;pointer-events:none;
  filter:drop-shadow(0 14px 22px rgba(22,36,216,.30));
  animation:starpet-alive 4.2s ease-in-out infinite;
}
.starpet-dock.is-dragging .starpet-avatar-btn img{animation:none;filter:drop-shadow(0 22px 26px rgba(22,36,216,.44))}
html[data-motion3d="off"] .starpet-avatar-btn img,
html[data-motion3d="off"] .starpet-orbit,
html[data-motion3d="off"] .starpet-aura{animation:none}
.starpet-avatar-btn.boing img{animation:starpet-boing .52s cubic-bezier(.16,1,.3,1)}
.starpet-dock[data-mood="study"] .starpet-avatar-btn img{animation:starpet-study-bob 2.8s ease-in-out infinite}
.starpet-dock[data-mood="cheer"] .starpet-avatar-btn img{animation:starpet-cheer-hop 1.4s cubic-bezier(.22,1,.36,1) infinite}
.starpet-dock[data-mood="celebrate"] .starpet-avatar-btn img{animation:starpet-celebrate-spin 1.6s ease-in-out infinite;filter:drop-shadow(0 0 18px rgba(250,204,21,.62))}
@keyframes starpet-study-bob{0%,100%{transform:translateY(0) rotate(-3deg) scale(1)}50%{transform:translateY(-4px) rotate(2deg) scale(1.02)}}
@keyframes starpet-cheer-hop{0%,100%{transform:translateY(0) scale(1,1)}35%{transform:translateY(-11px) scale(.96,1.06) rotate(-3deg)}68%{transform:translateY(2px) scale(1.06,.94) rotate(2deg)}}
@keyframes starpet-celebrate-spin{0%,100%{transform:translateY(0) scale(1) rotate(0deg)}30%{transform:translateY(-14px) scale(1.08) rotate(-8deg)}65%{transform:translateY(-8px) scale(1.05) rotate(8deg)}}
@keyframes starpet-alive{
  0%,100%{transform:translateY(0) rotate(0deg) scale(1)}
  25%{transform:translateY(-6px) rotate(-2.2deg) scale(1.018)}
  50%{transform:translateY(-2px) rotate(0.8deg) scale(0.992)}
  75%{transform:translateY(-7px) rotate(2.4deg) scale(1.02)}
}
@keyframes starpet-aura-pulse{0%,100%{opacity:.65;transform:scale(.95)}50%{opacity:1;transform:scale(1.08)}}
@keyframes starpet-orbit-spin{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
@keyframes starpet-twinkle{0%,100%{opacity:.45;transform:scale(.82)}50%{opacity:1;transform:scale(1.22)}}
@keyframes starpet-boing{
  0%{transform:scale(1,1)}
  26%{transform:scale(1.16,.84) translateY(5px)}
  54%{transform:scale(.90,1.14) translateY(-13px)}
  80%{transform:scale(1.04,.97) translateY(-2px)}
  100%{transform:scale(1,1)}
}
.starpet-dock.is-collapsed .starpet-bubble,
.starpet-dock.is-collapsed .starpet-orbit,
.starpet-dock.is-collapsed .starpet-aura{display:none}
.starpet-dock.is-collapsed .starpet-avatar-wrap{width:56px;height:56px}
.starpet-dock.is-collapsed .starpet-avatar-btn{
  width:56px;height:56px;min-height:56px;border-radius:50%;
  background:rgba(255,255,255,.88);
  border:1.5px solid color-mix(in srgb,#2f7bff 42%,var(--line));
  box-shadow:0 10px 24px -10px rgba(22,36,216,.38);
}
:root[data-theme=dark] .starpet-dock.is-collapsed .starpet-avatar-btn{background:rgba(20,24,48,.88)}
.starpet-dock.is-collapsed .starpet-avatar-btn img{width:46px;height:46px}
body:has(dialog[open]) .starpet-dock{visibility:hidden}

/* Mobile Topbar Mini Pet Pill & Theme Toggle (hidden on desktop) */
.m-topbar-pet{display:none}
.mobile-app-dock{display:none}
.m-sheet-backdrop{
  position:fixed;inset:0;z-index:130;background:rgba(9,10,14,.48);
  backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);
  display:flex;align-items:flex-end;justify-content:center;
}
.m-sheet-backdrop[hidden]{display:none!important}
.m-sheet-card{
  width:min(460px,100vw);max-height:82vh;overflow:auto;
  border-radius:24px 24px 0 0;padding:10px 16px calc(20px + env(safe-area-inset-bottom));
  background:rgba(255,255,255,.94);border-top:1px solid rgba(255,255,255,.7);
  backdrop-filter:blur(22px) saturate(160%);-webkit-backdrop-filter:blur(22px) saturate(160%);
  box-shadow:0 -18px 44px -12px rgba(0,0,0,.38);
  animation:m-sheet-up .28s cubic-bezier(.22,1,.36,1);
}
:root[data-theme=dark] .m-sheet-card{background:rgba(16,20,38,.94);border-top-color:rgba(140,180,220,.2)}
@keyframes m-sheet-up{from{transform:translateY(34px);opacity:.4}to{transform:translateY(0);opacity:1}}
.m-sheet-handle{width:38px;height:4px;border-radius:999px;background:var(--line);margin:0 auto 12px}
.m-sheet-content{display:grid;gap:12px}
.m-sheet-pet-hero{
  display:grid;grid-template-columns:86px minmax(0,1fr);gap:12px;align-items:center;
  padding:12px;border-radius:16px;background:var(--sub);border:1px solid var(--line);
}
.m-sheet-pet-hero img{width:82px;height:82px;object-fit:contain;display:block;filter:drop-shadow(0 8px 14px rgba(22,36,216,.24))}
.m-sheet-pet-hero h3{margin:0 0 4px;font-size:.98rem;color:var(--ink)}
.m-sheet-pet-hero p{margin:0;font-size:.82rem;line-height:1.5;color:var(--ink-2)}
.m-more-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.m-more-tile{
  display:flex;align-items:center;gap:9px;padding:12px 13px;border-radius:14px;
  border:1px solid var(--line);background:var(--sub);color:var(--ink);font-size:.86rem;font-weight:650;
  cursor:pointer;text-align:left;
}
.m-more-tile.theme-tile{
  grid-column:1/-1;justify-content:space-between;
  background:linear-gradient(120deg,color-mix(in srgb,var(--accent-soft,var(--wash)) 72%,var(--surface)),var(--surface));
  border-color:color-mix(in srgb,var(--accent) 32%,var(--line));
}
.m-more-tile:active{transform:scale(.97)}

/* ===== Mobile Focus App Screen ("重点记背" — 1 Hero Card + 1 Action Zone, Classic Liquid Glass) ===== */
.mfocus-shell{display:grid;gap:12px;max-width:560px;margin-inline:auto;width:100%;min-width:0}
.mfocus-header{display:flex;align-items:center;justify-content:space-between;gap:10px;min-width:0}
.mfocus-title-group{display:grid;gap:2px;min-width:0}
.mfocus-title-group h1{margin:0;font-size:1.14rem;line-height:1.25;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mfocus-sub{font-size:.76rem;color:var(--muted);font-variant-numeric:tabular-nums}
.mfocus-seg{
  display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px;padding:4px;border-radius:14px;
  background:color-mix(in srgb,var(--surface) 64%,var(--sub));border:1px solid var(--theme-card-border,var(--line));
  backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
}
:root[data-theme=dark] .mfocus-seg{background:rgba(16,20,38,.72);border-color:rgba(140,180,220,.16)}
.mfocus-seg-btn{
  min-height:36px;padding:6px 4px;border-radius:10px;border:0;background:transparent;
  color:var(--ink-2);font-size:.81rem;font-weight:680;cursor:pointer;white-space:nowrap;
  transition:all .22s var(--spring-ease,cubic-bezier(.22,1,.36,1));
}
.mfocus-seg-btn[aria-selected="true"]{
  background:var(--surface);color:var(--ink);box-shadow:0 4px 12px -6px rgba(15,23,42,.26);
}
:root[data-theme=dark] .mfocus-seg-btn[aria-selected="true"]{background:#1f2744;color:#f8fafc}

/* True Gesture Swipeable Hero Card */
.mfocus-deck-stage{position:relative;min-height:376px;display:grid;align-items:stretch;touch-action:pan-y;overflow:visible}
.mfocus-card-back{
  position:absolute;inset:12px 10px -8px 10px;border-radius:22px;z-index:1;pointer-events:none;
  background:color-mix(in srgb,var(--surface) 76%,var(--sub));border:1px solid var(--theme-card-border,var(--line));
  transform:scale(.96) translateY(4px);opacity:.78;padding:18px;
  display:flex;align-items:flex-end;color:var(--muted);font-size:.76rem;
}
.mfocus-card{
  position:relative;z-index:2;border-radius:22px;padding:18px 18px 16px;
  background:rgba(255,255,255,.78);border:1px solid rgba(255,255,255,.62);
  backdrop-filter:blur(18px) saturate(160%);-webkit-backdrop-filter:blur(18px) saturate(160%);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.95),0 20px 42px -22px rgba(15,23,42,.26);
  display:flex;flex-direction:column;justify-content:space-between;gap:14px;
  user-select:none;cursor:grab;will-change:transform;
  transition:transform .34s cubic-bezier(.22,1,.36,1),opacity .26s ease;
}
.mfocus-card-main{flex:1;display:flex;flex-direction:column;justify-content:center;gap:16px;padding-block:8px}
.mfocus-card-top{display:flex;align-items:center;justify-content:space-between;gap:8px;transition:opacity .12s ease}
:root[data-theme=dark] .mfocus-card{
  background:rgba(18,22,42,.74);border-color:rgba(140,180,220,.20);
  box-shadow:inset 0 1px 0 rgba(160,200,240,.14),0 22px 44px -20px rgba(0,0,0,.78);
}
.mfocus-card.dragging{transition:none;cursor:grabbing}
.mfocus-card.fly-right{transform:translateX(125%) rotate(14deg)!important;opacity:0}
.mfocus-card.fly-left{transform:translateX(-125%) rotate(-14deg)!important;opacity:0}
.mfocus-stamp{
  position:absolute;top:14px;z-index:8;padding:6px 14px;border-radius:12px;
  font-size:.86rem;font-weight:850;letter-spacing:.05em;opacity:0;pointer-events:none;
  border:2px solid currentColor;transition:opacity .10s ease;
  box-shadow:0 10px 24px -6px rgba(15,23,42,.26);
}
.mfocus-stamp.known{left:14px;color:#15803d;background:#ecfdf5;transform:rotate(-7deg)}
.mfocus-stamp.again{right:14px;color:#b45309;background:#fffbeb;transform:rotate(7deg)}
:root[data-theme=dark] .mfocus-stamp.known{color:#86efac;background:#064e3b}
:root[data-theme=dark] .mfocus-stamp.again{color:#fde68a;background:#78350f}
.mfocus-badge{
  display:inline-flex;align-items:center;gap:5px;padding:3px 10px;border-radius:999px;
  font-size:.74rem;font-weight:750;background:var(--accent-soft,var(--wash));color:var(--accent,var(--link));
}
.mfocus-badge.teacher{background:color-mix(in srgb,#dc2626 12%,var(--surface));color:#b91c1c}
:root[data-theme=dark] .mfocus-badge.teacher{background:rgba(220,38,38,.20);color:#fca5a5}
.mfocus-index{font-size:.76rem;font-weight:700;color:var(--muted);font-variant-numeric:tabular-nums}
.mfocus-q{
  margin:0;font-size:1.12rem;line-height:1.58;font-weight:720;color:var(--ink);
  font-family:var(--editorial-serif,Georgia,serif);
}
.mfocus-pic{
  max-height:165px;width:auto;max-width:100%;border-radius:12px;object-fit:contain;
  margin-inline:auto;display:block;border:1px solid var(--line);
}
.mfocus-veil{
  padding:14px 15px;border-radius:14px;border:1.5px dashed color-mix(in srgb,var(--accent) 42%,var(--line));
  background:color-mix(in srgb,var(--accent-soft,var(--wash)) 45%,var(--sub));
  text-align:center;color:var(--ink-2);font-size:.88rem;font-weight:620;cursor:pointer;
}
.mfocus-answer{
  padding:13px 14px;border-radius:14px;background:var(--sub);
  border-inline-start:3px solid var(--accent);font-size:.9rem;line-height:1.68;color:var(--ink);
  white-space:pre-line;max-height:210px;overflow:auto;
}
.mfocus-source{font-size:.73rem;color:var(--muted);line-height:1.4}
.mfocus-gesture-hint{text-align:center;font-size:.74rem;color:var(--muted);margin:-2px 0}
.mfocus-actions{display:grid;grid-template-columns:1fr 1.1fr 1fr;gap:8px}
.mfocus-act-btn{
  min-height:46px;padding:8px 10px;border-radius:15px;font-size:.86rem;font-weight:750;
  cursor:pointer;border:1.5px solid var(--line);background:var(--surface);color:var(--ink);
  transition:transform .2s var(--spring-ease,cubic-bezier(.22,1,.36,1)),border-color .18s ease;
}
.mfocus-act-btn:active{transform:scale(.95)}
.mfocus-act-btn.again{border-color:rgba(217,119,6,.36);color:#b45309;background:color-mix(in srgb,#f59e0b 9%,var(--surface))}
.mfocus-act-btn.known{border-color:rgba(22,163,74,.42);color:#15803d;background:color-mix(in srgb,#16a34a 11%,var(--surface))}
.mfocus-act-btn.reveal{background:var(--accent-fill,var(--accent));color:#fff;border-color:transparent}
:root[data-theme=dark] .mfocus-act-btn.again{color:#fcd34d}
:root[data-theme=dark] .mfocus-act-btn.known{color:#86efac}
.mfocus-crash-list{display:grid;gap:8px;max-height:255px;overflow:auto;padding-right:2px}
.mfocus-crash-row{
  padding:10px 12px;border-radius:12px;background:var(--sub);border:1px solid var(--line);
  display:grid;gap:3px;font-size:.84rem;line-height:1.55;
}
.mfocus-crash-row strong{color:var(--ink);font-size:.86rem}
.mfocus-crash-row span{color:var(--ink-2)}

/* ===== Mobile Native App Shell & Quadruple Scroll-Lock (<= 768px) ===== */
@media(max-width:768px){
  /* 1. Quadruple horizontal scroll-lock: ZERO sliding away on Creative Workshop or any page! */
  html,body{
    width:100%!important;max-width:100vw!important;
    overflow-x:clip!important;overscroll-behavior-x:none!important;
    touch-action:pan-y;
  }
  #layout,#work,#content,.pg-hub,.pg-cockpit,.pg-tab-body,.mfocus-shell,.mfocus-deck-stage,.boss-layout,.gacha-layout,.tarot-studio,.tarot-stage-card,.match-arena,.cloze-arena{
    max-width:100%!important;width:100%!important;min-width:0!important;
    box-sizing:border-box!important;overflow-x:clip!important;
  }
  /* Prevent accidental blue text selection & selection-toolbar popup during Creative Workshop / swipe play! */
  .pg-hub,.pg-hub *,.mfocus-shell,.mfocus-card,.mfocus-actions,.mobile-app-dock{
    user-select:none!important;-webkit-user-select:none!important;-webkit-touch-callout:none!important;
  }
  .pg-hub input,.pg-hub textarea,.boss-feedback-box,.mfocus-answer{
    user-select:text!important;-webkit-user-select:text!important;
  }
  #content img,#content svg,#content canvas{max-width:100%!important}
  #content table{display:block;max-width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch}
  .pg-ch-strip{touch-action:pan-x!important;overscroll-behavior-x:contain!important}
  /* v7.2: .pg-tabs joins the horizontal-swipe whitelist (same contract as .pg-ch-strip) */
  .pg-tabs{touch-action:pan-x!important;overscroll-behavior-x:contain!important}

  /* 2. Clean 52px Mobile Topbar with EXPLICIT One-Tap Dark/Light Mode Button + Companion Pet Pill */
  #topbar{padding:0 10px!important;gap:6px!important;max-width:100vw!important;overflow:hidden}
  #topbar .bar-start{min-width:0;flex:1;overflow:hidden}
  #topbar .mobile-brand{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:.92rem}
  #topbar .bar-end{flex:none;gap:5px!important;align-items:center;flex-wrap:nowrap;min-width:0}
  /* v7.2: 390px 顶栏同排四件套（.mobile-brand / #audio-mute-btn / #theme / .m-topbar-pet）零换行、零裁切、零横向溢出，
     #audio-mute-btn 必须不被上方通用隐藏规则藏掉 */
  #topbar #audio-mute-btn{
    display:inline-flex!important;flex:none!important;width:34px;height:34px;
    align-items:center;justify-content:center;padding:0!important;border-radius:50%!important;
  }
  #topbar .mobile-brand{min-width:0;flex:1 1 auto}
  #topbar #theme{min-width:0;flex:none;padding:4px 8px!important;max-width:96px;overflow:hidden;text-overflow:ellipsis}
  #topbar .m-topbar-pet{min-width:0;flex:0 1 auto;max-width:124px;overflow:hidden}
  #topbar .m-topbar-pet > span:not(.m-topbar-pet-crop){min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  #topbar #guide-open,#topbar #timer-open,#topbar #scratchpad-open,#topbar #settings-open,#topbar #save-html,#topbar #save-desktop,#topbar #appearance-studio-btn{
    display:none!important;
  }
  #topbar #theme{
    display:inline-flex!important;align-items:center;justify-content:center;gap:3px;
    min-height:34px!important;padding:4px 10px!important;border-radius:999px!important;
    background:color-mix(in srgb,var(--surface) 84%,var(--sub))!important;
    border:1px solid color-mix(in srgb,var(--accent) 26%,var(--line))!important;
    color:var(--ink)!important;font-size:.76rem!important;font-weight:720!important;white-space:nowrap;
  }
  :root[data-theme=dark] #topbar #theme{
    background:rgba(25,32,60,.86)!important;border-color:rgba(140,180,220,.30)!important;color:#fde68a!important;
  }

  /* 3. Eliminate floating bottom-right AI sphere occlusion & desktop pet dock */
  #ai-open,.starpet-dock{display:none!important}
  .m-topbar-pet{
    display:inline-flex!important;align-items:center;gap:5px;min-height:34px!important;
    padding:2px 9px 2px 3px!important;border-radius:999px!important;
    background:color-mix(in srgb,#2f7bff 12%,var(--surface))!important;
    border:1px solid color-mix(in srgb,#2f7bff 34%,var(--line))!important;
    color:var(--ink)!important;font-size:.74rem!important;font-weight:750!important;
    cursor:pointer;white-space:nowrap;flex:none;
  }
  .m-topbar-pet-crop{width:26px;height:26px;border-radius:50%;overflow:hidden;display:grid;place-items:center;background:rgba(56,208,255,.16);flex:none}
  .m-topbar-pet img{width:26px;height:26px;object-fit:cover;object-position:50% 18%;transform:scale(1.42);display:block}
  #work,#content{padding-bottom:calc(114px + env(safe-area-inset-bottom))!important}

  /* 4. Full 390px Sub-Page Polish (Quiz, Tarot, Hero Pop-Out) */
  .quiz-option,.boss-opt-btn,.tarot-check-opt,.cloze-tile{min-height:46px!important}
  textarea,input,select{font-size:16px!important}
  .ed-popout-figure{width:176px;height:208px;top:-14px}
  .ed-window-frame{height:186px}
  .tarot-stage-card{padding:14px!important}
  .tarot-reveal-grid{grid-template-columns:minmax(0,1fr)!important}

  /* 5. Frosted Liquid-Glass 5-Tab Bottom Navigation Bar (Home First on Left!) */
  .mobile-app-dock{
    position:fixed;left:8px;right:8px;bottom:calc(8px + env(safe-area-inset-bottom));z-index:96;
    display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:3px;padding:5px 4px;
    border-radius:20px;
    background:rgba(255,255,255,.88);
    border:1px solid rgba(255,255,255,.72);
    box-shadow:inset 0 1px 0 rgba(255,255,255,.95),0 16px 36px -14px rgba(15,23,42,.30);
    backdrop-filter:blur(20px) saturate(165%);-webkit-backdrop-filter:blur(20px) saturate(165%);
  }
  .mobile-app-dock::before{
    content:'';position:fixed;left:0;right:0;bottom:0;height:calc(88px + env(safe-area-inset-bottom));
    background:linear-gradient(to top,color-mix(in srgb,var(--paper) 94%,transparent) 42%,transparent 100%);
    pointer-events:none;z-index:-1;
  }
  :root[data-theme=dark] .mobile-app-dock{
    background:rgba(16,20,38,.88);border-color:rgba(140,180,220,.20);
    box-shadow:inset 0 1px 0 rgba(160,200,240,.14),0 18px 40px -12px rgba(0,0,0,.78);
  }
  :root[data-theme=dark] .mobile-app-dock::before{
    background:linear-gradient(to top,rgba(9,10,14,.94) 44%,transparent 100%);
  }
  .m-dock-btn{
    min-height:48px;padding:4px 1px;border-radius:14px;border:0;background:transparent;
    color:var(--ink-2);display:grid;justify-items:center;align-content:center;gap:2px;
    cursor:pointer;min-width:0;transition:all .22s var(--spring-ease,cubic-bezier(.22,1,.36,1));
  }
  .m-dock-btn:active{transform:scale(.93)}
  .m-dock-ico{font-size:1.05rem;line-height:1}
  .m-dock-txt{font-size:.67rem;font-weight:720;letter-spacing:.01em;white-space:nowrap}
  .m-dock-btn[aria-current="page"]{
    background:color-mix(in srgb,var(--accent-soft,var(--wash)) 85%,var(--surface));
    color:var(--accent,var(--link));
  }
  :root[data-theme=dark] .m-dock-btn[aria-current="page"]{
    background:rgba(56,208,255,.16);color:#67e8f9;
  }
  body:has(dialog[open]) .mobile-app-dock{visibility:hidden}
}

/* ===== v6.7.2 Mobile Cinematic Torn-Paper Launch Splash (Light & OLED Dark Seamless Match) ===== */
.m-launch-splash{
  position:fixed;inset:0;z-index:9999;
  display:flex;flex-direction:column;justify-content:space-between;align-items:stretch;
  padding:calc(16px + env(safe-area-inset-top)) 20px calc(22px + env(safe-area-inset-bottom));
  background:radial-gradient(ellipse 92% 48% at 50% 88%,rgba(59,130,246,.10),transparent 70%),
             radial-gradient(ellipse 84% 44% at 88% 12%,rgba(124,58,237,.08),transparent 68%),
             #ffffff;
  color:#0f172a;
  overflow:hidden;isolation:isolate;
  user-select:none;-webkit-user-select:none;
  opacity:1;transform:scale(1);filter:blur(0px);
  transition:opacity .44s cubic-bezier(.22,1,.36,1),transform .48s cubic-bezier(.22,1,.36,1),filter .44s ease;
}
:root[data-theme=dark] .m-launch-splash{
  background:radial-gradient(ellipse 96% 52% at 50% 88%,rgba(56,189,248,.16),transparent 70%),
             radial-gradient(ellipse 84% 46% at 85% 12%,rgba(139,92,246,.22),transparent 68%),
             #0e1526;
  color:#f8fafc;
}
.m-launch-splash[hidden]{display:none!important}
.m-launch-splash.is-leaving{
  opacity:0;transform:scale(1.045);filter:blur(10px);pointer-events:none;
}
.m-splash-aurora{position:absolute;inset:0;z-index:0;pointer-events:none;overflow:hidden}
.m-splash-orb{
  position:absolute;border-radius:50%;filter:blur(46px);opacity:.48;
  animation:m-splash-orb-float 4.8s ease-in-out infinite alternate;
}
.m-splash-orb.a{
  width:240px;height:240px;left:-76px;bottom:14%;
  background:radial-gradient(circle,rgba(56,189,248,.42),rgba(79,70,229,.18) 60%,transparent 75%);
}
.m-splash-orb.b{
  width:260px;height:260px;right:-84px;top:4%;
  background:radial-gradient(circle,rgba(139,92,246,.38),rgba(59,130,246,.16) 60%,transparent 75%);
  animation-delay:.35s;
}
:root[data-theme=dark] .m-splash-orb{opacity:.66}
.m-splash-spark{
  position:absolute;font-style:normal;pointer-events:none;opacity:0;
  color:#3b82f6;text-shadow:0 0 14px rgba(59,130,246,.85);
}
:root[data-theme=dark] .m-splash-spark{color:#67e8f9;text-shadow:0 0 18px rgba(103,232,249,.95)}
.m-launch-splash.is-active .m-splash-spark{animation:m-splash-twinkle 1.6s ease-in-out both}
.m-splash-spark.s1{top:9.5%;left:9%;font-size:1.0rem;z-index:4;animation-delay:.38s}
.m-splash-spark.s2{top:47%;right:7.5%;font-size:1.15rem;z-index:4;animation-delay:.62s}
.m-splash-spark.s3{bottom:13.5%;left:9.5%;font-size:.82rem;z-index:4;animation-delay:.84s}

.m-splash-top{
  position:relative;z-index:3;display:flex;align-items:center;justify-content:space-between;gap:10px;
}
.m-splash-brand{
  display:inline-flex;align-items:center;gap:8px;
  font:800 .72rem/1 var(--font-sans);letter-spacing:.18em;text-transform:uppercase;
  color:#475569;
}
:root[data-theme=dark] .m-splash-brand{color:#94a3b8}
.m-splash-dot{
  width:8px;height:8px;border-radius:50%;
  background:linear-gradient(135deg,#38bdf8,#6366f1,#a855f7);
  box-shadow:0 0 12px rgba(79,70,229,.55);
}
.m-splash-skip{
  min-height:34px!important;padding:5px 14px!important;border-radius:999px!important;
  font:700 .76rem/1 var(--font-sans)!important;letter-spacing:.04em;
  background:rgba(255,255,255,.78)!important;color:#334155!important;
  border:1px solid rgba(59,130,246,.22)!important;
  backdrop-filter:blur(14px) saturate(160%);-webkit-backdrop-filter:blur(14px) saturate(160%);
  box-shadow:0 6px 18px -8px rgba(15,23,42,.22);cursor:pointer;
}
:root[data-theme=dark] .m-splash-skip{
  background:rgba(22,31,58,.78)!important;color:#cbd5e1!important;
  border-color:rgba(125,211,252,.28)!important;
}

/* Torn-Paper Hero Showcase: full-bleed horizontal slice with true alpha mask feathering (ZERO rectangular seam!) */
.m-splash-stage{
  position:relative;z-index:2;margin:auto -20px 6px;
  height:clamp(206px,28.2vh,262px);
  display:flex;align-items:center;justify-content:center;
}
.m-splash-torn-frame{
  position:relative;width:100%;height:100%;overflow:hidden;
  clip-path:polygon(0 48%,100% 34%,100% 54%,0 68%);
  opacity:0;transform:scale(1.10);
  -webkit-mask-image:linear-gradient(to bottom,transparent 0%,rgba(0,0,0,.42) 7%,#000 18%,#000 84%,rgba(0,0,0,.42) 93%,transparent 100%);
  mask-image:linear-gradient(to bottom,transparent 0%,rgba(0,0,0,.42) 7%,#000 18%,#000 84%,rgba(0,0,0,.42) 93%,transparent 100%);
}
.m-launch-splash.is-active .m-splash-torn-frame{
  animation:m-splash-rip-open .66s cubic-bezier(.16,1,.3,1) .06s forwards;
}
.m-splash-torn-img{
  position:absolute;inset:0;width:100%;height:100%;
  object-fit:cover;object-position:85% 50%;
  transition:opacity .32s ease;
}
.m-splash-torn-img.is-dark{opacity:0}
:root[data-theme=dark] .m-splash-torn-img.is-light{opacity:0}
:root[data-theme=dark] .m-splash-torn-img.is-dark{opacity:1}
.m-splash-torn-glint{
  position:absolute;inset:-20%;pointer-events:none;
  background:linear-gradient(112deg,transparent 36%,rgba(255,255,255,.46) 49%,rgba(103,232,249,.32) 53%,transparent 65%);
  transform:translateX(-115%);
}
.m-launch-splash.is-active .m-splash-torn-glint{
  animation:m-splash-glint-sweep 1.05s cubic-bezier(.22,1,.36,1) .42s forwards;
}
.m-splash-torn-feather{display:none}

/* Mega Luxury Gradient Typography Block */
.m-splash-copy{
  position:relative;z-index:3;
  display:flex;flex-direction:column;align-items:center;text-align:center;
  gap:10px;padding:0 4px 10px;margin-bottom:auto;
}
.m-splash-kicker{
  display:inline-flex;align-items:center;gap:8px;
  font:800 .74rem/1.2 var(--font-sans);letter-spacing:.20em;text-transform:uppercase;
  color:#475569;opacity:0;transform:translateY(14px);
}
:root[data-theme=dark] .m-splash-kicker{color:#94a7c8}
.m-splash-kicker-bar{
  width:20px;height:2.5px;border-radius:999px;
  background:linear-gradient(90deg,#2563eb,#7c3aed);
}
:root[data-theme=dark] .m-splash-kicker-bar{background:linear-gradient(90deg,#67e8f9,#c084fc)}
.m-launch-splash.is-active .m-splash-kicker{
  animation:m-splash-rise .52s cubic-bezier(.16,1,.3,1) .24s forwards;
}

.m-splash-wordmark{
  font:900 clamp(2.45rem,11.4vw,3.45rem)/1.0 var(--font-sans);
  letter-spacing:.055em;text-transform:uppercase;
  max-width:100%;word-break:break-word;
  background-image:linear-gradient(106deg,#0ea5e9 0%,#2563eb 34%,#6366f1 66%,#9333ea 100%);
  background-size:220% 100%;background-position:0% 50%;
  -webkit-background-clip:text;background-clip:text;
  color:transparent;-webkit-text-fill-color:transparent;
  filter:drop-shadow(0 12px 24px rgba(37,99,235,.22));
  opacity:0;transform:translateY(22px) scale(.95);
}
:root[data-theme=dark] .m-splash-wordmark{
  background-image:linear-gradient(108deg,#67e8f9 0%,#60a5fa 32%,#c084fc 66%,#fde68a 100%);
  filter:drop-shadow(0 12px 28px rgba(96,165,250,.34));
}
.m-launch-splash.is-active .m-splash-wordmark{
  animation:m-splash-rise-hero .64s cubic-bezier(.16,1,.3,1) .34s forwards,
            m-splash-shimmer 2.2s ease-in-out .5s infinite alternate;
}

.m-splash-course{
  margin:2px 0 0;
  font:800 clamp(2.15rem,9.8vw,2.95rem)/1.15 var(--font-serif);
  letter-spacing:.04em;
  background-image:linear-gradient(106deg,#0f172a 0%,#1e3a8a 48%,#6d28d9 100%);
  background-size:200% 100%;
  -webkit-background-clip:text;background-clip:text;
  color:transparent;-webkit-text-fill-color:transparent;
  opacity:0;transform:translateY(18px);
}
:root[data-theme=dark] .m-splash-course{
  background-image:linear-gradient(106deg,#ffffff 0%,#bae6fd 50%,#ddd6fe 100%);
}
.m-launch-splash.is-active .m-splash-course{
  animation:m-splash-rise .58s cubic-bezier(.16,1,.3,1) .48s forwards;
}

.m-splash-sub{
  margin:0;max-width:320px;
  font:italic 500 .9rem/1.45 Georgia,'Times New Roman',var(--font-serif);
  color:#475569;opacity:0;transform:translateY(14px);
}
:root[data-theme=dark] .m-splash-sub{color:#cbd5e1}
.m-launch-splash.is-active .m-splash-sub{
  animation:m-splash-rise .52s cubic-bezier(.16,1,.3,1) .60s forwards;
}

.m-splash-pill{
  margin-top:12px;padding:8px 18px;border-radius:999px;
  font:700 .8rem/1.2 var(--font-sans);letter-spacing:.04em;
  background:linear-gradient(135deg,rgba(255,255,255,.88),rgba(238,244,255,.76));
  border:1px solid rgba(59,130,246,.24);
  color:#1d4ed8;
  box-shadow:inset 0 1px 0 rgba(255,255,255,1),0 12px 26px -12px rgba(37,99,235,.32);
  backdrop-filter:blur(16px) saturate(165%);-webkit-backdrop-filter:blur(16px) saturate(165%);
  opacity:0;transform:translateY(12px) scale(.96);
}
:root[data-theme=dark] .m-splash-pill{
  background:linear-gradient(135deg,rgba(24,35,68,.84),rgba(42,29,82,.78));
  border-color:rgba(103,232,249,.32);color:#67e8f9;
  box-shadow:inset 0 1px 0 rgba(186,230,253,.20),0 14px 28px -10px rgba(0,0,0,.72);
}
.m-launch-splash.is-active .m-splash-pill{
  animation:m-splash-rise .50s cubic-bezier(.16,1,.3,1) .72s forwards;
}

.m-splash-foot{
  position:relative;z-index:3;display:grid;gap:10px;justify-items:center;
}
.m-splash-bar-track{
  width:min(248px,72vw);height:4px;border-radius:999px;overflow:hidden;
  background:rgba(148,163,184,.24);
}
:root[data-theme=dark] .m-splash-bar-track{background:rgba(148,163,184,.22)}
.m-splash-bar-fill{
  display:block;width:100%;height:100%;border-radius:999px;
  transform-origin:left center;transform:scaleX(0);
  background:linear-gradient(90deg,#38bdf8 0%,#2563eb 48%,#8b5cf6 100%);
  box-shadow:0 0 14px rgba(56,189,248,.65);
}
.m-launch-splash.is-active .m-splash-bar-fill{
  animation:m-splash-bar-run 1.72s cubic-bezier(.22,1,.36,1) .12s forwards;
}
.m-splash-credit{
  font:700 .66rem/1 var(--font-sans);letter-spacing:.22em;text-transform:uppercase;
  color:rgba(71,85,105,.72);
}
:root[data-theme=dark] .m-splash-credit{color:rgba(148,163,184,.68)}

@keyframes m-splash-rip-open{
  0%{clip-path:polygon(0 49%,100% 39%,100% 51%,0 61%);opacity:.2;transform:scale(1.12)}
  58%{clip-path:polygon(0 0,100% 0,100% 100%,0 100%);opacity:1;transform:scale(.992)}
  100%{clip-path:polygon(0 0,100% 0,100% 100%,0 100%);opacity:1;transform:scale(1)}
}
@keyframes m-splash-glint-sweep{
  0%{transform:translateX(-115%)}
  100%{transform:translateX(125%)}
}
@keyframes m-splash-rise{
  to{opacity:1;transform:translateY(0) scale(1)}
}
@keyframes m-splash-rise-hero{
  0%{opacity:0;transform:translateY(24px) scale(.94)}
  70%{opacity:1;transform:translateY(-2px) scale(1.01)}
  100%{opacity:1;transform:translateY(0) scale(1)}
}
@keyframes m-splash-shimmer{
  0%{background-position:0% 50%}
  100%{background-position:100% 50%}
}
@keyframes m-splash-bar-run{
  0%{transform:scaleX(.04)}
  60%{transform:scaleX(.76)}
  100%{transform:scaleX(1)}
}
@keyframes m-splash-orb-float{
  from{transform:translate3d(0,0,0) scale(1)}
  to{transform:translate3d(18px,-14px,0) scale(1.08)}
}
@keyframes m-splash-twinkle{
  0%{opacity:0;transform:scale(.4) rotate(-25deg)}
  45%{opacity:1;transform:scale(1.18) rotate(8deg)}
  100%{opacity:.55;transform:scale(.92) rotate(0deg)}
}
@media (prefers-reduced-motion: reduce){
  .m-splash-torn-frame{clip-path:none!important;opacity:1!important;transform:none!important;animation:none!important}
  .m-splash-kicker,.m-splash-wordmark,.m-splash-course,.m-splash-sub,.m-splash-pill{opacity:1!important;transform:none!important;animation:none!important}
  .m-splash-bar-fill{transform:scaleX(1)!important;animation:none!important}
  .m-splash-orb,.m-splash-spark,.m-splash-torn-glint{animation:none!important}
}
"""

JS = r"""
(() => {
  /* ===== Shared Pluggable Pet Art & Live Task Progress Calculator ===== */
  function activePet() {
    if (typeof window.__QIMO_GET_ACTIVE_PET__ === 'function') {
      const p = window.__QIMO_GET_ACTIVE_PET__();
      if (p) return p;
    }
    const pets = (window.__QIMO_THEME_BUNDLE__ || course?.themeBundle || {}).pets;
    return Array.isArray(pets) && pets.length ? pets[0] : null;
  }
  function activePetName() {
    return activePet()?.name || '小星光';
  }
  function activePetSymbol() {
    return activePet()?.symbol || '✦';
  }
  function petArt() {
    const p = activePet();
    if (p && p.sprites) {
      return {
        idle: p.sprites.idle || '',
        study: p.sprites.study || p.sprites.idle || '',
        cheer: p.sprites.cheer || p.sprites.idle || '',
        celebrate: p.sprites.celebrate || p.sprites.idle || ''
      };
    }
    const sa = (window.__QIMO_THEME_BUNDLE__ || course?.themeBundle || {}).studioArt || {};
    return {
      idle: sa.pet_idle || '',
      study: sa.pet_study || sa.pet_idle || '',
      cheer: sa.pet_cheer || sa.pet_idle || '',
      celebrate: sa.pet_celebrate || sa.pet_idle || ''
    };
  }
  function pickPetLine(bucket, fallback) {
    const arr = activePet()?.lines?.[bucket];
    if (Array.isArray(arr) && arr.length) return arr[petPokeCount % arr.length];
    return fallback;
  }

  function getReciteDone() {
    const arr = state?.preferences?.reciteDone?.value;
    return Array.isArray(arr) ? arr : [];
  }
  function markReciteDone(id, done = true) {
    if (!id) return;
    const cur = getReciteDone().filter(x => x !== id);
    if (done) cur.push(id);
    if (typeof change === 'function') change('preferences', 'reciteDone', { value: cur.slice(0, 200) });
  }

  function buildTeacherReciteDeck() {
    const out = [];
    const teacher = Array.isArray(course?.examRecall?.teacher) ? course.examRecall.teacher : [];
    const textbook = Array.isArray(course?.examRecall?.textbook) ? course.examRecall.textbook : [];
    const pushItem = (item, idx, isTeacher) => {
      if (item.note || item.always) return;
      const ans = plain(readableSources(item.solution || item.answer || '')).trim();
      const title = plain(readableSources(item.title || '')).trim();
      if (!title || !ans) return;
      const picSrc = item.picture && course?.pictures?.[item.picture]?.src ? course.pictures[item.picture].src : '';
      out.push({
        id: (isTeacher ? 'tr-' : 'tb-') + idx,
        badge: isTeacher ? (`⭐ 老师点名 · ${item.group || '必考'}`) : '📘 教材高频推测',
        isTeacher,
        title,
        answer: ans,
        source: plain(readableSources(item.source || (isTeacher ? '课堂重点范围' : '教材核心段落（无录音出处推测）'))),
        picSrc
      });
    };
    teacher.forEach((it, i) => pushItem(it, i, true));
    if (out.length < 4) {
      for (const s of (course?.one_sentence_list || [])) {
        if (s.topic && s.sentence) {
          out.push({
            id: 'os-' + out.length,
            badge: '🔥 考前必背一句',
            isTeacher: teacher.length > 0,
            title: plain(readableSources(s.topic)),
            answer: plain(readableSources(s.sentence)),
            source: '高频速背总表',
            picSrc: ''
          });
        }
      }
    }
    if (!out.length) textbook.forEach((it, i) => pushItem(it, i, false));
    return out;
  }

  function computeTaskSnapshot() {
    const reciteDeck = buildTeacherReciteDeck();
    const reciteSet = new Set(getReciteDone());
    const reciteDoneCount = reciteDeck.filter(x => reciteSet.has(x.id)).length;
    const reciteTotal = Math.max(1, reciteDeck.length);

    const chs = (course?.chapters || []).filter(c => c && !c.gallery);
    const chTotal = Math.max(1, chs.length);
    const covCount = (state?.preferences?.coveredChapters?.value || []).filter(id => chs.some(c => c.id === id)).length;

    const cards = Array.isArray(course?.cards) ? course.cards : [];
    const cardTotal = Math.max(1, cards.length);
    const cardKnown = Object.values(state?.cards || {}).filter(r => r?.value === 'known').length;

    const missedCount = Object.values(state?.quizzes || {}).filter(r => r?.value === 'miss').length;
    const quizPass = Object.values(state?.quizzes || {}).filter(r => r?.value === 'pass').length;
    const bosses = (state?.preferences?.bossDefeated?.value || []).length;

    const overallPct = Math.min(100, Math.round(
      ((reciteDoneCount / reciteTotal) * 0.4 + (covCount / chTotal) * 0.3 + (cardKnown / cardTotal) * 0.3) * 100
    ));
    return {
      reciteDoneCount, reciteTotal: reciteDeck.length,
      covCount, chTotal: chs.length,
      cardKnown, cardTotal: cards.length,
      missedCount, quizPass, bosses, overallPct
    };
  }

  /* ===== A. Large 128px Draggable & Alive Pluggable Companion Pet Controller ===== */
  let petMood = 'idle', petLineOverride = '', petOverrideTimer = 0, petPokeCount = 0;

  const POKE_LINES = [
    ['cheer', '快来戳我，比刷手机有趣多了！'],
    ['study', '别摸鱼了，咱们开始复习吧～'],
    ['idle', '还在发呆？我在这等你呢！'],
    ['cheer', '一起来学习，更有底气哦～']
  ];
  const CHEER_WIN_LINES = [
    '又掌握一个知识点，稳稳拿分！',
    '完美过关，继续往前推进～',
    '知识难关已拿下，状态拉满！'
  ];
  const CALM_LINES = [
    '深呼吸，你已经准备好了。',
    '错题不怕，每道都是加分机会。',
    '相信自己，你会闪闪发光。'
  ];

  // v7.2：交互音效统一委托给全局音频引擎 window.__QIMO_AUDIO__（内置全局静音判定），引擎缺席时回退轻量 WebAudio 提示音
  function playStarChime() {
    const audio = window.__QIMO_AUDIO__;
    if (audio && typeof audio.play === 'function') {
      if (audio.isMuted && audio.isMuted()) return;
      try { audio.play('pet_poke'); return; } catch {}
    }
    try {
      const ctx = new (window.AudioContext || window.webkitAudioContext)();
      const t0 = ctx.currentTime;
      const osc = ctx.createOscillator(), g = ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(880, t0);
      osc.frequency.exponentialRampToValueAtTime(1318.5, t0 + 0.14);
      g.gain.setValueAtTime(0.055, t0); g.gain.exponentialRampToValueAtTime(0.0008, t0 + 0.22);
      osc.connect(g).connect(ctx.destination);
      osc.start(t0); osc.stop(t0 + 0.24);
    } catch {}
  }

  function playMoodSfx(mood) {
    const audio = window.__QIMO_AUDIO__;
    if (!audio || typeof audio.play !== 'function') return;
    if (audio.isMuted && audio.isMuted()) return;
    const event = mood === 'celebrate' ? 'pet_celebrate' : mood === 'cheer' ? 'pet_cheer' : mood === 'study' ? 'pet_study' : '';
    if (event) { try { audio.play(event); } catch {} }
  }

  function autoPetContext(snap) {
    if (petLineOverride) return { mood: petMood, text: petLineOverride };
    if (snap.overallPct >= 80) return { mood: 'celebrate', text: pickPetLine('celebrate', '相信自己，你会闪闪发光。') };
    if (screen === 'tarot') return { mood: 'cheer', text: `创意工坊已覆盖 ${snap.covCount}/${snap.chTotal} 章，${pickPetLine('cheer', '继续闯关～')}` };
    if (screen === 'mfocus') return { mood: 'study', text: `老师重点已背 ${snap.reciteDoneCount}/${snap.reciteTotal} 条，右滑标已背熟！` };
    if (snap.missedCount > 0) return { mood: 'study', text: `错题不怕，还剩 ${snap.missedCount} 道都是加分机会！` };
    return { mood: 'idle', text: pickPetLine('greetings', `老师重点已背 ${snap.reciteDoneCount}/${snap.reciteTotal} 条，深呼吸，你已经准备好了。`) };
  }

  function setPetReaction(mood, line, durationMs = 4200) {
    petMood = mood;
    petLineOverride = line;
    playMoodSfx(mood);
    const dock = by('starpet-dock');
    if (dock) dock.classList.add('bubble-open');
    clearTimeout(petOverrideTimer);
    petOverrideTimer = setTimeout(() => {
      petLineOverride = '';
      const d = by('starpet-dock'), ql = by('starpet-quest-list');
      if (d && (!ql || ql.hidden)) d.classList.remove('bubble-open');
      syncPetUI();
    }, durationMs);
    const av = by('starpet-avatar-btn');
    if (av) {
      av.classList.remove('boing');
      void av.offsetWidth;
      av.classList.add('boing');
    }
    syncPetUI();
  }
  window.__QIMO_PET_SAY__ = setPetReaction;

  function buildQuestRows(snap, onNavigate) {
    const frag = document.createDocumentFragment();
    const rows = [
      ['🔥 老师重点记背', `${snap.reciteDoneCount} / ${snap.reciteTotal}`, () => { selectPage(narrow.matches ? 'mfocus' : 'cram'); }],
      ['🎮 创意工坊覆盖', `${snap.covCount} / ${snap.chTotal} 章`, () => { selectPage('tarot'); }],
      ['🃏 冲刺闪卡掌握', `${snap.cardKnown} / ${snap.cardTotal} 张`, () => { selectPage('cards'); }],
      ['🛡️ 待清错题排雷', snap.missedCount ? `剩 ${snap.missedCount} 道` : '已清零 ✓', () => { selectPage(snap.missedCount ? 'memory' : 'quiz'); }]
    ];
    for (const [label, val, go] of rows) {
      const btn = document.createElement('button');
      btn.type = 'button'; btn.className = 'starpet-quest-item';
      btn.append(node('span', label), node('strong', val + ' ›'));
      btn.onclick = () => {
        if (typeof onNavigate === 'function') onNavigate();
        go();
      };
      frag.append(btn);
    }
    return frag;
  }

  function applySavedPetPos() {
    const dock = by('starpet-dock');
    const pos = state?.preferences?.petPos?.value;
    if (!dock || !pos || !Number.isFinite(pos.x) || !Number.isFinite(pos.y)) return;
    const vw = window.innerWidth, vh = window.innerHeight;
    const rect = dock.getBoundingClientRect();
    const left = Math.max(12, Math.min(vw - Math.max(140, rect.width) - 12, (pos.x / 100) * vw));
    const top = Math.max(66, Math.min(vh - Math.max(132, rect.height) - 16, (pos.y / 100) * vh));
    dock.style.left = `${left.toFixed(1)}px`;
    dock.style.top = `${top.toFixed(1)}px`;
    dock.style.right = 'auto';
    dock.style.bottom = 'auto';
    dock.classList.toggle('is-flipped', left < vw * 0.34);
  }

  function syncPetUI() {
    const dock = by('starpet-dock');
    const art = petArt();
    const pName = activePetName();
    const pSym = activePetSymbol();
    const snap = computeTaskSnapshot();
    const ctx = autoPetContext(snap);

    if (dock) {
      const collapsed = state?.preferences?.petCollapsed?.value === true;
      dock.classList.toggle('is-collapsed', collapsed);
      dock.dataset.mood = ctx.mood || 'idle';
      const img = by('starpet-img');
      const poseSrc = art[ctx.mood] || art.idle || '';
      if (img && poseSrc) { img.src = poseSrc; img.alt = `${pName} 伴学桌宠`; }
      const tag = by('starpet-status-tag');
      const shortPet = pName.split('·')[0].trim();
      if (tag) tag.textContent = `${pSym} ${shortPet} · ${snap.overallPct}%`;
      for (const dot of dock.querySelectorAll('.starpet-orb-dot')) dot.textContent = pSym;
      const sp = by('starpet-speech');
      if (sp) sp.textContent = ctx.text;
      const pf = by('starpet-prog-fill');
      if (pf) pf.style.width = `${Math.max(8, snap.overallPct)}%`;
      const ql = by('starpet-quest-list');
      if (ql && !ql.hidden) ql.replaceChildren(buildQuestRows(snap));
    }

    const pill = by('m-topbar-pet');
    if (pill) {
      const im = pill.querySelector('img');
      const poseSrc = art[ctx.mood] || art.idle || '';
      if (im && poseSrc) { im.src = poseSrc; im.alt = pName; }
      const sp = pill.querySelector('.m-topbar-pet-pct');
      if (sp) sp.textContent = `${snap.overallPct}%`;
    }
    syncThemeButtonCopy();
  }
  window.__QIMO_SYNC_PET__ = syncPetUI;

  function syncThemeButtonCopy() {
    const btn = by('theme');
    const dark = document.documentElement.dataset.theme === 'dark';
    try { window.QimoAndroid?.setSystemBarTheme?.(dark); } catch {}
    if (!btn) return;
    const labelText = dark ? '日间' : '暗夜';
    const txtNodes = [...btn.childNodes].filter(n => n.nodeType === 3);
    if (txtNodes.length) {
      txtNodes[txtNodes.length - 1].textContent = labelText;
      for (let i = 0; i < txtNodes.length - 1; i++) txtNodes[i].textContent = '';
    } else if (btn.querySelector('.ui-art-icon,img,svg')) {
      btn.append(document.createTextNode(labelText));
    } else {
      btn.textContent = labelText;
    }
  }

  function ensureMobileTopbarPet() {
    if (by('m-topbar-pet')) return;
    const bar = by('topbar');
    if (!bar) return;
    const btn = document.createElement('button');
    btn.type = 'button'; btn.id = 'm-topbar-pet'; btn.className = 'm-topbar-pet';
    btn.setAttribute('aria-label', '打开伴学桌宠与护考进度');
    const crop = node('span', '', 'm-topbar-pet-crop');
    const im = document.createElement('img'); im.alt = activePetName();
    crop.append(im);
    const sp = node('span', '0%', 'm-topbar-pet-pct');
    btn.append(crop, sp);
    btn.onclick = () => openMobileSheet('pet');
    const tools = bar.querySelector('.bar-end') || bar;
    tools.append(btn);
  }

  function initStarPetEvents() {
    const dock = by('starpet-dock');
    const av = by('starpet-avatar-btn');
    const colBtn = by('starpet-collapse-btn');
    const tBtn = by('starpet-tasks-toggle');
    const ql = by('starpet-quest-list');

    if (av && dock) {
      let dragging = false, moved = false, startX = 0, startY = 0, origLeft = 0, origTop = 0, lastX = 0, lastTrailAt = 0;

      av.addEventListener('pointerdown', (e) => {
        if (e.button !== 0) return;
        const r = dock.getBoundingClientRect();
        dragging = true; moved = false;
        startX = e.clientX; startY = e.clientY; lastX = e.clientX;
        origLeft = r.left; origTop = r.top;
        try { av.setPointerCapture(e.pointerId); } catch {}
      });

      av.addEventListener('pointermove', (e) => {
        if (!dragging) return;
        const dx = e.clientX - startX, dy = e.clientY - startY;
        if (!moved && Math.hypot(dx, dy) > 6) {
          moved = true;
          dock.classList.add('is-dragging');
          setPetReaction('cheer', '嗖——我要起飞了，你呢？', 8000);
        }
        if (!moved) return;
        const vw = window.innerWidth, vh = window.innerHeight;
        const r = dock.getBoundingClientRect();
        const nx = Math.max(8, Math.min(vw - r.width - 8, origLeft + dx));
        const ny = Math.max(62, Math.min(vh - r.height - 12, origTop + dy));
        dock.style.left = `${nx.toFixed(1)}px`;
        dock.style.top = `${ny.toFixed(1)}px`;
        dock.style.right = 'auto';
        dock.style.bottom = 'auto';
        dock.classList.toggle('is-flipped', nx < vw * 0.34);

        const vx = e.clientX - lastX;
        lastX = e.clientX;
        const tilt = Math.max(-18, Math.min(18, vx * 0.65));
        av.style.transform = `rotate(${tilt.toFixed(1)}deg) scale(1.06)`;
        const now = performance.now();
        if (now - lastTrailAt > 180) {
          lastTrailAt = now;
          window.__QIMO_VFX__?.playComboBurst?.(1, av);
        }
      });

      const finishDrag = () => {
        if (!dragging) return;
        dragging = false;
        av.style.transform = '';
        dock.classList.remove('is-dragging');
        if (moved) {
          const r = dock.getBoundingClientRect();
          const xPct = Math.round((r.left / Math.max(1, window.innerWidth)) * 1000) / 10;
          const yPct = Math.round((r.top / Math.max(1, window.innerHeight)) * 1000) / 10;
          if (typeof change === 'function') change('preferences', 'petPos', { value: { x: xPct, y: yPct } });
          playStarChime();
          setPetReaction('idle', '落地了～继续加油哦！', 3400);
          return;
        }
        // Short click -> uncollapse or playful poke
        if (dock.classList.contains('is-collapsed')) {
          if (typeof change === 'function') change('preferences', 'petCollapsed', { value: false });
          syncPetUI();
          playStarChime();
          return;
        }
        petPokeCount++;
        const customPokes = activePet()?.lines?.pokes;
        let m, txt;
        if (Array.isArray(customPokes) && customPokes.length) {
          const moods = ['cheer', 'study', 'idle', 'cheer'];
          m = moods[petPokeCount % moods.length];
          txt = customPokes[petPokeCount % customPokes.length];
        } else {
          [m, txt] = POKE_LINES[petPokeCount % POKE_LINES.length];
        }
        playStarChime();
        setPetReaction(m, txt, 4200);
      };
      av.addEventListener('pointerup', finishDrag);
      av.addEventListener('pointercancel', finishDrag);
    }

    const swBtn = by('starpet-switch-btn');
    if (swBtn) {
      swBtn.onclick = () => {
        if (typeof window.__QIMO_OPEN_APPEARANCE_STUDIO__ === 'function') {
          window.__QIMO_OPEN_APPEARANCE_STUDIO__('pets');
        }
      };
    }
    if (colBtn) {
      colBtn.onclick = () => {
        if (typeof change === 'function') change('preferences', 'petCollapsed', { value: true });
        syncPetUI();
      };
    }
    if (tBtn && ql) {
      tBtn.onclick = () => {
        ql.hidden = !ql.hidden;
        tBtn.setAttribute('aria-expanded', String(!ql.hidden));
        if (dock) dock.classList.toggle('bubble-open', !ql.hidden);
        if (!ql.hidden) ql.replaceChildren(buildQuestRows(computeTaskSnapshot()));
      };
    }
    applySavedPetPos();
    window.addEventListener('resize', () => { applySavedPetPos(); syncThemeButtonCopy(); });
  }

  /* ===== B. Mobile Native App Sheet & 4-Tab Bottom Dock ===== */
  function closeMobileSheet() {
    const sh = by('mobile-more-sheet');
    if (sh) sh.hidden = true;
  }

  function openMobileSheet(kind) {
    const sh = by('mobile-more-sheet');
    const host = by('m-sheet-content');
    if (!sh || !host) return;
    host.replaceChildren();
    const snap = computeTaskSnapshot();
    const art = petArt();
    const ctx = autoPetContext(snap);

    if (kind === 'pet') {
      const pName = activePetName();
      const hero = node('div', '', 'm-sheet-pet-hero');
      const im = document.createElement('img'); im.src = art[ctx.mood] || ''; im.alt = pName;
      const meta = node('div');
      meta.append(
        node('h3', `${activePetSymbol()} ${pName} · 护考进度 ${snap.overallPct}%`),
        node('p', ctx.text)
      );
      hero.append(im, meta);
      const qWrap = node('div', '', 'starpet-quest-list');
      qWrap.append(buildQuestRows(snap, closeMobileSheet));
      const switchPetBtn = button('🐾 切换伴学桌宠 / 渐变皮肤', () => {
        closeMobileSheet();
        window.__QIMO_OPEN_APPEARANCE_STUDIO__?.('pets');
      });
      host.append(hero, qWrap, switchPetBtn, button('继续去背书', closeMobileSheet, { className: 'primary' }));
    } else {
      host.append(node('strong', '全书功能与更多工具'));
      const grid = node('div', '', 'm-more-grid');
      const isDark = document.documentElement.dataset.theme === 'dark';
      const themeTile = button(isDark ? '☀️ 切换为日间亮色模式' : '🌙 切换为护眼黑夜模式', () => {
        by('theme')?.click?.();
        syncThemeButtonCopy();
        closeMobileSheet();
      }, { className: 'm-more-tile theme-tile', id: 'm-sheet-theme-toggle' });
      grid.append(themeTile);

      const tiles = [
        ['🎨 皮肤与二次元桌宠工坊', () => { closeMobileSheet(); window.__QIMO_OPEN_APPEARANCE_STUDIO__?.('skins'); }],
        ['✨ 重播入场动画', () => { closeMobileSheet(); window.__QIMO_REPLAY_SPLASH__?.(); }],
        ['📖 详细精读', () => { view = 'full'; selectPage('study'); }],
        ['⚡ 零基础速成', () => { view = 'zero'; selectPage('study'); }],
        ['✦ 问 AI 伴学', () => { closeMobileSheet(); by('ai-open')?.click?.(); }],
        ['🍅 番茄微缩书房', () => { closeMobileSheet(); by('timer-open')?.click?.(); }],
        ['🗺️ 思维导图', () => { selectPage('map'); }],
        ['📌 重点与错题本', () => { selectPage('memory'); }],
        ['🖨️ 导出与打印', () => { selectPage('export'); }],
        ['💾 保存与备份', () => { selectPage('save'); }],
        ['📘 使用说明', () => { selectPage('guide'); }],
        ['⚙️ 阅读与外观设置', () => { closeMobileSheet(); by('settings-open')?.click?.(); }]
      ];
      for (const [lab, act] of tiles) {
        const b = button(lab, () => { closeMobileSheet(); act(); }, { className: 'm-more-tile' });
        grid.append(b);
      }
      host.append(grid);
    }
    sh.hidden = false;
  }

  function syncMobileDock() {
    const dock = by('mobile-app-dock');
    if (!dock) return;
    const activeKey = screen === 'overview' ? 'overview'
      : (screen === 'mfocus' || screen === 'cram' || screen === 'cards') ? 'mfocus'
      : screen === 'tarot' ? 'tarot'
      : (screen === 'quiz' || screen === 'memory') ? 'quiz'
      : 'more';
    for (const btn of dock.querySelectorAll('.m-dock-btn')) {
      if (btn.dataset.mdock === activeKey) btn.setAttribute('aria-current', 'page');
      else btn.removeAttribute('aria-current');
    }
  }

  function initMobileDock() {
    const dock = by('mobile-app-dock');
    const sh = by('mobile-more-sheet');
    if (sh) sh.onclick = (e) => { if (e.target === sh) closeMobileSheet(); };
    if (!dock) return;
    for (const btn of dock.querySelectorAll('.m-dock-btn')) {
      btn.onclick = () => {
        const k = btn.dataset.mdock;
        if (k === 'overview') { selectPage('overview'); window.scrollTo(0, 0); }
        else if (k === 'mfocus') { selectPage('mfocus'); window.scrollTo(0, 0); }
        else if (k === 'tarot') { selectPage('tarot'); window.scrollTo(0, 0); }
        else if (k === 'quiz') { selectPage('quiz'); window.scrollTo(0, 0); }
        else openMobileSheet('more');
      };
    }
  }

  /* ===== C. Mobile Default Landing Screen: "🔥 重点记背" (Swipeable Gesture Cards) ===== */
  let mfMode = 'teacher';
  let mfIdx = 0, mfRevealed = false, mfCrashChIdx = 0;

  function renderMobileFocusPanel(root) {
    const shell = node('section', '', 'mfocus-shell');
    const snap = computeTaskSnapshot();
    const head = node('div', '', 'mfocus-header');
    const tg = node('div', '', 'mfocus-title-group');
    tg.append(
      node('h1', `${course?.course || '期末复习'} · 重点记背`),
      node('span', `老师必考 ${snap.reciteDoneCount}/${snap.reciteTotal} · 工坊覆盖 ${snap.covCount}/${snap.chTotal} 章`, 'mfocus-sub')
    );
    head.append(tg);
    shell.append(head);

    const seg = node('div', '', 'mfocus-seg');
    seg.setAttribute('role', 'tablist');
    for (const [k, lab] of [
      ['teacher', '⭐ 老师必考'],
      ['crash', '⚡ 速成骨架'],
      ['cards', '🃏 冲刺闪卡']
    ]) {
      const sb = button(lab, () => {
        mfMode = k; mfIdx = 0; mfRevealed = false;
        if (typeof render === 'function') render();
      }, { className: 'mfocus-seg-btn', id: 'mfocus-seg-' + k });
      sb.setAttribute('role', 'tab');
      sb.setAttribute('aria-selected', String(mfMode === k));
      seg.append(sb);
    }
    shell.append(seg);

    if (mfMode === 'crash') {
      const chs = (course?.chapters || []).filter(c => c && !c.gallery);
      if (!chs.length) {
        shell.append(node('p', '当前课程暂无章节速成数据。', 'muted'));
        root.append(shell); return;
      }
      const ch = chs[mfCrashChIdx % chs.length];
      const card = node('article', '', 'mfocus-card');
      const top = node('div', '', 'mfocus-card-top');
      top.append(
        node('span', `第 ${(mfCrashChIdx % chs.length) + 1} 章 · 零基础速成`, 'mfocus-badge'),
        node('span', `${(mfCrashChIdx % chs.length) + 1} / ${chs.length}`, 'mfocus-index')
      );
      const list = node('div', '', 'mfocus-crash-list');
      if (ch.crash?.plainHook) {
        const hook = node('div', '', 'mfocus-crash-row');
        hook.append(node('strong', '💡 一句话直觉'), node('span', plain(readableSources(ch.crash.plainHook))));
        list.append(hook);
      }
      for (const rowItem of (ch.crash?.skeleton || []).slice(0, 5)) {
        const r = node('div', '', 'mfocus-crash-row');
        r.append(node('strong', plain(readableSources(rowItem.heading || '核心要点'))), node('span', plain(readableSources(rowItem.core || ''))));
        list.append(r);
      }
      card.append(top, node('h2', plain(readableSources(ch.title || '')), 'mfocus-q'), list);
      const acts = node('div', '', 'mfocus-actions');
      acts.append(
        button('← 上一章', () => { mfCrashChIdx = (mfCrashChIdx - 1 + chs.length) % chs.length; render(); }, { className: 'mfocus-act-btn' }),
        button('进入完整精读', () => { chapterId = ch.id; view = 'zero'; drill = true; selectPage('study'); }, { className: 'mfocus-act-btn reveal' }),
        button('下一章 →', () => { mfCrashChIdx = (mfCrashChIdx + 1) % chs.length; render(); }, { className: 'mfocus-act-btn known' })
      );
      shell.append(card, acts);
      root.append(shell);
      return;
    }

    const deck = mfMode === 'teacher'
      ? buildTeacherReciteDeck()
      : (course?.cards || []).map((c, i) => ({
          id: 'fc-' + (c.id || i),
          rawCard: c,
          badge: '🃏 高频冲刺闪卡',
          isTeacher: false,
          title: plain(readableSources(c.title || '核心考点')),
          answer: plain(readableSources([c.plainLogic, c.reciteItems, c.hint, c.fullAnswer].filter(Boolean).join('\n'))),
          source: plain(readableSources(c.pageLabel || '本课闪卡库')),
          picSrc: ''
        }));

    if (!deck.length) {
      shell.append(node('p', '当前课程暂无记背条目，可先打开创意工坊刷题。', 'muted'));
      root.append(shell); return;
    }

    const item = deck[mfIdx % deck.length];
    const doneSet = new Set(getReciteDone());
    const isDone = mfMode === 'teacher'
      ? doneSet.has(item.id)
      : (item.rawCard && state?.cards?.[item.rawCard.id]?.value === 'known');

    const stage = node('div', '', 'mfocus-deck-stage');
    const nextItem = deck[(mfIdx + 1) % deck.length];
    const backCard = node('div', nextItem && nextItem !== item ? `下一条：${nextItem.title.slice(0, 26)}` : '', 'mfocus-card-back');
    stage.append(backCard);
    const card = node('article', '', 'mfocus-card');
    card.id = 'mfocus-active-card';

    const stampKnown = node('span', '✓ 已背熟', 'mfocus-stamp known');
    const stampAgain = node('span', '↺ 待强化', 'mfocus-stamp again');
    card.append(stampKnown, stampAgain);

    const top = node('div', '', 'mfocus-card-top');
    top.append(
      node('span', item.badge + (isDone ? ' · ✓ 已掌握' : ''), 'mfocus-badge' + (item.isTeacher ? ' teacher' : '')),
      node('span', `${(mfIdx % deck.length) + 1} / ${deck.length}`, 'mfocus-index')
    );

    const bodyWrap = node('div', '', 'mfocus-card-main');
    bodyWrap.append(node('h2', item.title, 'mfocus-q'));
    if (item.picSrc) {
      const im = document.createElement('img'); im.className = 'mfocus-pic'; im.src = item.picSrc; im.alt = '课堂识图原图';
      bodyWrap.append(im);
    }
    if (!mfRevealed) {
      const veil = button('👁 点击揭晓重点答案（先默背 3 秒）', () => {
        mfRevealed = true; if (typeof render === 'function') render();
      }, { className: 'mfocus-veil', id: 'mfocus-reveal-veil' });
      bodyWrap.append(veil);
    } else {
      bodyWrap.append(node('div', item.answer, 'mfocus-answer'));
    }
    card.append(top, bodyWrap, node('div', `出处：${item.source}`, 'mfocus-source'));
    stage.append(card);

    function commitSwipe(isKnown) {
      card.classList.add(isKnown ? 'fly-right' : 'fly-left');
      if (mfMode === 'teacher') {
        markReciteDone(item.id, isKnown);
      } else if (item.rawCard && typeof syncCardToMemory === 'function') {
        syncCardToMemory(item.rawCard, { rating: isKnown ? 'known' : 'again', starred: !isKnown });
      }
      if (isKnown) {
        window.__QIMO_VFX__?.playComboBurst?.(2, card);
        setPetReaction('celebrate', CHEER_WIN_LINES[mfIdx % CHEER_WIN_LINES.length], 3200);
      } else {
        setPetReaction('study', CALM_LINES[1], 3200);
      }
      setTimeout(() => {
        mfIdx = (mfIdx + 1) % deck.length;
        mfRevealed = false;
        if (typeof render === 'function') render();
      }, 240);
    }

    let startX = 0, startY = 0, dx = 0, dragging = false;
    card.addEventListener('pointerdown', (e) => {
      if (e.target.closest('button')) return;
      startX = e.clientX; startY = e.clientY; dx = 0; dragging = true;
      card.classList.add('dragging');
      try { card.setPointerCapture(e.pointerId); } catch {}
    });
    card.addEventListener('pointermove', (e) => {
      if (!dragging) return;
      dx = e.clientX - startX;
      const dy = e.clientY - startY;
      if (Math.abs(dy) > 48 && Math.abs(dx) < 20) return;
      const rot = Math.max(-14, Math.min(14, dx * 0.065));
      card.style.transform = `translate3d(${dx.toFixed(1)}px, ${(Math.abs(dx) * 0.04).toFixed(1)}px, 0) rotate(${rot.toFixed(2)}deg)`;
      const ratio = Math.min(1, Math.abs(dx) / 80);
      stampKnown.style.opacity = dx > 12 ? ratio.toFixed(2) : '0';
      stampAgain.style.opacity = dx < -12 ? ratio.toFixed(2) : '0';
      top.style.opacity = Math.abs(dx) > 12 ? Math.max(0.08, 1 - ratio * 1.25).toFixed(2) : '1';
    });
    const endDrag = () => {
      if (!dragging) return;
      dragging = false;
      card.classList.remove('dragging');
      if (dx > 76) { commitSwipe(true); }
      else if (dx < -76) { commitSwipe(false); }
      else {
        card.style.transform = '';
        stampKnown.style.opacity = '0';
        stampAgain.style.opacity = '0';
        top.style.opacity = '1';
      }
    };
    card.addEventListener('pointerup', endDrag);
    card.addEventListener('pointercancel', endDrag);

    const hint = node('p', '← 左滑标「待强化」 · 点击卡面揭晓 · 右滑标「已背熟」 →', 'mfocus-gesture-hint');
    const acts = node('div', '', 'mfocus-actions');
    acts.append(
      button('↺ 待强化', () => commitSwipe(false), { className: 'mfocus-act-btn again', id: 'mfocus-again-btn' }),
      button(mfRevealed ? '收起答案' : '👁 揭晓答案', () => { mfRevealed = !mfRevealed; render(); }, { className: 'mfocus-act-btn reveal', id: 'mfocus-toggle-ans' }),
      button('✓ 已背熟', () => commitSwipe(true), { className: 'mfocus-act-btn known', id: 'mfocus-known-btn' })
    );

    shell.append(stage, hint, acts);
    root.append(shell);
  }

  window.__QIMO_MOBILE_FOCUS_PANEL__ = renderMobileFocusPanel;

  /* ===== Hook Render, Theme Observer & Auto-Route Mobile/APK Landing ===== */
  ensureMobileTopbarPet();
  initStarPetEvents();
  initMobileDock();

  // Keep mobile topbar theme button copy in sync whenever theme toggles
  new MutationObserver(syncThemeButtonCopy).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

  let lastPetScreen = screen;
  const prevRender = typeof window.render === 'function' ? window.render : null;
  if (prevRender) {
    window.render = function v67Render() {
      prevRender();
      if (screen !== lastPetScreen) {
        lastPetScreen = screen;
        const ql = by('starpet-quest-list'), tb = by('starpet-tasks-toggle');
        if (ql) ql.hidden = true;
        if (tb) tb.setAttribute('aria-expanded', 'false');
      }
      syncPetUI();
      syncMobileDock();
    };
  }

  /* ===== D. Mobile Cinematic Torn-Paper Launch Splash Controller (v6.7.2) ===== */
  let splashExitTimer = 0, splashHideTimer = 0;

  function dismissMobileSplash(immediate = false) {
    const el = by('m-launch-splash');
    if (!el || el.hidden) return;
    clearTimeout(splashExitTimer);
    clearTimeout(splashHideTimer);
    if (immediate) {
      el.classList.remove('is-active', 'is-leaving');
      el.hidden = true;
      return;
    }
    el.classList.add('is-leaving');
    splashHideTimer = setTimeout(() => {
      el.hidden = true;
      el.classList.remove('is-active', 'is-leaving');
    }, 460);
  }

  function playMobileLaunchSplash(forceReplay = false) {
    const el = by('m-launch-splash');
    if (!el) return false;
    const isMob = Boolean(window.QimoAndroid) || (typeof narrow !== 'undefined' && narrow.matches);
    if (!isMob && !forceReplay) return false;
    const sa = (window.__QIMO_THEME_BUNDLE__ || course?.themeBundle || {}).studioArt || {};
    const imgL = by('m-splash-img-light');
    const imgD = by('m-splash-img-dark');
    if (imgL && sa.hero_torn_banner_light) imgL.src = sa.hero_torn_banner_light;
    if (imgD && (sa.hero_torn_banner_dark || sa.hero_torn_banner_light)) {
      imgD.src = sa.hero_torn_banner_dark || sa.hero_torn_banner_light;
    }
    const meta = (typeof window.__QIMO_DISCIPLINE_META__ === 'function') ? window.__QIMO_DISCIPLINE_META__() : {};
    const courseName = plain(course?.course || '期末复习总册');
    const courseSub = plain(readableSources(course?.subtitle || course?.scope || '')).trim();
    const brandEl = by('m-splash-brand-txt');
    const wm = by('m-splash-wordmark');
    const vol = by('m-splash-vol');
    const titleEl = by('m-splash-course');
    const subEl = by('m-splash-sub');
    const pillEl = by('m-splash-pill');
    if (brandEl) brandEl.textContent = `FINAL EXAM STUDIO · ${meta.name || '学科专属总册'}`;
    if (wm) wm.textContent = meta.enSeries || 'CURATED EDITION';
    if (vol) vol.textContent = `${meta.name || 'FINAL EXAM STUDIO'} · ${meta.volTag || 'EDITION'}`;
    if (titleEl) titleEl.textContent = courseName;
    if (subEl) {
      const preferredSub = (meta.id && meta.id !== 'editorial' && meta.subtitle) ? meta.subtitle : (courseSub || meta.subtitle || '离线液态玻璃伴学总册');
      subEl.textContent = preferredSub.length > 48 ? preferredSub.slice(0, 47) + '…' : preferredSub;
    }
    if (pillEl) {
      const dateStr = (typeof state !== 'undefined' && state?.preferences?.examDate?.value) ?? course?.examDate ?? '';
      const timeStr = (typeof state !== 'undefined' && state?.preferences?.examTime?.value) || '';
      const dl = (typeof examDeadline === 'function') ? examDeadline(dateStr, timeStr) : null;
      const snap = computeTaskSnapshot();
      const shortName = courseName.length > 10 ? courseName.slice(0, 10) + '…' : courseName;
      if (dl !== null && dl > Date.now()) {
        const days = Math.max(1, Math.ceil((dl - Date.now()) / 86400000));
        pillEl.textContent = `✦ ${shortName} · 距开考剩 ${days} 天`;
      } else if (snap.overallPct > 0) {
        pillEl.textContent = `✦ ${shortName} · 已掌握 ${snap.overallPct}%`;
      } else {
        pillEl.textContent = `✦ ${shortName} · ${snap.chTotal} 章考点已就绪`;
      }
    }

    clearTimeout(splashExitTimer);
    clearTimeout(splashHideTimer);
    el.classList.remove('is-active', 'is-leaving');
    el.hidden = false;
    void el.offsetWidth;
    el.classList.add('is-active');

    const skipBtn = by('m-splash-skip');
    if (skipBtn) skipBtn.onclick = (e) => { e.stopPropagation(); dismissMobileSplash(false); };
    el.onclick = (e) => { if (e.target.closest('button')) return; dismissMobileSplash(false); };

    const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
    splashExitTimer = setTimeout(() => dismissMobileSplash(false), reduced ? 480 : 1860);
    return true;
  }
  window.__QIMO_REPLAY_SPLASH__ = () => playMobileLaunchSplash(true);
  window.__QIMO_DISMISS_SPLASH__ = dismissMobileSplash;

  const isMobileRuntime = Boolean(window.QimoAndroid) || (typeof narrow !== 'undefined' && narrow.matches);
  syncPetUI();
  syncMobileDock();
  if (isMobileRuntime) playMobileLaunchSplash(false);
})();
"""
