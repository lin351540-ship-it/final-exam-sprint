"""v7.2 Pluggable Appearance Studio:
- 300+ Multi-Genre Gradient Skins (AI Universe / Open-Source Official Palettes / Classic Anime / Donghua / US-TV & Sci-Fi / Anime Stories / Minimal Studio) with paginated 48-per-batch rendering, live keyword search, and 🎲 手气换肤
- styleVariant-aware skin application (glass|editorial|cyber|ink|retro|minimal) with a full 'auto' reset (removes data-skin AND data-skin-style)
- 21+ Built-in Original Anime Companion Pets with Category Filter + Instant Search + per-character audio preview (window.__QIMO_AUDIO__.previewPet)
- Track-2 「全网热门 AI 娘考据导入清单」: MIT vector badges + 1-click local image import with performant <=256px downscale BEFORE index-pointer BFS white-background removal
- Unlimited Local Custom Anime Pet Importer (drop any PNG/JPG/WebP -> offline Canvas WebP -> persisted in localStorage & HTML state)
- Live Hero Torn-Paper Banner Sync (active pet appears on the Hero banner stage!)
100% offline, zero external assets, strict Hash-CSP compliant (zero static inline style attributes, zero http(s) URLs, zero inline onclick attributes, zero eval).
"""

BODY = """
<div id="appearance-studio-backdrop" class="app-studio-backdrop" hidden role="dialog" aria-modal="true" aria-label="外观工坊：皮肤渐变配色与二次元伴学桌宠">
  <div class="app-studio-modal">
    <header class="app-studio-head">
      <div class="app-studio-title-wrap">
        <span class="app-studio-eyebrow">APPEARANCE STUDIO · V7.3 UNIVERSAL</span>
        <h2 class="app-studio-title">皮肤渐变库 × 二次元伴学桌宠宇宙</h2>
      </div>
      <div class="app-studio-head-acts">
        <button type="button" id="app-studio-mode-btn" class="app-studio-pill-btn">切换日/夜</button>
        <button type="button" id="app-studio-close" class="app-studio-close" aria-label="关闭外观工坊">✕</button>
      </div>
    </header>
    <div class="app-studio-tabs" role="tablist">
      <button type="button" class="app-studio-tab" data-astab="skins" role="tab" aria-selected="true">🎨 多题材渐变皮肤库</button>
      <button type="button" class="app-studio-tab" data-astab="pets" role="tab" aria-selected="false">🐾 二次元桌宠宇宙</button>
      <label class="app-studio-link-toggle" title="切换皮肤时同步切换对应推荐桌宠">
        <input type="checkbox" id="app-studio-link-pet" checked />
        <span>皮肤联动推荐桌宠</span>
      </label>
    </div>
    <div id="app-studio-skin-pane" class="app-studio-pane">
      <div class="app-studio-filter-row">
        <div id="app-studio-cat-bar" class="app-studio-cat-bar" role="group" aria-label="皮肤分类"></div>
        <div class="app-studio-search-wrap">
          <button type="button" id="app-studio-lucky-btn" class="app-studio-lucky-btn" title="在当前筛选结果里随机换一套皮肤">🎲 手气换肤</button>
          <input type="search" id="app-studio-skin-search" class="app-studio-search" placeholder="搜皮肤：Catppuccin / 芙莉莲 / 大肥鱼…" aria-label="搜索皮肤" />
        </div>
      </div>
      <div id="app-studio-skin-grid" class="app-studio-skin-grid"></div>
      <div id="app-studio-skin-pager" class="app-studio-pager" role="group" aria-label="皮肤分页加载"></div>
    </div>
    <div id="app-studio-pet-pane" class="app-studio-pane" hidden>
      <div class="app-studio-filter-row">
        <div id="app-studio-pet-cat-bar" class="app-studio-cat-bar" role="group" aria-label="桌宠分类"></div>
        <div class="app-studio-search-wrap">
          <button type="button" id="app-studio-lucky-pet" class="app-studio-lucky-btn" title="从当前筛选的 260+ 角色中随机切换一位">🎲 手气换宠</button>
          <input type="search" id="app-studio-pet-search" class="app-studio-search" placeholder="搜角色：大肥鱼 / 芙莉莲 / 哪吒 / 毒师…" aria-label="搜索桌宠" />
        </div>
      </div>
      <section id="app-import-checklist" class="app-import-checklist" aria-label="全网热门 AI 娘考据导入清单">
        <div class="app-import-checklist-head">
          <div class="app-import-checklist-title">
            <strong>📋 全网热门 AI 娘考据导入清单（18+ 角色一键适配）</strong>
            <span>版权角色不内置进仓库：按考据卡自行保存图片后，用「选择本地图片并套用此角色」一键本地导入（自动去白底）。</span>
          </div>
          <button type="button" id="app-import-toggle-btn" class="app-studio-pill-btn" aria-expanded="false">展开清单</button>
        </div>
        <p id="app-import-policy" class="app-import-policy"></p>
        <div id="app-import-grid" class="app-import-grid" hidden></div>
      </section>
      <section class="app-custom-pet-box" aria-label="导入自定义二次元桌宠">
        <div class="app-custom-pet-head">
          <strong>➕ 导入我的自定义二次元桌宠（支持无限扩展）</strong>
          <span>选择本地任意 PNG/JPG/WebP 图片（推荐透明底），离线自动压缩为 WebP 并实时同步到桌宠与首页封面</span>
        </div>
        <div class="app-custom-pet-form">
          <input type="text" id="app-custom-pet-name" class="app-custom-input" placeholder="角色昵称（如：我的本命）" maxlength="16" />
          <input type="text" id="app-custom-pet-line" class="app-custom-input" placeholder="专属加油台词（选填）" maxlength="44" />
          <label class="app-custom-nobg-toggle" title="导入时自动泛洪去除图片边缘的纯白底色，生成透明 PNG/WebP">
            <input type="checkbox" id="app-custom-pet-nobg" checked />
            <span>自动去除纯白底色（透明化）</span>
          </label>
          <label class="app-custom-upload-btn" for="app-custom-pet-file">选择图片并添加</label>
          <input type="file" id="app-custom-pet-file" accept="image/png,image/webp,image/jpeg,image/gif" hidden />
        </div>
      </section>
      <div id="app-studio-pet-grid" class="app-studio-pet-grid"></div>
      <div id="app-studio-pet-pager" class="app-studio-pager"></div>
    </div>
  </div>
</div>
<div id="app-studio-toast" class="app-studio-toast" role="status" aria-live="polite" hidden></div>
"""

