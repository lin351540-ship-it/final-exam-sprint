#!/usr/bin/env python3
"""Local-Only Community AI-Chan Pack Fetcher & Builder.

NOTICE: Third-party fan/community AI-chan artworks (e.g. ZipZipPipe CC BY-NC-SA 4.0)
are NOT bundled inside the MIT public repository. This helper script lets an individual
user download public community reference sheets locally for personal non-commercial study,
automatically remove solid white backgrounds, and pack them into local WebP pet packs.

Usage:
    python scripts/fetch_community_ai_chans.py --list
    python scripts/fetch_community_ai_chans.py --source-dir ./my_downloaded_ai_girls --out-dir ./local-ai-pets
    python scripts/fetch_community_ai_chans.py --from-github-repo shuaizenge/ai-girls --out-dir ./local-ai-pets
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
import tempfile
import urllib.request
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[1]
CATALOG_FILE = REPO_ROOT / "assets" / "pets" / "official_import_catalog.json"
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import pet_pack_builder  # noqa: E402

KEYWORD_MAP = {
    "deepseek": ("local-deepseek-whale", "DeepSeek 娘 · 真实社区版", "deepseek-whale", "whale-hydro"),
    "gpt": ("local-gpt-dragon", "ChatGPT 白龙娘 · 社区版", "gpt-emerald", "dragon-chime"),
    "chatgpt": ("local-gpt-dragon", "ChatGPT 白龙娘 · 社区版", "gpt-emerald", "dragon-chime"),
    "claude": ("local-claude-sunflower", "Claude 橘发向日葵娘", "claude-terracotta", "saint-harp"),
    "gemini": ("local-gemini-neko", "Gemini 双子星娘", "gemini-prism", "neko-chiptune"),
    "grok": ("local-grok-vampire", "Grok 娘 · 社区版", "grok-obsidian", "gothic-synth"),
    "qwen": ("local-qwen-fan", "千问 Qwen 折扇大小姐", "ai-qwen-fan", "koto-suzu"),
    "kimi": ("local-kimi-moon", "Kimi 月牙星披肩娘", "ai-kimi-moon", "crystal-flute"),
    "glm": ("local-glm-fox", "智谱 GLM 阔耳狐娘", "ai-glm-fox", "cyber-fm"),
    "chatglm": ("local-glm-fox", "智谱 GLM 阔耳狐娘", "ai-glm-fox", "cyber-fm"),
    "doubao": ("local-doubao-seed", "豆包 / Seed 娘", "ai-doubao-warm", "secretary-glass"),
    "wenxin": ("local-wenxin-blue", "文心蓝发娘", "ai-wenxin-azure", "saint-harp"),
    "ernie": ("local-wenxin-blue", "文心蓝发娘", "ai-wenxin-azure", "saint-harp"),
    "minimax": ("local-minimax-conch", "MiniMax 海螺娘", "ai-minimax-coral", "vocaloid-lead"),
    "hunyuan": ("local-hunyuan-taiji", "腾讯混元太极娘", "ai-hunyuan-taiji", "koto-suzu"),
    "mistral": ("local-mistral-baguette", "Mistral 法棍猫猫", "ai-mistral-amber", "crunchy-guitar"),
    "llama": ("local-llama-muse", "Llama 羊驼娘", "ai-llama-meta", "secretary-glass"),
    "copilot": ("local-copilot-mico", "Copilot Mico", "ai-copilot-mico", "neko-chiptune"),
    "perplexity": ("local-perplexity-scholar", "Perplexity 检索娘", "ai-perplexity-teal", "crystal-flute"),
    "mimo": ("local-mimo-bunny", "小米 MiMo 兔娘", "ai-mimo-bunny", "neko-chiptune"),
    "neuro": ("local-neuro-sama", "Neuro-sama", "ai-neuro-twin", "vocaloid-lead"),
}


def _match_entry(path: Path) -> tuple[str, str, str, str] | None:
    stem = re.sub(r"[^a-z0-9]+", " ", path.stem.lower())
    for kw, info in KEYWORD_MAP.items():
        if kw in stem:
            return info
    return None


def pack_from_directory(src_dir: Path, out_dir: Path, *, single: bool = True) -> list[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    built: list[str] = []
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    seen: set[str] = set()
    for img in sorted(src_dir.rglob("*")):
        if not img.is_file() or img.suffix.lower() not in exts:
            continue
        matched = _match_entry(img)
        if not matched:
            continue
        pid, name, rec_skin, preset = matched
        if pid in seen:
            continue
        seen.add(pid)
        dest = pet_pack_builder.build_pack(
            img,
            pid,
            name,
            category="ai",
            role_tag="本地个人导入 · 真实社区 AI 娘",
            tagline="仅限本地个人非商用学习使用（勿提交至公开 MIT 仓库）",
            single_image=single,
            license_id="Personal-Local-Import",
            attribution=f"Local import from {img.name}",
            source_type="cc-licensed",
            recommended_skin=rec_skin,
            audio_preset=preset,
            out_root=out_dir,
        )
        built.append(str(dest))
    return built


def fetch_github_zip(repo: str, out_dir: Path) -> list[str]:
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError(f"Invalid GitHub repo slug: {repo!r}")
    with tempfile.TemporaryDirectory(prefix="qimo-aichan-fetch-") as tmp:
        zip_path = Path(tmp) / "repo.zip"
        last_err: Exception | None = None
        for branch in ("main", "master"):
            url = f"https://github.com/{repo}/archive/refs/heads/{branch}.zip"
            try:
                urllib.request.urlretrieve(url, zip_path)
                last_err = None
                break
            except Exception as exc:
                last_err = exc
        if last_err is not None:
            raise RuntimeError(f"Failed to download {repo}: {last_err}")
        extract_dir = Path(tmp) / "src"
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(extract_dir)
        return pack_from_directory(extract_dir, out_dir, single=True)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description="Local-only helper to import real community AI-chan images for personal study."
    )
    parser.add_argument("--list", action="store_true", help="List all 18 researched AI-chan personas.")
    parser.add_argument("--source-dir", type=Path, help="Local folder of downloaded AI-chan images.")
    parser.add_argument(
        "--from-github-repo",
        help="Optional public community GitHub repo (e.g. shuaizenge/ai-girls) to download locally.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path.cwd() / "local-ai-pets",
        help="Output folder for local personal pet packs (keep outside git repo!).",
    )
    args = parser.parse_args(argv)

    if args.list or (not args.source_dir and not args.from_github_repo):
        data = json.loads(CATALOG_FILE.read_text(encoding="utf-8-sig"))
        print(f"Researched AI-Chan Personas ({len(data.get('entries', []))}):")
        for i, entry in enumerate(data.get("entries", []), 1):
            print(f"  {i:02d}. {entry['name']} [{entry['brandOrWork']}]")
            print(f"      Keywords: {', '.join(entry.get('searchKeywords', []))}")
            print(f"      Channel : {entry.get('officialChannel', '')}")
        return 0

    if args.source_dir:
        built = pack_from_directory(args.source_dir, args.out_dir)
    else:
        built = fetch_github_zip(args.from_github_repo, args.out_dir)
    print(f"Built {len(built)} local AI-chan packs into {args.out_dir}:")
    for p in built:
        print(f"  - {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
