"""Offline course games for the playground."""

CSS = r"""
.bg-table{
  --sea:#89f4e2;--edge:#eed9a361;--sun:#ffe5a0;--glow:#4e3af966;
  --title:"Songti SC","STSong","SimSun",serif;
  position:relative;isolation:isolate;overflow:hidden;box-sizing:border-box;
  width:100%;min-width:0;padding:clamp(9px,1.7vw,22px);border:1px solid #b69c6c;
  border-radius:18px;color:#fff9ed;background:#11142a;overflow-wrap:anywhere;
  font:500 14px/1.45 "Microsoft YaHei UI","PingFang SC",sans-serif;
  font-variant-numeric:tabular-nums;container-type:inline-size
}
.bg-table *{box-sizing:border-box;min-width:0}
.bg-table:before,.bg-table:after{content:"";position:absolute;pointer-events:none;z-index:-1;inset:0}
.bg-table:before{
  background:var(--stage-art,radial-gradient(ellipse,#343263,transparent 80%)) center/100% 100% no-repeat;
  transition:filter .5s
}
.bg-table:after{
  background:radial-gradient(ellipse,transparent 36%,#07081b88),
    radial-gradient(ellipse at 50% 110%,var(--glow),transparent 64%);
  box-shadow:inset 0 0 0 4px #090f2570,inset 0 0 0 5px #fadf9a54
}
.bg-balatro:is([data-phase=hit],[data-phase=streak]){--glow:#fc427b9a}
.bg-balatro[data-phase=streak]:before{filter:hue-rotate(38deg) saturate(1.45)}
.bg-balatro:is([data-phase=defeat],[data-phase=roulette]){--glow:#ce15409c}
.bg-table:is([data-phase=victory],[data-phase=shop]){--glow:#22d7c578}
.bg-table[data-phase=shop]:before{filter:hue-rotate(-35deg)}
.bg-table button,.bg-slot,.bg-unit,.bg-reveal{
  color:#fff9ed;background:linear-gradient(165deg,#303351,#101328);border:1px solid var(--edge);border-radius:7px;
  padding:9px 6px;text-align:center;font:inherit;white-space:normal;overflow-wrap:anywhere;
  height:auto;max-width:100%;display:flex;align-items:center;justify-content:center;
  gap:4px;flex-direction:column;line-height:1.4
}
.bg-table button{
  cursor:pointer;min-height:42px;font-weight:700;
  transition:transform .18s ease,border-color .18s
}
.bg-table button:is(:hover,:focus-visible):enabled{border-color:var(--sun);outline:1px solid var(--sun);outline-offset:1px}
.bg-table button:active:enabled:not(.qfx-tilt-card){transform:scale(.97)}
.bg-table button:disabled{opacity:.62;cursor:default}
.bg-table button.bg-main{
  background:linear-gradient(112deg,#ecc275,#fff1bd 47%,#e4b865);color:#25152e;
  border:1px solid #fff3c9;box-shadow:inset 0 0 0 2px #965f273d;letter-spacing:.06em
}
.bg-table small{display:block;font-size:12px;font-weight:500;color:inherit}
.bg-table progress{display:block;border:none;background:#090d1b;height:6px;width:100%;margin:5px 0;accent-color:var(--sea);overflow:hidden;clip-path:polygon(4px 0,100% 0,calc(100% - 4px) 100%,0 100%)}
.bg-table progress::-webkit-progress-bar{background:#090d1b}
.bg-table progress::-webkit-progress-value{background:linear-gradient(100deg,var(--sea),#fdf8cb);transition:width .18s}
.bg-head,.bg-row,.bg-score,.bg-buffs{display:flex;align-items:center;flex-wrap:wrap;gap:7px;margin:8px 0}
.bg-head{justify-content:space-between;background:linear-gradient(90deg,#0c0f24ef,#14172bd6);border-block:1px solid var(--edge);padding:6px 10px}
.bg-head strong,.bg-note b{font-size:16px;color:var(--sun)}
.bg-head>span{display:flex;align-items:center;gap:5px}
.bg-row{justify-content:center}
.bg-row button{flex:1 1 auto}
.bg-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px;margin:10px 0}
.bg-grid.bg-three{grid-template-columns:repeat(3,minmax(0,1fr))}
.bg-grid.bg-two{grid-template-columns:repeat(2,minmax(0,1fr))}
.bg-shop{grid-template-columns:repeat(auto-fit,minmax(min(130px,100%),1fr))}
.bg-note{padding:10px;margin:8px 0;text-align:center;color:#fffaf3;background:linear-gradient(90deg,transparent,#0b1028ef 12% 88%,transparent)}
.bg-result{padding:clamp(18px,4cqw,42px) 0;text-align:center;text-shadow:0 2px 5px #09081e}
.bg-result>b{font:900 clamp(25px,5cqw,38px)/1.2 var(--title);letter-spacing:.1em;color:var(--sun)}
.bg-result button{margin:16px auto 0;min-width:min(220px,100%)}
.bg-pet{vertical-align:middle;width:32px;height:32px;object-fit:contain}
.bg-crest{display:block;width:min(52px,85%);height:auto;flex:none;margin:0 auto}
.bg-scene{max-width:1000px;margin:auto}
.bg-table .qfx-tilt-card.is-tilting{z-index:5}
.bg-table .qfx-cutin{padding-inline:10px}
html[data-motion3d=off] .bg-table :is(.qfx-canvas-layer,.qfx-cutin,.qfx-pop-layer){display:none}
html[data-motion3d=off] .bg-table,html[data-motion3d=off] .bg-table *{animation-duration:.01ms!important;animation-iteration-count:1!important}
.bg-table .qfx-cutin-title{font-size:clamp(16px,3.6cqw,22px)}

/* The engine owns ::after for foil. Keep the transparent metal rim independent. */
.bg-rank0,.bg-tier0,.bg-tier1{--rim:var(--rim-r);--gem:#b2ddff}
.bg-rank1,.bg-tier2,.bg-tier3{--rim:var(--rim-sr);--gem:#ebafff}
.bg-rank2,.bg-tier4,.bg-tier5{--rim:var(--rim-ssr);--gem:#ffe586}
.bg-table .bg-framed{
  position:relative;border:0;border-radius:9%;padding:clamp(18px,3cqw,32px) 13%;
  background:radial-gradient(ellipse at top,color-mix(in srgb,var(--gem) 29%,#151632),#10132a 82%);
  box-shadow:0 5px 10px #05061c88
}
.bg-framed:before{
  content:"";position:absolute;inset:-2.5% -3%;pointer-events:none;z-index:1;
  background:var(--rim,none) center/100% 100% no-repeat
}
.bg-framed>*{position:relative;z-index:2}
.bg-framed{text-shadow:0 1px 3px #06051c}
.bg-table .bg-nebula{
  background:var(--card-back,radial-gradient(#7144a4,#1c133e)) center/100% 100% no-repeat;
  border:none;border-radius:8%;padding:0;box-shadow:0 7px 12px #07071bbb
}
.bg-fan{display:flex;justify-content:center;align-items:end;gap:0;margin:0 auto 20px}
.bg-fan>span{display:grid;place-items:center;width:clamp(74px,14cqw,122px);aspect-ratio:3/4;color:var(--gem)}
.bg-fan>span:first-child{transform:translate(30%,9%) rotate(-17deg)}
.bg-fan>span:last-child{transform:translate(-30%,9%) rotate(17deg)}
.bg-fan>span:nth-child(2){z-index:2}
.bg-table .bg-fan .bg-framed{padding:0}
.bg-scoreboard{background:linear-gradient(100deg,#0c0e22ec,#231e39dd 65%,#10112ae8);border:1px solid #e9c9819e;border-radius:10px;padding:6px 10px}
.bg-scoreboard .bg-head{padding:0;background:none;border:0;margin:0}
.bg-score{justify-content:center;gap:6px;margin:0;font-weight:800;color:var(--sun)}
.bg-score b{
  font-size:clamp(15px,3cqw,22px);padding:4px 12px;line-height:1.35;position:relative;
  background:linear-gradient(115deg,#243b88,#13739c);color:white;
  clip-path:polygon(8px 0,100% 0,calc(100% - 8px) 100%,0 100%)
}
.bg-score b+b{background:linear-gradient(110deg,#a42158,#d93b49)}
.bg-score b+b:after{content:"";position:absolute;inset:0;background:linear-gradient(110deg,transparent 42%,#fff9,transparent 56%);transform:translateX(-110%)}
.bg-pop b{animation:bg-pop .4s ease}
.bg-pop b+b:after{animation:bg-flare .65s ease-out}
.bg-buffs{justify-content:center;gap:clamp(3px,2.3cqw,26px);font-size:12px;color:var(--sun);text-shadow:0 1px 4px #08091b}
.bg-buffs>span{display:grid;place-items:center;position:relative;gap:1px;font-weight:700}
.bg-buffs small{position:absolute;top:0;right:0;font-weight:900}
.bg-buffs>span:not(.bg-empty):before{content:"✦";position:absolute;left:4%;top:9%;animation:bg-glint 2s ease-in-out infinite alternate}
.bg-buffs>span:nth-child(even):before{animation-delay:-1s}
.bg-buffs .bg-crest{width:clamp(34px,7cqw,52px)}
.bg-buffs .bg-empty{filter:grayscale(1);opacity:.72}
.bg-badge{width:clamp(36px,7cqw,58px);aspect-ratio:1;object-fit:contain}
.bg-buffs>b{writing-mode:vertical-rl}
.bg-table .bg-rate,.bg-table .bg-face,.bg-table .bg-back{min-height:clamp(138px,30cqw,225px);gap:8px}
.bg-table .bg-rate{color:var(--gem)}
.bg-framed:is(.bg-tier4,.bg-tier5):before{inset:-6% -4% -3%}
.bg-table .bg-rate0{--gem:#afffde}
.bg-table .bg-rate2{--gem:#ffadb7}
.bg-face b{color:var(--gem)}
.bg-face .bg-crest{color:var(--gem);width:36px}
.bg-table .bg-back{justify-content:flex-end;padding:14% 10%;position:relative}
.bg-back span{background:#110d2bee;border-block:1px solid var(--sun);color:#fff7e0;padding:6px;width:100%}
.bg-hand{max-width:790px;margin-inline:auto;gap:14px}
.bg-turn{display:grid;perspective:900px;width:min(92%,350px);margin:14px auto}
.bg-turn>div{grid-area:1/1;backface-visibility:hidden;animation:bg-turn .53s cubic-bezier(.2,.67,.25,1)}
.bg-turn .bg-nebula{animation-name:bg-turn-back;transform:rotateY(180deg);pointer-events:none}
.bg-table .bg-reveal{min-height:192px;gap:10px;padding:28px 14%;color:var(--gem)}
.bg-reveal strong{color:#fff;font-size:16px}
.bg-reveal .bg-note{padding:0;background:none}
.bg-table .bg-tier5{background:radial-gradient(ellipse at top,#835899,#1b1635)}

/* Card duel. Leave the aisle clear between the red and blue camps. */
.bg-cardduel{--glow:#3248c055}
.bg-cardduel .bg-scene{max-width:850px}
.bg-grid:is(.bg-enemy,.bg-allies){max-width:650px;margin-inline:auto;gap:clamp(8px,3cqw,24px)}
.bg-grid.bg-enemy{--sea:#ff869b}
.bg-table .bg-unit{gap:2px;padding:clamp(19px,4cqw,34px) 16%;line-height:1.15}
.bg-table .bg-unit.bg-rank2:before{inset:-6% -4% -3%}
.bg-unit :is(b,small){text-shadow:0 1px 3px #090820;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;max-width:100%}
.bg-unit small{-webkit-line-clamp:1}
.bg-unit small:first-child{
  color:var(--gem);font-weight:800;max-width:none;white-space:nowrap;
  background:linear-gradient(90deg,transparent,#0a102aeb 13% 87%,transparent);padding:1px 7px
}
.bg-unit small:last-of-type{white-space:nowrap;max-width:none}
.bg-unit .bg-badge,.bg-unit .bg-crest{width:clamp(26px,6cqw,48px);color:var(--gem);margin:0}
.bg-unit progress{height:5px;margin:0;clip-path:polygon(2px 0,100% 0,calc(100% - 2px) 100%,0 100%)}
.bg-unit progress::-webkit-progress-value{background:linear-gradient(110deg,var(--sea) 20%,#fff8cd)}
.bg-unit progress:last-of-type{--sea:#61abff}
.bg-slot{border:1px dashed #a1cae6;background:#07122a99;min-height:84px;color:#c5ddff}
.bg-table button.bg-pick{padding:0;gap:4px;color:var(--sun);background:none;border-color:transparent;font-size:12px}
.bg-table button.bg-pick>span{
  display:inline-block;padding:1px 8px;border-radius:999px;position:relative;z-index:2;
  background:rgba(10,14,28,.88);border:1px solid rgba(255,218,130,.42);
  color:var(--sun);font-weight:700;line-height:1.35;box-shadow:0 2px 6px rgba(0,0,0,.45);
}
.bg-table button.bg-pick>span.bg-chosen{color:#7ff6ff;border-color:rgba(127,246,255,.65)}
.bg-pick .bg-unit{width:100%;flex:1}
.bg-pick .bg-unit b{background:rgba(10,14,30,.66);border-radius:6px;padding:2px 5px}
.bg-pick .bg-unit small:not(:first-child){background:rgba(10,14,30,.72);border-radius:999px;padding:1px 6px}
.bg-table .bg-pick :is(progress,small:last-of-type){display:none}
.bg-table .bg-pick .bg-unit b{-webkit-line-clamp:1}
.bg-table .bg-pick:has(.bg-chosen){color:var(--sea)}
.bg-chosen+.bg-unit{box-shadow:0 0 0 2px var(--sea)}
.bg-unit.bg-fallen{opacity:.54;filter:grayscale(1)}
.bg-unit.bg-strike{animation:bg-pop .26s ease}
.bg-unit.bg-hurt{animation:bg-hit .32s}
.bg-command{display:flex;align-items:center;justify-content:center;gap:8px;margin:4px auto;max-width:680px}
.bg-command .bg-note{flex:1;margin:0;padding:6px}
.bg-table button.bg-captain{
  position:relative;isolation:isolate;border:0;background:none;font-size:12px;
  color:var(--sun);padding:0;gap:0;text-shadow:0 1px 4px #070d1b;width:clamp(78px,20cqw,132px)
}
.bg-captain:before{
  content:"";position:absolute;z-index:-1;top:0;left:50%;transform:translateX(-50%);
  aspect-ratio:1;width:64%;border-radius:50%;border:1px solid #ffe5a0a6;
  background:radial-gradient(#8365d842,#776ee8a1 60%,transparent 66%)
}
.bg-captain.bg-cast:before{animation:bg-pulse .75s ease-out}
.bg-captain .bg-pet{width:100%;height:clamp(50px,13cqw,92px)}
.bg-captain span{white-space:nowrap;text-overflow:ellipsis;overflow:hidden;max-width:100%}

/* The route and sprites share the exact same 6 x 4 coordinate system. */
.bg-towerdef{--glow:#057c8d4d}
.bg-towerdef:before{filter:blur(14px) brightness(.38);background-size:cover}
.bg-towerdef .bg-scene{max-width:800px}
.bg-board{
  display:grid;grid-template-columns:repeat(6,minmax(0,1fr));grid-template-rows:repeat(4,minmax(0,1fr));
  aspect-ratio:6/4;position:relative;width:min(100%,620px);margin:auto;
  border:2px solid #edd49caa;border-radius:10px;overflow:hidden;
  background:linear-gradient(#17143736,#1714375c),var(--stage-art,linear-gradient(#284357,#0d162d)) center/100% 100%
}
.bg-table .bg-board button{
  min-height:0;margin:8%;padding:0;gap:0;font-size:clamp(15px,4.2cqw,22px);color:rgba(220,248,255,.92);
  background:rgba(14,28,58,.24);border:1px dashed rgba(165,225,255,.55);
  border-radius:10px;text-shadow:0 1px 4px rgba(0,0,0,.75)
}
.bg-board button:is(.bg-selected,:focus-visible,:hover){background:rgba(232,191,87,.58);border:2px solid #ffed98}
.bg-board button.bg-built{overflow:visible;border:0;background:rgba(18,32,70,.32);margin:2%}
.bg-board button.bg-built.bg-selected{outline:2px solid var(--sun)}
.bg-board small{font-size:11px;color:#fff39f;position:absolute;bottom:-7%;text-shadow:0 1px 3px #000;background:#231a33bf;border-radius:8px;padding-inline:4px}
.bg-road{position:relative;display:grid;place-items:center;background:rgba(20,16,42,.22);color:#fff2c0;font-weight:bold}
.bg-road span{
  position:absolute;top:2px;left:2px;z-index:6;
  background:rgba(14,18,38,.90);border:1px solid rgba(255,220,130,.58);
  padding:1px 5px;color:var(--sun);border-radius:6px;font-size:10px;line-height:1.25;
  box-shadow:0 2px 6px rgba(0,0,0,.55)
}
.bg-board svg{position:absolute;inset:0;width:100%;height:100%;color:#ffe296;opacity:.42;pointer-events:none}
.bg-tokens{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:2}
.bg-table .bg-tower{position:relative;width:100%;height:100%;object-fit:contain;pointer-events:none}
.bg-build .bg-tower{width:clamp(42px,8cqw,70px);height:auto}
.bg-build button{font-size:13px;padding:4px;gap:0}
.bg-board .bg-built{position:relative}
.bg-built.bg-firing .bg-tower{animation:bg-fire .24s ease-out}
.bg-invader{
  position:absolute;left:0;top:0;width:calc(100% / 6);height:25%;will-change:transform;
  display:grid;place-items:center;color:#ffd7a9;
  text-align:center;text-shadow:0 2px 3px #221322;--sea:#ff4769
}
.bg-invader.bg-boss-mob img{width:94%}
.bg-invader progress{position:absolute;top:0;left:10%;width:80%;z-index:1;margin:0;height:5px;border:1px solid #240e2f}
.bg-invader img{display:block;width:78%;aspect-ratio:1;object-fit:contain;animation:bg-hop .44s ease-in-out infinite alternate}
.bg-invader.bg-hit{animation:bg-hit .2s}
.bg-invader.bg-cold:before{
  content:"";position:absolute;bottom:0;inset-inline:0;height:36%;
  border:2px solid #a6fbff;box-shadow:0 0 8px #23b6ff,inset 0 0 11px #23b6ff;border-radius:50%
}
.bg-cold img{animation-duration:.96s}
.bg-paused .bg-invader img{animation-play-state:paused}
.bg-wave{color:var(--sun);font-size:12px;min-height:18px;margin:5px 0}
.bg-table .bg-ultimate:enabled{border-color:#ffe9b4;color:var(--sun);background:linear-gradient(135deg,#723d89,#50275f)}
@keyframes bg-pop{50%{scale:1.09}}
@keyframes bg-flare{to{transform:translateX(105%)}}
@keyframes bg-glint{from{opacity:.3;transform:translateY(0) scale(.6)}to{transform:translateY(-4px) scale(1.2)}}
@keyframes bg-turn{from{transform:rotateY(-180deg)}to{transform:rotateY(0deg)}}
@keyframes bg-turn-back{from{transform:rotateY(0deg)}to{transform:rotateY(180deg)}}
@keyframes bg-pulse{from{scale:.7}to{scale:1.65;opacity:0;transform:translateX(-30%)}}
@keyframes bg-hit{25%{filter:brightness(3) saturate(.2)}}
@keyframes bg-fire{35%{transform:rotate(-12deg) scale(1.2)}}
@keyframes bg-hop{to{transform:translateY(-8%) rotate(4deg)}}
@container (max-width:540px){
  .bg-grid:not(.bg-three,.bg-build){grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
  .bg-grid.bg-three,.bg-build{gap:5px}
  .bg-head,.bg-row,.bg-score{gap:4px;font-size:12px}
  .bg-head{padding:4px 6px}
  .bg-head strong{font-size:14px}
  .bg-score b{font-size:14px;padding:5px 9px}
  .bg-buffs{gap:2px;padding-inline:4px;justify-content:space-between;flex-wrap:nowrap}
  .bg-buffs>span{font-size:10px}
  .bg-buffs small{right:-1px}
  .bg-cardduel .bg-grid,.bg-cardduel .bg-note,.bg-cardduel .bg-head{margin-block:4px}
  .bg-cardduel .bg-unit{padding:15px 15% 16px;font-size:12px}
  .bg-table .bg-unit small{font-size:11px}
  .bg-cardduel .bg-unit small:nth-of-type(2){display:none}
  .bg-slot{min-height:46px;padding:4px;font-size:11px}
  .bg-pick .bg-unit :is(.bg-badge,.bg-crest){width:20px}
  .bg-deck .bg-pick .bg-unit{padding:14px 16% 15px}
  .bg-deck .bg-pick .bg-unit small{letter-spacing:0;white-space:nowrap;max-width:none}
  .bg-command .bg-note{padding:6px;font-size:12px}
  .bg-row button,.bg-build button{padding:5px 2px}
  .bg-shop button{flex-direction:row;flex-wrap:wrap;font-size:12px;padding:5px}
  .bg-shop button small{order:1}
  .bg-build button{font-size:12px}
  .bg-build small{font-size:11px}
}
@media(max-width:768px){
  .bg-table{margin-bottom:calc(88px + env(safe-area-inset-bottom,0px))}
  .bg-table button{scroll-margin-block:68px calc(92px + env(safe-area-inset-bottom,0px))}
}
@media(prefers-reduced-motion:reduce){
  .bg-table,.bg-table:before,.bg-table *,.bg-table *:before,.bg-table *:after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition:none!important}
  .bg-table .qfx-tilt-card.is-tilting{transform:none}
}
"""

