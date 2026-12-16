"""v6.4 3A Cinema-Grade VFX Engine:
- ACES Filmic Volumetric Golden God-Rays (WebGL2 GLSL) + 3-Layer Layered Sparks/Bokeh
- Apple Card / SSR 3D Physical Perspective Holographic Gold-Foil Shader
- 3D Pearl-Glaze & Brushed-Brass Gacha Capsule Crack + Anamorphic Lens Flare + Diamond Gem Shards
- 3-Layer High-Contrast Wax Seal Shockwave + 3D Tumbling Metallic Gold Foil
- @property Conic-Gradient Fever Energy Rim + High-Contrast 4-Point Star Flares
100% offline, zero external deps, strict hash-CSP compliant.
"""

BODY = """
<div id="qimo-vfx-overlay" class="vfx-overlay" hidden aria-hidden="true">
  <canvas id="qimo-vfx-gl" class="vfx-layer"></canvas>
  <canvas id="qimo-vfx-2d" class="vfx-layer"></canvas>
  <div id="qimo-vfx-card-stage" class="vfx-card-stage" hidden>
    <div id="qimo-vfx-card-3d" class="vfx-card-3d">
      <div class="vfx-card-face vfx-card-back"><img id="qimo-vfx-back-img" alt=""></div>
      <div class="vfx-card-face vfx-card-front"><img id="qimo-vfx-front-img" alt=""><div class="holo-foil-layer"></div></div>
    </div>
    <p id="qimo-vfx-card-caption" class="vfx-card-caption"></p>
  </div>
  <span class="vfx-skip-hint">轻点任意处跳过过场</span>
</div>
<canvas id="qimo-vfx-burst" class="vfx-burst-canvas" aria-hidden="true"></canvas>
"""

