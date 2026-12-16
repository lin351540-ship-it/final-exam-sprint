---
name: final-exam-sprint
description: >
  Universal Final Exam Sprint Studio (期末复习官 v7.2). Turns messy university course materials
  (textbooks, PPT/PPTX, PDFs, classroom audio recordings, notes, photos) into a single-file offline
  interactive HTML study portal AND a signed, installable Android APK (zero Android SDK/JDK required),
  plus Chinese university standard Word exam/answer packs, PPTX flashcards, 378+ multi-genre
  (Japanese anime, Chinese donghua, US/Western TV, AI, open-source) light/dark skins, dual-track
  compliant AI-chan/anime companion pets with 1-click local import & per-character Web Audio SFX,
  and 13 study games (including Balatro-inspired card study, anime auto-battle card duel, and
  strategy tower defense). Works seamlessly across Claude Code, OpenAI Codex, Antigravity, Cursor,
  Windsurf, Hermes, OpenClaw, and TeleAgent.
version: 7.3.0
license: MIT
metadata:
  author: lin351540-ship-it
  category: education-productivity
  compatibility:
    - claude-code
    - codex
    - antigravity
    - cursor
    - windsurf
    - hermes
    - openclaw
    - teleagent
---

# 期末复习官 · Universal Agent Skill (v7.3)

把任意一门大学课程的杂乱资料（教材、PPT/PDF、课堂录音、照片、老师重点、笔记）全自动编译为：
1. **单文件离线互动复习总册 HTML**（严格 Hash-CSP 离线零外链、支持浏览器免启动器原地自动覆盖存进度）
2. **签名可装 Android APK**（内置零依赖纯 Python v1+v2 APK 打包签名引擎，无 Android Studio/SDK/JDK 也能秒出真机可装包；装了 Android SDK 时自动无缝优先调用原生工具链）
3. **378+1 多题材考据皮肤库 × 261 个高清透明底伴学角色（日漫/国漫/美剧/AI 娘/开源/书房）+ 分角色音效**：21 组旗舰 4 态完整帧 + 240 个全题材高清透明底角色（单图零重复编码 + 骨骼级四态动画，仅增 2.2 MB），配 19 枚 MIT 矢量品牌标、18 组全网热门 AI 娘考据清单一键去白底导入，以及本地专用社区 AI 娘拉取脚本 `scripts/fetch_community_ai_chans.py`；每个角色均有独立 Web Audio DSP 音色。
4. **商业级二次元游戏美术切图 × 60fps Canvas 2D 真游戏动效 × 13 款桌游玩法**：对标《七圣召唤 × 星穹铁道 × Balatro》，内置 20 张精绘 WebP 舞台原画/烫金卡框/魔导防御塔/Q 版考点魔物/技能勋章 + 60fps Canvas 粒子/刀光/光束/顿帧震屏/3D 镭射倾斜/桌宠大招 Cut-in 动画引擎（`portal_game_fx.py`），驱动小丑牌背考、桌游卡斗、桌游塔防与全部 10 款经典玩法。
5. **高校标准试卷 Word 双册（习题空卷 + 黑题/红答/蓝解析答案册）+ 讲义 Word + PPTX + Markdown**

> **跨平台通用声明**：本 Skill 仅依赖 Python 3.10+ 标准库（零第三方必需依赖），原生适配 **Claude Code、OpenAI Codex、Antigravity、Cursor、Windsurf、Hermes、OpenClaw、TeleAgent** 等一切支持 `SKILL.md` 的 AI Agent。

---

## 一、最高优先级内容铁律（绝不妥协）

1. **权威来源排序**：`老师课堂录音 > 老师划重点/手写笔记 > 课堂实拍原图 > 教材原文 > AI 补充`。
2. **零遗漏、零编造**：凡老师点名题型/考点（名解、简答、识图、论述、计算）必须 100% 原样覆盖；未标明来源的考点须明确标注「教材高频推测」。
3. **禁止手写 HTML/CSS/JS**：AI Agent 只需整理高质量 `course.json` 知识数据，**严禁手写网页代码**——所有页面、皮肤、桌宠、创意工坊 6 大玩法、Word 导出、APK 打包均由 `scripts/workflow.py` 一键编译生成并通过质量门禁。
4. **受保护原图直嵌**：课程照片、课本原图、原理图必须保留原图直嵌，不得被 AI 重绘替代。

---

## 二、标准三步流水线（任何 AI Agent 通用）

> 假设本 Skill 目录为 `<SKILL_DIR>`，当前课程工作区为 `<WORKSPACE>`（如 `./my-course-sprint`）。

### 第 1 步：资料扫描、录音转写与索引入库

```bash
python "<SKILL_DIR>/scripts/workflow.py" "<WORKSPACE>" scan --from-dir "<资料目录路径>"
```

- 自动扫描文本、Markdown、DOCX、PPTX、PDF、图片与音视频，生成证据索引与课堂重点扫描报告。
- 如检测到扫描版 PDF 或课堂录音：
  - 扫描版 PDF：优先调用当前 Agent 自带的 PDF/OCR 能力按页提取文本并保留页码，写入 `<WORKSPACE>/inbox/` 后重跑 `scan`。
  - 课堂录音：可运行 `python "<SKILL_DIR>/scripts/auto_asr.py"` 或调用当前 Agent 的语音转写工具输出文字稿，标记为最高优先级课堂重点。

### 第 2 步：编排 `course.json`（AI 核心工作）

