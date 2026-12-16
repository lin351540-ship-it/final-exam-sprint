"""v7.1 Four Mobile-First Touch Study Mini-Games (expanding Creative Workshop from 6 -> 10 games):
1) ⚡ 真假闪电判 (Flash Judge — Tinder-style swipe left/right true/false rapid combo drill)
2) 🧩 考点 2048 · 知识进化台 (Study 2048 — 4x4 touch/keyboard merge from 懵懂 -> 满绩卷王 with quiz bonus checkpoints)
3) 🌧️ 考点节奏雨 (Term Rain — 3-lane arcade catcher catching the right term falling for the prompt)
4) 🔤 术语 Wordle · 每日一词 (Term Wordle — 6-try Chinese/English course-term deduction puzzle with shareable grid)
100% offline, zero external assets, strict Hash-CSP compliant (zero static inline style attributes).
"""

CSS = r"""
/* ===== v7.1 Mobile-First 4 Study Mini-Games (10-Game Creative Workshop) ===== */
.mg-stage{
  display:grid;gap:12px;padding:16px;border-radius:20px;
  background:var(--theme-surface-glass,var(--surface));
  border:1px solid color-mix(in srgb,var(--accent) 20%,var(--line));
  box-shadow:inset 0 1px 0 rgba(255,255,255,.72),0 14px 32px -18px rgba(15,23,42,.22);
}
:root[data-theme=dark] .mg-stage{
  box-shadow:inset 0 1px 0 rgba(255,255,255,.12),0 16px 36px -16px rgba(0,0,0,.72);
}
.mg-head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px}
.mg-title{margin:0;font:780 1.05rem/1.3 var(--font-serif);color:var(--ink)}
.mg-hud{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.mg-pill{
  padding:3px 10px;border-radius:999px;font:700 .76rem/1.3 var(--font-sans);
  background:var(--wash);color:var(--accent);font-variant-numeric:tabular-nums;
}
.mg-pill.warn{background:rgba(245,158,11,.16);color:#d97706}
.mg-pill.ok{background:rgba(16,185,129,.16);color:#059669}
.mg-desc{margin:0;font-size:.82rem;color:var(--muted);line-height:1.5}

/* 1. Flash Judge (Swipe Left/Right) */
.fj-arena{
  position:relative;min-height:220px;display:grid;place-items:center;
  touch-action:pan-y;user-select:none;overflow:hidden;border-radius:16px;
}
.fj-card{
  width:min(520px,100%);padding:18px 18px 16px;border-radius:18px;
  background:var(--paper);border:2px solid color-mix(in srgb,var(--accent) 26%,var(--line));
  box-shadow:0 16px 34px -18px rgba(15,23,42,.30);
  display:grid;gap:10px;cursor:grab;transition:transform .2s ease,border-color .18s ease;
}
.fj-card.dragging{transition:none;cursor:grabbing}
.fj-card.hit-ok{border-color:#10b981;background:color-mix(in srgb,#10b981 10%,var(--paper))}
.fj-card.hit-bad{border-color:#ef4444;background:color-mix(in srgb,#ef4444 10%,var(--paper))}
.fj-tag{font:700 .74rem/1.2 var(--font-sans);color:var(--accent);letter-spacing:.04em}
.fj-stmt{margin:0;font:650 .98rem/1.58 var(--font-sans);color:var(--ink)}
.fj-explain{margin:0;padding:8px 10px;border-radius:10px;background:var(--sub);font-size:.8rem;color:var(--ink-2);line-height:1.5}
.fj-acts{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.fj-btn{
  min-height:46px;border-radius:14px;border:1.5px solid var(--line);
  font:750 .9rem/1.2 var(--font-sans);cursor:pointer;transition:transform .15s ease;
}
.fj-btn:active{transform:scale(.96)}
.fj-btn.false-btn{background:rgba(239,68,68,.12);border-color:rgba(239,68,68,.38);color:#dc2626}
.fj-btn.true-btn{background:rgba(16,185,129,.14);border-color:rgba(16,185,129,.42);color:#059669}
:root[data-theme=dark] .fj-btn.false-btn{color:#f87171}
:root[data-theme=dark] .fj-btn.true-btn{color:#34d399}

/* 2. Study 2048 */
.g2048-wrap{display:grid;justify-items:center;gap:10px}
.g2048-board{
  width:min(332px,100%);aspect-ratio:1/1;padding:8px;border-radius:16px;
  background:color-mix(in srgb,var(--accent) 12%,var(--sub));
  border:1px solid var(--line);
  display:grid;grid-template-columns:repeat(4,minmax(0,1fr));grid-template-rows:repeat(4,minmax(0,1fr));
  gap:7px;touch-action:none;user-select:none;
}
.g2048-cell{
  border-radius:11px;display:grid;place-items:center;text-align:center;padding:2px;
  background:color-mix(in srgb,var(--paper) 64%,transparent);
  font:800 .78rem/1.15 var(--font-sans);color:var(--ink);
  transition:transform .14s ease,background .18s ease;
}
.g2048-cell small{display:block;font-size:.62rem;opacity:.82;font-weight:700}
.g2048-cell[data-lv="2"]{background:#e2e8f0;color:#1e293b}
.g2048-cell[data-lv="4"]{background:#bfdbfe;color:#1e3a8a}
.g2048-cell[data-lv="8"]{background:#a7f3d0;color:#065f46}
.g2048-cell[data-lv="16"]{background:#fde68a;color:#92400e}
.g2048-cell[data-lv="32"]{background:#fdba74;color:#7c2d12}
.g2048-cell[data-lv="64"]{background:#fda4af;color:#881337}
.g2048-cell[data-lv="128"]{background:#c4b5fd;color:#3b0764}
.g2048-cell[data-lv="256"]{background:linear-gradient(135deg,#38bdf8,#6366f1);color:#fff}
.g2048-cell[data-lv="512"]{background:linear-gradient(135deg,#f59e0b,#ef4444);color:#fff}
.g2048-cell[data-lv="1024"],.g2048-cell[data-lv="2048"]{background:linear-gradient(135deg,#ec4899,#8b5cf6,#06b6d4);color:#fff}
.g2048-pad{display:grid;grid-template-columns:repeat(3,48px);gap:6px;justify-content:center}
.g2048-pad button{min-height:42px;border-radius:11px;border:1px solid var(--line);background:var(--surface);color:var(--ink);font:750 1rem/1 var(--font-sans);cursor:pointer}
.g2048-quiz-banner{
  width:min(480px,100%);padding:12px;border-radius:14px;
  background:color-mix(in srgb,var(--accent) 10%,var(--paper));
  border:1.5px solid var(--accent);display:grid;gap:8px;
}
.g2048-quiz-opts{display:grid;gap:6px}
.g2048-quiz-opts button{min-height:38px;text-align:left;padding:6px 10px;border-radius:10px;border:1px solid var(--line);background:var(--surface);color:var(--ink);cursor:pointer;font-size:.82rem}

/* 3. Term Rain (3-Lane Arcade Catcher) */
.rain-prompt{
  padding:10px 12px;border-radius:12px;background:var(--sub);border:1px solid var(--line);
  font:650 .86rem/1.48 var(--font-sans);color:var(--ink);
}
.rain-field{
  position:relative;height:252px;border-radius:16px;overflow:hidden;
  background:linear-gradient(180deg,color-mix(in srgb,var(--skin-grad-a) 12%,var(--paper)),color-mix(in srgb,var(--skin-grad-c) 14%,var(--sub)));
  border:1.5px solid color-mix(in srgb,var(--accent) 26%,var(--line));
  display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
  touch-action:manipulation;user-select:none;
}
.rain-lane{
  position:relative;border-right:1px dashed color-mix(in srgb,var(--line) 70%,transparent);
  cursor:pointer;
}
.rain-lane:last-child{border-right:0}
.rain-lane.active{background:color-mix(in srgb,var(--accent) 10%,transparent)}
.rain-drop{
  position:absolute;left:6px;right:6px;padding:7px 6px;border-radius:11px;text-align:center;
  background:var(--surface);border:1.5px solid color-mix(in srgb,var(--accent) 44%,var(--line));
  color:var(--ink);font:700 .78rem/1.25 var(--font-sans);
  box-shadow:0 8px 18px -8px rgba(15,23,42,.35);pointer-events:none;
}
.rain-catcher{
  position:absolute;bottom:8px;left:8px;right:8px;height:30px;border-radius:999px;
  background:linear-gradient(90deg,var(--skin-grad-a),var(--skin-grad-b));
  color:#fff;font:750 .74rem/30px var(--font-sans);text-align:center;
  box-shadow:0 6px 14px -4px color-mix(in srgb,var(--skin-grad-b) 70%,transparent);
  pointer-events:none;
}
.rain-ctrl{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.rain-ctrl button{min-height:42px;border-radius:12px;border:1px solid var(--line);background:var(--surface);color:var(--ink);font:700 .84rem/1 var(--font-sans);cursor:pointer}

/* 4. Term Wordle */
.wd-grid{display:grid;gap:6px;justify-content:center}
.wd-row{display:flex;gap:6px;justify-content:center}
.wd-box{
  width:46px;height:46px;border-radius:11px;display:grid;place-items:center;
  border:1.5px solid var(--line);background:var(--paper);
  font:800 1.08rem/1 var(--font-sans);color:var(--ink);
}
.wd-box.exact{background:#10b981;border-color:#059669;color:#fff}
.wd-box.present{background:#f59e0b;border-color:#d97706;color:#fff}
.wd-box.absent{background:#64748b;border-color:#475569;color:#fff}
.wd-form{display:flex;gap:8px;max-width:420px;width:100%;margin-inline:auto}
.wd-input{flex:1;min-height:42px;padding:6px 12px;border-radius:12px;border:1.5px solid var(--line);background:var(--surface);color:var(--ink);font:650 .92rem/1.2 var(--font-sans)}
.wd-bank{display:flex;flex-wrap:wrap;gap:6px;justify-content:center}
.wd-chip{
  min-height:34px;padding:4px 10px;border-radius:10px;border:1px solid var(--line);
  background:var(--surface);color:var(--ink);font:700 .86rem/1 var(--font-sans);cursor:pointer;
}
.wd-chip:hover{border-color:var(--accent);color:var(--accent)}
@media (max-width:680px){
  .mg-stage{padding:12px;gap:8px;border-radius:16px}
  .g2048-board{width:min(264px,100%);padding:6px;gap:5px}
  .g2048-pad{grid-template-columns:repeat(3,44px);gap:5px}
  .g2048-pad button{min-height:36px}
}
"""

