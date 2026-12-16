#!/usr/bin/env python3
"""Community Pet Pack Builder — convert any 2x2 white-background sprite sheet or single image
into an installable transparent RGBA WebP companion pet pack under assets/pets/<id>/.

Requires Pillow (`pip install pillow` or `uv run --with pillow python scripts/pet_pack_builder.py ...`).
"""

from __future__ import annotations

import argparse
from collections import deque
import json
from pathlib import Path
import re
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
PETS_ROOT = REPO_ROOT / "assets" / "pets"
POSES = ("idle", "study", "cheer", "celebrate")
SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9_-]{0,40}$")


def remove_white_bg(img, *, thresh: int = 236, sat_tol: int = 24):
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    visited = [[False] * w for _ in range(h)]
    q = deque()

    def is_bg(r: int, g: int, b: int) -> bool:
        return min(r, g, b) >= thresh and (max(r, g, b) - min(r, g, b)) <= sat_tol

    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if is_bg(r, g, b) and not visited[y][x]:
                visited[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, _ = px[x, y]
            if is_bg(r, g, b) and not visited[y][x]:
                visited[y][x] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        px[cx, cy] = (0, 0, 0, 0)
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                r, g, b, _ = px[nx, ny]
                if is_bg(r, g, b):
                    visited[ny][nx] = True
                    q.append((nx, ny))
    return rgba


def fit_square_256(rgba):
    from PIL import Image

    bbox = rgba.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)
    canvas = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    scale = min(228 / max(1, rgba.width), 228 / max(1, rgba.height))
    nw, nh = max(1, round(rgba.width * scale)), max(1, round(rgba.height * scale))
    resized = rgba.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.alpha_composite(resized, ((256 - nw) // 2, (256 - nh) // 2))
    return canvas


def build_pack(
    source: Path,
    pet_id: str,
    name: str,
    *,
    category: str = "anime",
    role_tag: str = "社区扩展桌宠",
    tagline: str = "自定义扩展二次元伴学伙伴",
    symbol: str = "✦",
    single_image: bool = False,
    license_id: str = "MIT",
    attribution: str = "Local user custom pet pack",
    source_type: str = "original-mascot",
    recommended_skin: str = "",
    audio_preset: str = "",
    out_root: Path = PETS_ROOT,
) -> Path:
    from PIL import Image

    if not SAFE_ID.fullmatch(pet_id):
        raise ValueError(f"Invalid pet id: {pet_id!r} (use lowercase letters, digits, '-' or '_')")
    im = Image.open(source).convert("RGBA")
    out_dir = out_root / pet_id
    out_dir.mkdir(parents=True, exist_ok=True)

    if single_image:
        cleaned = fit_square_256(remove_white_bg(im) if im.mode != "RGBA" or im.getpixel((0, 0))[3] > 200 else im)
        for pose in POSES:
            cleaned.save(out_dir / f"{pose}.webp", format="WEBP", quality=86, method=6)
    else:
        w, h = im.size
        mw, mh = w // 2, h // 2
        cells = {
            "idle": im.crop((0, 0, mw, mh)),
            "study": im.crop((mw, 0, w, mh)),
            "cheer": im.crop((0, mh, mw, h)),
            "celebrate": im.crop((mw, mh, w, h)),
        }
        for pose, cell in cells.items():
            cleaned = fit_square_256(remove_white_bg(cell))
            cleaned.save(out_dir / f"{pose}.webp", format="WEBP", quality=86, method=6)

    meta = {
        "id": pet_id,
        "order": 80,
        "category": category,
        "name": name,
        "enName": pet_id.replace("-", " ").title(),
        "roleTag": role_tag,
        "tagline": tagline,
        "recommendedSkin": recommended_skin if (recommended_skin and SAFE_ID.fullmatch(recommended_skin)) else "",
        "symbol": symbol,
        "auraA": "rgba(56,208,255,.30)",
        "auraB": "rgba(139,133,255,.18)",
        "orbit": "#2f7bff",
        "orbitDark": "#56d2ff",
        "sourceType": source_type if source_type in ("oss-community", "cc-licensed", "original-mascot") else "original-mascot",
        "license": license_id or "MIT",
        "attribution": attribution or "Local user custom pet pack",
        "originNote": "Created locally via scripts/pet_pack_builder.py",
        "verified": True,
        "audioProfile": {
            "preset": audio_preset or f"{pet_id}-chime",
            "waveform": "triangle",
            "baseHz": 523.25,
            "scale": [0, 2, 4, 7, 9, 12],
            "harmRatio": 2.0,
            "harmMix": 0.24,
            "filterFreq": 2600,
            "glide": 0.03,
            "tempoMs": 82,
        },
        "lines": {
            "greetings": [f"{name} 已上岗！今天这章我们一起稳稳拿下～"],
            "pokes": [f"戳 {name} 干嘛呀，快去背下一条重点！", "再刷两道题，我给你撒星星～"],
            "study": ["保持节奏，先记住关键词再展开表述。"],
            "cheer": ["干得漂亮！状态拉满继续往前推！"],
            "celebrate": ["全章掌握突破！考试稳操胜券！"],
        },
    }
    (out_dir / "pet.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return out_dir


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Build a transparent RGBA WebP pet pack from a 2x2 sheet or single image.")
    parser.add_argument("source", type=Path, help="Path to source 2x2 sprite sheet or single character image.")
    parser.add_argument("--id", required=True, help="Pet slug ID (e.g. my-anime-pet).")
    parser.add_argument("--name", required=True, help="Display name (e.g. 苍穹旅人).")
    parser.add_argument("--category", choices=("ai", "anime", "mascot"), default="anime")
    parser.add_argument("--role", default="社区扩展桌宠")
    parser.add_argument("--tagline", default="自定义扩展二次元伴学伙伴")
    parser.add_argument("--symbol", default="✦")
    parser.add_argument("--single", action="store_true", help="Treat input as a single portrait rather than a 2x2 sheet.")
    parser.add_argument("--license", dest="license_id", default="MIT", help="SPDX or attribution license label.")
    parser.add_argument("--attribution", default="Local user custom pet pack", help="URL-free author/source credit.")
    parser.add_argument("--source-type", dest="source_type", choices=("oss-community", "cc-licensed", "original-mascot"), default="original-mascot")
    parser.add_argument("--recommended-skin", dest="recommended_skin", default="", help="Optional skin slug to link.")
    parser.add_argument("--audio-preset", dest="audio_preset", default="", help="Optional Web Audio timbre preset id.")
    args = parser.parse_args(argv)
    dest = build_pack(
        args.source, args.id, args.name,
        category=args.category, role_tag=args.role, tagline=args.tagline,
        symbol=args.symbol, single_image=args.single,
        license_id=args.license_id, attribution=args.attribution,
        source_type=args.source_type, recommended_skin=args.recommended_skin,
        audio_preset=args.audio_preset,
    )
    print(f"Created pet pack: {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
