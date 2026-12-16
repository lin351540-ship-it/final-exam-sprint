"""v7.1 Pluggable Appearance Studio:
- 28+1 Gradient Skins (AI Universe / Open-Source Official Palettes / Classic Anime Palettes / Anime Stories / Minimal Studio)
- 20+ Built-in Original Anime Companion Pets with Category Filter + Instant Search
- Unlimited Local Custom Anime Pet Importer (drop any PNG/JPG/WebP -> offline Canvas WebP -> persisted in localStorage & HTML state)
- Live Hero Torn-Paper Banner Sync (active pet appears on the Hero banner stage!)
100% offline, zero external assets, strict Hash-CSP compliant (zero static inline style attributes).
"""

BODY = """
<div id="appearance-studio-backdrop" class="app-studio-backdrop" hidden role="dialog" aria-modal="true" aria-label="外观工坊：皮肤渐变配色与二次元伴学桌宠">
  <div class="app-studio-modal">
    <header class="app-studio-head">
      <div class="app-studio-title-wrap">
        <span class="app-studio-eyebrow">APPEARANCE STUDIO · V7.1 UNIVERSAL</span>
        <h2 class="app-studio-title">皮肤渐变库 × 二次元伴学桌宠宇宙</h2>
      </div>
      <div class="app-studio-head-acts">
        <button type="button" id="app-studio-mode-btn" class="app-studio-pill-btn">切换日/夜</button>
        <button type="button" id="app-studio-close" class="app-studio-close" aria-label="关闭外观工坊">✕</button>
      </div>
    </header>
    <div class="app-studio-tabs" role="tablist">
      <button type="button" class="app-studio-tab" data-astab="skins" role="tab" aria-selected="true">🎨 真实渐变皮肤库</button>
      <button type="button" class="app-studio-tab" data-astab="pets" role="tab" aria-selected="false">🐾 二次元桌宠宇宙</button>
      <label class="app-studio-link-toggle" title="切换皮肤时同步切换对应推荐桌宠">
        <input type="checkbox" id="app-studio-link-pet" checked />
        <span>皮肤联动推荐桌宠</span>
      </label>
    </div>
    <div id="app-studio-skin-pane" class="app-studio-pane">
      <div class="app-studio-filter-row">
        <div id="app-studio-cat-bar" class="app-studio-cat-bar" role="group" aria-label="皮肤分类"></div>
        <input type="search" id="app-studio-skin-search" class="app-studio-search" placeholder="搜皮肤：Catppuccin / 芙莉莲 / 大肥鱼…" aria-label="搜索皮肤" />
      </div>
      <div id="app-studio-skin-grid" class="app-studio-skin-grid"></div>
    </div>
    <div id="app-studio-pet-pane" class="app-studio-pane" hidden>
      <div class="app-studio-filter-row">
        <div id="app-studio-pet-cat-bar" class="app-studio-cat-bar" role="group" aria-label="桌宠分类"></div>
        <input type="search" id="app-studio-pet-search" class="app-studio-search" placeholder="搜角色：大肥鱼 / Ani / 芙莉莲 / 歌姬…" aria-label="搜索桌宠" />
      </div>
      <section class="app-custom-pet-box" aria-label="导入自定义二次元桌宠">
        <div class="app-custom-pet-head">
          <strong>➕ 导入我的自定义二次元桌宠（支持无限扩展）</strong>
          <span>选择本地任意 PNG/JPG/WebP 图片（推荐透明底），离线自动压缩为 WebP 并实时同步到桌宠与首页封面</span>
        </div>
        <div class="app-custom-pet-form">
          <input type="text" id="app-custom-pet-name" class="app-custom-input" placeholder="角色昵称（如：我的本命）" maxlength="16" />
          <input type="text" id="app-custom-pet-line" class="app-custom-input" placeholder="专属加油台词（选填）" maxlength="44" />
          <label class="app-custom-upload-btn" for="app-custom-pet-file">选择图片并添加</label>
          <input type="file" id="app-custom-pet-file" accept="image/png,image/webp,image/jpeg,image/gif" hidden />
        </div>
      </section>
      <div id="app-studio-pet-grid" class="app-studio-pet-grid"></div>
    </div>
  </div>
</div>
"""

