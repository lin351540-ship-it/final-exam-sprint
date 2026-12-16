"""Auto-discover pluggable transparent RGBA WebP companion pets under assets/pets/."""

from __future__ import annotations

from base64 import b64encode
import json
from pathlib import Path
import re

ASSETS = Path(__file__).resolve().parents[1] / "assets"
POSES = ("idle", "study", "cheer", "celebrate")
_SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9_-]{0,40}$")
_SAFE_COLOR = re.compile(r"^[#(),.%a-zA-Z0-9\s-]{1,48}$")


def _encode_webp(path: Path) -> str:
    if not path.is_file():
        return ""
    raw = path.read_bytes()
    if len(raw) < 20 or raw[:4] != b"RIFF" or raw[8:12] != b"WEBP":
        return ""
    return "data:image/webp;base64," + b64encode(raw).decode("ascii")


def build_pet_bundle(assets: Path = ASSETS) -> list[dict]:
    """Return ordered list of pluggable companion pets with inline base64 RGBA WebP sprites."""
    pets_root = Path(assets) / "pets"
    if not pets_root.is_dir():
        return []
    found = []
    for sub in sorted(pets_root.iterdir()):
        if not sub.is_dir() or sub.name.startswith("."):
            continue
        meta_path = sub / "pet.json"
        if not meta_path.is_file():
            continue
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            continue
        pid = str(meta.get("id") or sub.name).strip()
        if not _SAFE_ID.fullmatch(pid):
            continue
        sprites = {}
        for pose in POSES:
            uri = _encode_webp(sub / f"{pose}.webp")
            if uri:
                sprites[pose] = uri
        if not sprites.get("idle"):
            continue
        for pose in POSES:
            sprites.setdefault(pose, sprites["idle"])
        aura_a = str(meta.get("auraA", "rgba(56,208,255,.30)"))
        aura_b = str(meta.get("auraB", "rgba(139,133,255,.18)"))
        orbit = str(meta.get("orbit", "#2f7bff"))
        orbit_dark = str(meta.get("orbitDark", "#56d2ff"))
        cat = str(meta.get("category", "mascot")).strip()
        if cat not in ("ai", "anime", "mascot"):
            cat = "mascot"
        found.append({
            "id": pid,
            "order": int(meta.get("order", 99)),
            "category": cat,
            "name": str(meta.get("name", pid)),
            "enName": str(meta.get("enName", pid.title())),
            "roleTag": str(meta.get("roleTag", "伴学伙伴")),
            "tagline": str(meta.get("tagline", "")),
            "symbol": str(meta.get("symbol", "✦"))[:4],
            "auraA": aura_a if _SAFE_COLOR.fullmatch(aura_a) else "rgba(56,208,255,.30)",
            "auraB": aura_b if _SAFE_COLOR.fullmatch(aura_b) else "rgba(139,133,255,.18)",
            "orbit": orbit if _SAFE_COLOR.fullmatch(orbit) else "#2f7bff",
            "orbitDark": orbit_dark if _SAFE_COLOR.fullmatch(orbit_dark) else "#56d2ff",
            "lines": meta.get("lines") if isinstance(meta.get("lines"), dict) else {},
            "sprites": sprites,
        })
    found.sort(key=lambda item: (item["order"], item["id"]))
    return found


def build_pets_css(assets: Path = ASSETS) -> str:
    """Emit Hash-CSP-safe per-pet CSS aura/orbit variable rules."""
    pets = build_pet_bundle(assets)
    lines = ["/* ===== v7.0 Pluggable Companion Pet Aura/Orbit Variables ===== */"]
    for pet in pets:
        pid = pet["id"]
        lines.append(
            f":root[data-pet={pid}]{{--pet-aura-a:{pet['auraA']};--pet-aura-b:{pet['auraB']};--pet-orbit:{pet['orbit']};}}"
        )
        lines.append(
            f":root[data-theme=dark][data-pet={pid}]{{--pet-orbit:{pet['orbitDark']};}}"
        )
    return "\n".join(lines)
