"""v7.3 Commercial-Grade 60fps Canvas 2D Game Animation & FX Engine.

Provides zero-dependency, Hash-CSP-safe real game visual juice:
- window.__QIMO_GAME_FX__ overlay particle / slash / projectile / shockwave / damage popups
- Real 3D holographic foil card tilt (mouse & touch reactive specular sheen + perspective shadow)
- Anime Ultimate Cut-In banner overlay featuring the user's active companion pet sprite
- Screen hit-stop micro-shake and Balatro-style chip-fly & flame burst feedback
"""

CSS = r"""
/* ===== v7.3 Commercial Anime Game FX, 3D Holo Tilt & Pet Cut-In ===== */
.qfx-canvas-layer{
  position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:24;
  border-radius:inherit;display:block;
}
.qfx-shake{animation:qfx-screen-shake .28s cubic-bezier(.36,.07,.19,.97) both}
@keyframes qfx-screen-shake{
  0%,100%{transform:translate3d(0,0,0)}
  18%{transform:translate3d(-5px,2px,0) rotate(-.35deg)}
  38%{transform:translate3d(5px,-3px,0) rotate(.35deg)}
  58%{transform:translate3d(-3px,2px,0)}
  78%{transform:translate3d(3px,-1px,0)}
}

/* 3D Holographic Card Tilt & Specular Foil Sheen */
.qfx-tilt-card{
  position:relative;transform-style:preserve-3d;will-change:transform;
  transition:transform .16s cubic-bezier(.22,1,.36,1),box-shadow .18s ease;
  --qfx-rx:0deg;--qfx-ry:0deg;--qfx-px:50%;--qfx-py:50%;--qfx-foil:0;
}
.qfx-tilt-card.is-tilting{
  transform:perspective(780px) rotateX(var(--qfx-rx)) rotateY(var(--qfx-ry)) translateY(-5px) scale(1.03);
  transition:transform .04s linear;
}
.qfx-tilt-card::after{
  content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;z-index:8;
  opacity:var(--qfx-foil);transition:opacity .2s ease;mix-blend-mode:color-dodge;
  background:
    radial-gradient(circle 120px at var(--qfx-px) var(--qfx-py),rgba(255,255,255,.52),transparent 72%),
    linear-gradient(118deg,transparent 18%,rgba(56,208,255,.28) 38%,rgba(244,114,182,.26) 52%,rgba(250,204,21,.28) 66%,transparent 84%);
}

/* Floating Physics Damage / Score Popup */
.qfx-pop-layer{position:absolute;inset:0;pointer-events:none;overflow:hidden;z-index:26;border-radius:inherit}
.qfx-float-num{
  position:absolute;font:900 1.05rem/1 var(--font-sans);letter-spacing:.02em;white-space:nowrap;
  text-shadow:0 2px 0 rgba(8,11,22,.92),0 0 12px currentColor;
  transform:translate(-50%,-50%) scale(.7);
  animation:qfx-pop-arc .88s cubic-bezier(.16,1,.3,1) forwards;
}
.qfx-float-num.is-crit{font-size:1.38rem;color:#fde047}
.qfx-float-num.is-heal{color:#4ade80}
.qfx-float-num.is-dmg{color:#fb7185}
.qfx-float-num.is-chip{color:#38bdf8}
@keyframes qfx-pop-arc{
  0%{opacity:0;transform:translate(-50%,-20%) scale(.55)}
  20%{opacity:1;transform:translate(-50%,-85%) scale(1.18)}
  72%{opacity:1;transform:translate(-50%,-155%) scale(1)}
  100%{opacity:0;transform:translate(-50%,-215%) scale(.88)}
}

/* Anime Companion Ultimate Cut-In Banner */
.qfx-cutin{
  position:absolute;inset-inline:0;top:50%;transform:translateY(-50%) skewY(-3deg);z-index:32;
  display:flex;align-items:center;justify-content:center;gap:14px;padding:12px 18px;
  pointer-events:none;overflow:hidden;
  background:linear-gradient(90deg,rgba(10,14,28,0) 0%,rgba(14,22,48,.94) 14%,rgba(56,28,96,.94) 52%,rgba(14,22,48,.94) 86%,rgba(10,14,28,0) 100%);
  border-top:2px solid rgba(250,204,21,.85);border-bottom:2px solid rgba(56,208,255,.85);
  box-shadow:0 0 38px rgba(56,208,255,.45),inset 0 0 26px rgba(250,204,21,.22);
  animation:qfx-cutin-slide 1.15s cubic-bezier(.16,1,.3,1) forwards;
}
.qfx-cutin img{
  width:74px;height:74px;object-fit:contain;flex:none;
  filter:drop-shadow(0 0 14px rgba(250,204,21,.75));
  animation:qfx-cutin-pet 1.15s ease-out forwards;
}
.qfx-cutin-text{display:grid;gap:2px;text-align:left}
.qfx-cutin-eyebrow{font:800 .66rem/1 var(--font-sans);letter-spacing:.18em;color:#fde047;text-transform:uppercase}
.qfx-cutin-title{
  font:900 1.28rem/1.15 var(--font-serif);color:#ffffff;
  text-shadow:0 2px 14px rgba(56,208,255,.85);
}
@keyframes qfx-cutin-slide{
  0%{opacity:0;transform:translate(-18%,-50%) skewY(-3deg) scaleY(.2)}
  16%{opacity:1;transform:translate(0,-50%) skewY(-3deg) scaleY(1.04)}
  78%{opacity:1;transform:translate(0,-50%) skewY(-3deg) scaleY(1)}
  100%{opacity:0;transform:translate(14%,-50%) skewY(-3deg) scaleY(.15)}
}
@keyframes qfx-cutin-pet{
  0%{transform:scale(.6) translateX(-24px)}
  25%{transform:scale(1.12) translateX(0)}
  100%{transform:scale(1.04) translateX(6px)}
}
@media(prefers-reduced-motion:reduce){
  .qfx-shake,.qfx-float-num,.qfx-cutin,.qfx-cutin img{animation-duration:.01ms!important}
}
"""