CSS = r"""
/* ===== v7.1 Pluggable Appearance Studio (28+1 Skins + 20+ Pets + Unlimited Custom Importer) ===== */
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
.app-studio-filter-row{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px}
.app-studio-cat-bar{display:flex;flex-wrap:wrap;gap:6px}
.app-studio-cat-btn{
  min-height:30px;padding:4px 11px;border-radius:999px;border:1px solid var(--line);
  background:var(--sub);color:var(--ink-2);font:600 .76rem/1.2 var(--font-sans);cursor:pointer;white-space:nowrap;
}
.app-studio-cat-btn[aria-pressed=true]{
  background:var(--wash);color:var(--accent);border-color:color-mix(in srgb,var(--accent) 44%,var(--line));
}
.app-studio-search{
  min-width:190px;max-width:260px;flex:1;min-height:32px;padding:4px 12px;border-radius:999px;
  border:1px solid var(--line);background:var(--surface);color:var(--ink);font:500 .8rem/1.2 var(--font-sans);
}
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
.app-skin-name-row{display:flex;align-items:center;justify-content:space-between;gap:6px}
.app-skin-name{font:750 .92rem/1.25 var(--font-sans);color:var(--ink)}
.app-skin-check{font:700 .76rem/1 var(--font-sans);color:var(--accent);white-space:nowrap}
.app-skin-en{font:600 .7rem/1.2 var(--font-sans);color:var(--muted);letter-spacing:.03em}
.app-skin-tag{font:450 .74rem/1.42 var(--font-sans);color:var(--ink-2)}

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
.app-pet-name{font:750 .9rem/1.2 var(--font-sans);color:var(--ink)}
.app-pet-role{
  font:650 .7rem/1.2 var(--font-sans);padding:2px 8px;border-radius:999px;
  background:var(--wash);color:var(--accent);
}
.app-pet-desc{font:450 .73rem/1.42 var(--font-sans);color:var(--muted)}
@media (max-width:680px){
  .app-studio-modal{padding:14px;max-height:88vh;border-radius:20px}
  .app-studio-skin-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
  .app-studio-pet-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
  .app-studio-link-toggle{margin-inline-start:0;width:100%}
  .app-studio-search{max-width:none;width:100%}
}
"""

