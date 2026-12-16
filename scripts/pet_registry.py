"""Auto-discover pluggable transparent RGBA WebP companion pets, MIT AI badges, and Track-2 catalog."""

from __future__ import annotations

from base64 import b64encode
import json
from pathlib import Path
import re
from typing import Any

ASSETS = Path(__file__).resolve().parents[1] / "assets"
POSES = ("idle", "study", "cheer", "celebrate")
_SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9_-]{0,40}$")
_SAFE_COLOR = re.compile(r"^[#(),.%a-zA-Z0-9\s-]{1,48}$")
_SAFE_REF = re.compile(r"^[a-zA-Z0-9_./#-]{1,120}$")
_ALLOWED_WAVES = frozenset({"sine", "triangle", "square", "sawtooth"})
_ALLOWED_SOURCE_TYPES = frozenset({"oss-community", "cc-licensed", "original-mascot"})
_URL_SCHEME_RE = re.compile(r"https?://\S+", re.I)
_PROTO_REL_RE = re.compile(r"(^|[\s\"'(])//\S+")


def _strip_urls(text: str) -> str:
    """Remove any http(s):// or protocol-relative // tokens so themeBundle stays 100% offline/CSP-clean."""
    cleaned = _URL_SCHEME_RE.sub("", text)
    cleaned = _PROTO_REL_RE.sub(lambda m: m.group(1), cleaned)
    return cleaned.strip()


def _sanitize_value(val: Any) -> Any:
    if isinstance(val, str):
        return _strip_urls(val)
    if isinstance(val, list):
        return [_sanitize_value(x) for x in val]
    if isinstance(val, dict):
        out: dict[str, Any] = {}
        for k, v in val.items():
            lk = str(k).casefold()
            if "url" in lk:
                continue
            out[str(k)] = _sanitize_value(v)
        return out
    return val


def _default_audio_profile(category: str, pet_id: str) -> dict[str, Any]:
    if category == "ai":
        return {
            "preset": f"{pet_id}-synth",
            "waveform": "triangle",
            "baseHz": 440.0,
            "scale": [0, 2, 4, 7, 9, 12],
            "harmRatio": 2.0,
            "harmMix": 0.24,
            "filterFreq": 2400,
            "glide": 0.03,
            "tempoMs": 82,
        }
    if category == "anime":
        return {
            "preset": f"{pet_id}-melody",
            "waveform": "sine",
            "baseHz": 523.25,
            "scale": [0, 2, 4, 7, 9, 12],
            "harmRatio": 2.0,
            "harmMix": 0.22,
            "filterFreq": 2800,
            "glide": 0.035,
            "tempoMs": 78,
        }
    return {
        "preset": f"{pet_id}-chime",
        "waveform": "triangle",
        "baseHz": 493.88,
        "scale": [0, 2, 4, 7, 9, 12],
        "harmRatio": 2.0,
        "harmMix": 0.20,
        "filterFreq": 2600,
        "glide": 0.025,
        "tempoMs": 85,
    }


def _normalize_audio_profile(raw: Any, category: str, pet_id: str) -> dict[str, Any]:
    base = _default_audio_profile(category, pet_id)
    if not isinstance(raw, dict):
        return base
    preset = _strip_urls(str(raw.get("preset") or base["preset"]))[:48]
    wave = str(raw.get("waveform") or base["waveform"]).strip().lower()
    if wave not in _ALLOWED_WAVES:
        wave = base["waveform"]
    try:
        hz = float(raw.get("baseHz", base["baseHz"]))
    except (TypeError, ValueError):
        hz = float(base["baseHz"])
    hz = round(max(110.0, min(1760.0, hz)), 2)

    raw_scale = raw.get("scale")
    scale: list[int] = []
    if isinstance(raw_scale, list):
        for note in raw_scale[:12]:
            try:
                scale.append(max(-24, min(24, int(note))))
            except (TypeError, ValueError):
                continue
    if len(scale) < 3:
        scale = list(base["scale"])

    def _clamp_float(key: str, lo: float, hi: float, digits: int = 3) -> float:
        try:
            v = float(raw.get(key, base[key]))
        except (TypeError, ValueError):
            v = float(base[key])
        return round(max(lo, min(hi, v)), digits)

    def _clamp_int(key: str, lo: int, hi: int) -> int:
        try:
            v = int(round(float(raw.get(key, base[key]))))
        except (TypeError, ValueError):
            v = int(base[key])
        return max(lo, min(hi, v))

    return {
        "preset": preset or base["preset"],
        "waveform": wave,
        "baseHz": hz,
        "scale": scale,
        "harmRatio": _clamp_float("harmRatio", 0.25, 6.0, 3),
        "harmMix": _clamp_float("harmMix", 0.0, 0.8, 3),
        "filterFreq": _clamp_int("filterFreq", 300, 8000),
        "glide": _clamp_float("glide", 0.0, 0.25, 3),
        "tempoMs": _clamp_int("tempoMs", 40, 220),
    }


