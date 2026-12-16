<div align="center">

# 🎓 Final Exam Sprint (Universal Agent Skill v7.2)

**Turn any messy university course folder into a single-file offline Liquid-Glass HTML study portal + Zero-SDK signed Android APK + 13 gamified anime-boardgame study modes — compatible with every major AI Agent.**

[![Live Online Demo](https://img.shields.io/badge/Live_Demo-Try_Online_Now-FF4B8B?style=for-the-badge)](https://lin351540-ship-it.github.io/final-exam-sprint/)
[![Universal Agent Skill](https://img.shields.io/badge/Agent_Skill-Universal_v7.2-2563EB?style=for-the-badge)](./SKILL.md)
[![Zero-SDK APK](https://img.shields.io/badge/Android_APK-Zero_SDK_Pure_Python-059669?style=for-the-badge)](#zero-sdk-apk)
[![Skins & Pets](https://img.shields.io/badge/Skins_%26_Pets-378%2B1_Skins_%C3%97_Dual--Track_Pets-7C3AED?style=for-the-badge)](#appearance-studio)
[![License: MIT](https://img.shields.io/badge/License-MIT-0F172A?style=for-the-badge)](./LICENSE)

[🌐 Live Interactive Demo](https://lin351540-ship-it.github.io/final-exam-sprint/) · [简体中文文档](./README.md) · [SKILL.md](./SKILL.md) · [AI-Chan Sources](./docs/AI_CHAN_SOURCES.md) · [Balatro UX Dissection](./docs/DOUYIN_BALATRO_DISSECTION.md)

</div>

---

## ✨ What's New in v7.2

- **🎨 378+1 Curated Multi-Genre Skins (Light & Dark + 6 Layout Style Variants + Live Hero Sync)**:
  - **Japanese Anime (158)**, **Chinese Donghua & Traditional Art (83)**, **US/Western TV & Sci-Fi (74)**, **AI Universe (21)**, **Official Open-Source Palettes (20)**, **Anime Fantasy (12)**, **Minimal Studio (10)**, plus **Auto Discipline**.
  - Compact CSS token derivation keeps all 378 light/dark themes under ~132 KB with 6 layout style variants (`glass`, `editorial`, `cyber`, `ink`, `retro`, `minimal`) and instant lucky-roll skin shuffle.
- **🐾 Dual-Track Copyright-Clean AI-Chan & Anime Companion Pets**:
  - **Track-1 Built-In**: 21 transparent RGBA WebP companion packs + 19 MIT-licensed `lobehub/lobe-icons` vector brand badges (original OCs honestly anchored under `mascot`, never impersonating third-party AI characters).
  - **Track-2 Official/Community Reference Checklist (18 Popular AI-Chan Personas)**: One-click local image import inside Appearance Studio with automatic offline 256×256 BFS white-background removal, tailored lines, and audio preset binding.
- **🔊 Per-Character Web Audio Synthesizer (`scripts/portal_audio.py`)**:
  - Distinct procedural DSP timbre & melodic motif for every companion character, 100% offline & Hash-CSP safe with global mute persistence.
- **🎮 13 Anime-Boardgame Study Modes (10 Refreshed + 3 New Deep Modes)**:
  - **🃏 Balatro Study (`balatro`)**: Dynamic swirl table, `Chips × Mult` flame combo HUD, 4/5 study Joker buffs, 3-color self-rating cards, purple-nebula reverse card backs, timed risk rounds & 6-tier card evolution.
  - **🎴 Auto-Battle Card Duel (`cardduel`)**: 3-slot anime tabletop auto-battler driven by course concepts with optional quiz overdrive & 3 escalating boss waves.
  - **🏰 Strategy Tower Defense (`towerdef`)**: Responsive 6×4 tap-to-build tower defense with 4 tower archetypes, study-to-overdrive energy loop & companion ultimate.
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