JS = r"""
(() => {
  const by = (id) => document.getElementById(id);
  const SKIN_LS = 'qimo_v7_skin';
  const PET_LS = 'qimo_v7_pet';
  const LINK_LS = 'qimo_v7_link_pet';
  const CUSTOM_PETS_LS = 'qimo_v7_custom_pets';

  const PET_CATS = [
    { id: 'all', name: '全部' },
    { id: 'ai', name: 'AI 娘宇宙' },
    { id: 'anime', name: '番剧名作' },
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
        { id: 'anime', name: '二次元物语' },
        { id: 'studio', name: '极简书房' }
      ],
      skins: Array.isArray(reg.skins) ? reg.skins : []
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

  function applySkin(skinId, persist = true) {
    const id = skinId || 'auto';
    if (id === 'auto') {
      document.documentElement.removeAttribute('data-skin');
    } else {
      document.documentElement.dataset.skin = id;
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
    if (announce && typeof window.__QIMO_PET_SAY__ === 'function') {
      const greets = chosen.lines?.greetings || [];
      const line = greets[0] || `${chosen.name} 已上岗，陪你一起拿下这一科！`;
      window.__QIMO_PET_SAY__('cheer', line, 4400);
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
        b.onclick = () => { activeCat = cat.id; renderStudio(); };
        catBar.append(b);
      }
    }

    const skinGrid = by('app-studio-skin-grid');
    if (skinGrid) {
      skinGrid.replaceChildren();
      const q = skinQuery.trim().toLowerCase();
      if (activeCat === 'all' && (!q || '跟随学科自动配色auto'.includes(q))) {
        const autoBtn = document.createElement('button');
        autoBtn.type = 'button';
        autoBtn.className = 'app-skin-card';
        autoBtn.setAttribute('aria-pressed', String(curSkin === 'auto'));
        const ban = node('div', '', 'app-skin-banner app-skin-banner-auto');
        ban.append(node('span', '默认智能', 'app-skin-badge'));
        const row = node('div', '', 'app-skin-name-row');
        row.append(node('span', '跟随学科自动配色', 'app-skin-name'), node('span', curSkin === 'auto' ? '✓ 使用中' : '', 'app-skin-check'));
        autoBtn.append(ban, row, node('div', 'Auto Discipline Palette · 8 Themes', 'app-skin-en'), node('div', '自动匹配本课所属 8 大学科专属出版色板与意境氛围', 'app-skin-tag'));
        autoBtn.onclick = () => { applySkin('auto', true); renderStudio(); };
        skinGrid.append(autoBtn);
      }
      const list = (activeCat === 'all' ? skins : skins.filter(s => s.category === activeCat)).filter(s => {
        if (!q) return true;
        return `${s.name} ${s.enName || ''} ${s.id} ${s.tagline || ''}`.toLowerCase().includes(q);
      });
      for (const skin of list) {
        const card = document.createElement('button');
        card.type = 'button';
        card.className = 'app-skin-card';
        card.dataset.skinPreview = skin.id;
        card.setAttribute('aria-pressed', String(curSkin === skin.id));
        const ban = node('div', '', 'app-skin-banner');
        const sw = Array.isArray(skin.swatches) ? skin.swatches : ['#38D0FF', '#2F7BFF', '#8B85FF'];
        ban.style.background = `linear-gradient(125deg, ${sw[0]} 0%, ${sw[1] || sw[0]} 52%, ${sw[2] || sw[1] || sw[0]} 100%)`;
        if (skin.badge) ban.append(node('span', skin.badge, 'app-skin-badge'));
        const row = node('div', '', 'app-skin-name-row');
        row.append(node('span', skin.name, 'app-skin-name'), node('span', curSkin === skin.id ? '✓ 使用中' : '', 'app-skin-check'));
        card.append(ban, row, node('div', skin.enName || skin.id, 'app-skin-en'), node('div', skin.tagline || '', 'app-skin-tag'));
        card.onclick = () => {
          applySkin(skin.id, true);
          const shouldLink = !linkCb || linkCb.checked;
          if (shouldLink && skin.recommendedPet && pets.some(p => p.id === skin.recommendedPet)) {
            applyPet(skin.recommendedPet, true, true);
          }
          renderStudio();
        };
        skinGrid.append(card);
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
        b.onclick = () => { activePetCat = cat.id; renderStudio(); };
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
      for (const pet of filteredPets) {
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
          del.onclick = (ev) => {
            ev.stopPropagation();
            const rest = loadCustomPets().filter(x => x.id !== pet.id);
            saveCustomPets(rest);
            if (curPet === pet.id) applyPet('lumina', true, false);
            renderStudio();
          };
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
          node('div', pet.tagline || '', 'app-pet-desc')
        );
        card.onclick = () => {
          applyPet(pet.id, true, true);
          renderStudio();
        };
        petGrid.append(card);
      }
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
        const ctx = canvas.getContext('2d');
        const scale = Math.min((size - 16) / Math.max(1, img.width), (size - 16) / Math.max(1, img.height));
        const dw = Math.round(img.width * scale), dh = Math.round(img.height * scale);
        ctx.drawImage(img, Math.round((size - dw) / 2), Math.round((size - dh) / 2), dw, dh);
        let uri = '';
        try { uri = canvas.toDataURL('image/webp', 0.86); } catch {}
        if (!uri || !uri.startsWith('data:image/')) uri = canvas.toDataURL('image/png');
        const nameInput = by('app-custom-pet-name');
        const lineInput = by('app-custom-pet-line');
        const rawName = (nameInput?.value || '').trim() || file.name.replace(/\.[^.]+$/, '').slice(0, 12) || '自定义桌宠';
        const customLine = (lineInput?.value || '').trim() || `${rawName} 已到位！今天这章我们稳稳拿下～`;
        const id = 'custom-' + Date.now().toString(36);
        const entry = {
          id, order: 500, category: 'custom', name: rawName, enName: 'Custom Companion',
          roleTag: '自定义导入', tagline: customLine, symbol: '★',
          lines: {
            greetings: [customLine],
            pokes: [customLine, `${rawName} 正在认真盯着你背书哦！`],
            study: ['稳住节奏，核心得分点一条一条过。'],
            cheer: ['干得漂亮，继续冲刺！'],
            celebrate: ['进度拉满，本命加持必过！']
          },
          sprites: { idle: uri, study: uri, cheer: uri, celebrate: uri }
        };
        const cur = loadCustomPets();
        cur.unshift(entry);
        saveCustomPets(cur);
        if (nameInput) nameInput.value = '';
        if (lineInput) lineInput.value = '';
        activePetCat = 'all';
        applyPet(id, true, true);
        renderStudio();
      };
      img.src = String(reader.result || '');
    };
    reader.readAsDataURL(file);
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
      btn.title = '切换 28+1 套真实渐变皮肤与 20+ 组二次元伴学桌宠（支持无限导入）';
      btn.onclick = () => openStudio('skins');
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
      if (cls) cls.onclick = closeStudio;
      const mBtn = by('app-studio-mode-btn');
      if (mBtn) mBtn.onclick = () => { by('theme')?.click(); setTimeout(syncHeroBannerPet, 40); };
      const linkCb = by('app-studio-link-pet');
      if (linkCb) linkCb.onchange = () => { try { localStorage.setItem(LINK_LS, linkCb.checked ? '1' : '0'); } catch {} };
      const sSearch = by('app-studio-skin-search');
      if (sSearch) sSearch.oninput = () => { skinQuery = sSearch.value; renderStudio(); };
      const pSearch = by('app-studio-pet-search');
      if (pSearch) pSearch.oninput = () => { petQuery = pSearch.value; renderStudio(); };
      const fileInput = by('app-custom-pet-file');
      if (fileInput) fileInput.onchange = () => {
        if (fileInput.files && fileInput.files[0]) {
          handleCustomPetUpload(fileInput.files[0]);
          fileInput.value = '';
        }
      };
      for (const tabBtn of bd.querySelectorAll('.app-studio-tab')) {
        tabBtn.onclick = () => openStudio(tabBtn.dataset.astab || 'skins');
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