def _encode_webp(path: Path) -> str:
    if not path.is_file():
        return ""
    raw = path.read_bytes()
    if len(raw) < 20 or raw[:4] != b"RIFF" or raw[8:12] != b"WEBP":
        return ""
    return "data:image/webp;base64," + b64encode(raw).decode("ascii")


def _sanitize_svg_for_data_uri(svg_text: str) -> bytes:
    """Sanitize MIT SVG icon: strip comments, script tags, external href/xlink links, keep core SVG."""
    cleaned = re.sub(r"<!--.*?-->", "", svg_text, flags=re.S)
    cleaned = re.sub(r"<script\b[^>]*>.*?</script>", "", cleaned, flags=re.I | re.S)
    cleaned = re.sub(r"<a\b[^>]*>(.*?)</a>", r"\1", cleaned, flags=re.I | re.S)
    cleaned = re.sub(r"""\s(?:xlink:)?href\s*=\s*(["'])\s*(?:https?:|//)[^"']*\1""", "", cleaned, flags=re.I)
    cleaned = re.sub(r"""url\(\s*["']?\s*(?:https?:|//)[^)]*\)""", "none", cleaned, flags=re.I)
    return cleaned.strip().encode("utf-8")


def build_ai_badges(assets: Path = ASSETS) -> dict[str, str]:
    """Return MIT-licensed AI brand SVG icons encoded as data:image/svg+xml;base64,... URIs."""
    badges_root = Path(assets) / "ai-badges"
    if not badges_root.is_dir():
        return {}
    result: dict[str, str] = {}
    for svg_path in sorted(badges_root.glob("*.svg")):
        bid = svg_path.stem.strip()
        if not _SAFE_ID.fullmatch(bid):
            continue
        try:
            text = svg_path.read_text(encoding="utf-8-sig")
        except OSError:
            continue
        if "<svg" not in text.lower():
            continue
        raw = _sanitize_svg_for_data_uri(text)
        result[bid] = "data:image/svg+xml;base64," + b64encode(raw).decode("ascii")
    return result


