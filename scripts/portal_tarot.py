"""v6.2 Tarot Fortune & Exam Spot-Check module (100% offline, Nano Banana 3 art)."""

CSS = """
/* ===== Tarot Overview Compact Entry Card ===== */
.tarot-entry-card{
  display:grid;grid-template-columns:auto minmax(0,1fr) auto;align-items:center;gap:14px;
  padding:14px 18px;border-radius:16px;
  background:linear-gradient(125deg,color-mix(in srgb,var(--surface) 88%,var(--accent-soft)),color-mix(in srgb,var(--surface) 94%,transparent));
  border:1px solid color-mix(in srgb,var(--accent) 24%,var(--line));
  box-shadow:0 10px 26px -22px rgba(15,23,42,.26);
  backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
  transition:transform .28s var(--spring-ease,cubic-bezier(.22,1,.36,1)),border-color .2s ease;
}
.tarot-entry-card:hover{border-color:color-mix(in srgb,var(--accent) 46%,var(--line));transform:translateY(-1px)}
.tarot-entry-thumb{
  width:46px;height:66px;border-radius:8px;overflow:hidden;flex:none;
  border:1px solid color-mix(in srgb,var(--accent) 34%,var(--line));
  box-shadow:0 6px 14px -8px rgba(15,23,42,.42);background:#121728;
}
.tarot-entry-thumb img{width:100%;height:100%;object-fit:cover;display:block}
.tarot-entry-thumb.reversed img{transform:rotate(180deg)}
.tarot-entry-body{display:grid;gap:3px;min-width:0}
.tarot-entry-tag{font-size:.72rem;font-weight:700;letter-spacing:.08em;color:var(--accent);display:flex;align-items:center;gap:6px}
.tarot-entry-title{margin:0;font-size:.98rem;font-weight:750;color:var(--ink)}
.tarot-entry-desc{margin:0;font-size:.84rem;color:var(--muted);line-height:1.45}
.tarot-entry-actions{display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end}

/* ===== Full Tarot Studio Page ===== */
.tarot-studio{display:grid;gap:18px}
.tarot-stage-card{
  position:relative;overflow:hidden;border-radius:20px;padding:24px 22px 26px;
  background:radial-gradient(120% 95% at 50% 0%,rgba(28,36,58,.96),rgba(13,17,29,.98));
  color:#f5efe3;border:1.5px solid rgba(216,184,118,.38);
  box-shadow:0 24px 52px -30px rgba(7,10,18,.78),inset 0 1px 0 rgba(255,238,196,.24),inset 0 -1px 0 rgba(120,88,28,.34);
}
.tarot-stage-card::before{
  content:'';position:absolute;inset:0;pointer-events:none;
  background:radial-gradient(600px 260px at 50% 18%,rgba(222,188,118,.14),transparent 68%),
             radial-gradient(420px 220px at 14% 88%,rgba(126,98,214,.14),transparent 68%),
             radial-gradient(420px 220px at 86% 85%,rgba(52,158,146,.12),transparent 68%);
}
.tarot-stage-head{
  position:relative;z-index:2;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;
  margin-bottom:18px;
}
.tarot-stage-head h2{margin:0;font-size:1.18rem;font-family:var(--editorial-serif,Georgia,serif);color:#f7ebd2;letter-spacing:.03em}
.tarot-stage-head p{margin:3px 0 0;font-size:.84rem;color:rgba(241,233,216,.76)}
.tarot-blessing-pill{
  display:inline-flex;align-items:center;gap:6px;padding:6px 12px;border-radius:999px;
  background:rgba(219,184,114,.14);border:1px solid rgba(219,184,114,.38);
  color:#f4d898;font-size:.8rem;font-weight:700;letter-spacing:.04em;
}

/* Fan Deck — True arched tarot fan with generous side margin & crisp anti-aliased rotation */
.tarot-fan{
  position:relative;z-index:2;display:flex;justify-content:center;align-items:center;
  padding:22px 38px 26px;flex-wrap:nowrap;perspective:1300px;
}
.tarot-deck-slot{
  position:relative;width:clamp(94px,15.5vw,146px);aspect-ratio:2/3;padding:0;border:0;background:transparent;
  margin-inline:-10px;cursor:pointer;transform-style:preserve-3d;backface-visibility:hidden;
  outline:1px solid transparent;will-change:transform;
  transition:transform .42s var(--spring-ease,cubic-bezier(.22,1,.36,1)),filter .28s ease;
}
.tarot-deck-slot:nth-child(1){transform:rotate(-12deg) translateY(20px)}
.tarot-deck-slot:nth-child(2){transform:rotate(-6deg) translateY(6px)}
.tarot-deck-slot:nth-child(3){transform:rotate(0deg) translateY(-2px);z-index:2}
.tarot-deck-slot:nth-child(4){transform:rotate(6deg) translateY(6px)}
.tarot-deck-slot:nth-child(5){transform:rotate(12deg) translateY(20px)}
.tarot-deck-slot:hover,.tarot-deck-slot:focus-visible{
  transform:translateY(-20px) scale(1.07) rotate(0deg);z-index:6;
  filter:drop-shadow(0 20px 28px rgba(219,184,114,.36));
}
.tarot-deck-slot:active{transform:translateY(-10px) scale(.97) rotate(0deg)}
.tarot-deck-slot img{
  width:100%;height:100%;object-fit:cover;border-radius:12px;display:block;
  border:1.5px solid rgba(224,191,122,.56);box-shadow:0 12px 26px rgba(0,0,0,.48);
}
.tarot-deck-hint{
  position:relative;z-index:2;text-align:center;margin:6px 0 0;font-size:.84rem;
  color:rgba(241,233,216,.76);letter-spacing:.04em;
}

/* Revealed Card + Reading Layout */
.tarot-reveal-grid{
  position:relative;z-index:2;display:grid;grid-template-columns:220px minmax(0,1fr);gap:24px;align-items:center;
}
.tarot-flip-wrap{perspective:1200px;width:210px;aspect-ratio:2/3;margin-inline:auto}
.tarot-flip-inner{
  position:relative;width:100%;height:100%;transform-style:preserve-3d;
  transition:transform .78s cubic-bezier(.22,1,.36,1);
}
.tarot-flip-inner.is-flipped{transform:rotateY(180deg)}
.tarot-face{
  position:absolute;inset:0;backface-visibility:hidden;border-radius:14px;overflow:hidden;
  border:1.5px solid rgba(226,194,126,.65);box-shadow:0 20px 40px -14px rgba(0,0,0,.62);
}
.tarot-face img{width:100%;height:100%;object-fit:cover;display:block}
.tarot-face-front{transform:rotateY(180deg)}
.tarot-face-front.reversed img{transform:rotate(180deg)}
.tarot-reading{display:grid;gap:12px;min-width:0}
.tarot-card-title-row{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px}
.tarot-card-title-row h3{margin:0;font-size:1.38rem;font-family:var(--editorial-serif,Georgia,serif);color:#f9edd6}
.tarot-orientation{
  padding:2px 10px;border-radius:999px;font-size:.76rem;font-weight:700;letter-spacing:.05em;
  background:rgba(226,194,126,.16);border:1px solid rgba(226,194,126,.46);color:#f4d898;
}
.tarot-orientation.reversed{background:rgba(167,139,250,.18);border-color:rgba(196,181,253,.46);color:#e2d7ff}
.tarot-oracle-quote{
  margin:0;padding:10px 14px;border-inline-start:2.5px solid #e0be78;
  background:rgba(255,255,255,.05);border-radius:0 10px 10px 0;
  font-size:.96rem;line-height:1.68;color:#f4ede0;
}
.tarot-yiji{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.tarot-yiji-box{
  padding:10px 12px;border-radius:12px;background:rgba(255,255,255,.055);
  border:1px solid rgba(255,255,255,.11);font-size:.84rem;line-height:1.5;text-wrap:pretty;
}
.tarot-yiji-box strong{display:block;font-size:.76rem;letter-spacing:.06em;margin-bottom:3px;color:#ebd096}
.tarot-yiji-box.avoid strong{color:#f5a7a7}
.tarot-luck-meter{display:grid;gap:5px}
.tarot-luck-label{display:flex;justify-content:space-between;font-size:.8rem;color:rgba(244,237,224,.82)}
.tarot-luck-track{height:6px;border-radius:999px;background:rgba(255,255,255,.12);overflow:hidden}
.tarot-luck-fill{height:100%;border-radius:999px;background:linear-gradient(90deg,#9A7432 0%,#E7C873 60%,#FBF0C9 100%);transition:width .6s ease}
.tarot-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:4px}
.tarot-actions button{
  min-height:38px;padding:7px 14px;border-radius:999px;font-size:.84rem;cursor:pointer;
  border:1px solid rgba(226,194,126,.42);background:rgba(255,255,255,.07);color:#f7efe0;
  transition:transform .2s var(--spring-ease,cubic-bezier(.22,1,.36,1)),box-shadow .2s ease;
}
.tarot-actions button.primary{
  background:linear-gradient(135deg,#f0d48f,#c69542);color:#1a1409;border-color:#fae0a3;font-weight:750;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.45),0 8px 20px -10px rgba(226,194,126,.55);
}
.tarot-actions button:hover{transform:translateY(-1px)}
.tarot-actions button:active{transform:scale(.97)}

/* Spot-Check Practice Area */
.tarot-check-panel{display:grid;gap:14px}
.tarot-check-item{
  padding:16px 18px;border-radius:16px;background:var(--theme-surface-glass,var(--surface));
  border:1.5px solid color-mix(in srgb,var(--accent) 18%,var(--line));
  box-shadow:inset 0 1px 0 rgba(255,255,255,.65),0 10px 24px -18px rgba(15,23,42,.22);
  display:grid;gap:10px;
}
:root[data-theme=dark] .tarot-check-item{
  box-shadow:inset 0 1px 0 rgba(255,255,255,.08),0 12px 28px -16px rgba(0,0,0,.62);
}
.tarot-check-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px}
.tarot-check-badge{
  font-size:.74rem;font-weight:750;padding:3px 10px;border-radius:999px;
  background:var(--accent-soft,var(--wash));color:var(--accent,var(--link));
  border:1px solid color-mix(in srgb,var(--accent) 26%,transparent);
}
.tarot-check-q{margin:0;font-size:.98rem;font-weight:650;color:var(--ink);line-height:1.6}
.tarot-check-opts{display:grid;gap:8px}
.tarot-check-opt{
  text-align:left;padding:10px 14px;border-radius:12px;border:1.5px solid var(--line);
  background:var(--sub);color:var(--ink);cursor:pointer;font-size:.9rem;line-height:1.5;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.45);
  transition:transform .18s var(--spring-ease,cubic-bezier(.22,1,.36,1)),border-color .18s ease,background .18s ease;
}
.tarot-check-opt:hover{border-color:var(--accent);background:var(--surface);transform:translateY(-1px)}
.tarot-check-opt:active{transform:scale(.985)}
.tarot-check-opt[data-state="correct"]{border-color:#10b981;background:color-mix(in srgb,#10b981 15%,var(--surface));color:#047857;font-weight:700}
.tarot-check-opt[data-state="wrong"]{border-color:#ef4444;background:color-mix(in srgb,#ef4444 13%,var(--surface));color:#b91c1c;font-weight:650}
:root[data-theme=dark] .tarot-check-opt{box-shadow:inset 0 1px 0 rgba(255,255,255,.06)}
:root[data-theme=dark] .tarot-check-opt[data-state="correct"]{color:#6ee7b7;border-color:#34d399;background:rgba(16,185,129,.22)}
:root[data-theme=dark] .tarot-check-opt[data-state="wrong"]{color:#fca5a5;border-color:#f87171;background:rgba(239,68,68,.20)}
.tarot-check-answer{
  padding:11px 14px;border-radius:10px;background:var(--sub);border-inline-start:3px solid var(--accent,var(--link));
  font-size:.9rem;line-height:1.68;color:var(--ink);
}
.tarot-history-grid{display:flex;flex-wrap:wrap;gap:8px}
.tarot-history-chip{
  display:inline-flex;align-items:center;gap:6px;padding:5px 10px;border-radius:999px;
  font-size:.78rem;border:1px solid var(--line);background:var(--surface);color:var(--muted);
}

#notice.toast--tarot{
  background:rgba(16,22,38,.94)!important;color:#f5e6c4!important;
  border:1px solid rgba(212,175,110,.45)!important;
  box-shadow:0 14px 32px -12px rgba(7,10,18,.72)!important;
}
@media(max-width:768px){
  .tarot-entry-card{grid-template-columns:auto minmax(0,1fr);gap:12px}
  .tarot-entry-actions{grid-column:1/-1;justify-content:flex-start}
  .tarot-reveal-grid{grid-template-columns:minmax(0,1fr);gap:16px}
  .tarot-flip-wrap{width:176px}
  .tarot-yiji{grid-template-columns:minmax(0,1fr)}
  .tarot-fan{gap:6px;padding:18px 10px 22px}
  .tarot-deck-slot{width:clamp(54px,16vw,80px);margin-inline:-6px}
  .tarot-check-item{padding:13px 14px;border-radius:14px}
  .tarot-actions{gap:8px}
  .tarot-actions button{flex:1 1 auto}
}
"""

