"""Presentation labels for material anchors shared by the reader and its exports."""

from contextlib import closing
from pathlib import Path
import json
import re
import sqlite3

ROLES = {"slides": "课件", "textbook": "课本", "past_exam": "真题", "notes": "笔记", "syllabus": "大纲"}
FALLBACK = {"M": "课件原文", "E": "往年真题", "T": "课本原文", "D": "补充资料"}
LOCATIONS = {"p": "第 {} 页", "page": "第 {} 页", "s": "第 {} 节", "img": "插图 {}", "c": "第 {} 块"}
SOURCE_ID = r"[A-Za-z]-?[A-Fa-f0-9]{6,}(?:-c[0-9]+)?"
REFERENCE = (rf"\[({SOURCE_ID})#([^\]\r\n]+)\]"
             r"|(?<![A-Za-z0-9_])([A-Za-z]-?[A-Fa-f0-9]{12,}(?:-c[0-9]+)?)"
             r"(?:#([A-Za-z][A-Za-z0-9_.-]*))?(?![A-Za-z0-9])")
PATTERN = re.compile(REFERENCE)
LOCATION = re.compile(r"(page|img|p|s|c)([0-9]+)(?:\.s([0-9]+))?", re.I)
HASHED_IMAGE = re.compile(r"[a-f0-9]{64}\.(?:png|jpe?g|gif|webp|bmp|svg)", re.I)
EXTRACTED_IMAGE = re.compile(r"p([0-9]+)-img([0-9]+)(?:\.[a-z]+)?", re.I)
EXTENSION = re.compile(r"\.(?:pdf|pptx?|docx?|txt|md|markdown|json|png|jpe?g|gif|webp|svg)$", re.I)


def image_title(value):
    if HASHED_IMAGE.fullmatch(value):
        return "原图"
    match = EXTRACTED_IMAGE.fullmatch(value)
    if match:
        return f"第 {int(match[1])} 页 · 插图 {int(match[2])}"
    return value


def materials_from(db):
    columns = {row[1] for row in db.execute("PRAGMA table_info(materials)")}
    if not columns:
        return {}
    role = "doc_role" if "doc_role" in columns else "'slides'"
    labels = {}
    for source_id, title, doc_role in db.execute(f"SELECT source_id,title,{role} FROM materials"):
        title = EXTENSION.sub("", Path(title.replace("\\", "/")).name)
        title = re.sub(r"^(?:老师课件|课堂课件|电子课本|课件|课本|真题|笔记|大纲)\s*[:：_｜|·-]\s*", "", title)
        title = PATTERN.sub("", title).strip(" _｜·-")
        title = image_title(title)
        labels[source_id.casefold()] = " · ".join(filter(None, (ROLES.get(doc_role, "资料"), title)))
    return labels


def materials_at(root):
    path = root / "progress.sqlite"
    if not path.is_file():
        return {}
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        return materials_from(db)


def label(source_id, location, materials):
    match = LOCATION.fullmatch(location or "")
    place = LOCATIONS[match[1].lower()].format(match[2].lstrip("0") or "0") if match else ""
    if match and match[3]:
        place += " · 第 " + (match[3].lstrip("0") or "0") + " 节"
    name = materials.get(source_id.casefold())
    if name:
        return name if location and location.lower() == "img1" and " · 插图 " in name else " · ".join(filter(None, (name, place)))
    if place:
        return "原件" + place
    return FALLBACK.get(source_id[0].upper(), "资料原文")


def clean(value, materials):
    return PATTERN.sub(lambda m: label(m[1] or m[3], m[2] or m[4], materials), value)


def presentation(value, materials, *, preserve_refs=False):
    """Copy content while leaving stable identities and encoded image data intact."""
    if isinstance(value, list):
        return [presentation(row, materials, preserve_refs=preserve_refs) for row in value]
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if key in {"id", "unit", "unit_id", "chapter", "chapter_id", "asset_id", "src",
                       "gallery", "providers", "sourceRef", "pageRef", "anchor", "checkKey"}:
                result[key] = item
            elif key == "pictures" and isinstance(item, dict):
                result[key] = {image_id: presentation(image, materials, preserve_refs=preserve_refs)
                               for image_id, image in item.items()}
            elif key in {"caption", "imageCaption"} and isinstance(item, str):
                result[key] = clean(image_title(item), materials)
            else:
                result[key] = presentation(item, materials, preserve_refs=preserve_refs)
            if preserve_refs and key in {"source", "page"} and isinstance(item, str):
                refs = [match[0] for match in PATTERN.finditer(item)]
                if refs:
                    result[key + "Ref"] = " ".join(refs)
        if preserve_refs and "page" in result:
            result["pageLabel"] = result["page"]
        return result
    if isinstance(value, str):
        return clean(value, materials)
    return value


JS = "const referencePattern = new RegExp(" + json.dumps(PATTERN.pattern) + ", 'g');\n"
JS += "const referenceFallback = " + json.dumps(FALLBACK, ensure_ascii=False) + ";\n"
JS += "const referenceLocations = " + json.dumps(LOCATIONS, ensure_ascii=False) + ";\n"
JS += r"""
function readableSources(value) {
  return String(value ?? '').replace(referencePattern, (_, bracketed, location, bare, fragment) => {
    const id=bracketed||bare, match=(location||fragment||'').match(/^(page|img|p|s|c)([0-9]+)(?:\.s([0-9]+))?$/i);
    const number=value=>value.replace(/^0+(?=\d)/,'');
    const place=match ? referenceLocations[match[1].toLowerCase()].replace('{}',number(match[2]))+
      (match[3]?' · 第 '+number(match[3])+' 节':'') : '';
    const name=course.sourceLabels?.[id.toLowerCase()];
    if (name) return (location||fragment||'').toLowerCase()==='img1' && name.includes(' · 插图 ') ?
      name : [name,place].filter(Boolean).join(' · ');
    return place ? '原件'+place :
      (referenceFallback[id[0].toUpperCase()]||'资料原文');
  }).replace(/(?:原件|素材图库)[\\/][^\s，。；、】）]+/g,'课程资料')
    .replace(/课程资料\s*[，,]\s*[｜|]\s*/g,'课程资料 · ')
    .replace(/\b[A-Za-z]:[\\/][^\s，。；、】）]+/g,'本地资料')
    .replace(/\bU(\d{2,})\b/gi,(_,n)=>'第 '+Number(n)+' 单元')
    .replace(/(?:是否考查|考查口径)\s*[：:]?\s*待确认/g,'');
}
"""
