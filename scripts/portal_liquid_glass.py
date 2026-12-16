"""Liquid Glass optical surfaces, GlassSlideToConfirm track, and Chinese editorial reading typography."""

JS = r"""
function glassSlideToConfirm({
  id='',
  label='向右滑动确认',
  pendingLabel='正在处理…',
  successLabel='已完成',
  errorLabel='未完成，向右滑动重试',
  variant='accent',
  resetAfter=0,
  disabled=false,
  onConfirm
}) {
  const track=node('div','','lg-slide');
  track.dataset.variant=variant;
  track.dataset.state=disabled?'disabled':'idle';
  const fill=node('div','','lg-slide-fill');
  const caption=node('span',label,'lg-slide-label');
  caption.setAttribute('aria-live','polite');
  const thumb=document.createElement('button');
  thumb.type='button';
  thumb.className='lg-slide-thumb';
  if (id) thumb.id=id;
  thumb.disabled=disabled;
  thumb.setAttribute('aria-label',label);
  const iconWrap=node('span','','lg-slide-icon');
  iconWrap.setAttribute('aria-hidden','true');
  iconWrap.innerHTML='<svg viewBox="0 0 24 24" class="glyph lg-chevron"><path d="M5 12h13M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    +'<svg viewBox="0 0 24 24" class="glyph lg-check"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  thumb.append(iconWrap);
  track.append(fill,thumb,caption);

  let dragging=false, startX=0, maxTravel=0, progress=0, lastX=0, lastTime=0, velocity=0, busy=false, resetTimer=0;

  function setProgress(ratio, stretch=1) {
    progress=Math.min(1,Math.max(0,ratio));
    const px=progress*maxTravel;
    track.style.setProperty('--lg-progress',progress.toFixed(4));
    track.style.setProperty('--lg-x',px.toFixed(1)+'px');
    track.style.setProperty('--lg-stretch',stretch.toFixed(3));
  }

  function resetTrack() {
    clearTimeout(resetTimer);
    busy=false;
    dragging=false;
    track.dataset.state=thumb.disabled?'disabled':'idle';
    caption.textContent=label;
    thumb.setAttribute('aria-label',label);
    maxTravel=Math.max(0,track.clientWidth-thumb.offsetWidth-8);
    setProgress(0,1);
  }

  async function triggerConfirm() {
    if (busy||thumb.disabled) return;
    busy=true;
    dragging=false;
    maxTravel=Math.max(0,track.clientWidth-thumb.offsetWidth-8);
    setProgress(1,1);
    track.dataset.state='pending';
    caption.textContent=pendingLabel;
    try {
      await Promise.resolve(onConfirm?.());
      track.dataset.state='success';
      caption.textContent=successLabel;
      thumb.setAttribute('aria-label',successLabel);
      if (resetAfter>0) {
        clearTimeout(resetTimer);
        resetTimer=setTimeout(()=>{if (track.isConnected) resetTrack();},resetAfter);
      } else {
        busy=false;
      }
    } catch (err) {
      busy=false;
      track.dataset.state='error';
      caption.textContent=err?.message||errorLabel;
      setProgress(0,1);
    }
  }

  thumb.addEventListener('pointerdown',event=>{
    if (busy||thumb.disabled||event.button!==0) return;
    if (track.dataset.state==='success'&&!resetAfter) {resetTrack();}
    maxTravel=Math.max(1,track.clientWidth-thumb.offsetWidth-8);
    dragging=true;
    startX=event.clientX-progress*maxTravel;
    lastX=event.clientX;
    lastTime=performance.now();
    velocity=0;
    track.dataset.state='dragging';
    thumb.setPointerCapture(event.pointerId);
    event.preventDefault();
  });

  thumb.addEventListener('pointermove',event=>{
    if (!dragging) return;
    const now=performance.now(), dt=Math.max(1,now-lastTime);
    velocity=(event.clientX-lastX)/dt;
    lastX=event.clientX;lastTime=now;
    const raw=(event.clientX-startX)/maxTravel;
    const clamped=raw<0?Math.max(-0.04,raw*0.18):Math.min(1,raw);
    const stretch=1+Math.min(0.11,Math.abs(velocity)*0.045);
    setProgress(Math.max(0,clamped),stretch);
    if (clamped>=0.86) {
      try {thumb.releasePointerCapture(event.pointerId);} catch {}
      void triggerConfirm();
    }
  });

  function releaseDrag() {
    if (!dragging) return;
    dragging=false;
    if (progress>=0.84) {
      void triggerConfirm();
    } else {
      track.dataset.state='springback';
      setProgress(0,1);
      setTimeout(()=>{if (track.dataset.state==='springback') track.dataset.state='idle';},320);
    }
  }
  for (const type of ['pointerup','pointercancel','lostpointercapture']) {
    thumb.addEventListener(type,releaseDrag);
  }

  // Keyboard & assistive click accessibility: Enter / Space / click confirms deliberately
  thumb.addEventListener('keydown',event=>{
    if (busy||thumb.disabled) return;
    if (event.key==='Enter'||event.key===' '||event.key==='ArrowRight') {
      event.preventDefault();
      void triggerConfirm();
    }
  });
  thumb.addEventListener('click',event=>{
    // Respond to synthetic/keyboard clicks (detail === 0) or direct accessibility activation
    if (!busy&&!thumb.disabled&&event.detail===0) {
      void triggerConfirm();
    }
  });

  return Object.assign(track,{confirm:triggerConfirm,reset:resetTrack});
}
"""

