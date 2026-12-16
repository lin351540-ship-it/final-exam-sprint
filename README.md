<div align="center">

# 🎓 Final Exam Sprint · 期末复习官 (Universal Agent Skill v7.1)

**一套全平台通用 AI Agent Skill，把任何大学课程的杂乱资料一键编译为「单文件离线液态玻璃复习总册 HTML」+「零 Android SDK 秒签可装 APK」+「高校标准 Word 试卷双册」**

[![Live Online Demo](https://img.shields.io/badge/Live_Demo-立即在线试玩_GitHub_Pages-FF4B8B?style=for-the-badge)](https://lin351540-ship-it.github.io/final-exam-sprint/)
[![Universal Agent Skill](https://img.shields.io/badge/Agent_Skill-Universal_v7.1-2563EB?style=for-the-badge)](./SKILL.md)
[![Zero-SDK APK](https://img.shields.io/badge/Android_APK-Zero_SDK_Pure_Python-059669?style=for-the-badge)](#zero-sdk-apk)
[![Skins & Pets](https://img.shields.io/badge/Skins_%26_Pets-28%2B1_Skins_%C3%97_21%2B_Anime_Pets-7C3AED?style=for-the-badge)](#appearance-studio)
[![License: MIT](https://img.shields.io/badge/License-MIT-0F172A?style=for-the-badge)](./LICENSE)

[🌐 免安装在线试玩（GitHub Pages）](https://lin351540-ship-it.github.io/final-exam-sprint/) · [English Docs](./README_EN.md) · [3 步快速上手](./3步上手.md) · [Skill 规范](./SKILL.md)

</div>

---

## ✨ v7.1 全新亮点一览

- **🤖 全平台通用 Agent Skill**：纯 Python 3.10+ 标准库、零第三方必需依赖，原生支持 **Claude Code / OpenAI Codex / Antigravity / Cursor / Windsurf / Hermes / OpenClaw / TeleAgent**。
- **📱 零 Android SDK / JDK 直出签名 APK**：内置纯 Python `pure_apk.py` 引擎（二进制 AXML Manifest 改写 + 4 字节对齐 + 本地 RSA-2048 X.509 v3 + **APK Signature Scheme v1 + v2 双重签名**），无 Android Studio/Java 也能 1 秒出包，装了原生 SDK 时自动优先调用原生工具链。
- **🎨 28+1 套真实考据渐变皮肤（全部日/夜双态 + 封面实时联动）**：
  - **开源官方名作（4 套 · 真实官方 Hex 色表）**：Catppuccin Latte/Mocha、Tokyo Night、Rosé Pine、Kanagawa 浮世绘浪潮
  - **番剧美学考据（8 套 · 真实经典番剧色系）**：苍穹旅途（芙莉莲蓝）、自动手记（紫罗兰邮局）、黄昏之时（你的名字粉紫）、下北泽 Livehouse（孤独摇滚撞色）、葱色音域（初音 39 歌姬）、伊甸学园（间谍过家家樱粉）、夜之城净网（赛博朋克露西）、初号机觉醒（EVA-01）
  - **AI 宇宙（6 套）**：青芒智核（GPT）、深海大肥鱼（DeepSeek）、陶土书房（Claude）、星辉双子（Gemini）、黑曜电弧（Grok）、红绒大小姐
  - **二次元物语（6 套）** + **极简书房（4 套）** + **8 大学科智能自动色板（1 套）**
  - **动态封面联动**：切皮肤/切桌宠时，首页撕纸横幅底色与右侧角色立绘**实时同步切换**！
- **🐾 21 组全网考据原创二次元桌宠 + 无限自定义扩展**：
  - **AI 娘宇宙（6 组 · 贴合全网主流社区共识造型）**：**深海大肥鱼·鲸鱼女仆娘**（鲸鳍耳+摇摆鲸尾+女仆装+端白米饭吃 Token）、**Grok 哥特萝莉 Ani**（双马尾+黑色哥特束胸短裙）、**Gemini 哈基米科技猫娘**（蓝紫异色瞳+电子猫耳）、**Claude 宪法圣女大小姐**（黑长直+书院礼服+精装准则法典）、**GPT 全能首席秘书御姐**（高马尾+职场西装+全息平板）、**绯红大小姐**。
  - **番剧美学灵感（10 组）**：苍穹旅人精灵法师、自动手记琥珀信使、下北泽粉毛吉他娘、葱色双马尾 39 歌姬、伊甸读心花生妹、黄昏彗星红绳少女、夜之城霓虹净网少女、碧黑棋盘剑士学徒、苍月机甲冷系驾驶员、绯樱稻荷白狐巫女。
  - **萌宠书房（5 组）**：小星光 Lumina、麻薯奶猫、番茄骑士、猫头鹰教授、柴犬火箭。
  - **∞ 无限自定义扩展**：外观工坊内置「**➕ 导入本地任意图片为自定义桌宠**」（离线自动压成 WebP 持久化，想加几十上百个本命角色零门槛！），同时仓库提供 [`scripts/pet_pack_builder.py`](./scripts/pet_pack_builder.py) 一键批量构建标准 4 态透明桌宠包。
- **🎮 10 款创意工坊刷题小游戏（新增 4 款手机端专属 60fps 触控微游戏）**：
  - 原有 6 款：🔮 学运塔罗抽查、⚔️ Boss 攻防战、🧩 极速填词、⚡ 概念配对、📮 火漆手账、🎰 急救扭蛋
  - **v7.1 新增 4 款手机单手爽玩**：
    1. **⚡ 真假闪电判**（Tinder 式左右滑动极速辨析真假命题，连击触发震动与桌宠欢呼）
    2. **🧩 考点 2048 · 知识进化台**（4×4 触控滑动合成 `懵懂 → 满绩卷王`，高阶合成弹出加分问答）
    3. **🌧️ 考点节奏雨**（3 轨道竖屏单指接住匹配释义的关键词陨石）
    4. **🔤 术语 Wordle · 每日一词**（6 次机会猜本课核心术语，自带点击候选字盘，绿/黄/灰反馈）

---

## 🖼️ 实机界面预览（100% 离线开源 Demo 实拍）

| 电脑端首页 · 动态封面联动与伴学桌宠 | 外观工坊 · 28+1 套真实皮肤（含 Catppuccin / 番剧色系） |
| :---: | :---: |
| ![Desktop Overview](./docs/screenshots/01_desktop_overview.png) | ![Skins Studio](./docs/screenshots/02_appearance_skins.png) |

| 二次元桌宠宇宙 · 21 组分类检索 + 无限本地导入 | AI 娘实景 · 深海大肥鱼鲸鱼女仆（暗夜封面联动） |
| :---: | :---: |
| ![Pets Studio](./docs/screenshots/03_appearance_pets.png) | ![DeepSeek Whale Dark](./docs/screenshots/04_skin_deepseek_dark.png) |

| 番剧皮肤实景 · 苍穹旅途芙莉莲蓝 | 手机端 390px · 新增 4 款触控刷题小游戏 |
| :---: | :---: |
| ![Frieren Journey](./docs/screenshots/05_skin_frieren_journey.png) | ![Mobile Mini Games](./docs/screenshots/06_mobile_games.png) |

---

<a id="appearance-studio"></a>
## 🚀 1 分钟安装到任意 AI Agent

只需 **Python 3.10+**（无需 `pip install`，无需 Android Studio / JDK）：

```bash
git clone https://github.com/lin351540-ship-it/final-exam-sprint.git
cd final-exam-sprint

# 1. 环境自检（Python、Zero-SDK APK 模板、28+1 皮肤、21 组桌宠）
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