CSS = """
/* ===== 1. Fullscreen 3A Cinema VFX Overlay (Deep Vignette, Zero Underlying Bleed-Through) ===== */
.vfx-overlay{
  position:fixed;inset:0;z-index:9999;overflow:hidden;cursor:pointer;
  background:radial-gradient(circle at 50% 48%,rgba(24,17,8,.84) 0%,rgba(6,8,15,.96) 64%,rgba(2,3,7,.995) 100%);
  backdrop-filter:blur(12px) saturate(.55);-webkit-backdrop-filter:blur(12px) saturate(.55);
  opacity:0;transition:opacity .24s ease;
}
.vfx-overlay.active{opacity:1}
.vfx-overlay[hidden]{display:none!important}
.vfx-overlay.vfx-shake{animation:vfx-cam-shake .36s cubic-bezier(.36,.07,.19,.97)}
@keyframes vfx-cam-shake{
  0%,100%{transform:translate3d(0,0,0)}
  15%{transform:translate3d(-6px,-4px,0) rotate(-.35deg)}
  35%{transform:translate3d(6px,4px,0) rotate(.35deg)}
  55%{transform:translate3d(-4px,3px,0)}
  75%{transform:translate3d(3px,-2px,0)}
}
.vfx-layer{position:absolute;inset:0;width:100%;height:100%;display:block;pointer-events:none}
.vfx-burst-canvas{position:fixed;inset:0;width:100%;height:100%;z-index:9990;pointer-events:none}
.vfx-skip-hint{
  position:absolute;right:24px;bottom:22px;z-index:6;padding:6px 14px;border-radius:999px;
  font-size:.75rem;letter-spacing:.08em;color:rgba(248,234,200,.76);
  background:rgba(12,15,24,.72);border:1px solid rgba(235,198,122,.36);backdrop-filter:blur(8px);
}

/* 3D Summon Card Showcase with True Depth Tilt & Metallic Rim */
.vfx-card-stage{
  position:absolute;inset:0;z-index:4;display:grid;place-items:center;align-content:center;gap:22px;
  perspective:1050px;pointer-events:none;
}
.vfx-card-stage[hidden]{display:none!important}
.vfx-card-3d{
  position:relative;width:min(264px,58vw);aspect-ratio:2/3;transform-style:preserve-3d;
  transform:scale(.40) rotateX(18deg) rotateY(0deg) translateY(56px);opacity:0;
  transition:transform .88s cubic-bezier(.16,1,.3,1),opacity .30s ease;
}
.vfx-card-3d.reveal{
  transform:scale(1) rotateX(7deg) rotateY(530deg) translateZ(38px);opacity:1;
}
.vfx-card-face{
  position:absolute;inset:0;backface-visibility:hidden;border-radius:16px;overflow:hidden;
  border:2px solid rgba(248,218,142,.92);
  box-shadow:
    14px 28px 64px rgba(0,0,0,.78),
    0 0 0 1px rgba(255,246,214,.65) inset,
    0 0 44px rgba(245,192,78,.48);
}
.vfx-card-face img{width:100%;height:100%;object-fit:cover;display:block}
.vfx-card-front{transform:rotateY(180deg)}
.vfx-card-front.reversed img{transform:rotate(180deg)}
.vfx-card-caption{
  margin:0;padding:9px 24px;border-radius:999px;font-family:var(--editorial-serif,Georgia,serif);
  font-size:1.06rem;font-weight:750;letter-spacing:.10em;color:#fdf3dc;
  background:linear-gradient(180deg,rgba(28,21,13,.92),rgba(12,10,9,.96));
  border:1px solid rgba(245,208,122,.72);
  box-shadow:0 12px 30px rgba(0,0,0,.68),inset 0 1px 0 rgba(255,246,216,.38),0 0 22px rgba(235,184,74,.24);
  text-shadow:0 1px 8px rgba(248,208,118,.35);
  opacity:0;transform:translateY(12px);
  transition:opacity .36s ease .32s,transform .36s ease .32s;
}
.vfx-card-stage.show-caption .vfx-card-caption{opacity:1;transform:translateY(0)}

/* ===== 2. Apple Card / SSR 3D Physical Holographic Gold-Foil Shader ===== */
.tarot-flip-wrap{perspective:820px}
.tarot-flip-wrap.holo-interactive{
  --hx:34%;--hy:28%;--px:18%;--py:-12%;--rx:0deg;--ry:0deg;--rx-n:0;--ry-n:0;--hactive:0;
  cursor:grab;
}
.tarot-flip-wrap.holo-interactive .tarot-flip-inner.is-flipped{
  transition:transform .24s cubic-bezier(.22,1,.36,1);
}
.tarot-flip-wrap.holo-interactive .tarot-face-front{
  border:1.5px solid rgba(244,212,138,.78);
  box-shadow:
    calc(var(--ry-n,0) * -1.4px) calc(var(--rx-n,0) * 1.4px + 18px) 38px rgba(0,0,0,.62),
    inset 1.5px 1.5px 0 rgba(255,248,224,.58),
    inset -1.5px -1.5px 0 rgba(126,86,24,.68),
    0 0 24px -4px rgba(240,196,102,.32);
  transition:box-shadow .22s ease;
}
.tarot-flip-wrap.holo-interactive.holo-hot .tarot-face-front{
  box-shadow:
    calc(var(--ry-n,0) * -1.6px) calc(var(--rx-n,0) * 1.6px + 22px) 44px rgba(0,0,0,.72),
    inset 2px 2px 0 rgba(255,250,228,.75),
    inset -2px -2px 0 rgba(132,90,22,.78),
    0 0 36px -2px rgba(248,210,120,.56);
}
.holo-foil-layer{
  position:absolute;inset:0;pointer-events:none;border-radius:inherit;overflow:hidden;
}
/* Layer 1: Micro-grating pearl iridescent diffraction foil */
.holo-foil-layer::before{
  content:'';position:absolute;inset:0;border-radius:inherit;
  background-image:
    repeating-linear-gradient(125deg,rgba(255,255,255,.075) 0px,rgba(255,255,255,.075) 1px,transparent 1px,transparent 3px),
    linear-gradient(118deg,
      transparent 16%,
      rgba(120,220,255,.32) 34%,
      rgba(255,224,132,.48) 48%,
      rgba(255,168,220,.30) 62%,
      transparent 80%);
  background-size:100% 100%,240% 240%;
  background-position:0 0,calc(50% + var(--px,18%)) calc(50% + var(--py,-12%));
  mix-blend-mode:color-dodge;
  opacity:calc(.26 + var(--hactive,0) * .56);
  transition:opacity .22s ease;
}
/* Layer 2: Crisp Apple Card metallic specular sweep + local point glint */
.holo-foil-layer::after{
  content:'';position:absolute;inset:0;border-radius:inherit;
  background:
    radial-gradient(circle at var(--hx,34%) var(--hy,28%),rgba(255,252,235,.58) 0%,rgba(255,216,118,.22) 26%,transparent 58%),
    linear-gradient(115deg,transparent 38%,rgba(255,252,238,.74) 49%,rgba(255,224,138,.40) 52.5%,transparent 62%);
  background-size:100% 100%,220% 220%;
  background-position:0 0,calc(50% + var(--px,18%) * 1.45) 0;
  mix-blend-mode:soft-light;
  opacity:calc(.34 + var(--hactive,0) * .62);
  transition:opacity .22s ease;
}
.tarot-face-front.reversed .holo-foil-layer::before{
  background-image:
    repeating-linear-gradient(125deg,rgba(255,255,255,.075) 0px,rgba(255,255,255,.075) 1px,transparent 1px,transparent 3px),
    linear-gradient(118deg,
      transparent 16%,
      rgba(196,158,255,.36) 34%,
      rgba(136,216,255,.42) 48%,
      rgba(255,218,140,.34) 62%,
      transparent 80%);
}
@media (prefers-reduced-motion: no-preference){
  html:not([data-motion3d=off]) .tarot-flip-wrap.holo-interactive:not(.holo-hot) .holo-foil-layer::after{
    animation:holo-idle-sweep 5.2s ease-in-out infinite;
  }
  @keyframes holo-idle-sweep{
    0%,100%{background-position:0 0,-30% 0;opacity:.22}
    50%{background-position:0 0,130% 0;opacity:.52}
  }
}

/* ===== 3. Speed Match True Rotating Conic-Gradient Golden Fever Border + Luxury Combo Badge ===== */
@property --fever-angle{syntax:"<angle>";initial-value:0deg;inherits:false}
.match-arena.combo-fever .match-hud{
  position:relative;
  border:2px solid transparent;
  background:
    linear-gradient(var(--surface),color-mix(in srgb,var(--surface) 92%,#fff6df)) padding-box,
    conic-gradient(from var(--fever-angle),
      rgba(217,155,38,.20) 0deg,
      rgba(217,155,38,.24) 215deg,
      #f59e0b 292deg,
      #fff8d6 336deg,
      #ea580c 354deg,
      rgba(217,155,38,.20) 360deg) border-box;
  box-shadow:0 8px 26px rgba(217,130,20,.26),0 0 0 3px rgba(251,191,36,.16);
  animation:fever-spin 1.8s linear infinite;
}
:root[data-theme=dark] .match-arena.combo-fever .match-hud{
  background:
    linear-gradient(rgba(24,29,43,.96),rgba(30,26,20,.96)) padding-box,
    conic-gradient(from var(--fever-angle),
      rgba(217,155,38,.24) 0deg,
      rgba(217,155,38,.28) 215deg,
      #f59e0b 292deg,
      #fff8d6 336deg,
      #ea580c 354deg,
      rgba(217,155,38,.24) 360deg) border-box;
}
@keyframes fever-spin{to{--fever-angle:360deg}}
.match-combo-badge{
  position:relative;overflow:hidden;display:inline-flex;align-items:center;gap:6px;
  padding:5px 14px;border-radius:999px;font-weight:800;font-size:.82rem;letter-spacing:.06em;
  background:linear-gradient(135deg,#9a3412 0%,#d97706 52%,#f59e0b 100%)!important;
  color:#fffdf5!important;border:1px solid #fde68a;
  text-shadow:0 1px 2px rgba(92,28,4,.62);
  box-shadow:0 6px 16px -6px rgba(217,119,6,.55),inset 0 1px 0 rgba(255,250,224,.42);
}
.match-combo-badge::after{
  content:'';position:absolute;inset:-4px auto -4px -24px;width:24px;
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.55),transparent);
  transform:skewX(-24deg);animation:combo-sheen 1.9s ease-in-out infinite;
}
@keyframes combo-sheen{0%{left:-30%}55%,100%{left:130%}}
.match-card.matched.just-hit{
  box-shadow:0 0 0 2px #f59e0b,0 8px 22px rgba(245,158,11,.30);
}
.wax-card.just-stamped .wax-seal-stage img{
  filter:drop-shadow(0 8px 16px rgba(122,18,26,.48));
}

@media (prefers-reduced-motion: reduce){
  .vfx-overlay,.vfx-burst-canvas{display:none!important}
  .match-arena.combo-fever .match-hud,.match-combo-badge::after{animation:none!important}
}
html[data-motion3d=off] .vfx-overlay,
html[data-motion3d=off] .vfx-burst-canvas{display:none!important}
"""

