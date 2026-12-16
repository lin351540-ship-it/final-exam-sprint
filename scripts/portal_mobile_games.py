"""v7.1 Four Mobile-First Touch Study Mini-Games (expanding Creative Workshop from 6 -> 10 games):
1) ⚡ 真假闪电判 (Flash Judge — Tinder-style swipe left/right true/false rapid combo drill)
2) 🧩 考点 2048 · 知识进化台 (Study 2048 — 4x4 touch/keyboard merge from 懵懂 -> 满绩卷王 with quiz bonus checkpoints)
3) 🌧️ 考点节奏雨 (Term Rain — 3-lane arcade catcher catching the right term falling for the prompt)
4) 🔤 术语 Wordle · 每日一词 (Term Wordle — 6-try Chinese/English course-term deduction puzzle with shareable grid)
100% offline, zero external assets, strict Hash-CSP compliant (zero static inline style attributes).
"""

CSS = r"""
/* ===== v7.2 Mobile-First 4 Study Mini-Games (Unified Glassmorphic Stage & Tactile Bevels) ===== */
.mg-stage{
  position:relative;display:grid;gap:12px;padding:16px;border-radius:20px;
  background:linear-gradient(155deg,color-mix(in srgb,var(--skin-grad-a,var(--accent)) 6%,var(--theme-surface-glass,var(--surface))),var(--theme-surface-glass,var(--surface)));
  border:1.5px solid color-mix(in srgb,var(--accent) 24%,var(--line));
  box-shadow:inset 0 1px 0 rgba(255,255,255,.78),inset 0 -1px 0 color-mix(in srgb,var(--accent) 10%,transparent),0 16px 34px -18px rgba(15,23,42,.24);
}
:root[data-theme=dark] .mg-stage{
  box-shadow:inset 0 1px 0 rgba(255,255,255,.14),inset 0 -1px 0 rgba(0,0,0,.35),0 18px 38px -16px rgba(0,0,0,.74);
}
.mg-head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px}
.mg-title{margin:0;font:780 1.06rem/1.3 var(--font-serif);color:var(--ink)}
.mg-hud{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.mg-pill{
  padding:4px 11px;border-radius:999px;font:720 .76rem/1.3 var(--font-sans);
  background:var(--wash);color:var(--accent);font-variant-numeric:tabular-nums;
  border:1px solid color-mix(in srgb,var(--accent) 22%,transparent);
}
.mg-pill.warn{background:rgba(245,158,11,.16);color:#b45309;border-color:rgba(245,158,11,.36)}
.mg-pill.ok{background:rgba(16,185,129,.16);color:#047857;border-color:rgba(16,185,129,.34)}
.mg-pill.fever{background:linear-gradient(135deg,#f59e0b,#ea580c);color:#fff;border-color:#fde68a;box-shadow:0 4px 12px -4px rgba(245,158,11,.6)}
:root[data-theme=dark] .mg-pill.warn{color:#fcd34d;background:rgba(245,158,11,.22)}
:root[data-theme=dark] .mg-pill.ok{color:#6ee7b7;background:rgba(16,185,129,.22)}
.mg-desc{margin:0;font-size:.82rem;color:var(--muted);line-height:1.5}

/* 1. Flash Judge (Swipe Left/Right + Directional Tilt Stamp Overlays) */
.fj-arena{
  position:relative;min-height:228px;display:grid;place-items:center;padding:8px 4px;
  touch-action:pan-y;user-select:none;overflow:hidden;border-radius:16px;
}
.fj-card{
  position:relative;width:min(520px,100%);padding:20px 18px 18px;border-radius:18px;
  background:linear-gradient(165deg,var(--paper),color-mix(in srgb,var(--sub) 55%,var(--paper)));
  border:2px solid color-mix(in srgb,var(--accent) 28%,var(--line));
  box-shadow:inset 0 1px 0 rgba(255,255,255,.78),0 18px 36px -18px rgba(15,23,42,.34);
  display:grid;gap:11px;cursor:grab;
  transition:transform .24s var(--spring-ease,cubic-bezier(.22,1,.36,1)),border-color .18s ease,box-shadow .2s ease;
}
:root[data-theme=dark] .fj-card{
  box-shadow:inset 0 1px 0 rgba(255,255,255,.12),0 20px 40px -16px rgba(0,0,0,.76);
}
.fj-card:hover:not(.dragging){transform:translateY(-2px);border-color:color-mix(in srgb,var(--accent) 50%,var(--line))}
.fj-card.dragging{transition:none;cursor:grabbing}
.fj-card.hit-ok{border-color:#10b981;background:color-mix(in srgb,#10b981 12%,var(--paper));box-shadow:0 0 0 3px rgba(16,185,129,.22),0 16px 32px -16px rgba(16,185,129,.42)}
.fj-card.hit-bad{border-color:#ef4444;background:color-mix(in srgb,#ef4444 12%,var(--paper));box-shadow:0 0 0 3px rgba(239,68,68,.20),0 16px 32px -16px rgba(239,68,68,.40)}
.fj-stamp{
  position:absolute;top:12px;padding:4px 12px;border-radius:10px;
  font:850 .86rem/1.2 var(--font-sans);letter-spacing:.06em;pointer-events:none;
  opacity:0;transform:scale(.88);transition:opacity .12s ease,transform .12s ease;z-index:3;
}
.fj-stamp-true{left:14px;color:#047857;background:rgba(16,185,129,.18);border:2px solid #10b981;transform:rotate(-8deg) scale(.9)}
.fj-stamp-false{right:14px;color:#b91c1c;background:rgba(239,68,68,.16);border:2px solid #ef4444;transform:rotate(8deg) scale(.9)}
:root[data-theme=dark] .fj-stamp-true{color:#6ee7b7;background:rgba(16,185,129,.28)}
:root[data-theme=dark] .fj-stamp-false{color:#fca5a5;background:rgba(239,68,68,.28)}
.fj-tag{font:750 .74rem/1.2 var(--font-sans);color:var(--accent);letter-spacing:.04em}
.fj-stmt{margin:0;font:650 .98rem/1.58 var(--font-sans);color:var(--ink)}
.fj-explain{
  margin:0;padding:10px 12px;border-radius:12px;background:var(--sub);
  border-inline-start:3px solid var(--accent);font-size:.82rem;color:var(--ink);line-height:1.54;
}
.fj-acts{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.fj-btn{
  min-height:48px;border-radius:14px;border:1.5px solid var(--line);
  font:760 .9rem/1.2 var(--font-sans);cursor:pointer;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.52),0 6px 14px -10px rgba(15,23,42,.25);
  transition:transform .18s var(--spring-ease,cubic-bezier(.22,1,.36,1)),box-shadow .18s ease;
}
.fj-btn:hover{transform:translateY(-1px)}
.fj-btn:active{transform:scale(.96)}
.fj-btn.false-btn{background:rgba(239,68,68,.12);border-color:rgba(239,68,68,.42);color:#b91c1c}
.fj-btn.true-btn{background:rgba(16,185,129,.14);border-color:rgba(16,185,129,.44);color:#047857}
:root[data-theme=dark] .fj-btn{box-shadow:inset 0 1px 0 rgba(255,255,255,.1)}
:root[data-theme=dark] .fj-btn.false-btn{color:#fca5a5;background:rgba(239,68,68,.20)}
:root[data-theme=dark] .fj-btn.true-btn{color:#6ee7b7;background:rgba(16,185,129,.20)}

/* 2. Study 2048 (Rich Gradients, Dark-Mode Contrast & Merge Pop) */
.g2048-wrap{display:grid;justify-items:center;gap:10px}
.g2048-board{
  width:min(332px,100%);aspect-ratio:1/1;padding:9px;border-radius:18px;
  background:color-mix(in srgb,var(--accent) 14%,var(--sub));
  border:1.5px solid color-mix(in srgb,var(--accent) 26%,var(--line));
  box-shadow:inset 0 2px 8px rgba(15,23,42,.10),0 12px 26px -18px rgba(15,23,42,.28);
  display:grid;grid-template-columns:repeat(4,minmax(0,1fr));grid-template-rows:repeat(4,minmax(0,1fr));
  gap:7px;touch-action:none;user-select:none;
}
:root[data-theme=dark] .g2048-board{
  background:rgba(15,23,42,.72);border-color:rgba(148,163,184,.26);
  box-shadow:inset 0 2px 10px rgba(0,0,0,.55),0 14px 30px -16px rgba(0,0,0,.75);
}
.g2048-cell{
  border-radius:11px;display:grid;place-items:center;align-content:center;text-align:center;padding:2px;
  background:color-mix(in srgb,var(--paper) 62%,transparent);
  border:1px solid color-mix(in srgb,var(--line) 65%,transparent);
  font:800 .78rem/1.15 var(--font-sans);color:var(--ink);
  transition:transform .16s var(--spring-ease,cubic-bezier(.22,1,.36,1)),background .18s ease;
}
:root[data-theme=dark] .g2048-cell{background:rgba(30,41,59,.62);border-color:rgba(148,163,184,.16)}
.g2048-cell.merged{animation:g2048-pop .26s var(--spring-ease,cubic-bezier(.22,1,.36,1))}
.g2048-cell.spawned{animation:g2048-spawn .20s ease-out}
@keyframes g2048-pop{0%{transform:scale(.82)}55%{transform:scale(1.14)}100%{transform:scale(1)}}
@keyframes g2048-spawn{0%{transform:scale(.45);opacity:.3}100%{transform:scale(1);opacity:1}}
.g2048-cell small{display:block;font-size:.62rem;opacity:.84;font-weight:750;margin-top:1px}
.g2048-cell[data-lv="2"]{background:linear-gradient(145deg,#f1f5f9,#cbd5e1);color:#0f172a;box-shadow:inset 0 1px 0 rgba(255,255,255,.8)}
.g2048-cell[data-lv="4"]{background:linear-gradient(145deg,#dbeafe,#93c5fd);color:#1e3a8a;box-shadow:inset 0 1px 0 rgba(255,255,255,.75)}
.g2048-cell[data-lv="8"]{background:linear-gradient(145deg,#d1fae5,#6ee7b7);color:#064e3b;box-shadow:inset 0 1px 0 rgba(255,255,255,.65)}
.g2048-cell[data-lv="16"]{background:linear-gradient(145deg,#fef3c7,#fcd34d);color:#78350f;box-shadow:inset 0 1px 0 rgba(255,255,255,.7)}
.g2048-cell[data-lv="32"]{background:linear-gradient(145deg,#ffedd5,#fb923c);color:#7c2d12;box-shadow:0 4px 10px -6px rgba(249,115,22,.5)}
.g2048-cell[data-lv="64"]{background:linear-gradient(145deg,#ffe4e6,#fb7185);color:#881337;box-shadow:0 4px 12px -6px rgba(244,63,94,.55)}
.g2048-cell[data-lv="128"]{background:linear-gradient(145deg,#ede9fe,#a78bfa);color:#2e1065;box-shadow:0 6px 14px -6px rgba(139,92,246,.55)}
.g2048-cell[data-lv="256"]{background:linear-gradient(135deg,#0ea5e9,#6366f1);color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.35);box-shadow:0 6px 16px -6px rgba(99,102,241,.65)}
.g2048-cell[data-lv="512"]{background:linear-gradient(135deg,#f59e0b,#dc2626);color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.35);box-shadow:0 8px 18px -6px rgba(239,68,68,.65)}
.g2048-cell[data-lv="1024"],.g2048-cell[data-lv="2048"]{background:linear-gradient(135deg,#ec4899,#8b5cf6,#06b6d4);color:#fff;text-shadow:0 1px 3px rgba(0,0,0,.45);box-shadow:0 8px 22px -6px rgba(236,72,153,.72)}
:root[data-theme=dark] .g2048-cell[data-lv="2"]{background:linear-gradient(145deg,#334155,#1e293b);color:#e2e8f0;border-color:rgba(148,163,184,.28);box-shadow:inset 0 1px 0 rgba(255,255,255,.12)}
:root[data-theme=dark] .g2048-cell[data-lv="4"]{background:linear-gradient(145deg,#1e3a8a,#1d4ed8);color:#dbeafe;border-color:rgba(147,197,253,.35);box-shadow:inset 0 1px 0 rgba(255,255,255,.14)}
:root[data-theme=dark] .g2048-cell[data-lv="8"]{background:linear-gradient(145deg,#065f46,#059669);color:#d1fae5;border-color:rgba(110,231,183,.35);box-shadow:inset 0 1px 0 rgba(255,255,255,.14)}
:root[data-theme=dark] .g2048-cell[data-lv="16"]{background:linear-gradient(145deg,#92400e,#d97706);color:#fef3c7;border-color:rgba(252,211,77,.35)}
:root[data-theme=dark] .g2048-cell[data-lv="32"]{background:linear-gradient(145deg,#9a3412,#ea580c);color:#ffedd5}
:root[data-theme=dark] .g2048-cell[data-lv="64"]{background:linear-gradient(145deg,#9f1239,#e11d48);color:#ffe4e6}
:root[data-theme=dark] .g2048-cell[data-lv="128"]{background:linear-gradient(145deg,#5b21b6,#7c3aed);color:#ede9fe}
.g2048-pad{display:grid;grid-template-columns:repeat(3,48px);gap:6px;justify-content:center}
.g2048-pad button{
  min-height:42px;border-radius:12px;border:1.5px solid var(--line);background:var(--surface);
  color:var(--ink);font:750 1rem/1 var(--font-sans);cursor:pointer;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.5);transition:transform .15s ease,border-color .15s ease;
}
.g2048-pad button:hover{border-color:var(--accent)}
.g2048-pad button:active{transform:scale(.93)}
.g2048-quiz-banner{
  width:min(480px,100%);padding:13px;border-radius:15px;
  background:color-mix(in srgb,var(--accent) 10%,var(--paper));
  border:1.5px solid var(--accent);display:grid;gap:8px;
  box-shadow:0 12px 24px -16px color-mix(in srgb,var(--accent) 45%,transparent);
}
.g2048-quiz-opts{display:grid;gap:7px}
.g2048-quiz-opts button{
  min-height:40px;text-align:left;padding:7px 12px;border-radius:11px;border:1.5px solid var(--line);
  background:var(--surface);color:var(--ink);cursor:pointer;font-size:.84rem;
  transition:transform .16s ease,border-color .16s ease;
}
.g2048-quiz-opts button:hover{border-color:var(--accent);transform:translateY(-1px)}

/* 3. Term Rain (60fps rAF Translate3d + Catcher Aura Pulse) */
.rain-prompt{
  padding:10px 13px;border-radius:13px;background:var(--sub);border:1.5px solid color-mix(in srgb,var(--accent) 22%,var(--line));
  font:650 .86rem/1.48 var(--font-sans);color:var(--ink);
}
.rain-field{
  position:relative;height:256px;border-radius:18px;overflow:hidden;
  background:linear-gradient(180deg,color-mix(in srgb,var(--skin-grad-a) 12%,var(--paper)),color-mix(in srgb,var(--skin-grad-c) 16%,var(--sub)));
  border:1.5px solid color-mix(in srgb,var(--accent) 30%,var(--line));
  box-shadow:inset 0 2px 14px rgba(15,23,42,.08);
  display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
  touch-action:manipulation;user-select:none;transition:box-shadow .22s ease,border-color .22s ease;
}
.rain-field.combo-hit{
  border-color:#f59e0b;box-shadow:inset 0 0 22px rgba(245,158,11,.18),0 0 0 3px rgba(245,158,11,.18);
}
.rain-lane{
  position:relative;border-right:1px dashed color-mix(in srgb,var(--line) 70%,transparent);
  cursor:pointer;transition:background .16s ease;
}
.rain-lane:last-child{border-right:0}
.rain-lane.active{background:color-mix(in srgb,var(--accent) 11%,transparent)}
.rain-drop{
  position:absolute;top:0;left:6px;right:6px;padding:7px 6px;border-radius:11px;text-align:center;
  background:var(--surface);border:1.5px solid color-mix(in srgb,var(--accent) 46%,var(--line));
  color:var(--ink);font:720 .78rem/1.25 var(--font-sans);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.6),0 8px 18px -8px rgba(15,23,42,.35);
  pointer-events:none;will-change:transform;
}
:root[data-theme=dark] .rain-drop{box-shadow:inset 0 1px 0 rgba(255,255,255,.14),0 8px 18px -6px rgba(0,0,0,.65)}
.rain-catcher{
  position:absolute;bottom:8px;left:8px;right:8px;height:32px;border-radius:999px;
  background:linear-gradient(90deg,var(--skin-grad-a),var(--skin-grad-b));
  color:#fff;font:780 .75rem/32px var(--font-sans);text-align:center;
  box-shadow:0 0 0 3px color-mix(in srgb,var(--skin-grad-a) 26%,transparent),0 6px 16px -4px color-mix(in srgb,var(--skin-grad-b) 72%,transparent);
  pointer-events:none;transition:transform .16s ease;
}
.rain-catcher.pulse{animation:rain-catcher-pulse .34s var(--spring-ease,cubic-bezier(.22,1,.36,1))}
@keyframes rain-catcher-pulse{
  0%{transform:scale(1);box-shadow:0 0 0 3px rgba(245,158,11,.35),0 6px 16px -4px rgba(245,158,11,.7)}
  50%{transform:scale(1.07);box-shadow:0 0 0 9px rgba(245,158,11,.25),0 10px 24px -2px rgba(245,158,11,.85)}
  100%{transform:scale(1)}
}
.rain-ctrl{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.rain-ctrl button{
  min-height:44px;border-radius:12px;border:1.5px solid var(--line);background:var(--surface);
  color:var(--ink);font:720 .84rem/1 var(--font-sans);cursor:pointer;
  transition:transform .15s ease,border-color .15s ease;
}
.rain-ctrl button.active{border-color:var(--accent);background:var(--wash);color:var(--accent)}
.rain-ctrl button:active{transform:scale(.95)}

/* 4. Term Wordle (Tile Flip/Shake + Touch Backspace & Clear) */
.wd-grid{display:grid;gap:7px;justify-content:center}
.wd-row{display:flex;gap:7px;justify-content:center}
.wd-row.shake{animation:wd-row-shake .36s ease}
@keyframes wd-row-shake{0%,100%{transform:translateX(0)}20%{transform:translateX(-6px)}45%{transform:translateX(6px)}70%{transform:translateX(-4px)}}
.wd-box{
  width:46px;height:46px;border-radius:12px;display:grid;place-items:center;
  border:2px solid var(--line);background:var(--paper);
  font:800 1.08rem/1 var(--font-sans);color:var(--ink);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.55);
  transition:transform .2s var(--spring-ease,cubic-bezier(.22,1,.36,1)),border-color .18s ease;
}
.wd-box.filled{border-color:var(--accent);transform:scale(1.04)}
.wd-box.exact{background:linear-gradient(145deg,#10b981,#059669);border-color:#047857;color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.25)}
.wd-box.present{background:linear-gradient(145deg,#f59e0b,#d97706);border-color:#b45309;color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.25)}
.wd-box.absent{background:#475569;border-color:#334155;color:#f8fafc}
.wd-row.reveal .wd-box{animation:wd-tile-flip .42s var(--spring-ease,cubic-bezier(.22,1,.36,1))}
@keyframes wd-tile-flip{0%{transform:rotateX(90deg) scale(.92)}65%{transform:rotateX(-8deg) scale(1.04)}100%{transform:rotateX(0) scale(1)}}
.wd-form{display:flex;gap:8px;max-width:440px;width:100%;margin-inline:auto}
.wd-input{flex:1;min-height:44px;padding:6px 12px;border-radius:12px;border:1.5px solid var(--line);background:var(--surface);color:var(--ink);font:650 .92rem/1.2 var(--font-sans)}
.wd-bank{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;max-width:520px;margin-inline:auto}
.wd-chip{
  min-height:38px;min-width:38px;padding:5px 11px;border-radius:11px;border:1.5px solid var(--line);
  background:var(--surface);color:var(--ink);font:750 .88rem/1 var(--font-sans);cursor:pointer;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.5);
  transition:transform .15s var(--spring-ease,cubic-bezier(.22,1,.36,1)),border-color .15s ease;
}
.wd-chip:hover{border-color:var(--accent);color:var(--accent);transform:translateY(-1px)}
.wd-chip:active{transform:scale(.93)}
.wd-chip.wd-chip-act{
  background:color-mix(in srgb,var(--accent) 12%,var(--surface));border-color:color-mix(in srgb,var(--accent) 34%,var(--line));
  color:var(--accent);padding-inline:13px;font-size:.82rem;
}
@media (max-width:680px){
  .mg-stage{padding:12px 11px;gap:9px;border-radius:16px}
  .fj-card{padding:16px 14px}
  .g2048-board{width:min(276px,100%);padding:7px;gap:5px}
  .g2048-pad{grid-template-columns:repeat(3,44px);gap:5px}
  .g2048-pad button{min-height:38px}
  .rain-field{height:232px}
  .wd-box{width:40px;height:40px;font-size:1rem}
  .wd-chip{min-height:36px;padding:4px 10px}
}
"""