读取 `<WORKSPACE>/` 中的扫描索引与提取文本，按 `references/workflow.md` 的 Schema 编写 `<WORKSPACE>/course.json`，确保包含：
- `course`、`subtitle`、`exam_question_types`、`keywords`
- `chapters[]`（每章含 `intuition` 直觉例子、`must_memorize` 完整结论、`one_sentence` 章纲、`full_sections` 详细学习稿、`cram` 考前要点、`quizzes` 多题型练习、`cards` 闪卡）
- `teacher_focus`（老师点名重点与出处）与受保护课程原图引用

> 可直接参考自带开源示例 `examples/demo-course/build_demo.py` 生成的完整 `course.json` 结构。

### 第 3 步：一键编译 HTML + 签名 Android APK + 质量门禁

```bash
python "<SKILL_DIR>/scripts/workflow.py" "<WORKSPACE>" build --content "<WORKSPACE>/course.json" --require-types --strict-quality
```

编译产物位于 `<WORKSPACE>/`（及安卓交付目录）：
- `<课程名>-期末复习总册.html`（单文件离线网页，内置 378+1 多题材皮肤、21 组内置桌宠 + 18 组考据 AI 娘一键导入清单、分角色 Web Audio 音效与 13 款学习桌游）
- `<课程名>-期末复习总册-Android-<版本号>.apk`（v1+v2 双重签名，Android 8.0+ 即装即用，本机自动存进度；`android_release.py` 自动优先原生 Android SDK，无 SDK 时无缝切换零依赖纯 Python `pure_apk.py` 引擎）
- 可通过 `--html-only` 仅生成 HTML，或运行 `python "<SKILL_DIR>/scripts/android_release.py" init-signing` 预初始化原生 Android SDK 签名配置。

---

## 三、外观工坊：378+1 多题材皮肤 & 双轨合规二次元桌宠（支持无限扩展 + 分角色音效）

所有生成的 HTML 与 APK 内置完整离线外观工坊（无需网络、严格通过 Hash-CSP，首页撕纸横幅随当前皮肤与选定桌宠实时联动，且支持 6 种版式风格变体与手气盲盒换肤）：
- **日漫经典（158 套）**：鬼灭、咒术、进击、链锯人、命运石之门、Fate、吉卜力、新海诚、芙莉莲、紫罗兰、孤独摇滚、初音、间谍过家家、边缘行者、EVA、JoJo、海贼、火影、死神等真实考据色板
- **国漫风华（83 套）**：雾山五行、凡人修仙传、狐妖小红娘、一人之下、时光代理人、魔道祖师、天官赐福、罗小黑、哪吒、灵笼、刺客伍六七、长安三万里、中国奇谭、宋瓷汝窑、千里江山、敦煌壁画等
- **美剧与科幻（74 套）**：双城之战、蜘蛛侠纵横宇宙、绝命毒师、风骚律师、怪奇物语、人生切割术、权游、瑞克和莫蒂、曼达洛人、洛基 TVA、辐射、沙丘、银翼杀手 2049、黑客帝国、星际穿越等
- **AI 宇宙（21 套）+ 开源名作（20 套）+ 二次元物语（12 套）+ 极简书房（10 套）+ 学科自动（1 套 `auto`）**
- **双轨合规 AI 娘与二次元桌宠体系**（详见 `docs/AI_CHAN_SOURCES.md` 与 `assets/pets/LICENSES.md`）：
  - **Track-1 仓库内置**：21 组透明 RGBA WebP 伴学桌宠（`ai`: 3 / `anime`: 10 / `mascot`: 8，原 OC 诚实归位 `mascot`）+ 19 枚 MIT `lobehub/lobe-icons` 矢量品牌徽章；
  - **Track-2 考据清单 + 本地一键导入**：18 组全网热门 AI 娘（DeepSeek、GPT 白龙娘/Dots、Claude 橘发向日葵、Gemini 双子星、Grok Ani/吸血鬼娘、Qwen 折扇大小姐、Kimi 月牙、智谱阔耳狐、豆包、文心、MiniMax 海螺、混元太极、Mistral 法棍猫、Llama 羊驼娘、Copilot Mico、Perplexity、小米 MiMo 兔娘、Neuro-sama）提供真实视觉考据与检索词，点选本地图片即可在浏览器离线自动去白底导入；
  - **分角色 Web Audio 音效引擎**：每个角色具备独立 DSP 音色与旋律动机，零外链零版权风险，顶部 34×34 静音胶囊一键切换。

### 扩展自定义皮肤或桌宠
- **加皮肤**：在 `assets/skins/skins_registry.json` 追加一条紧凑 `tokens` JSON 对象（含 `styleVariant` 与 `l`/`d` 五色元组），重新 `build` 即自动生效。
- **加桌宠**：可用 `python scripts/pet_pack_builder.py <image.png> --id <id> --name "<名称>" --license MIT --audio-preset <preset>`（支持 2×2 四宫格或 `--single` 单图）自动去白底生成 `assets/pets/<id>/`，或在生成的网页里直接上传本地图片。

---

## 四、深入参考文档

- `references/workflow.md`：`course.json` 完整字段规范、章节编排与质量门禁清单
- `references/intake.md`：杂乱资料盘点、题型探测与录音/PDF 处理策略
- `references/android-delivery.md`：Zero-SDK 纯 Python APK 与原生 Android SDK 双引擎说明
- `references/visual-craft.md`：液态玻璃、动效排版与移动端 390px 锁宽视觉工艺标准
- `references/student-guide.md`：单文件离线交付与使用说明
