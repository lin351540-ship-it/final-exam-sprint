# Companion Pet Packs & AI Brand Badges — License & Provenance Audit

> **Repository License**: MIT License (`LICENSE`).
> Because the repository itself is distributed under MIT (which permits commercial use and unrestricted redistribution), **zero** copyrighted official character models or third-party `CC BY-NC-SA 4.0` / `CC BY-NC` fan illustrations may be committed into this repository.
> All third-party copyrighted or non-commercial AI-tan artworks are strictly separated into **Track 2** (`assets/pets/official_import_catalog.json` + `docs/AI_CHAN_SOURCES.md`) for personal, non-commercial local import via Appearance Studio or `scripts/pet_pack_builder.py`.

---

## 1. Track 1 — `assets/ai-badges/` (MIT Vector Brand Badges)

- **Source**: `lobehub/lobe-icons` (`packages/static-svg/icons/*.svg`)
- **License**: **MIT License** (see `assets/ai-badges/LICENSE`, Copyright © 2023 LobeHub)
- **Trademark Notice**: Underlying product logos and brand marks remain the trademarks of their respective AI organizations (DeepSeek, OpenAI, Anthropic, Google, xAI, Alibaba Qwen, Moonshot Kimi, ByteDance Doubao, Zhipu GLM, Baidu Wenxin, MiniMax, Tencent Hunyuan, Mistral, Meta, Microsoft, Perplexity, Anysphere Cursor, Manus, Cognition Devin). They are used solely for product identification in the offline Track-2 reference checklist.
- **Technical Sanitization**: Every SVG is stripped of XML comments, `<a href>` tags, and external links before base64 encoding (`data:image/svg+xml;base64,...`) in `scripts/pet_registry.py` (`build_ai_badges()`), ensuring full Hash-CSP and `quality_gate.py` compliance.

---

## 2. Track 1 — `assets/pets/` (21 Bundled RGBA WebP Packs)

All 21 bundled `256×256` RGBA WebP sprite packs were created specifically for this repository in v7.1 and audited in v7.2.

### 2.1 AI-Themed Inspired Packs (`category: "ai"`, 3 packs)

| ID | Display Name | `sourceType` | License | Provenance & Compliance Boundary |
| :--- | :--- | :--- | :--- | :--- |
| `deep-whale` | 深海大肥鱼 · 鲸鱼女仆 | `oss-community` | `MIT` | Repo v7.1 original stylized sprite inspired by the community DeepSeek whale-maid motif (Shangshanwuxing & ZipZipPipe). Not a redistribution of external `CC BY-NC-SA 4.0` reference sheets; see `docs/AI_CHAN_SOURCES.md#deepseek` for external sheets. |
| `grok-ani` | 黑曜叛逆 · 哥特萝莉 Ani | `oss-community` | `MIT` | Repo v7.1 original stylized gothic sprite aligned visually with xAI Ani (blonde twin-tails + black gothic dress), explicitly distinguished from the ZipZipPipe community blonde-vampire + bat-wing + X-axe fan design. See `docs/AI_CHAN_SOURCES.md#grok`. |
| `prism-twin` | 星辉哈基米 · 科技猫娘 | `oss-community` | `MIT` | Repo v7.1 original streetwear tech-neko sprite inspired by the Gemini-chan cyber-cat-ear + heterochromia community motif (distinct from ZipZipPipe's blue-purple star-dress sheet). See `docs/AI_CHAN_SOURCES.md#gemini`. |

### 2.2 Re-Anchored & Original Mascot OCs (`category: "mascot"`, 8 packs) {#original-mascots}

In v7.2, `amber-muse`, `emerald-core`, and `ojou-crimson` were audited and honestly moved out of `"category": "ai"` into `"category": "mascot"` (preserving their IDs for backwards compatibility) because their visual designs are original academy/secretary/ojou OCs rather than the canonical ZipZipPipe Claude-chan (bright orange hair + sunflower hairpin) or ChatGPT White Dragon-chan / OpenAI Dots.

| ID | Display Name | `sourceType` | License | Provenance |
| :--- | :--- | :--- | :--- | :--- |
| `lumina` | 星璃精灵 | `original-mascot` | `MIT` | Repo original mascot OC |
| `ojou-crimson` | 红绒大小姐 | `original-mascot` | `MIT` | Repo original tsundere ojou OC (re-anchored from `ai` to `mascot` in v7.2) |
| `amber-muse` | 琥珀圣女 · 书院学姐 | `original-mascot` | `MIT` | Repo original academy scholar OC (honestly re-anchored from `ai` to `mascot` in v7.2; canonical Claude-chan is in Track-2) |
| `emerald-core` | 青芒秘书 · 效率助手 | `original-mascot` | `MIT` | Repo original executive secretary OC (honestly re-anchored from `ai` to `mascot` in v7.2; canonical GPT White Dragon / Dots are in Track-2) |
| `mochi-cat` | 麻薯学霸猫 | `original-mascot` | `MIT` | Repo original mascot OC |
| `tomato-knight` | 番茄骑士 | `original-mascot` | `MIT` | Repo original mascot OC |
| `owl-scholar` | 墨羽猫头鹰 | `original-mascot` | `MIT` | Repo original mascot OC |
| `shiba-rocket` | 柴犬冲刺员 | `original-mascot` | `MIT` | Repo original mascot OC |

### 2.3 Anime Archetype Stylized Packs (`category: "anime"`, 10 packs) {#anime-archetypes}

All 10 anime-archetype companion packs are repo v7.1 stylized homage sprites (non-official original renders, not ripped game/anime assets or third-party illustrations):

| ID | Display Name | `sourceType` | License | Audio Preset |
| :--- | :--- | :--- | :--- | :--- |
| `frieren-mage` | 苍穹旅人 · 银发精灵法师 | `oss-community` | `MIT` | `elven-flute` |
| `violet-doll` | 自动手记 · 琥珀信使少女 | `oss-community` | `MIT` | `typewriter-bell` |
| `bocchi-rock` | 下北泽吉他 · 粉毛社恐娘 | `oss-community` | `MIT` | `rock-pluck` |
| `miku-diva` | 葱色歌姬 · 39 音律娘 | `oss-community` | `MIT` | `vocaloid-lead` |
| `anya-peanut` | 读心花生 · 学园萌妹 | `oss-community` | `MIT` | `stella-toy` |
| `twilight-comet` | 黄昏彗星 · 红绳少女 | `oss-community` | `MIT` | `comet-piano` |
| `lucy-netrunner` | 夜之城 · 霓虹净网少女 | `oss-community` | `MIT` | `cyber-fm` |
| `haori-slayer` | 碧黑棋盘 · 剑士学徒 | `oss-community` | `MIT` | `breath-taiko` |
| `eva-pilot` | 苍月机甲 · 冷系驾驶员 | `oss-community` | `MIT` | `mecha-chime` |
| `kitsune-miko` | 绯樱稻荷 · 白狐巫女 | `oss-community` | `MIT` | `koto-suzu` |

---

## 3. Track 2 — Local Non-Commercial Import Catalog (`official_import_catalog.json`)

The 18 personas in `assets/pets/official_import_catalog.json` contain **zero external URLs** and **zero binary images** inside the repository. Full source URLs and license details are documented in `docs/AI_CHAN_SOURCES.md`.
