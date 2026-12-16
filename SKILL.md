---
name: final-exam-sprint
description: >
  Universal Final Exam Sprint Studio (期末复习官 v7.0). Turns messy university course materials
  (textbooks, PPT/PPTX, PDFs, classroom audio recordings, notes, photos) into a single-file offline
  interactive HTML study portal AND a signed, installable Android APK (zero Android SDK/JDK required),
  plus Chinese university standard Word exam/answer packs, PPTX flashcards, 16+1 liquid-glass gradient
  skins, and 10 switchable anime companion pets. Works seamlessly across Claude Code, OpenAI Codex,
  Antigravity, Cursor, Windsurf, Hermes, OpenClaw, and TeleAgent.
version: 7.1.0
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

# 期末复习官 · Universal Agent Skill (v7.0)

把任意一门大学课程的杂乱资料（教材、PPT/PDF、课堂录音、照片、老师重点、笔记）全自动编译为：
1. **单文件离线互动复习总册 HTML**（严格 Hash-CSP 离线零外链、支持浏览器免启动器原地自动覆盖存进度）
2. **签名可装 Android APK**（内置零依赖纯 Python v1+v2 APK 打包签名引擎，无 Android Studio/SDK/JDK 也能秒出真机可装包；装了 Android SDK 时自动无缝优先调用原生工具链）
3. **28+1 真实官方+番剧渐变皮肤库 × 21 组考据二次元桌宠 + 无限自定义导入**（日夜双模式，封面横幅随皮肤与当前桌宠实时联动，支持本地任意图片 1 秒添加为专属桌宠，并附 `scripts/pet_pack_builder.py` 批量打包工具）
4. **10 款创意工坊刷题小游戏**（原有 6 玩法 + v7.1 新增 4 款手机端专属触控微游戏：⚡真假闪电判 Tinder 左右滑、🧩考点 2048 知识进化台、🌧️考点节奏雨、🔤术语 Wordle 每日一词）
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
- `<课程名>-期末复习总册.html`（单文件离线网页，内置 16+1 渐变皮肤与 10 组二次元桌宠）
- `<课程名>-期末复习总册-Android-<版本号>.apk`（v1+v2 双重签名，Android 8.0+ 即装即用，本机自动存进度；`android_release.py` 自动优先原生 Android SDK，无 SDK 时无缝切换零依赖纯 Python `pure_apk.py` 引擎）
- 可通过 `--html-only` 仅生成 HTML，或运行 `python "<SKILL_DIR>/scripts/android_release.py" init-signing` 预初始化原生 Android SDK 签名配置。

---

## 三、外观工坊：28+1 真实渐变皮肤 & 21 组二次元桌宠（支持无限扩展）

所有生成的 HTML 与 APK 内置完整离线外观工坊（无需网络、严格通过 Hash-CSP，且首页撕纸横幅随当前皮肤与选定桌宠实时联动）：
- **开源官方名作（4 套）**：Catppuccin (`catppuccin`)、Tokyo Night (`tokyo-night`)、Rosé Pine (`rose-pine`)、Kanagawa 浮世绘浪潮 (`kanagawa-wave`)
- **番剧美学考据（8 套）**：苍穹旅途芙莉莲蓝 (`frieren-journey`)、自动手记邮局暖金 (`violet-letter`)、黄昏之时彗星粉紫 (`twilight-comet`)、下北泽 Livehouse (`bocchi-livehouse`)、葱色音域 39 歌姬 (`miku-teal`)、伊甸学园花生樱粉 (`anya-eden`)、夜之城净网 (`cyberpunk-lucy`)、初号机觉醒 (`eva-unit01`)
- **AI 宇宙（6 套）**：青芒智核 (`gpt-emerald`)、深海大肥鱼 (`deepseek-whale`)、陶土书房 (`claude-terracotta`)、星辉双子 (`gemini-prism`)、黑曜电弧 (`grok-obsidian`)、红绒大小姐 (`ojou-crimson`)
- **二次元物语（6 套）** + **极简书房（4 套）** + **学科自动配色（1 套 `auto`）**
- **21 组全网考据原创二次元伴学桌宠 + 浏览器内无限本地图片导入**：覆盖全网共识设定 AI 娘 6 组（深海大肥鱼鲸鱼女仆、Grok 哥特萝莉 Ani、Gemini 哈基米科技猫娘、Claude 宪法圣女、GPT 首席秘书、绯红大小姐）、番剧美学 10 组、萌宠书房 5 组，并支持在工坊里拖入任意本地图片零门槛无限扩展。

### 扩展自定义皮肤或桌宠
- **加皮肤**：在 `assets/skins/skins_registry.json` 追加一条 JSON 对象（含 `light` 与 `dark` 调色板），重新 `build` 即自动生效。
- **加桌宠**：可用 `python scripts/pet_pack_builder.py <image.png> --id <id> --name "<名称>"`（支持 2×2 四宫格或 `--single` 单图）自动去白底生成 `assets/pets/<id>/`，或在生成的网页里直接上传本地图片。

---

## 四、深入参考文档

- `references/workflow.md`：`course.json` 完整字段规范、章节编排与质量门禁清单
- `references/intake.md`：杂乱资料盘点、题型探测与录音/PDF 处理策略
- `references/android-delivery.md`：Zero-SDK 纯 Python APK 与原生 Android SDK 双引擎说明
- `references/visual-craft.md`：液态玻璃、动效排版与移动端 390px 锁宽视觉工艺标准
- `references/student-guide.md`：单文件离线交付与使用说明