JS = r"""
(() => {
  const vib = (ms) => { try { navigator.vibrate?.(ms); } catch {} };
  const esc = (s) => String(s ?? '').replace(/\s+/g, ' ').trim();
  const playSfx = (ev, opts) => {
    try {
      const audio = window.__QIMO_AUDIO__;
      if (!audio || audio.isMuted?.()) return;
      audio.play?.(ev, opts);
    } catch {}
  };

  function collectKnowledgeItems() {
    const out = [];
    const chs = (course?.chapters || []).filter(c => c && !c.gallery);
    for (const ch of chs) {
      for (const q of (ch.quiz || [])) {
        const title = esc(plain(readableSources(q.q || '')));
        const ans = esc(plain(readableSources(q.a || '')));
        if (title && ans) out.push({ chId: ch.id, topic: title, detail: ans, type: q.type || '考点' });
      }
      for (const sec of (ch.full || [])) {
        const heading = esc(plain(readableSources(sec.heading || '')));
        const body = esc(plain(readableSources((sec.bullets && sec.bullets[0]) || sec.body || '')));
        if (heading && body) out.push({ chId: ch.id, topic: heading, detail: body, type: '精读要点' });
      }
    }
    for (const c of (course?.cards || [])) {
      const q = esc(plain(readableSources(c.q || c.title || '')));
      const a = esc(plain(readableSources(c.a || c.fullAnswer || '')));
      if (q && a) out.push({ chId: c.chapter || '', topic: q, detail: a, type: '冲刺闪卡' });
    }
    for (const os of (course?.one_sentence_list || [])) {
      const t = esc(plain(readableSources(os.topic || '')));
      const s = esc(plain(readableSources(os.sentence || '')));
      if (t && s) out.push({ chId: '', topic: t, detail: s, type: '必背一句' });
    }
    if (!out.length) {
      out.push({ chId: '', topic: '核心概念', detail: '围绕老师课堂重点逐章掌握关键结论与判别标准。', type: '演示' });
    }
    return out;
  }

  function extractShortTerms(items) {
    const terms = [];
    const seen = new Set();
    const pushTerm = (term, hint, chId) => {
      const clean = term.replace(/[（(].*?[）)]/g, '').replace(/[0-9.\s：:，,。；;、？?！!《》“”"']/g, '').trim();
      if (clean.length >= 2 && clean.length <= 6 && !seen.has(clean)) {
        seen.add(clean);
        terms.push({ word: clean, hint: hint.slice(0, 72), chId });
      }
    };
    for (const os of (course?.one_sentence_list || [])) {
      pushTerm(esc(plain(os.topic || '')), esc(plain(os.sentence || '')), '');
    }
    for (const it of items) {
      if (it.type === '名词解释' || it.topic.length <= 10) {
        pushTerm(it.topic, it.detail, it.chId);
      }
    }
    for (const kw of (course?.keywords || [])) {
      const hit = items.find(x => x.topic.includes(kw) || x.detail.includes(kw));
      pushTerm(String(kw), hit ? hit.detail : `与《${course?.course || '本课程'}》直接相关的核心关键词`, hit?.chId || '');
    }
    if (!terms.length) {
      terms.push({ word: '核心考点', hint: '期末复习最关键的得分知识点', chId: '' });
    }
    return terms;
  }

  /* =========================================================================
     Game 1: ⚡ 真假闪电判 (Flash Judge — Swipe Left/Right)
     ========================================================================= */
  let fjDeck = [], fjIdx = 0, fjScore = 0, fjCombo = 0, fjFeedback = null, fjTimer = 0;

  function unmountFlashJudge() {
    clearTimeout(fjTimer);
    fjTimer = 0;
  }

  function buildFlashJudgeDeck() {
    const raw = collectKnowledgeItems();
    const pool = raw.filter(x => x.topic.length <= 34 && x.detail.length >= 12);
    const src = pool.length >= 2 ? pool : raw;
    const deck = [];
    for (let i = 0; i < Math.min(18, src.length); i++) {
      const a = src[i];
      const b = src[(i + 1) % src.length];
      const isTrue = (i % 2 === 0) || src.length < 2;
      const shownDetail = isTrue ? a.detail.slice(0, 68) : b.detail.slice(0, 68);
      deck.push({
        chId: a.chId,
        isTrue,
        statement: `【${a.topic.replace(/^[0-9.]+\s*/, '').slice(0, 22)}】→ ${shownDetail}`,
        truth: `正确对应：「${a.topic.slice(0, 20)}」应为 ${a.detail.slice(0, 72)}`
      });
    }
    for (let i = deck.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [deck[i], deck[j]] = [deck[j], deck[i]];
    }
    return deck;
  }

  function renderFlashJudge(host) {
    if (!fjDeck.length) fjDeck = buildFlashJudgeDeck();
    const wrap = node('section', '', 'mg-stage');
    const head = node('div', '', 'mg-head');
    head.append(
      node('h3', '⚡ 真假闪电判 · 单手左右滑', 'mg-title'),
      (() => {
        const hud = node('div', '', 'mg-hud');
        hud.append(
          node('span', `得分 ${fjScore}`, 'mg-pill ok'),
          node('span', `连击 ×${fjCombo}`, 'mg-pill ' + (fjCombo >= 3 ? 'fever' : 'warn')),
          node('span', `${Math.min(fjIdx + 1, fjDeck.length)} / ${fjDeck.length}`, 'mg-pill')
        );
        return hud;
      })()
    );
    wrap.append(head, node('p', '左滑 / 点「有陷阱」判错，右滑 / 点「完全正确」判对，专治期末概念张冠李戴！', 'mg-desc'));

    const item = fjDeck[fjIdx % fjDeck.length];
    const arena = node('div', '', 'fj-arena');
    const card = node('article', '', 'fj-card' + (fjFeedback ? (fjFeedback.ok ? ' hit-ok' : ' hit-bad') : ''));
    const stampTrue = node('span', '✓ 正确', 'fj-stamp fj-stamp-true');
    const stampFalse = node('span', '✕ 陷阱', 'fj-stamp fj-stamp-false');
    if (fjFeedback) {
      if (fjFeedback.userSaysTrue) stampTrue.style.opacity = '1';
      else stampFalse.style.opacity = '1';
    }
    card.append(
      stampTrue,
      stampFalse,
      node('span', '⚡ 闪电辨析命题（左右滑动或点下方按钮）', 'fj-tag'),
      node('p', item.statement, 'fj-stmt')
    );
    if (fjFeedback) {
      card.append(node('p', (fjFeedback.ok ? '✓ 判定正确！' : '✕ 掉陷阱啦！') + item.truth, 'fj-explain'));
    }

    const answer = (userSaysTrue) => {
      if (fjFeedback) return;
      const ok = userSaysTrue === item.isTrue;
      if (ok) {
        fjCombo++; fjScore += 10 + Math.min(20, fjCombo * 2);
        vib(22);
        playSfx(fjCombo >= 2 ? 'combo' : 'quiz_pass', { combo: fjCombo });
        if (item.chId) window.__QIMO_PG_SCOPE__?.markCovered?.(item.chId);
        if (fjCombo >= 3) window.__QIMO_PET_SAY__?.('cheer', `闪电判 ${fjCombo} 连击！概念分辨超稳！`, 3000);
      } else {
        fjCombo = 0; vib([35, 30, 35]);
        playSfx('quiz_miss');
      }
      fjFeedback = { ok, userSaysTrue };
      render();
      clearTimeout(fjTimer);
      fjTimer = setTimeout(() => {
        fjFeedback = null;
        fjIdx = (fjIdx + 1) % fjDeck.length;
        if (fjIdx === 0) fjDeck = buildFlashJudgeDeck();
        playSfx('card_flip');
        if (by('fj-false-btn') || by('fj-true-btn')) render();
      }, ok ? 720 : 1650);
    };

    let sx = 0, dx = 0, dragging = false;
    card.addEventListener('pointerdown', (e) => {
      if (fjFeedback) return;
      dragging = true; sx = e.clientX; dx = 0;
      card.classList.add('dragging');
      try { card.setPointerCapture(e.pointerId); } catch {}
    });
    card.addEventListener('pointermove', (e) => {
      if (!dragging) return;
      dx = e.clientX - sx;
      card.style.transform = `translate3d(${dx}px,0,0) rotate(${(dx * 0.055).toFixed(1)}deg)`;
      const ratio = Math.min(1, Math.abs(dx) / 72);
      stampTrue.style.opacity = dx > 10 ? ratio.toFixed(2) : '0';
      stampFalse.style.opacity = dx < -10 ? ratio.toFixed(2) : '0';
    });
    const endSwipe = () => {
      if (!dragging) return;
      dragging = false; card.classList.remove('dragging'); card.style.transform = '';
      stampTrue.style.opacity = '0'; stampFalse.style.opacity = '0';
      if (dx > 64) answer(true);
      else if (dx < -64) answer(false);
    };
    card.addEventListener('pointerup', endSwipe);
    card.addEventListener('pointercancel', endSwipe);

    arena.append(card);
    const acts = node('div', '', 'fj-acts');
    acts.append(
      button('← 左滑 · 有陷阱 (错)', () => answer(false), { className: 'fj-btn false-btn', id: 'fj-false-btn' }),
      button('完全正确 (对) · 右滑 →', () => answer(true), { className: 'fj-btn true-btn', id: 'fj-true-btn' })
    );
    wrap.append(arena, acts);
    host.append(wrap);
  }

  /* =========================================================================
     Game 2: 🧩 考点 2048 · 知识进化台
     ========================================================================= */
  const RANKS_2048 = {
    2: '懵懂', 4: '翻书', 8: '眼熟', 16: '背过', 32: '熟练',
    64: '刷透', 128: '稳过', 256: '高分', 512: '满绩', 1024: '学神', 2048: '卷王'
  };
  let g2048 = null, g2048Score = 0, g2048Best = 0, g2048BonusQ = null;
  let g2048MergedCells = new Set(), g2048SpawnCell = '';

  function unmount2048() {
    g2048MergedCells.clear();
    g2048SpawnCell = '';
  }
  function init2048() {
    g2048 = Array.from({ length: 4 }, () => [0, 0, 0, 0]);
    g2048Score = 0; g2048BonusQ = null;
    g2048MergedCells.clear(); g2048SpawnCell = '';
    spawn2048(); spawn2048();
  }
  function spawn2048() {
    const empty = [];
    for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) if (!g2048[r][c]) empty.push([r, c]);
    if (!empty.length) return;
    const [r, c] = empty[Math.floor(Math.random() * empty.length)];
    g2048[r][c] = Math.random() < 0.85 ? 2 : 4;
    g2048SpawnCell = `${r},${c}`;
  }
  function slideLine(arr) {
    const vals = arr.filter(Boolean);
    let gained = 0, highestMerged = 0;
    const mergedIndices = [];
    for (let i = 0; i < vals.length - 1; i++) {
      if (vals[i] === vals[i + 1]) {
        vals[i] *= 2; gained += vals[i];
        mergedIndices.push(i);
        if (vals[i] > highestMerged) highestMerged = vals[i];
        vals.splice(i + 1, 1);
      }
    }
    while (vals.length < 4) vals.push(0);
    return { line: vals, gained, highestMerged, mergedIndices };
  }
  function move2048(dir) {
    if (!g2048 || g2048BonusQ) return;
    let moved = false, gainedTotal = 0, maxMerge = 0;
    const mergedSet = new Set();
    const clone = g2048.map(r => r.slice());
    if (dir === 'left' || dir === 'right') {
      for (let r = 0; r < 4; r++) {
        const src = dir === 'right' ? clone[r].slice().reverse() : clone[r];
        const res = slideLine(src);
        const out = dir === 'right' ? res.line.reverse() : res.line;
        if (out.some((v, i) => v !== clone[r][i])) moved = true;
        for (const mi of res.mergedIndices) mergedSet.add(`${r},${dir === 'right' ? 3 - mi : mi}`);
        clone[r] = out; gainedTotal += res.gained; maxMerge = Math.max(maxMerge, res.highestMerged);
      }
    } else {
      for (let c = 0; c < 4; c++) {
        const col = [clone[0][c], clone[1][c], clone[2][c], clone[3][c]];
        const src = dir === 'down' ? col.slice().reverse() : col;
        const res = slideLine(src);
        const out = dir === 'down' ? res.line.reverse() : res.line;
        for (const mi of res.mergedIndices) mergedSet.add(`${dir === 'down' ? 3 - mi : mi},${c}`);
        for (let r = 0; r < 4; r++) {
          if (out[r] !== clone[r][c]) moved = true;
          clone[r][c] = out[r];
        }
        gainedTotal += res.gained; maxMerge = Math.max(maxMerge, res.highestMerged);
      }
    }
    if (!moved) return;
    g2048 = clone;
    g2048MergedCells = mergedSet;
    g2048Score += gainedTotal;
    g2048Best = Math.max(g2048Best, g2048Score);
    spawn2048();
    vib(14);
    if (maxMerge >= 2048) playSfx('victory');
    else if (maxMerge >= 16) playSfx('combo', { combo: Math.min(6, Math.round(Math.log2(maxMerge))) });
    else if (gainedTotal > 0) playSfx('quiz_pass');
    else playSfx('ui_click');
    if (maxMerge >= 16 && Math.random() < 0.65) {
      const terms = extractShortTerms(collectKnowledgeItems());
      const pick = terms[Math.floor(Math.random() * terms.length)];
      const wrongs = terms.filter(t => t.word !== pick.word).slice(0, 2);
      const opts = [pick.word, ...wrongs.map(w => w.word)];
      for (let i = opts.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [opts[i], opts[j]] = [opts[j], opts[i]];
      }
      g2048BonusQ = { hint: pick.hint, answer: pick.word, opts, bonus: maxMerge * 2, chId: pick.chId };
    }
    render();
  }

  function renderStudy2048(host) {
    if (!g2048) init2048();
    const wrap = node('section', '', 'mg-stage');
    const head = node('div', '', 'mg-head');
    head.append(
      node('h3', '🧩 考点 2048 · 知识进化台', 'mg-title'),
      (() => {
        const hud = node('div', '', 'mg-hud');
        hud.append(
          node('span', `当前 ${g2048Score}`, 'mg-pill ok'),
          node('span', `最高 ${g2048Best}`, 'mg-pill'),
          button('重开', () => { playSfx('ui_click'); init2048(); render(); }, { className: 'starpet-mini-btn' })
        );
        return hud;
      })()
    );
    wrap.append(head, node('p', '在棋盘内上下左右滑动（或点方向键）合并段位：懵懂→翻书→眼熟→背过→满绩卷王！合成高阶触发考点双倍加分！', 'mg-desc'));

    const area = node('div', '', 'g2048-wrap');
    if (g2048BonusQ) {
      const qb = node('div', '', 'g2048-quiz-banner');
      qb.append(
        node('strong', `✨ 进化突破加分题（答对 +${g2048BonusQ.bonus} 分）`),
        node('p', `提示：${g2048BonusQ.hint}`, 'mg-desc')
      );
      const oWrap = node('div', '', 'g2048-quiz-opts');
      for (const opt of g2048BonusQ.opts) {
        oWrap.append(button(opt, () => {
          if (opt === g2048BonusQ.answer) {
            g2048Score += g2048BonusQ.bonus;
            g2048Best = Math.max(g2048Best, g2048Score);
            playSfx('combo', { combo: 4, crit: true });
            if (g2048BonusQ.chId) window.__QIMO_PG_SCOPE__?.markCovered?.(g2048BonusQ.chId);
            window.__QIMO_PET_SAY__?.('celebrate', `突破答对！+${g2048BonusQ.bonus} 分，段位飞升！`, 3200);
            vib(28);
          } else {
            playSfx('quiz_miss');
            window.__QIMO_PET_SAY__?.('study', `正确答案是「${g2048BonusQ.answer}」，记住它下次稳拿！`, 3200);
          }
          g2048BonusQ = null;
          render();
        }));
      }
      qb.append(oWrap);
      area.append(qb);
    }

    const board = node('div', '', 'g2048-board');
    board.id = 'g2048-board';
    for (let r = 0; r < 4; r++) {
      for (let c = 0; c < 4; c++) {
        const v = g2048[r][c];
        const coord = `${r},${c}`;
        const cellCls = 'g2048-cell' + (g2048MergedCells.has(coord) ? ' merged' : coord === g2048SpawnCell ? ' spawned' : '');
        const cell = node('div', '', cellCls);
        if (v) {
          cell.dataset.lv = String(v);
          cell.append(node('span', RANKS_2048[v] || String(v)), node('small', String(v)));
        }
        board.append(cell);
      }
    }
    g2048MergedCells.clear();
    g2048SpawnCell = '';
    let sx = 0, sy = 0;
    board.addEventListener('pointerdown', (e) => { sx = e.clientX; sy = e.clientY; });
    board.addEventListener('pointerup', (e) => {
      const dx = e.clientX - sx, dy = e.clientY - sy;
      if (Math.hypot(dx, dy) < 22) return;
      if (Math.abs(dx) > Math.abs(dy)) move2048(dx > 0 ? 'right' : 'left');
      else move2048(dy > 0 ? 'down' : 'up');
    });

    const pad = node('div', '', 'g2048-pad');
    pad.append(
      node('span', ''), button('↑', () => move2048('up')), node('span', ''),
      button('←', () => move2048('left')), button('↓', () => move2048('down')), button('→', () => move2048('right'))
    );
    area.append(board, pad);
    wrap.append(area);
    host.append(wrap);
  }

  /* =========================================================================
     Game 3: 🌧️ 考点节奏雨 (60fps rAF Delta-Time Translate3d Catcher)
     ========================================================================= */
  let rainRunning = false, rainRaf = 0, rainLastTs = 0, rainLane = 1, rainScore = 0, rainLives = 3, rainCombo = 0;
  let rainTarget = null, rainDrops = [], rainDropEls = [null, null, null], rainMsg = '点击「开始接词」或点任意轨道接住匹配定义的关键词！';
  let rainKeyBound = false;

  function onRainKey(e) {
    if (!rainRunning || !by('rain-field')) return;
    if (e.key === 'ArrowLeft' || e.key === 'a' || e.key === 'A') {
      rainLane = Math.max(0, rainLane - 1); updateRainLaneUI(); playSfx('ui_click');
    } else if (e.key === 'ArrowRight' || e.key === 'd' || e.key === 'D') {
      rainLane = Math.min(2, rainLane + 1); updateRainLaneUI(); playSfx('ui_click');
    } else if (e.key === 'ArrowDown' || e.key === 's' || e.key === 'S') {
      rainLane = 1; updateRainLaneUI(); playSfx('ui_click');
    }
  }

  function stopRain() {
    rainRunning = false;
    cancelAnimationFrame(rainRaf);
    rainRaf = 0;
    rainLastTs = 0;
    if (rainKeyBound) {
      window.removeEventListener('keydown', onRainKey);
      rainKeyBound = false;
    }
  }

  function spawnRainWave() {
    const terms = extractShortTerms(collectKnowledgeItems());
    const pick = terms[Math.floor(Math.random() * terms.length)];
    const distractors = terms.filter(t => t.word !== pick.word);
    const laneAns = Math.floor(Math.random() * 3);
    rainTarget = pick;
    rainDrops = [0, 1, 2].map((lane) => {
      if (lane === laneAns) return { lane, text: pick.word, correct: true, y: 6 };
      const alt = distractors.length ? distractors[(lane + Math.floor(Math.random() * distractors.length)) % distractors.length].word : '干扰项';
      return { lane, text: alt, correct: false, y: 6 };
    });
    mountRainWaveDOM();
  }

  function mountRainWaveDOM() {
    const field = by('rain-field');
    const prompt = by('rain-prompt');
    const hud = by('rain-hud');
    const status = by('rain-status');
    if (hud) {
      hud.replaceChildren(
        node('span', `得分 ${rainScore}`, 'mg-pill ok'),
        node('span', `连击 ×${rainCombo}`, 'mg-pill ' + (rainCombo >= 3 ? 'fever' : '')),
        node('span', `生命 ${'❤'.repeat(Math.max(0, rainLives)) || '0'}`, 'mg-pill warn')
      );
    }
    if (prompt) {
      prompt.textContent = rainTarget ? `🎯 请接住对应术语：${rainTarget.hint}` : rainMsg;
    }
    if (status) status.textContent = rainMsg;
    if (!field) return;
    const lanes = field.querySelectorAll('.rain-lane');
    rainDropEls = [null, null, null];
    lanes.forEach((laneEl, idx) => {
      laneEl.classList.toggle('active', idx === rainLane);
      laneEl.replaceChildren();
      const drop = rainDrops.find(d => d.lane === idx);
      if (drop && rainRunning) {
        const el = node('div', drop.text, 'rain-drop');
        el.style.transform = `translate3d(0,${drop.y.toFixed(1)}px,0)`;
        laneEl.append(el);
        rainDropEls[idx] = el;
      }
      if (idx === rainLane) {
        const catcher = node('div', '★ 接词槽', 'rain-catcher');
        catcher.id = 'rain-catcher';
        laneEl.append(catcher);
      }
    });
    updateRainCtrlButtons();
  }

  function updateRainLaneUI() {
    const field = by('rain-field');
    if (!field) return;
    const lanes = field.querySelectorAll('.rain-lane');
    let catcher = by('rain-catcher');
    if (!catcher) {
      catcher = node('div', '★ 接词槽', 'rain-catcher');
      catcher.id = 'rain-catcher';
    }
    lanes.forEach((laneEl, idx) => {
      laneEl.classList.toggle('active', idx === rainLane);
      if (idx === rainLane && catcher.parentElement !== laneEl) laneEl.append(catcher);
    });
    updateRainCtrlButtons();
  }

  function updateRainCtrlButtons() {
    const ctrl = by('rain-ctrl');
    if (!ctrl) return;
    [...ctrl.querySelectorAll('button')].forEach((b, idx) => {
      b.classList.toggle('active', idx === rainLane);
    });
  }

  function pulseRainCatcher(isCombo) {
    const field = by('rain-field');
    const catcher = by('rain-catcher');
    if (catcher) {
      catcher.classList.remove('pulse');
      void catcher.offsetWidth;
      catcher.classList.add('pulse');
      if (isCombo) window.__QIMO_VFX__?.playComboBurst?.(rainCombo, catcher);
    }
    if (field && isCombo) {
      field.classList.add('combo-hit');
      setTimeout(() => field.classList.remove('combo-hit'), 320);
    }
  }

  function rainFrame(ts) {
    if (!rainRunning) return;
    if (!by('rain-field')) { stopRain(); return; }
    if (!rainLastTs) rainLastTs = ts;
    const dt = Math.min(0.05, Math.max(0.001, (ts - rainLastTs) / 1000));
    rainLastTs = ts;
    const speed = 58 + Math.min(54, rainCombo * 5);
    const fieldH = by('rain-field')?.clientHeight || 256;
    const hitY = Math.max(150, fieldH - 58);

    for (let i = 0; i < rainDrops.length; i++) {
      const d = rainDrops[i];
      d.y += speed * dt;
      const el = rainDropEls[d.lane];
      if (el) el.style.transform = `translate3d(0,${d.y.toFixed(1)}px,0)`;
    }

    if (rainDrops.length && rainDrops[0].y >= hitY) {
      const hit = rainDrops.find(d => d.lane === rainLane);
      if (hit && hit.correct) {
        rainCombo++;
        const pts = 20 + Math.min(20, (rainCombo - 1) * 4);
        rainScore += pts;
        rainMsg = `✓ 接中「${hit.text}」+${pts} 分${rainCombo >= 2 ? `（连击 ×${rainCombo}）` : ''}！`;
        if (rainTarget?.chId) window.__QIMO_PG_SCOPE__?.markCovered?.(rainTarget.chId);
        vib(20);
        playSfx(rainCombo >= 2 ? 'combo' : 'quiz_pass', { combo: rainCombo });
        if (rainCombo >= 3) window.__QIMO_PET_SAY__?.('cheer', `节奏雨 ${rainCombo} 连击！手速反应神了！`, 2800);
        spawnRainWave();
        pulseRainCatcher(rainCombo >= 2);
      } else {
        rainCombo = 0;
        rainLives--;
        rainMsg = `✕ 漏接！正解是「${rainTarget?.word || ''}」`;
        vib([40, 25, 40]);
        if (rainLives <= 0) {
          stopRain();
          playSfx('defeat');
          rainMsg = `本局结束！最终接词得分 ${rainScore}，点击「开始接词」再战一局！`;
          mountRainWaveDOM();
          return;
        }
        playSfx('quiz_miss');
        spawnRainWave();
      }
    }
    rainRaf = requestAnimationFrame(rainFrame);
  }

  function startRain() {
    stopRain();
    rainRunning = true; rainScore = 0; rainLives = 3; rainLane = 1; rainCombo = 0;
    rainMsg = '点击 3 条轨道（或按左右方向键）移动接词槽，接住正确术语！';
    if (!rainKeyBound) {
      window.addEventListener('keydown', onRainKey);
      rainKeyBound = true;
    }
    playSfx('ui_click');
    spawnRainWave();
    rainLastTs = performance.now();
    rainRaf = requestAnimationFrame(rainFrame);
  }

  function renderTermRain(host) {
    const wrap = node('section', '', 'mg-stage');
    const head = node('div', '', 'mg-head');
    const hud = node('div', '', 'mg-hud');
    hud.id = 'rain-hud';
    hud.append(
      node('span', `得分 ${rainScore}`, 'mg-pill ok'),
      node('span', `连击 ×${rainCombo}`, 'mg-pill ' + (rainCombo >= 3 ? 'fever' : '')),
      node('span', `生命 ${'❤'.repeat(Math.max(0, rainLives))}`, 'mg-pill warn')
    );
    const startBtn = button(rainRunning ? '重开节奏雨' : '▶ 开始接词', () => startRain(), { className: 'primary', id: 'rain-start-btn' });
    head.append(node('h3', '🌧️ 考点节奏雨 · 三轨接词', 'mg-title'), hud, startBtn);

    const prompt = node('div', rainTarget ? `🎯 请接住对应术语：${rainTarget.hint}` : rainMsg, 'rain-prompt');
    prompt.id = 'rain-prompt';
    const field = node('div', '', 'rain-field');
    field.id = 'rain-field';
    for (let i = 0; i < 3; i++) {
      const l = node('div', '', 'rain-lane' + (i === rainLane ? ' active' : ''));
      l.onclick = () => { rainLane = i; updateRainLaneUI(); playSfx('ui_click'); };
      field.append(l);
    }
    const ctrl = node('div', '', 'rain-ctrl');
    ctrl.id = 'rain-ctrl';
    ctrl.append(
      button('← 左轨', () => { rainLane = 0; updateRainLaneUI(); playSfx('ui_click'); }),
      button('↓ 中轨', () => { rainLane = 1; updateRainLaneUI(); playSfx('ui_click'); }),
      button('右轨 →', () => { rainLane = 2; updateRainLaneUI(); playSfx('ui_click'); })
    );
    const st = node('p', rainMsg, 'mg-desc'); st.id = 'rain-status';
    wrap.append(head, prompt, field, ctrl, st);
    host.append(wrap);
    mountRainWaveDOM();
  }

  /* =========================================================================
     Game 4: 🔤 术语 Wordle · 每日一词
     ========================================================================= */
  let wdTarget = null, wdGuesses = [], wdDone = false, wdHintOpen = false, wdRevealRow = -1;

  function unmountWordle() {
    wdRevealRow = -1;
  }

  function pickWordleTarget(forceNew = false) {
    const terms = extractShortTerms(collectKnowledgeItems());
    if (!wdTarget || forceNew) {
      wdTarget = terms[Math.floor(Math.random() * terms.length)];
      wdGuesses = []; wdDone = false; wdHintOpen = false; wdRevealRow = -1;
    }
    return wdTarget;
  }
  function scoreWordle(guess, target) {
    const g = [...guess], t = [...target];
    const states = Array(t.length).fill('absent');
    const remain = {};
    for (let i = 0; i < t.length; i++) {
      if (g[i] === t[i]) states[i] = 'exact';
      else remain[t[i]] = (remain[t[i]] || 0) + 1;
    }
    for (let i = 0; i < t.length; i++) {
      if (states[i] === 'exact') continue;
      if (remain[g[i]] > 0) { states[i] = 'present'; remain[g[i]]--; }
    }
    return states;
  }

  function renderTermWordle(host) {
    const target = pickWordleTarget(false);
    const chars = [...target.word];
    const len = chars.length;
    const terms = extractShortTerms(collectKnowledgeItems());

    const wrap = node('section', '', 'mg-stage');
    const head = node('div', '', 'mg-head');
    head.append(
      node('h3', '🔤 术语 Wordle · 猜核心概念', 'mg-title'),
      (() => {
        const hud = node('div', '', 'mg-hud');
        hud.append(
          node('span', `${len} 字术语`, 'mg-pill'),
          node('span', `已猜 ${wdGuesses.length}/6`, 'mg-pill warn'),
          button('换一词', () => { playSfx('ui_click'); pickWordleTarget(true); render(); }, { className: 'starpet-mini-btn', id: 'wd-next-btn' })
        );
        return hud;
      })()
    );
    wrap.append(
      head,
      node('p', `根据本课释义猜出 ${len} 字核心术语（绿=位置正确 · 黄=含该字但位置错 · 灰=不含）：${wdHintOpen ? target.hint : target.hint.slice(0, 34) + '…'}`, 'mg-desc')
    );

    const grid = node('div', '', 'wd-grid');
    for (let r = 0; r < 6; r++) {
      const rowEl = node('div', '', 'wd-row' + (r === wdRevealRow ? ' reveal' : ''));
      const g = wdGuesses[r] || '';
      const st = g ? scoreWordle(g, target.word) : [];
      const gChars = [...g];
      for (let c = 0; c < len; c++) {
        const box = node('div', gChars[c] || '', 'wd-box' + (st[c] ? ' ' + st[c] : ''));
        rowEl.append(box);
      }
      grid.append(rowEl);
    }
    wdRevealRow = -1;

    const form = node('div', '', 'wd-form');
    const input = document.createElement('input');
    input.type = 'text'; input.className = 'wd-input'; input.id = 'wd-input';
    input.maxLength = len + 2;
    input.placeholder = `输入 ${len} 个字，或点下方候选字拼词`;
    input.disabled = wdDone;
    const submitGuess = () => {
      const val = esc(input.value).replace(/\s+/g, '');
      if (wdDone) return;
      if ([...val].length !== len) {
        playSfx('quiz_miss');
        const activeRow = grid.children[wdGuesses.length];
        if (activeRow) {
          activeRow.classList.remove('shake');
          void activeRow.offsetWidth;
          activeRow.classList.add('shake');
        }
        return;
      }
      wdRevealRow = wdGuesses.length;
      wdGuesses.push(val);
      if (val === target.word) {
        wdDone = true; vib(30);
        playSfx('victory');
        if (target.chId) window.__QIMO_PG_SCOPE__?.markCovered?.(target.chId);
        window.__QIMO_PET_SAY__?.('celebrate', `太神了！${wdGuesses.length} 步猜中「${target.word}」！`, 3800);
      } else if (wdGuesses.length >= 6) {
        wdDone = true;
        playSfx('defeat');
      } else {
        playSfx('quiz_miss');
      }
      render();
    };
    input.addEventListener('keydown', (e) => { if (e.key === 'Enter') submitGuess(); });
    const subBtn = button('提交猜词', submitGuess, { className: 'primary', id: 'wd-submit-btn' });
    subBtn.disabled = wdDone;
    form.append(input, subBtn);

    /* Quick touch character bank + Backspace & Clear keys for effortless mobile play */
    const poolChars = new Set(chars);
    for (const t of terms) {
      for (const ch of [...t.word]) {
        if (poolChars.size >= Math.max(10, len + 6)) break;
        poolChars.add(ch);
      }
    }
    const sortedBank = [...poolChars].sort();
    const bank = node('div', '', 'wd-bank');
    for (const ch of sortedBank) {
      bank.append(button(ch, () => {
        if (wdDone) return;
        playSfx('ui_click');
        if ([...input.value].length < len) input.value += ch;
        input.focus();
      }, { className: 'wd-chip' }));
    }
    bank.append(
      button('⌫ 退格', () => {
        if (wdDone) return;
        playSfx('ui_click');
        const arr = [...input.value];
        arr.pop();
        input.value = arr.join('');
        input.focus();
      }, { className: 'wd-chip wd-chip-act', id: 'wd-backspace-btn' }),
      button('清空', () => {
        if (wdDone) return;
        playSfx('ui_click');
        input.value = '';
        input.focus();
      }, { className: 'wd-chip wd-chip-act', id: 'wd-clear-btn' })
    );
    if (wdDone) {
      const won = wdGuesses[wdGuesses.length - 1] === target.word;
      wrap.append(node('p', won ? `🎉 恭喜猜中「${target.word}」！完整含义：${target.hint}` : `本轮答案：「${target.word}」—— ${target.hint}`, 'fj-explain'));
    }
    wrap.append(grid, form, bank);
    host.append(wrap);
  }

  window.__QIMO_EXTRA_GAMES__ = [
    { key: 'flashjudge', label: '⚡ 闪电判', render: renderFlashJudge, unmount: unmountFlashJudge },
    { key: 'study2048', label: '🧩 考点2048', render: renderStudy2048, unmount: unmount2048 },
    { key: 'termrain', label: '🌧️ 节奏雨', render: renderTermRain, unmount: stopRain },
    { key: 'wordle', label: '🔤 术语猜词', render: renderTermWordle, unmount: unmountWordle }
  ];
})();
"""
