"""Load, expand, and compile the pluggable multi-genre skin preset registry."""

from __future__ import annotations

import json
from pathlib import Path
import re

ASSETS = Path(__file__).resolve().parents[1] / "assets"
SKINS_FILE = ASSETS / "skins" / "skins_registry.json"
_SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9_-]{0,40}$")
_SAFE_CSS_VAL = re.compile(r"^[#(),.%a-zA-Z0-9\s/-]{1,80}$")
_SAFE_SWATCH = re.compile(r"^#[0-9a-fA-F]{3,8}$")
_SAFE_HEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
_ALLOWED_STYLE_VARIANTS = frozenset({"glass", "editorial", "cyber", "ink", "retro", "minimal"})


def _is_safe_css(val: str) -> bool:
    return bool(val) and "url(" not in val.casefold() and "//" not in val and bool(_SAFE_CSS_VAL.fullmatch(val))


def _parse_hex(val: str) -> tuple[int, int, int] | None:
    s = val.strip()
    if not _SAFE_HEX.fullmatch(s):
        return None
    if len(s) == 4:
        return tuple(int(c * 2, 16) for c in s[1:])  # type: ignore[return-value]
    return int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16)


def _norm_hex(val: str) -> str | None:
    rgb = _parse_hex(val)
    if rgb is None:
        return None
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def _mix_hex(hex_a: str, hex_b: str, t: float) -> str:
    ra, ga, ba = _parse_hex(hex_a) or (0, 0, 0)
    rb, gb, bb = _parse_hex(hex_b) or (255, 255, 255)
    t = max(0.0, min(1.0, t))
    r = round(ra * (1.0 - t) + rb * t)
    g = round(ga * (1.0 - t) + gb * t)
    b = round(ba * (1.0 - t) + bb * t)
    return f"#{r:02X}{g:02X}{b:02X}"


def _rgba_str(hex_c: str, alpha: float) -> str:
    r, g, b = _parse_hex(hex_c) or (0, 0, 0)
    a = f"{alpha:.2f}".lstrip("0")
    if a == ".00":
        a = "0"
    return f"rgba({r},{g},{b},{a})"


def _expand_tokens(raw_tokens: object, dark: bool) -> dict[str, str] | None:
    if not isinstance(raw_tokens, list) or len(raw_tokens) < 5:
        return None
    normed = [_norm_hex(str(x)) for x in raw_tokens[:6]]
    if any(c is None for c in normed[:5]):
        return None
    paper, accent, grad_start, grad_end, wash = (c for c in normed[:5] if c is not None)
    grad_mid = normed[5] if len(normed) >= 6 and normed[5] is not None else _mix_hex(grad_start, grad_end, 0.5)
    if not dark:
        return {
            "paper": paper,
            "glassSide": _mix_hex(paper, grad_start, 0.06),
            "sub": _mix_hex(paper, wash, 0.65),
            "accent": accent,
            "accentFill": accent,
            "wash": wash,
            "ringWait": _mix_hex(accent, paper, 0.48),
            "glow": _rgba_str(grad_start, 0.20),
            "glow2": _rgba_str(grad_end, 0.16),
            "glow3": _rgba_str(grad_mid, 0.13),
            "beam": _rgba_str(_mix_hex(paper, "#FFFFFF", 0.55), 0.78),
            "arc": _rgba_str(accent, 0.55),
            "frameBg": _mix_hex(paper, wash, 0.70),
            "wordmarkA": _mix_hex(accent, "#0F172A", 0.22),
            "wordmarkB": _mix_hex(grad_end, "#0F172A", 0.26),
            "gradStart": grad_start,
            "gradMid": grad_mid,
            "gradEnd": grad_end,
            "surfaceGlass": "rgba(255,255,255,.78)",
            "cardBorder": "rgba(255,255,255,.68)",
        }
    return {
        "paper": paper,
        "glassSide": _mix_hex(paper, "#FFFFFF", 0.04),
        "sub": _mix_hex(paper, "#FFFFFF", 0.08),
        "accent": accent,
        "accentFill": _mix_hex(accent, paper, 0.32),
        "wash": wash,
        "ringWait": _mix_hex(accent, grad_end, 0.45),
        "glow": _rgba_str(grad_start, 0.26),
        "glow2": _rgba_str(grad_end, 0.20),
        "glow3": _rgba_str(grad_mid, 0.18),
        "beam": _rgba_str(_mix_hex(accent, "#FFFFFF", 0.25), 0.18),
        "arc": _rgba_str(accent, 0.48),
        "frameBg": _mix_hex(paper, wash, 0.35),
        "wordmarkA": _mix_hex(grad_start, "#F8FAFC", 0.24),
        "wordmarkB": _mix_hex(grad_end, "#F8FAFC", 0.24),
        "gradStart": grad_start,
        "gradMid": grad_mid,
        "gradEnd": grad_end,
        "surfaceGlass": _rgba_str(_mix_hex(paper, "#FFFFFF", 0.06), 0.76),
        "cardBorder": _rgba_str(accent, 0.22),
    }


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