def load_import_catalog(assets: Path = ASSETS) -> dict[str, Any]:
    """Load Track-2 official/community AI-chan reference checklist (URL-free for themeBundle safety)."""
    catalog_path = Path(assets) / "pets" / "official_import_catalog.json"
    if not catalog_path.is_file():
        return {"version": "7.2.0", "licensePolicy": "", "entries": []}
    try:
        raw = json.loads(catalog_path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {"version": "7.2.0", "licensePolicy": "", "entries": []}
    if not isinstance(raw, dict):
        return {"version": "7.2.0", "licensePolicy": "", "entries": []}

    entries: list[dict[str, Any]] = []
    for item in raw.get("entries", []):
        if not isinstance(item, dict):
            continue
        cid = str(item.get("id") or "").strip()
        if not _SAFE_ID.fullmatch(cid):
            continue
        cat = str(item.get("category") or "ai").strip()
        if cat not in ("ai", "anime", "mascot"):
            cat = "ai"
        rec_skin = str(item.get("recommendedSkin") or "").strip()
        if rec_skin and not _SAFE_ID.fullmatch(rec_skin):
            rec_skin = ""
        badge_id = str(item.get("badgeId") or "").strip()
        if badge_id and not _SAFE_ID.fullmatch(badge_id):
            badge_id = ""
        entries.append({
            "id": cid,
            "category": cat,
            "badgeId": badge_id,
            "name": _strip_urls(str(item.get("name") or cid)),
            "brandOrWork": _strip_urls(str(item.get("brandOrWork") or "")),
            "roleTag": _strip_urls(str(item.get("roleTag") or "AI 伴学角色")),
            "visualSummary": _strip_urls(str(item.get("visualSummary") or "")),
            "searchKeywords": [
                _strip_urls(str(kw)) for kw in (item.get("searchKeywords") or []) if _strip_urls(str(kw))
            ][:8],
            "officialChannel": _strip_urls(str(item.get("officialChannel") or "")),
            "recommendedSkin": rec_skin,
            "suggestedLines": _sanitize_value(item.get("suggestedLines")) if isinstance(item.get("suggestedLines"), dict) else {},
            "audioProfile": _normalize_audio_profile(item.get("audioProfile"), cat, cid),
            "licenseNotice": _strip_urls(str(item.get("licenseNotice") or "")),
        })

    return {
        "version": _strip_urls(str(raw.get("version") or "7.2.0")),
        "licensePolicy": _strip_urls(str(raw.get("licensePolicy") or "")),
        "entries": entries,
    }


def build_pet_bundle(assets: Path = ASSETS) -> list[dict[str, Any]]:
    """Return ordered list of pluggable companion pets with inline base64 RGBA WebP sprites."""
    pets_root = Path(assets) / "pets"
    if not pets_root.is_dir():
        return []
    found: list[dict[str, Any]] = []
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
        sprites: dict[str, str] = {}
        portrait_uri = _encode_webp(sub / "portrait.webp")
        single_frame = False
        for pose in POSES:
            uri = _encode_webp(sub / f"{pose}.webp")
            if uri:
                sprites[pose] = uri
        if not sprites.get("idle") and portrait_uri:
            sprites["idle"] = portrait_uri
            single_frame = True
        if not sprites.get("idle"):
            continue
        if len(sprites) == 1:
            single_frame = True
        for pose in POSES:
            sprites.setdefault(pose, sprites["idle"])
        aura_a = str(meta.get("auraA", "rgba(56,208,255,.30)"))
        aura_b = str(meta.get("auraB", "rgba(139,133,255,.18)"))
        orbit = str(meta.get("orbit", "#2f7bff"))
        orbit_dark = str(meta.get("orbitDark", "#56d2ff"))
        cat = str(meta.get("category", "mascot")).strip()
        if cat not in ("ai", "anime", "donghua", "us_tv", "mascot"):
            cat = "mascot"
        src_type = str(meta.get("sourceType", "original-mascot")).strip()
        if src_type not in _ALLOWED_SOURCE_TYPES:
            src_type = "original-mascot"
        rec_skin = str(meta.get("recommendedSkin", "")).strip()
        if rec_skin and not _SAFE_ID.fullmatch(rec_skin):
            rec_skin = ""
        src_ref = _strip_urls(str(meta.get("sourceRef", "")).strip())
        if src_ref and not _SAFE_REF.fullmatch(src_ref):
            src_ref = ""
        lines_obj = _sanitize_value(meta.get("lines")) if isinstance(meta.get("lines"), dict) else {}
        found.append({
            "id": pid,
            "order": int(meta.get("order", 99)),
            "category": cat,
            "name": _strip_urls(str(meta.get("name", pid))),
            "enName": _strip_urls(str(meta.get("enName", pid.title()))),
            "roleTag": _strip_urls(str(meta.get("roleTag", "伴学伙伴"))),
            "tagline": _strip_urls(str(meta.get("tagline", ""))),
            "recommendedSkin": rec_skin,
            "symbol": _strip_urls(str(meta.get("symbol", "✦")))[:4] or "✦",
            "auraA": aura_a if _SAFE_COLOR.fullmatch(aura_a) else "rgba(56,208,255,.30)",
            "auraB": aura_b if _SAFE_COLOR.fullmatch(aura_b) else "rgba(139,133,255,.18)",
            "orbit": orbit if _SAFE_COLOR.fullmatch(orbit) else "#2f7bff",
            "orbitDark": orbit_dark if _SAFE_COLOR.fullmatch(orbit_dark) else "#56d2ff",
            "sourceType": src_type,
            "license": _strip_urls(str(meta.get("license", "MIT"))) or "MIT",
            "attribution": _strip_urls(str(meta.get("attribution", "final-exam-sprint-skill contributors"))),
            "originNote": _strip_urls(str(meta.get("originNote", ""))),
            "sourceRef": src_ref,
            "verified": bool(meta.get("verified", True)),
            "singleFrame": single_frame,
            "audioProfile": _normalize_audio_profile(meta.get("audioProfile"), cat, pid),
            "lines": lines_obj,
            "sprites": sprites,
        })
    found.sort(key=lambda item: (item["order"], item["id"]))
    return found


def build_client_pet_bundle(assets: Path = ASSETS) -> list[dict[str, Any]]:
    """Compact client bundle: omits duplicated pose URIs for singleFrame pets to save ~75% HTML bytes."""
    pets = build_pet_bundle(assets)
    slim: list[dict[str, Any]] = []
    for pet in pets:
        if pet.get("singleFrame"):
            copy_pet = dict(pet)
            copy_pet["sprites"] = {"idle": pet["sprites"]["idle"]}
            slim.append(copy_pet)
        else:
            slim.append(pet)
    return slim


def build_pets_css(assets: Path = ASSETS) -> str:
    """Emit Hash-CSP-safe per-pet CSS aura/orbit variable rules."""
    pets = build_pet_bundle(assets)
    lines = ["/* ===== v7.2 Pluggable Companion Pet Aura/Orbit Variables ===== */"]
    for pet in pets:
        pid = pet["id"]
        lines.append(
            f":root[data-pet={pid}]{{--pet-aura-a:{pet['auraA']};--pet-aura-b:{pet['auraB']};--pet-orbit:{pet['orbit']};}}"
        )
        lines.append(
            f":root[data-theme=dark][data-pet={pid}]{{--pet-orbit:{pet['orbitDark']};}}"
        )
    return "\n".join(lines)