JS = r"""
(() => {
  const GAME_ART = window.__QIMO_THEME_BUNDLE__?.gameArt || {};
  const stages = {balatro:'balatro_table_bg',cardduel:'cardduel_arena_bg',towerdef:'towerdef_board_bg'};
  const badges = ['badge_flame','badge_bolt','badge_shield','badge_compass'];
  const art = key => {
    const src=GAME_ART[key];
    return typeof src==='string' && /^data:image\/webp;base64,[A-Za-z0-9+/]+=*$/.test(src) ? src : '';
  };
  // Validate once. Keep long data URIs out of markup rebuilt on every combat turn.
  const images = new Map(Object.keys(GAME_ART).map(key=>[key,art(key)]));
  function sprite(key,cls,fallback='') {
    return images.get(key) ? `<img class="${cls}" alt="" draggable="false" data-bg-art="${key}">` : fallback;
  }
  const motion=()=>document.documentElement.dataset.motion3d!=='off' && !window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  function hydrate(root) {
    root.querySelectorAll('img[data-bg-art]:not([src])').forEach(el=>{ el.src=images.get(el.dataset.bgArt); });
    if (motion()) window.__QIMO_GAME_FX__?.bindTilt(root);
  }
  function pulse(el,cls) {
    if (!el) return;
    if (el.classList.contains(cls)) return;
    el.classList.add(cls);
    el.addEventListener('animationend',()=>el.classList.remove(cls),{once:true});
  }
  const scope = () => window.__QIMO_PG_SCOPE__;
  const list = x => Array.isArray(x) ? x : x ? [x] : [];
  const clean = x => {
    if (typeof x !== 'string') return '';
    return (typeof plain === 'function' ? plain(typeof readableSources === 'function' ? readableSources(x) : x) : x)
      .replace(/\s+/g,' ').trim();
  };
  const esc = x => String(x ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const hash = text => {
    let n = 2166136261;
    for (let i = 0; i < text.length; i++) n = Math.imul(n ^ text.charCodeAt(i),16777619);
    return n >>> 0;
  };
  const courseKey = () => course.id || course.course || 'course';
  const sound = (name,opts) => {
    const audio = window.__QIMO_AUDIO__;
    if (!audio?.isMuted?.()) audio?.play?.(name,opts);
  };
  const say = (mood,text) => window.__QIMO_PET_SAY__?.(mood,text,3000);
  function cover(item) {
    if (item.chId) scope()?.markCovered?.(item.chId);
  }
  function collectKnowledgeItems() {
    const api = scope(), out = [], terms = new Set(), answers = new Set();
    const chapters = api?.scopedChapters?.() || list(course.chapters).filter(c => !c.gallery);
    const titles = new Map(chapters.map(c => [c.id,clean(c.title)]));
    const filtered = api?.getScope?.() && api.getScope() !== 'all';
    function add(chId,front,back,kind='',quizId='') {
      const term = clean(front), meaning = clean(back);
      if (!term || !meaning || term === meaning || terms.has(term) || answers.has(meaning)) return;
      if (chId && !titles.has(chId)) return;
      terms.add(term); answers.add(meaning);
      const id = hash(JSON.stringify([courseKey(),chId,term,meaning]));
      out.push({id,term,meaning,chId,chapter:titles.get(chId) || kind || '课程',kind,quizId});
    }
    for (const c of api?.getScopedCards?.() || list(course.cards)) {
      const cid = api?.resolveChapterId?.(c) || c.chapterId || (titles.has(c.chapter) ? c.chapter : '');
      if (!filtered || cid) add(cid,c.q || c.title,c.a || c.fullAnswer,'闪卡');
    }
    for (const q of api?.getScopedQuizzes?.() || []) {
      const opts = list(q.spec?.options || q.options);
      const keys = list(q.spec?.correct || q.answer || q.a);
      const correct = opts.filter((o,i) => keys.includes(o.id || String.fromCharCode(65+i))).map(o => o.text || o);
      const stem = String(q.prompt || q.q || q.question || '').replace(/\n\s*[A-H][.．、:：)）][\s\S]*$/,'');
      add(q._chId,stem,correct.join('、') || q.a || q.answer,'题库',q.id);
    }
    function harvest(rows,cid,heading) {
      list(rows).forEach((r,i) => {
        if (!r) return;
        const body = clean(typeof r === 'string' ? r : r.answer || r.definition || r.core || r.body || r.text || r.sentence || r.meaning);
        const name = clean(r.term || r.topic || r.title || r.heading || r.word || r.keyword || r.name);
        const split = body.match(/^(.{1,32}?)[：:]\s*(.+)$/);
        if (name && body) add(cid,name,body);
        else if (split) add(cid,split[1],split[2]);
        else if (body || name) add(cid,`${heading} · ${i+1}`,body || name);
      });
    }
    for (const c of chapters) {
      harvest(c.concepts,c.id,c.title+' · 概念');
      for (const s of list(c.full)) {
        harvest(s.points || s.bullets,c.id,s.heading || c.title);
        add(c.id,s.heading,s.body);
      }
      harvest(c.crash?.skeleton,c.id,c.title+' · 骨架');
      harvest(c.keywords,c.id,c.title+' · 关键词');
      add(c.id,c.title,c.summary || c.must || c.crash?.oneLineTakeaway);
    }
    if (!filtered) {
      harvest(course.concepts,'','概念');
      harvest(course.crash?.skeleton,'','速记');
      harvest(course.one_sentence_list,'','必背一句');
      harvest(course.keywords,'','关键词');
    }
    // Keep sparse decks playable without attributing invented facts to the course.
    for (const [term,meaning] of [['主动回忆','合上笔记，凭记忆作答'],['间隔复习','隔一段时间再回看同一知识点'],['交错练习','在不同题型之间轮换练习'],['错因分析','找出答错的具体原因并订正'],['自我解释','用自己的话讲清推理过程'],['概念图','用连线标记概念之间的关系'],['限时自测','在规定时长内独立完成练习']]) {
      if (out.length >= 4) break;
      add('',term,meaning,'学习方法');
    }
    return out;
  }
  function deal(pool,n) {
    const target = pool[n % pool.length], cards = [target];
    for (let i=1; i<4; i++) cards.push(pool[(n+i) % pool.length]);
    let seed = hash(target.term+n);
    for (let i=3; i>0; i--) {
      seed = (Math.imul(seed,1664525)+1013904223) >>> 0;
      const j = seed % (i+1);
      [cards[i],cards[j]] = [cards[j],cards[i]];
    }
    return {target,cards};
  }
  const btn = (key,label,cls='',disabled=false) => `<button type="button" data-action="${key}" class="${cls}" ${disabled?'disabled':''}>${label}</button>`;
  const row = html => `<div class="bg-row">${html}</div>`;
  const grid = (html,cls='') => `<div class="bg-grid ${cls}">${html}</div>`;
  const meter = (n,max) => `<progress value="${Math.max(0,n)}" max="${max}"></progress>`;
  const head = (title,detail) => `<div class="bg-head"><strong>${title}</strong><span>${detail}</span></div>`;
  const note = text => `<div class="bg-note" role="status">${text}</div>`;
  function crest(n) {
    const paths = ['M7 27 17 11l6 10 4-5 6 11Z M13 18l5 2 3-2','M20 32V19M20 25Q6 25 8 12Q20 12 20 25Q34 23 32 8Q20 9 20 25','M14 9h12M17 9v9l-8 13h22l-8-13V9M14 24h12','M20 13Q14 9 8 11v17q6-2 12 2 6-4 12-2V11q-6-2-12 2v17'];
    return `<svg aria-hidden="true" viewBox="0 0 40 40" class="bg-crest" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M20 1 37 11v18L20 39 3 29V11Z"/><path d="${paths[n%4]}"/></svg>`;
  }
  function captain() {
    const pet=window.__QIMO_GET_ACTIVE_PET__?.(), src=pet?.sprites?.idle;
    const img=/^data:image\/(webp|png|jpeg|gif);base64,/i.test(src) ? `<img class="bg-pet" alt="" src="${esc(src)}">` : '✦';
    return `${img}<span>${esc(pet?.name || '星航员')}</span>`;
  }
  function quiz(q,title,level=()=>0) {
    return note(`${title} · ${esc(q.target.chapter)}<br><b>${esc(q.target.term)}</b>`) +
      grid(q.cards.map((c,i)=>btn('answer'+i,esc(c.meaning),`bg-framed bg-tier${level(c)} qfx-tilt-card`)).join(''),'bg-two bg-hand');
  }
  function settle(win,reward) {
    if (win) window.__QIMO_STARDUST__?.add?.(reward);
    sound(win?'victory':'defeat');
    say(win?'celebrate':'study',win?`航程完成，收获 ${reward} 星尘！`:'回顾一下刚才的考点，再试一次吧。');
  }
  const result = (win,reward,detail) => `<div class="bg-result"><b>${win?'✦ 通关 · +'+reward+' 星尘':'本次挑战未通过'}</b>${note(detail)}${btn('again','再来一局','bg-main')}</div>`;

  // Each tab owns just one delegated listener and at most one pending frame.
  function register(key,label,start) {
    let root, frame=0, currentScope, fx, petObserver;
    function unmount() {
      cancelAnimationFrame(frame);
      frame=0;
      root?.removeEventListener('click',click);
      petObserver?.disconnect();
      petObserver=null;
      fx?.destroy();
      fx=null;
      root?.remove();
      root=null; action=null;
    }
    let action;
    function click(event) {
      const b = event.target.closest('button[data-action]');
      if (b && root.contains(b) && !b.disabled) action(b.dataset.action);
    }
    function render(host) {
      const selected = scope()?.getScope?.();
      if (root && selected === currentScope) { host.append(root); return; }
      unmount();
      currentScope=selected;
      root=document.createElement('section');
      root.className='bg-table bg-'+key;
      root.setAttribute('aria-label',label);
      const scene=document.createElement('div');
      scene.className='bg-scene';
      root.append(scene);
      host.append(root);
      for (const [name,id] of Object.entries({'stage-art':stages[key],'rim-r':'frame_r','rim-sr':'frame_sr','rim-ssr':'frame_ssr','card-back':'card_back_nebula'})) {
        const src=images.get(id);
        if (src) root.style.setProperty('--'+name,`url("${src}")`);
      }
      if (key==='cardduel') {
        petObserver=new MutationObserver(()=>{
          for (const el of scene.querySelectorAll('.bg-captain')) el.innerHTML=captain();
        });
        petObserver.observe(document.documentElement,{attributes:true,attributeFilter:['data-pet']});
      }
      // Only the scene is replaced. Canvas, popups and cut-ins are its siblings.
      if (motion()) fx=window.__QIMO_GAME_FX__?.attach(root);
      function show(phase,html) {
        root.dataset.phase=phase;
        scene.innerHTML=html;
        hydrate(scene);
      }
      root.addEventListener('click',click);
      const pool = collectKnowledgeItems();
      function next(fn) {
        cancelAnimationFrame(frame);
        frame=fn ? requestAnimationFrame(fn) : 0;
      }
      function reset() {
        next(null);
        const dispatch=start(scene,pool,next,show,fx);
        action = key => key==='again' ? reset() : dispatch(key);
      }
      reset();
    }
    (window.__QIMO_EXTRA_GAMES__ ||= []).push({key,label,render,unmount});
  }

  function balatro(root,pool,next,show,fx) {
    const storage='qimo_v7_balatro_mastery', bestKey='qimo_v7_mirror_'+courseKey();
    const tiers=['普通','银边','金边','动态镭射','黑金典藏','星耀'];
    const buffs=['错题倍增','连击狂潮','急救护盾','闪卡全息','镜像加速'];
    const effects=['订正 +0.3×','每连击 +25','保连击 1 次','闪卡 +0.2×','4 秒内 +40'];
    const levels=[1,1,1,1,0], goals=[300,600,1000], names=['Blind 1','Blind 2','Boss Blind'];
    let mastery={},best=0;
    try {
      const data=JSON.parse(localStorage.getItem(storage));
      if (data && typeof data==='object' && !Array.isArray(data)) mastery=data;
      best=Number(localStorage.getItem(bestKey)) || 0;
    } catch {}
    const prefs = () => typeof state==='object' && state?.preferences;
    if (prefs()?.balatroMastery?.value) mastery={...mastery,...prefs().balatroMastery.value};
    function mirrorMastery() {
      if (prefs()) prefs().balatroMastery={value:mastery,updated_at:Date.now()};
    }
    function save() {
      try { localStorage.setItem(storage,JSON.stringify(mastery)); } catch {}
      mirrorMastery();
      // The portal rebuilds preferences from its allowlist after each queued write.
      if (typeof queue!=='undefined') queue?.then?.(mirrorMastery);
    }
    const record = c => mastery[c.id] ||= {wins:0,star:false};
    const tier = c => Math.min(5,Math.floor(Math.sqrt(record(c).wins || 0)));
    let blind=0,turn=0,score=0,total=0,credits=0,hearts=3,streak=0,shield=1,bonus=0;
    let phase='lobby',q,started,feedback='',gain=0,mult=1,chips=100,win=false;
    let wager=false,inspected=-1,doubled=false,fake,selected=-1;
    const startedAt=Math.floor(Math.random()*pool.length);
    const regular=()=>['recall','match_up','reverse_back'][turn%3];
    function question(mode) {
      phase=mode; feedback=''; gain=0; selected=-1;
      q=deal(pool,startedAt+blind*6+turn+(mode==='mirror'||mode==='roulette'?blind+1:0));
      if (mode==='roulette') fake=Math.floor(Math.random()*4);
      draw();
      started=performance.now();
      if (mode==='roulette') next(tick);
    }
    function tick() {
      const left=15-(performance.now()-started)/1000;
      if (left<=0) return finishBonus(false,'时间到');
      const clock=root.querySelector('.bg-clock'), text=Math.ceil(left)+'s';
      if (clock.textContent!==text) clock.textContent=text;
      next(tick);
    }
    function end(passed) {
      phase='end'; win=passed;
      settle(win,25);
      save();
      draw();
    }
    function finishBonus(ok,message) {
      next(null);
      if (ok) bonus+=doubled?1:0.5;
      else if (phase==='roulette') hearts--;
      feedback=message+(ok?` · 本局倍率 +${doubled?'1.0':'0.5'}`:phase==='roulette'?' · 失去 1 ♥':' · 再接再厉');
      sound(ok?'combo':'quiz_miss');
      phase='shop';
      if (!hearts) return end(false);
      draw();
      if (ok) fx?.burst(root.querySelector('.bg-score'),{stars:true});
    }
    function grade(ok,vague=false) {
      const c=q.target, r=record(c);
      const retry=r.miss || (c.quizId && typeof state==='object' && state?.quizzes?.[c.quizId]?.value==='miss');
      const fast=performance.now()-started < 4000;
      chips=100+streak*25*levels[1]+(fast?40*levels[4]:0);
      mult=1+bonus+(streak?0.2*streak-0.1:0)+(retry?0.3*levels[0]:0)+(c.kind==='闪卡'?0.2*levels[3]:0);
      gain=ok?Math.round(chips*mult):vague?30:0;
      score+=gain; total+=gain;
      feedback=ok?'答对了':vague?'模糊 · 基础分 +30':'再记一次';
      if (ok) {
        streak++; r.wins=(r.wins || 0)+1; cover(c);
        sound('balatro_mult',{combo:streak});
        if (streak>=2) sound('combo',{combo:streak});
      } else {
        if (!vague) hearts--;
        if (shield && streak) { shield--; feedback+=' · 护盾保住连击'; }
        else streak=0;
        sound('quiz_miss');
      }
      r.miss=!ok;
      if (c.quizId && typeof change==='function') change('quizzes',c.quizId,{value:ok?'pass':'miss'});
      save();
      phase='reveal';
      draw();
      fx?.burst(root.querySelector('.bg-reveal'),{stars:true,count:ok?24:10,ringRadius:84});
      if (ok) {
        fx?.popup(root.querySelector('.bg-score'), '+'+gain, 'crit');
        if (score>=goals[blind] || streak===3) fx?.cutIn('盲注击破 · 满绩连击！',names[blind]+' · '+streak+' 连击');
        else fx?.shake();
      }
    }
    function proceed() {
      if (!hearts || (turn===5 && score<goals[blind])) return end(false);
      if (score>=goals[blind]) {
        if (blind===2) return end(true);
        credits+=score; phase='shop'; feedback='达标！本关注入 '+score+' 积分'; wager=false;
        draw();
      } else { turn++; question(regular()); }
    }
    function badge(i) {
      return sprite(badges[i%4],'bg-badge',crest(i));
    }
    function hud() {
      return '<div class="bg-scoreboard">'+head(names[blind]+' · '+score+' / '+goals[blind],`♥ ${hearts}　题 ${Math.min(6,turn+1)}/6　连胜 ${streak}`)+
        meter(score,goals[blind])+`<div class="bg-score ${gain?'bg-pop':''}"><b>Chips ${chips}</b> × <b>Mult ${mult.toFixed(1)}</b><span>总分 ${total}${gain?' (+'+gain+')':''}</span></div></div>`+
        `<div class="bg-buffs"><b>${levels.filter(Boolean).length}/5</b>${levels.map((n,i)=>`<span class="${n?'':'bg-empty'}" title="${effects[i]}">${badge(i)}${buffs[i]}<small>${n?'ⅠⅡ'[n-1]:'◇'}</small></span>`).join('')}</div>`;
    }
    function shop() {
      return head('盲注商店',`积分 ${credits} · 加成 +${bonus.toFixed(1)}×`)+note(feedback)+
        grid(levels.map((n,i)=>btn('buy'+i,`${badge(i)}${buffs[i]}<small>${effects[i]} / 级</small>${n===2?'已满级':(n?'升级':'启用')+' · 200'}`,'',credits<200||n===2)).join(''),'bg-shop')+
        (!wager?row(btn('roulette','恶魔轮盘 · 押 1 ♥')+btn('mirror','镜像速战')):'')+
        row(btn('next','前往 '+names[blind+1],'bg-main'));
    }
    function body() {
      if (phase==='lobby') return `<div class="bg-result"><div class="bg-fan" aria-hidden="true">
        <span class="bg-framed qfx-tilt-card bg-rank1">${badge(1)}</span><span class="bg-nebula qfx-tilt-card">${images.get('card_back_nebula')?'':crest(3)}</span><span class="bg-framed qfx-tilt-card bg-rank2">${badge(0)}</span>
        </div><b>星轨牌局</b>
        ${note('每关最多 6 题，目标依次为 300、600、1000 分。<br>答错扣 1 ♥，连击会提高下一手得分。')}${btn('start','开始背考','bg-main')}</div>`;
      if (phase==='end') return result(win,25,`${names[blind]} · 总分 ${total} · 剩余 ${hearts} ♥`);
      if (phase==='shop') return shop();
      const c=q.target;
      if (phase==='reveal') return `<div class="bg-turn"><div class="bg-nebula"></div><div class="bg-framed bg-reveal qfx-tilt-card bg-tier${tier(c)}"><b>${feedback} · ${tiers[tier(c)]}</b>
        <div>${esc(c.term)}</div><strong>${esc(c.meaning)}</strong>
        ${selected>=0 && q.cards[selected]!==c?note('你的选择 · '+esc(regular()==='reverse_back'?q.cards[selected].term:q.cards[selected].meaning)):''}</div></div>`+
        row(btn('star',record(c).star?'★ 已珍藏':'☆ 珍藏')+btn('continue',!hearts||score>=goals[blind]||turn===5?'结算':'下一张','bg-main'));
      if (phase==='roulette') {
        const seconds=Math.max(0,Math.ceil(15-(performance.now()-started)/1000));
        return head('真 3 假 1 · 找出错配',`<b class="bg-clock">${seconds}s</b> · 赢 +${doubled?'1.0':'0.5'}×`)+
          grid(q.cards.map((x,i)=>btn('pick'+i,`${esc(x.term)}<small>${esc(q.cards[i===fake?(i+1)%4:i].meaning)}</small>${i===inspected?' ✓ 真':''}`,`bg-framed bg-tier${tier(x)} qfx-tilt-card`,inspected===i)).join(''),'bg-two')+
          row(btn('inspect','验牌', '',inspected>=0)+btn('double','双倍','',doubled));
      }
      if (phase==='mirror') return head('镜像速战',best?`打破 ${best} ms · +0.5×`:'首轮 4 秒内 · +0.5×')+quiz(q,'选出释义',tier);
      const back=phase==='reverse_back';
      return head(esc(c.chapter),phase==='recall'?'先回忆，再翻牌':back?'看义选词':'看词选义')+
        note(`<b>${esc(back?c.meaning:c.term)}</b>`)+
        (phase==='recall'?grid(['认识','模糊','忘记了'].map((v,i)=>btn('rate'+i,badge([2,3,0][i])+v,'bg-framed qfx-tilt-card bg-tier'+tier(c)+' bg-rate bg-rate'+i)).join(''),'bg-three'):
          grid(q.cards.map((x,i)=>btn('pick'+i,back?`<span>${esc(x.term)}</span>`:
            `<b>${['5♥','Q♠','J♦','10♣'][i]}</b>${crest(x.id)}<span>${esc(x.meaning)}</span>`,
            back?'bg-nebula bg-back qfx-tilt-card':`bg-face bg-framed qfx-tilt-card bg-tier${tier(x)}`)).join(''),'bg-hand'));
    }
    function draw() {
      show(phase==='end'?(win?'victory':'defeat'):phase==='reveal' && gain?(streak>=2?'streak':'hit'):phase,hud()+body());
    }
    save();
    draw();
    return key => {
      if (key==='start') return question(regular());
      if (key==='star') {
        const r=record(q.target); r.star=!r.star; save();
        root.querySelector('[data-action="star"]').textContent=r.star?'★ 已珍藏':'☆ 珍藏';
        return;
      }
      if (key==='continue') return proceed();
      if (key==='next') {
        blind++; score=turn=0; shield=levels[2]; chips=100; mult=1+bonus;
        return question(regular());
      }
      if (key.startsWith('buy')) {
        const i=+key.slice(-1);
        if (credits>=200 && levels[i]<2) { levels[i]++; credits-=200; sound('card_flip'); draw(); }
        return;
      }
      if (key==='roulette'||key==='mirror') {
        wager=true; doubled=false; inspected=-1; started=performance.now();
        return question(key);
      }
      if (phase==='roulette' && performance.now()-started>=15000) return finishBonus(false,'时间到');
      if (key==='inspect') { inspected=(fake+1+Math.floor(Math.random()*3))%4; draw(); return; }
      if (key==='double') { doubled=true; draw(); return; }
      sound('card_flip');
      selected=+key.slice(-1);
      if (phase==='roulette') return finishBonus(selected===fake,'错配为第 '+(fake+1)+' 张');
      if (phase==='mirror') {
        const ms=Math.max(1,Math.round(performance.now()-started));
        const right=q.cards[selected]===q.target;
        const ok=right && ms<(best||4000);
        if (right && (!best||ms<best)) {
          best=ms;
          try { localStorage.setItem(bestKey,String(best)); } catch {}
        }
        if (right) cover(q.target);
        return finishBonus(ok,`${ms} ms · ${right?'正确':esc(q.target.meaning)}`);
      }
      if (phase==='recall') { selected=-1; grade(key==='rate0',key==='rate1'); }
      else grade(q.cards[selected]===q.target);
    };
  }

  function cardduel(root,pool,next,show,fx) {
    const waves=['预习小队','混淆精英','期末领主'], skills=['破甲','护盾','连击','治愈'];
    let wave=0,team=[],foes,hand,q,stage,boost=0,step=0,speed=1,last=0,log='',won=false;
    const reviews=[];
    function unit(c,i,enemy=false) {
      const rank=enemy?wave:[0,1,0,2][i], skill=(i+wave+(enemy?1:0))%4;
      const max=enemy?35+wave*16:54+rank*9;
      const def=enemy?3+wave*2:5+rank*3;
      return {c,skill,rank,cost:rank+1,max,hp:max,def,shield:def+(skill===1?12:0),atk:enemy?11+wave*5:15+rank*4};
    }
    function prepare() {
      stage='deploy'; boost=step=0; team=[]; log='';
      hand=deal(pool,wave*4).cards.map((c,i)=>unit(c,i));
      foes=deal(pool,wave*4+2).cards.slice(0,3).map((c,i)=>unit(c,i,true));
      q=deal(pool,wave*3+1);
      draw();
    }
    const mana=()=>6-team.reduce((n,c)=>n+c.cost,0);
    function card(u) {
      const {c,rank,skill,atk,def,hp,max,shield}=u;
      return `<span class="bg-unit bg-framed qfx-tilt-card bg-rank${rank} ${hp<=0?'bg-fallen':''}">
        <small>${['R','SR','SSR'][rank]} · ${skills[skill]}</small>${sprite(badges[skill],'bg-badge',crest(c.id))}
        <small>${esc(c.chapter)}</small><b title="${esc(c.term)}">${esc(c.term)}</b>
        <small>攻 ${atk} 防 ${def}</small>${meter(hp,max)}<small>HP ${hp} 盾 ${shield}</small>${meter(shield,40)}</span>`;
    }
    function lane(units,side) {
      return grid([0,1,2].map(i=>units[i]?card(units[i]):`<span class="bg-slot">${i?'后排':'前锋'} ${i+1}</span>`).join(''),'bg-three '+side);
    }
    function draw() {
      const header=head(`${wave+1}/3 · ${waves[wave]}`,`行动 ${step}`);
      let controls='';
      if (stage==='end') controls=result(won,30,`本波行动 ${step} 次`+(reviews.length?'<br>回顾 · '+reviews.map(esc).join('<br>'):''));
      else if (stage==='quiz') controls=quiz(q,'知识共鸣')+row(btn('cancel','返回布阵'));
      else if (stage==='deploy') controls=head('上阵 1–3 张 · 再点撤回','费用剩余 '+mana())+
        grid(hand.map((u,i)=>btn('unit'+i,`${team.includes(u)?'<span class="bg-chosen">✓ 已上阵</span>':'◆ '+u.cost+' 费'}${card(u)}`,'bg-pick',!team.includes(u)&&(team.length===3||u.cost>mana()))).join(''),'bg-deck')+
        row(btn('quiz','知识共鸣','',!!boost)+btn('fight','开战','bg-main',!team.length));
      else if (stage==='between') controls=row(btn('advance','下一波 · 重新布阵','bg-main'));
      else controls=row(btn('speed',speed+'x')+btn('skip','跳过演播'));
      const instruction=team.length?'已上阵 '+team.length+' 张 · 可直接开战或答题共鸣':'点选手牌上阵，答对共鸣题可加攻、加盾。';
      const command=`<div class="bg-command">${btn('captain',captain(),'bg-captain')}${note(log||instruction)}</div>`;
      show(stage==='end'?(won?'victory':'defeat'):'duel',header+lane(foes,'bg-enemy')+command+lane(team,'bg-allies')+controls);
    }
    function playHit({ally,slot,target,crit,hit,heal,ultimate}) {
      const allies=root.querySelectorAll('.bg-allies .bg-unit'), enemies=root.querySelectorAll('.bg-enemy .bg-unit');
      const from=(ally?allies:enemies)[slot], to=(ally?enemies:allies)[target];
      if (!from || !to) return;
      from.classList.add('bg-strike');
      to.classList.add('bg-hurt');
      const color=ally?'#72eaff':'#ff789d';
      fx?.beam(from,to,{color,width:crit?7:4});
      if (crit) fx?.slash(to,{color:'#ffe186'});
      fx?.popup(to,hit,crit?'crit':'dmg');
      if (heal) fx?.popup((ally?allies:enemies)[heal.slot],'+'+heal.value,'heal');
      if (ultimate) {
        const pet=root.querySelector('.bg-captain');
        pulse(pet,'bg-cast');
        for (const el of enemies) {
          fx?.beam(pet,el,{color:'#ffe398'});
          fx?.popup(el,'−10','crit');
        }
      }
      if (ally && ((boost===1 && step===1) || (stage==='end' && won))) {
        fx?.cutIn('知识共鸣 · 绝杀斩击！',stage==='end'?'期末领主 · 击破':'首轮暴击');
      } else fx?.shake();
    }
    function advance() {
      const round=Math.floor(step/6), slot=Math.floor(step%6/2);
      const ally=step%2===0, mine=ally?team:foes, other=ally?foes:team;
      const a=mine[slot], b=other[slot]?.hp>0?other[slot]:other.find(u=>u.hp>0);
      step++;
      if (!a || a.hp<=0) return;
      const crit=(round+slot)%4===2 || (ally && boost===1 && !round);
      const damage=Math.max(4,a.atk-(a.skill===0?0:Math.floor(b.def/2))) * (crit?2:1);
      const blocked=Math.min(b.shield,damage);
      b.shield-=blocked;
      b.hp=Math.max(0,b.hp-damage+blocked-(a.skill===2?5:0));
      const lost=damage-blocked+(a.skill===2?5:0);
      const hit=[lost?'−'+lost:'',blocked?'盾−'+blocked:''].filter(Boolean).join(' ');
      let heal;
      if (a.skill===3) {
        const hurt=mine.find(u=>u.hp>0 && u.hp<u.max);
        if (hurt) { const n=Math.min(6,hurt.max-hurt.hp); hurt.hp+=n; heal={slot:mine.indexOf(hurt),value:n}; }
      }
      log=`${ally?'我方':'考官'} ${slot+1} 号位 · ${skills[a.skill]} ${crit?'暴击 ':''}${hit}`;
      const ultimate=ally && round%3===1 && slot===team.findIndex(u=>u.hp>0);
      if (ultimate) {
        for (const u of foes) u.hp=Math.max(0,u.hp-10);
        log='✦ 主将奥义 · 全体考官 −10';
      }
      if (!other.some(u=>u.hp>0)) {
        if (ally && wave<2) { stage='between'; log='守住阵地，准备迎接下一波。'; }
        else { stage='end'; won=ally; settle(won,30); }
      }
      return {ally,slot,target:other.indexOf(b),crit,hit,heal,ultimate};
    }
    function frame(now) {
      if (now-last>=520/speed) {
        last=now;
        let attack;
        do { attack=advance(); } while (!attack && stage==='fight');
        if (stage==='fight') sound(attack.crit?'combo':'card_slash',{crit:attack.crit});
        draw();
        playHit(attack);
      }
      if (stage==='fight') next(frame);
    }
    prepare();
    return key => {
      if (key==='captain') {
        const pet=root.querySelector('.bg-captain');
        pulse(pet,'bg-cast');
        fx?.burst(pet,{count:12,stars:true,ringRadius:46});
        return;
      }
      if (key.startsWith('unit')) {
        const u=hand[+key.slice(-1)];
        if (team.includes(u)) team.splice(team.indexOf(u),1);
        else if (team.length<3 && mana()>=u.cost) team.push(u);
        sound('card_flip');
      } else if (key==='quiz') stage='quiz';
      else if (key==='cancel') stage='deploy';
      else if (key.startsWith('answer')) {
        const ok=q.cards[+key.slice(-1)]===q.target;
        boost=ok?1:-1;
        for (const u of ok?hand:foes) { u.atk+=ok?6:3; if (ok) u.shield+=12; }
        if (ok) cover(q.target);
        else {
          reviews.push(q.target.term+' → '+q.target.meaning);
          if (q.target.quizId && typeof change==='function') change('quizzes',q.target.quizId,{value:'miss'});
        }
        log=ok?'知识共鸣 · 攻 +6　盾 +12　首轮暴击':'考官激怒 · 攻 +3。正确答案为 '+esc(q.target.meaning);
        sound(ok?'combo':'quiz_miss'); stage='deploy';
      } else if (key==='fight') {
        stage='fight'; last=performance.now(); log='双方就位'; next(frame);
      } else if (key==='skip') {
        next(null);
        while (stage==='fight') advance();
      } else if (key==='speed') speed=3-speed;
      else if (key==='advance') { wave++; return prepare(); }
      draw();
      if (key.startsWith('answer') && boost===1) {
        const pet=root.querySelector('.bg-captain');
        pulse(pet,'bg-cast');
        fx?.burst(pet,{stars:true});
        fx?.popup(pet,'攻 +6  盾 +12','heal');
      }
    };
  }

  function towerdef(root,pool,next,show,fx) {
    const path=[0,1,7,13,14,15,9,3,4,5,11,17,23];
    const types=['术语箭塔','逻辑法阵','错题霜塔','考神光环'];
    const costs=[35,50,40,30], bounty=15;
    const towerArt=['tower_arrow','tower_arcane','tower_frost','tower_aura'];
    const mobArt=['mob_slime','mob_imp','mob_knight','mob_boss'];
    const colors=['#ffdc89','#eb91ff','#67edff'];
    const towerIcon=i=>sprite(towerArt[i],'bg-tower',types[i].slice(-2));
    const towers=new Map(), enemies=[];
    const xy=i=>[i%6,Math.floor(i/6)];
    const distance=([x,y],[a,b])=>Math.hypot(x-a,y-b);
    let wave=1,hp=6,ink=120,rage=0,kills=0,selected=8,stage='build',speed=1;
    let q,asked=0,over=0,time=0,spawn=0,remaining=0,paused=false,last=0,won=false;
    let message='点空格选址，再点塔名建造。敌人沿虚线前往学院。';
    function draw() {
      const header=head(`第 ${wave}/4 波 · 学院 ${hp} ♥`,`灵墨 <b data-ink>${ink}</b>`);
      if (stage==='end') {
        show(won?'victory':'defeat',header+result(won,35,`击退 ${kills} 名考官 · 学院剩余 ${hp} ♥`));
        return;
      }
      const tower=towers.get(selected);
      const controls=tower?row(`${types[tower.type]} Lv.${tower.level}`+
        btn('up',tower.level===3?'满级':'升级 −30','',tower.level===3||ink<30)+btn('sell','出售 +'+Math.floor(tower.spent*.7))):
        grid(types.map((name,i)=>btn('build'+i,`${towerIcon(i)}${name}<small>${['速射','溅射','减速','邻塔加速'][i]} · ${costs[i]}</small>`,'',ink<costs[i])).join(''),'bg-build');
      const line=path.map(i=>{const [x,y]=xy(i); return `${x+.5},${y+.5}`;}).join(' ');
      const board=`<div class="bg-board ${paused||q?'bg-paused':''}">${Array.from({length:24},(_,i)=>{
        const t=towers.get(i);
        if (path.includes(i)) return `<span class="bg-road">${i===0?'<span>入口</span>':i===23?'<span>学院</span>':''}</span>`;
        return btn('tile'+i,t?`${towerIcon(t.type)}<small>${'★'.repeat(t.level)}</small>`:'＋',
          (selected===i?'bg-selected ':'')+(t?'bg-built':''));
      }).join('')}<svg aria-hidden="true" viewBox="0 0 6 4" preserveAspectRatio="none"><polyline points="${line}" fill="none" stroke="currentColor" stroke-width=".06" stroke-linecap="round" stroke-dasharray=".1 .13"/></svg><div class="bg-tokens"></div></div>`;
      show('tower',header+board+'<div class="bg-row bg-wave"><span data-wave></span><span data-over></span></div>'+
        (q?quiz(q,'灵墨充能 · +40')+row(btn('cancel','返回棋盘')):
          row(btn('play',stage==='build'?'开始本波':paused?'继续':'暂停','bg-main')+btn('speed',speed+'x')+
            btn('charge','灵墨充能')+btn('ult',`桌宠奥义 ${rage}%`,'bg-ultimate',rage<100||!enemies.length))+
          controls+note(message)));
      for (const tile of root.querySelectorAll('[data-action^="tile"]')) {
        const i=+tile.dataset.action.slice(4), t=towers.get(i);
        tile.setAttribute('aria-label',`第 ${i+1} 格 · ${t?types[t.type]+' '+t.level+' 级':'选择建塔位置'}`);
        tile.setAttribute('aria-pressed',String(i===selected));
        if (t) t.el=tile;
      }
      // Buffs only change when towers are built, sold or upgraded.
      const auras=[...towers.values()].filter(t=>t.type===3);
      for (const t of towers.values()) {
        t.aura=Math.max(0,...auras.filter(a=>distance(t.pos,a.pos)<1.5).map(a=>a.level));
      }
      const layer=root.querySelector('.bg-tokens');
      for (const e of enemies) layer.append(e.el);
      updateHud();
      paint();
    }
    function updateHud() {
      root.querySelector('[data-wave]').textContent=`来敌 ${remaining+enemies.length} · 击退 ${kills}`;
      root.querySelector('[data-ink]').textContent=ink;
      const ult=root.querySelector('[data-action="ult"]');
      if (!ult) return;
      ult.disabled=rage<100 || !enemies.length;
      ult.textContent=`桌宠奥义 ${rage}%`;
      const up=root.querySelector('[data-action="up"]');
      if (up) up.disabled=towers.get(selected).level===3 || ink<30;
      for (const btn of root.querySelectorAll('[data-action^="build"]')) btn.disabled=ink<costs[+btn.dataset.action.slice(-1)];
    }
    function paint() {
      const buff=root.querySelector('[data-over]'), label=over>0?`攻速 +50% · ${over.toFixed(1)}s`:'';
      if (buff.textContent!==label) buff.textContent=label;
      for (const e of enemies) {
        e.el.style.transform=`translate3d(${e.pos[0]*100}%,${e.pos[1]*100}%,0)`;
      }
    }
    function damageMob(e,damage) {
      e.hp-=damage;
      e.el.firstChild.value=Math.max(0,e.hp);
      pulse(e.el,'bg-hit');
    }
    function step(dt) {
      time+=dt; over=Math.max(0,over-dt);
      let dirty=false;
      if (dt>0 && remaining && time>=spawn) {
        remaining--; spawn=time+1.1-wave*.08;
        const health=26+wave*17+(remaining===0?wave*16:0);
        const el=document.createElement('span');
        const kind=remaining?(remaining+wave)%3:3;
        el.className='bg-invader'+(kind===3?' bg-boss-mob':'');
        el.innerHTML=meter(health,health)+sprite(mobArt[kind],'bg-mob',['史莱姆','小恶魔','骑士','领主'][kind]);
        root.querySelector('.bg-tokens').append(el);
        const img=el.querySelector('img');
        if (img) img.src=images.get(mobArt[kind]);
        dirty=true;
        enemies.push({pos:xy(0),hp:health,d:0,slow:0,el});
      }
      for (const e of enemies) {
        e.d+=dt*(.85+.11*wave)*(e.slow>0?.45:1);
        if (e.slow>0 && (e.slow-=dt)<=0) e.el.classList.remove('bg-cold');
        const j=Math.min(path.length-2,Math.floor(e.d)), b=xy(path[j+1]);
        e.pos=xy(path[j]).map((v,i)=>v+(b[i]-v)*(e.d-j));
      }
      // Position even newly spawned targets before the engine samples their bounds.
      paint();
      enemies.sort((a,b)=>b.d-a.d);
      for (const t of towers.values()) {
        if (t.type===3) continue;
        t.cool-=dt*(over>0?1.5:1)*(1+.3*t.aura);
        if (t.cool>0) continue;
        const e=enemies.find(x=>x.hp>0 && distance(t.pos,x.pos)<=1.65+t.level*.18);
        if (!e) continue;
        t.cool=[.38,1,.72][t.type];
        const damage=[9,18,7][t.type]*(1+.65*(t.level-1));
        damageMob(e,damage);
        if (t.type===2) { e.slow=1.7; e.el.classList.add('bg-cold'); }
        if (t.type===1) for (const x of enemies) {
          if (x!==e && x.hp>0 && distance(e.pos,x.pos)<=1.4) damageMob(x,damage*.8);
        }
        pulse(t.el,'bg-firing');
        fx?.beam(t.el,e.el,{color:colors[t.type],width:t.type===1?6:3});
        sound('tower_shot');
      }
      for (let i=enemies.length-1;i>=0;i--) {
        const e=enemies[i];
        if (e.hp<=0) {
          kills++; ink+=bounty; rage=Math.min(100,rage+10);
          fx?.burst(e.el,{count:12,stars:true,ringRadius:36});
          fx?.popup(e.el,'+'+bounty+' 墨','chip');
        } else if (e.d>=path.length-1) {
          hp=Math.max(0,hp-1);
          root.querySelector('.bg-head strong').textContent=`第 ${wave}/4 波 · 学院 ${hp} ♥`;
        } else continue;
        e.el.remove(); enemies.splice(i,1); dirty=true;
      }
      if (!hp || (!remaining && !enemies.length)) {
        next(null);
        if (!hp || wave===4) {
          stage='end'; won=hp>0; settle(won,35);
        } else {
          wave++; ink+=25; stage='build'; message='本波守住了！获得 25 灵墨，准备下一波。';
        }
        return draw();
      }
      if (dirty) updateHud();
    }
    function frame(now) {
      const dt=Math.max(0,Math.min(.08,(now-last)/1000));
      last=now; step(dt*speed);
      if (stage==='running'&&!paused&&!q) next(frame);
    }
    function resume() {
      next(null);
      if (stage==='running' && !paused && !q) { last=performance.now(); next(frame); }
    }
    draw();
    return key => {
      const t=towers.get(selected);
      if (key.startsWith('tile')) selected=+key.slice(4);
      else if (key.startsWith('build')) {
        const type=+key.slice(-1), spent=costs[type];
        if (t || ink<spent) return;
        ink-=spent; towers.set(selected,{type,pos:xy(selected),spent,level:1,cool:0});
        message=types[type]+'已建成。'; sound('card_flip');
      } else if (key==='up' && t && t.level<3 && ink>=30) {
        ink-=30; t.spent+=30; t.level++; message='升级完成';
      } else if (key==='sell' && t) {
        ink+=Math.floor(t.spent*.7); towers.delete(selected); message='已收回七成灵墨';
      } else if (key==='play') {
        if (stage==='build') {
          stage='running'; remaining=5+wave; time=spawn=0; paused=false; message='随时可答题充能，答题期间自动暂停。';
        } else paused=!paused;
      } else if (key==='speed') speed=3-speed;
      else if (key==='charge') q=deal(pool,asked++);
      else if (key==='cancel') q=null;
      else if (key.startsWith('answer')) {
        const ok=q.cards[+key.slice(-1)]===q.target;
        if (ok) { cover(q.target); ink+=40; over=5; rage=Math.min(100,rage+20); }
        message=ok?'答对了 · +40 灵墨，超频 5 秒':'正确答案 · '+esc(q.target.meaning);
        sound(ok?'combo':'quiz_miss'); q=null;
      } else if (key==='ult' && rage>=100 && enemies.length) {
        rage=0; message='✦ 主将奥义 · 清除场上全部敌人';
        const board=root.querySelector('.bg-board');
        fx?.cutIn('学园防线 · 全屏奥义清场！');
        fx?.burst(board,{count:42,stars:true,colors:['#97eeff','#ffe58d','#fff'],speed:330,ringRadius:board.clientWidth*.64});
        for (const e of enemies) e.hp=0;
        sound('combo'); say('cheer','星落！守住学院。'); step(0);
        rage=0;
      }
      draw(); resume();
    };
  }
  register('balatro','🃏 小丑牌背考',balatro);
  register('cardduel','🎴 桌游卡斗',cardduel);
  register('towerdef','🏰 桌游塔防',towerdef);
})();
"""
