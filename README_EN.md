<div align="center">

# 🎓 Final Exam Sprint (Universal Agent Skill v7.1)

**Turn any messy university course folder into a single-file offline Liquid-Glass HTML study portal + Zero-SDK signed Android APK + 10 gamified study mini-games — compatible with every major AI Agent.**

[![Live Online Demo](https://img.shields.io/badge/Live_Demo-Try_Online_Now-FF4B8B?style=for-the-badge)](https://lin351540-ship-it.github.io/final-exam-sprint/)
[![Universal Agent Skill](https://img.shields.io/badge/Agent_Skill-Universal_v7.1-2563EB?style=for-the-badge)](./SKILL.md)
[![Zero-SDK APK](https://img.shields.io/badge/Android_APK-Zero_SDK_Pure_Python-059669?style=for-the-badge)](#zero-sdk-apk)
[![Skins & Pets](https://img.shields.io/badge/Skins_%26_Pets-28%2B1_Skins_%C3%97_21%2B_Anime_Pets-7C3AED?style=for-the-badge)](#appearance-studio)
[![License: MIT](https://img.shields.io/badge/License-MIT-0F172A?style=for-the-badge)](./LICENSE)

[🌐 Live Interactive Demo](https://lin351540-ship-it.github.io/final-exam-sprint/) · [简体中文文档](./README.md) · [SKILL.md](./SKILL.md)

</div>

---

## ✨ What's New in v7.1

- **🎨 28+1 Curated Real-Palette Skins (Light & Dark + Live Hero Sync)**:
  - **4 Official Open-Source Palettes**: Catppuccin (Latte/Mocha), Tokyo Night, Rosé Pine, Kanagawa Wave.
  - **8 Classic Anime Colorways**: Beyond Journey (Frieren Blue), Auto Memory (Violet Postal), Katawaredoki (Twilight Comet), Kessoku Band (Livehouse Neon), 39 Vocaloid (Miku Teal), Eden Academy (Peanut Pink), Edgerunners (Cyberpunk Lucy), EVA Unit-01.
  - **6 AI Universe Skins** + **6 Anime Stories** + **4 Minimal Studio** + **Auto Discipline**.
  - **Live Banner Sync**: Switching skins or companion pets immediately updates both the page palette AND the character standing on the torn-paper hero banner.
- **🐾 21 Original Community/Anime Companion Pets + Unlimited Custom Importer**:
  - Includes community-iconic AI-tan archetypes (DeepSeek Whale Maid, Grok Gothic Ani, Gemini Tech Neko, Claude Constitutional Saint, ChatGPT Chief Secretary, Crimson Ojou), 10 anime-inspired archetypes, and 5 studio mascots.
  - **Unlimited Expansion**: Drop any local PNG/JPG/WebP right inside the browser's Appearance Studio to add unlimited custom companion pets offline, or batch-build 4-pose packs via `scripts/pet_pack_builder.py`.
- **🎮 10 Creative Workshop Study Mini-Games (4 New Mobile-First Touch Games)**:
  - New in v7.1: **⚡ Flash Judge** (Tinder swipe true/false), **🧩 Study 2048** (merge mastery tiers with quiz checkpoints), **🌧️ Term Rain** (3-lane arcade term catcher), and **🔤 Term Wordle** (6-try daily course term puzzle with tap keyboard).
- **📱 Zero-SDK Pure-Python Signed Android APK (`scripts/pure_apk.py`)**: Builds & v1+v2 signs installable Android 8.0+ APKs with Python 3.10+ stdlib only (no Android Studio / JDK needed).

---

## 🚀 1-Minute Installation

```bash
git clone https://github.com/lin351540-ship-it/final-exam-sprint.git
cd final-exam-sprint

python install.py --check
python install.py --agent claude        # or codex / antigravity / cursor / windsurf / hermes / openclaw / teleagent / all
```

---

## ⚡ Build Demo Locally (HTML + Signed APK)

```bash
python examples/demo-course/build_demo.py --out-dir ./demo-dist
```

Outputs in `./demo-dist/`:
- `行星与地球科学导论-期末复习总册.html`
- `行星与地球科学导论-期末复习总册-Android-1.apk`

---

## 📄 License

MIT License. All bundled sprites are 100% original homage artwork with zero third-party copyrighted assets.
