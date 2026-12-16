<div align="center">

# 🎓 Final Exam Sprint · 期末复习官 (Universal Agent Skill v7.3)

**一套全平台通用 AI Agent Skill，把任何大学课程的杂乱资料一键编译为「单文件离线液态玻璃复习总册 HTML」+「零 Android SDK 秒签可装 APK」+「高校标准 Word 试卷双册」**

[![Live Online Demo](https://img.shields.io/badge/Live_Demo-立即在线试玩_GitHub_Pages-FF4B8B?style=for-the-badge)](https://lin351540-ship-it.github.io/final-exam-sprint/)
[![Universal Agent Skill](https://img.shields.io/badge/Agent_Skill-Universal_v7.3-2563EB?style=for-the-badge)](./SKILL.md)
[![Zero-SDK APK](https://img.shields.io/badge/Android_APK-Zero_SDK_Pure_Python-059669?style=for-the-badge)](#zero-sdk-apk)
[![Skins & Pets](https://img.shields.io/badge/Skins_%26_Pets-378%2B1_Skins_%C3%97_261_Anime_Pets-7C3AED?style=for-the-badge)](#appearance-studio)
[![License: MIT](https://img.shields.io/badge/License-MIT-0F172A?style=for-the-badge)](./LICENSE)

[🌐 免安装在线试玩（GitHub Pages）](https://lin351540-ship-it.github.io/final-exam-sprint/) · [English Docs](./README_EN.md) · [3 步快速上手](./3步上手.md) · [Skill 规范](./SKILL.md) · [AI 娘考据来源](./docs/AI_CHAN_SOURCES.md) · [小丑牌交互拆解](./docs/DOUYIN_BALATRO_DISSECTION.md)

</div>

---

## ✨ v7.3 商业级二次元美术重铸与 261 人物大扩充亮点

- **⚔️ 商业级二次元手游美术资产 + 60fps Canvas 2D 真游戏动效引擎（`portal_game_fx.py`）**：
  - 对标《七圣召唤 × 崩坏：星穹铁道 × Balatro》，彻底告别粗糙 CSS 盒子！仓库内置 **20 张离线精绘 WebP 游戏美术切图**（仅 `670 KB`）：4 张 16:9 电影级舞台原画（魔导占星赌桌 / 双阵营浮空战场 / 浮空学园塔防棋盘 / 星穹奇境大厅）+ 星云烫金卡背 + R/SR/SSR 三阶鎏金金属卡框 + 4 座精绘 Q 版魔导防御塔 + 4 种 Q 版考点魔物 + 4 枚魔导勋章。
  - 独立 **60fps Canvas 2D 特效叠加层**：真实物理剑气斩击弧线、魔法光束弹道、暴击金星爆裂、物理抛物线跳字、屏幕顿帧微震、鼠标/触控 3D 立体全息倾斜反光（`.qfx-tilt-card`），以及**当前桌宠全屏奥义 Cut-in 闪现横幅**！
- **🐾 261 个实打实高清透明底二次元人物直嵌（日漫 × 国漫 × 美剧科幻 × AI 娘 × 开源书房）+ 本地社区拉取工具**：
  - 21 组旗舰 4 态完整帧 + **240 个全新高清透明底二次元伴学角色**（日漫 96 + 国漫风华 64 + 美剧美漫科幻 48 + 全系考据致敬 AI 娘 & 开源/书房拟人 32），采用单帧零重复编码 + 骨骼级四态动画，240 人总计仅增 `2.22 MB`！支持 7 分类筛选、48 条分页加载、实时搜索与 **🎲 手气换宠**。
  - 双轨合规同步保留：19 枚 MIT 矢量品牌标 + 18 组全网热门 AI 娘考据清单一键去白底导入 + 附带本机专用 `scripts/fetch_community_ai_chans.py`（个人本地从公开社区源一键拉取打包真实 AI 娘原图，绝不混入 MIT 公开仓）。

- **🤖 全平台通用 Agent Skill**：纯 Python 3.10+ 标准库、零第三方必需依赖，原生支持 **Claude Code / OpenAI Codex / Antigravity / Cursor / Windsurf / Hermes / OpenClaw / TeleAgent**。
- **📱 零 Android SDK / JDK 直出签名 APK**：内置纯 Python `pure_apk.py` 引擎（二进制 AXML Manifest 改写 + 4 字节对齐 + 本地 RSA-2048 X.509 v3 + **APK Signature Scheme v1 + v2 双重签名**），无 Android Studio/Java 也能 1 秒出包，装了原生 SDK 时自动优先调用原生工具链。
- **🎨 378+1 套多题材考据皮肤（日漫 × 国漫 × 美剧科幻 × AI × 开源 · 明暗双模 + 6 种版式变体）**：
  - **日漫经典（158 套）**：鬼灭、咒术、进击、链锯人、命运石之门、Fate、吉卜力、新海诚、芙莉莲、紫罗兰、孤独摇滚、初音、间谍过家家、边缘行者、EVA、JoJo、海贼、火影、死神等经典名作色板
  - **国漫风华（83 套）**：雾山五行、凡人修仙传、狐妖小红娘、一人之下、时光代理人、魔道祖师、天官赐福、罗小黑、哪吒、灵笼、刺客伍六七、长安三万里、中国奇谭、宋瓷汝窑、千里江山、敦煌壁画等
  - **美剧与科幻（74 套）**：双城之战、蜘蛛侠纵横宇宙、绝命毒师、风骚律师、怪奇物语、人生切割术、权游、瑞克和莫蒂、曼达洛人、洛基 TVA、辐射、沙丘、银翼杀手 2049、黑客帝国、星际穿越等
  - **AI 宇宙（21 套）+ 开源名作（20 套，含 Catppuccin/Tokyo Night/Nord/Gruvbox/Dracula/Solarized 等官方真色）+ 二次元物语（12 套）+ 极简书房（10 套）+ 学科自动（1 套）**
  - **紧凑 CSS 引擎与 6 种版式风格**：378 套编译后 CSS 仅 ~132 KB，支持 `glass / editorial / cyber / ink / retro / minimal` 6 种版式与手气换肤，首页撕纸横幅随宠随肤实时联动！
- **🐾 双轨合规 AI 娘与二次元桌宠宇宙 + 浏览器自动去白底导入**（详见 [AI_CHAN_SOURCES.md](./docs/AI_CHAN_SOURCES.md) & [LICENSES.md](./assets/pets/LICENSES.md)）：
  - **Track-1 开源合规内置**：21 组透明 RGBA WebP 伴学桌宠（AI 宇宙 3 组 + 番剧灵感 10 组 + 原创书房 OC 8 组，绝不以自绘 OC 冒充真实 AI 娘）+ 19 枚 MIT `lobehub/lobe-icons` 矢量品牌徽章。
  - **Track-2 全网 18 组热门 AI 娘考据清单 + 一键本地导入**：覆盖 DeepSeek 大肥鱼、ChatGPT 白龙娘/Dots、Claude 橘发向日葵、Gemini 双子星、Grok Ani/吸血鬼娘、Qwen 折扇大小姐、Kimi 月牙、智谱阔耳狐、豆包、文心、MiniMax 海螺、混元太极、Mistral 法棍猫、Llama 羊驼娘、Copilot Mico、Perplexity、小米 MiMo 兔娘、Neuro-sama；工坊点选卡片即可载入专属人设台词/音色并一键导入本地图片（内置 256×256 高性能边缘泛洪自动去白底）。
- **🔊 分角色差异化 Web Audio 声学引擎（`portal_audio.py`）**：
  - 全部内置角色与 18 组 AI 娘考据模板均配独立 DSP 音色、调式音阶与旋律动机（深海水滴、哥特合成器、8-bit 猫耳芯片、巴洛克羽管键琴、古筝铃铛、失真电吉他等），零外部音频、100% 离线与 GitHub Pages 稳定触发，顶栏一键静音。
- **🎮 13 款动漫桌游风创意工坊玩法（现有 10 款视觉焕新 + v7.2 新增 3 款深度桌游）**：
  - **v7.2 新增 3 款高燃动漫桌游**：
    1. **🃏 小丑牌背考（Balatro-Inspired）**：动态变色流体牌桌、`Chips × Mult` 锯齿焰纹倍率跳动、4/5 课程小丑 Buff 槽与盲注商店、三色自评翻面牌、紫色星云卡背「看义选词」防猜词、15s 赌局/镜像速战与 6 阶卡面成长持久化。
    2. **🎴 桌游卡斗（Auto-Battle Card Duel）**：双阵营 3 槽动漫桌游自走对战、课程概念实时生卡、可选「知识共鸣」答题充能暴击、`1x/2x`/跳过演播、连闯 3 波考官 Boss。
    3. **🏰 桌游塔防（Strategy Tower Defense）**：6×4 响应式纯点击建塔升级棋盘、4 类防御塔（箭塔/法阵/霜塔/光环）、「灵墨充能」随时答题回蓝超频与桌宠全屏奥义。
  - 同步升级原有 10 款游戏 UI（🔮 塔罗、⚔️ Boss 战、🧩 填词、⚡ 配对、📮 火漆、🎰 扭蛋、⚡ 闪电判、🧩 考点 2048、🌧️ `rAF` 丝滑节奏雨、🔤 术语 Wordle）与全局音效/生命周期联动。

---

## 🖼️ 实机界面预览（100% 离线开源 Demo 实拍）

| 外观工坊 · 261 个透明底伴学角色（7 分类分页 + 手气换宠） | 🃏 星穹奇境大厅 × 小丑牌背考商业原画赌桌 |
| :---: | :---: |
| ![Pets 261 Studio](./docs/screenshots/v73_01_pets_261_grid.png) | ![Workshop Hall & Balatro](./docs/screenshots/v73_02_workshop_hall_balatro.png) |

| 🎴 桌游卡斗 · 七圣召唤风双阵营原画 × R/SR/SSR 鎏金卡框 | 🏰 桌游塔防 · 浮空学园俯视原画 × 精绘 Q 版防御塔与魔物 |
| :---: | :---: |
| ![Card Duel Arena v7.3](./docs/screenshots/v73_04_cardduel_arena.png) | ![Tower Defense Battle v7.3](./docs/screenshots/v73_05_towerdef_battle.png) |

| 📱 390px 手机端 · 2×2 鎏金大卡桌游卡斗零遮挡 | 📱 390px 手机端 · 浮空学园 Q 版策略塔防零溢出 |
| :---: | :---: |
| ![Mobile Card Duel v7.3](./docs/screenshots/v73_07_mobile_cardduel.png) | ![Mobile Tower Defense v7.3](./docs/screenshots/v73_08_mobile_towerdef.png) |

---

<a id="appearance-studio"></a>
## 🚀 1 分钟安装到任意 AI Agent

只需 **Python 3.10+**（无需 `pip install`，无需 Android Studio / JDK）：

```bash
git clone https://github.com/lin351540-ship-it/final-exam-sprint.git
cd final-exam-sprint

# 1. 环境自检（Python、Zero-SDK APK 模板、378+1 皮肤、双轨桌宠）
python install.py --check

# 2. 一键安装到你正在用的 AI Agent（支持全部 8 大平台）
python install.py --agent claude        # Claude Code
python install.py --agent codex         # OpenAI Codex
python install.py --agent antigravity   # Antigravity
python install.py --agent cursor        # Cursor
python install.py --agent windsurf      # Windsurf
python install.py --agent hermes        # Hermes
python install.py --agent openclaw      # OpenClaw
python install.py --agent teleagent     # TeleAgent
python install.py --agent all           # 自动安装到本机已检测到的全部 Agent
```

---

## ⚡ 立即体验：10 秒编译开源 Demo（HTML + 签名 APK）

```bash
python examples/demo-course/build_demo.py --out-dir ./demo-dist
```

运行完成后在 `./demo-dist/` 下即可拿到：
- `行星与地球科学导论-期末复习总册.html`
- `行星与地球科学导论-期末复习总册-Android-1.apk`（v1+v2 双重签名，Android 8.0+ 即装即用）

---

## 🛠️ 无限扩展你自己的 100+ 二次元桌宠与皮肤

1. **浏览器内 1 秒导入（零代码）**：打开任意复习总册 HTML/APK → 点顶栏 **「🎨 皮肤与桌宠」** → 切到「🐾 二次元桌宠宇宙」→ 在顶部 **「➕ 导入我的自定义二次元桌宠」** 选择任意本地图片即可立刻上岗，支持导入几十上百个角色并持久化保存！
2. **命令行批量打标准 4 态透明桌宠包**：
   ```bash
   python scripts/pet_pack_builder.py my_2x2_sheet.png --id my-hero --name "我的本命" --category anime
   # 单张立绘也可直接转换：
   python scripts/pet_pack_builder.py portrait.png --id my-hero --name "我的本命" --single
   ```
3. **新增皮肤**：在 `assets/skins/skins_registry.json` 追加一条 JSON 对象（含 `light` / `dark` 色板），重新 `build` 自动生效。

---

<a id="zero-sdk-apk"></a>
## 🧪 运行自动化测试

```bash
python -m unittest discover -s tests -v
```

---

## 📄 开源协议

本项目基于 [MIT License](./LICENSE) 开源。所有内置二次元立绘均为 100% 原创重绘致敬作品（零搬运第三方版权原画、零商业商标残留）。欢迎 Star、Fork、PR 贡献更多社区皮肤与原创二次元桌宠包！