CSS = r"""
/* ===== v7.2 Pluggable Appearance Studio (300+ Skins paged + styleVariant sync + Track-2 checklist import + per-character audio preview) ===== */
.app-studio-trigger{
  display:inline-flex;align-items:center;gap:6px;
  min-height:34px;padding:4px 12px;border-radius:999px;
  border:1px solid color-mix(in srgb,var(--accent) 32%,var(--line));
  background:linear-gradient(120deg,color-mix(in srgb,var(--skin-grad-a) 16%,var(--surface)),color-mix(in srgb,var(--skin-grad-c) 16%,var(--surface)));
  color:var(--ink);font:650 .8rem/1.2 var(--font-sans);cursor:pointer;white-space:nowrap;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.72),0 4px 12px -6px rgba(15,23,42,.18);
  transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease;
}
.app-studio-trigger:hover{transform:translateY(-1px);border-color:var(--accent)}
:root[data-theme=dark] .app-studio-trigger{
  box-shadow:inset 0 1px 0 rgba(255,255,255,.16),0 6px 16px -8px rgba(0,0,0,.65);
}
.app-studio-backdrop{
  position:fixed;inset:0;z-index:160;
  background:rgba(8,11,20,.56);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);
  display:grid;place-items:center;padding:18px;
}
.app-studio-backdrop[hidden]{display:none!important}
.app-studio-modal{
  width:min(980px,100%);max-height:min(86vh,820px);
  display:flex;flex-direction:column;gap:12px;padding:18px 20px;border-radius:24px;
  background:color-mix(in srgb,var(--paper) 93%,transparent);
  border:1px solid color-mix(in srgb,var(--accent) 26%,var(--line));
  box-shadow:inset 0 1px 0 rgba(255,255,255,.75),0 28px 64px -20px rgba(8,12,24,.45);
  backdrop-filter:blur(28px) saturate(165%);-webkit-backdrop-filter:blur(28px) saturate(165%);
  overflow:hidden;
}
:root[data-theme=dark] .app-studio-modal{
  background:rgba(12,16,30,.95);
  border-color:rgba(160,195,255,.22);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.14),0 30px 72px -18px rgba(0,0,0,.82);
}
.app-studio-head{display:flex;align-items:center;justify-content:space-between;gap:12px}
.app-studio-title-wrap{display:grid;gap:2px}
.app-studio-eyebrow{
  font:700 .68rem/1.2 var(--font-sans);letter-spacing:.12em;text-transform:uppercase;
  background:linear-gradient(90deg,var(--skin-grad-a),var(--skin-grad-b),var(--skin-grad-c));
  -webkit-background-clip:text;background-clip:text;color:transparent;
}
.app-studio-title{margin:0;font:750 1.18rem/1.3 var(--font-serif);color:var(--ink)}
.app-studio-head-acts{display:flex;align-items:center;gap:8px}
.app-studio-pill-btn,.app-studio-close{
  min-height:34px;padding:4px 12px;border-radius:999px;border:1px solid var(--line);
  background:var(--surface);color:var(--ink);font:600 .8rem/1.2 var(--font-sans);cursor:pointer;
}
.app-studio-close{width:34px;padding:0;display:grid;place-items:center;font-size:.92rem}
.app-studio-tabs{
  display:flex;align-items:center;flex-wrap:wrap;gap:8px;
  padding-bottom:10px;border-bottom:1px solid var(--line);
}
.app-studio-tab{
  min-height:36px;padding:6px 14px;border-radius:999px;border:1px solid var(--line);
  background:var(--sub);color:var(--ink-2);font:650 .84rem/1.2 var(--font-sans);cursor:pointer;
  transition:all .18s ease;
}
.app-studio-tab[aria-selected=true]{
  background:linear-gradient(120deg,var(--skin-grad-a),var(--skin-grad-b));
  color:#ffffff;border-color:transparent;
  box-shadow:0 6px 18px -8px color-mix(in srgb,var(--skin-grad-b) 70%,transparent);
}
.app-studio-link-toggle{
  margin-inline-start:auto;display:inline-flex;align-items:center;gap:6px;
  font:600 .8rem/1.2 var(--font-sans);color:var(--muted);cursor:pointer;user-select:none;
}
.app-studio-pane{overflow-y:auto;padding-right:4px;display:grid;gap:12px;align-content:start}
.app-studio-pane[hidden]{display:none!important}
.app-studio-filter-row{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px}
.app-studio-cat-bar{display:flex;flex-wrap:wrap;gap:6px;flex:1 1 560px;min-width:0}
.app-studio-cat-btn{
  min-height:30px;padding:4px 11px;border-radius:999px;border:1px solid var(--line);
  background:var(--sub);color:var(--ink-2);font:600 .76rem/1.2 var(--font-sans);cursor:pointer;white-space:nowrap;
}
.app-studio-cat-btn[aria-pressed=true]{
  background:var(--wash);color:var(--accent);border-color:color-mix(in srgb,var(--accent) 44%,var(--line));
}
.app-studio-search-wrap{display:flex;align-items:center;gap:8px;flex:1 0 320px;justify-content:flex-end;min-width:min(100%,320px)}
.app-studio-lucky-btn{
  min-height:32px;padding:4px 12px;border-radius:999px;flex:none;cursor:pointer;white-space:nowrap;
  border:1px solid color-mix(in srgb,var(--accent) 40%,var(--line));
  background:linear-gradient(120deg,color-mix(in srgb,var(--skin-grad-a) 20%,var(--surface)),color-mix(in srgb,var(--skin-grad-c) 20%,var(--surface)));
  color:var(--ink);font:700 .78rem/1.2 var(--font-sans);
}
.app-studio-lucky-btn:hover{border-color:var(--accent);transform:translateY(-1px)}
.app-studio-search{
  min-width:210px;max-width:320px;flex:1 1 210px;min-height:32px;padding:4px 12px;border-radius:999px;
  border:1px solid var(--line);background:var(--surface);color:var(--ink);font:500 .8rem/1.2 var(--font-sans);
}
.app-studio-pager{display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:8px;min-height:0}
.app-studio-pager:empty{display:none}
.app-pager-btn{
  min-height:34px;padding:5px 16px;border-radius:999px;cursor:pointer;
  border:1px solid color-mix(in srgb,var(--accent) 42%,var(--line));
  background:var(--surface);color:var(--accent);font:700 .8rem/1.2 var(--font-sans);
}
.app-pager-btn:hover{background:var(--wash)}
.app-pager-note{font:600 .76rem/1.2 var(--font-sans);color:var(--muted)}
.app-studio-skin-grid{
  display:grid;grid-template-columns:repeat(auto-fill,minmax(204px,1fr));gap:11px;
}
.app-skin-card{
  position:relative;display:grid;gap:7px;padding:12px;border-radius:16px;text-align:left;cursor:pointer;
  border:1.5px solid var(--line);background:var(--theme-surface-glass,var(--surface));
  transition:transform .22s ease,border-color .2s ease,box-shadow .22s ease;
}
.app-skin-card:hover{transform:translateY(-2px);border-color:var(--accent)}
.app-skin-card[aria-pressed=true]{
  border-color:var(--accent);
  box-shadow:0 0 0 2px color-mix(in srgb,var(--accent) 26%,transparent),0 12px 24px -14px rgba(15,23,42,.32);
}
.app-skin-banner{
  height:44px;border-radius:11px;position:relative;overflow:hidden;
  border:1px solid rgba(255,255,255,.45);
}
.app-skin-banner-auto{
  background:linear-gradient(125deg,#2563EB 0%,#059669 48%,#B45309 100%);
}
.app-skin-badge{
  position:absolute;top:6px;right:7px;padding:1px 7px;border-radius:999px;
  font:700 .66rem/1.3 var(--font-sans);background:rgba(10,14,26,.54);color:#fff;
  backdrop-filter:blur(8px);
}
.app-skin-style-chip{
  position:absolute;bottom:6px;left:7px;padding:1px 7px;border-radius:999px;
  font:700 .6rem/1.3 var(--font-sans);letter-spacing:.06em;text-transform:uppercase;
  background:rgba(10,14,26,.42);color:#fff;backdrop-filter:blur(8px);
}
.app-skin-name-row{display:flex;align-items:center;justify-content:space-between;gap:6px}
.app-skin-name{font:750 .92rem/1.25 var(--font-sans);color:var(--ink)}
.app-skin-check{font:700 .76rem/1 var(--font-sans);color:var(--accent);white-space:nowrap}
.app-skin-en{font:600 .7rem/1.2 var(--font-sans);color:var(--muted);letter-spacing:.03em}
.app-skin-tag{font:450 .74rem/1.42 var(--font-sans);color:var(--ink-2)}

.app-import-checklist{
  display:grid;gap:8px;padding:12px 14px;border-radius:16px;
  border:1px solid color-mix(in srgb,var(--accent) 26%,var(--line));
  background:color-mix(in srgb,var(--wash) 40%,var(--surface));
}
.app-import-checklist-head{display:flex;align-items:flex-start;justify-content:space-between;gap:10px}
.app-import-checklist-title{display:grid;gap:2px;min-width:0}
.app-import-checklist-title strong{font:750 .86rem/1.3 var(--font-sans);color:var(--ink)}
.app-import-checklist-title span{font:450 .74rem/1.4 var(--font-sans);color:var(--muted)}
.app-import-policy{margin:0;font:450 .72rem/1.4 var(--font-sans);color:var(--muted)}
.app-import-policy:empty{display:none}
.app-import-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}
.app-import-card{
  display:grid;gap:6px;padding:11px 12px;border-radius:14px;align-content:start;
  border:1px solid var(--line);background:var(--theme-surface-glass,var(--surface));
}
.app-import-card-top{display:flex;align-items:center;gap:8px;min-width:0}
.app-import-badge{width:26px;height:26px;flex:none;border-radius:7px;object-fit:contain;background:var(--surface);padding:2px}
.app-import-badge-fallback{
  width:26px;height:26px;flex:none;border-radius:7px;display:grid;place-items:center;
  background:var(--wash);color:var(--accent);font:800 .8rem/1 var(--font-sans);
}
.app-import-card-name{font:750 .84rem/1.25 var(--font-sans);color:var(--ink);overflow-wrap:anywhere}
.app-import-card-brand{font:600 .7rem/1.2 var(--font-sans);color:var(--accent)}
.app-import-card-role{
  justify-self:start;font:650 .68rem/1.2 var(--font-sans);padding:2px 8px;border-radius:999px;
  background:var(--wash);color:var(--accent);
}
.app-import-line{font:450 .72rem/1.45 var(--font-sans);color:var(--ink-2);overflow-wrap:anywhere}
.app-import-line b{font:700 .7rem/1.4 var(--font-sans);color:var(--muted)}
.app-import-keywords{display:flex;flex-wrap:wrap;gap:4px}
.app-import-kw{
  font:500 .64rem/1.25 var(--font-sans);padding:2px 7px;border-radius:7px;
  background:color-mix(in srgb,var(--sub) 70%,transparent);color:var(--ink-2);
}
.app-import-license{font:italic 450 .68rem/1.4 var(--font-sans);color:var(--muted)}
.app-import-apply-btn{
  margin-top:2px;min-height:32px;padding:5px 12px;border-radius:10px;cursor:pointer;
  border:1px solid color-mix(in srgb,var(--accent) 46%,var(--line));
  background:linear-gradient(120deg,var(--skin-grad-a),var(--skin-grad-b));
  color:#fff;font:700 .76rem/1.2 var(--font-sans);
}
.app-import-apply-btn:hover{filter:brightness(1.06)}

.app-custom-pet-box{
  display:grid;gap:8px;padding:12px 14px;border-radius:16px;
  border:1px dashed color-mix(in srgb,var(--accent) 42%,var(--line));
  background:color-mix(in srgb,var(--wash) 52%,var(--surface));
}
.app-custom-pet-head{display:grid;gap:2px}
.app-custom-pet-head strong{font:750 .86rem/1.3 var(--font-sans);color:var(--ink)}
.app-custom-pet-head span{font:450 .74rem/1.4 var(--font-sans);color:var(--muted)}
.app-custom-pet-form{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.app-custom-input{
  flex:1;min-width:150px;min-height:34px;padding:5px 11px;border-radius:10px;
  border:1px solid var(--line);background:var(--surface);color:var(--ink);font:500 .8rem/1.2 var(--font-sans);
}
.app-custom-nobg-toggle{
  display:inline-flex;align-items:center;gap:6px;min-height:34px;padding:0 10px;border-radius:10px;
  border:1px solid var(--line);background:var(--surface);
  font:600 .76rem/1.2 var(--font-sans);color:var(--ink-2);cursor:pointer;user-select:none;
}
.app-custom-upload-btn{
  display:inline-flex;align-items:center;justify-content:center;
  min-height:34px;padding:5px 14px;border-radius:10px;cursor:pointer;white-space:nowrap;
  background:linear-gradient(120deg,var(--skin-grad-a),var(--skin-grad-b));
  color:#fff;font:700 .8rem/1.2 var(--font-sans);
}

.app-studio-pet-grid{
  display:grid;grid-template-columns:repeat(auto-fill,minmax(168px,1fr));gap:11px;
}
.app-pet-card{
  position:relative;display:grid;justify-items:center;gap:6px;padding:12px 10px;border-radius:18px;text-align:center;cursor:pointer;
  border:1.5px solid var(--line);background:var(--theme-surface-glass,var(--surface));
  transition:transform .22s ease,border-color .2s ease,box-shadow .22s ease;
}
.app-pet-card:hover{transform:translateY(-3px);border-color:var(--accent)}
.app-pet-card[aria-pressed=true]{
  border-color:var(--accent);
  box-shadow:0 0 0 2px color-mix(in srgb,var(--accent) 26%,transparent),0 14px 26px -14px rgba(15,23,42,.34);
}
.app-pet-del{
  position:absolute;top:6px;right:6px;width:22px;height:22px;min-height:22px;padding:0;
  border-radius:50%;border:1px solid var(--line);background:var(--surface);color:var(--muted);
  font-size:.7rem;display:grid;place-items:center;cursor:pointer;
}
.app-pet-del:hover{color:#dc2626;border-color:#dc2626}
.app-pet-thumb{
  width:96px;height:96px;display:grid;place-items:center;border-radius:50%;
  background:radial-gradient(circle,color-mix(in srgb,var(--accent) 16%,transparent),transparent 72%);
}
.app-pet-thumb img{width:88px;height:88px;object-fit:contain;display:block;filter:drop-shadow(0 8px 14px rgba(15,23,42,.22))}
.app-pet-name{font:750 .85rem/1.25 var(--font-sans);color:var(--ink);letter-spacing:-.01em}
.app-pet-role{
  font:650 .7rem/1.2 var(--font-sans);padding:2px 8px;border-radius:999px;
  background:var(--wash);color:var(--accent);
}
.app-pet-desc{font:450 .73rem/1.42 var(--font-sans);color:var(--muted)}
.app-pet-sfx-hint{font:500 .66rem/1.2 var(--font-sans);color:var(--muted)}
.app-studio-toast{
  position:fixed;left:50%;bottom:96px;transform:translateX(-50%) translateY(8px);z-index:190;
  max-width:min(560px,calc(100vw - 32px));padding:10px 18px;border-radius:14px;
  background:rgba(12,16,30,.94);color:#f4f7ff;font:650 .82rem/1.5 var(--font-sans);
  border:1px solid rgba(160,195,255,.34);box-shadow:0 18px 40px -16px rgba(0,0,0,.7);
  opacity:0;pointer-events:none;transition:opacity .22s ease,transform .22s ease;
  text-align:center;overflow-wrap:anywhere;
}
.app-studio-toast.is-show{opacity:1;transform:translateX(-50%) translateY(0)}
.app-studio-toast[hidden]{display:none!important}
@media (max-width:680px){
  .app-studio-modal{padding:14px;max-height:88vh;border-radius:20px}
  .app-studio-skin-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
  .app-studio-pet-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
  .app-import-grid{grid-template-columns:minmax(0,1fr);gap:8px}
  .app-studio-link-toggle{margin-inline-start:0;width:100%}
  .app-studio-search{max-width:none;width:100%}
  .app-studio-search-wrap{width:100%;justify-content:space-between}
  .app-studio-toast{bottom:132px}
}
"""

