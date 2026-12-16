"""Load and validate the pluggable gradient skin preset registry."""

from __future__ import annotations

import json
from pathlib import Path
import re

ASSETS = Path(__file__).resolve().parents[1] / "assets"
SKINS_FILE = ASSETS / "skins" / "skins_registry.json"
_SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9_-]{0,40}$")
_SAFE_CSS_VAL = re.compile(r"^[#(),.%a-zA-Z0-9\s/-]{1,80}$")
_SAFE_SWATCH = re.compile(r"^#[0-9a-fA-F]{3,8}$")


def _is_safe_css(val: str) -> bool:
    return bool(val) and "url(" not in val.casefold() and bool(_SAFE_CSS_VAL.fullmatch(val))

_PALETTE_TO_VAR = (
    ("paper", "--paper"),
    ("glassSide", "--glass-side"),
    ("sub", "--sub"),
    ("accent", "--accent"),
    ("accentFill", "--accent-fill"),
    ("wash", "--wash"),
    ("ringWait", "--ring-wait"),
    ("glow", "--theme-glow"),
    ("glow2", "--theme-glow-2"),
    ("glow3", "--theme-glow-3"),
    ("beam", "--theme-beam"),
    ("arc", "--theme-arc"),
    ("frameBg", "--theme-frame-bg"),
    ("wordmarkA", "--theme-wordmark-a"),
    ("wordmarkB", "--theme-wordmark-b"),
    ("gradStart", "--skin-grad-a"),
    ("gradMid", "--skin-grad-b"),
    ("gradEnd", "--skin-grad-c"),
    ("surfaceGlass", "--theme-surface-glass"),
    ("cardBorder", "--theme-card-border"),
)


def load_skins(assets: Path = ASSETS) -> dict:
    path = Path(assets) / "skins" / "skins_registry.json"
    if not path.is_file():
        return {"version": "7.0.0", "defaultSkin": "auto", "skins": []}
    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    skins = []
    for row in raw.get("skins", []):
        if not isinstance(row, dict):
            continue
        sid = str(row.get("id", "")).strip()
        if not _SAFE_ID.fullmatch(sid):
            continue
        if not isinstance(row.get("light"), dict) or not isinstance(row.get("dark"), dict):
            continue
        clean_row = dict(row)
        raw_swatches = row.get("swatches")
        if isinstance(raw_swatches, list):
            clean_row["swatches"] = [
                str(c).strip() for c in raw_swatches if isinstance(c, str) and _SAFE_SWATCH.fullmatch(c.strip())
            ]
        skins.append(clean_row)
    categories = [
        {"id": str(c["id"]).strip(), "name": str(c["name"]).strip()}
        for c in raw.get("categories", [])
        if isinstance(c, dict) and _SAFE_ID.fullmatch(str(c.get("id", "")).strip()) and str(c.get("name", "")).strip()
    ]
    return {
        "version": str(raw.get("version", "7.0.0")),
        "defaultSkin": str(raw.get("defaultSkin", "auto")),
        "categories": categories,
        "skins": skins,
    }