JS = r"""
(() => {
  const activeEngines = new WeakMap();

  function createEngine(container) {
    if (!container) return null;
    if (activeEngines.has(container)) return activeEngines.get(container);
    const cs = getComputedStyle(container);
    if (cs.position === 'static') container.style.position = 'relative';

    const canvas = document.createElement('canvas');
    canvas.className = 'qfx-canvas-layer';
    const popLayer = document.createElement('div');
    popLayer.className = 'qfx-pop-layer';
    container.appendChild(canvas);
    container.appendChild(popLayer);

    const ctx = canvas.getContext('2d');
    let dpr = Math.min(window.devicePixelRatio || 1, 2);
    let cw = 1, ch = 1;
    let rafId = 0;
    let lastTs = 0;
    const particles = [];
    const slashes = [];
    const rings = [];
    const beams = [];

    function resize() {
      const r = container.getBoundingClientRect();
      cw = Math.max(1, Math.round(r.width));
      ch = Math.max(1, Math.round(r.height));
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(cw * dpr);
      canvas.height = Math.round(ch * dpr);
    }
    resize();

    function ensureLoop() {
      if (rafId) return;
      lastTs = performance.now();
      const tick = (now) => {
        const dt = Math.min(0.05, Math.max(0.004, (now - lastTs) / 1000));
        lastTs = now;
        if (!canvas.isConnected) { rafId = 0; return; }
        resize();
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, cw, ch);

        for (let i = rings.length - 1; i >= 0; i--) {
          const g = rings[i];
          g.t += dt;
          const p = g.t / g.dur;
          if (p >= 1) { rings.splice(i, 1); continue; }
          ctx.save();
          ctx.globalAlpha = (1 - p) * 0.85;
          ctx.strokeStyle = g.color;
          ctx.lineWidth = Math.max(1, g.lw * (1 - p));
          ctx.beginPath();
          ctx.arc(g.x, g.y, g.r0 + (g.r1 - g.r0) * (1 - Math.pow(1 - p, 3)), 0, Math.PI * 2);
          ctx.stroke();
          ctx.restore();
        }

        for (let i = beams.length - 1; i >= 0; i--) {
          const b = beams[i];
          b.t += dt;
          const p = b.t / b.dur;
          if (p >= 1) { beams.splice(i, 1); continue; }
          ctx.save();
          ctx.globalAlpha = 1 - p;
          ctx.lineCap = 'round';
          ctx.strokeStyle = b.color;
          ctx.shadowColor = b.color;
          ctx.shadowBlur = 14;
          ctx.lineWidth = b.w * (1 - p * 0.6);
          ctx.beginPath();
          ctx.moveTo(b.x0, b.y0);
          ctx.lineTo(b.x1, b.y1);
          ctx.stroke();
          ctx.strokeStyle = '#ffffff';
          ctx.lineWidth = Math.max(1, b.w * 0.35 * (1 - p));
          ctx.stroke();
          ctx.restore();
        }

        for (let i = slashes.length - 1; i >= 0; i--) {
          const s = slashes[i];
          s.t += dt;
          const p = s.t / s.dur;
          if (p >= 1) { slashes.splice(i, 1); continue; }
          ctx.save();
          ctx.translate(s.x, s.y);
          ctx.rotate(s.angle);
          ctx.globalAlpha = Math.sin(Math.min(1, p) * Math.PI);
          ctx.strokeStyle = s.color;
          ctx.shadowColor = s.color;
          ctx.shadowBlur = 18;
          ctx.lineWidth = 5 * (1 - p * 0.55);
          ctx.beginPath();
          const a0 = -1.1 + p * 0.9;
          const a1 = a0 + 1.45;
          ctx.arc(0, 0, s.radius, a0, a1);
          ctx.stroke();
          ctx.restore();
        }

        for (let i = particles.length - 1; i >= 0; i--) {
          const pt = particles[i];
          pt.t += dt;
          if (pt.t >= pt.life) { particles.splice(i, 1); continue; }
          pt.vy += pt.g * dt;
          pt.x += pt.vx * dt;
          pt.y += pt.vy * dt;
          const alpha = 1 - pt.t / pt.life;
          ctx.save();
          ctx.globalAlpha = alpha;
          ctx.fillStyle = pt.color;
          ctx.shadowColor = pt.color;
          ctx.shadowBlur = pt.glow ? 10 : 0;
          if (pt.star) {
            const sz = pt.size * (0.5 + 0.5 * alpha);
            ctx.translate(pt.x, pt.y);
            ctx.rotate(pt.t * 6);
            ctx.beginPath();
            ctx.moveTo(0, -sz * 1.5); ctx.lineTo(sz * 0.45, -sz * 0.45);
            ctx.lineTo(sz * 1.5, 0); ctx.lineTo(sz * 0.45, sz * 0.45);
            ctx.lineTo(0, sz * 1.5); ctx.lineTo(-sz * 0.45, sz * 0.45);
            ctx.lineTo(-sz * 1.5, 0); ctx.lineTo(-sz * 0.45, -sz * 0.45);
            ctx.closePath();
            ctx.fill();
          } else {
            ctx.beginPath();
            ctx.arc(pt.x, pt.y, pt.size * alpha, 0, Math.PI * 2);
            ctx.fill();
          }
          ctx.restore();
        }

        if (particles.length || slashes.length || rings.length || beams.length) {
          rafId = requestAnimationFrame(tick);
        } else {
          rafId = 0;
        }
      };
      rafId = requestAnimationFrame(tick);
    }

    function toLocal(xOrEl, yOpt) {
      const cr = container.getBoundingClientRect();
      if (xOrEl && typeof xOrEl === 'object' && typeof xOrEl.getBoundingClientRect === 'function') {
        const er = xOrEl.getBoundingClientRect();
        return { x: er.left - cr.left + er.width / 2, y: er.top - cr.top + er.height / 2 };
      }
      const x = typeof xOrEl === 'number' ? xOrEl : cr.width * 0.5;
      const y = typeof yOpt === 'number' ? yOpt : cr.height * 0.45;
      return { x, y };
    }

    const api = {
      burst(target, opts = {}) {
        const pt = toLocal(target, opts.y);
        const count = Math.min(48, opts.count || 20);
        const colors = opts.colors || ['#38bdf8', '#fde047', '#f472b6', '#ffffff'];
        for (let i = 0; i < count; i++) {
          const ang = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.45;
          const spd = (opts.speed || 170) * (0.45 + Math.random() * 0.9);
          particles.push({
            x: pt.x, y: pt.y,
            vx: Math.cos(ang) * spd, vy: Math.sin(ang) * spd - 45,
            g: opts.gravity ?? 260,
            size: (opts.size || 4.2) * (0.65 + Math.random() * 0.8),
            life: 0.42 + Math.random() * 0.36, t: 0,
            color: colors[i % colors.length], star: !!opts.stars || i % 3 === 0, glow: true
          });
        }
        rings.push({ x: pt.x, y: pt.y, r0: 8, r1: opts.ringRadius || 76, lw: 4, dur: 0.42, t: 0, color: colors[0] });
        ensureLoop();
      },
      slash(target, opts = {}) {
        const pt = toLocal(target, opts.y);
        slashes.push({
          x: pt.x, y: pt.y, radius: opts.radius || 46,
          angle: opts.angle ?? (-0.45 + Math.random() * 0.9),
          color: opts.color || '#fde047', dur: 0.3, t: 0
        });
        api.burst(pt.x, { y: pt.y, count: 14, colors: [opts.color || '#fde047', '#ffffff', '#38bdf8'], stars: true, ringRadius: 56 });
      },
      beam(fromTarget, toTarget, opts = {}) {
        const a = toLocal(fromTarget, opts.y0);
        const b = toLocal(toTarget, opts.y1);
        beams.push({ x0: a.x, y0: a.y, x1: b.x, y1: b.y, w: opts.width || 6, color: opts.color || '#38bdf8', dur: 0.24, t: 0 });
        api.burst(b.x, { y: b.y, count: 10, colors: [opts.color || '#38bdf8', '#ffffff'], speed: 120, ringRadius: 36 });
      },
      popup(target, text, kind = 'chip', opts = {}) {
        const pt = toLocal(target, opts.y);
        const el = document.createElement('div');
        el.className = `qfx-float-num is-${kind}`;
        el.textContent = String(text || '');
        el.style.left = `${Math.round(pt.x + (Math.random() - 0.5) * 26)}px`;
        el.style.top = `${Math.round(pt.y)}px`;
        popLayer.appendChild(el);
        setTimeout(() => el.remove(), 920);
      },
      shake() {
        container.classList.remove('qfx-shake');
        void container.offsetWidth;
        container.classList.add('qfx-shake');
        setTimeout(() => container.classList.remove('qfx-shake'), 320);
      },
      cutIn(title, eyebrow = 'ULTIMATE RESONANCE · 伴学奥义') {
        const pet = window.__QIMO_GET_ACTIVE_PET__?.();
        const sprite = pet?.sprites?.celebrate || pet?.sprites?.cheer || pet?.sprites?.idle || '';
        const box = document.createElement('div');
        box.className = 'qfx-cutin';
        if (sprite) {
          const img = document.createElement('img');
          img.src = sprite;
          img.alt = pet?.name || 'companion';
          box.appendChild(img);
        }
        const txt = document.createElement('div');
        txt.className = 'qfx-cutin-text';
        const ey = document.createElement('div');
        ey.className = 'qfx-cutin-eyebrow';
        ey.textContent = eyebrow;
        const h = document.createElement('div');
        h.className = 'qfx-cutin-title';
        h.textContent = `${pet?.name ? pet.name.split('·')[0].trim() + ' · ' : ''}${title}`;
        txt.appendChild(ey);
        txt.appendChild(h);
        box.appendChild(txt);
        container.appendChild(box);
        api.burst(cw * 0.5, { y: ch * 0.5, count: 36, colors: ['#fde047', '#38bdf8', '#f472b6', '#ffffff'], stars: true, speed: 240, ringRadius: 140 });
        api.shake();
        setTimeout(() => box.remove(), 1200);
      },
      destroy() {
        if (rafId) cancelAnimationFrame(rafId);
        rafId = 0;
        particles.length = slashes.length = rings.length = beams.length = 0;
        canvas.remove();
        popLayer.remove();
        activeEngines.delete(container);
      }
    };
    activeEngines.set(container, api);
    return api;
  }

  function bindTiltCards(root) {
    if (!root) return;
    root.querySelectorAll('.qfx-tilt-card').forEach(card => {
      if (card.dataset.qfxTiltBound) return;
      card.dataset.qfxTiltBound = '1';
      const onMove = (e) => {
        const r = card.getBoundingClientRect();
        if (!r.width || !r.height) return;
        const cx = (e.touches ? e.touches[0].clientX : e.clientX) - r.left;
        const cy = (e.touches ? e.touches[0].clientY : e.clientY) - r.top;
        const nx = (cx / r.width) * 2 - 1;
        const ny = (cy / r.height) * 2 - 1;
        card.classList.add('is-tilting');
        card.style.setProperty('--qfx-rx', `${(-ny * 11).toFixed(2)}deg`);
        card.style.setProperty('--qfx-ry', `${(nx * 13).toFixed(2)}deg`);
        card.style.setProperty('--qfx-px', `${Math.round((cx / r.width) * 100)}%`);
        card.style.setProperty('--qfx-py', `${Math.round((cy / r.height) * 100)}%`);
        card.style.setProperty('--qfx-foil', '0.88');
      };
      const onLeave = () => {
        card.classList.remove('is-tilting');
        card.style.setProperty('--qfx-rx', '0deg');
        card.style.setProperty('--qfx-ry', '0deg');
        card.style.setProperty('--qfx-foil', '0');
      };
      card.addEventListener('pointermove', onMove, { passive: true });
      card.addEventListener('pointerleave', onLeave, { passive: true });
      card.addEventListener('pointercancel', onLeave, { passive: true });
    });
  }

  window.__QIMO_GAME_FX__ = {
    attach: createEngine,
    bindTilt: bindTiltCards
  };
})();
"""
