<div align="center">

# 🎓 Final Exam Sprint · 期末复习官 (Universal Agent Skill v7.0)

**一套通用 AI Agent Skill，把任何大学课程的杂乱资料一键编译为「单文件离线液态玻璃复习总册 HTML」+「零 Android SDK 秒签可装 APK」+「高校标准 Word 试卷双册」**

[![Universal Agent Skill](https://img.shields.io/badge/Agent_Skill-Universal_v7.0-2563EB?style=for-the-badge)](./SKILL.md)
[![Zero-SDK APK](https://img.shields.io/badge/Android_APK-Zero_SDK_Pure_Python-059669?style=for-the-badge)](#zero-sdk-apk)
[![Skins & Pets](https://img.shields.io/badge/Skins_%26_Pets-16%2B1_Skins_%C3%97_10_Anime_Pets-7C3AED?style=for-the-badge)](#appearance-studio)
[![License: MIT](https://img.shields.io/badge/License-MIT-0F172A?style=for-the-badge)](./LICENSE)

[English Documentation](./README_EN.md) · [3 步快速上手](./3步上手.md) · [Skill 规范](./SKILL.md) · [开源 Demo 构建](./examples/demo-course/build_demo.py)

</div>

---

## ✨ 为什么做这个项目？

期末周每个大学生桌面上都堆着一堆杂乱文件：**几百页教材 PDF、老师 PPT、模糊板书照片、两小时课堂录音、学长笔记**。
**Final Exam Sprint v7.0** 让任意 AI Agent 直接把这些零散素材变成真正拿来就能背、能刷、能装进手机的复习神器：

- **🤖 全平台通用 Agent Skill**：零平台锁定、零第三方必需依赖（纯 Python 3.10+ 标准库），原生兼容 **Claude Code / OpenAI Codex / Antigravity / Cursor / Windsurf / Hermes / OpenClaw / TeleAgent**。
- **📱 零 Android SDK / JDK 直出签名 APK**：内置纯 Python `pure_apk.py` 引擎（二进制 AXML Manifest 实时改写 + 4 字节对齐 + 本地持久化 RSA-2048 X.509 v3 证书 + **APK Signature Scheme v1 + v2 双重签名**），无需安装 Android Studio 或 Java，1 秒生成 Android 8.0+ 真机可装包；如本机已安装 Android SDK 则自动无缝优先调用原生构建链。
- **🎨 16+1 套液态玻璃渐变皮肤（日/夜双模式）**：涵盖 **AI 宇宙**（GPT 青芒智核、DeepSeek 深海大肥鱼、Claude 陶土书房、Gemini 星辉双子、Grok 黑曜电弧、红绒大小姐）、**二次元物语**（星光毛玻璃、樱花雾霭、记忆之海、赛博极光、落日汽水、月光紫藤）与 **极简书房**（抹茶朝露、琥珀手稿、极简黑白墨、午夜天鹅绒），外加 8 大学科自动识别色板。
- **🐾 10 组原创透明 RGBA 二次元伴学桌宠**：每组 4 态（`idle` / `study` / `cheer` / `celebrate`）+ 专属光环星轨配色 + 16 条走心人设台词，支持全屏物理惯性拖拽、护考任务清单与「皮肤 ↔ 推荐桌宠」一键联动。
- **🔒 严格离线 & 零启动器原地保存**：单文件 HTML 严格遵守 Hash-CSP 零外链，电脑浏览器点一次「开启自动覆盖」即可静默存进度，手机 APK 本机自动持久化。
- **📚 完整应试闭环**：老师课堂重点遮挡回背、零基础速成模式、创意工坊 6 大玩法（学运塔罗抽查、考场 Boss 战、极速填词、概念配对、火漆手账、黄铜扭蛋）、番茄微缩书房与 4 轨离线白噪音、划词「✦ 问 AI」与四色荧光笔、标准高校考试试卷 Word 双册（纯空白习题卷 + 黑题/红答/蓝解析答案册）。

---

## 🖼️ 实机界面预览（100% 离线开源 Demo 实拍）

| 电脑端首页 · 液态玻璃渐变与伴学桌宠 | 外观工坊 · 16+1 套皮肤一键热切 |
| :---: | :---: |
| ![Desktop Overview](./docs/screenshots/01_desktop_overview.png) | ![Skins Studio](./docs/screenshots/02_appearance_skins.png) |

| 二次元伴学桌宠库 · 10 组原创立绘 | AI 宇宙皮肤实景 · 深海大肥鱼（暗夜） |
| :---: | :---: |
| ![Pets Studio](./docs/screenshots/03_appearance_pets.png) | ![DeepSeek Whale Dark](./docs/screenshots/04_skin_deepseek_dark.png) |

| 红绒大小姐皮肤实景（日间） | 手机端 390px · 5-Tab 液态玻璃底栏 |
| :---: | :---: |
| ![Ojou Crimson](./docs/screenshots/05_skin_ojou_crimson.png) | ![Mobile Native View](./docs/screenshots/06_mobile_overview.png) |

---

<a id="appearance-studio"></a>
## 🎨 16+1 渐变皮肤与 10 组二次元桌宠一览

### 渐变皮肤矩阵（全系支持 Light & Dark 双态）

| 分类 | 皮肤名称 | ID | 联动推荐桌宠 | 视觉气质 |
| :--- | :--- | :--- | :--- | :--- |
| **默认智能** | 跟随学科自动配色 | `auto` | 小星光 (`lumina`) | 自动识别 8 大学科刊头与出版色板 |
| **AI 宇宙** | 青芒智核 | `gpt-emerald` | 青芒智核 (`emerald-core`) | 清冽翡翠绿光与极简理性网格 |
| **AI 宇宙** | 深海大肥鱼 | `deepseek-whale` | 深海大肥鱼 (`deep-whale`) | 渊蓝鲸鸣、冰青极光与深度思考感 |
| **AI 宇宙** | 陶土书房 | `claude-terracotta` | 琥珀手稿姬 (`amber-muse`) | 暖陶土羊皮纸与沉静人文杂志韵味 |
| **AI 宇宙** | 星辉双子 | `gemini-prism` | 星辉双子 (`prism-twin`) | 蔚蓝紫晶双星折射与多模态流光 |
| **AI 宇宙** | 黑曜电弧 | `grok-obsidian` | 柴犬火箭 (`shiba-rocket`) | 锋利黑曜银灰与高反差极客张力 |
| **AI 宇宙** | 红绒大小姐 | `ojou-crimson` | 绯红大小姐 (`ojou-crimson`) | 绯红丝绒、香槟鎏金与学院优雅感 |
| **二次元物语** | 星光毛玻璃 | `starlight-glass` | 小星光 (`lumina`) | 冰蓝星尘液态玻璃，通透轻盈 |
| **二次元物语** | 樱花雾霭 | `sakura-mist` | 麻薯奶猫 (`mochi-cat`) | 柔粉樱雾与清晨自习室光晕 |
| **二次元物语** | 记忆之海 | `sea-of-memory` | 深海大肥鱼 (`deep-whale`) | 暮蓝海潮与漂流瓶星光氛围 |
| **二次元物语** | 赛博极光 | `cyber-aurora` | 星辉双子 (`prism-twin`) | 霓虹青紫双极光，夜刷提神利器 |
| **二次元物语** | 落日汽水 | `sunset-soda` | 番茄骑士 (`tomato-knight`) | 蜜桃橘汽水渐变，元气满格 |
| **二次元物语** | 月光紫藤 | `moonlight-wisteria` | 猫头鹰教授 (`owl-scholar`) | 幽静紫藤月色，深夜复习零刺眼 |
| **极简书房** | 抹茶朝露 | `matcha-dew` | 麻薯奶猫 (`mochi-cat`) | 护眼低饱和抹茶纸色，久看舒缓 |
| **极简书房** | 琥珀手稿 | `amber-parchment` | 琥珀手稿姬 (`amber-muse`) | 经典学院古籍暖纸与深棕墨水 |
| **极简书房** | 极简黑白墨 | `monochrome-ink` | 猫头鹰教授 (`owl-scholar`) | 纯粹黑白灰水墨级高对比排印 |
| **极简书房** | 午夜天鹅绒 | `midnight-velvet` | 绯红大小姐 (`ojou-crimson`) | 醇厚暗夜丝绒与低蓝光专注沉浸 |

### 10 组原创二次元伴学桌宠

| 桌宠 | ID | 人设定位 | 特色标签 |
| :--- | :--- | :--- | :--- |
| ✦ **小星光 Lumina** | `lumina` | 液态玻璃星海引路人 | 通透元气、护考默认搭档 |
| ♛ **绯红大小姐** | `ojou-crimson` | 傲娇系学院千金监督官 | “哼，本小姐陪你刷完这章！” |
| 〰 **深海大肥鱼** | `deep-whale` | 佛系深潜思考系蓝鲸 | 慢节奏深思、焦虑降温神器 |
| ✒ **琥珀手稿姬** | `amber-muse` | 温柔知性书房编辑 | 逻辑清晰、长难句拆解专家 |
| ◈ **青芒智核** | `emerald-core` | 极简高效理科助手 | 提纲挈领、一针见血抓考点 |
| ✧ **星辉双子** | `prism-twin` | 跨学科多模态双子星 | 举一反三、图文串联记忆 |
| ♡ **麻薯奶猫** | `mochi-cat` | 软糯治愈系陪读猫咪 | 温柔打气、防崩心态 |
| ⚔ **番茄骑士** | `tomato-knight` | 25 分钟番茄钟铁血卫士 | 专治拖延症、冲刺砍 Boss |
| ☽ **猫头鹰教授** | `owl-scholar` | 熬夜通宵图书馆老学究 | 深夜考前急救、沉稳把关 |
| ★ **柴犬火箭** | `shiba-rocket` | 热血冲刺发射型柴犬 | 考前最后 48 小时燃魂提速 |

---

## 🚀 1 分钟安装到任意 AI Agent

只需 **Python 3.10+**（无需 `pip install`，无需 Android Studio / JDK）：

```bash
git clone https://github.com/lin351540-ship-it/final-exam-sprint.git
cd final-exam-sprint

# 1. 环境自检（Python、Zero-SDK APK 模板、16 套皮肤、10 组桌宠）
python install.py --check

# 2. 一键安装到你正在用的 AI Agent（支持全部 8 大平台）
python install.py --agent claude        # Claude Code (~/.claude/skills/)
python install.py --agent codex         # OpenAI Codex (~/.codex/skills/)
python install.py --agent antigravity   # Antigravity (~/.agents/skills/)
python install.py --agent cursor        # Cursor (~/.cursor/skills/)
python install.py --agent windsurf      # Windsurf (~/.codeium/windsurf/skills/)
python install.py --agent hermes        # Hermes (~/.hermes/skills/)
python install.py --agent openclaw      # OpenClaw (~/.openclaw/skills/)
python install.py --agent teleagent     # TeleAgent (~/.teleagent/skills/)
python install.py --agent all           # 自动安装到本机已检测到的全部 Agent
```

> 也可以直接指定任意自定义目录：`python install.py --target /path/to/your/skills`

---

## ⚡ 立即体验：10 秒编译开源 Demo（HTML + 签名 APK）

无需准备任何课程资料，先用仓库自带的 100% 原创示例课程《行星与地球科学导论》跑通全链路：

```bash
python examples/demo-course/build_demo.py --out-dir ./demo-dist
```

运行完成后在 `./demo-dist/` 下即可直接拿到：
- `行星与地球科学导论-期末复习总册.html`（双击直接打开，点右上角 `🎨 皮肤与桌宠` 试切 16 套皮肤与 10 组桌宠）
- `行星与地球科学导论-期末复习总册-Android-1.apk`（传到 Android 手机即可直接安装，内置离线进度持久化）

---

<a id="zero-sdk-apk"></a>
## 🏗️ 技术架构：零 SDK 纯 Python APK 双引擎

```text
课程杂乱资料 (PDF / PPTX / DOCX / 录音 / 板书照片)
        │
        ▼  [任意 AI Agent 读取 SKILL.md]
  workflow.py scan   ──▶ 证据索引 + 录音转写 + 原图入库
        │
        ▼  [AI 按最高优先级铁律整理知识结构]
    course.json      ──▶ 老师录音 > 划重点 > 课堂原图 > 教材 > AI 补充
        │
        ▼  [workflow.py build --require-types --strict-quality]
  ┌─────┴─────────────────────────────────────────────┐
  ▼                                                   ▼
单文件离线 HTML                                 Android APK 双引擎
├─ 严格 Hash-CSP 零外链                        ├─ 优先尝试本机 Android SDK (aapt2/apksigner)
├─ 16+1 液态玻璃渐变皮肤 (skin_registry.py)    └─ 无 SDK 时自动切换 pure_apk.py（纯 Python 标准库）
├─ 10 组透明 RGBA 桌宠 (pet_registry.py)           ├─ 二进制 AXML Manifest 实时改写包名/应用名/版本号
├─ 创意工坊 6 玩法 + 番茄书房 + Word 双册          ├─ 4 字节对齐 ZIP（resources.arsc 无压缩存储）
└─ 免启动器浏览器原地覆盖存进度                    └─ 本地 RSA-2048 X.509 v3 证书 + v1/v2 双重签名
```

---

## 🛠️ 自己加皮肤 / 加桌宠（零代码插拔）

1. **新增一套皮肤**：在 `assets/skins/skins_registry.json` 追加一条 JSON 对象（定义 `id`、`category`、`swatches` 以及 `light` / `dark` 调色板），重新 `build` 即自动编入 CSS 与工坊卡片。
2. **新增一只二次元桌宠**：在 `assets/pets/<your-id>/` 下放入 `pet.json`（含名字、光环色、台词）与 4 张透明 RGBA WebP（`idle.webp` / `study.webp` / `cheer.webp` / `celebrate.webp`），`pet_registry.py` 会在编译时自动发现并内嵌。

---

## 🧪 运行自动化测试

```bash
python -m unittest discover -s tests -v
```

测试套件完整覆盖：
- 16+1 渐变皮肤与 10 组桌宠（40 张 RGBA WebP）完整性校验
- 零 SDK 纯 Python `pure_apk.py` 打包与 v1+v2 签名块校验
- 跨平台 `install.py` 环境检查与沙盒安装/卸载
- 开源 Demo 课程严格门禁（`--require-types --strict-quality`）端到端构建
- 隐私信息与旧平台残留零泄漏正则扫描

---

## 📄 开源协议

本项目基于 [MIT License](./LICENSE) 开源。欢迎 Star、Fork、提交 PR 贡献更多精美皮肤与原创二次元伴学桌宠！