_COMPACT_PALETTE_TO_VAR = (
    ("paper", "--paper"),
    ("accent", "--accent"),
    ("wash", "--wash"),
    ("gradStart", "--skin-grad-a"),
    ("gradEnd", "--skin-grad-c"),
)


def _strip_urls(value: object) -> str:
    text = str(value or "").strip()
    if re.search(r"https?://|//", text, re.I):
        return ""
    return text


def _parse_registry(assets: Path = ASSETS) -> tuple[dict, list[tuple[dict, bool]]]:
    path = Path(assets) / "skins" / "skins_registry.json"
    if not path.is_file():
        return {"version": "7.2.0", "defaultSkin": "auto", "categories": []}, []
    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    parsed: list[tuple[dict, bool]] = []
    seen_ids: set[str] = set()
    for row in raw.get("skins", []):
        if not isinstance(row, dict):
            continue
        sid = str(row.get("id", "")).strip()
        if not _SAFE_ID.fullmatch(sid) or sid in seen_ids:
            continue
        has_full = isinstance(row.get("light"), dict) and isinstance(row.get("dark"), dict)
        if has_full:
            light_pal = dict(row["light"])
            dark_pal = dict(row["dark"])
            is_compact = False
        else:
            tokens = row.get("tokens")
            if not isinstance(tokens, dict):
                continue
            light_pal = _expand_tokens(tokens.get("l"), dark=False)
            dark_pal = _expand_tokens(tokens.get("d"), dark=True)
            if light_pal is None or dark_pal is None:
                continue
            is_compact = True

        seen_ids.add(sid)
        style_variant = str(row.get("styleVariant", "glass")).strip().lower()
        if style_variant not in _ALLOWED_STYLE_VARIANTS:
            style_variant = "glass"
        clean_row = {
            "id": sid,
            "category": str(row.get("category", "anime")).strip() or "anime",
            "genre": _strip_urls(row.get("genre", "")),
            "styleVariant": style_variant,
            "name": _strip_urls(row.get("name", sid)) or sid,
            "enName": _strip_urls(row.get("enName", "")),
            "badge": _strip_urls(row.get("badge", "")),
            "recommendedPet": str(row.get("recommendedPet", "")).strip(),
            "tagline": _strip_urls(row.get("tagline", "")),
            "swatches": [],
            "light": light_pal,
            "dark": dark_pal,
        }
        raw_swatches = row.get("swatches")
        if isinstance(raw_swatches, list):
            clean_row["swatches"] = [
                str(c).strip() for c in raw_swatches if isinstance(c, str) and _SAFE_SWATCH.fullmatch(c.strip())
            ]
        parsed.append((clean_row, is_compact))

    categories = [
        {"id": str(c["id"]).strip(), "name": _strip_urls(c["name"])}
        for c in raw.get("categories", [])
        if isinstance(c, dict) and _SAFE_ID.fullmatch(str(c.get("id", "")).strip()) and _strip_urls(c.get("name", ""))
    ]
    meta = {
        "version": str(raw.get("version", "7.2.0")),
        "defaultSkin": str(raw.get("defaultSkin", "auto")),
        "categories": categories,
    }
    return meta, parsed


def load_skins(assets: Path = ASSETS) -> dict:
    meta, parsed = _parse_registry(assets)
    return {
        "version": meta["version"],
        "defaultSkin": meta["defaultSkin"],
        "categories": meta["categories"],
        "skins": [row for row, _ in parsed],
    }


def load_client_skins(assets: Path = ASSETS) -> dict:
    """Return slim client-side skin metadata (omitting light/dark/tokens to stay <= 95 KB)."""
    meta, parsed = _parse_registry(assets)
    slim = [
        {
            "id": row["id"],
            "category": row["category"],
            "genre": row["genre"],
            "styleVariant": row["styleVariant"],
            "name": row["name"],
            "enName": row["enName"],
            "badge": row["badge"],
            "recommendedPet": row["recommendedPet"],
            "tagline": row["tagline"],
            "swatches": row["swatches"],
        }
        for row, _ in parsed
    ]
    return {
        "version": meta["version"],
        "defaultSkin": meta["defaultSkin"],
        "categories": meta["categories"],
        "skins": slim,
    }