JS = r"""
(() => {
  const TAROT_DECK = [
    {
      id: 'fool', num: '0', name: '愚者 · 破冰开卷', en: 'THE FOOL',
      bias: 'crash', luckBase: 88,
      up: {
        tag: '正位 · 轻装破局',
        quote: '别等全部准备完美才翻开第一页。今天最适合用零基础速成打通陌生章节，先建骨架，细节会自然归位。',
        doText: '挑最怵的 1 章跑完零基础速成 + 3 道快测',
        avoidText: '死磕冷门角落、反复纠结排版与笔记颜色'
      },
      rev: {
        tag: '逆位 · 稳扎防漏',
        quote: '思路跑得比记忆快，容易跳过关键限定词。今天放慢半拍，把最基础的定义重新核对一遍，能保住不少白送分。',
        doText: '回看基础概念与易错提醒红线',
        avoidText: '眼高手低跳过例题直接背结论'
      }
    },
    {
      id: 'magician', num: 'I', name: '魔术师 · 一题通类', en: 'THE MAGICIAN',
      bias: 'essay', luckBase: 92,
      up: {
        tag: '正位 · 思路洞开',
        quote: '今天你的知识串联力极佳，把零散考点串成因果链，就能一题通吃一整类简答与论述。',
        doText: '用自己的话口述 2 道核心大题的采分骨架',
        avoidText: '只看不写、碎片化刷手机打断心流'
      },
      rev: {
        tag: '逆位 · 化繁为简',
        quote: '方法太多反而分散火力。今天删繁就简，盯紧老师点名的主干口径，别同时铺开太多战线。',
        doText: '收拢只看 1 个专题的必背一句',
        avoidText: '同时翻 5 份杂乱资料导致口径混淆'
      }
    },
    {
      id: 'priestess', num: 'II', name: '女祭司 · 直觉锁分', en: 'THE HIGH PRIESTESS',
      bias: 'mistakes', luckBase: 90,
      up: {
        tag: '正位 · 沉静洞察',
        quote: '表象之下藏着出题人的高频陷阱。静心翻一次错题与原图细节，那些易混对比今天格外清晰。',
        doText: '清空 3 道错题并核对原图细节',
        avoidText: '浮躁赶进度、忽略题目里的否定词'
      },
      rev: {
        tag: '逆位 · 拨云见日',
        quote: '有几个似懂非懂的概念一直在脑海打转。今天别糊弄过去，展开原文或问一次 AI 把它彻底讲透。',
        doText: '划词「✦ 问 AI」弄清 1 个卡壳难点',
        avoidText: '靠模糊印象蒙选项、带疑问过夜'
      }
    },
    {
      id: 'chariot', num: 'VII', name: '战车 · 刷题连胜', en: 'THE CHARIOT',
      bias: 'quiz', luckBase: 94,
      up: {
        tag: '正位 · 势如破竹',
        quote: '今天推进感拉满！开一轮 25 分钟番茄时钟直接连刷客观题与章节自测，正反馈会推着你一路通关。',
        doText: '开启番茄时钟 + 限时完成 1 轮章节自测',
        avoidText: '热身太久迟迟不按“开始”'
      },
      rev: {
        tag: '逆位 · 校准节拍',
        quote: '油门踩太猛容易疲劳失误。跑完一轮专注记得跟番茄小人喝杯热茶，稳住节奏比硬熬更有用。',
        doText: '15/3 短番茄节奏 + 做完立即复盘错因',
        avoidText: '连续硬扛两小时不休息导致效率断崖'
      }
    },
    {
      id: 'wheel', num: 'X', name: '命运之轮 · 押题命中', en: 'WHEEL OF FORTUNE',
      bias: 'random', luckBase: 96,
      up: {
        tag: '正位 · 考运爆棚',
        quote: '幸运的齿轮正在转向你！今天随手翻到、抽查到的高频考点，极有可能成为考场上的关键得分点。',
        doText: '立刻点击下方塔罗抽查，背熟命中的 3 道题',
        avoidText: '放过眼前闪过的“熟面孔”考点'
      },
      rev: {
        tag: '逆位 · 绝境转机',
        quote: '别怕抽到不会的题——现在暴露的盲区，恰恰是命运提前替你在考前排掉的雷。',
        doText: '把抽查卡壳的题直接标星记入复习笔记',
        avoidText: '因为一两道不会就泄气停步'
      }
    },
    {
      id: 'star', num: 'XVII', name: '星星 · 灵光乍现', en: 'THE STAR',
      bias: 'cards', luckBase: 93,
      up: {
        tag: '正位 · 灵感清澈',
        quote: '记忆像夜空一样通透。今天特别适合刷一轮冲刺闪卡和“遮黑背红”，背过一遍就能留下清晰画面。',
        doText: '翻 10 张冲刺闪卡并点亮“已会”',
        avoidText: '熬夜透支，错失清醒黄金记忆窗'
      },
      rev: {
        tag: '逆位 · 重拾微光',
        quote: '觉得书太厚背不完时，只看眼前这一张卡片就够了。每多记住 1 个关键词，离稳过就近一步。',
        doText: '先背熟 3 张高频标星闪卡建立信心',
        avoidText: '盯着剩余总页数自我内耗'
      }
    },
    {
      id: 'sun', num: 'XIX', name: '太阳 · 高分稳过', en: 'THE SUN',
      bias: 'high', luckBase: 99,
      up: {
        tag: '正位 · 满格高光',
        quote: '今日上上签！理解力与记忆力双在线，敢把最重头的压轴考点拿下来，考场落笔会如有神助。',
        doText: '攻克 1 个高频必考核心章并导出一份模拟卷',
        avoidText: '低估自己的状态，只做太简单的重复'
      },
      rev: {
        tag: '逆位 · 暖阳蓄力',
        quote: '阳光被薄云遮住一瞬而已。先拿下一道稳妥的简单题找回手感，状态很快就能重新点燃。',
        doText: '从最拿手的章节切入热身 10 分钟',
        avoidText: '因焦虑频繁切换页面什么都没看完'
      }
    },
    {
      id: 'world', num: 'XXI', name: '世界 · 全册通关', en: 'THE WORLD',
      bias: 'overview', luckBase: 97,
      up: {
        tag: '正位 · 融会贯通',
        quote: '零散章节正在拼成完整版图。今天适合站高一层看思维导图与跨章串联，收获大局观的踏实感。',
        doText: '浏览思维导图 + 做 1 次全书随机抽查',
        avoidText: '只见树木不见森林，忽略跨章对比'
      },
      rev: {
        tag: '逆位 · 最后一公里',
        quote: '离完整闭环就差最后几块拼图。检查一下标为“待复盘”的章节，补齐短板就是完美收官。',
        doText: '集中扫尾所有“待复盘”与标星遗留项',
        avoidText: '临门一脚掉以轻心跳过终检'
      }
    }
  ];

  function todayStr() {
    const d = new Date();
    return [d.getFullYear(), d.getMonth() + 1, d.getDate()].map(v => String(v).padStart(2, '0')).join('-');
  }

  function tarotArtMap() {
    return (window.__QIMO_THEME_BUNDLE__ || course?.themeBundle || {}).tarotArt || {};
  }

  function getTarotHistory() {
    const list = state?.preferences?.tarotHistory?.value;
    return Array.isArray(list) ? list : [];
  }

  function getTodayDraw() {
    const today = todayStr();
    return getTarotHistory().find(item => item && item.date === today) || null;
  }

  function getTarotBlessing() {
    const v = state?.preferences?.tarotBlessing?.value;
    return Number.isInteger(v) ? Math.max(0, Math.min(100, v)) : 0;
  }

  function saveTarotDraw(entry) {
    const hist = getTarotHistory().filter(item => item && item.date !== entry.date);
    hist.unshift(entry);
    const trimmed = hist.slice(0, 30);
    if (typeof change === 'function') change('preferences', 'tarotHistory', { value: trimmed });
  }

  function addTarotBlessing(delta) {
    const next = Math.min(100, getTarotBlessing() + delta);
    if (typeof change === 'function') change('preferences', 'tarotBlessing', { value: next });
    return next;
  }

  function findCard(cardId) {
    return TAROT_DECK.find(c => c.id === cardId) || TAROT_DECK[0];
  }

  let activeSpotChecks = [];
  let spotCheckSeed = 0;
  let justFlipped = false;

  function buildSpotChecks(card) {
    const scopeApi = window.__QIMO_PG_SCOPE__;
    const quizzes = scopeApi ? scopeApi.getScopedQuizzes() : (typeof allQuizzes !== 'undefined' && Array.isArray(allQuizzes) ? allQuizzes : []);
    const cards = scopeApi ? scopeApi.getScopedCards() : (Array.isArray(course?.cards) ? course.cards : []);
    const covered = new Set(scopeApi ? scopeApi.getCovered() : []);
    const missedIds = new Set(Object.entries(state?.quizzes || {}).filter(([, r]) => r?.value === 'miss').map(([k]) => k));
    const againCards = new Set(Object.entries(state?.cards || {}).filter(([, r]) => r?.value === 'again').map(([k]) => k));

    const scoreQuiz = (q) => {
      let s = Math.random() * 4;
      if (missedIds.has(q.id)) s += (card.bias === 'mistakes' ? 8 : 3);
      if (q._chId && !covered.has(q._chId)) s += 3.5;
      if (q.type && /简答|论述|案例|分析|名解/.test(q.type) && (card.bias === 'essay' || card.bias === 'high')) s += 4;
      if (Array.isArray(q.spec?.options) && q.spec.options.length >= 2 && card.bias === 'quiz') s += 4;
      return s;
    };

    const rankedQ = quizzes.map(q => ({ kind: 'quiz', item: q, chId: q._chId || '', score: scoreQuiz(q) }))
      .sort((a, b) => b.score - a.score);
    const rankedC = cards.map(c => {
      const cid = scopeApi ? scopeApi.resolveChapterId(c) : '';
      return {
        kind: 'card', item: c, chId: cid,
        score: Math.random() * 4 + (againCards.has(c.id) ? 6 : 0) + (cid && !covered.has(cid) ? 3 : 0) + (card.bias === 'cards' ? 5 : 1)
      };
    }).sort((a, b) => b.score - a.score);

    const picked = [];
    if (card.bias === 'cards') {
      picked.push(...rankedC.slice(0, 2), ...rankedQ.slice(0, 1));
    } else if (card.bias === 'quiz') {
      picked.push(...rankedQ.slice(0, 3));
    } else {
      picked.push(...rankedQ.slice(0, 2), ...rankedC.slice(0, 1));
    }
    if (picked.length < 3) {
      for (const x of [...rankedQ, ...rankedC]) {
        if (picked.length >= 3) break;
        if (!picked.some(p => p.item === x.item)) picked.push(x);
      }
    }
    return picked.slice(0, 3).map((entry, idx) => ({
      ...entry,
      uid: `${card.id}-${spotCheckSeed}-${idx}`,
      done: false,
      passed: false,
      revealed: false,
      chosenIdx: -1
    }));
  }
  window.__QIMO_TAROT_REFRESH_CHECKS__ = () => { activeSpotChecks = []; spotCheckSeed++; };

  function exportTarotPng(card, draw) {
    const W = 1080, H = 1440, canvas = document.createElement('canvas');
    canvas.width = W; canvas.height = H;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    const art = tarotArtMap();
    const imgSrc = art[card.id] || art.back || '';
    const info = draw.reversed ? card.rev : card.up;
    const luck = Math.min(99, card.luckBase + (draw.reversed ? -6 : 2) + Math.round(getTarotBlessing() * 0.08));

    function finish(cardImg) {
      const bg = ctx.createLinearGradient(0, 0, W, H);
      bg.addColorStop(0, '#141928'); bg.addColorStop(0.5, '#1b2236'); bg.addColorStop(1, '#0d111c');
      ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
      ctx.strokeStyle = 'rgba(226,194,126,0.52)'; ctx.lineWidth = 3;
      ctx.strokeRect(42, 42, W - 84, H - 84);
      ctx.strokeStyle = 'rgba(226,194,126,0.22)'; ctx.lineWidth = 1.5;
      ctx.strokeRect(56, 56, W - 112, H - 112);

      ctx.fillStyle = '#ebd096'; ctx.textAlign = 'center';
      ctx.font = '600 24px system-ui,"PingFang SC",sans-serif';
      ctx.fillText(`EXAM TAROT ORACLE  ·  ${draw.date}`, W / 2, 114);

      const cw = 420, ch = 630, cx = (W - cw) / 2, cy = 152;
      ctx.save();
      ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 32; ctx.shadowOffsetY = 14;
      ctx.fillStyle = '#0e1320'; ctx.fillRect(cx, cy, cw, ch);
      ctx.restore();
      if (cardImg) {
        ctx.save();
        if (draw.reversed) {
          ctx.translate(cx + cw / 2, cy + ch / 2); ctx.rotate(Math.PI);
          ctx.drawImage(cardImg, -cw / 2, -ch / 2, cw, ch);
        } else {
          ctx.drawImage(cardImg, cx, cy, cw, ch);
        }
        ctx.restore();
      }
      ctx.strokeStyle = '#e2c27e'; ctx.lineWidth = 3; ctx.strokeRect(cx, cy, cw, ch);

      ctx.fillStyle = '#faf0da'; ctx.font = '700 44px "Songti SC","Noto Serif CJK SC",Georgia,serif';
      ctx.fillText(`${card.num} · ${card.name.replace(/\s*·\s*/g, '·')}`, W / 2, 858);
      ctx.fillStyle = draw.reversed ? '#d8ccff' : '#ebd096';
      ctx.font = '600 25px system-ui,"PingFang SC",sans-serif';
      ctx.fillText(`${info.tag}   |   今日学运指数 ${luck}%`, W / 2, 912);

      ctx.fillStyle = 'rgba(244,237,224,0.92)'; ctx.font = '400 28px system-ui,"PingFang SC",sans-serif';
      const NO_START = new Set('，。！？；：、》」）】—…'.split(''));
      const chars = Array.from(info.quote), lines = [];
      let line = '';
      for (const ch of chars) {
        if (ctx.measureText(line + ch).width > W - 210 && line) {
          if (NO_START.has(ch) && line.length > 1) {
            const carry = line.slice(-1);
            lines.push(line.slice(0, -1));
            line = carry + ch;
          } else {
            lines.push(line); line = ch;
          }
        } else line += ch;
      }
      if (line) lines.push(line);
      const shownLines = lines.slice(0, 4);
      const quoteTop = 984;
      shownLines.forEach((l, i) => ctx.fillText(l, W / 2, quoteTop + i * 48));
      const quoteBottom = quoteTop + (shownLines.length - 1) * 48;

      const boxH = 128;
      const boxY = Math.round(quoteBottom + Math.max(44, (H - 115 - boxH - quoteBottom) * 0.48));
      ctx.fillStyle = 'rgba(212,175,110,0.06)';
      ctx.fillRect(108, boxY, W - 216, boxH);
      ctx.strokeStyle = 'rgba(212,175,110,0.36)'; ctx.lineWidth = 1.6;
      ctx.strokeRect(108, boxY, W - 216, boxH);
      ctx.textAlign = 'center';
      ctx.fillStyle = '#ebd096'; ctx.font = '600 24px system-ui,"PingFang SC",sans-serif';
      ctx.fillText('✦ 宜：' + info.doText, W / 2, boxY + 50, W - 256);
      ctx.fillStyle = '#f5b4b4';
      ctx.fillText('✕ 忌：' + info.avoidText, W / 2, boxY + 96, W - 256);

      ctx.textAlign = 'center'; ctx.fillStyle = 'rgba(241,233,216,0.68)';
      ctx.font = '500 22px system-ui,"PingFang SC",sans-serif';
      ctx.fillText(`${course?.course || '期末复习总册'} · 考前塔罗运势签`, W / 2, H - 68);

      const a = document.createElement('a');
      a.download = `考前塔罗签-${draw.date}-${card.id}.png`;
      a.href = canvas.toDataURL('image/png');
      a.click();
      if (typeof notice === 'function') notice('已导出高清「今日学运塔罗签」PNG（1080×1440）');
    }

    if (imgSrc) {
      const im = new Image();
      im.onload = () => finish(im);
      im.onerror = () => finish(null);
      im.src = imgSrc;
    } else finish(null);
  }

  function triggerDraw(forceNew = false) {
    const today = todayStr();
    const prev = getTodayDraw();
    const candidates = forceNew && prev ? TAROT_DECK.filter(c => c.id !== prev.cardId) : TAROT_DECK;
    const picked = candidates[Math.floor(Math.random() * candidates.length)];
    const reversed = Math.random() < 0.28;
    const entry = { date: today, cardId: picked.id, reversed, checked: false, blessed: false };
    const art = tarotArtMap();

    const commitResult = () => {
      saveTarotDraw(entry);
      spotCheckSeed++;
      activeSpotChecks = buildSpotChecks(picked);
      justFlipped = false;
      if (typeof window.__QIMO_PARTICLE_PULSE__ === 'function') window.__QIMO_PARTICLE_PULSE__();
      if (typeof render === 'function') render();
      if (typeof notice === 'function') {
        notice(`已抽出今日学运牌「${picked.name}」（${reversed ? '逆位' : '正位'}）`);
        const nEl = document.getElementById('notice');
        if (nEl) {
          nEl.classList.add('toast--tarot');
          setTimeout(() => nEl.classList.remove('toast--tarot'), 4200);
        }
      }
    };

    if (typeof window.__QIMO_VFX__?.playTarotSummon === 'function') {
      window.__QIMO_VFX__.playTarotSummon({
        backSrc: art.back || '',
        frontSrc: art[picked.id] || art.back || '',
        reversed,
        caption: `${picked.num} · ${picked.name}（${reversed ? '逆位' : '正位'}）`
      }, commitResult);
    } else {
      window.__QIMO_AUDIO__?.play?.('card_flip');
      justFlipped = true;
      commitResult();
    }
  }

  function renderSpotCheckPanel(card, draw) {
    if (!activeSpotChecks.length) activeSpotChecks = buildSpotChecks(card);
    const panel = node('section', '', 'panel tarot-check-panel');
    const head = node('div', '', 'row');
    head.style.justifyContent = 'space-between';
    head.append(
      node('h2', `🔮 牌面气运抽查（从《${course.course}》真实考点抽取）`),
      button('换一批抽查题', () => {
        spotCheckSeed++;
        activeSpotChecks = buildSpotChecks(card);
        if (typeof render === 'function') render();
      })
    );
    panel.append(head);
    if (!activeSpotChecks.length) {
      panel.append(node('p', '当前课程暂无题库或闪卡记录，可先去阅读正文。', 'muted'));
      return panel;
    }
    for (const [idx, entry] of activeSpotChecks.entries()) {
      const box = node('article', '', 'tarot-check-item');
      const top = node('div', '', 'tarot-check-head');
      const kindLabel = entry.kind === 'quiz' ? (entry.item.type || '真题抽查') : '冲刺闪卡抽查';
      top.append(
        node('span', `第 ${idx + 1} 签 · ${kindLabel}`, 'tarot-check-badge'),
        node('span', entry.done ? (entry.passed ? '✨ 抽查通关 +10 考运' : '已记入待复盘') : '待作答', 'muted')
      );
      box.append(top);

      if (entry.kind === 'quiz') {
        const q = entry.item;
        const spec = q.spec || {};
        const rawStem = String(q.prompt || q.q || q.question || '');
        const cleanStem = (spec.options && spec.options.length)
          ? rawStem.replace(/\r?\n\s*[A-HＡ-Ｈ]\s*[.．、:：)）][\s\S]*$/, '')
          : rawStem;
        box.append(node('p', plain(readableSources(cleanStem)), 'tarot-check-q'));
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
          const optWrap = node('div', '', 'tarot-check-opts');
          opts.forEach((optObj, oi) => {
            const btn = document.createElement('button');
            btn.type = 'button'; btn.className = 'tarot-check-opt';
            btn.textContent = optObj.label;
            if (entry.done) {
              if (correctSet.has(optObj.id)) btn.dataset.state = 'correct';
              else if (entry.chosenIdx === oi) btn.dataset.state = 'wrong';
            }
            btn.onclick = () => {
              if (entry.done) return;
              entry.done = true; entry.chosenIdx = oi; entry.revealed = true;
              const isAns = correctSet.has(optObj.id);
              entry.passed = isAns;
              if (entry.chId) window.__QIMO_PG_SCOPE__?.markCovered?.(entry.chId);
              if (typeof change === 'function' && q.id) change('quizzes', q.id, { value: isAns ? 'pass' : 'miss' });
              if (isAns) {
                window.__QIMO_AUDIO__?.play?.('quiz_pass');
                const nextB = addTarotBlessing(10);
                saveTarotDraw({ ...draw, checked: true, blessed: true });
                if (typeof notice === 'function') notice(`答对了！考运加持提升至 +${nextB}%`);
              } else {
                window.__QIMO_AUDIO__?.play?.('quiz_miss');
                saveTarotDraw({ ...draw, checked: true });
                if (typeof notice === 'function') notice('考前排雷成功！已自动记入错题追踪');
              }
              if (typeof render === 'function') render();
            };
            optWrap.append(btn);
          });
          box.append(optWrap);
        } else {
          const revealBtn = button(entry.revealed ? '已展开参考答案' : '先自己口述，再点此揭晓标答', () => {
            entry.revealed = true;
            if (typeof render === 'function') render();
          }, { className: entry.revealed ? '' : 'primary' });
          box.append(row(revealBtn));
          if (entry.revealed && !entry.done) {
            box.append(row(
              button('✨ 我答对了（+10 考运）', () => {
                entry.done = true; entry.passed = true;
                window.__QIMO_AUDIO__?.play?.('quiz_pass');
                if (entry.chId) window.__QIMO_PG_SCOPE__?.markCovered?.(entry.chId);
                if (typeof change === 'function' && q.id) change('quizzes', q.id, { value: 'pass' });
                addTarotBlessing(10);
                saveTarotDraw({ ...draw, checked: true, blessed: true });
                if (typeof render === 'function') render();
              }, { className: 'primary' }),
              button('还没熟（记入错题）', () => {
                entry.done = true; entry.passed = false;
                window.__QIMO_AUDIO__?.play?.('quiz_miss');
                if (typeof change === 'function' && q.id) change('quizzes', q.id, { value: 'miss' });
                saveTarotDraw({ ...draw, checked: true });
                if (typeof render === 'function') render();
              })
            ));
          }
        }
        if (entry.revealed) {
          const ansText = [q.answer || q.a ? `参考答案：${q.answer || q.a}` : '', q.analysis || q.explain || ''].filter(Boolean).join('\n');
          if (ansText) box.append(node('div', plain(readableSources(ansText)), 'tarot-check-answer'));
        }
      } else {
        const c = entry.item;
        box.append(node('p', plain(readableSources(c.title || c.front || '核心闪卡')), 'tarot-check-q'));
        if (!entry.revealed) {
          box.append(row(button('翻开闪卡核对', () => {
            entry.revealed = true;
            window.__QIMO_AUDIO__?.play?.('card_flip');
            if (typeof render === 'function') render();
          }, { className: 'primary' })));
        } else {
          const body = [c.plainLogic, c.reciteItems, c.fullAnswer, c.hint].filter(Boolean).join('\n');
          box.append(node('div', plain(readableSources(body || '已翻转')), 'tarot-check-answer'));
          if (!entry.done) {
            box.append(row(
              button('✨ 已背熟（+10 考运）', () => {
                entry.done = true; entry.passed = true;
                window.__QIMO_AUDIO__?.play?.('quiz_pass');
                if (entry.chId) window.__QIMO_PG_SCOPE__?.markCovered?.(entry.chId);
                if (typeof syncCardToMemory === 'function') syncCardToMemory(c, { rating: 'known' });
                addTarotBlessing(10);
                saveTarotDraw({ ...draw, checked: true, blessed: true });
                if (typeof render === 'function') render();
              }, { className: 'primary' }),
              button('再背一次（标为待巩固）', () => {
                entry.done = true; entry.passed = false;
                window.__QIMO_AUDIO__?.play?.('quiz_miss');
                if (typeof syncCardToMemory === 'function') syncCardToMemory(c, { rating: 'again', starred: true });
                saveTarotDraw({ ...draw, checked: true });
                if (typeof render === 'function') render();
              })
            ));
          }
        }
      }
      panel.append(box);
    }
    return panel;
  }

  window.__QIMO_TAROT_OVERVIEW_CARD__ = function tarotOverviewCard() {
    const draw = getTodayDraw();
    const art = tarotArtMap();
    const card = draw ? findCard(draw.cardId) : null;
    const sec = node('section', '', 'tarot-entry-card');
    sec.id = 'tarot-overview-entry';

    const thumb = node('div', '', 'tarot-entry-thumb' + (draw?.reversed ? ' reversed' : ''));
    const img = document.createElement('img');
    img.src = (card && art[card.id]) || art.back || '';
    img.alt = card ? card.name : '考前塔罗牌背';
    if (img.src) thumb.append(img);

    const body = node('div', '', 'tarot-entry-body');
    if (draw && card) {
      const info = draw.reversed ? card.rev : card.up;
      const luck = Math.min(99, card.luckBase + (draw.reversed ? -6 : 2) + Math.round(getTarotBlessing() * 0.08));
      body.append(
        node('div', `今日学运塔罗 · ${info.tag} · 运势 ${luck}%`, 'tarot-entry-tag'),
        node('h3', `${card.num} · ${card.name}`, 'tarot-entry-title'),
        node('p', `宜：${info.doText}`, 'tarot-entry-desc')
      );
    } else {
      body.append(
        node('div', '创意工坊 · 全章节 6 大高定玩法', 'tarot-entry-tag'),
        node('h3', '塔罗抽查 · 考场 Boss 攻防 · 极速填词 · 概念配对 · 火漆手账 · 急救扭蛋', 'tarot-entry-title'),
        node('p', '顶部一键覆盖全书全部章节或单章专项，3A 刀光与金箔特效 + 攒星尘点亮番茄微缩书房。', 'tarot-entry-desc')
      );
    }
    const acts = node('div', '', 'tarot-entry-actions');
    acts.append(button(draw ? '进入创意工坊' : '✨ 进入创意工坊', () => {
      if (typeof selectPage === 'function') selectPage('tarot');
    }, { className: 'primary', id: 'open-tarot-from-home' }));

    sec.append(thumb, body, acts);
    return sec;
  };

  window.__QIMO_TAROT_PANEL__ = function tarotPanel(root) {
    if (!root.closest || !root.closest('.pg-hub')) {
      titleFor(root, '考前塔罗 · 学运占卜与考点抽查', '静心抽一张今日学运牌，查看今日复习宜忌，并按牌面气运随机抽查本课高频考点。', 'tarot');
    }
    const studio = node('div', '', 'tarot-studio');
    const stage = node('section', '', 'tarot-stage-card');
    const art = tarotArtMap();
    const draw = getTodayDraw();
    const blessing = getTarotBlessing();

    const head = node('div', '', 'tarot-stage-head');
    const hLeft = node('div');
    hLeft.append(
      node('h2', draw ? `今日学运已启封 · ${draw.date}` : '静心默念本门课程，从牌阵中选取一张'),
      node('p', draw ? '牌面气运已与当前课程题库联动，完成下方抽查可点亮考运加持。' : '5 张盲选牌阵 · 8 张原创大阿卡纳学习牌 · 正逆位双解')
    );
    head.append(hLeft, node('span', `✨ 累计考运加持 +${blessing}%`, 'tarot-blessing-pill'));
    stage.append(head);

    if (!draw) {
      const fan = node('div', '', 'tarot-fan');
      fan.setAttribute('role', 'group'); fan.setAttribute('aria-label', '选择一张塔罗牌');
      for (let i = 0; i < 5; i++) {
        const slot = document.createElement('button');
        slot.type = 'button'; slot.className = 'tarot-deck-slot';
        slot.setAttribute('aria-label', `抽取第 ${i + 1} 张塔罗牌`);
        const img = document.createElement('img');
        img.src = art.back || ''; img.alt = '烫金星轨塔罗卡背';
        slot.append(img);
        slot.onclick = () => triggerDraw(false);
        fan.append(slot);
      }
      stage.append(fan, node('p', '点击任意一张烫金星轨牌背，翻转今日学运签', 'tarot-deck-hint'));
      studio.append(stage);
    } else {
      const card = findCard(draw.cardId);
      const info = draw.reversed ? card.rev : card.up;
      const luck = Math.min(99, card.luckBase + (draw.reversed ? -6 : 2) + Math.round(blessing * 0.08));

      const grid = node('div', '', 'tarot-reveal-grid');
      const flipWrap = node('div', '', 'tarot-flip-wrap');
      const flipInner = node('div', '', 'tarot-flip-inner' + (justFlipped ? '' : ' is-flipped'));
      const backFace = node('div', '', 'tarot-face tarot-face-back');
      const bImg = document.createElement('img'); bImg.src = art.back || ''; bImg.alt = '塔罗牌背';
      backFace.append(bImg);
      const frontFace = node('div', '', 'tarot-face tarot-face-front' + (draw.reversed ? ' reversed' : ''));
      const fImg = document.createElement('img'); fImg.src = art[card.id] || art.back || ''; fImg.alt = card.name;
      frontFace.append(fImg);
      flipInner.append(backFace, frontFace);
      flipWrap.append(flipInner);
      if (justFlipped) {
        justFlipped = false;
        requestAnimationFrame(() => requestAnimationFrame(() => flipInner.classList.add('is-flipped')));
      }

      const reading = node('div', '', 'tarot-reading');
      const tRow = node('div', '', 'tarot-card-title-row');
      tRow.append(
        node('h3', `${card.num} · ${card.name}`),
        node('span', info.tag, 'tarot-orientation' + (draw.reversed ? ' reversed' : ''))
      );
      const yiji = node('div', '', 'tarot-yiji');
      const doBox = node('div', '', 'tarot-yiji-box');
      doBox.append(node('strong', '✦ 今日宜'), node('span', info.doText));
      const avBox = node('div', '', 'tarot-yiji-box avoid');
      avBox.append(node('strong', '✕ 今日忌'), node('span', info.avoidText));
      yiji.append(doBox, avBox);

      const meter = node('div', '', 'tarot-luck-meter');
      const mLab = node('div', '', 'tarot-luck-label');
      mLab.append(node('span', '今日学运指数'), node('strong', `${luck}%`));
      const track = node('div', '', 'tarot-luck-track'), fill = node('div', '', 'tarot-luck-fill');
      fill.style.width = `${luck}%`;
      track.append(fill);
      meter.append(mLab, track);

      const acts = node('div', '', 'tarot-actions');
      acts.append(
        button('重抽一张转运', () => triggerDraw(true), { id: 'tarot-redraw-btn' }),
        button('导出高清塔罗签 PNG', () => exportTarotPng(card, draw), { className: 'primary', id: 'tarot-export-png' })
      );

      reading.append(tRow, node('blockquote', info.quote, 'tarot-oracle-quote'), yiji, meter, acts);
      grid.append(flipWrap, reading);
      stage.append(grid);
      studio.append(stage, renderSpotCheckPanel(card, draw));
    }

    const hist = getTarotHistory();
    if (hist.length) {
      const hPanel = node('section', '', 'panel');
      hPanel.append(node('h3', '近期抽牌记录'));
      const hWrap = node('div', '', 'tarot-history-grid');
      for (const item of hist.slice(0, 10)) {
        const c = findCard(item.cardId);
        hWrap.append(node('span', `${item.date} · ${c.name}（${item.reversed ? '逆' : '正'}）${item.blessed ? ' ✨' : ''}`, 'tarot-history-chip'));
      }
      hPanel.append(hWrap);
      studio.append(hPanel);
    }

    root.append(studio);
  };
})();
"""
