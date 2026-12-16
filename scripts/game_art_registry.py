"""Load commercial-grade offline game UI & stage artwork under assets/game-art/."""

from __future__ import annotations

from base64 import b64encode
from pathlib import Path
import re

ASSETS = Path(__file__).resolve().parents[1] / "assets"
_SAFE_KEY = re.compile(r"^[a-z0-9][a-z0-9_-]{0,48}$")


def build_game_art_bundle(assets: Path = ASSETS) -> dict[str, str]:
    """Return {asset_key: 'data:image/webp;base64,...'} for all validated WebP game art files."""
    root = Path(assets) / "game-art"
    if not root.is_dir():
        return {}
    bundle: dict[str, str] = {}
    for path in sorted(root.glob("*.webp")):
        key = path.stem.strip()
        if not _SAFE_KEY.fullmatch(key):
            continue
        try:
            raw = path.read_bytes()
        except OSError:
            continue
        if len(raw) < 20 or raw[:4] != b"RIFF" or raw[8:12] != b"WEBP":
            continue
        bundle[key] = "data:image/webp;base64," + b64encode(raw).decode("ascii")
    return bundle