def build_skins_css(assets: Path = ASSETS) -> str:
    """Compile validated CSS variable blocks and styleVariant rules for all skins."""
    _, parsed = _parse_registry(assets)
    blocks = [
        "/* ===== v7.2 Pluggable Multi-Genre Gradient Skins (Light & Dark) ===== */",
        ":root{--skin-grad-a:#38D0FF;--skin-grad-b:#2F7BFF;--skin-grad-c:#8B85FF;--theme-glow-3:rgba(47,123,255,.10);}",
        # Shared color-mix derivations for compact skins; :where(...) keeps specificity equal to single-skin rules
        # so legacy full-dict skins placed below override these 12 variables cleanly.
        ":root[data-skin]:where(:not([data-skin=auto])){"
        "--skin-grad-b:color-mix(in srgb,var(--skin-grad-a) 50%,var(--skin-grad-c));"
        "--theme-wordmark-a:color-mix(in srgb,var(--accent) 78%,#0F172A);"
        "--theme-wordmark-b:color-mix(in srgb,var(--skin-grad-c) 74%,#0F172A);"
        "--glass-side:color-mix(in srgb,var(--paper) 94%,var(--skin-grad-a));"
        "--sub:color-mix(in srgb,var(--paper) 74%,var(--wash));"
        "--accent-fill:var(--accent);"
        "--ring-wait:color-mix(in srgb,var(--accent) 52%,var(--paper));"
        "--theme-glow:color-mix(in srgb,var(--skin-grad-a) 20%,transparent);"
        "--theme-glow-2:color-mix(in srgb,var(--skin-grad-c) 16%,transparent);"
        "--theme-glow-3:color-mix(in srgb,var(--skin-grad-b) 13%,transparent);"
        "--theme-beam:color-mix(in srgb,var(--paper) 45%,rgba(255,255,255,.78));"
        "--theme-arc:color-mix(in srgb,var(--accent) 55%,transparent);"
        "--theme-frame-bg:color-mix(in srgb,var(--paper) 70%,var(--wash));"
        "--theme-surface-glass:rgba(255,255,255,.78);"
        "--theme-card-border:rgba(255,255,255,.68);}",
        ":root[data-theme=dark][data-skin]:where(:not([data-skin=auto])){"
        "--skin-grad-b:color-mix(in srgb,var(--skin-grad-a) 50%,var(--skin-grad-c));"
        "--theme-wordmark-a:color-mix(in srgb,var(--skin-grad-a) 76%,#F8FAFC);"
        "--theme-wordmark-b:color-mix(in srgb,var(--skin-grad-c) 76%,#F8FAFC);"
        "--glass-side:color-mix(in srgb,var(--paper) 96%,#fff);"
        "--sub:color-mix(in srgb,var(--paper) 92%,#fff);"
        "--accent-fill:color-mix(in srgb,var(--accent) 68%,var(--paper));"
        "--ring-wait:color-mix(in srgb,var(--accent) 55%,var(--skin-grad-c));"
        "--theme-glow:color-mix(in srgb,var(--skin-grad-a) 26%,transparent);"
        "--theme-glow-2:color-mix(in srgb,var(--skin-grad-c) 20%,transparent);"
        "--theme-glow-3:color-mix(in srgb,var(--skin-grad-b) 18%,transparent);"
        "--theme-beam:color-mix(in srgb,var(--accent) 18%,transparent);"
        "--theme-arc:color-mix(in srgb,var(--accent) 48%,transparent);"
        "--theme-frame-bg:color-mix(in srgb,var(--paper) 65%,var(--wash));"
        "--theme-surface-glass:color-mix(in srgb,var(--paper) 88%,rgba(255,255,255,.12));"
        "--theme-card-border:color-mix(in srgb,var(--accent) 22%,transparent);}",
    ]
    for skin, is_compact in parsed:
        sid = skin["id"]
        var_map = _COMPACT_PALETTE_TO_VAR if is_compact else _PALETTE_TO_VAR
        for mode, selector in (
            ("light", f":root[data-skin={sid}]"),
            ("dark", f":root[data-theme=dark][data-skin={sid}]"),
        ):
            pal = skin.get(mode, {})
            decls = []
            for key, css_var in var_map:
                val = str(pal.get(key, "")).strip()
                if _is_safe_css(val):
                    decls.append(f"{css_var}:{val}")
            if decls:
                blocks.append(f"{selector}{{{';'.join(decls)}}}")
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
        ":root[data-skin]:not([data-skin=auto]) .ed-cloud-wordmark{"
        "background-image:linear-gradient(108deg,var(--theme-wordmark-a) 0%,var(--skin-grad-b) 52%,var(--theme-wordmark-b) 100%);}"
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
        "border-color:color-mix(in srgb,var(--accent) 24%,var(--line));background:var(--paper);overflow:hidden;}"
    )
    blocks.append(
        ":root[data-skin]:not([data-skin=auto]) .ed-torn-fade{"
        "background:"
        "linear-gradient(90deg,color-mix(in srgb,var(--paper) 95%,transparent) 0%,"
        "color-mix(in srgb,var(--paper) 84%,transparent) 48%,"
        "color-mix(in srgb,var(--skin-grad-a) 15%,transparent) 74%,"
        "color-mix(in srgb,var(--skin-grad-c) 19%,transparent) 100%),"
        "linear-gradient(180deg,transparent 56%,color-mix(in srgb,var(--paper) 74%,transparent) 86%,color-mix(in srgb,var(--paper) 98%,transparent) 100%);}"
    )
    # 6 Shared styleVariant rules (glass, editorial, cyber, ink, retro, minimal)
    blocks.extend([
        ":root[data-skin-style=glass] #content .panel{border-radius:20px}",
        ":root[data-skin-style=glass] .pg-tab{border-radius:999px}",
        ":root[data-skin-style=editorial] #content .panel{border-radius:12px;border-color:color-mix(in srgb,var(--accent) 24%,var(--line));box-shadow:0 4px 20px -12px rgba(15,23,42,.18)}",
        ":root[data-skin-style=editorial] .ed-torn-banner{border-bottom:2px solid color-mix(in srgb,var(--accent) 34%,var(--line))}",
        ":root[data-skin-style=editorial] .pg-tab{border-radius:8px;letter-spacing:.02em}",
        ":root[data-skin-style=cyber] #content .panel{border-radius:10px;border-color:color-mix(in srgb,var(--accent) 38%,var(--line));box-shadow:0 0 0 1px color-mix(in srgb,var(--skin-grad-a) 18%,transparent),0 14px 32px -18px color-mix(in srgb,var(--skin-grad-a) 38%,transparent)}",
        ":root[data-skin-style=cyber] .ed-torn-banner{border-bottom:2px solid var(--skin-grad-a)}",
        ":root[data-skin-style=cyber] .pg-tab{border-radius:6px;border-color:color-mix(in srgb,var(--accent) 32%,var(--line))}",
        ":root[data-skin-style=ink] #content .panel{border-radius:14px;border-color:color-mix(in srgb,var(--ink) 16%,var(--line));box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--accent) 10%,transparent),0 10px 26px -16px rgba(15,23,42,.20)}",
        ":root[data-skin-style=ink] .ed-torn-banner{border-top:2px solid color-mix(in srgb,var(--accent) 45%,transparent);border-bottom:1px solid color-mix(in srgb,var(--ink) 16%,var(--line))}",
        ":root[data-skin-style=ink] .pg-tab{border-radius:10px}",
        ":root[data-skin-style=retro] #content .panel{border-radius:10px;border:1.5px solid color-mix(in srgb,var(--ink) 26%,var(--line));box-shadow:3px 3px 0 color-mix(in srgb,var(--accent) 28%,transparent)}",
        ":root[data-skin-style=retro] .ed-torn-banner{border-bottom:2px dashed color-mix(in srgb,var(--accent) 46%,var(--line))}",
        ":root[data-skin-style=retro] .pg-tab{border-radius:8px;box-shadow:2px 2px 0 color-mix(in srgb,var(--accent) 24%,transparent)}",
        ":root[data-skin-style=minimal] #content .panel{border-radius:12px;box-shadow:0 1px 4px rgba(15,23,42,.05);border-color:color-mix(in srgb,var(--ink) 10%,var(--line))}",
        ":root[data-skin-style=minimal] .ed-torn-banner{border-bottom:1px solid var(--line)}",
        ":root[data-skin-style=minimal] .pg-tab{border-radius:9px}",
    ])
    return "\n".join(blocks)
