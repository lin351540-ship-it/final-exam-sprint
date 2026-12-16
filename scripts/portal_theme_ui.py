"""v7.2 Full-Page Immersive Atmosphere (Cohesive Glass Shell, Scenery-Tinted Wordmark, Multi-Stage Cinematic Transitions & Dinggao Spring Micro-Interactions).

v7.2 adds styleVariant torn-paper banner guardrails: overflow-locked `.ed-torn-banner` at 390px, >=88% --paper
fade backing for masthead readability, and per-variant (glass/editorial/cyber/ink/retro/minimal) light+dark wordmark,
fade, panel and pet-stage coordination so the hero banner stays readable and pet/skin-synced under every layout variant.
"""

CSS = r"""
/* ===== v6.1 Full-Page Discipline Visual Universe + Dinggao Spring Physics (Zero AI-Slop) ===== */
:root{
  --spring-ease:cubic-bezier(.22,1,.36,1);
  --spring-ease:linear(0,0.009,0.035 2.1%,0.141,0.281 6.7%,0.723 12.9%,0.938 16.7%,1.017,1.077,1.121,1.149 24.3%,1.159,1.163,1.161,1.154 29.9%,1.129 32.8%,1.051 39.6%,1.017 43.1%,0.991,0.977 51%,0.974 53.8%,0.975 57.1%,0.997 69.8%,1.003 76.9%,1.004 83.8%,1);
  --theme-glow:rgba(29,78,216,.11);
  --theme-glow-2:rgba(179,38,30,.07);
  --theme-beam:rgba(255,250,240,.62);
  --theme-arc:rgba(164,132,84,.58);
  --theme-frame-bg:#EFEAE1;
  --theme-wordmark-a:#1E3A8A;
  --theme-wordmark-b:#9A5B2C;
  /* Dynamically derived from discipline --paper / --surface so topbar, sidebar & cards share ONE color temperature */
  --theme-veil:color-mix(in srgb,var(--paper) 64%,transparent);
  --theme-surface-glass:rgba(255,255,255,.72);
  --theme-sidebar-glass:color-mix(in srgb,var(--paper) 62%,transparent);
  --theme-topbar-glass:color-mix(in srgb,var(--paper) 66%,transparent);
  --theme-card-border:rgba(255,255,255,.56);
  --theme-pill-border:color-mix(in srgb,var(--ink) 16%,transparent);
  --theme-inner-rim:rgba(255,255,255,.95);
  --theme-red-surface:color-mix(in srgb,var(--red) 7%,var(--surface));
  --theme-red-border:color-mix(in srgb,var(--red) 28%,transparent);
}
:root[data-theme=dark]{
  --theme-glow:rgba(96,165,250,.22);
  --theme-glow-2:rgba(139,133,255,.16);
  --theme-beam:rgba(186,214,255,.22);
  --theme-arc:rgba(218,186,126,.48);
  --theme-frame-bg:#0d1326;
  --theme-veil:color-mix(in srgb,var(--paper) 62%,transparent);
  --theme-surface-glass:rgba(18,22,42,.68);
  --theme-sidebar-glass:rgba(12,15,28,.72);
  --theme-topbar-glass:rgba(12,15,28,.76);
  --theme-card-border:rgba(140,180,220,.18);
  --theme-pill-border:rgba(255,255,255,.20);
  --theme-inner-rim:rgba(180,210,255,.15);
  --theme-red-surface:rgba(135,28,28,.24);
  --theme-red-border:rgba(248,113,113,.34);
}

/* 8 Distinct Discipline Atmospheres (Distinct Paper Temperature + Cohesive Sidebar/Topbar Tint) */
:root[data-discipline=earth]{
  --paper:#FAF6EF;--glass-side:#F4EDE2;--sub:#F1E9DC;--accent:#1D4ED8;--accent-fill:#1D4ED8;--wash:#EBF1FE;--ring-wait:#93C5FD;
  --theme-glow:rgba(180,104,46,.14);--theme-glow-2:rgba(29,78,216,.11);--theme-arc:rgba(176,122,72,.64);--theme-frame-bg:#EDE5D7;
  --theme-wordmark-a:#264785;--theme-wordmark-b:#9C5A2B;
}
:root[data-theme=dark][data-discipline=earth]{
  --paper:#0C0F14;--glass-side:#11151D;--sub:#161B25;--accent:#93C5FD;--accent-fill:#2B54B8;--wash:#18243A;
  --theme-glow:rgba(194,109,62,.18);--theme-glow-2:rgba(122,169,255,.15);--theme-wordmark-a:#93C5FD;--theme-wordmark-b:#E6B07E;
}

:root[data-discipline=humanities]{
  --paper:#FBF4EE;--glass-side:#F5E9E0;--sub:#F2E4D9;--accent:#8B2635;--accent-fill:#8B2635;--wash:#FBECEF;--ring-wait:#DCA4AE;
  --theme-glow:rgba(166,46,64,.14);--theme-glow-2:rgba(164,126,78,.11);--theme-arc:rgba(153,58,68,.58);--theme-frame-bg:#EFE2D6;
  --theme-wordmark-a:#8B2635;--theme-wordmark-b:#6D4C3D;
}
:root[data-theme=dark][data-discipline=humanities]{
  --paper:#100C0F;--glass-side:#161014;--sub:#1C141A;--accent:#FDA4AF;--accent-fill:#942C3D;--wash:#2A181D;
  --theme-glow:rgba(210,78,96,.19);--theme-glow-2:rgba(180,150,110,.13);--theme-wordmark-a:#FDA4AF;--theme-wordmark-b:#E5C6A8;
}

:root[data-discipline=language]{
  --paper:#F5F6FA;--glass-side:#EBEEF5;--sub:#E6EAF2;--accent:#2B4C7E;--accent-fill:#2B4C7E;--wash:#EAF0F9;--ring-wait:#9DB4D6;
  --theme-glow:rgba(43,76,126,.14);--theme-glow-2:rgba(168,134,68,.11);--theme-arc:rgba(168,136,76,.64);--theme-frame-bg:#E6E8EF;
  --theme-wordmark-a:#244372;--theme-wordmark-b:#8A6D3B;
}
:root[data-theme=dark][data-discipline=language]{
  --paper:#0B0E16;--glass-side:#101521;--sub:#151C2B;--accent:#93C5FD;--accent-fill:#335891;--wash:#18243A;
  --theme-glow:rgba(110,152,219,.18);--theme-glow-2:rgba(198,162,92,.14);--theme-wordmark-a:#A5C7F9;--theme-wordmark-b:#DFC28C;
}

:root[data-discipline=stem]{
  --paper:#F2F6FC;--glass-side:#E6EEF8;--sub:#E2ECF7;--accent:#1E40AF;--accent-fill:#1E40AF;--wash:#E8EEFD;--ring-wait:#8BA5F0;
  --theme-glow:rgba(30,64,175,.14);--theme-glow-2:rgba(14,165,233,.13);--theme-arc:rgba(72,112,208,.58);--theme-frame-bg:#E1EAF6;
  --theme-wordmark-a:#1E3A8A;--theme-wordmark-b:#0E7490;
}
:root[data-theme=dark][data-discipline=stem]{
  --paper:#090D16;--glass-side:#0E1422;--sub:#131B2D;--accent:#93C5FD;--accent-fill:#254BB8;--wash:#152242;
  --theme-glow:rgba(79,134,255,.19);--theme-glow-2:rgba(56,189,248,.16);--theme-wordmark-a:#93C5FD;--theme-wordmark-b:#7DD3FC;
}

:root[data-discipline=bio]{
  --paper:#F3F8F4;--glass-side:#E8F1EA;--sub:#E3EEE5;--accent:#2D6A4F;--accent-fill:#2D6A4F;--wash:#E8F4EE;--ring-wait:#8BBCA4;
  --theme-glow:rgba(45,106,79,.15);--theme-glow-2:rgba(180,146,52,.11);--theme-arc:rgba(118,144,84,.62);--theme-frame-bg:#E2ECE4;
  --theme-wordmark-a:#1F563E;--theme-wordmark-b:#8A7328;
}
:root[data-theme=dark][data-discipline=bio]{
  --paper:#09100D;--glass-side:#0E1813;--sub:#13201A;--accent:#86EFAC;--accent-fill:#2B6B4F;--wash:#142A21;
  --theme-glow:rgba(76,184,136,.19);--theme-glow-2:rgba(212,174,80,.13);--theme-wordmark-a:#86EFAC;--theme-wordmark-b:#E5CE7B;
}

:root[data-discipline=law_econ]{
  --paper:#F5F5F8;--glass-side:#EBEBF0;--sub:#E6E6EC;--accent:#334155;--accent-fill:#1E293B;--wash:#EAEFF5;--ring-wait:#94A3B8;
  --theme-glow:rgba(51,65,85,.13);--theme-glow-2:rgba(161,116,66,.12);--theme-arc:rgba(168,125,74,.64);--theme-frame-bg:#E7E6EB;
  --theme-wordmark-a:#1E293B;--theme-wordmark-b:#8C6338;
}
:root[data-theme=dark][data-discipline=law_econ]{
  --paper:#0B0C11;--glass-side:#11131B;--sub:#161923;--accent:#CBD5E1;--accent-fill:#344866;--wash:#1A2230;
  --theme-glow:rgba(148,163,184,.18);--theme-glow-2:rgba(196,149,92,.14);--theme-wordmark-a:#CBD5E1;--theme-wordmark-b:#DFB98A;
}

:root[data-discipline=cs_arch]{
  --paper:#F2F6FA;--glass-side:#E7EEF5;--sub:#E2EBF3;--accent:#0369A1;--accent-fill:#0369A1;--wash:#E6F4FC;--ring-wait:#7CC4EB;
  --theme-glow:rgba(3,105,161,.15);--theme-glow-2:rgba(56,189,248,.12);--theme-arc:rgba(56,146,198,.58);--theme-frame-bg:#E2EAF2;
  --theme-wordmark-a:#075985;--theme-wordmark-b:#334155;
}
:root[data-theme=dark][data-discipline=cs_arch]{
  --paper:#090D14;--glass-side:#0E141F;--sub:#131B29;--accent:#7DD3FC;--accent-fill:#09679B;--wash:#122638;
  --theme-glow:rgba(56,189,248,.19);--theme-glow-2:rgba(129,140,248,.13);--theme-wordmark-a:#7DD3FC;--theme-wordmark-b:#94A3B8;
}

:root[data-discipline=editorial]{
  --paper:#FAF6F0;--glass-side:#F2ECE3;--sub:#EEE6DB;--accent:#6B4E3D;--accent-fill:#2E2825;--wash:#F4ECE6;--ring-wait:#C7A995;
  --theme-glow:rgba(107,78,61,.14);--theme-glow-2:rgba(182,148,88,.12);--theme-arc:rgba(176,146,96,.66);--theme-frame-bg:#EAE2D6;
  --theme-wordmark-a:#4A3528;--theme-wordmark-b:#9A7B48;
}
:root[data-theme=dark][data-discipline=editorial]{
  --paper:#0C0B0D;--glass-side:#131114;--sub:#19171B;--accent:#FDE68A;--accent-fill:#5E4638;--wash:#241D19;
  --theme-glow:rgba(204,166,128,.17);--theme-glow-2:rgba(164,132,84,.14);--theme-wordmark-a:#FDE68A;--theme-wordmark-b:#D8B899;
}

/* ===== 1. Seamless Full-Page Constant Depth Backdrop (Zero 3-Zone Hard Cuts) ===== */
body{background-color:var(--paper);isolation:isolate}
#qimo-ambient-backdrop{
  position:fixed;inset:0;z-index:-1;pointer-events:none;overflow:hidden;
  background:var(--paper);
}
#qimo-ambient-backdrop .amb-photo{
  position:absolute;inset:-48px;background-size:cover;background-position:center 38%;
  filter:blur(26px) saturate(1.32) contrast(1.06);
  opacity:.58;transform:scale(1.06);
  transition:opacity .65s ease;
}
:root[data-theme=dark] #qimo-ambient-backdrop .amb-photo{
  opacity:.52;filter:blur(28px) saturate(1.30) brightness(.64);
}
#qimo-ambient-backdrop .amb-veil{
  position:absolute;inset:0;
  background:
    radial-gradient(ellipse 72% 52% at 14% 8%,var(--theme-glow),transparent 64%),
    radial-gradient(ellipse 68% 54% at 86% 14%,var(--theme-glow-2),transparent 64%),
    radial-gradient(ellipse 90% 70% at 50% 100%,color-mix(in srgb,var(--accent) 8%,transparent),transparent 70%),
    linear-gradient(180deg,var(--theme-veil) 0%,color-mix(in srgb,var(--paper) 74%,transparent) 52%,color-mix(in srgb,var(--paper) 88%,transparent) 100%);
}
#qimo-ambient-backdrop::after{
  content:'';position:absolute;inset:0;pointer-events:none;
  background:radial-gradient(110% 95% at 50% 42%,transparent 58%,rgba(15,23,42,.08) 100%);
}
:root[data-theme=dark] #qimo-ambient-backdrop::after{
  background:radial-gradient(110% 95% at 50% 42%,transparent 46%,rgba(3,5,12,.58) 100%);
}
#qimo-ambient-backdrop .amb-beams{
  position:absolute;inset:-20%;
  background:
    linear-gradient(118deg,transparent 24%,var(--theme-beam) 38%,transparent 52%),
    linear-gradient(124deg,transparent 58%,var(--theme-beam) 68%,transparent 80%);
  opacity:.38;mix-blend-mode:soft-light;
}
:root[data-theme=dark] #qimo-ambient-backdrop .amb-beams{mix-blend-mode:screen;opacity:.24}
@media (prefers-reduced-motion: no-preference){
  html:not([data-motion3d=off]) #qimo-ambient-backdrop .amb-beams{
    animation:amb-beam-breathe 14s ease-in-out infinite alternate;
  }
  @keyframes amb-beam-breathe{
    from{transform:translate3d(-1.5%,-1%,0) scale(1);opacity:.26}
    to{transform:translate3d(1.8%,1.2%,0) scale(1.04);opacity:.44}
  }
}
#qimo-ambient-canvas{position:absolute;inset:0;width:100%;height:100%;display:block;opacity:.82}

/* ===== 2. Unified Cohesive Glass Chrome (Topbar + Sidebar + All 10 Pages Match Discipline Tint) ===== */
#topbar{
  background:var(--theme-topbar-glass)!important;
  backdrop-filter:blur(22px) saturate(150%);-webkit-backdrop-filter:blur(22px) saturate(150%);
  border-bottom:1px solid color-mix(in srgb,var(--ink) 8%,transparent)!important;
  box-shadow:0 1px 0 var(--theme-inner-rim) inset;
}
#sidebar{
  background:var(--theme-sidebar-glass)!important;
  backdrop-filter:blur(20px) saturate(145%);-webkit-backdrop-filter:blur(20px) saturate(145%);
  border-inline-end:1px solid color-mix(in srgb,var(--ink) 8%,transparent)!important;
  padding-bottom:36px;
}
#work{background:transparent!important}

/* Restrained Dark-Mode Primary Buttons (No Garish Electric Blue Glare) */
:root[data-theme=dark] #save-html.primary,
:root[data-theme=dark] #ai-open.primary{
  background:var(--accent-fill);
  border:1px solid rgba(255,255,255,.16);
  box-shadow:0 1px 0 rgba(255,255,255,.18) inset,0 8px 20px -10px rgba(0,0,0,.65);
}

/* Unified Classic Liquid Glass Surface Language Across Every Page */
#content .panel,
#content .module-entry,
#content .reading article,
#content .topic-chapter,
#content .quiz-card,
#content .flashcard,
#content .guide-card,
#content .crash-hero-card,
#content .crash-skeleton-item,
#content .crash-pitfalls-card,
#content .crash-quickcheck-card,
#content .classification-card,
#content .callout{
  background:var(--theme-surface-glass);
  backdrop-filter:blur(18px) saturate(158%);-webkit-backdrop-filter:blur(18px) saturate(158%);
  border:1px solid var(--theme-card-border);
  border-radius:18px;
  box-shadow:inset 0 1px 0 var(--theme-inner-rim),0 10px 28px -12px rgba(15,23,42,.10),0 2px 8px rgba(15,23,42,.04);
}
:root[data-theme=dark] #content .panel,
:root[data-theme=dark] #content .module-entry,
:root[data-theme=dark] #content .reading article,
:root[data-theme=dark] #content .topic-chapter,
:root[data-theme=dark] #content .quiz-card,
:root[data-theme=dark] #content .flashcard,
:root[data-theme=dark] #content .guide-card,
:root[data-theme=dark] #content .crash-hero-card,
:root[data-theme=dark] #content .crash-skeleton-item,
:root[data-theme=dark] #content .crash-pitfalls-card,
:root[data-theme=dark] #content .crash-quickcheck-card,
:root[data-theme=dark] #content .classification-card,
:root[data-theme=dark] #content .callout{
  box-shadow:inset 0 1px 0 var(--theme-inner-rim),0 14px 36px -12px rgba(0,0,0,.52),0 4px 12px rgba(0,0,0,.26);
}
#content .reading article{padding:18px 22px;margin-block:12px}

/* Fix Rounded Callout Left-Border Hook Artifact: Use Internal ::before Straight Bar */
#content .callout{
  position:relative;border-inline-start:1px solid var(--theme-card-border)!important;
  padding:13px 18px 13px 20px;border-radius:14px!important;
}
#content .callout::before{
  content:'';position:absolute;inset-block:12px;inset-inline-start:7px;width:3px;border-radius:999px;
  background:var(--accent);
}
#content .callout.chapter-key{
  background:var(--theme-red-surface)!important;border-color:var(--theme-red-border)!important;
}
#content .callout.chapter-key::before{background:var(--red)}
#content .callout.intuition{background:var(--theme-surface-glass)!important}
#content .callout.warn{background:color-mix(in srgb,var(--handout-warn) 82%,transparent)!important}
#content .callout.warn::before{background:var(--handout-warn-line)}

/* Tone down secondary filter toggle so it never overpowers active study tab */
#content .filter button[aria-pressed=true]:not(.primary),
#content .row button[aria-pressed=true]:not(.primary):not(.ed-theme-pill):not(.quote-mood-btn){
  background:var(--wash);color:var(--ink);border-color:color-mix(in srgb,var(--accent) 36%,var(--theme-card-border));
}

/* Dinggao Physical Spring Micro-Interactions */
@media (prefers-reduced-motion: no-preference){
  html:not([data-motion3d=off]) #content .module-entry,
  html:not([data-motion3d=off]) .ed-dock-item,
  html:not([data-motion3d=off]) .ed-theme-pill,
  html:not([data-motion3d=off]) .quote-pill-btn{
    transition:transform .42s var(--spring-ease),border-color .18s ease,box-shadow .24s ease;
  }
  html:not([data-motion3d=off]) #content .module-entry:hover,
  html:not([data-motion3d=off]) .ed-dock-item:hover{
    transform:translateY(-3px);
    border-color:color-mix(in srgb,var(--accent) 44%,var(--theme-card-border));
    box-shadow:0 1px 0 var(--theme-inner-rim) inset,0 16px 32px -18px color-mix(in srgb,var(--accent) 26%,rgba(15,23,42,.24));
  }
  html:not([data-motion3d=off]) #content .module-entry:active,
  html:not([data-motion3d=off]) .ed-dock-item:active,
  html:not([data-motion3d=off]) button.primary:active{transform:scale(.982)}
}

/* ===== 3. Zero-Base Crash Course Cohesive Frosted Cards ===== */
.crash-overview{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px;align-items:start}
.crash-overview .topic-chapter{padding:18px 20px;display:grid;gap:10px;align-content:start}
.crash-overview .topic-title-btn{
  border:0!important;background:transparent!important;padding:0!important;min-height:0!important;
  text-align:start;font:700 1.06rem/1.38 var(--font-serif);color:var(--ink);box-shadow:none!important;
}
.crash-overview .topic-title-btn:hover{color:var(--accent)}
.crash-meta{font:600 .78rem/1.2 var(--font-sans);color:var(--muted);letter-spacing:.04em}
.crash-badge{
  padding:2px 9px;border-radius:999px;background:var(--wash);color:var(--accent);
  font:700 .74rem/1.2 var(--font-sans);border:1px solid color-mix(in srgb,var(--accent) 24%,transparent);
}
.crash-start{justify-self:start;min-height:36px;padding:6px 16px;border-radius:999px;font-size:.86rem}
.crash-hero-card{position:relative;padding:20px 24px 20px 26px;display:grid;gap:10px;margin-bottom:14px}
.crash-hero-card::before{content:'';position:absolute;inset-block:14px;inset-inline-start:8px;width:3.5px;border-radius:999px;background:var(--accent)}
.crash-hero-card h2{margin:0;font:700 1.16rem/1.48 var(--font-serif);color:var(--ink)}
.crash-skeleton-list{display:grid;gap:12px;margin:14px 0}
.crash-skeleton-item{padding:16px 20px;display:grid;gap:8px}
.crash-skeleton-item h3{margin:0;display:flex;align-items:baseline;gap:10px;font:700 1.04rem/1.38 var(--font-serif);color:var(--ink)}
.crash-index{font:700 .82rem/1 var(--font-sans);font-variant-numeric:tabular-nums;color:var(--accent);letter-spacing:.08em;flex:none}
.crash-keyword{
  padding:2px 9px;border-radius:999px;font-size:.76rem;font-weight:600;
  background:var(--theme-red-surface);color:var(--red);border:1px solid var(--theme-red-border);
}
.crash-expand-detail{margin-top:4px;border-top:1px dashed var(--line);padding-top:8px}
.crash-expand-detail summary{cursor:pointer;font:600 .84rem/1.3 var(--font-sans);color:var(--link);list-style:none;display:inline-flex;align-items:center;gap:6px;padding:3px 0}
.crash-expand-detail summary::-webkit-details-marker{display:none}
.crash-expand-detail summary::before{content:'▸';transition:transform .2s ease}
.crash-expand-detail[open] summary::before{transform:rotate(90deg)}
.crash-pitfalls-card,.crash-quickcheck-card{position:relative;padding:18px 22px 18px 24px;margin-top:14px;display:grid;gap:10px}
.crash-pitfalls-card::before{content:'';position:absolute;inset-block:14px;inset-inline-start:8px;width:3.5px;border-radius:999px;background:var(--red)}
.crash-pitfalls-card h3,.crash-quickcheck-card h3{margin:0;font:700 1.04rem/1.35 var(--font-serif)}
.crash-pitfalls-card ul{margin:0;padding-inline-start:1.25em;display:grid;gap:6px}
.crash-pitfalls-card li{color:var(--ink);font-size:.93rem;line-height:1.6}
.crash-actions{margin-top:14px}

/* ===== 4. Torn-Paper Seamless Liquid-Glass Hero + Editorial Display Typography + Mega Clock ===== */
#content .hero.study-entry.editorial-hero{
  position:relative;
  display:grid;
  grid-template-columns:minmax(0,1.12fr) minmax(320px,1.02fr);
  align-items:stretch;
  gap:16px 24px;
  padding:20px 26px 20px;
  margin-inline:0;
  margin-top:6px;
  border-radius:26px;
  border:1px solid var(--theme-card-border);
  background:linear-gradient(145deg,color-mix(in srgb,var(--theme-surface-glass) 97%,#ffffff),color-mix(in srgb,var(--theme-surface-glass) 90%,#f4f7fc));
  backdrop-filter:blur(28px) saturate(180%);-webkit-backdrop-filter:blur(28px) saturate(180%);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.92),0 26px 60px -24px rgba(15,23,42,.20),0 4px 16px rgba(15,23,42,.05);
  overflow:hidden;
}
:root[data-theme=dark] #content .hero.study-entry.editorial-hero{
  background:linear-gradient(145deg,rgba(16,23,44,.86),rgba(11,16,32,.80));
  border-color:rgba(148,197,255,.22);
  box-shadow:inset 0 1px 0 rgba(190,224,255,.20),0 30px 68px -22px rgba(0,0,0,.82),0 4px 18px rgba(0,0,0,.44);
}

/* Full-Bleed Torn-Paper Seamless Integration Banner (Inspired by Editorial Torn-Paper Peek) */
.ed-torn-banner{
  grid-column:1/-1;
  position:relative;
  margin:-20px -26px 2px;
  min-height:clamp(216px,21vw,268px);
  display:flex;
  align-items:center;
  padding:24px 32px 26px;
  overflow:hidden;
  isolation:isolate;
  background:#faf8f4;
}
:root[data-theme=dark] .ed-torn-banner{background:#0e1526}
.ed-torn-bg-layer{
  position:absolute;inset:0;z-index:0;overflow:hidden;pointer-events:none;
}
.ed-torn-img{
  position:absolute;inset:0;width:100%;height:100%;
  object-fit:cover;object-position:44% center;
  transform:scale(1.035) translate3d(var(--bg-tx,0px),var(--bg-ty,0px),0);
  transition:opacity .42s ease,transform .32s ease-out;
  will-change:transform,opacity;
}
.ed-torn-img.is-dark{opacity:0}
:root[data-theme=dark] .ed-torn-img.is-light{opacity:0}
:root[data-theme=dark] .ed-torn-img.is-dark{opacity:1}

/* Seamless Card Blend Mask: dissolves bottom edge into liquid glass + protects left typography contrast */
.ed-torn-fade{
  position:absolute;inset:0;z-index:1;pointer-events:none;
  background:
    linear-gradient(90deg,rgba(251,250,247,.90) 0%,rgba(251,250,247,.72) 28%,rgba(251,250,247,.16) 48%,transparent 62%),
    linear-gradient(180deg,transparent 56%,rgba(250,249,246,.68) 84%,rgba(252,251,249,.98) 100%);
}
:root[data-theme=dark] .ed-torn-fade{
  background:
    linear-gradient(90deg,rgba(14,21,38,.90) 0%,rgba(14,21,38,.72) 28%,rgba(14,21,38,.18) 48%,transparent 64%),
    linear-gradient(180deg,transparent 50%,rgba(14,21,38,.74) 84%,rgba(16,23,44,.98) 100%);
}

.ed-torn-pet-stage{
  position:absolute;right:5%;top:50%;transform:translateY(-50%);
  width:clamp(158px,18vw,224px);height:clamp(158px,18vw,224px);
  display:grid;place-items:center;pointer-events:none;z-index:2;
}
.ed-torn-pet-stage::before{
  content:'';position:absolute;inset:14px;border-radius:50%;
  background:radial-gradient(circle,var(--pet-aura-a,rgba(56,208,255,.32)) 0%,var(--pet-aura-b,rgba(139,133,255,.16)) 52%,transparent 74%);
  filter:blur(10px);
}
.ed-torn-pet-img{
  position:relative;z-index:1;width:100%;height:100%;object-fit:contain;display:block;
  filter:drop-shadow(0 16px 24px rgba(15,23,42,.26));
  transition:opacity .28s ease,transform .35s cubic-bezier(.22,1,.36,1);
}
@media(max-width:768px){
  .ed-torn-pet-stage{
    right:6px;top:auto;bottom:4px;transform:none;
    width:112px;height:112px;
  }
}

.ed-banner-masthead{
  position:relative;z-index:3;
  max-width:48%;
  display:flex;flex-direction:column;gap:5px;
}

.ed-top-rule{
  display:flex;align-items:center;gap:10px;min-inline-size:0;
  font:700 .67rem/1.2 var(--font-sans);letter-spacing:.14em;text-transform:uppercase;color:#525d70;
}
.ed-top-rule::before{
  content:'';width:2.5px;height:13px;border-radius:999px;flex:none;
  background:linear-gradient(180deg,#2563eb,#7c5cff);
}
:root[data-theme=dark] .ed-top-rule{color:#94a7c8}
:root[data-theme=dark] .ed-top-rule::before{background:linear-gradient(180deg,#56e0ff,#a78bfa)}
.ed-top-rule>span:first-child{white-space:nowrap;flex:none}
.ed-top-rule .ed-rule-line{flex:1;min-width:14px;max-width:56px;height:1px;background:linear-gradient(90deg,color-mix(in srgb,var(--line) 90%,#94a3b8),transparent)}
.ed-top-rule .ed-vol{font-variant-numeric:tabular-nums;color:var(--ink-2);white-space:nowrap;flex:none;letter-spacing:.10em}

/* Signature Editorial Gradient Display Wordmark (Fig 3: EARTH CHRONICLES style) */
.ed-cloud-wordmark{
  font:900 clamp(1.24rem,1.98vw,1.76rem)/1.08 var(--font-sans);
  letter-spacing:.10em;text-transform:uppercase;
  margin:2px 0 2px;
  display:inline-block;
  background-image:linear-gradient(108deg,#1f3b6e 0%,#4f4678 52%,#8d5b44 100%);
  -webkit-background-clip:text;background-clip:text;
  color:transparent;-webkit-text-fill-color:transparent;
  user-select:none;
}
:root[data-theme=dark] .ed-cloud-wordmark{
  background-image:linear-gradient(108deg,#67e8f9 0%,#a78bfa 54%,#fde68a 100%);
}
.ed-italic-sub{
  margin:2px 0 0;
  font:italic 500 clamp(.88rem,1.15vw,1.0rem)/1.35 Georgia,'Times New Roman',var(--font-serif);
  letter-spacing:.03em;color:var(--ink-2);opacity:.92;
}
:root[data-theme=dark] .ed-italic-sub{color:#c7d6f2}

#content .editorial-hero .ed-banner-masthead h1{
  font:700 clamp(1.86rem,2.75vw,2.42rem)/1.12 var(--font-serif);
  letter-spacing:.01em;margin:2px 0 2px;color:#0f172a;
}
:root[data-theme=dark] #content .editorial-hero .ed-banner-masthead h1{color:#f8fafc;text-shadow:0 2px 18px rgba(15,23,42,.55)}

#content .editorial-hero .hero-intro{display:flex;flex-direction:column;gap:10px;min-inline-size:0;z-index:2}
#content .editorial-hero .head{margin:0;padding:0;border:0}
#content .editorial-hero .head .muted{font-size:.91rem;margin:0;line-height:1.58;color:var(--ink-2)}
#content .editorial-hero .entry-paths{padding:8px 0 0;margin:0}
#content .editorial-hero .entry-paths legend{margin:0 0 6px;font-size:.9rem}
#content .editorial-hero .entry-steps{margin:6px 0 0;font-size:.83rem;line-height:1.5;gap:2px}
#content .editorial-hero .hero-eyebrow{display:none}

/* Editorial Section Kicker + Gradient Display Badge (Expanded site-wide!) */
.ed-sec-kicker{
  display:flex;align-items:center;gap:10px;margin:0 0 8px;min-inline-size:0;
}
.ed-sec-kicker::before{
  content:'';width:3px;height:14px;border-radius:999px;flex:none;
  background:linear-gradient(180deg,#2563eb,#7c5cff);
}
:root[data-theme=dark] .ed-sec-kicker::before{background:linear-gradient(180deg,#56e0ff,#a78bfa)}
.ed-sec-kicker-en{
  flex:none;white-space:nowrap;word-break:keep-all;
  font:900 clamp(1.02rem,1.48vw,1.34rem)/1.08 var(--font-sans);
  letter-spacing:.12em;text-transform:uppercase;
  background-image:linear-gradient(108deg,#1f3b6e 0%,#4f4678 52%,#8d5b44 100%);
  -webkit-background-clip:text;background-clip:text;
  color:transparent;-webkit-text-fill-color:transparent;
}
:root[data-theme=dark] .ed-sec-kicker-en{
  background-image:linear-gradient(108deg,#67e8f9 0%,#a78bfa 55%,#fde68a 100%);
}
.ed-sec-kicker-italic{
  font:italic 500 .84rem/1.2 Georgia,'Times New Roman',var(--font-serif);
  color:var(--muted);letter-spacing:.02em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-inline-size:0;
}
.ed-sec-kicker-line{
  flex:1;min-width:12px;height:1px;
  background:linear-gradient(90deg,color-mix(in srgb,var(--accent) 32%,var(--line)),transparent);
}
.editorial-hero .ed-sec-kicker{gap:8px;margin-bottom:6px}
.editorial-hero .ed-sec-kicker-en{font-size:.86rem;letter-spacing:.11em}
.editorial-hero .ed-sec-kicker-italic{font-size:.78rem}

/* Site-Wide Liquid-Glass Gradient Polish for All Subpages (study/cram/cards/quiz/essays/tarot/map/memory/save/export/guide) */
#content:not([data-screen=overview]) .head,
#content:not([data-screen=overview]) > header,
#content[data-screen=guide] .guide-head{
  position:relative;
  padding:20px 24px 18px;
  border-radius:22px;
  border:1px solid rgba(59,130,246,.16);
  background:linear-gradient(135deg,rgba(255,255,255,.92) 0%,rgba(243,247,255,.82) 56%,rgba(247,242,255,.86) 100%);
  backdrop-filter:blur(22px) saturate(165%);-webkit-backdrop-filter:blur(22px) saturate(165%);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.98),0 18px 40px -24px rgba(30,58,138,.20);
  margin-bottom:16px;
}
:root[data-theme=dark] #content:not([data-screen=overview]) .head,
:root[data-theme=dark] #content:not([data-screen=overview]) > header,
:root[data-theme=dark] #content[data-screen=guide] .guide-head{
  border-color:rgba(125,211,252,.20);
  background:linear-gradient(135deg,rgba(20,30,58,.82) 0%,rgba(14,21,42,.78) 58%,rgba(28,22,58,.80) 100%);
  box-shadow:inset 0 1px 0 rgba(186,230,253,.18),0 22px 48px -22px rgba(0,0,0,.76);
}
#content:not([data-screen=overview]) h1{
  background-image:linear-gradient(106deg,#0f172a 0%,#1e3a8a 58%,#4c1d95 100%);
  -webkit-background-clip:text;background-clip:text;
  color:transparent;-webkit-text-fill-color:transparent;
}
:root[data-theme=dark] #content:not([data-screen=overview]) h1{
  background-image:linear-gradient(106deg,#f8fafc 0%,#bae6fd 56%,#ddd6fe 100%);
}
#content:not([data-screen=overview]) .panel,
#content:not([data-screen=overview]) .card,
#content:not([data-screen=overview]) .guide-card,
#content:not([data-screen=overview]) .module-entry{
  background:linear-gradient(145deg,color-mix(in srgb,var(--surface) 95%,#ffffff),color-mix(in srgb,var(--surface) 88%,#f1f5ff));
  border-color:color-mix(in srgb,var(--accent) 16%,var(--line));
  box-shadow:inset 0 1px 0 rgba(255,255,255,.92),0 14px 32px -22px rgba(15,23,42,.18);
}
:root[data-theme=dark] #content:not([data-screen=overview]) .panel,
:root[data-theme=dark] #content:not([data-screen=overview]) .card,
:root[data-theme=dark] #content:not([data-screen=overview]) .guide-card,
:root[data-theme=dark] #content:not([data-screen=overview]) .module-entry{
  background:linear-gradient(145deg,rgba(20,28,50,.84),rgba(13,19,36,.78));
  border-color:rgba(148,197,255,.18);
  box-shadow:inset 0 1px 0 rgba(186,230,253,.14),0 18px 40px -22px rgba(0,0,0,.74);
}
#content .progress i,
#content .meter-fill,
#content .bar > i{
  background:linear-gradient(90deg,#2563eb 0%,#4f46e5 52%,#7c3aed 100%)!important;
}
:root[data-theme=dark] #content .progress i,
:root[data-theme=dark] #content .meter-fill,
:root[data-theme=dark] #content .bar > i{
  background:linear-gradient(90deg,#38bdf8 0%,#6366f1 52%,#c084fc 100%)!important;
}

/* Full-Width Horizontal Liquid-Glass Mega Countdown / Study Clock Strip (Zero Vertical Digit Wrapping!) */
.ed-mega-clock-card{
  grid-column:1/-1;
  position:relative;
  padding:16px 22px;
  border-radius:20px;
  border:1px solid rgba(59,130,246,.22);
  background:linear-gradient(125deg,rgba(255,255,255,.90) 0%,rgba(239,246,255,.78) 50%,rgba(245,240,255,.84) 100%);
  backdrop-filter:blur(24px) saturate(180%);-webkit-backdrop-filter:blur(24px) saturate(180%);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.98),0 18px 38px -18px rgba(37,99,235,.22),0 2px 10px rgba(15,23,42,.05);
  display:grid;
  grid-template-columns:minmax(180px,.82fr) minmax(0,2.2fr) auto;
  align-items:center;
  gap:14px 22px;
  overflow:hidden;
}
.ed-mega-clock-card::before{
  content:'';position:absolute;inset:0;pointer-events:none;border-radius:inherit;
  background:radial-gradient(360px circle at 88% 12%,rgba(124,92,255,.15),transparent 65%),
             radial-gradient(280px circle at 10% 90%,rgba(66,212,255,.15),transparent 65%);
}
:root[data-theme=dark] .ed-mega-clock-card{
  border-color:rgba(125,211,252,.26);
  background:linear-gradient(125deg,rgba(20,30,58,.86) 0%,rgba(15,22,44,.80) 52%,rgba(30,23,64,.82) 100%);
  box-shadow:inset 0 1px 0 rgba(186,230,253,.24),0 22px 46px -18px rgba(0,0,0,.78);
}
.ed-mega-clock-head{
  position:relative;z-index:1;
  display:flex;flex-direction:column;align-items:flex-start;gap:4px;
}
.ed-mega-clock-title{display:flex;flex-direction:column;gap:3px}
.ed-mega-clock-eyebrow{
  font:900 .86rem/1.15 var(--font-sans);letter-spacing:.18em;text-transform:uppercase;
  background-image:linear-gradient(108deg,#1f3b6e 0%,#5b4b8a 58%,#8d5b44 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;
}
:root[data-theme=dark] .ed-mega-clock-eyebrow{
  background-image:linear-gradient(108deg,#67e8f9 0%,#a78bfa 60%,#fde68a 100%);
}
.ed-mega-clock-sub{
  font:italic 500 .84rem/1.25 Georgia,'Times New Roman',var(--font-serif);
  color:var(--muted);
}
.ed-mega-clock-foot{
  position:relative;z-index:1;
  display:flex;flex-direction:column;align-items:flex-end;gap:6px;
  font-size:.78rem;color:var(--ink-2);text-align:right;
}
.ed-clock-meta-line{font-size:.76rem;color:var(--muted);white-space:nowrap}
.ed-clock-config-btn{
  min-height:32px!important;padding:5px 15px!important;border-radius:999px!important;
  font:700 .78rem/1.2 var(--font-sans)!important;white-space:nowrap;
  border:1px solid rgba(59,130,246,.34)!important;
  background:linear-gradient(135deg,rgba(255,255,255,.92),rgba(238,244,255,.86))!important;
  color:#1d4ed8!important;
  cursor:pointer;transition:transform .16s ease,box-shadow .16s ease;
}
.ed-clock-config-btn:hover{transform:translateY(-1px);box-shadow:0 8px 18px -6px rgba(37,99,235,.38)}
:root[data-theme=dark] .ed-clock-config-btn{
  background:linear-gradient(135deg,rgba(30,45,82,.88),rgba(44,32,86,.82))!important;
  border-color:rgba(103,232,249,.36)!important;color:#67e8f9!important;
}

.ed-mega-clock-grid{
  position:relative;z-index:1;
  display:grid;
  grid-template-columns:repeat(var(--clock-cols,4),minmax(88px,1fr));
  gap:12px;
  width:100%;
}
.ed-clock-tile{
  display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;
  padding:12px 10px 10px;border-radius:16px;
  background:rgba(255,255,255,.82);
  border:1px solid rgba(255,255,255,.96);
  box-shadow:inset 0 1px 0 rgba(255,255,255,1),0 10px 24px -14px rgba(30,58,138,.24);
  min-width:0;
}
:root[data-theme=dark] .ed-clock-tile{
  background:rgba(10,16,34,.72);
  border-color:rgba(148,197,255,.22);
  box-shadow:inset 0 1px 0 rgba(186,230,253,.16),0 12px 26px -14px rgba(0,0,0,.72);
}
.ed-clock-num{
  display:block;
  white-space:nowrap;
  word-break:keep-all;
  font:900 clamp(2.65rem,3.6vw,3.65rem)/1.02 var(--font-sans);
  font-variant-numeric:tabular-nums;
  letter-spacing:-.02em;
  background-image:linear-gradient(132deg,#1d4ed8 0%,#4f46e5 50%,#7c3aed 100%);
  -webkit-background-clip:text;background-clip:text;
  color:transparent;-webkit-text-fill-color:transparent;
}
:root[data-theme=dark] .ed-clock-num{
  background-image:linear-gradient(132deg,#67e8f9 0%,#60a5fa 48%,#c084fc 100%);
}
.ed-clock-unit{
  white-space:nowrap;
  font:700 .72rem/1.15 var(--font-sans);letter-spacing:.12em;text-transform:uppercase;color:var(--muted);
}
.ed-clock-popover{
  grid-column:1/-1;
  position:relative;z-index:2;
  padding:12px 14px;border-radius:14px;
  background:rgba(255,255,255,.94);border:1px solid var(--line);
  display:grid;grid-template-columns:1fr 1fr auto;gap:10px;align-items:end;
}
:root[data-theme=dark] .ed-clock-popover{background:rgba(12,18,36,.94);border-color:rgba(148,197,255,.26)}
.ed-clock-popover[hidden]{display:none!important}
.ed-clock-popover label{display:grid;gap:3px;font-size:.75rem;color:var(--muted)}
.ed-clock-popover input{
  min-height:34px;padding:4px 10px;border-radius:9px;border:1px solid var(--line);
  background:var(--surface);color:var(--ink);font-size:.84rem;
}

/* Right Showcase Column: Mastery Card (Balanced next to Study Pathways) */
.ed-showcase-col{display:flex;flex-direction:column;justify-content:center;gap:14px;min-inline-size:0;z-index:3}

/* Hide redundant unscheduled tiny top strip on overview since Hero has the Mega Liquid-Glass Clock */
#content[data-screen=overview] > #exam-planner[data-scheduled=false]{display:none!important}
#content[data-screen=overview] > #exam-planner[data-scheduled=true]{display:none!important}

.ed-popout-glare{
  position:absolute;inset:0;z-index:2;pointer-events:none;border-radius:inherit;opacity:var(--glare-op,0);
  background:radial-gradient(300px circle at var(--gx,50%) var(--gy,30%),rgba(255,255,255,.32),rgba(66,212,255,.12) 45%,transparent 72%);
  mix-blend-mode:screen;transition:opacity .25s ease;
}
#content .editorial-hero .hero-progress{
  margin:0;padding:14px 16px;border-radius:18px;
  border:1px solid var(--theme-card-border);
  background:linear-gradient(135deg,color-mix(in srgb,var(--surface) 82%,transparent),color-mix(in srgb,var(--surface) 68%,transparent));
  backdrop-filter:blur(16px) saturate(150%);-webkit-backdrop-filter:blur(16px) saturate(150%);
  box-shadow:inset 0 1px 0 var(--theme-inner-rim),0 10px 24px -16px rgba(15,23,42,.18);
}
#content .editorial-hero .hero-progress strong{
  background-image:linear-gradient(110deg,#1d4ed8,#7c3aed);
  -webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;
}
:root[data-theme=dark] #content .editorial-hero .hero-progress strong{
  background-image:linear-gradient(110deg,#67e8f9,#a78bfa);
}

/* Hushfall-inspired Bottom Frosted Chapter Dock (Adaptive columns, zero trailing gap for 3-chapter courses) */
.ed-chapter-dock{
  grid-column:1/-1;display:grid;grid-template-columns:repeat(auto-fit,minmax(148px,1fr));gap:8px;
  padding-top:9px;border-top:1px solid var(--line);
}
.ed-dock-item{
  display:grid;gap:2px;text-align:start;padding:8px 11px;border-radius:12px;min-height:0;
  border:1px solid var(--theme-card-border);background:color-mix(in srgb,var(--surface) 62%,transparent);
  backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);
}
.ed-dock-idx{font:700 .67rem/1 var(--font-sans);letter-spacing:.10em;color:var(--muted);font-variant-numeric:tabular-nums}
.ed-dock-title{font:650 .82rem/1.3 var(--font-sans);color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

/* ===== 4B. v6.2 Luxury 3D Studio Art Icons (Adaptive Surface Glaze — Zero White-Patch in Dark/Cold Themes) ===== */
.ui-art-icon{
  width:24px;height:24px;padding:1.5px;border-radius:7px;object-fit:contain;flex:none;display:inline-block;vertical-align:middle;
  background:color-mix(in srgb,var(--surface) 74%,transparent);
  border:1px solid color-mix(in srgb,var(--line) 68%,transparent);
  box-shadow:0 2px 6px -3px rgba(15,23,42,.16),inset 0 1px 0 rgba(255,255,255,.65);
  transition:transform .28s var(--spring-ease,cubic-bezier(.22,1,.36,1)),box-shadow .24s ease;
}
:root[data-theme=dark] .ui-art-icon{
  background:rgba(255,255,255,.07);
  border-color:rgba(255,255,255,.12);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.09),0 3px 10px -3px rgba(0,0,0,.45);
  filter:brightness(.88) contrast(1.06) saturate(.94);
}
#sidebar .ui-art-icon{width:24px;height:24px;margin-right:9px;border-radius:7px}
/* Align sidebar disclosures cleanly: move chevron to far right so all left icons form a razor-straight vertical line */
#sidebar .study-nav>summary{
  list-style:none;display:flex;align-items:center;
}
#sidebar .study-nav>summary::-webkit-details-marker{display:none}
#sidebar .study-nav>summary::after{
  content:'▸';margin-inline-start:auto;font-size:.76rem;color:var(--muted);
  transition:transform .22s ease;
}
#sidebar .study-nav[open]>summary::after{transform:rotate(90deg)}

.primary-modules .module-entry .ui-art-icon{width:40px;height:40px;padding:3px;border-radius:12px;margin-bottom:2px}
.primary-modules .module-entry:hover .ui-art-icon{transform:translateY(-2px) scale(1.07)}
.heading-icon>.ui-art-icon{width:1.25em;height:1.25em;border-radius:9px}
#topbar .ui-art-icon{width:20px;height:20px;border-radius:6px}
#topbar #brand .ui-art-icon{width:24px;height:24px;border-radius:7px}
#topbar #timer-open .ui-art-icon{width:24px;height:24px;border-radius:50%;padding:1px}
#ai-open .ui-art-icon{width:24px;height:24px;border-radius:50%;padding:1px;background:rgba(255,255,255,.16);border-color:rgba(255,255,255,.26)}

/* Demote topbar auto-overwrite button to refined ghost pill so Hero primary CTA owns top visual hierarchy */
#save-html{
  display:inline-flex;align-items:center;gap:6px;
  background:color-mix(in srgb,var(--surface) 72%,transparent)!important;
  color:var(--ink-2)!important;
  border:1px solid var(--theme-card-border)!important;
  box-shadow:none!important;font-weight:600;
}
#save-html:hover{border-color:color-mix(in srgb,var(--accent) 45%,var(--line))!important;color:var(--ink)!important}
#save-html[data-autosave=active]{
  background:color-mix(in srgb,#157347 14%,var(--surface))!important;
  color:#146c43!important;border-color:color-mix(in srgb,#157347 42%,var(--line))!important;
}
:root[data-theme=dark] #save-html[data-autosave=active]{color:#7ff0bc!important;background:rgba(29,122,86,.22)!important}
#save-html[data-autosave=active]::before{
  content:'';width:7px;height:7px;border-radius:50%;background:#22c55e;box-shadow:0 0 0 3px rgba(34,197,94,.24);flex:none;
}
#save-html[data-autosave=pending]{border-color:var(--accent)!important;color:var(--accent)!important}

/* Dark mode subtle particle dimming so ambient dust never looks like noisy ash */
:root[data-theme=dark] #qimo-ambient-canvas{opacity:.42}

/* ===== 5. Restrained Daily Quote Compact Bar + Expandable Poster Studio ===== */
.quote-compact-bar{
  grid-column:1/-1;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px 16px;
  padding:10px 16px;border-radius:14px;
  background:var(--theme-surface-glass);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
  border:1px solid var(--theme-card-border);box-shadow:0 1px 0 var(--theme-inner-rim) inset;
}
.quote-compact-text{display:flex;align-items:baseline;gap:10px;min-inline-size:0;flex:1 1 280px}
.quote-compact-tag{font:700 .70rem/1 var(--font-sans);letter-spacing:.14em;color:var(--accent);white-space:nowrap;flex:none}
.quote-compact-zh{font:650 .92rem/1.45 var(--font-serif);color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.quote-compact-actions{display:flex;flex-wrap:wrap;gap:6px;flex:none}
.quote-pill-btn{
  min-height:29px;padding:4px 11px;border-radius:999px;font:600 .75rem/1.1 var(--font-sans);
  border:1px solid var(--theme-pill-border);background:color-mix(in srgb,var(--surface) 64%,transparent);color:var(--ink-2);
}
.quote-studio{
  grid-column:1/-1;display:grid;grid-template-columns:minmax(240px,.82fr) minmax(0,1.22fr);
  gap:22px 26px;align-items:stretch;padding:18px 20px;border-radius:20px;
  border:1px solid var(--theme-card-border);background:var(--theme-surface-glass);
  backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);
  box-shadow:0 1px 0 var(--theme-inner-rim) inset,0 16px 36px -26px rgba(15,23,42,.24);
}
.quote-poster-stage{
  position:relative;border-radius:16px;overflow:hidden;min-height:300px;aspect-ratio:4/4.6;max-height:390px;width:100%;
  background:#14221C;color:#F8FAFC;display:flex;flex-direction:column;justify-content:space-between;padding:18px 20px 20px;
  box-shadow:0 20px 40px -24px rgba(10,16,24,.65);border:1px solid rgba(255,255,255,.18);isolation:isolate;
}
.quote-poster-bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2;transition:opacity .4s ease}
.quote-poster-scrim{
  position:absolute;inset:0;z-index:-1;
  background:linear-gradient(180deg,rgba(8,14,16,.68) 0%,rgba(8,14,16,.22) 24%,rgba(8,14,16,.38) 44%,rgba(8,14,16,.76) 66%,rgba(8,14,16,.92) 100%);
}
.quote-poster-top{display:flex;justify-content:space-between;align-items:center;gap:8px;font:600 .66rem/1 var(--font-sans);letter-spacing:.22em;text-transform:uppercase;color:rgba(255,255,255,.94);text-shadow:0 1px 8px rgba(0,0,0,.6)}
.quote-poster-body{display:grid;gap:8px;margin-top:auto}
.quote-poster-zh{margin:0;font:700 clamp(1.24rem,2vw,1.62rem)/1.44 "Kaiti SC","STKaiti","KaiTi","Songti SC","Noto Serif CJK SC",serif;color:#FFFFFF;text-shadow:0 2px 18px rgba(0,0,0,.65)}
.quote-poster-en{margin:0;font:400 .82rem/1.55 Georgia,"Times New Roman",serif;font-style:italic;color:rgba(241,245,249,.92);text-shadow:0 1px 10px rgba(0,0,0,.55)}
.quote-poster-foot{display:flex;justify-content:space-between;align-items:center;gap:10px;padding-top:10px;border-top:1px solid rgba(255,255,255,.26);font:500 .74rem/1.2 var(--font-sans);color:rgba(241,245,249,.90)}
.quote-studio-side{display:flex;flex-direction:column;justify-content:space-between;gap:12px;min-inline-size:0}
.quote-eyebrow{display:flex;align-items:center;gap:10px;font:600 .72rem/1 var(--font-sans);letter-spacing:.18em;text-transform:uppercase;color:var(--muted)}
.quote-eyebrow::before{content:'';width:20px;height:1px;background:var(--theme-arc)}
.quote-studio-head h2{margin:6px 0 4px;font:700 1.22rem/1.3 var(--font-serif);color:var(--ink)}
.quote-studio-head p{margin:0;font-size:.85rem;color:var(--muted)}
.quote-moods{display:flex;flex-wrap:wrap;gap:6px}
.quote-mood-btn{min-height:29px;padding:4px 11px;border-radius:999px;font-size:.77rem;font-weight:600;border:1px solid var(--theme-pill-border);background:color-mix(in srgb,var(--surface) 60%,transparent);color:var(--ink-2)}
.quote-mood-btn[aria-pressed=true]{background:var(--accent-fill);border-color:transparent;color:#FFFFFF}
.quote-index-list{display:grid;border-top:1px solid var(--line)}
.quote-index-row{display:grid;grid-template-columns:2.4rem minmax(0,1fr) auto;align-items:center;gap:10px;padding:10px 2px;border-bottom:1px solid var(--line)}
.quote-idx-num{font:700 .8rem/1 var(--font-sans);font-variant-numeric:tabular-nums;color:var(--muted);letter-spacing:.06em}
.quote-idx-meta{display:grid;gap:2px;min-inline-size:0}
.quote-idx-meta strong{font-size:.88rem;color:var(--ink)}
.quote-idx-meta span{font-size:.77rem;color:var(--muted)}
.quote-idx-btn{min-height:32px;padding:5px 13px;border-radius:999px;font-size:.79rem;white-space:nowrap}
.quote-fav-bar{display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:.77rem;color:var(--muted)}
.quote-fav-chip{min-height:28px;padding:3px 10px;border-radius:999px;font-size:.75rem;border:1px solid var(--theme-pill-border);background:var(--sub);color:var(--ink-2);max-width:15rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}

/* ===== 6. Visual Illustrated Guide Cards (Neutral Hairline Frame, Uniform Bottom Action Row) ===== */
.guide-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:18px;align-items:stretch}
.guide-card{padding:18px 20px;display:flex;flex-direction:column;gap:11px}
.guide-card h2{margin:0;font:700 1.06rem/1.38 var(--font-serif);display:flex;align-items:flex-start;gap:8px}
.guide-card p{margin:0;font-size:.9rem;line-height:1.65;color:var(--ink-2)}
.guide-card>.row{margin-top:auto;padding-top:6px}
.guide-step-num{
  display:inline-grid;place-items:center;width:24px;height:24px;margin-top:2px;border-radius:999px;
  background:var(--wash);color:var(--accent);font:700 .76rem/1 var(--font-sans);font-variant-numeric:tabular-nums;flex:none;
}
.guide-shot-btn{
  padding:0!important;border:1px solid var(--theme-card-border)!important;border-radius:12px!important;overflow:hidden;
  background:var(--sub)!important;cursor:zoom-in;display:block;width:100%;min-height:0!important;box-shadow:none!important;
}
.guide-shot-btn:hover{border-color:color-mix(in srgb,var(--accent) 42%,var(--theme-card-border))!important}
.guide-shot-btn img{display:block;width:100%;height:auto;aspect-ratio:16/10;object-fit:cover;object-position:top center}
.guide-shot-cap{display:block;padding:6px 10px;font-size:.75rem;color:var(--muted);text-align:start;background:color-mix(in srgb,var(--surface) 86%,transparent);border-top:1px solid var(--theme-card-border)}

/* ===== 7. Étale Right Depth Gauge + Content-Right Floating Index (Never Overlaps Sidebar!) ===== */
#notice{
  top:calc(var(--bar) + 12px);right:18px;left:auto;bottom:auto;transform:none;
  background:color-mix(in srgb,var(--surface) 92%,transparent);
  color:var(--ink);border:1px solid var(--theme-card-border);
  backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
  box-shadow:0 12px 30px -14px rgba(15,23,42,.35);
}
:root[data-theme=dark] #notice{
  background:rgba(18,24,42,.94);color:#f5e6c4;border-color:rgba(226,194,126,.34);
  box-shadow:0 14px 34px -12px rgba(0,0,0,.72);
}
#qimo-depth-gauge{
  position:fixed;top:calc(var(--bar) + 32px);right:10px;bottom:118px;width:3px;z-index:42;
  border-radius:999px;background:color-mix(in srgb,var(--line) 65%,transparent);pointer-events:none;
}
#qimo-depth-gauge i{
  display:block;width:100%;height:var(--ci-pct,0%);border-radius:inherit;
  background:linear-gradient(180deg,var(--accent),color-mix(in srgb,var(--accent) 45%,transparent));
  transition:height .18s ease;
}
#qimo-cinema-index{
  position:fixed;bottom:18px;left:20px;right:auto;z-index:42;
  display:inline-flex;align-items:center;gap:9px;padding:6px 12px;border-radius:999px;
  background:color-mix(in srgb,var(--surface) 88%,transparent);
  backdrop-filter:blur(14px) saturate(140%);-webkit-backdrop-filter:blur(14px) saturate(140%);
  border:1px solid var(--theme-card-border);box-shadow:0 8px 24px -14px rgba(15,23,42,.24);
  font:600 .74rem/1 var(--font-sans);font-variant-numeric:tabular-nums;color:var(--ink);pointer-events:none;
}
:root[data-theme=dark] #qimo-cinema-index{
  background:rgba(24,30,44,.90);border-color:rgba(255,255,255,.18);color:#F1F5F9;
}
#qimo-cinema-index .ci-sep{opacity:.55}
#qimo-cinema-index .ci-bar{width:40px;height:3px;border-radius:999px;background:rgba(148,163,184,.34);overflow:hidden}
#qimo-cinema-index .ci-bar i{display:block;height:100%;width:var(--ci-pct,0%);background:var(--accent);transition:width .24s ease}

/* ===== 8. Étale Dive-In 3D View Transitions + Scroll-Driven Depth Reveal ===== */
::view-transition-old(qimo-stage),
::view-transition-new(qimo-stage){height:100%;object-fit:none;object-position:top center}
@media (prefers-reduced-motion: no-preference){
  html:not([data-motion3d=off])::view-transition-old(qimo-stage){
    animation:qimo-depth-out .24s cubic-bezier(.4,0,.2,1) both;
  }
  html:not([data-motion3d=off])::view-transition-new(qimo-stage){
    animation:qimo-depth-in .34s cubic-bezier(.22,1,.36,1) both;
  }
  @keyframes qimo-depth-out{
    from{opacity:1;transform:perspective(1200px) translateZ(0) scale(1)}
    to{opacity:0;transform:perspective(1200px) translateZ(-56px) translateY(-10px) scale(.982)}
  }
  @keyframes qimo-depth-in{
    from{opacity:0;transform:perspective(1200px) translateZ(-70px) translateY(16px) rotateX(2.4deg) scale(.972)}
    to{opacity:1;transform:perspective(1200px) translateZ(0) translateY(0) rotateX(0deg) scale(1)}
  }
}

@supports ((animation-timeline: view()) and (animation-range: entry 0% cover 25%)){
  @media (prefers-reduced-motion: no-preference){
    html:not([data-motion3d=off]) #content[data-screen=overview] .panel,
    html:not([data-motion3d=off]) #content[data-screen=overview] .module-entry,
    html:not([data-motion3d=off]) .crash-skeleton-item{
      animation:qimo-scroll-depth auto linear both;
      animation-timeline:view();
      animation-range:entry 2% cover 22%;
      backface-visibility:hidden;
    }
    @keyframes qimo-scroll-depth{
      from{opacity:.78;transform:perspective(1100px) translateY(14px) rotateX(2deg) scale(.99)}
      to{opacity:1;transform:perspective(1100px) translateY(0) rotateX(0deg) scale(1)}
    }
  }
}

@media (prefers-reduced-motion: reduce){
  ::view-transition-group(*),::view-transition-old(*),::view-transition-new(*){animation:none!important}
  #content .panel,#content .module-entry,.crash-skeleton-item{animation:none!important;opacity:1!important;transform:none!important}
}
html[data-motion3d=off] ::view-transition-group(*),
html[data-motion3d=off] ::view-transition-old(*),
html[data-motion3d=off] ::view-transition-new(*){animation:none!important}
html[data-motion3d=off] #content .panel,
html[data-motion3d=off] #content .module-entry,
html[data-motion3d=off] .crash-skeleton-item{animation:none!important;opacity:1!important;transform:none!important}

/* Responsive */
@media(max-width:1020px){
  #content .hero.study-entry.editorial-hero{grid-template-columns:minmax(0,1fr);padding:18px;gap:14px}
  .ed-torn-banner{margin:-18px -18px 2px;padding:18px 20px;min-height:190px}
  .ed-banner-masthead{max-width:68%}
  .ed-mega-clock-card{grid-template-columns:minmax(0,1fr);gap:12px}
  .ed-mega-clock-foot{flex-direction:row;align-items:center;justify-content:space-between;text-align:left}
  .ed-chapter-dock{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:768px){
  #work{padding-bottom:96px}
  #content .hero.study-entry.editorial-hero{padding:14px 14px 16px;gap:12px;border-radius:20px}
  .ed-torn-banner{margin:-14px -14px 2px;padding:16px 16px 18px;min-height:178px}
  .ed-torn-img{object-position:88% center}
  .ed-torn-fade{
    background:
      linear-gradient(90deg,rgba(251,250,247,.97) 0%,rgba(251,250,247,.90) 56%,rgba(251,250,247,.32) 76%,transparent 92%),
      linear-gradient(180deg,transparent 58%,rgba(250,249,246,.76) 86%,rgba(252,251,249,.98) 100%);
  }
  :root[data-theme=dark] .ed-torn-fade{
    background:
      linear-gradient(90deg,rgba(14,21,38,.97) 0%,rgba(14,21,38,.90) 56%,rgba(14,21,38,.34) 76%,transparent 92%),
      linear-gradient(180deg,transparent 54%,rgba(14,21,38,.78) 86%,rgba(16,23,44,.98) 100%);
  }
  .ed-banner-masthead{max-width:66%}
  .ed-top-rule{flex-wrap:wrap;gap:4px 6px;letter-spacing:.08em;font-size:.62rem}
  .ed-top-rule .ed-rule-line{display:none}
  .ed-cloud-wordmark{font-size:1.24rem;margin-bottom:2px}
  #content .editorial-hero .ed-banner-masthead h1{font-size:1.62rem;margin-bottom:2px}
  .ed-italic-sub{font-size:.80rem}
  #content .editorial-hero .entry-steps{display:none}
  .ed-showcase-col{gap:10px}
  .ed-mega-clock-card{padding:12px 13px;gap:10px;border-radius:18px}
  .ed-mega-clock-head{gap:4px}
  .ed-mega-clock-grid{grid-template-columns:repeat(var(--clock-cols,4),minmax(0,1fr));gap:6px}
  .ed-clock-tile{padding:9px 4px 8px;border-radius:12px}
  .ed-clock-num{font-size:clamp(1.55rem,6.2vw,2.15rem)}
  .ed-clock-unit{font-size:.60rem;letter-spacing:.03em}
  .ed-clock-popover{grid-template-columns:1fr}
  .ed-chapter-dock,#qimo-depth-gauge,#qimo-cinema-index{display:none}
  #content .editorial-hero .hero-intro>.row{display:grid;grid-template-columns:1fr 1fr;gap:8px;width:100%}
  #content .editorial-hero .hero-intro>.row button{width:100%;min-height:40px;font-size:.86rem}
  #ai-open{bottom:14px;right:14px;width:46px;height:46px;min-height:46px;padding:0;border-radius:50%;justify-content:center}
  #ai-open .ai-open-label{display:none}
  .quote-studio{grid-template-columns:minmax(0,1fr);padding:16px}
  .quote-poster-stage{min-height:260px;max-height:330px}
  .guide-grid,.crash-overview{grid-template-columns:minmax(0,1fr)}
}
@media(max-width:640px){
  #topbar #save-desktop,#topbar #save-html{display:none!important}
  #topbar .bar-end{gap:5px;padding-inline-end:2px}
}
/* ===== v7.2 styleVariant Torn-Paper Banner Guardrails (glass|editorial|cyber|ink|retro|minimal × light/dark) ===== */
/* 护栏 1：任意皮肤/版式下横幅装饰裁切永远不触发 390px 横向溢出（skin_registry 变体规则只加边框，overflow 由本纸面拥有） */
:root[data-skin-style] .ed-torn-banner{overflow:hidden!important;max-width:100%}
/* 护栏 2：版式切换时撕纸渐变跟随皮肤 --paper 实时重取色（不依赖 data-skin 是否存在） */
:root[data-skin-style] .ed-torn-fade{
  background:
    linear-gradient(90deg,color-mix(in srgb,var(--paper) 95%,transparent) 0%,color-mix(in srgb,var(--paper) 90%,transparent) 26%,color-mix(in srgb,var(--paper) 46%,transparent) 46%,transparent 62%),
    linear-gradient(180deg,transparent 56%,color-mix(in srgb,var(--paper) 74%,transparent) 84%,color-mix(in srgb,var(--paper) 98%,transparent) 100%);
}
:root[data-theme=dark][data-skin-style] .ed-torn-fade{
  background:
    linear-gradient(90deg,color-mix(in srgb,var(--paper) 92%,#000) 0%,color-mix(in srgb,var(--paper) 86%,#000) 26%,color-mix(in srgb,var(--paper) 42%,transparent) 46%,transparent 64%),
    linear-gradient(180deg,transparent 50%,color-mix(in srgb,var(--paper) 72%,transparent) 84%,color-mix(in srgb,var(--paper) 97%,#000) 100%);
}
/* 护栏 3：明/暗双模 masthead 文字在 >=88% --paper 护底上保持 >=4.5:1 可读对比 */
:root[data-skin-style] .ed-banner-masthead{isolation:isolate}
:root[data-skin-style] .ed-banner-masthead h1{color:color-mix(in srgb,var(--ink) 92%,transparent)}
:root[data-skin-style] .ed-top-rule{color:color-mix(in srgb,var(--ink) 72%,var(--muted))}
/* 6 版式 × 明暗：wordmark 渐变、横幅底色、桌宠舞台描边与投影协调变体 */
:root[data-skin-style=glass] .ed-torn-banner{background:color-mix(in srgb,var(--paper) 96%,var(--skin-grad-a))}
:root[data-skin-style=glass] .ed-cloud-wordmark{background-image:linear-gradient(108deg,color-mix(in srgb,var(--skin-grad-a) 82%,#0b1220),color-mix(in srgb,var(--skin-grad-c) 86%,#0b1220))}
:root[data-theme=dark][data-skin-style=glass] .ed-cloud-wordmark{background-image:linear-gradient(108deg,color-mix(in srgb,var(--skin-grad-a) 78%,#eaf6ff),color-mix(in srgb,var(--theme-wordmark-b,var(--skin-grad-c)) 78%,#eaf6ff))}
:root[data-skin-style=glass] .ed-torn-pet-img{filter:drop-shadow(0 16px 26px color-mix(in srgb,var(--skin-grad-b) 34%,transparent))}

:root[data-skin-style=editorial] .ed-torn-banner{background:var(--paper)}
:root[data-skin-style=editorial] .ed-cloud-wordmark{background-image:linear-gradient(100deg,color-mix(in srgb,var(--ink) 84%,var(--skin-grad-a)) 0%,color-mix(in srgb,var(--skin-grad-b) 72%,var(--ink)) 100%);letter-spacing:.13em}
:root[data-theme=dark][data-skin-style=editorial] .ed-cloud-wordmark{background-image:linear-gradient(100deg,color-mix(in srgb,var(--theme-wordmark-a,var(--skin-grad-a)) 84%,#f5f8ff) 0%,color-mix(in srgb,var(--theme-wordmark-b,var(--skin-grad-c)) 84%,#f5f8ff) 100%)}
:root[data-skin-style=editorial] #content .panel,:root[data-skin-style=editorial] .panel{border-radius:12px}
:root[data-skin-style=editorial] .ed-torn-pet-img{filter:drop-shadow(0 14px 22px color-mix(in srgb,var(--ink) 26%,transparent))}

:root[data-skin-style=cyber] .ed-torn-banner{background:color-mix(in srgb,var(--paper) 92%,var(--skin-grad-a));box-shadow:inset 0 -2px 0 color-mix(in srgb,var(--skin-grad-a) 66%,transparent)}
:root[data-skin-style=cyber] .ed-cloud-wordmark{background-image:linear-gradient(96deg,var(--skin-grad-a),var(--skin-grad-c) 58%,color-mix(in srgb,var(--ink) 70%,var(--skin-grad-b)));text-shadow:0 0 22px color-mix(in srgb,var(--skin-grad-a) 30%,transparent)}
:root[data-theme=dark][data-skin-style=cyber] .ed-cloud-wordmark{background-image:linear-gradient(96deg,color-mix(in srgb,var(--skin-grad-a) 80%,#eafcff),color-mix(in srgb,var(--skin-grad-c) 82%,#f4e8ff))}
:root[data-skin-style=cyber] .ed-torn-pet-stage::before{background:radial-gradient(circle,color-mix(in srgb,var(--skin-grad-a) 34%,transparent) 0%,color-mix(in srgb,var(--skin-grad-c) 16%,transparent) 54%,transparent 76%)}
:root[data-skin-style=cyber] .ed-torn-pet-img{filter:drop-shadow(0 0 16px color-mix(in srgb,var(--skin-grad-a) 44%,transparent)) drop-shadow(0 14px 22px rgba(4,8,20,.44))}

:root[data-skin-style=ink] .ed-torn-banner{background:color-mix(in srgb,var(--paper) 97%,var(--ink))}
:root[data-skin-style=ink] .ed-cloud-wordmark{background-image:linear-gradient(104deg,color-mix(in srgb,var(--ink) 88%,var(--skin-grad-a)) 0%,color-mix(in srgb,var(--skin-grad-a) 60%,var(--ink)) 100%);opacity:.94}
:root[data-theme=dark][data-skin-style=ink] .ed-cloud-wordmark{background-image:linear-gradient(104deg,color-mix(in srgb,var(--paper) 86%,var(--skin-grad-a)) 0%,color-mix(in srgb,var(--paper) 72%,var(--skin-grad-b)) 100%)}
:root[data-skin-style=ink] .ed-torn-pet-img{filter:drop-shadow(0 12px 20px color-mix(in srgb,var(--ink) 30%,transparent)) saturate(.9)}

:root[data-skin-style=retro] .ed-torn-banner{background:color-mix(in srgb,var(--paper) 94%,var(--skin-grad-b));box-shadow:inset 0 0 0 2px color-mix(in srgb,var(--skin-grad-b) 16%,transparent)}
:root[data-skin-style=retro] .ed-cloud-wordmark{background-image:linear-gradient(180deg,color-mix(in srgb,var(--skin-grad-a) 80%,var(--ink)) 0 52%,color-mix(in srgb,var(--skin-grad-c) 78%,var(--ink)) 52% 100%)}
:root[data-theme=dark][data-skin-style=retro] .ed-cloud-wordmark{background-image:linear-gradient(180deg,color-mix(in srgb,var(--skin-grad-a) 82%,#fff7e6) 0 52%,color-mix(in srgb,var(--skin-grad-c) 82%,#fff7e6) 52% 100%)}
:root[data-skin-style=retro] .ed-torn-pet-img{filter:drop-shadow(3px 5px 0 color-mix(in srgb,var(--skin-grad-b) 46%,transparent)) saturate(1.08)}

:root[data-skin-style=minimal] .ed-torn-banner{background:var(--paper)}
:root[data-skin-style=minimal] .ed-cloud-wordmark{background-image:linear-gradient(90deg,color-mix(in srgb,var(--ink) 78%,var(--skin-grad-a)),color-mix(in srgb,var(--ink) 58%,var(--muted)));letter-spacing:.16em}
:root[data-theme=dark][data-skin-style=minimal] .ed-cloud-wordmark{background-image:linear-gradient(90deg,color-mix(in srgb,var(--paper) 88%,#ffffff),color-mix(in srgb,var(--paper) 62%,var(--skin-grad-b)))}
:root[data-skin-style=minimal] .ed-torn-pet-stage::before{opacity:.62}
:root[data-skin-style=minimal] .ed-torn-pet-img{filter:drop-shadow(0 10px 18px color-mix(in srgb,var(--ink) 18%,transparent))}

@media(max-width:768px){
  /* 390px：护底渐变加强到 >=96% --paper，保证 masthead 文字在任意版式/皮肤下可读 */
  :root[data-skin-style] .ed-torn-fade{
    background:
      linear-gradient(90deg,color-mix(in srgb,var(--paper) 97%,transparent) 0%,color-mix(in srgb,var(--paper) 92%,transparent) 54%,color-mix(in srgb,var(--paper) 36%,transparent) 76%,transparent 92%),
      linear-gradient(180deg,transparent 58%,color-mix(in srgb,var(--paper) 78%,transparent) 86%,color-mix(in srgb,var(--paper) 98%,transparent) 100%);
  }
  :root[data-theme=dark][data-skin-style] .ed-torn-fade{
    background:
      linear-gradient(90deg,color-mix(in srgb,var(--paper) 95%,#000) 0%,color-mix(in srgb,var(--paper) 88%,#000) 54%,color-mix(in srgb,var(--paper) 34%,transparent) 76%,transparent 92%),
      linear-gradient(180deg,transparent 54%,color-mix(in srgb,var(--paper) 74%,transparent) 86%,color-mix(in srgb,var(--paper) 97%,#000) 100%);
  }
  /* 桌宠舞台随宠随肤实时联动：更小但清晰，不越出横幅裁切 */
  :root[data-skin-style] .ed-torn-pet-stage{width:104px;height:104px;right:4px;bottom:2px}
  :root[data-skin-style] .ed-torn-pet-img{width:100%;height:100%}
}

@media print{
  #qimo-ambient-backdrop,.ed-chapter-dock,.quote-compact-bar,.quote-studio,#qimo-cinema-index,#qimo-depth-gauge,.ed-window-stage{display:none!important}
  #content .hero.study-entry.editorial-hero{display:block;border:0;box-shadow:none;background:none;padding:0}
}
"""