CSS = r"""
/* === Liquid Glass Optical Layer (Specular Fresnel Rim + Spring Physics, preserving Style C #FAF8F5 & #0B0D12) === */
:root{
  --lg-specular:inset 0 1.5px 0 rgba(255,255,255,.92),inset 1px 0 0 rgba(255,255,255,.58);
  --lg-ambient:0 16px 38px -12px rgba(20,23,31,.16),0 3px 10px -2px rgba(20,23,31,.07);
  --lg-border:color-mix(in srgb,var(--line) 68%,#ffffff 32%);
  --lg-pill-bg:color-mix(in srgb,#FFFFFF 66%,transparent);
  --lg-sheet-bg:color-mix(in srgb,#FFFFFF 68%,transparent);
}
:root[data-theme=dark]{
  --lg-specular:inset 0 1.5px 0 rgba(255,255,255,.20),inset 1px 0 0 rgba(255,255,255,.10);
  --lg-ambient:0 18px 42px -12px rgba(0,0,0,.65),0 0 0 1px rgba(255,255,255,.11);
  --lg-border:rgba(255,255,255,.16);
  --lg-pill-bg:color-mix(in srgb,#161B26 66%,transparent);
  --lg-sheet-bg:color-mix(in srgb,#161B26 70%,transparent);
}

/* Specular rim on floating & glass surfaces */
#topbar{
  box-shadow:inset 0 -1px 0 var(--glass-ring),0 4px 20px -10px rgba(20,23,31,.07);
}
:is(#annotation-tools,#highlight-selection,#save-result,#undo-toast,.tool-panel,#command-palette,#lightbox,#manual-copy-dialog){
  background:var(--lg-sheet-bg);
  border-color:var(--lg-border);
  box-shadow:var(--lg-specular),var(--lg-ambient);
  backdrop-filter:blur(26px) saturate(175%);
  -webkit-backdrop-filter:blur(26px) saturate(175%);
}
#ai-drawer{
  box-shadow:inset 1px 0 0 rgba(255,255,255,.55),var(--shadow);
}
:root[data-theme=dark] #ai-drawer{
  box-shadow:inset 1px 0 0 rgba(255,255,255,.09),var(--shadow);
}
.exam-planner[data-scheduled=true],.quiz-progress-dock{
  background:var(--lg-pill-bg);
  border-color:var(--lg-border);
  box-shadow:var(--lg-specular),var(--shadow);
  backdrop-filter:blur(18px) saturate(145%);
  -webkit-backdrop-filter:blur(18px) saturate(145%);
}

/* Travel (GlassTabs) segmented lens feel */
:is(.tabs,.module-switch,.entry-choices){
  background:color-mix(in srgb,var(--sub) 84%,transparent);
  border:1px solid var(--lg-border);
  box-shadow:inset 0 1px 2px rgba(20,23,31,.05);
  backdrop-filter:blur(12px);
  -webkit-backdrop-filter:blur(12px);
}
:is(.tabs button[aria-pressed=true],.module-switch [aria-pressed=true],.entry-choice:has(input:checked)){
  background:color-mix(in srgb,var(--surface) 94%,transparent);
  box-shadow:var(--lg-specular),0 2px 8px -2px rgba(20,23,31,.10),0 0 0 1px rgba(29,78,216,.16);
}
:root[data-theme=dark] :is(.tabs button[aria-pressed=true],.module-switch [aria-pressed=true],.entry-choice:has(input:checked)){
  background:color-mix(in srgb,#1E2536 92%,transparent);
  box-shadow:var(--lg-specular),0 2px 10px -2px rgba(0,0,0,.45),0 0 0 1px rgba(122,169,255,.28);
}

/* Natural tactile press & spring physics (modern-web-guidance: natural-interactions & animate-to-from-top-layer) */
@media(prefers-reduced-motion:no-preference){
  :where(button):not(:disabled){
    transition:transform 150ms ease-out,box-shadow 160ms ease-out,border-color 150ms ease-out;
    transition:transform 220ms linear(0, 0.45 15%, 1.06 38%, 0.98 62%, 1),box-shadow 160ms ease-out,border-color 150ms ease-out;
  }
  :where(button):not(:disabled):not(.lg-slide-thumb):active{
    transform:scale(0.975);
  }
  dialog{
    opacity:0;
    transform:scale(0.985);
    transition-property:opacity,transform,display,overlay;
    transition-duration:140ms;
    transition-timing-function:cubic-bezier(0.22,1,0.36,1);
    transition-behavior:allow-discrete;
  }
  dialog[open]{
    opacity:1;
    transform:scale(1);
    @starting-style{
      opacity:0;
      transform:scale(0.985);
    }
  }
}
.tool-switch{cursor:pointer;padding:2px 0}
.tool-switch input[type=checkbox]{width:17px;height:17px;margin:0;flex:none;cursor:pointer}

/* === GlassSlideToConfirm Component (inspired by liquidglass.onemorethink.dev/docs/slide-to-confirm) === */
.lg-slide{
  --lg-x:0px;
  --lg-progress:0;
  --lg-stretch:1;
  --lg-fill:var(--accent-fill);
  --lg-tint:var(--wash);
  position:relative;
  display:flex;
  align-items:center;
  inline-size:min(100%,21.5rem);
  block-size:50px;
  padding:4px;
  border-radius:999px;
  border:1px solid var(--lg-border);
  background:color-mix(in srgb,var(--sub) 78%,transparent);
  box-shadow:var(--lg-specular),inset 0 2px 5px rgba(20,23,31,.06),var(--shadow-soft);
  backdrop-filter:blur(18px) saturate(150%);
  -webkit-backdrop-filter:blur(18px) saturate(150%);
  overflow:hidden;
  user-select:none;
  touch-action:pan-y;
}
.lg-slide[data-variant=danger]{
  --lg-fill:var(--red);
  --lg-tint:var(--red-bg);
}
:root[data-theme=dark] .lg-slide[data-variant=danger]{
  --lg-fill:#DC2626;
}
.lg-slide[data-state=disabled]{opacity:.52;pointer-events:none}
.lg-slide-fill{
  position:absolute;
  inset:3px auto 3px 3px;
  inline-size:calc(42px + var(--lg-x));
  max-inline-size:calc(100% - 6px);
  border-radius:999px;
  background:linear-gradient(90deg,color-mix(in srgb,var(--lg-fill) 20%,transparent),color-mix(in srgb,var(--lg-fill) 36%,transparent));
  opacity:calc(0.18 + var(--lg-progress) * 0.82);
  pointer-events:none;
}
.lg-slide[data-state=success] .lg-slide-fill{
  inline-size:calc(100% - 6px);
  background:var(--lg-fill);
  opacity:1;
}
.lg-slide-label{
  position:relative;
  z-index:1;
  flex:1;
  text-align:center;
  padding-inline:50px 18px;
  font:650 .9rem/1.2 var(--font-sans);
  color:var(--ink-2);
  letter-spacing:.01em;
  pointer-events:none;
}
@media(prefers-reduced-motion:no-preference){
  .lg-slide[data-state=idle] .lg-slide-label{
    background:linear-gradient(105deg,var(--ink-2) 35%,var(--link) 50%,var(--ink-2) 65%);
    background-size:220% 100%;
    -webkit-background-clip:text;
    background-clip:text;
    color:transparent;
    animation:lg-shimmer 3.6s ease-in-out infinite;
  }
  @keyframes lg-shimmer{
    0%,100%{background-position:130% 50%}
    50%{background-position:-30% 50%}
  }
}
.lg-slide[data-state=success] .lg-slide-label{
  color:#FFFFFF;
  background:none;
  -webkit-text-fill-color:#FFFFFF;
  padding-inline:16px 46px;
}
.lg-slide-thumb{
  position:absolute;
  inset-block-start:3px;
  inset-inline-start:3px;
  z-index:2;
  inline-size:42px;
  block-size:42px;
  min-height:42px;
  padding:0;
  border-radius:999px;
  display:grid;
  place-items:center;
  color:var(--link);
  background:color-mix(in srgb,#FFFFFF 90%,transparent);
  border:1px solid rgba(255,255,255,.95);
  box-shadow:inset 0 1.5px 1px rgba(255,255,255,.98),0 4px 14px -2px rgba(20,23,31,.22),0 0 0 1px rgba(20,23,31,.08);
  backdrop-filter:blur(14px) saturate(165%);
  -webkit-backdrop-filter:blur(14px) saturate(165%);
  transform:translate3d(var(--lg-x),0,0) scaleX(var(--lg-stretch));
  cursor:grab;
  touch-action:none;
}
:root[data-theme=dark] .lg-slide-thumb{
  color:#E2E8F0;
  background:color-mix(in srgb,#252D40 82%,transparent);
  border-color:rgba(255,255,255,.26);
  box-shadow:inset 0 1px 1px rgba(255,255,255,.28),0 4px 14px -2px rgba(0,0,0,.55);
}
.lg-slide[data-variant=danger] .lg-slide-thumb{color:var(--red)}
.lg-slide[data-state=dragging] .lg-slide-thumb{
  cursor:grabbing;
  background:color-mix(in srgb,#FFFFFF 58%,transparent);
  box-shadow:inset 0 1.5px 2px rgba(255,255,255,.98),0 8px 22px -4px rgba(29,78,216,.28);
}
:root[data-theme=dark] .lg-slide[data-state=dragging] .lg-slide-thumb{
  background:color-mix(in srgb,#334155 62%,transparent);
}
.lg-slide[data-state=springback] .lg-slide-thumb,
.lg-slide[data-state=springback] .lg-slide-fill{
  transition:transform 320ms ease-out,inline-size 320ms ease-out,opacity 240ms ease-out;
  transition:transform 360ms linear(0, 0.55 18%, 1.07 44%, 0.98 68%, 1),inline-size 360ms linear(0, 0.55 18%, 1.07 44%, 0.98 68%, 1),opacity 240ms ease-out;
}
.lg-slide[data-state=success] .lg-slide-thumb{
  background:#FFFFFF;
  color:var(--lg-fill);
  border-color:#FFFFFF;
  cursor:default;
}
:root[data-theme=dark] .lg-slide[data-state=success] .lg-slide-thumb{
  background:#F8FAFC;
  color:#1E3A8A;
}
.lg-slide .lg-check{display:none}
.lg-slide[data-state=success] .lg-chevron{display:none}
.lg-slide[data-state=success] .lg-check{display:block}

/* === Chinese Editorial Reading Typography (optional 2em first-line indent & Songti book prose) === */
:root[data-zh-indent=true] #work .reading article>p:not(.muted):not(.study-hook),
:root[data-zh-indent=true] #work .reading .guided-split>div>p:not(.muted):not(.study-hook){
  text-indent:2em;
  text-align:justify;
}
:root[data-zh-serif=true] #work .reading{
  font-family:var(--font-serif);
}
@container (max-width:740px){
  .guided-split{grid-template-columns:minmax(0,1fr)}
}
.reading article>.between{margin-bottom:4px}

/* === Export Workshop Format Grid === */
.export-format-grid{
  display:grid;
  grid-template-columns:repeat(auto-fit,minmax(168px,1fr));
  gap:10px;
}
.export-format-btn{
  display:grid;
  justify-items:start;
  align-content:center;
  gap:3px;
  text-align:start;
  padding:11px 14px;
  border-radius:12px;
  background:var(--surface);
  border:1px solid var(--line);
  box-shadow:var(--shadow-soft);
}
.export-format-btn strong{font-size:.95rem;color:var(--ink)}
.export-format-btn small{font-size:.78rem;color:var(--muted);font-weight:400}
.export-format-btn.primary strong,.export-format-btn.primary small{color:#FFFFFF}
.export-format-btn.primary{background:var(--accent-fill);border-color:transparent}
"""