JS = r"""
(() => {
  const reducedMotion = () =>
    matchMedia('(prefers-reduced-motion: reduce)').matches ||
    document.documentElement.dataset.motion3d === 'off';

  /* ===== Web Audio Symphonic Golden Summon & Crack Audio ===== */
  let vfxAudio = null;
  function audioCtx() {
    try {
      vfxAudio = vfxAudio || new (window.AudioContext || window.webkitAudioContext)();
      if (vfxAudio.state === 'suspended') vfxAudio.resume().catch(() => {});
      return vfxAudio;
    } catch { return null; }
  }
  function playGoldenSummonSfx() {
    const ctx = audioCtx(); if (!ctx) return;
    const t0 = ctx.currentTime;
    const rise = ctx.createOscillator(), rGain = ctx.createGain();
    rise.type = 'sine';
    rise.frequency.setValueAtTime(164.81, t0);
    rise.frequency.exponentialRampToValueAtTime(523.25, t0 + 0.42);
    rGain.gain.setValueAtTime(0.001, t0);
    rGain.gain.exponentialRampToValueAtTime(0.075, t0 + 0.36);
    rGain.gain.exponentialRampToValueAtTime(0.0008, t0 + 0.48);
    rise.connect(rGain).connect(ctx.destination);
    rise.start(t0); rise.stop(t0 + 0.50);
    const notes = [523.25, 659.25, 783.99, 987.77, 1174.66, 1567.98];
    notes.forEach((freq, i) => {
      const start = t0 + 0.40 + i * 0.045;
      const osc = ctx.createOscillator(), g = ctx.createGain();
      osc.type = i % 2 === 0 ? 'triangle' : 'sine';
      osc.frequency.setValueAtTime(freq, start);
      g.gain.setValueAtTime(0.001, start);
      g.gain.exponentialRampToValueAtTime(0.068 / (1 + i * 0.12), start + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0006, start + 0.78);
      osc.connect(g).connect(ctx.destination);
      osc.start(start); osc.stop(start + 0.82);
    });
  }
  function playCrackBurstSfx() {
    const ctx = audioCtx(); if (!ctx) return;
    const t0 = ctx.currentTime;
    [320, 440, 659.25, 987.77, 1318.5].forEach((f, i) => {
      const start = t0 + (i < 2 ? i * 0.11 : 0.36 + (i - 2) * 0.04);
      const osc = ctx.createOscillator(), g = ctx.createGain();
      osc.type = i < 2 ? 'square' : 'triangle';
      osc.frequency.setValueAtTime(f, start);
      g.gain.setValueAtTime(0.001, start);
      g.gain.exponentialRampToValueAtTime(i < 2 ? 0.032 : 0.07, start + 0.015);
      g.gain.exponentialRampToValueAtTime(0.0007, start + (i < 2 ? 0.08 : 0.45));
      osc.connect(g).connect(ctx.destination);
      osc.start(start); osc.stop(start + 0.50);
    });
  }

  /* ===== WebGL2 ACES Filmic Sharp Volumetric God-Rays Shader ===== */
  function createGodRayRenderer(canvas) {
    const gl = canvas.getContext('webgl2', { alpha: true, premultipliedAlpha: false })
            || canvas.getContext('webgl', { alpha: true, premultipliedAlpha: false });
    if (!gl) return null;
    const vsSrc = `attribute vec2 aPos;varying vec2 vUv;void main(){vUv=aPos*0.5+0.5;gl_Position=vec4(aPos,0.0,1.0);}`;
    const fsSrc = `
      precision highp float;
      varying vec2 vUv;
      uniform float uTime;
      uniform float uBurst;
      uniform float uMode;
      uniform vec2 uRes;
      uniform vec3 uCoreCol;
      uniform vec3 uRayCol;
      uniform vec3 uHaloCol;
      void main() {
        vec2 p = (vUv - 0.5) * vec2(uRes.x / max(1.0, uRes.y), 1.0);
        float r = length(p);
        float a = atan(p.y, p.x);
        vec3 col = vec3(0.0);
        float alpha = 0.0;
        if (uMode < 0.5) {
          // Mode 0: Tarot ACES Sharp Tyndall God-Rays (high frequency 14 & 23, power 7 & 11)
          float ray1 = pow(max(0.0, sin(a * 14.0 + uTime * 0.48) * 0.5 + 0.5), 7.0);
          float ray2 = pow(max(0.0, sin(a * 23.0 - uTime * 0.30 + 1.7) * 0.5 + 0.5), 11.0);
          float godRays = (ray1 * 0.65 + ray2 * 0.48) * smoothstep(0.95, 0.12, r) * smoothstep(0.05, 0.20, r);
          vec3 colCore = uCoreCol * exp(-r * (6.4 - uBurst * 1.6)) * (0.9 + uBurst * 0.9);
          vec3 colRay  = uRayCol * godRays * (0.7 + uBurst * 0.85);
          vec3 colHalo = uHaloCol * exp(-abs(r - 0.34) * 11.5) * (0.28 + uBurst * 0.36);
          col = colCore + colRay + colHalo;
          alpha = clamp((length(col) * 0.92) * smoothstep(1.02, 0.06, r), 0.0, 0.94);
        } else {
          // Mode 1: Gacha Anamorphic Cinema Horizontal Lens Flare (Zero mud ring, zero starfish spikes!)
          float anamorphic = exp(-abs(p.y) * 34.0) * exp(-abs(p.x) * 2.2) * (0.55 + uBurst * 1.15);
          float core = exp(-r * 8.2) * (0.65 + uBurst * 0.95);
          float rim = exp(-abs(r - (0.14 + uBurst * 0.16)) * 22.0) * uBurst * 0.55;
          col = uCoreCol * (core + anamorphic * 0.9) + uRayCol * (anamorphic * 0.75 + rim);
          alpha = clamp(length(col) * 0.88, 0.0, 0.92);
        }
        // ACES Filmic Tone Mapping prevents chalky clipping
        col = (col * (2.51 * col + 0.03)) / (col * (2.43 * col + 0.59) + 0.14);
        gl_FragColor = vec4(col, alpha);
      }
    `;
    const compile = (type, src) => {
      const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
      return gl.getShaderParameter(s, gl.COMPILE_STATUS) ? s : null;
    };
    const vs = compile(gl.VERTEX_SHADER, vsSrc), fs = compile(gl.FRAGMENT_SHADER, fsSrc);
    if (!vs || !fs) return null;
    const prog = gl.createProgram();
    gl.attachShader(prog, vs); gl.attachShader(prog, fs); gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
    const locPos = gl.getAttribLocation(prog, 'aPos');
    const uTime = gl.getUniformLocation(prog, 'uTime');
    const uBurst = gl.getUniformLocation(prog, 'uBurst');
    const uMode = gl.getUniformLocation(prog, 'uMode');
    const uRes = gl.getUniformLocation(prog, 'uRes');
    const uCoreCol = gl.getUniformLocation(prog, 'uCoreCol');
    const uRayCol = gl.getUniformLocation(prog, 'uRayCol');
    const uHaloCol = gl.getUniformLocation(prog, 'uHaloCol');

    return function draw(tSec, burst, mode, palette) {
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
      gl.useProgram(prog);
      gl.bindBuffer(gl.ARRAY_BUFFER, buf);
      gl.enableVertexAttribArray(locPos);
      gl.vertexAttribPointer(locPos, 2, gl.FLOAT, false, 0, 0);
      gl.uniform1f(uTime, tSec);
      gl.uniform1f(uBurst, burst);
      gl.uniform1f(uMode, mode);
      gl.uniform2f(uRes, canvas.width, canvas.height);
      gl.uniform3fv(uCoreCol, palette[0]);
      gl.uniform3fv(uRayCol, palette[1]);
      gl.uniform3fv(uHaloCol, palette[2]);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    };
  }

  function drawFourPointStar(ctx, x, y, outerR, fill, stroke, glowCol) {
    if (glowCol) {
      const g = ctx.createRadialGradient(x, y, 0, x, y, outerR * 2.35);
      g.addColorStop(0, glowCol);
      g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(x, y, outerR * 2.35, 0, Math.PI * 2); ctx.fill();
    }
    const inner = outerR * 0.18;
    ctx.beginPath();
    ctx.moveTo(x, y - outerR);
    ctx.quadraticCurveTo(x + inner, y - inner, x + outerR, y);
    ctx.quadraticCurveTo(x + inner, y + inner, x, y + outerR);
    ctx.quadraticCurveTo(x - inner, y + inner, x - outerR, y);
    ctx.quadraticCurveTo(x - inner, y - inner, x, y - outerR);
    ctx.closePath();
    ctx.fillStyle = fill; ctx.fill();
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 1.0; ctx.stroke(); }
  }

  function drawDiamondShard(ctx, x, y, r, rot, col) {
    ctx.save();
    ctx.translate(x, y); ctx.rotate(rot);
    ctx.shadowColor = col; ctx.shadowBlur = 10;
    ctx.beginPath();
    ctx.moveTo(0, -r * 1.45); ctx.lineTo(r * 0.72, 0); ctx.lineTo(0, r * 1.45); ctx.lineTo(-r * 0.72, 0); ctx.closePath();
    ctx.fillStyle = col; ctx.fill();
    // Bright specular facet
    ctx.beginPath();
    ctx.moveTo(0, -r * 1.35); ctx.lineTo(r * 0.35, -r * 0.1); ctx.lineTo(0, 0); ctx.lineTo(-r * 0.35, -r * 0.1); ctx.closePath();
    ctx.fillStyle = 'rgba(255,255,255,0.75)'; ctx.fill();
    ctx.restore();
  }

  let glRenderer = null, activeOverlayRaf = 0, finishOverlayCb = null;

  function sizeCanvas(cvs) {
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const w = window.innerWidth, h = window.innerHeight;
    cvs.width = Math.round(w * dpr); cvs.height = Math.round(h * dpr);
    return { w, h, dpr };
  }

  function closeCinemaOverlay() {
    const ov = by('qimo-vfx-overlay');
    cancelAnimationFrame(activeOverlayRaf);
    if (ov) { ov.classList.remove('active', 'vfx-shake'); ov.hidden = true; }
    const stage = by('qimo-vfx-card-stage'), c3d = by('qimo-vfx-card-3d');
    if (stage) { stage.hidden = true; stage.classList.remove('show-caption'); }
    if (c3d) c3d.classList.remove('reveal');
    const cb = finishOverlayCb;
    finishOverlayCb = null;
    if (typeof cb === 'function') cb();
  }

  /* ===== A. 3A Tarot Golden Summon (Sharp ACES God-Rays + 3-Layer Bokeh/Streaks/Stars + 3D Card Tilt) ===== */
  function playTarotSummon(opts, onComplete) {
    if (reducedMotion()) { onComplete?.(); return; }
    const ov = by('qimo-vfx-overlay'), glCvs = by('qimo-vfx-gl'), c2d = by('qimo-vfx-2d');
    const stage = by('qimo-vfx-card-stage'), c3d = by('qimo-vfx-card-3d');
    const backImg = by('qimo-vfx-back-img'), frontImg = by('qimo-vfx-front-img'), cap = by('qimo-vfx-card-caption');
    if (!ov || !c2d || !glCvs) { onComplete?.(); return; }

    cancelAnimationFrame(activeOverlayRaf);
    finishOverlayCb = onComplete;
    ov.hidden = false;
    ov.classList.remove('vfx-shake');
    requestAnimationFrame(() => ov.classList.add('active'));

    const { w, h, dpr } = sizeCanvas(c2d);
    sizeCanvas(glCvs);
    if (!glRenderer) glRenderer = createGodRayRenderer(glCvs);
    const ctx = c2d.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const isRev = Boolean(opts?.reversed);
    const glPalette = isRev
      ? [[1.0, 0.96, 1.0], [0.76, 0.56, 1.0], [0.46, 0.24, 0.85]]
      : [[1.0, 0.98, 0.90], [1.0, 0.80, 0.36], [0.88, 0.46, 0.10]];

    if (backImg && opts?.backSrc) backImg.src = opts.backSrc;
    if (frontImg && opts?.frontSrc) frontImg.src = opts.frontSrc;
    const frontFace = c3d?.querySelector('.vfx-card-front');
    if (frontFace) frontFace.classList.toggle('reversed', isRev);
    if (cap) cap.textContent = opts?.caption || '今日学运已启封';
    if (stage) { stage.hidden = true; stage.classList.remove('show-caption'); }
    if (c3d) c3d.classList.remove('reveal');

    const cx = w / 2, cy = h / 2;
    const bokehs = Array.from({ length: 14 }, () => ({
      x: cx + (Math.random() - 0.5) * w * 0.72,
      y: cy + (Math.random() - 0.5) * h * 0.68,
      r: 10 + Math.random() * 16,
      vx: (Math.random() - 0.5) * 0.5, vy: -0.35 - Math.random() * 0.45,
      a: 0.12 + Math.random() * 0.14
    }));
    const streaks = Array.from({ length: 64 }, () => {
      const ang = Math.random() * Math.PI * 2, spd = 6 + Math.random() * 15;
      return { x: cx, y: cy, vx: Math.cos(ang) * spd, vy: Math.sin(ang) * spd, a: 1, decay: 0.014 + Math.random() * 0.012, w: 1.2 + Math.random() * 1.4 };
    });
    const stars = Array.from({ length: 22 }, () => {
      const ang = Math.random() * Math.PI * 2, dist = 120 + Math.random() * Math.min(w, h) * 0.34;
      return { x: cx + Math.cos(ang) * dist, y: cy + Math.sin(ang) * dist, r: 6 + Math.random() * 10, phase: Math.random() * 6 };
    });

    playGoldenSummonSfx();
    const startMs = performance.now();
    let bursted = false;
    const totalMs = 1560;

    function frame(now) {
      const dt = now - startMs, tSec = dt / 1000;
      const burstWave = dt < 400 ? (dt / 400) * 0.45 : dt < 760 ? 0.45 + Math.sin(((dt - 400) / 360) * Math.PI) * 0.95 : 0.38;
      if (glRenderer) glRenderer(tSec, burstWave, 0.0, glPalette);

      ctx.clearRect(0, 0, w, h);
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';

      // Layer 1: Near-field soft Bokeh orbs
      for (const b of bokehs) {
        b.x += b.vx; b.y += b.vy;
        const g = ctx.createRadialGradient(b.x, b.y, 0, b.x, b.y, b.r);
        g.addColorStop(0, isRev ? `rgba(232,202,255,${b.a})` : `rgba(255,232,162,${b.a})`);
        g.addColorStop(1, 'rgba(255,210,120,0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(b.x, b.y, b.r, 0, Math.PI * 2); ctx.fill();
      }

      if (dt < 410) {
        // Fine alchemy circle + diagonal meteor streak
        const p = dt / 410;
        ctx.strokeStyle = isRev ? `rgba(218,186,255,${p * 0.72})` : `rgba(248,212,126,${p * 0.78})`;
        ctx.lineWidth = 1.4;
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(tSec * 1.5);
        ctx.beginPath(); ctx.arc(0, 0, 128 - p * 36, 0, Math.PI * 2); ctx.stroke();
        ctx.setLineDash([4, 7]);
        ctx.beginPath(); ctx.arc(0, 0, 158 - p * 42, 0, Math.PI * 2); ctx.stroke();
        ctx.restore();
        if (dt > 170) {
          const mp = (dt - 170) / 230;
          const mx = cx - 320 * (1 - mp), my = cy - 260 * (1 - mp);
          const mg = ctx.createLinearGradient(mx - 150, my - 122, mx, my);
          mg.addColorStop(0, 'rgba(255,248,220,0)'); mg.addColorStop(1, '#fffaf0');
          ctx.strokeStyle = mg; ctx.lineWidth = 4;
          ctx.beginPath(); ctx.moveTo(mx - 150, my - 122); ctx.lineTo(mx, my); ctx.stroke();
        }
      } else {
        if (!bursted) {
          bursted = true;
          ov.classList.add('vfx-shake');
          if (stage) stage.hidden = false;
          requestAnimationFrame(() => { c3d?.classList.add('reveal'); stage?.classList.add('show-caption'); });
        }
        // Layer 2: Velocity-stretched golden spark streaks
        for (const s of streaks) {
          s.x += s.vx; s.y += s.vy; s.vx *= 0.955; s.vy *= 0.955; s.a = Math.max(0, s.a - s.decay);
          if (s.a <= 0.02) continue;
          const spd = Math.hypot(s.vx, s.vy);
          const tx = s.x - (s.vx / Math.max(0.1, spd)) * (spd * 3.1);
          const ty = s.y - (s.vy / Math.max(0.1, spd)) * (spd * 3.1);
          const lg = ctx.createLinearGradient(tx, ty, s.x, s.y);
          lg.addColorStop(0, 'rgba(255,200,80,0)');
          lg.addColorStop(1, isRev ? `rgba(235,205,255,${s.a})` : `rgba(255,242,190,${s.a})`);
          ctx.strokeStyle = lg; ctx.lineWidth = s.w;
          ctx.beginPath(); ctx.moveTo(tx, ty); ctx.lineTo(s.x, s.y); ctx.stroke();
        }
        // Layer 3: Crisp 4-point shimmering gold stars with soft radial halo
        for (const st of stars) {
          const tw = 0.45 + 0.55 * Math.sin(tSec * 7 + st.phase);
          ctx.globalAlpha = tw * 0.92;
          drawFourPointStar(ctx, st.x, st.y, st.r * (0.72 + tw * 0.34), isRev ? '#f8f0ff' : '#fffaf0', null,
            isRev ? 'rgba(216,180,254,0.42)' : 'rgba(255,224,132,0.48)');
        }
        ctx.globalAlpha = 1;
      }
      ctx.restore();

      if (dt < totalMs) activeOverlayRaf = requestAnimationFrame(frame);
      else closeCinemaOverlay();
    }
    ov.onclick = closeCinemaOverlay;
    activeOverlayRaf = requestAnimationFrame(frame);
  }

  /* ===== B. Gacha 3D Pearl-Glaze & Brass Capsule Crack + Anamorphic Flare + Diamond Gem Shards ===== */
  function drawPearlCapsuleHalf(ctx, isTop, rad) {
    ctx.save();
    if (isTop) {
      // Back dark inner cavity rim + warm golden internal glow
      ctx.fillStyle = '#4a1c26';
      ctx.beginPath(); ctx.ellipse(0, 2, rad * 0.96, rad * 0.24, 0, 0, Math.PI * 2); ctx.fill();
      const ig = ctx.createRadialGradient(0, 2, 2, 0, 2, rad * 0.86);
      ig.addColorStop(0, '#ffe8a8'); ig.addColorStop(0.55, 'rgba(242,168,72,0.45)'); ig.addColorStop(1, 'rgba(74,28,38,0)');
      ctx.fillStyle = ig; ctx.beginPath(); ctx.ellipse(0, 2, rad * 0.88, rad * 0.20, 0, 0, Math.PI * 2); ctx.fill();
      // 3D Pearl Rose-Gold Dome
      const tg = ctx.createRadialGradient(-rad * 0.32, -rad * 0.38, rad * 0.08, 0, 0, rad * 1.06);
      tg.addColorStop(0, '#fff7f4'); tg.addColorStop(0.28, '#f4a7ae'); tg.addColorStop(0.68, '#b84b5c'); tg.addColorStop(1, '#632232');
      ctx.fillStyle = tg;
      ctx.beginPath(); ctx.arc(0, 0, rad, Math.PI, 0); ctx.closePath(); ctx.fill();
      // Fresnel pearl rim highlight
      ctx.strokeStyle = 'rgba(255,242,246,0.85)'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(0, 0, rad - 1, Math.PI * 1.08, Math.PI * 1.92); ctx.stroke();
      // Brushed brass metallic collar ring
      const bg = ctx.createLinearGradient(-rad, 0, rad, 0);
      bg.addColorStop(0, '#6e4b16'); bg.addColorStop(0.28, '#f8df8e'); bg.addColorStop(0.5, '#fff8d6'); bg.addColorStop(0.75, '#a67524'); bg.addColorStop(1, '#4e320b');
      ctx.fillStyle = bg; ctx.fillRect(-rad, -6, rad * 2, 10);
      // Center brass clasp jewel
      ctx.fillStyle = '#fff5cc'; ctx.beginPath(); ctx.arc(0, -1, 13, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#9d6a1a'; ctx.lineWidth = 2.8; ctx.stroke();
    } else {
      // Bottom Champagne Pearl Bowl with crisp interior cavity
      const bg = ctx.createRadialGradient(-rad * 0.26, rad * 0.26, rad * 0.08, 0, 0, rad * 1.08);
      bg.addColorStop(0, '#fffcf4'); bg.addColorStop(0.45, '#e8d4b4'); bg.addColorStop(0.82, '#aa8a60'); bg.addColorStop(1, '#5c4426');
      ctx.fillStyle = bg;
      ctx.beginPath(); ctx.arc(0, 0, rad, 0, Math.PI); ctx.closePath(); ctx.fill();
      // Rim cavity showing bowl wall thickness
      ctx.fillStyle = '#533b1d';
      ctx.beginPath(); ctx.ellipse(0, 0, rad * 0.96, rad * 0.22, 0, 0, Math.PI * 2); ctx.fill();
      const ig = ctx.createRadialGradient(0, 0, 4, 0, 0, rad * 0.85);
      ig.addColorStop(0, '#fff0ba'); ig.addColorStop(0.6, 'rgba(232,174,76,0.5)'); ig.addColorStop(1, 'rgba(83,59,29,0)');
      ctx.fillStyle = ig; ctx.beginPath(); ctx.ellipse(0, 0, rad * 0.86, rad * 0.18, 0, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#e7c676'; ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.ellipse(0, 0, rad * 0.97, rad * 0.23, 0, 0, Math.PI * 2); ctx.stroke();
    }
    ctx.restore();
  }

  function playGachaCrack(onComplete) {
    if (reducedMotion()) { onComplete?.(); return; }
    const ov = by('qimo-vfx-overlay'), glCvs = by('qimo-vfx-gl'), c2d = by('qimo-vfx-2d');
    if (!ov || !c2d || !glCvs) { onComplete?.(); return; }

    cancelAnimationFrame(activeOverlayRaf);
    finishOverlayCb = onComplete;
    ov.hidden = false; ov.classList.remove('vfx-shake');
    if (by('qimo-vfx-card-stage')) by('qimo-vfx-card-stage').hidden = true;
    requestAnimationFrame(() => ov.classList.add('active'));

    const { w, h, dpr } = sizeCanvas(c2d);
    sizeCanvas(glCvs);
    if (!glRenderer) glRenderer = createGodRayRenderer(glCvs);
    const ctx = c2d.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    playCrackBurstSfx();
    const cx = w / 2, cy = h / 2, rad = 74;
    const gemCols = ['#ff4d6d', '#38bdf8', '#34d399', '#fde08d'];
    // Higher initial radial launch speed & offset so diamond shards burst cleanly into 60~230px ring instead of clumping at center
    const shards = Array.from({ length: 36 }, (_, i) => {
      const ang = (Math.PI * 2 * i) / 36 + (Math.random() - 0.5) * 0.16;
      const spd = 9.5 + Math.random() * 14.5;
      const initR = 36 + Math.random() * 26;
      return {
        x: cx + Math.cos(ang) * initR, y: cy + Math.sin(ang) * initR,
        vx: Math.cos(ang) * spd, vy: Math.sin(ang) * spd - 1.2,
        r: 4.2 + Math.random() * 4.6, rot: Math.random() * 6, vr: (Math.random() - 0.5) * 0.16,
        a: 0.95, c: gemCols[i % gemCols.length]
      };
    });
    const streaks = Array.from({ length: 28 }, (_, i) => {
      const ang = (Math.PI * 2 * i) / 28 + Math.random() * 0.15;
      const spd = 13 + Math.random() * 15;
      const initR = 44 + Math.random() * 22;
      return { x: cx + Math.cos(ang) * initR, y: cy + Math.sin(ang) * initR, vx: Math.cos(ang) * spd, vy: Math.sin(ang) * spd, a: 0.92, c: gemCols[i % gemCols.length] };
    });
    const foils = Array.from({ length: 14 }, (_, i) => {
      const ang = (Math.PI * 2 * i) / 14 + Math.random() * 0.25;
      const spd = 6.5 + Math.random() * 9.5;
      return { x: cx + Math.cos(ang) * 42, y: cy + Math.sin(ang) * 42, vx: Math.cos(ang) * spd, vy: Math.sin(ang) * spd - 2, tilt: Math.random() * 6, spin: 0.15 + Math.random() * 0.2, w: 8 + Math.random() * 5, h: 4.5 + Math.random() * 3, a: 1 };
    });

    const startMs = performance.now();
    let shook = false;
    const totalMs = 980;

    function frame(now) {
      const dt = now - startMs;
      const burst = dt < 420 ? (dt / 420) * 0.25 : Math.max(0.08, 1.05 * (1 - (dt - 420) / 560));
      if (glRenderer) glRenderer(dt / 1000, burst, 1.0, [[1.0, 0.97, 0.88], [1.0, 0.78, 0.34], [0.85, 0.45, 0.18]]);
      ctx.clearRect(0, 0, w, h);

      if (dt < 420) {
        const p = dt / 420, sc = Math.min(1, p * 2.1), vib = p > 0.48 ? Math.sin(dt * 0.095) * 5.5 : 0;
        ctx.save(); ctx.translate(cx + vib, cy); ctx.scale(sc, sc);
        drawPearlCapsuleHalf(ctx, false, rad);
        drawPearlCapsuleHalf(ctx, true, rad);
        ctx.restore();
      } else {
        if (!shook) { shook = true; ov.classList.add('vfx-shake'); }
        const cp = Math.min(1, (dt - 420) / 560);
        const ease = 1 - Math.pow(1 - cp, 3);
        const shellAlpha = Math.max(0.18, 1 - cp * 0.78);

        // Draw crisp lightweight diamond core flare + Anamorphic blade (never washes out shells)
        ctx.save(); ctx.globalCompositeOperation = 'lighter';
        const fg = ctx.createRadialGradient(cx, cy, 2, cx, cy, Math.min(w, h) * 0.12);
        fg.addColorStop(0, `rgba(255,252,236,${(1 - cp) * 0.78})`);
        fg.addColorStop(0.45, `rgba(255,204,92,${(1 - cp) * 0.36})`);
        fg.addColorStop(1, 'rgba(255,204,92,0)');
        ctx.fillStyle = fg; ctx.beginPath(); ctx.arc(cx, cy, Math.min(w, h) * 0.12, 0, Math.PI * 2); ctx.fill();
        drawFourPointStar(ctx, cx, cy, 38 * (1 - cp * 0.45), `rgba(255,250,232,${(1 - cp) * 0.85})`, null, null);
        // Horizontal Anamorphic Flare Blade
        const ag = ctx.createLinearGradient(cx - 280, cy, cx + 280, cy);
        ag.addColorStop(0, 'rgba(255,220,130,0)'); ag.addColorStop(0.5, `rgba(255,250,224,${(1 - cp) * 0.88})`); ag.addColorStop(1, 'rgba(255,220,130,0)');
        ctx.fillStyle = ag; ctx.fillRect(cx - 280, cy - 2.5, 560, 5);
        ctx.restore();

        // Top & Bottom 3D Pearl Halves clearly visible and flying apart cleanly!
        ctx.save(); ctx.globalAlpha = shellAlpha;
        ctx.translate(cx - 24 - ease * 34, cy - 34 - ease * 42); ctx.rotate(-0.22 - ease * 0.24);
        drawPearlCapsuleHalf(ctx, true, rad);
        ctx.restore();

        ctx.save(); ctx.globalAlpha = shellAlpha;
        ctx.translate(cx + 20 + ease * 28, cy + 32 + ease * 38); ctx.rotate(0.16 + ease * 0.20);
        drawPearlCapsuleHalf(ctx, false, rad);
        ctx.restore();

        // Velocity streaks + Faceted Diamond Gem Shards + Tumbling Gold Foil
        ctx.save(); ctx.globalCompositeOperation = 'lighter';
        for (const s of streaks) {
          s.x += s.vx; s.y += s.vy; s.vx *= 0.94; s.vy *= 0.94; s.a = Math.max(0, s.a - 0.026);
          if (s.a <= 0.02) continue;
          const spd = Math.hypot(s.vx, s.vy);
          ctx.strokeStyle = s.c; ctx.globalAlpha = s.a; ctx.lineWidth = 1.8;
          ctx.beginPath(); ctx.moveTo(s.x - s.vx * 2.2, s.y - s.vy * 2.2); ctx.lineTo(s.x, s.y); ctx.stroke();
        }
        for (const d of shards) {
          d.x += d.vx; d.y += d.vy; d.vx *= 0.955; d.vy = d.vy * 0.955 + 0.10; d.rot += d.vr; d.a = Math.max(0, d.a - 0.018);
          if (d.a <= 0.02) continue;
          ctx.globalAlpha = d.a;
          drawDiamondShard(ctx, d.x, d.y, d.r, d.rot, d.c);
        }
        ctx.restore();
        for (const f of foils) {
          f.x += f.vx; f.y += f.vy; f.vx *= 0.96; f.vy = f.vy * 0.96 + 0.14; f.tilt += f.spin; f.a = Math.max(0, f.a - 0.018);
          if (f.a <= 0.02) continue;
          const sx = Math.cos(f.tilt), absS = Math.abs(sx);
          ctx.save(); ctx.translate(f.x, f.y); ctx.scale(sx, 1); ctx.globalAlpha = f.a;
          ctx.fillStyle = absS > 0.85 ? '#fff8d8' : absS > 0.35 ? '#d49b2a' : '#7c5312';
          ctx.fillRect(-f.w / 2, -f.h / 2, f.w, f.h);
          ctx.restore();
        }
      }

      if (dt < totalMs) activeOverlayRaf = requestAnimationFrame(frame);
      else closeCinemaOverlay();
    }
    ov.onclick = closeCinemaOverlay;
    activeOverlayRaf = requestAnimationFrame(frame);
  }

  /* ===== C. High-Contrast Local Burst Layer (3-Layer Wax Shockwave + Tumbling Metal Foil + 4-Point Match Stars) ===== */
  let burstParticles = [], burstRings = [], burstRaf = 0;

  function runBurstLoop() {
    const cvs = by('qimo-vfx-burst'); if (!cvs) return;
    const { w, h, dpr } = sizeCanvas(cvs);
    const ctx = cvs.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    function tick() {
      ctx.clearRect(0, 0, w, h);
      const now = performance.now();
      slashArcs = slashArcs.filter(s => s.a > 0.03);
      for (const s of slashArcs) {
        s.a *= 0.84;
        ctx.save();
        ctx.translate(s.x, s.y); ctx.rotate(s.ang);
        ctx.globalCompositeOperation = 'lighter';
        ctx.shadowColor = s.crit ? '#fbbf24' : '#f59e0b'; ctx.shadowBlur = 18;
        const grad = ctx.createLinearGradient(-s.rad, -s.rad * 0.35, s.rad, s.rad * 0.35);
        grad.addColorStop(0, 'rgba(255,244,196,0)');
        grad.addColorStop(0.45, `rgba(255,250,230,${s.a})`);
        grad.addColorStop(0.75, `rgba(245,176,42,${s.a * 0.92})`);
        grad.addColorStop(1, 'rgba(245,158,11,0)');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.moveTo(-s.rad, 0);
        ctx.quadraticCurveTo(0, -s.rad * (s.crit ? 0.42 : 0.30), s.rad, 0);
        ctx.quadraticCurveTo(0, -s.rad * 0.12, -s.rad, 0);
        ctx.closePath(); ctx.fill();
        ctx.restore();
      }
      burstRings = burstRings.filter(r => r.a > 0.02);
      for (const r of burstRings) {
        if (now < r.startAt) continue;
        r.rad += r.spd; r.a *= r.damp;
        ctx.save();
        ctx.shadowColor = r.glow; ctx.shadowBlur = 10;
        ctx.strokeStyle = r.col.replace('ALPHA', r.a.toFixed(3));
        ctx.lineWidth = Math.max(0.9, r.lw * r.a);
        ctx.beginPath(); ctx.arc(r.x, r.y, r.rad, 0, Math.PI * 2); ctx.stroke();
        ctx.restore();
      }
      burstParticles = burstParticles.filter(p => p.a > 0.02);
      for (const p of burstParticles) {
        p.x += p.vx; p.y += p.vy; p.vx *= 0.958; p.vy = p.vy * 0.958 + p.g; p.tilt += p.spin; p.a -= p.decay;
        if (p.a <= 0.02) continue;
        ctx.save(); ctx.globalAlpha = p.a;
        if (p.kind === 'foil') {
          const sx = Math.cos(p.tilt), absS = Math.abs(sx);
          ctx.translate(p.x, p.y); ctx.rotate(p.rot); ctx.scale(sx, 1);
          ctx.fillStyle = absS > 0.86 ? '#fff8d8' : absS > 0.32 ? '#d49b2a' : '#7c5312';
          ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
        } else if (p.kind === 'star4') {
          ctx.shadowColor = p.glow || 'rgba(245,158,11,0.55)'; ctx.shadowBlur = 5;
          drawFourPointStar(ctx, p.x, p.y, p.w, p.fill, null, null);
        }
        ctx.restore();
      }
      if (burstRings.length || burstParticles.length || slashArcs.length) burstRaf = requestAnimationFrame(tick);
      else { burstRaf = 0; ctx.clearRect(0, 0, w, h); }
    }
    if (!burstRaf) burstRaf = requestAnimationFrame(tick);
  }

  function playWaxBurst(originEl) {
    if (reducedMotion()) return;
    const sealEl = originEl?.querySelector?.('.wax-seal-stage') || originEl;
    const r = sealEl?.getBoundingClientRect?.();
    const x = r ? r.left + r.width / 2 : window.innerWidth / 2;
    const y = r ? r.top + r.height / 2 : window.innerHeight / 2;
    const now = performance.now();
    // 3-Layer High-Contrast Wax Shockwaves (Substantial 6.5px->3.5px Deep Amber Gold + Crimson Wax Echo + Inner Specular Ring)
    burstRings.push(
      { x, y, rad: 34, spd: 5.8, lw: 7.5, a: 0.98, damp: 0.935, col: 'rgba(201,138,26,ALPHA)', glow: 'rgba(180,110,20,0.55)', startAt: now },
      { x, y, rad: 30, spd: 4.3, lw: 4.2, a: 0.86, damp: 0.92, col: 'rgba(166,36,44,ALPHA)', glow: 'rgba(166,36,44,0.48)', startAt: now + 50 },
      { x, y, rad: 24, spd: 6.8, lw: 2.6, a: 0.92, damp: 0.90, col: 'rgba(255,238,170,ALPHA)', glow: 'rgba(217,155,38,0.6)', startAt: now }
    );
    // 52 3D Tumbling Metallic Gold Foils arcing mostly upward & sideways so title text underneath stays clean!
    for (let i = 0; i < 52; i++) {
      const ang = -Math.PI * 0.92 + Math.random() * Math.PI * 0.84 + (i % 5 === 0 ? Math.PI : 0);
      const spd = 3.2 + Math.random() * 8.4;
      burstParticles.push({
        kind: 'foil', x: x + Math.cos(ang) * 28, y: y + Math.sin(ang) * 24,
        vx: Math.cos(ang) * spd, vy: Math.sin(ang) * spd - 2.6, g: 0.16,
        w: 6 + Math.random() * 6, h: 3.5 + Math.random() * 3.5,
        rot: Math.random() * 6, tilt: Math.random() * 6, spin: 0.14 + Math.random() * 0.22,
        a: 1, decay: 0.015 + Math.random() * 0.01
      });
    }
    runBurstLoop();
  }

  function playComboBurst(combo, originEl) {
    if (reducedMotion()) return;
    if (originEl) {
      originEl.classList.add('just-hit');
      setTimeout(() => originEl.classList.remove('just-hit'), 520);
    }
    // Anchor burst at right-side "✓ 已配对" badge (~87% width) so card text is NEVER obscured!
    const r = originEl?.getBoundingClientRect?.();
    const x = r ? r.left + r.width * 0.87 : window.innerWidth / 2;
    const y = r ? r.top + r.height * 0.50 : window.innerHeight / 2;
    const now = performance.now();
    burstRings.push(
      { x, y, rad: 12, spd: 3.4, lw: 2.4, a: 0.72, damp: 0.88, col: 'rgba(217,119,6,ALPHA)', glow: 'rgba(245,158,11,0.45)', startAt: now }
    );
    const count = Math.min(20, 10 + combo * 3);
    for (let i = 0; i < count; i++) {
      const ang = -Math.PI * 0.75 + Math.random() * Math.PI * 1.5;
      const spd = 2.0 + Math.random() * 4.4;
      const isJade = i % 5 === 0;
      burstParticles.push({
        kind: 'star4', x: x + (Math.random() - 0.5) * 10, y: y + (Math.random() - 0.5) * 8,
        vx: Math.cos(ang) * spd, vy: Math.sin(ang) * spd - 0.8, g: 0.06,
        w: isJade ? (3.5 + Math.random() * 1.5) : (4.2 + Math.random() * 4.2),
        tilt: 0, spin: 0,
        fill: isJade ? '#10b981' : (i % 2 === 0 ? '#f59e0b' : '#b45309'),
        glow: isJade ? 'rgba(16,185,129,0.5)' : 'rgba(245,158,11,0.55)',
        a: 0.95, decay: 0.025 + Math.random() * 0.015
      });
    }
    runBurstLoop();
  }

  /* ===== D. SSR 3D Physical Perspective Holographic Gold-Foil Card Binder ===== */
  function applyHoloPose(wrap, inner, px, py, active) {
    const rx = (0.5 - py) * 24;   // Up to ±12deg true visible 3D tilt
    const ry = (px - 0.5) * 26;   // Up to ±13deg true visible 3D tilt
    wrap.style.setProperty('--hx', (px * 100).toFixed(1) + '%');
    wrap.style.setProperty('--hy', (py * 100).toFixed(1) + '%');
    wrap.style.setProperty('--px', ((px - 0.5) * 70).toFixed(1) + '%');
    wrap.style.setProperty('--py', ((py - 0.5) * 70).toFixed(1) + '%');
    wrap.style.setProperty('--rx-n', rx.toFixed(2));
    wrap.style.setProperty('--ry-n', ry.toFixed(2));
    wrap.style.setProperty('--hactive', active ? '1' : '0');
    wrap.classList.toggle('holo-hot', Boolean(active));
    if (inner && inner.classList.contains('is-flipped')) {
      inner.style.transform = active
        ? `rotateY(${(180 + ry).toFixed(2)}deg) rotateX(${rx.toFixed(2)}deg) translateY(-4px) scale(1.03)`
        : '';
    }
  }

  function bindHoloTarotCards() {
    for (const wrap of document.querySelectorAll('.tarot-flip-wrap')) {
      const front = wrap.querySelector('.tarot-face-front');
      const inner = wrap.querySelector('.tarot-flip-inner');
      if (!front || !inner) continue;
      if (!front.querySelector('.holo-foil-layer')) {
        const layer = document.createElement('div');
        layer.className = 'holo-foil-layer';
        front.append(layer);
      }
      if (wrap.dataset.holoBound === '1') continue;
      wrap.dataset.holoBound = '1';
      wrap.classList.add('holo-interactive');

      wrap.addEventListener('pointermove', (e) => {
        if (reducedMotion() || e.pointerType === 'touch') return;
        const rect = wrap.getBoundingClientRect();
        const px = Math.max(0, Math.min(1, (e.clientX - rect.left) / Math.max(1, rect.width)));
        const py = Math.max(0, Math.min(1, (e.clientY - rect.top) / Math.max(1, rect.height)));
        applyHoloPose(wrap, inner, px, py, true);
      });
      wrap.addEventListener('pointerleave', () => {
        applyHoloPose(wrap, inner, 0.5, 0.5, false);
      });
    }
  }

  /* ===== E. 3A Golden Crescent Sword Slash & Victory Foil Rain (For Exam Boss Battle) ===== */
  let slashArcs = [];
  function playSlashSfx(isCrit) {
    const ctx = audioCtx(); if (!ctx) return;
    const t0 = ctx.currentTime;
    const osc = ctx.createOscillator(), g = ctx.createGain();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(isCrit ? 1120 : 780, t0);
    osc.frequency.exponentialRampToValueAtTime(140, t0 + 0.16);
    g.gain.setValueAtTime(0.085, t0); g.gain.exponentialRampToValueAtTime(0.0008, t0 + 0.18);
    osc.connect(g).connect(ctx.destination);
    osc.start(t0); osc.stop(t0 + 0.20);
    const chime = ctx.createOscillator(), cg = ctx.createGain();
    chime.type = 'triangle'; chime.frequency.setValueAtTime(isCrit ? 1318.5 : 880, t0 + 0.04);
    cg.gain.setValueAtTime(0.06, t0 + 0.04); cg.gain.exponentialRampToValueAtTime(0.0006, t0 + 0.34);
    chime.connect(cg).connect(ctx.destination);
    chime.start(t0 + 0.04); chime.stop(t0 + 0.36);
  }

  function playSwordSlash(originEl, isCrit = false) {
    if (reducedMotion()) return;
    playSlashSfx(isCrit);
    const r = originEl?.getBoundingClientRect?.();
    const x = r ? r.left + r.width / 2 : window.innerWidth / 2;
    const y = r ? r.top + r.height / 2 : window.innerHeight / 2;
    const now = performance.now();
    slashArcs.push({
      x, y, rad: isCrit ? 118 : 96, ang: -0.68 + (Math.random() - 0.5) * 0.28,
      a: 1.0, crit: isCrit, startAt: now
    });
    burstRings.push({
      x, y, rad: 26, spd: isCrit ? 8.2 : 6.4, lw: isCrit ? 5.5 : 3.8,
      a: 0.92, damp: 0.89, col: isCrit ? 'rgba(251,191,36,ALPHA)' : 'rgba(245,158,11,ALPHA)',
      glow: 'rgba(251,191,36,0.65)', startAt: now
    });
    const sparks = isCrit ? 34 : 22;
    for (let i = 0; i < sparks; i++) {
      const ang = -0.7 + (Math.random() - 0.5) * 2.4;
      const spd = 4.5 + Math.random() * (isCrit ? 12 : 8.5);
      burstParticles.push({
        kind: 'star4', x: x + (Math.random() - 0.5) * 44, y: y + (Math.random() - 0.5) * 44,
        vx: Math.cos(ang) * spd, vy: Math.sin(ang) * spd - 1.4, g: 0.14,
        w: isCrit ? (5 + Math.random() * 6) : (4 + Math.random() * 4.5), tilt: 0, spin: 0,
        fill: i % 3 === 0 ? '#fffbeb' : '#fbbf24',
        glow: 'rgba(245,158,11,0.72)', a: 1, decay: 0.028 + Math.random() * 0.015
      });
    }
    runBurstLoop();
  }

  function playVictoryRain() {
    if (reducedMotion()) return;
    const w = window.innerWidth;
    for (let i = 0; i < 64; i++) {
      burstParticles.push({
        kind: 'foil', x: Math.random() * w, y: -20 - Math.random() * 140,
        vx: (Math.random() - 0.5) * 3.2, vy: 3.2 + Math.random() * 4.2, g: 0.08,
        w: 7 + Math.random() * 6, h: 4 + Math.random() * 3.5,
        rot: Math.random() * 6, tilt: Math.random() * 6, spin: 0.14 + Math.random() * 0.18,
        a: 1, decay: 0.008 + Math.random() * 0.006
      });
    }
    runBurstLoop();
  }

  window.__QIMO_VFX__ = {
    playTarotSummon,
    playGachaCrack,
    playWaxBurst,
    playComboBurst,
    playSwordSlash,
    playVictoryRain,
    bindHoloTarotCards,
    close: closeCinemaOverlay
  };

  const prevRender = typeof window.render === 'function' ? window.render : null;
  if (prevRender) {
    window.render = function v64VfxRender() {
      prevRender();
      bindHoloTarotCards();
    };
  }
  bindHoloTarotCards();
})();
"""