JS = r"""
/* ===== v6.1 Full-Page Immersive Atmosphere + Hushfall Particle Dissolve + Cohesive Glass Shell ===== */
(function initQimoImmersiveV61() {
  const FALLBACK_THEMES = {
    earth:{id:'earth',name:'地学与自然',swatch:'#1D4ED8',enSeries:'EARTH CHRONICLES',volTag:'NO. 01',
      particleMode:'dust',particleRgb:'180,126,74',darkParticleRgb:'160,196,255',
      subtitle:'读懂大地的年轮，每一道岩层都是时间的密信',
      storyLead:'地表之下的时间远比课本更辽阔：板块推演、沉积叠置、流体迁移，彼此咬合。把空间尺度与演化过程对齐，零散名词自然有了骨架。',
      verticalKeywords:['STRATA','MINERAL','EPOCH','FIELD'],accordLabels:['核心机理','图谱识辨','必考高频']},
    humanities:{id:'humanities',name:'语文与文史哲',swatch:'#8B2635',enSeries:'INK & CHRONICLE',volTag:'NO. 02',
      particleMode:'drift',particleRgb:'139,38,53',darkParticleRgb:'253,164,175',
      subtitle:'在典籍与烟火之间寻脉络，于历史纵深处见人心',
      storyLead:'字句背后站着具体的人与时代。回到原典语境辨清立场、典故与转折，答题时不必硬背范文，论据自会顺着文脉落到笔端。',
      verticalKeywords:['TEXT','DYNASTY','THOUGHT','VERSE'],accordLabels:['典籍原意','脉络辨析','论述高频']},
    language:{id:'language',name:'外语与语言',swatch:'#2B4C7E',enSeries:'LEXICON STUDIO',volTag:'NO. 03',
      particleMode:'dust',particleRgb:'43,76,126',darkParticleRgb:'147,197,253',
      subtitle:'每一种语言，都是一扇重新丈量世界的窗',
      storyLead:'孤立背词总在考场前失灵，真正留下的是固定搭配、句式呼吸与语篇信号。把高频表达放回真句里出声读透，读写便会同时松弛下来。',
      verticalKeywords:['SYNTAX','NUANCE','VOICE','FLUENCY'],accordLabels:['核心词汇','句法结构','高分表达']},
    stem:{id:'stem',name:'数理与逻辑',swatch:'#1E40AF',enSeries:'PRISM & AXIOM',volTag:'NO. 04',
      particleMode:'bubble',particleRgb:'30,64,175',darkParticleRgb:'147,197,253',
      subtitle:'穿透纷繁符号，看见守恒与变换的纯粹之美',
      storyLead:'一道压轴题往往只考两三条定义与边界条件。先核对前提、变量范围与守恒关系，再沿推导链步步展开，复杂演算也会豁然开朗。',
      verticalKeywords:['AXIOM','PROOF','SPECTRUM','ORDER'],accordLabels:['定理推导','模型求解','易错边界']},
    bio:{id:'bio',name:'生物与医学',swatch:'#2D6A4F',enSeries:'LIVING ARCHIVE',volTag:'NO. 05',
      particleMode:'rain',particleRgb:'45,106,79',darkParticleRgb:'134,239,172',
      subtitle:'结构与功能彼此应和，万物皆有精密节律',
      storyLead:'细胞器为何长成这般模样，代谢为何在此处设卡，答案永远藏在功能需求里。把形态图谱与调控通路成对记忆，变式题也能一眼看透。',
      verticalKeywords:['BLOOM','CELL','CYCLE','VITAL'],accordLabels:['结构机制','调控通路','识图高频']},
    law_econ:{id:'law_econ',name:'法学与经管',swatch:'#334155',enSeries:'BALANCE & ORDER',volTag:'NO. 06',
      particleMode:'dust',particleRgb:'71,85,105',darkParticleRgb:'203,213,225',
      subtitle:'规则界定边界，均衡塑造现代社会的秩序',
      storyLead:'案例越盘根错节，越要回到构成要件与约束条件。逐层拆分主体、行为、后果或供需均衡，结论自然严丝合缝。',
      verticalKeywords:['EQUITY','STATUTE','MARKET','LOGIC'],accordLabels:['要件体系','模型分析','案例实务']},
    cs_arch:{id:'cs_arch',name:'计工与建筑',swatch:'#0369A1',enSeries:'SYSTEMS & FORM',volTag:'NO. 07',
      particleMode:'bubble',particleRgb:'3,105,161',darkParticleRgb:'125,211,252',
      subtitle:'在抽象分层与物理尺度之间，构筑优雅系统',
      storyLead:'工程世界没有免费午餐：时间换空间、解耦换开销、荷载换轻盈。摸透每一层设计背后的权衡取舍，原理与综合题便能融会贯通。',
      verticalKeywords:['KERNEL','MATRIX','SPACE','CRAFT'],accordLabels:['架构原理','算法设计','工程高频']},
    editorial:{id:'editorial',name:'艺术与通识',swatch:'#6B4E3D',enSeries:'CURATED EDITION',volTag:'NO. 08',
      particleMode:'drift',particleRgb:'107,78,61',darkParticleRgb:'253,230,138',
      subtitle:'以策展人的目光梳理知识，让复习澄明而从容',
      storyLead:'复习不必变成焦灼的堆砌。像策展一样分出主展线、必背核心与易错注脚，按自己的步频稳稳推进，考前自有笃定心气。',
      verticalKeywords:['CURATE','CLARITY','RHYTHM','LIGHT'],accordLabels:['核心概念','思辨框架','高频要点']}
  };
  const FALLBACK_QUOTES = [
    {id:'q001',zh:'风永远吹向不缺风的山谷。',en:'The wind always blows towards the valley that is never short of wind.',author:'山谷集',mood:'calm',disciplines:['all'],backdropHint:'quote_valley'}
  ];
  const MOOD_LABELS = {all:'全部氛围',calm:'平静治愈',sprint:'考前破局',depth:'学术沉淀',dawn:'黎明希望'};
  const MOOD_ALIAS = {calm:'calm',sprint:'sprint',depth:'depth',dawn:'dawn','明朗':'calm','平静':'calm','静谧':'calm','深邃':'depth','专注':'sprint','冲刺':'sprint','晨曦':'dawn','希望':'dawn'};
  const NO_LINE_START = new Set(Array.from('。，、；：！？）》」』】…—·.,;:!?)]}'));

  function normalizeTheme(id, raw) {
    const base = FALLBACK_THEMES[id] || FALLBACK_THEMES.editorial;
    if (!raw || typeof raw !== 'object') return Object.assign({}, base);
    const storyObj = raw.story && typeof raw.story === 'object' ? raw.story : null;
    const storyLead = raw.storyLead || storyObj?.storyLead || (typeof raw.story === 'string' && raw.story ? raw.story : '') || base.storyLead;
    const subtitle = raw.subtitle || storyObj?.subtitle || base.subtitle;
    const enSeries = raw.enSeries || storyObj?.enSeries || base.enSeries;
    const volTag = raw.volTag || storyObj?.volTag || base.volTag;
    const verticalKeywords = (Array.isArray(raw.verticalKeywords) && raw.verticalKeywords.length)
      ? raw.verticalKeywords
      : ((Array.isArray(storyObj?.verticalKeywords) && storyObj.verticalKeywords.length) ? storyObj.verticalKeywords : base.verticalKeywords);
    const accordLabels = (Array.isArray(raw.accordLabels) && raw.accordLabels.length === 3)
      ? raw.accordLabels
      : ((Array.isArray(storyObj?.accordLabels) && storyObj.accordLabels.length === 3)
        ? storyObj.accordLabels
        : ((Array.isArray(raw.accords) && raw.accords.length === 3) ? raw.accords : base.accordLabels));
    return Object.assign({}, base, raw, {
      id, name: raw.name || storyObj?.name || base.name, swatch: raw.swatch || base.swatch,
      enSeries, volTag, subtitle, storyLead, verticalKeywords, accordLabels,
      milestoneToast: raw.milestoneToast || storyObj?.milestoneToast || null
    });
  }

  function normalizeBackdropId(id) {
    if (!id) return '';
    const s = String(id).trim();
    return s.startsWith('quote_') ? s : 'quote_' + s;
  }

  function bundle() {
    const raw = (typeof course === 'object' && course && course.themeBundle) || window.__QIMO_THEME_BUNDLE__ || {};
    const themes = {};
    for (const id of Object.keys(FALLBACK_THEMES)) themes[id] = normalizeTheme(id, raw.themes?.[id]);
    const quotes = Array.isArray(raw.quotes) && raw.quotes.length ? raw.quotes : FALLBACK_QUOTES;
    const quoteBackdrops = (Array.isArray(raw.quoteBackdrops) ? raw.quoteBackdrops : []).map(bg => ({
      ...bg, id: normalizeBackdropId(bg?.id), rawId: String(bg?.id || ''), mood: MOOD_ALIAS[bg?.mood] || bg?.mood || 'calm'
    }));
    return {
      detectedDiscipline: themes[raw.detectedDiscipline] ? raw.detectedDiscipline : 'editorial',
      themes, coverDataUri: raw.coverDataUri || '', quoteBackdrops, quotes
    };
  }

  function currentDiscipline() {
    const b = bundle();
    const pref = typeof state === 'object' && state?.preferences?.disciplineTheme?.value;
    if (pref && b.themes[pref]) return pref;
    return b.detectedDiscipline;
  }

  function motion3dEnabled() {
    const pref = typeof state === 'object' && state?.preferences?.motion3d?.value;
    return pref !== false;
  }

  /* ===== Full-Page Ambient Backdrop + Lightweight 2D Canvas Particle & Hushfall Dissolve Pulse ===== */
  let ambCanvas = null, ambCtx = null, ambParticles = [], ambRaf = 0, dissolvePulse = 0;

  function ensureAmbientBackdrop() {
    let host = document.getElementById('qimo-ambient-backdrop');
    if (!host) {
      host = document.createElement('div');
      host.id = 'qimo-ambient-backdrop';
      host.setAttribute('aria-hidden', 'true');
      host.innerHTML = '<div class="amb-photo"></div><div class="amb-veil"></div><div class="amb-beams"></div><canvas id="qimo-ambient-canvas"></canvas>';
      document.body.prepend(host);
      ambCanvas = host.querySelector('#qimo-ambient-canvas');
      ambCtx = ambCanvas?.getContext('2d') || null;
      const resize = () => {
        if (!ambCanvas) return;
        const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
        ambCanvas.width = Math.max(1, Math.floor(window.innerWidth * dpr));
        ambCanvas.height = Math.max(1, Math.floor(window.innerHeight * dpr));
        if (ambCtx) ambCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
      };
      resize();
      window.addEventListener('resize', resize, { passive: true });
      ambParticles = Array.from({ length: 72 }, () => ({
        x: Math.random() * window.innerWidth, y: Math.random() * window.innerHeight,
        r: 0.9 + Math.random() * 2.1, vx: (Math.random() - 0.5) * 0.28, vy: -0.18 - Math.random() * 0.35,
        a: 0.14 + Math.random() * 0.36, phase: Math.random() * Math.PI * 2
      }));
    }
    const b = bundle(), disc = currentDiscipline(), photoEl = host.querySelector('.amb-photo');
    if (photoEl) {
      const bgUri = (disc === b.detectedDiscipline && b.coverDataUri)
        ? b.coverDataUri : (b.quoteBackdrops[0]?.dataUri || b.coverDataUri || '');
      photoEl.style.backgroundImage = bgUri ? `url("${bgUri}")` : 'none';
    }
    syncParticleLoop();
  }

  function triggerParticleDissolve() {
    if (!motion3dEnabled() || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    dissolvePulse = 1.0;
  }

  function syncParticleLoop() {
    const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const active = motion3dEnabled() && !reduced && !document.hidden;
    if (!active) {
      if (ambRaf) { cancelAnimationFrame(ambRaf); ambRaf = 0; }
      if (ambCtx && ambCanvas) ambCtx.clearRect(0, 0, window.innerWidth, window.innerHeight);
      return;
    }
    if (ambRaf) return;
    const step = (ts) => {
      if (!motion3dEnabled() || document.hidden || !ambCtx) { ambRaf = 0; return; }
      const w = window.innerWidth, h = window.innerHeight;
      ambCtx.clearRect(0, 0, w, h);
      const disc = currentDiscipline();
      const th = FALLBACK_THEMES[disc] || FALLBACK_THEMES.earth;
      const isDark = document.documentElement.dataset.theme === 'dark';
      const rgb = isDark ? th.darkParticleRgb : th.particleRgb;
      const mode = th.particleMode || 'dust';
      if (dissolvePulse > 0.01) dissolvePulse *= 0.91;
      else dissolvePulse = 0;

      for (const p of ambParticles) {
        const boost = 1 + dissolvePulse * 5.2;
        if (mode === 'rain') { p.x -= 0.45 * boost; p.y += (1.15 + p.r * 0.35) * boost; }
        else if (mode === 'bubble') { p.x += Math.sin(ts * 0.0007 + p.phase) * 0.22 * boost; p.y -= (0.28 + p.r * 0.12) * boost; }
        else { p.x += (p.vx + Math.sin(ts * 0.0005 + p.phase) * 0.18) * boost; p.y += p.vy * boost; }
        if (p.x < -12) p.x = w + 12; if (p.x > w + 12) p.x = -12;
        if (p.y < -12) p.y = h + 12; if (p.y > h + 12) p.y = -12;
        const alpha = Math.min(0.62, p.a * (isDark ? 0.95 : 0.65) + dissolvePulse * 0.24);
        ambCtx.fillStyle = `rgba(${rgb},${alpha.toFixed(3)})`;
        if (mode === 'rain') {
          ambCtx.strokeStyle = `rgba(${rgb},${(alpha * 0.85).toFixed(3)})`;
          ambCtx.lineWidth = 0.85; ambCtx.beginPath(); ambCtx.moveTo(p.x, p.y); ambCtx.lineTo(p.x - 3.5, p.y + 11 + p.r * 3); ambCtx.stroke();
        } else {
          ambCtx.beginPath(); ambCtx.arc(p.x, p.y, p.r + dissolvePulse * 1.4, 0, Math.PI * 2); ambCtx.fill();
        }
      }
      ambRaf = requestAnimationFrame(step);
    };
    ambRaf = requestAnimationFrame(step);
  }
  document.addEventListener('visibilitychange', syncParticleLoop);

  function applyDisciplineTheme() {
    const disc = currentDiscipline();
    document.documentElement.dataset.discipline = disc;
    document.documentElement.dataset.motion3d = motion3dEnabled() ? 'on' : 'off';
    ensureAmbientBackdrop();
  }

  function fallbackSvgArt(disc) {
    const shapes = {
      earth:'<circle cx="90" cy="110" r="54" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M24 166 Q72 132 156 154 M20 186 Q86 152 162 178 M46 92 L90 42 L134 92 Z" fill="none" stroke="currentColor" stroke-width="1.15"/>',
      humanities:'<path d="M58 210 Q66 120 74 36 M70 112 Q108 92 136 74 M67 148 Q112 136 142 126" fill="none" stroke="currentColor" stroke-width="1.3"/><circle cx="122" cy="64" r="18" fill="none" stroke="currentColor" stroke-width="1.1" stroke-dasharray="3 4"/>',
      language:'<rect x="44" y="54" width="92" height="122" rx="4" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M64 84 H116 M64 108 H116 M64 132 H98" stroke="currentColor" stroke-width="1.1"/><circle cx="122" cy="152" r="22" fill="none" stroke="currentColor" stroke-width="1.1"/>',
      stem:'<polygon points="90,34 148,148 32,148" fill="none" stroke="currentColor" stroke-width="1.2"/><circle cx="90" cy="110" r="46" fill="none" stroke="currentColor" stroke-width="1" stroke-dasharray="4 4"/><line x1="22" y1="110" x2="158" y2="110" stroke="currentColor" stroke-width=".9"/>',
      bio:'<path d="M90 202 C90 144 90 90 90 44 M90 132 C56 120 44 90 54 62 C76 72 88 98 90 132 Z M90 156 C126 142 138 112 128 84 C106 94 94 122 90 156 Z" fill="none" stroke="currentColor" stroke-width="1.2"/>',
      law_econ:'<line x1="90" y1="42" x2="90" y2="188" stroke="currentColor" stroke-width="1.2"/><line x1="36" y1="78" x2="144" y2="78" stroke="currentColor" stroke-width="1.2"/><path d="M36 78 L22 124 H50 Z M144 78 L130 124 H158 Z" fill="none" stroke="currentColor" stroke-width="1.1"/>',
      cs_arch:'<rect x="34" y="48" width="76" height="106" fill="none" stroke="currentColor" stroke-width="1.2"/><rect x="70" y="84" width="76" height="106" fill="none" stroke="currentColor" stroke-width="1.2"/><line x1="34" y1="48" x2="70" y2="84" stroke="currentColor" stroke-width="1"/>',
      editorial:'<circle cx="90" cy="112" r="56" fill="none" stroke="currentColor" stroke-width="1.15"/><ellipse cx="90" cy="112" rx="28" ry="66" fill="none" stroke="currentColor" stroke-width="1" transform="rotate(-18 90 112)"/>'
    };
    return `<svg viewBox="0 0 180 230" aria-hidden="true">${shapes[disc] || shapes.editorial}</svg>`;
  }

  const ICON_KEY_MAP = {
    overview: 'overview', study: 'study', full: 'study', zero: 'zero',
    cram: 'cram', teacher: 'cram', formats: 'cards', concepts: 'study',
    quiz: 'quiz', essay: 'quiz', map: 'map', cards: 'cards',
    memory: 'memory', tarot: 'tarot', export: 'export', save: 'save',
    guide: 'guide', brand: 'brand', search: 'search', moon: 'moon',
    sun: 'sun', settings: 'settings', ai: 'ai'
  };

  window.__QIMO_ART_ICON__ = function createArtIcon(key) {
    const rawIcons = (window.__QIMO_THEME_BUNDLE__ || course?.themeBundle || {}).uiIcons || {};
    const mapped = ICON_KEY_MAP[key];
    const src = mapped ? rawIcons[mapped] : '';
    if (!src) return null;
    const img = document.createElement('img');
    img.className = 'ui-art-icon';
    img.src = src;
    img.alt = '';
    img.setAttribute('aria-hidden', 'true');
    img.decoding = 'async';
    return img;
  };

  window.__QIMO_PARTICLE_PULSE__ = triggerParticleDissolve;
  window.__QIMO_DISCIPLINE_META__ = function getDisciplineMeta() {
    const b = bundle();
    const disc = currentDiscipline();
    const th = b.themes[disc] || FALLBACK_THEMES.editorial;
    return {
      id: disc,
      name: th.name || '艺术与通识',
      enSeries: th.enSeries || 'CURATED EDITION',
      volTag: th.volTag || 'NO. 08',
      subtitle: th.subtitle || ''
    };
  };
  window.__QIMO_REFRESH_THEME__ = function refreshThemeFromSettings(withPulse) {
    applyDisciplineTheme();
    if (withPulse) triggerParticleDissolve();
    if (typeof render === 'function') render();
    upgradeChromeArtIcons();
  };

  function replaceButtonLeadingIcon(el, iconKey, customSrc) {
    if (!el) return;
    const rawIcons = (window.__QIMO_THEME_BUNDLE__ || course?.themeBundle || {}).uiIcons || {};
    const src = customSrc || rawIcons[iconKey] || '';
    if (!src) return;
    const oldSvg = el.querySelector('svg.glyph');
    let img = el.querySelector('img.ui-art-icon');
    if (!img) {
      img = document.createElement('img');
      img.className = 'ui-art-icon';
      img.alt = '';
      img.setAttribute('aria-hidden', 'true');
      if (oldSvg) oldSvg.replaceWith(img);
      else el.prepend(img);
    } else if (oldSvg) {
      oldSvg.remove();
    }
    if (img.getAttribute('src') !== src) img.src = src;
  }

  function upgradeChromeArtIcons() {
    const b = window.__QIMO_THEME_BUNDLE__ || course?.themeBundle || {};
    const pomo = b.pomodoroArt || {};
    const isDark = document.documentElement.dataset.theme === 'dark';
    replaceButtonLeadingIcon(document.getElementById('brand'), 'brand');
    replaceButtonLeadingIcon(document.getElementById('guide-open'), 'guide');
    replaceButtonLeadingIcon(document.getElementById('theme'), isDark ? 'sun' : 'moon');
    replaceButtonLeadingIcon(document.getElementById('timer-open'), 'cram', pomo.idle || pomo.focus || '');
    replaceButtonLeadingIcon(document.getElementById('ai-open'), 'ai');
  }

  function attachBannerParallax(banner) {
    if (!banner || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    banner.addEventListener('pointermove', (e) => {
      if (!motion3dEnabled() || e.pointerType === 'touch') return;
      const r = banner.getBoundingClientRect();
      const px = Math.max(0, Math.min(1, (e.clientX - r.left) / Math.max(1, r.width)));
      const py = Math.max(0, Math.min(1, (e.clientY - r.top) / Math.max(1, r.height)));
      const nx = (px - 0.5) * 2;
      const ny = (py - 0.5) * 2;
      banner.style.setProperty('--bg-tx', `${(-nx * 8).toFixed(1)}px`);
      banner.style.setProperty('--bg-ty', `${(-ny * 5).toFixed(1)}px`);
      banner.style.setProperty('--gx', `${(px * 100).toFixed(1)}%`);
      banner.style.setProperty('--gy', `${(py * 100).toFixed(1)}%`);
      banner.style.setProperty('--glare-op', '1');
    });
    banner.addEventListener('pointerleave', () => {
      banner.style.setProperty('--bg-tx', '0px');
      banner.style.setProperty('--bg-ty', '0px');
      banner.style.setProperty('--glare-op', '0');
    });
  }

  let megaClockTimer = null;
  function buildMegaClockCard() {
    const card = node('section', '', 'ed-mega-clock-card');
    card.id = 'ed-mega-clock-card';
    card.setAttribute('aria-label', '考前冲刺超大号时间看板');

    const head = node('div', '', 'ed-mega-clock-head');
    const titleWrap = node('div', '', 'ed-mega-clock-title');
    const eyebrow = node('span', 'EXAM COUNTDOWN', 'ed-mega-clock-eyebrow');
    const sub = node('span', 'Live Sprint Clock · 距考试倒计时', 'ed-mega-clock-sub');
    const footLeft = node('span', '', 'ed-clock-meta-line');
    titleWrap.append(eyebrow, sub, footLeft);
    head.append(titleWrap);

    const grid = node('div', '', 'ed-mega-clock-grid');
    grid.id = 'ed-mega-clock-grid';

    const foot = node('div', '', 'ed-mega-clock-foot');
    const cfgBtn = document.createElement('button');
    cfgBtn.type = 'button';
    cfgBtn.className = 'ed-clock-config-btn';
    cfgBtn.id = 'ed-clock-config-btn';
    cfgBtn.textContent = '设定考期';
    const footRight = node('span', '每秒实时跳动', 'ed-clock-meta-line');
    foot.append(cfgBtn, footRight);

    const pop = node('div', '', 'ed-clock-popover');
    pop.hidden = true;
    const dateLabel = document.createElement('label');
    dateLabel.textContent = '考试日期';
    const dateInput = document.createElement('input');
    dateInput.type = 'date';
    dateLabel.append(dateInput);

    const timeLabel = document.createElement('label');
    timeLabel.textContent = '考试时间';
    const timeInput = document.createElement('input');
    timeInput.type = 'time';
    timeLabel.append(timeInput);

    const clearBtn = document.createElement('button');
    clearBtn.type = 'button';
    clearBtn.className = 'ed-clock-config-btn';
    clearBtn.textContent = '清除';

    pop.append(dateLabel, timeLabel, clearBtn);

    const saveSchedule = () => {
      if (typeof change === 'function') {
        change('preferences', 'examDate', { value: dateInput.value });
        change('preferences', 'examTime', { value: timeInput.value });
      }
      if (typeof countdown === 'function') countdown();
      syncClock();
    };
    dateInput.onchange = saveSchedule;
    timeInput.onchange = saveSchedule;
    clearBtn.onclick = () => {
      dateInput.value = '';
      timeInput.value = '';
      if (typeof setPreferences === 'function') setPreferences({ examDate: '', examTime: '' });
      if (typeof countdown === 'function') countdown();
      pop.hidden = true;
      syncClock();
    };
    cfgBtn.onclick = () => {
      const curD = (typeof state !== 'undefined' && state?.preferences?.examDate?.value) ?? course?.examDate ?? '';
      const curT = (typeof state !== 'undefined' && state?.preferences?.examTime?.value) || '';
      dateInput.value = curD;
      timeInput.value = curT;
      pop.hidden = !pop.hidden;
    };

    const renderTiles = (items) => {
      grid.style.setProperty('--clock-cols', String(items.length));
      if (grid.children.length !== items.length) {
        grid.replaceChildren(...items.map(([num, unit]) => {
          const tile = node('div', '', 'ed-clock-tile');
          tile.append(node('strong', num, 'ed-clock-num'), node('span', unit, 'ed-clock-unit'));
          return tile;
        }));
      } else {
        items.forEach(([num, unit], idx) => {
          const tile = grid.children[idx];
          if (tile.firstElementChild.textContent !== num) tile.firstElementChild.textContent = num;
          if (tile.lastElementChild.textContent !== unit) tile.lastElementChild.textContent = unit;
        });
      }
    };

    const syncClock = () => {
      const now = new Date();
      const dateStr = (typeof state !== 'undefined' && state?.preferences?.examDate?.value) ?? course?.examDate ?? '';
      const timeStr = (typeof state !== 'undefined' && state?.preferences?.examTime?.value) || '';
      const dl = (typeof examDeadline === 'function') ? examDeadline(dateStr, timeStr) : null;
      if (dl !== null) {
        const secs = Math.max(0, Math.ceil((dl - now.getTime()) / 1000));
        const d = Math.floor(secs / 86400);
        const h = Math.floor(secs / 3600) % 24;
        const m = Math.floor(secs / 60) % 60;
        const s = secs % 60;
        eyebrow.textContent = 'EXAM COUNTDOWN';
        sub.textContent = secs === 0 ? 'Exam Time · 祝考场下笔有神' : 'Time Remaining · 距开考剩余';
        cfgBtn.textContent = '修改考期';
        renderTiles([
          [String(d).padStart(2, '0'), 'DAYS · 天'],
          [String(h).padStart(2, '0'), 'HRS · 时'],
          [String(m).padStart(2, '0'), 'MIN · 分'],
          [String(s).padStart(2, '0'), 'SEC · 秒'],
        ]);
        footLeft.textContent = `目标考期：${dateStr}${timeStr ? ' ' + timeStr : ''}`;
        footRight.textContent = secs === 0 ? '考试时间已到' : '全力冲刺中';
      } else {
        const hh = String(now.getHours()).padStart(2, '0');
        const mm = String(now.getMinutes()).padStart(2, '0');
        const ss = String(now.getSeconds()).padStart(2, '0');
        const wd = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'][now.getDay()];
        eyebrow.textContent = 'LIVE STUDY CLOCK';
        sub.textContent = 'Sprint Time · 把握每一分钟';
        cfgBtn.textContent = '设定考期';
        renderTiles([
          [hh, 'HRS · 时'],
          [mm, 'MIN · 分'],
          [ss, 'SEC · 秒'],
        ]);
        footLeft.textContent = `${now.getFullYear()}年${now.getMonth() + 1}月${now.getDate()}日 · ${wd}`;
        footRight.textContent = '点「设定考期」开启倒计时';
      }
    };

    syncClock();
    if (megaClockTimer) clearInterval(megaClockTimer);
    megaClockTimer = setInterval(() => {
      if (!document.getElementById('ed-mega-clock-card')) {
        clearInterval(megaClockTimer);
        megaClockTimer = null;
        return;
      }
      syncClock();
    }, 1000);

    card.append(head, grid, foot, pop);
    return card;
  }

  const SCREEN_EDITORIAL_META = {
    study: ['CHAPTER ARCHIVE', 'Deep Reading · 深度精读与讲义'],
    cram: ['CORE ESSENTIALS', 'High-Yield Recall · 老师讲的必考'],
    cards: ['FLASHCARD ATELIER', 'Active Recall · 冲刺闪卡'],
    quiz: ['MOCK EXAMINATION', 'Timed Practice · 考前实战模拟'],
    essays: ['CAPSTONE ESSAYS', 'Structured Answers · 压轴论述专区'],
    tarot: ['CREATIVE STUDIO', 'Interactive Sprint · 创意工坊'],
    map: ['CONCEPT ATLAS', 'Knowledge Graph · 知识脉络导图'],
    memory: ['MEMORY VAULT', 'Highlights & Mistakes · 重点错题本'],
    save: ['BACKUP STUDIO', 'Local Persistence · 进度与备份'],
    export: ['EXPORT PRESS', 'Standard Paper · 试卷与答案导出'],
    guide: ['FIELD GUIDE', 'Visual Manual · 使用说明图解'],
  };

  function decorateEditorialHeaders() {
    const contentEl = document.getElementById('content');
    if (!contentEl) return;
    const scr = contentEl.dataset.screen || '';
    const meta = SCREEN_EDITORIAL_META[scr];
    if (meta && !contentEl.querySelector('.ed-page-kicker-injected')) {
      const h1 = contentEl.querySelector('h1');
      if (h1 && h1.parentElement && !h1.closest('.ed-banner-masthead')) {
        const kicker = node('div', '', 'ed-sec-kicker ed-page-kicker-injected');
        kicker.append(
          node('span', meta[0], 'ed-sec-kicker-en'),
          node('span', meta[1], 'ed-sec-kicker-italic'),
          node('span', '', 'ed-sec-kicker-line')
        );
        h1.parentElement.insertBefore(kicker, h1);
      }
    }
    if (scr === 'overview') {
      const paths = contentEl.querySelector('.entry-paths');
      if (paths && !paths.querySelector('.ed-sec-kicker')) {
        const k = node('div', '', 'ed-sec-kicker');
        k.append(
          node('span', 'STUDY PATHWAYS', 'ed-sec-kicker-en'),
          node('span', 'Choose Your Pace', 'ed-sec-kicker-italic'),
          node('span', '', 'ed-sec-kicker-line')
        );
        paths.insertBefore(k, paths.firstChild);
      }
      const qBar = contentEl.querySelector('.quote-compact-bar');
      if (qBar && !qBar.previousElementSibling?.classList?.contains('ed-quote-kicker')) {
        const qk = node('div', '', 'ed-sec-kicker ed-quote-kicker');
        qk.style.margin = '12px 2px 6px';
        qk.append(
          node('span', 'DAILY APHORISM', 'ed-sec-kicker-en'),
          node('span', 'Editorial Reflection · 每日一言', 'ed-sec-kicker-italic'),
          node('span', '', 'ed-sec-kicker-line')
        );
        qBar.parentElement?.insertBefore(qk, qBar);
      }
    }
  }

  const origStudyEntry = typeof studyEntry === 'function' ? studyEntry : null;
  if (origStudyEntry) {
    window.studyEntry = function enhancedEditorialHero() {
      applyDisciplineTheme();
      const b = bundle(), disc = currentDiscipline(), theme = b.themes[disc] || b.themes.editorial;
      const hero = origStudyEntry();
      hero.classList.add('editorial-hero');

      const intro = hero.querySelector('.hero-intro');
      const progress = hero.querySelector('.hero-progress');
      const rawBundle = window.__QIMO_THEME_BUNDLE__ || course?.themeBundle || {};
      const st = Object.assign({}, rawBundle.studioArt || {}, b.studioArt || {});
      const lightBanner = st.hero_torn_banner_light || b.coverDataUri || '';
      const darkBanner = st.hero_torn_banner_dark || lightBanner;

      // Full-bleed Torn-Paper Seamless Hero Banner + Magazine Masthead Typography
      const banner = node('div', '', 'ed-torn-banner');
      const bgLayer = node('div', '', 'ed-torn-bg-layer');
      if (lightBanner) {
        const imgL = document.createElement('img');
        imgL.className = 'ed-torn-img is-light';
        imgL.src = lightBanner;
        imgL.alt = '撕纸破壁融卡主视觉（日间）';
        bgLayer.append(imgL);
      }
      if (darkBanner) {
        const imgD = document.createElement('img');
        imgD.className = 'ed-torn-img is-dark';
        imgD.src = darkBanner;
        imgD.alt = '撕纸破壁融卡主视觉（暗夜）';
        bgLayer.append(imgD);
      }
      const petStage = node('div', '', 'ed-torn-pet-stage');
      const petImg = document.createElement('img');
      petImg.id = 'ed-torn-pet-img';
      petImg.className = 'ed-torn-pet-img';
      petImg.alt = '';
      petImg.decoding = 'async';
      const activePet = (typeof window.__QIMO_GET_ACTIVE_PET__ === 'function') ? window.__QIMO_GET_ACTIVE_PET__() : null;
      const isDarkNow = document.documentElement.dataset.theme === 'dark';
      petImg.src = activePet?.sprites?.[isDarkNow ? 'study' : 'cheer'] || activePet?.sprites?.idle || st.pet_cheer || st.pet_idle || '';
      petStage.append(petImg);
      banner.append(bgLayer, node('div', '', 'ed-torn-fade'), node('div', '', 'ed-popout-glare'), petStage);

      const masthead = node('div', '', 'ed-banner-masthead');
      const topRule = node('div', '', 'ed-top-rule');
      topRule.append(
        node('span', 'FINAL EXAM STUDIO · EDITION'),
        node('span', '', 'ed-rule-line'),
        node('span', `${theme.volTag || 'NO. 01'} · ${theme.name || '课程专题'}`, 'ed-vol')
      );
      const wordmark = node('div', theme.enSeries || 'CURATED EDITION', 'ed-cloud-wordmark');
      const h1 = intro?.querySelector('h1');
      const italicLine = node('p', `${(theme.enSeries || 'Study Edition').replace(/\b\w+/g, s => s[0] + s.slice(1).toLowerCase())} · 期末复习总册`, 'ed-italic-sub');
      masthead.append(topRule, wordmark);
      if (h1) masthead.append(h1);
      masthead.append(italicLine);
      banner.append(masthead);
      attachBannerParallax(banner);

      const megaClock = buildMegaClockCard();
      const showcaseCol = node('div', '', 'ed-showcase-col');
      if (progress) {
        if (!progress.querySelector('.ed-sec-kicker')) {
          const mk = node('div', '', 'ed-sec-kicker');
          mk.append(
            node('span', 'OVERALL MASTERY', 'ed-sec-kicker-en'),
            node('span', 'Progress Snapshot', 'ed-sec-kicker-italic'),
            node('span', '', 'ed-sec-kicker-line')
          );
          progress.insertBefore(mk, progress.firstChild);
        }
        showcaseCol.append(progress);
      }

      const dock = node('div', '', 'ed-chapter-dock');
      dock.setAttribute('aria-label', '快捷章节入口');
      const chapters = (course.chapters || []).filter(c => !c.gallery).slice(0, 4);
      chapters.forEach((ch, idx) => {
        const item = document.createElement('button');
        item.type = 'button'; item.className = 'ed-dock-item';
        const est = ch.crash?.estMinutes ? ` · 速成 ${ch.crash.estMinutes}min` : '';
        item.append(node('span', `第 ${idx + 1} 章${est}`, 'ed-dock-idx'), node('span', ch.title, 'ed-dock-title'));
        item.onclick = () => { triggerParticleDissolve(); if (typeof selectPage === 'function') selectPage('study', { id: ch.id }); };
        dock.append(item);
      });

      hero.replaceChildren(banner, megaClock, intro, showcaseCol, ...(chapters.length ? [dock] : []));
      return hero;
    };
  }

  /* ===== Restrained Daily Quote Compact Bar + Expandable Poster Studio ===== */
  let currentMood = 'all', currentQuoteIdx = 0, quoteExpanded = false;

  function filteredQuotes() {
    const b = bundle(), disc = currentDiscipline();
    const list = b.quotes.filter(q => currentMood === 'all' || q.mood === currentMood);
    if (!list.length) return b.quotes;
    const matched = list.filter(q => q.id === 'q001' || (Array.isArray(q.disciplines) && (q.disciplines.includes(disc) || q.disciplines.includes('all'))));
    return matched.length >= 4 ? matched : list;
  }

  function pickBackdropForQuote(quote) {
    const b = bundle();
    if (!b.quoteBackdrops.length) return null;
    const hint = normalizeBackdropId(quote.backdropHint);
    return b.quoteBackdrops.find(bg => bg.dataUri && (bg.id === hint || bg.rawId === quote.backdropHint))
      || b.quoteBackdrops.find(bg => bg.dataUri && bg.mood === quote.mood)
      || b.quoteBackdrops[Array.from(quote.id || 'q1').reduce((a, c) => a + c.charCodeAt(0), 0) % b.quoteBackdrops.length];
  }

  function getFavorites() {
    const val = typeof state === 'object' ? state?.preferences?.favoriteQuotes?.value : null;
    return Array.isArray(val) ? val : [];
  }

  function wrapChineseLines(ctx, text, maxW) {
    const raw = String(text || '').trim();
    if (!raw) return [];
    if (ctx.measureText(raw).width > maxW) {
      const m = raw.match(/^(.+?[，；。！？])(.+)$/);
      if (m && ctx.measureText(m[1]).width <= maxW && ctx.measureText(m[2]).width <= maxW) return [m[1], m[2]];
    }
    const chars = Array.from(raw), lines = [];
    let line = '';
    for (let i = 0; i < chars.length; i++) {
      const ch = chars[i];
      if (ctx.measureText(line + ch).width > maxW && line) {
        if (NO_LINE_START.has(ch) && line.length > 1) { const c = line.slice(-1); lines.push(line.slice(0, -1)); line = c + ch; }
        else { lines.push(line); line = ch; }
      } else line += ch;
    }
    if (line) lines.push(line);
    if (lines.length >= 2) {
      const last = Array.from(lines[lines.length - 1]), prev = Array.from(lines[lines.length - 2]);
      if (last.length <= 3 && prev.length >= 5) {
        const move = Math.min(3, Math.floor((prev.length - last.length) / 2));
        if (move > 0) {
          lines[lines.length - 2] = prev.slice(0, prev.length - move).join('');
          lines[lines.length - 1] = prev.slice(prev.length - move).join('') + last.join('');
        }
      }
    }
    return lines;
  }

  function wrapEnglishLines(ctx, text, maxW) {
    const words = String(text || '').split(/\s+/).filter(Boolean), lines = [];
    let el = '';
    for (const w of words) {
      if (ctx.measureText(el + ' ' + w).width > maxW && el) { lines.push(el); el = w; }
      else el = el ? el + ' ' + w : w;
    }
    if (el) lines.push(el);
    if (lines.length >= 2) {
      const lw = lines[lines.length - 1].split(/\s+/), pw = lines[lines.length - 2].split(/\s+/);
      if (lw.length === 1 && pw.length >= 3) {
        lines[lines.length - 2] = pw.slice(0, -1).join(' ');
        lines[lines.length - 1] = pw[pw.length - 1] + ' ' + lw[0];
      }
    }
    return lines;
  }

  function exportQuotePosterPng(quote, backdrop) {
    const W = 1080, H = 1440, canvas = document.createElement('canvas');
    canvas.width = W; canvas.height = H;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    function finishDraw() {
      const grad = ctx.createLinearGradient(0, 0, 0, H);
      grad.addColorStop(0, 'rgba(8,14,16,0.62)'); grad.addColorStop(0.26, 'rgba(8,14,16,0.20)');
      grad.addColorStop(0.48, 'rgba(8,14,16,0.38)'); grad.addColorStop(0.68, 'rgba(8,14,16,0.76)');
      grad.addColorStop(1, 'rgba(8,14,16,0.92)');
      ctx.fillStyle = grad; ctx.fillRect(0, 0, W, H);
      ctx.fillStyle = 'rgba(255,255,255,0.92)'; ctx.font = '600 22px system-ui, "PingFang SC", sans-serif';
      ctx.textAlign = 'center'; ctx.fillText('L I V E   Y O U R   L I F E', W / 2, 108);
      ctx.fillStyle = '#FFFFFF'; ctx.font = '700 62px "STKaiti", "KaiTi", "Songti SC", "Noto Serif CJK SC", serif';
      ctx.shadowColor = 'rgba(0,0,0,0.58)'; ctx.shadowBlur = 22;
      const lines = wrapChineseLines(ctx, quote.zh || '', W - 190);
      const startY = H - 372 - (lines.length - 1) * 82;
      lines.forEach((txt, i) => ctx.fillText(txt, W / 2, startY + i * 86));
      ctx.shadowBlur = 10; ctx.fillStyle = 'rgba(241,245,249,0.90)'; ctx.font = 'italic 26px Georgia, "Times New Roman", serif';
      const enLines = wrapEnglishLines(ctx, quote.en || '', W - 210);
      enLines.slice(0, 4).forEach((txt, i) => ctx.fillText(txt, W / 2, startY + lines.length * 86 + 22 + i * 38, W - 180));
      ctx.shadowBlur = 0; ctx.strokeStyle = 'rgba(255,255,255,0.30)'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(100, H - 118); ctx.lineTo(W - 100, H - 118); ctx.stroke();
      ctx.fillStyle = 'rgba(241,245,249,0.88)'; ctx.font = '500 23px system-ui, "PingFang SC", sans-serif';
      ctx.textAlign = 'left'; ctx.fillText('— ' + (quote.author || '期末复习官'), 100, H - 68, 410);
      ctx.textAlign = 'right'; ctx.fillText((course.course || '期末复习总册') + ' · 每日一签', W - 100, H - 68, 440);
      const a = document.createElement('a'); a.download = `每日一签-${quote.id || 'poster'}.png`; a.href = canvas.toDataURL('image/png'); a.click();
      if (typeof notice === 'function') notice('已导出高清励志画报 PNG（1080×1440）');
    }
    if (backdrop && backdrop.dataUri) {
      const img = new Image();
      img.onload = () => {
        const s = Math.max(W / img.width, H / img.height);
        ctx.drawImage(img, (W - img.width * s) / 2, (H - img.height * s) / 2, img.width * s, img.height * s);
        finishDraw();
      };
      img.onerror = () => { ctx.fillStyle = '#14221C'; ctx.fillRect(0, 0, W, H); finishDraw(); };
      img.src = backdrop.dataUri;
    } else { ctx.fillStyle = '#14221C'; ctx.fillRect(0, 0, W, H); finishDraw(); }
  }

  function quoteSection() {
    const list = filteredQuotes(), quote = list[currentQuoteIdx % list.length] || FALLBACK_QUOTES[0], backdrop = pickBackdropForQuote(quote);
    if (!quoteExpanded) {
      const bar = node('section', '', 'quote-compact-bar'); bar.id = 'quote-compact-bar'; bar.setAttribute('aria-label', '每日一签');
      const txt = node('div', '', 'quote-compact-text');
      txt.append(node('span', '✦ 每日一签', 'quote-compact-tag'), node('span', quote.zh, 'quote-compact-zh'));
      const acts = node('div', '', 'quote-compact-actions');
      acts.append(
        button('换一签', () => { currentQuoteIdx = (currentQuoteIdx + 1) % list.length; triggerParticleDissolve(); if (typeof render === 'function') render(); }, { className: 'quote-pill-btn' }),
        button('展开画报', () => { quoteExpanded = true; if (typeof render === 'function') render(); }, { className: 'quote-pill-btn', id: 'expand-quote-studio' })
      );
      bar.append(txt, acts);
      return bar;
    }

    const wrap = node('section', '', 'quote-studio'); wrap.id = 'quote-studio'; wrap.setAttribute('aria-label', '每日一签励志画报');
    const favs = getFavorites(), isFav = favs.includes(quote.id);
    const stage = node('figure', '', 'quote-poster-stage'); stage.style.margin = '0';
    if (backdrop && backdrop.dataUri) {
      const img = document.createElement('img'); img.className = 'quote-poster-bg'; img.src = backdrop.dataUri; img.alt = backdrop.label || '励志画报氛围背景'; stage.append(img);
    }
    stage.append(node('div', '', 'quote-poster-scrim'));
    const top = node('div', '', 'quote-poster-top');
    top.append(node('span', 'LIVE YOUR LIFE'), node('span', (MOOD_LABELS[quote.mood] || 'DAILY') + ' · ' + quote.id.toUpperCase()));
    const body = node('div', '', 'quote-poster-body');
    body.append(node('p', quote.zh, 'quote-poster-zh'), node('p', quote.en || '', 'quote-poster-en'));
    const foot = node('figcaption', '', 'quote-poster-foot');
    foot.append(node('span', '— ' + (quote.author || '山谷集')), node('span', course.course || '期末复习总册'));
    stage.append(top, body, foot);

    const side = node('div', '', 'quote-studio-side');
    const head = node('div', '', 'quote-studio-head');
    head.append(node('div', 'DAILY RESONANCE · 离线画报', 'quote-eyebrow'), node('h2', '留一分钟喘口气，再继续推进'),
      node('p', `内置 ${bundle().quotes.length} 条精选双语金句，全程离线切换、收藏与 1080P PNG 导出。`));
    const moods = node('div', '', 'quote-moods');
    for (const [mKey, mName] of Object.entries(MOOD_LABELS)) {
      const mb = document.createElement('button'); mb.type = 'button'; mb.className = 'quote-mood-btn'; mb.textContent = mName;
      mb.setAttribute('aria-pressed', String(currentMood === mKey));
      mb.onclick = () => { currentMood = mKey; currentQuoteIdx = 0; triggerParticleDissolve(); if (typeof render === 'function') render(); };
      moods.append(mb);
    }
    const idxList = node('div', '', 'quote-index-list');
    for (const [num, title, desc, btn] of [
      ['01', '换一签灵感金句', `第 ${(currentQuoteIdx % list.length) + 1} / ${list.length} 签`, button('换一签', () => { currentQuoteIdx = (currentQuoteIdx + 1) % list.length; triggerParticleDissolve(); if (typeof render === 'function') render(); }, { className: 'quote-idx-btn primary' })],
      ['02', isFav ? '已收藏到本册金句库' : '收藏这句励志名言', '随本地进度与 WPS 直存保留', button(isFav ? '★ 已收藏' : '☆ 收藏', () => {
        const next = isFav ? favs.filter(x => x !== quote.id) : [...favs, quote.id].slice(-24);
        if (typeof change === 'function') change('preferences', 'favoriteQuotes', { value: next });
        if (typeof render === 'function') render();
      }, { className: 'quote-idx-btn' })],
      ['03', '保存高清画报 PNG', '纯前端离线 Canvas 1080×1440 绘制', button('导出海报 PNG', () => exportQuotePosterPng(quote, backdrop), { className: 'quote-idx-btn', id: 'export-quote-png' })]
    ]) {
      const r = node('div', '', 'quote-index-row'), meta = node('div', '', 'quote-idx-meta');
      meta.append(node('strong', title), node('span', desc));
      r.append(node('span', num, 'quote-idx-num'), meta, btn);
      idxList.append(r);
    }
    const favBar = node('div', '', 'quote-fav-bar');
    if (favs.length) {
      favBar.append(node('span', `收藏 (${favs.length})：`));
      for (const fid of favs.slice(-3).reverse()) {
        const fq = bundle().quotes.find(q => q.id === fid);
        if (fq) favBar.append(button(fq.zh, () => {
          currentMood = 'all'; const all = filteredQuotes(); const pos = all.findIndex(q => q.id === fid);
          if (pos >= 0) currentQuoteIdx = pos; if (typeof render === 'function') render();
        }, { className: 'quote-fav-chip' }));
      }
    }
    const hideBtn = button('收起画报', () => { quoteExpanded = false; if (typeof render === 'function') render(); }, { className: 'quiet' });
    hideBtn.style.marginInlineStart = 'auto'; hideBtn.style.minHeight = '30px'; hideBtn.style.fontSize = '.78rem';
    favBar.append(hideBtn);
    side.append(head, moods, idxList, favBar);
    wrap.append(stage, side);
    return wrap;
  }

  let cinemaRaf = 0;
  function ensureDepthIndicators() {
    let pill = document.getElementById('qimo-cinema-index');
    if (!pill) {
      pill = document.createElement('div'); pill.id = 'qimo-cinema-index'; pill.setAttribute('aria-hidden', 'true');
      pill.innerHTML = '<strong class="ci-cur">00</strong><span class="ci-sep">/</span><span class="ci-tot">00</span><span class="ci-bar"><i></i></span>';
      document.body.append(pill);
    }
    let gauge = document.getElementById('qimo-depth-gauge');
    if (!gauge) {
      gauge = document.createElement('div'); gauge.id = 'qimo-depth-gauge'; gauge.setAttribute('aria-hidden', 'true');
      gauge.innerHTML = '<i></i>'; document.body.append(gauge);
    }
    const chapters = (course.chapters || []).filter(c => !c.gallery);
    const total = Math.max(1, chapters.length);
    let idx = 0;
    if (typeof screen !== 'undefined' && screen === 'study' && typeof chapterId !== 'undefined') {
      const pos = chapters.findIndex(c => c.id === chapterId);
      idx = pos >= 0 ? pos + 1 : 1;
    }
    pill.querySelector('.ci-cur').textContent = String(idx).padStart(2, '0');
    pill.querySelector('.ci-tot').textContent = String(total).padStart(2, '0');
    const docH = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    const pct = Math.min(100, Math.max(0, Math.round(window.scrollY * 100 / docH)));
    pill.style.setProperty('--ci-pct', pct + '%');
    gauge.style.setProperty('--ci-pct', pct + '%');
  }
  window.addEventListener('scroll', () => {
    if (cinemaRaf) return;
    cinemaRaf = requestAnimationFrame(() => { cinemaRaf = 0; ensureDepthIndicators(); });
  }, { passive: true });

  function bindGuideShotZoom() {
    for (const btn of document.querySelectorAll('.guide-shot-btn')) {
      btn.onclick = () => {
        const img = btn.querySelector('img');
        const cap = btn.querySelector('.guide-shot-cap')?.textContent || img?.alt || '使用说明截图';
        const dlg = document.getElementById('lightbox'), li = document.getElementById('light-image'), lc = document.getElementById('light-caption');
        if (dlg && li && img?.src) { li.src = img.src; li.alt = cap; if (lc) lc.textContent = cap; if (!dlg.open) dlg.showModal(); }
      };
    }
  }

  if (typeof panels === 'object' && panels && typeof panels.overview === 'function') {
    const origOverview = panels.overview;
    panels.overview = function v62Overview(root) {
      applyDisciplineTheme();
      origOverview(root);
      const modulesNav = root.querySelector('.primary-modules');
      const tarotCard = typeof window.__QIMO_TAROT_OVERVIEW_CARD__ === 'function' ? window.__QIMO_TAROT_OVERVIEW_CARD__() : null;
      const qs = quoteSection();
      const insertAfter = modulesNav && modulesNav.nextSibling ? modulesNav.nextSibling : null;
      if (tarotCard) {
        if (insertAfter) root.insertBefore(tarotCard, insertAfter);
        else root.append(tarotCard);
      }
      if (insertAfter) root.insertBefore(qs, insertAfter);
      else root.append(qs);
      ensureDepthIndicators();
    };
  }

  if (typeof render === 'function') {
    const origRender = render;
    window.render = function v62Render() {
      applyDisciplineTheme();
      origRender();
      decorateEditorialHeaders();
      upgradeChromeArtIcons();
      ensureDepthIndicators();
      bindGuideShotZoom();
      const activeNav = document.querySelector('#sidebar [aria-current="page"]');
      if (activeNav && typeof activeNav.scrollIntoView === 'function') {
        activeNav.scrollIntoView({ block: 'nearest' });
      }
    };
  }

  let transitionToken = 0;
  let activeTransition = null;
  let lastResizeAt = 0;
  window.addEventListener('resize', () => { lastResizeAt = Date.now(); }, { passive: true });
  if (typeof selectPage === 'function') {
    const origSelectPage = selectPage;
    window.selectPage = function v61SelectPage(name, opts) {
      triggerParticleDissolve();
      const petDock = document.getElementById('starpet-dock');
      const petQ = document.getElementById('starpet-quest-list');
      if (petDock && (!petQ || petQ.hidden)) petDock.classList.remove('bubble-open');
      const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
      const contentEl = document.getElementById('content');
      const skipVt = !document.startViewTransition || reduced || !motion3dEnabled() || !contentEl || name === 'guide' || (Date.now() - lastResizeAt < 260);
      if (activeTransition) {
        try { activeTransition.skipTransition && activeTransition.skipTransition(); } catch {}
        activeTransition = null;
      }
      if (skipVt) {
        if (contentEl) contentEl.style.viewTransitionName = '';
        origSelectPage(name, opts);
        return;
      }
      const myToken = ++transitionToken;
      contentEl.style.viewTransitionName = 'qimo-stage';
      const fallbackTimer = setTimeout(() => { if (myToken === transitionToken) contentEl.style.viewTransitionName = ''; }, 650);
      let transition = null;
      try {
        transition = document.startViewTransition(() => { origSelectPage(name, opts); });
      } catch {
        clearTimeout(fallbackTimer);
        contentEl.style.viewTransitionName = '';
        origSelectPage(name, opts);
        return;
      }
      activeTransition = transition;
      transition.ready.catch(() => {});
      transition.updateCallbackDone.catch(() => {});
      transition.finished.catch(() => {}).finally(() => {
        clearTimeout(fallbackTimer);
        if (activeTransition === transition) activeTransition = null;
        if (myToken !== transitionToken) return;
        contentEl.style.viewTransitionName = '';
        if (!opts || opts.focus !== false) {
          const anchor = opts?.point ? document.getElementById(opts.point) : null;
          const target = anchor || document.querySelector('#content h1');
          if (target) {
            if (typeof focusNavigation === 'function') focusNavigation(target);
            else { if (!target.hasAttribute('tabindex')) target.tabIndex = -1; target.focus({ preventScroll: true }); }
          }
        }
      });
    };
  }

  document.addEventListener('click', (e) => {
    const t = e.target?.closest?.('#theme,.flashcard,#flip-card,#next-card');
    if (t) { triggerParticleDissolve(); if (t.id === 'theme') setTimeout(() => { ensureAmbientBackdrop(); upgradeChromeArtIcons(); }, 30); }
  });

  applyDisciplineTheme();
  upgradeChromeArtIcons();
  if (document.querySelector('#content[data-screen=overview] .hero.study-entry:not(.editorial-hero)') && typeof render === 'function') render();
})();
"""


def theme_css():
    return CSS


def theme_js():
    return JS


def theme_hero_html(data=None):
    return ""


def theme_quote_card_html(data=None):
    return ""
