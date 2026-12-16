<div align="center">

# 🎓 Final Exam Sprint (Universal Agent Skill v7.0)

**Turn any messy university course folder into a single-file offline Liquid-Glass HTML study portal + Zero-SDK signed Android APK + print-ready exam packs — compatible with every major AI Agent.**

[![Universal Agent Skill](https://img.shields.io/badge/Agent_Skill-Universal_v7.0-2563EB?style=for-the-badge)](./SKILL.md)
[![Zero-SDK APK](https://img.shields.io/badge/Android_APK-Zero_SDK_Pure_Python-059669?style=for-the-badge)](#zero-sdk-apk)
[![Skins & Pets](https://img.shields.io/badge/Skins_%26_Pets-16%2B1_Skins_%C3%97_10_Anime_Pets-7C3AED?style=for-the-badge)](#appearance-studio)
[![License: MIT](https://img.shields.io/badge/License-MIT-0F172A?style=for-the-badge)](./LICENSE)

[简体中文文档](./README.md) · [SKILL.md Specification](./SKILL.md) · [Open-Source Demo Builder](./examples/demo-course/build_demo.py)

</div>

---

## ✨ Highlights

- **🤖 True Universal Agent Skill**: Zero vendor lock-in, pure **Python 3.10+ standard library** (zero mandatory `pip` packages). Works out-of-the-box with **Claude Code, OpenAI Codex, Antigravity, Cursor, Windsurf, Hermes, OpenClaw, and TeleAgent**.
- **📱 Zero-SDK Signed Android APK Engine**: Built-in pure-Python `scripts/pure_apk.py` patches binary AXML `AndroidManifest.xml`, builds 4-byte-aligned APKs, generates a persistent local RSA-2048 X.509 v3 key, and applies **APK Signature Scheme v1 + v2** — producing installable Android 8.0+ APKs in ~1 second without Android Studio, Android SDK, or JDK! (Automatically prefers native Android SDK when installed.)
- **🎨 16+1 Liquid-Glass Gradient Skins (Light & Dark)**:
  - **AI Universe (6)**: `gpt-emerald`, `deepseek-whale`, `claude-terracotta`, `gemini-prism`, `grok-obsidian`, `ojou-crimson`
  - **Anime Stories (6)**: `starlight-glass`, `sakura-mist`, `sea-of-memory`, `cyber-aurora`, `sunset-soda`, `moonlight-wisteria`
  - **Minimal Studio (4)**: `matcha-dew`, `amber-parchment`, `monochrome-ink`, `midnight-velvet`
  - **Auto Discipline (1)**: `auto` (8 academic discipline themes)
- **🐾 10 Original Transparent RGBA Anime Companion Pets**: `lumina`, `ojou-crimson`, `deep-whale`, `amber-muse`, `emerald-core`, `prism-twin`, `mochi-cat`, `tomato-knight`, `owl-scholar`, `shiba-rocket` — each with 4 animated poses, dynamic aura/orbit colors, 16 custom lines, physics drag-and-drop, and 1-click skin↔pet pairing.
- **🔒 100% Offline, Strict Hash-CSP, Zero Backend**: Self-contained single HTML file with in-place File System Access auto-save on desktop and native local persistence in the Android APK.

---

## 🖼️ Live Screenshots (Offline Open-Source Demo)

| Desktop Portal · Liquid Glass & Companion Pet | Appearance Studio · 16+1 Gradient Skins |
| :---: | :---: |
| ![Desktop Overview](./docs/screenshots/01_desktop_overview.png) | ![Skins Studio](./docs/screenshots/02_appearance_skins.png) |

| 10 Original Anime Companion Pets | AI Universe Skin · DeepSeek Whale (Dark) |
| :---: | :---: |
| ![Pets Studio](./docs/screenshots/03_appearance_pets.png) | ![DeepSeek Whale Dark](./docs/screenshots/04_skin_deepseek_dark.png) |

| Crimson Ojou Skin (Light) | Mobile 390px · 5-Tab Liquid-Glass Dock |
| :---: | :---: |
| ![Ojou Crimson](./docs/screenshots/05_skin_ojou_crimson.png) | ![Mobile Native View](./docs/screenshots/06_mobile_overview.png) |

---

## 🚀 1-Minute Installation

Requires **Python 3.10+** only:

```bash
git clone https://github.com/lin351540-ship-it/final-exam-sprint.git
cd final-exam-sprint

# Verify environment, APK template, skins & pets
python install.py --check

# Install into your AI Agent
python install.py --agent claude        # Claude Code
python install.py --agent codex         # OpenAI Codex
python install.py --agent antigravity   # Antigravity
python install.py --agent cursor        # Cursor
python install.py --agent windsurf      # Windsurf
python install.py --agent hermes        # Hermes
python install.py --agent openclaw      # OpenClaw
python install.py --agent teleagent     # TeleAgent
python install.py --agent all           # All detected agents
```

---

## ⚡ Quick Demo Build (HTML + Signed APK)

Build the included 100% original copyright-free *Introduction to Planetary & Earth Sciences* demo course:

```bash
python examples/demo-course/build_demo.py --out-dir ./demo-dist
```

Outputs in `./demo-dist/`:
- `行星与地球科学导论-期末复习总册.html`
- `行星与地球科学导论-期末复习总册-Android-1.apk` (v1+v2 signed, ready to sideload on Android 8.0+)

---

## 🧪 Run Verification Suite

```bash
python -m unittest discover -s tests -v
```

---

## 📄 License

Released under the [MIT License](./LICENSE). PRs for new gradient skins and original anime companion pets are warmly welcome!