JS = r"""
(() => {
  const vib = (ms) => { try { navigator.vibrate?.(ms); } catch {} };
  const esc = (s) => String(s ?? '').replace(/\s+/g, ' ').trim();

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
  let fjDeck = [], fjIdx = 0, fjScore = 0, fjCombo = 0, fjFeedback = null;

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
          node('span', `连击 ×${fjCombo}`, 'mg-pill warn'),
          node('span', `${Math.min(fjIdx + 1, fjDeck.length)} / ${fjDeck.length}`, 'mg-pill')
        );
        return hud;
      })()
    );
    wrap.append(head, node('p', '左滑 / 点「有陷阱」判错，右滑 / 点「完全正确」判对，专治期末概念张冠李戴！', 'mg-desc'));

    const item = fjDeck[fjIdx % fjDeck.length];
    const arena = node('div', '', 'fj-arena');
    const card = node('article', '', 'fj-card' + (fjFeedback ? (fjFeedback.ok ? ' hit-ok' : ' hit-bad') : ''));
    card.append(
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
        if (item.chId) window.__QIMO_PG_SCOPE__?.markCovered?.(item.chId);
        if (fjCombo >= 3) window.__QIMO_PET_SAY__?.('cheer', `闪电判 ${fjCombo} 连击！概念分辨超稳！`, 3000);
      } else {
        fjCombo = 0; vib([35, 30, 35]);
      }
      fjFeedback = { ok };
      render();
      setTimeout(() => {
        fjFeedback = null;
        fjIdx = (fjIdx + 1) % fjDeck.length;
        if (fjIdx === 0) fjDeck = buildFlashJudgeDeck();
        render();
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
      card.style.transform = `translateX(${dx}px) rotate(${(dx * 0.05).toFixed(1)}deg)`;
    });
    const endSwipe = () => {
      if (!dragging) return;
      dragging = false; card.classList.remove('dragging'); card.style.transform = '';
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

  function init2048() {
    g2048 = Array.from({ length: 4 }, () => [0, 0, 0, 0]);
    g2048Score = 0; g2048BonusQ = null;
    spawn2048(); spawn2048();
  }
  function spawn2048() {
    const empty = [];
    for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) if (!g2048[r][c]) empty.push([r, c]);
    if (!empty.length) return;
    const [r, c] = empty[Math.floor(Math.random() * empty.length)];
    g2048[r][c] = Math.random() < 0.85 ? 2 : 4;
  }
  function slideLine(arr) {
    const vals = arr.filter(Boolean);
    let gained = 0, highestMerged = 0;
    for (let i = 0; i < vals.length - 1; i++) {
      if (vals[i] === vals[i + 1]) {
        vals[i] *= 2; gained += vals[i];
        if (vals[i] > highestMerged) highestMerged = vals[i];
        vals.splice(i + 1, 1);
      }
    }
    while (vals.length < 4) vals.push(0);
    return { line: vals, gained, highestMerged };
  }
  function move2048(dir) {
    if (!g2048 || g2048BonusQ) return;
    let moved = false, gainedTotal = 0, maxMerge = 0;
    const clone = g2048.map(r => r.slice());
    if (dir === 'left' || dir === 'right') {
      for (let r = 0; r < 4; r++) {
        const src = dir === 'right' ? clone[r].slice().reverse() : clone[r];
        const res = slideLine(src);
        const out = dir === 'right' ? res.line.reverse() : res.line;
        if (out.some((v, i) => v !== clone[r][i])) moved = true;
        clone[r] = out; gainedTotal += res.gained; maxMerge = Math.max(maxMerge, res.highestMerged);
      }
    } else {
      for (let c = 0; c < 4; c++) {
        const col = [clone[0][c], clone[1][c], clone[2][c], clone[3][c]];
        const src = dir === 'down' ? col.slice().reverse() : col;
        const res = slideLine(src);
        const out = dir === 'down' ? res.line.reverse() : res.line;
        for (let r = 0; r < 4; r++) {
          if (out[r] !== clone[r][c]) moved = true;
          clone[r][c] = out[r];
        }
        gainedTotal += res.gained; maxMerge = Math.max(maxMerge, res.highestMerged);
      }
    }
    if (!moved) return;
    g2048 = clone;
    g2048Score += gainedTotal;
    g2048Best = Math.max(g2048Best, g2048Score);
    spawn2048();
    vib(14);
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
          button('重开', () => { init2048(); render(); }, { className: 'starpet-mini-btn' })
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
            if (g2048BonusQ.chId) window.__QIMO_PG_SCOPE__?.markCovered?.(g2048BonusQ.chId);
            window.__QIMO_PET_SAY__?.('celebrate', `突破答对！+${g2048BonusQ.bonus} 分，段位飞升！`, 3200);
            vib(28);
          } else {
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
        const cell = node('div', '', 'g2048-cell');
        if (v) {
          cell.dataset.lv = String(v);
          cell.append(node('span', RANKS_2048[v] || String(v)), node('small', String(v)));
        }
        board.append(cell);
      }
    }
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
     Game 3: 🌧️ 考点节奏雨 (3-Lane Arcade Catcher)
     ========================================================================= */
  let rainRunning = false, rainTimer = 0, rainLane = 1, rainScore = 0, rainLives = 3;
  let rainTarget = null, rainDrops = [], rainMsg = '点击「开始接词」或点任意轨道接住匹配定义的关键词！';

  function stopRain() {
    rainRunning = false;
    clearInterval(rainTimer);
    rainTimer = 0;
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
  }
  function startRain(host) {
    stopRain();
    rainRunning = true; rainScore = 0; rainLives = 3; rainLane = 1;
    rainMsg = '点击 3 条轨道移动接词条，接住正确术语！';
    spawnRainWave();
    paintRainDOM();
    rainTimer = setInterval(() => {
      if (!by('rain-field')) { stopRain(); return; }
      for (const d of rainDrops) d.y += 11;
      if (rainDrops.length && rainDrops[0].y >= 198) {
        const hit = rainDrops.find(d => d.lane === rainLane);
        if (hit && hit.correct) {
          rainScore += 20;
          rainMsg = `✓ 接中「${hit.text}」+20 分！`;
          if (rainTarget?.chId) window.__QIMO_PG_SCOPE__?.markCovered?.(rainTarget.chId);
          vib(20);
        } else {
          rainLives--;
          rainMsg = `✕ 漏接！正解是「${rainTarget?.word || ''}」`;
          vib([40, 25, 40]);
        }
        if (rainLives <= 0) {
          stopRain();
          rainMsg = `本局结束！最终接词得分 ${rainScore}，点击「开始接词」再战一局！`;
        } else {
          spawnRainWave();
        }
      }
      paintRainDOM();
    }, 180);
  }
  function paintRainDOM() {
    const field = by('rain-field');
    const prompt = by('rain-prompt');
    const hud = by('rain-hud');
    if (!field) return;
    if (hud) {
      hud.replaceChildren(
        node('span', `得分 ${rainScore}`, 'mg-pill ok'),
        node('span', `生命 ${'❤'.repeat(Math.max(0, rainLives)) || '0'}`, 'mg-pill warn')
      );
    }
    if (prompt) {
      prompt.textContent = rainTarget ? `🎯 请接住对应术语：${rainTarget.hint}` : rainMsg;
    }
    const lanes = field.querySelectorAll('.rain-lane');
    lanes.forEach((laneEl, idx) => {
      laneEl.classList.toggle('active', idx === rainLane);
      laneEl.replaceChildren();
      const drop = rainDrops.find(d => d.lane === idx);
      if (drop && rainRunning) {
        const el = node('div', drop.text, 'rain-drop');
        el.style.top = `${drop.y}px`;
        laneEl.append(el);
      }
      if (idx === rainLane) {
        laneEl.append(node('div', '★ 接词槽', 'rain-catcher'));
      }
    });
    const status = by('rain-status');
    if (status) status.textContent = rainMsg;
  }

  function renderTermRain(host) {
    const wrap = node('section', '', 'mg-stage');
    const head = node('div', '', 'mg-head');
    const hud = node('div', '', 'mg-hud');
    hud.id = 'rain-hud';
    hud.append(node('span', `得分 ${rainScore}`, 'mg-pill ok'), node('span', `生命 ${'❤'.repeat(Math.max(0, rainLives))}`, 'mg-pill warn'));
    const startBtn = button(rainRunning ? '重开节奏雨' : '▶ 开始接词', () => startRain(host), { className: 'primary', id: 'rain-start-btn' });
    head.append(node('h3', '🌧️ 考点节奏雨 · 三轨接词', 'mg-title'), hud, startBtn);

    const prompt = node('div', rainTarget ? `🎯 请接住对应术语：${rainTarget.hint}` : rainMsg, 'rain-prompt');
    prompt.id = 'rain-prompt';
    const field = node('div', '', 'rain-field');
    field.id = 'rain-field';
    for (let i = 0; i < 3; i++) {
      const l = node('div', '', 'rain-lane' + (i === rainLane ? ' active' : ''));
      l.onclick = () => { rainLane = i; paintRainDOM(); };
      field.append(l);
    }
    const ctrl = node('div', '', 'rain-ctrl');
    ctrl.append(
      button('← 左轨', () => { rainLane = 0; paintRainDOM(); }),
      button('↓ 中轨', () => { rainLane = 1; paintRainDOM(); }),
      button('右轨 →', () => { rainLane = 2; paintRainDOM(); })
    );
    const st = node('p', rainMsg, 'mg-desc'); st.id = 'rain-status';
    wrap.append(head, prompt, field, ctrl, st);
    host.append(wrap);
    paintRainDOM();
  }

  /* =========================================================================
     Game 4: 🔤 术语 Wordle · 每日一词
     ========================================================================= */
  let wdTarget = null, wdGuesses = [], wdDone = false, wdHintOpen = false;

  function pickWordleTarget(forceNew = false) {
    const terms = extractShortTerms(collectKnowledgeItems());
    if (!wdTarget || forceNew) {
      wdTarget = terms[Math.floor(Math.random() * terms.length)];
      wdGuesses = []; wdDone = false; wdHintOpen = false;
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
          button('换一词', () => { pickWordleTarget(true); render(); }, { className: 'starpet-mini-btn', id: 'wd-next-btn' })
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
      const rowEl = node('div', '', 'wd-row');
      const g = wdGuesses[r] || '';
      const st = g ? scoreWordle(g, target.word) : [];
      const gChars = [...g];
      for (let c = 0; c < len; c++) {
        const box = node('div', gChars[c] || '', 'wd-box' + (st[c] ? ' ' + st[c] : ''));
        rowEl.append(box);
      }
      grid.append(rowEl);
    }

    const form = node('div', '', 'wd-form');
    const input = document.createElement('input');
    input.type = 'text'; input.className = 'wd-input'; input.id = 'wd-input';
    input.maxLength = len + 2;
    input.placeholder = `输入 ${len} 个字，或点下方候选字拼词`;
    input.disabled = wdDone;
    const submitGuess = () => {
      const val = esc(input.value).replace(/\s+/g, '');
      if ([...val].length !== len || wdDone) return;
      wdGuesses.push(val);
      if (val === target.word) {
        wdDone = true; vib(30);
        if (target.chId) window.__QIMO_PG_SCOPE__?.markCovered?.(target.chId);
        window.__QIMO_PET_SAY__?.('celebrate', `太神了！${wdGuesses.length} 步猜中「${target.word}」！`, 3800);
      } else if (wdGuesses.length >= 6) {
        wdDone = true;
      }
      render();
    };
    input.addEventListener('keydown', (e) => { if (e.key === 'Enter') submitGuess(); });
    const subBtn = button('提交猜词', submitGuess, { className: 'primary', id: 'wd-submit-btn' });
    subBtn.disabled = wdDone;
    form.append(input, subBtn);

    // Quick touch character bank (makes mobile 1-tap play effortless!)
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
        if ([...input.value].length < len) input.value += ch;
        input.focus();
      }, { className: 'wd-chip' }));
    }
    if (wdDone) {
      const won = wdGuesses[wdGuesses.length - 1] === target.word;
      wrap.append(node('p', won ? `🎉 恭喜猜中「${target.word}」！完整含义：${target.hint}` : `本轮答案：「${target.word}」—— ${target.hint}`, 'fj-explain'));
    }
    wrap.append(grid, form, bank);
    host.append(wrap);
  }

  window.__QIMO_EXTRA_GAMES__ = [
    { key: 'flashjudge', label: '⚡ 闪电判', render: renderFlashJudge },
    { key: 'study2048', label: '🧩 考点2048', render: renderStudy2048 },
    { key: 'termrain', label: '🌧️ 节奏雨', render: renderTermRain },
    { key: 'wordle', label: '🔤 术语猜词', render: renderTermWordle }
  ];
})();
"""