def build_skins_css(assets: Path = ASSETS) -> str:
    """Compile validated CSS variable blocks for all pluggable gradient skins (light + dark)."""
    reg = load_skins(assets)
    blocks = [
        "/* ===== v7.0 Pluggable Liquid-Glass Gradient Skins (Light & Dark) ===== */",
        ":root{--skin-grad-a:#38D0FF;--skin-grad-b:#2F7BFF;--skin-grad-c:#8B85FF;--theme-glow-3:rgba(47,123,255,.10);}",
    ]
    for skin in reg["skins"]:
        sid = skin["id"]
        for mode, selector in (
            ("light", f":root[data-skin={sid}]"),
            ("dark", f":root[data-theme=dark][data-skin={sid}]"),
        ):
            pal = skin.get(mode, {})
            decls = []
            for key, css_var in _PALETTE_TO_VAR:
                val = str(pal.get(key, "")).strip()
                if _is_safe_css(val):
                    decls.append(f"{css_var}:{val}")
            if decls:
                blocks.append(f"{selector}{{{';'.join(decls)};}}")
    blocks.append(
        ":root[data-skin]:not([data-skin=auto]) #qimo-ambient-backdrop .amb-veil{"
        "background:"
        "radial-gradient(ellipse 76% 56% at 12% 8%,var(--theme-glow),transparent 62%),"
        "radial-gradient(ellipse 72% 56% at 88% 12%,var(--theme-glow-2),transparent 62%),"
        "radial-gradient(ellipse 88% 66% at 50% 98%,var(--theme-glow-3),transparent 68%),"
        "linear-gradient(140deg,color-mix(in srgb,var(--skin-grad-a) 11%,var(--paper)) 0%,"
        "color-mix(in srgb,var(--paper) 80%,transparent) 52%,"
        "color-mix(in srgb,var(--skin-grad-c) 12%,var(--paper)) 100%);}"
    )
    blocks.append(
        ":root[data-skin]:not([data-skin=auto]) .starpet-prog-fill,"
        ":root[data-skin]:not([data-skin=auto]) .m-splash-bar-fill{"
        "background:linear-gradient(90deg,var(--skin-grad-a) 0%,var(--skin-grad-b) 55%,var(--skin-grad-c) 100%)!important;}"
    )
    blocks.append(
        ":root[data-skin]:not([data-skin=auto]) .m-splash-wordmark{"
        "background:linear-gradient(120deg,var(--skin-grad-a),var(--skin-grad-b),var(--skin-grad-c));"
        "-webkit-background-clip:text;background-clip:text;color:transparent;}"
    )
    blocks.append(
        ":root[data-skin]:not([data-skin=auto]) .ed-mega-clock-card{"
        "border-color:color-mix(in srgb,var(--accent) 26%,var(--line));"
        "background:linear-gradient(125deg,color-mix(in srgb,var(--skin-grad-a) 10%,var(--surface)) 0%,"
        "color-mix(in srgb,var(--paper) 88%,transparent) 52%,"
        "color-mix(in srgb,var(--skin-grad-c) 12%,var(--surface)) 100%);}"
    )
    blocks.append(
        ":root[data-skin]:not([data-skin=auto]) .ed-mega-clock-eyebrow,"
        ":root[data-skin]:not([data-skin=auto]) .ed-clock-num{"
        "background-image:linear-gradient(125deg,var(--skin-grad-a) 0%,var(--skin-grad-b) 52%,var(--skin-grad-c) 100%);}"
    )
    blocks.append(
        ":root[data-skin]:not([data-skin=auto]) .ed-clock-config-btn{"
        "border-color:color-mix(in srgb,var(--accent) 36%,var(--line))!important;"
        "background:color-mix(in srgb,var(--accent) 10%,var(--surface))!important;"
        "color:var(--accent)!important;}"
    )
    blocks.append(
        ":root[data-skin]:not([data-skin=auto]) .hero-progress strong,"
        ":root[data-skin]:not([data-skin=auto]) .hero-progress .ring-pct,"
        ":root[data-skin]:not([data-skin=auto]) .starpet-quest-item strong{"
        "color:var(--accent);}"
    )
    blocks.append(
        ":root[data-skin]:not([data-skin=auto]) .ed-torn-banner{"
        "border-color:color-mix(in srgb,var(--accent) 24%,var(--line));}"
    )
    blocks.append(
        ":root[data-skin]:not([data-skin=auto]) .ed-torn-fade{"
        "background:"
        "linear-gradient(90deg,color-mix(in srgb,var(--paper) 95%,transparent) 0%,"
        "color-mix(in srgb,var(--paper) 82%,transparent) 48%,"
        "color-mix(in srgb,var(--skin-grad-a) 16%,transparent) 74%,"
        "color-mix(in srgb,var(--skin-grad-c) 20%,transparent) 100%);}"
    )
    return "\n".join(blocks)