JS = r"""
(() => {
  const by = (id) => document.getElementById(id);
  const SKIN_LS = 'qimo_v7_skin';
  const PET_LS = 'qimo_v7_pet';
  const LINK_LS = 'qimo_v7_link_pet';
  const NOBG_LS = 'qimo_v7_pet_nobg';
  const CUSTOM_PETS_LS = 'qimo_v7_custom_pets';
  const PAGE_STEP = 48;

  const PET_CATS = [
    { id: 'all', name: '全部' },
    { id: 'ai', name: 'AI 娘宇宙' },
    { id: 'anime', name: '日漫经典' },
    { id: 'donghua', name: '国漫风华' },
    { id: 'us_tv', name: '美剧科幻' },
    { id: 'mascot', name: '萌宠书房' },
    { id: 'custom', name: '我的自定义' }
  ];

  function getBundle() {
    return window.__QIMO_THEME_BUNDLE__ || course?.themeBundle || {};
  }
  function getSkinsCatalog() {
    const reg = getBundle().skins || {};
    return {
      categories: Array.isArray(reg.categories) && reg.categories.length ? reg.categories : [
        { id: 'all', name: '全部' },
        { id: 'ai', name: 'AI 宇宙' },
        { id: 'opensource', name: '开源名作' },
        { id: 'anime_classic', name: '番剧美学' },
        { id: 'donghua', name: '国漫风华' },
        { id: 'us_tv', name: '美剧科幻' },
        { id: 'anime', name: '二次元物语' },
        { id: 'studio', name: '极简书房' }
      ],
      skins: Array.isArray(reg.skins) ? reg.skins : []
    };
  }
  function getImportCatalog() {
    const b = getBundle();
    const cat = b.importCatalog || {};
    return {
      entries: Array.isArray(cat.entries) ? cat.entries : [],
      licensePolicy: typeof cat.licensePolicy === 'string' ? cat.licensePolicy : '',
      badges: (b.aiBadges && typeof b.aiBadges === 'object') ? b.aiBadges : {}
    };
  }
  function loadCustomPets() {
    const fromState = state?.preferences?.customPets?.value;
    if (Array.isArray(fromState) && fromState.length) return fromState;
    try {
      const parsed = JSON.parse(localStorage.getItem(CUSTOM_PETS_LS) || '[]');
      return Array.isArray(parsed) ? parsed : [];
    } catch { return []; }
  }
  function saveCustomPets(list) {
    const safe = list.slice(0, 60);
    try { localStorage.setItem(CUSTOM_PETS_LS, JSON.stringify(safe)); } catch {}
    if (typeof change === 'function') {
      try { change('preferences', 'customPets', { value: safe }); } catch {}
    }
  }
  function getPetsCatalog() {
    const builtIn = Array.isArray(getBundle().pets) ? getBundle().pets : [];
    const custom = loadCustomPets();
    return [...builtIn, ...custom];
  }

  function currentSkinId() {
    const saved = state?.preferences?.skin?.value;
    if (saved) return saved;
    try { return localStorage.getItem(SKIN_LS) || 'auto'; } catch { return 'auto'; }
  }
  function currentPetId() {
    const saved = state?.preferences?.pet?.value;
    if (saved) return saved;
    try {
      const v = localStorage.getItem(PET_LS);
      if (v) return v;
    } catch {}
    const pets = getPetsCatalog();
    return pets[0]?.id || 'lumina';
  }
  function getActivePet() {
    const pets = getPetsCatalog();
    const pid = currentPetId();
    return pets.find(p => p.id === pid) || pets[0] || null;
  }

  let toastTimer = 0;
  function toast(msg, ms = 4200) {
    const el = by('app-studio-toast');
    if (!el) { return; }
    el.textContent = msg;
    el.hidden = false;
    requestAnimationFrame(() => el.classList.add('is-show'));
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      el.classList.remove('is-show');
      setTimeout(() => { el.hidden = true; }, 260);
    }, ms);
  }
  window.__QIMO_STUDIO_TOAST__ = toast;

  function syncHeroBannerPet() {
    const img = by('ed-torn-pet-img');
    if (!img) return;
    const pet = getActivePet();
    if (!pet || !pet.sprites) return;
    const isDark = document.documentElement.dataset.theme === 'dark';
    const src = pet.sprites[isDark ? 'study' : 'cheer'] || pet.sprites.idle || '';
    if (src) {
      img.src = src;
      img.alt = `${pet.name} 封面立绘`;
    }
  }
  window.__QIMO_SYNC_HERO_PET__ = syncHeroBannerPet;

  function findSkin(id) {
    const { skins } = getSkinsCatalog();
    return skins.find(s => s.id === id) || null;
  }

  function applySkin(skinId, persist = true) {
    const id = skinId || 'auto';
    if (id === 'auto') {
      // A3 重置铁律：auto 必须同时清掉 data-skin 与 data-skin-style，绝不残留上一皮肤的版式覆盖
      document.documentElement.removeAttribute('data-skin');
      document.documentElement.removeAttribute('data-skin-style');
    } else {
      const skin = findSkin(id);
      document.documentElement.dataset.skin = id;
      document.documentElement.dataset.skinStyle = (skin && skin.styleVariant) || 'glass';
    }
    if (persist) {
      try { localStorage.setItem(SKIN_LS, id); } catch {}
      if (typeof setPreference === 'function') {
        try { setPreference('skin', id); } catch {}
      }
    }
    syncHeroBannerPet();
  }

  function applyPet(petId, persist = true, announce = false) {
    const pets = getPetsCatalog();
    const chosen = pets.find(p => p.id === petId) || pets[0];
    if (!chosen) return;
    document.documentElement.dataset.pet = chosen.id;
    if (persist) {
      try { localStorage.setItem(PET_LS, chosen.id); } catch {}
      if (typeof setPreference === 'function') {
        try { setPreference('pet', chosen.id); } catch {}
      }
    }
    syncHeroBannerPet();
    if (typeof window.__QIMO_SYNC_PET__ === 'function') {
      window.__QIMO_SYNC_PET__();
    }
    if (announce) {
      window.__QIMO_AUDIO__?.previewPet?.(chosen.id);
      if (typeof window.__QIMO_PET_SAY__ === 'function') {
        const greets = chosen.lines?.greetings || [];
        const line = greets[0] || `${chosen.name} 已上岗，陪你一起拿下这一科！`;
        window.__QIMO_PET_SAY__('cheer', line, 4400);
      }
    }
  }

  window.__QIMO_GET_ACTIVE_PET__ = getActivePet;
  window.__QIMO_APPLY_SKIN__ = (id) => { applySkin(id, true); renderStudio(); };
  window.__QIMO_APPLY_PET__ = (id) => { applyPet(id, true, true); renderStudio(); };

  let activeTab = 'skins';
  let activeCat = 'all';
  let activePetCat = 'all';
  let skinQuery = '';
  let petQuery = '';
  let skinPageCap = PAGE_STEP;
  let petPageCap = PAGE_STEP;
  let importExpanded = false;
  let pendingRefPreset = null;

  function skinMatches(s, q) {
    if (!q) return true;
    const hay = [
      s.name, s.enName || '', s.id,
      s.genre || '', s.badge || '', s.tagline || ''
    ].join(' ').toLowerCase();
    return hay.includes(q);
  }

  function filteredSkins() {
    const { skins } = getSkinsCatalog();
    const q = skinQuery.trim().toLowerCase();
    return (activeCat === 'all' ? skins : skins.filter(s => s.category === activeCat)).filter(s => skinMatches(s, q));
  }

  function renderStudio() {
    const { categories, skins } = getSkinsCatalog();
    const pets = getPetsCatalog();
    const curSkin = currentSkinId();
    const curPet = currentPetId();
    const linkCb = by('app-studio-link-pet');
    if (linkCb) {
      try {
        const stored = localStorage.getItem(LINK_LS);
        if (stored !== null) linkCb.checked = stored !== '0';
      } catch {}
    }

    const catBar = by('app-studio-cat-bar');
    if (catBar) {
      catBar.replaceChildren();
      for (const cat of categories) {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'app-studio-cat-btn';
        const cnt = cat.id === 'all' ? skins.length + 1 : skins.filter(s => s.category === cat.id).length;
        b.textContent = `${cat.name} (${cnt})`;
        b.setAttribute('aria-pressed', String(activeCat === cat.id));
        b.addEventListener('click', () => { activeCat = cat.id; skinPageCap = PAGE_STEP; renderStudio(); });
        catBar.append(b);
      }
    }

    const skinGrid = by('app-studio-skin-grid');
    if (skinGrid) {
      skinGrid.replaceChildren();
      const q = skinQuery.trim().toLowerCase();
      const showAuto = activeCat === 'all' && (!q || '跟随学科自动配色auto'.includes(q));
      const list = filteredSkins();
      if (showAuto) {
        const autoBtn = document.createElement('button');
        autoBtn.type = 'button';
        autoBtn.className = 'app-skin-card';
        autoBtn.setAttribute('aria-pressed', String(curSkin === 'auto'));
        const ban = node('div', '', 'app-skin-banner app-skin-banner-auto');
        ban.append(node('span', '默认智能', 'app-skin-badge'));
        const row = node('div', '', 'app-skin-name-row');
        row.append(node('span', '跟随学科自动配色', 'app-skin-name'), node('span', curSkin === 'auto' ? '✓ 使用中' : '', 'app-skin-check'));
        autoBtn.append(ban, row, node('div', 'Auto Discipline Palette · 8 Themes', 'app-skin-en'), node('div', '自动匹配本课所属 8 大学科专属出版色板与意境氛围', 'app-skin-tag'));
        autoBtn.addEventListener('click', () => { applySkin('auto', true); renderStudio(); });
        skinGrid.append(autoBtn);
      }
      // A2 高性能批量分页：每次只渲染前 skinPageCap 套（默认 48），300+ 皮肤下筛选与移动端仍然轻快
      const visible = list.slice(0, skinPageCap);
      for (const skin of visible) {
        const card = document.createElement('button');
        card.type = 'button';
        card.className = 'app-skin-card';
        card.dataset.skinPreview = skin.id;
        card.setAttribute('aria-pressed', String(curSkin === skin.id));
        const ban = node('div', '', 'app-skin-banner');
        const sw = Array.isArray(skin.swatches) ? skin.swatches : ['#38D0FF', '#2F7BFF', '#8B85FF'];
        ban.style.background = `linear-gradient(125deg, ${sw[0]} 0%, ${sw[1] || sw[0]} 52%, ${sw[2] || sw[1] || sw[0]} 100%)`;
        if (skin.badge) ban.append(node('span', skin.badge, 'app-skin-badge'));
        if (skin.styleVariant && skin.styleVariant !== 'glass') ban.append(node('span', skin.styleVariant, 'app-skin-style-chip'));
        const row = node('div', '', 'app-skin-name-row');
        row.append(node('span', skin.name, 'app-skin-name'), node('span', curSkin === skin.id ? '✓ 使用中' : '', 'app-skin-check'));
        card.append(ban, row, node('div', skin.enName || skin.id, 'app-skin-en'), node('div', skin.tagline || '', 'app-skin-tag'));
        card.addEventListener('click', () => {
          applySkin(skin.id, true);
          const shouldLink = !linkCb || linkCb.checked;
          if (shouldLink && skin.recommendedPet) {
            if (pets.some(p => p.id === skin.recommendedPet)) {
              applyPet(skin.recommendedPet, true, true);
            } else if (skin.recommendedPet.startsWith('ref-')) {
              toast('该皮肤推荐的官方/社区角色属于版权考据清单，可在「🐾 二次元桌宠宇宙」下方「考据导入清单」一键导入本地图片。');
            }
          }
          renderStudio();
        });
        skinGrid.append(card);
      }
    }

    const pager = by('app-studio-skin-pager');
    if (pager) {
      pager.replaceChildren();
      const list = filteredSkins();
      const shown = Math.min(skinPageCap, list.length);
      if (list.length > PAGE_STEP) {
        pager.append(node('span', `已显示 ${shown} / ${list.length} 套`, 'app-pager-note'));
        if (shown < list.length) {
          const more = document.createElement('button');
          more.type = 'button';
          more.className = 'app-pager-btn';
          more.textContent = `加载更多 (+${PAGE_STEP})`;
          more.addEventListener('click', () => { skinPageCap += PAGE_STEP; renderStudio(); });
          pager.append(more);
          const all = document.createElement('button');
          all.type = 'button';
          all.className = 'app-pager-btn';
          all.textContent = `显示全部 (${list.length})`;
          all.addEventListener('click', () => { skinPageCap = list.length; renderStudio(); });
          pager.append(all);
        }
      }
    }

    const petCatBar = by('app-studio-pet-cat-bar');
    if (petCatBar) {
      petCatBar.replaceChildren();
      for (const cat of PET_CATS) {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'app-studio-cat-btn';
        const cnt = cat.id === 'all' ? pets.length : pets.filter(p => (p.category || 'mascot') === cat.id).length;
        b.textContent = `${cat.name} (${cnt})`;
        b.setAttribute('aria-pressed', String(activePetCat === cat.id));
        b.addEventListener('click', () => { activePetCat = cat.id; petPageCap = PAGE_STEP; renderStudio(); });
        petCatBar.append(b);
      }
    }

    const petGrid = by('app-studio-pet-grid');
    if (petGrid) {
      petGrid.replaceChildren();
      const pq = petQuery.trim().toLowerCase();
      const filteredPets = pets.filter(p => {
        if (activePetCat !== 'all' && (p.category || 'mascot') !== activePetCat) return false;
        if (!pq) return true;
        return `${p.name} ${p.enName || ''} ${p.id} ${p.roleTag || ''} ${p.tagline || ''}`.toLowerCase().includes(pq);
      });
      const shownPets = filteredPets.slice(0, petPageCap);
      for (const pet of shownPets) {
        const card = document.createElement('button');
        card.type = 'button';
        card.className = 'app-pet-card';
        card.dataset.petOption = pet.id;
        card.setAttribute('aria-pressed', String(curPet === pet.id));
        if (pet.category === 'custom') {
          const del = document.createElement('span');
          del.className = 'app-pet-del';
          del.textContent = '✕';
          del.title = '移除该自定义桌宠';
          del.addEventListener('click', (ev) => {
            ev.stopPropagation();
            const rest = loadCustomPets().filter(x => x.id !== pet.id);
            saveCustomPets(rest);
            if (curPet === pet.id) applyPet('lumina', true, false);
            renderStudio();
          });
          card.append(del);
        }
        const th = node('div', '', 'app-pet-thumb');
        const img = document.createElement('img');
        img.src = pet.sprites?.idle || '';
        img.alt = pet.name;
        img.loading = 'lazy';
        th.append(img);
        card.append(
          th,
          node('div', `${pet.symbol || '✦'} ${pet.name}${curPet === pet.id ? ' ✓' : ''}`, 'app-pet-name'),
          node('span', pet.roleTag || '伴学伙伴', 'app-pet-role'),
          node('div', pet.tagline || '', 'app-pet-desc'),
          node('div', '🔊 点选试听专属音色', 'app-pet-sfx-hint')
        );
        card.addEventListener('click', () => {
          applyPet(pet.id, true, true);
          renderStudio();
        });
        petGrid.append(card);
      }
      const petPager = by('app-studio-pet-pager');
      if (petPager) {
        petPager.replaceChildren();
        if (filteredPets.length > PAGE_STEP) {
          petPager.append(node('span', `已展示 ${shownPets.length} / ${filteredPets.length} 位伴学角色`, 'app-pager-note'));
          if (shownPets.length < filteredPets.length) {
            const moreP = document.createElement('button');
            moreP.type = 'button';
            moreP.className = 'app-pager-btn';
            moreP.textContent = `加载更多 (+${PAGE_STEP})`;
            moreP.addEventListener('click', () => { petPageCap += PAGE_STEP; renderStudio(); });
            petPager.append(moreP);
            const allP = document.createElement('button');
            allP.type = 'button';
            allP.className = 'app-pager-btn';
            allP.textContent = `显示全部 (${filteredPets.length})`;
            allP.addEventListener('click', () => { petPageCap = filteredPets.length; renderStudio(); });
            petPager.append(allP);
          }
        }
      }
    }

    renderImportChecklist();
  }

  function renderImportChecklist() {
    const grid = by('app-import-grid');
    const toggle = by('app-import-toggle-btn');
    if (!grid || !toggle) return;
    const { entries, licensePolicy, badges } = getImportCatalog();
    const policy = by('app-import-policy');
    if (policy) policy.textContent = licensePolicy;
    toggle.textContent = importExpanded ? '收起清单' : `展开清单 (${entries.length})`;
    toggle.setAttribute('aria-expanded', String(importExpanded));
    grid.hidden = !importExpanded || !entries.length;
    if (!importExpanded) { grid.replaceChildren(); return; }
    grid.replaceChildren();
    for (const ref of entries) {
      const card = node('article', '', 'app-import-card');
      card.dataset.refImport = ref.id || '';
      const top = node('div', '', 'app-import-card-top');
      const badgeUri = badges[ref.badgeId] || '';
      if (badgeUri) {
        const badge = document.createElement('img');
        badge.className = 'app-import-badge';
        badge.src = badgeUri;
        badge.alt = `${ref.brandOrWork || ref.name} 官方品牌标（MIT）`;
        badge.loading = 'lazy';
        top.append(badge);
      } else {
        top.append(node('span', (ref.name || 'AI').trim().charAt(0).toUpperCase(), 'app-import-badge-fallback'));
      }
      const meta = node('div', '', 'app-import-card-meta');
      meta.append(node('div', ref.name || ref.id, 'app-import-card-name'));
      if (ref.brandOrWork) meta.append(node('div', ref.brandOrWork, 'app-import-card-brand'));
      top.append(meta);
      card.append(top);
      if (ref.roleTag) card.append(node('span', ref.roleTag, 'app-import-card-role'));
      if (ref.visualSummary) {
        const vs = node('p', '', 'app-import-line');
        vs.append(node('b', '形象考据：'), document.createTextNode(ref.visualSummary));
        card.append(vs);
      }
      const kws = Array.isArray(ref.searchKeywords) ? ref.searchKeywords : [];
      if (kws.length) {
        const kwRow = node('div', '', 'app-import-keywords');
        kwRow.append(node('b', '检索词：', 'app-import-line'));
        for (const kw of kws) kwRow.append(node('span', kw, 'app-import-kw'));
        card.append(kwRow);
      }
      if (ref.officialChannel) {
        const oc = node('p', '', 'app-import-line');
        oc.append(node('b', '出处渠道：'), document.createTextNode(ref.officialChannel));
        card.append(oc);
      }
      if (ref.licenseNotice) card.append(node('p', ref.licenseNotice, 'app-import-license'));
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'app-import-apply-btn';
      btn.textContent = '📁 选择本地图片并套用此角色';
      btn.addEventListener('click', () => {
        pendingRefPreset = ref;
        const nameInput = by('app-custom-pet-name');
        const lineInput = by('app-custom-pet-line');
        if (nameInput) nameInput.value = String(ref.name || '').slice(0, 16);
        if (lineInput) lineInput.value = String((ref.suggestedLines?.greetings || [])[0] || '').slice(0, 44);
        toast(`已就绪：请为「${ref.name || ref.id}」选择本地图片，导入时自动套用其推荐皮肤、台词与专属音色。`);
        by('app-custom-pet-file')?.click();
      });
      card.append(btn);
      grid.append(card);
    }
  }

  // A4 性能铁律：先等比缩放到 <=256×256 离屏 Canvas，缩放之后再执行边缘泛洪 BFS 去纯白底
  // （Int32Array 索引指针队列 head++，严禁 Array.shift()，3000×3000 高清图也不卡主线程）
  function floodRemoveWhite(imageData) {
    const { width: w, height: h, data } = imageData;
    const total = w * h;
    const visited = new Uint8Array(total);
    const queue = new Int32Array(total);
    let head = 0, tail = 0;
    const isWhite = (i) => data[i * 4] >= 242 && data[i * 4 + 1] >= 242 && data[i * 4 + 2] >= 242;
    const push = (idx) => {
      if (!visited[idx] && isWhite(idx)) { visited[idx] = 1; queue[tail++] = idx; }
    };
    for (let x = 0; x < w; x++) { push(x); push((h - 1) * w + x); }
    for (let y = 0; y < h; y++) { push(y * w); push(y * w + w - 1); }
    while (head < tail) {
      const idx = queue[head++];
      const x = idx % w;
      const y = (idx - x) / w;
      if (x > 0) push(idx - 1);
      if (x < w - 1) push(idx + 1);
      if (y > 0) push(idx - w);
      if (y < h - 1) push(idx + w);
    }
    for (let i = 0; i < total; i++) {
      if (visited[i]) data[i * 4 + 3] = 0;
    }
  }

  function handleCustomPetUpload(file) {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const img = new Image();
      img.onload = () => {
        const size = 256;
        const canvas = document.createElement('canvas');
        canvas.width = size; canvas.height = size;
        const ctx = canvas.getContext('2d', { willReadFrequently: true });
        const scale = Math.min(size / Math.max(1, img.width), size / Math.max(1, img.height), 1);
        const dw = Math.max(1, Math.round(img.width * scale)), dh = Math.max(1, Math.round(img.height * scale));
        ctx.drawImage(img, Math.round((size - dw) / 2), Math.round((size - dh) / 2), dw, dh);
        const nobgCb = by('app-custom-pet-nobg');
        const removeWhite = !nobgCb || nobgCb.checked;
        if (removeWhite) {
          try {
            const imgData = ctx.getImageData(0, 0, canvas.width, canvas.height);
            floodRemoveWhite(imgData);
            ctx.putImageData(imgData, 0, 0);
          } catch {}
        }
        let uri = '';
        try { uri = canvas.toDataURL('image/webp', 0.86); } catch {}
        if (!uri || !uri.startsWith('data:image/')) uri = canvas.toDataURL('image/png');
        const nameInput = by('app-custom-pet-name');
        const lineInput = by('app-custom-pet-line');
        const ref = pendingRefPreset;
        const rawName = (nameInput?.value || '').trim() || file.name.replace(/\.[^.]+$/, '').slice(0, 12) || '自定义桌宠';
        const customLine = (lineInput?.value || '').trim()
          || String((ref?.suggestedLines?.greetings || [])[0] || '')
          || `${rawName} 已到位！今天这章我们稳稳拿下～`;
        const id = (ref?.id ? ref.id + '-' : 'custom-') + Date.now().toString(36);
        const sug = ref?.suggestedLines || {};
        const entry = {
          id, order: 500, category: 'custom', name: rawName, enName: ref?.brandOrWork || 'Custom Companion',
          roleTag: ref?.roleTag || '自定义导入', tagline: customLine, symbol: '★',
          badgeId: ref?.badgeId || undefined,
          audioProfile: ref?.audioProfile || undefined,
          lines: {
            greetings: (sug.greetings?.length ? sug.greetings : [customLine]).slice(0, 6),
            pokes: (sug.pokes?.length ? sug.pokes : [customLine, `${rawName} 正在认真盯着你背书哦！`]).slice(0, 6),
            study: (sug.study?.length ? sug.study : ['稳住节奏，核心得分点一条一条过。']).slice(0, 6),
            cheer: (sug.cheer?.length ? sug.cheer : ['干得漂亮，继续冲刺！']).slice(0, 6),
            celebrate: (sug.celebrate?.length ? sug.celebrate : ['进度拉满，本命加持必过！']).slice(0, 6)
          },
          sprites: { idle: uri, study: uri, cheer: uri, celebrate: uri }
        };
        const cur = loadCustomPets();
        cur.unshift(entry);
        saveCustomPets(cur);
        if (nameInput) nameInput.value = '';
        if (lineInput) lineInput.value = '';
        const appliedRef = ref;
        pendingRefPreset = null;
        activePetCat = 'custom';
        applyPet(id, true, true);
        if (appliedRef?.recommendedSkin) {
          const { skins } = getSkinsCatalog();
          if (skins.some(s => s.id === appliedRef.recommendedSkin)) {
            applySkin(appliedRef.recommendedSkin, true);
            toast(`已套用考据角色「${rawName}」${removeWhite ? '（已自动去除纯白底）' : ''}，并联动其推荐皮肤。`);
            renderStudio();
            return;
          }
        }
        toast(`考据角色「${rawName}」导入成功${removeWhite ? '（已自动去除纯白底）' : ''}，已同步到首页封面与桌宠。`);
        renderStudio();
      };
      img.onerror = () => toast('这张图片读取失败，换一张 PNG/JPG/WebP 再试试。');
      img.src = String(reader.result || '');
    };
    reader.readAsDataURL(file);
  }

  function luckySkin() {
    const list = filteredSkins();
    if (!list.length) { toast('当前筛选下没有可选皮肤，换个关键词试试？'); return; }
    let pick = list[Math.floor(Math.random() * list.length)];
    if (list.length > 1 && pick.id === currentSkinId()) {
      pick = list[(list.indexOf(pick) + 1) % list.length];
    }
    applySkin(pick.id, true);
    const linkCb = by('app-studio-link-pet');
    if ((!linkCb || linkCb.checked) && pick.recommendedPet) {
      const pets = getPetsCatalog();
      if (pets.some(p => p.id === pick.recommendedPet)) applyPet(pick.recommendedPet, true, true);
    }
    toast(`🎲 手气不错！已换上「${pick.name || pick.id}」${pick.styleVariant && pick.styleVariant !== 'glass' ? ` · ${pick.styleVariant} 版式` : ''}`);
    renderStudio();
  }

  function luckyPet() {
    const pets = getPetsCatalog();
    const pq = petQuery.trim().toLowerCase();
    const list = pets.filter(p => {
      if (activePetCat !== 'all' && (p.category || 'mascot') !== activePetCat) return false;
      if (!pq) return true;
      return `${p.name} ${p.enName || ''} ${p.id} ${p.roleTag || ''} ${p.tagline || ''}`.toLowerCase().includes(pq);
    });
    if (!list.length) { toast('当前筛选下没有可选角色，换个分类试试？'); return; }
    let pick = list[Math.floor(Math.random() * list.length)];
    if (list.length > 1 && pick.id === currentPetId()) {
      pick = list[(list.indexOf(pick) + 1) % list.length];
    }
    applyPet(pick.id, true, true);
    const linkCb = by('app-studio-link-pet');
    if ((!linkCb || linkCb.checked) && pick.recommendedSkin) {
      const { skins } = getSkinsCatalog();
      if (skins.some(s => s.id === pick.recommendedSkin)) applySkin(pick.recommendedSkin, true);
    }
    toast(`🎲 召唤伙伴「${pick.name || pick.id}」上岗！`);
    renderStudio();
  }

  function openStudio(tab = 'skins') {
    const bd = by('appearance-studio-backdrop');
    if (!bd) return;
    activeTab = tab;
    for (const btn of bd.querySelectorAll('.app-studio-tab')) {
      btn.setAttribute('aria-selected', String(btn.dataset.astab === activeTab));
    }
    const sp = by('app-studio-skin-pane'), pp = by('app-studio-pet-pane');
    if (sp) sp.hidden = activeTab !== 'skins';
    if (pp) pp.hidden = activeTab !== 'pets';
    renderStudio();
    bd.hidden = false;
  }

  function closeStudio() {
    const bd = by('appearance-studio-backdrop');
    if (bd) bd.hidden = true;
  }

  window.__QIMO_OPEN_APPEARANCE_STUDIO__ = openStudio;

  function mountTriggers() {
    const bar = by('topbar');
    if (bar && !by('appearance-studio-btn')) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.id = 'appearance-studio-btn';
      btn.className = 'app-studio-trigger';
      btn.textContent = '🎨 皮肤与桌宠';
      btn.title = '切换 300+ 多题材真实渐变皮肤（番剧/国漫/美剧/开源/AI）× 双轨 AI 娘与二次元伴学桌宠，支持 Track-2 考据清单一键本地导入与每角色专属音色试听';
      btn.addEventListener('click', () => openStudio('skins'));
      const end = bar.querySelector('.bar-end') || bar;
      const themeBtn = by('theme');
      if (themeBtn && themeBtn.parentElement === end) {
        end.insertBefore(btn, themeBtn);
      } else {
        end.append(btn);
      }
    }
    const bd = by('appearance-studio-backdrop');
    if (bd && !bd.dataset.wired) {
      bd.dataset.wired = '1';
      bd.addEventListener('click', (e) => { if (e.target === bd) closeStudio(); });
      const cls = by('app-studio-close');
      if (cls) cls.addEventListener('click', closeStudio);
      const mBtn = by('app-studio-mode-btn');
      if (mBtn) mBtn.addEventListener('click', () => { by('theme')?.click(); setTimeout(syncHeroBannerPet, 40); });
      const linkCb = by('app-studio-link-pet');
      if (linkCb) linkCb.addEventListener('change', () => { try { localStorage.setItem(LINK_LS, linkCb.checked ? '1' : '0'); } catch {} });
      const nobgCb = by('app-custom-pet-nobg');
      if (nobgCb) {
        try {
          const stored = localStorage.getItem(NOBG_LS);
          if (stored !== null) nobgCb.checked = stored !== '0';
        } catch {}
        nobgCb.addEventListener('change', () => { try { localStorage.setItem(NOBG_LS, nobgCb.checked ? '1' : '0'); } catch {} });
      }
      const lucky = by('app-studio-lucky-btn');
      if (lucky) lucky.addEventListener('click', luckySkin);
      const luckyP = by('app-studio-lucky-pet');
      if (luckyP) luckyP.addEventListener('click', luckyPet);
      const impToggle = by('app-import-toggle-btn');
      if (impToggle) impToggle.addEventListener('click', () => { importExpanded = !importExpanded; renderImportChecklist(); });
      const sSearch = by('app-studio-skin-search');
      if (sSearch) sSearch.addEventListener('input', () => { skinQuery = sSearch.value; skinPageCap = PAGE_STEP; renderStudio(); });
      const pSearch = by('app-studio-pet-search');
      if (pSearch) pSearch.addEventListener('input', () => { petQuery = pSearch.value; petPageCap = PAGE_STEP; renderStudio(); });
      const fileInput = by('app-custom-pet-file');
      if (fileInput) fileInput.addEventListener('change', () => {
        if (fileInput.files && fileInput.files[0]) {
          handleCustomPetUpload(fileInput.files[0]);
          fileInput.value = '';
        }
      });
      for (const tabBtn of bd.querySelectorAll('.app-studio-tab')) {
        tabBtn.addEventListener('click', () => openStudio(tabBtn.dataset.astab || 'skins'));
      }
      document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !bd.hidden) closeStudio(); });
    }
  }

  new MutationObserver(syncHeroBannerPet).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  applySkin(currentSkinId(), false);
  applyPet(currentPetId(), false, false);
  mountTriggers();
})();
"""
