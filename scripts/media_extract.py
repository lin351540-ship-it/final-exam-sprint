"""Extract source text and original images from OOXML and image files."""

from base64 import b64encode
from contextlib import closing, contextmanager
from contextvars import ContextVar
from concurrent.futures import ThreadPoolExecutor
from base64 import b64decode
import os
import tempfile
from hashlib import md5, sha256
from pathlib import Path, PurePosixPath
from importlib import import_module
from io import BytesIO
import json
import posixpath
import struct
import zlib
import re
import sqlite3
from urllib.parse import unquote
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

import material_index


IMAGE_DIR = "素材图库"
MIMES = material_index.IMAGE_MIMES
DRAW = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PRESENTATION = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
PACKAGE = "{http://schemas.openxmlformats.org/package/2006/relationships}"
MAX_IMAGE = 32 * 1024 * 1024
PDF_HINT = "请先调用 当前 AI Agent 自带的 PDF/OCR 工具或本地解析脚本提取文本与插图目录，再调用 ingest-file 入库"


def prepare(db):
    db.execute("""CREATE TABLE IF NOT EXISTS media_assets (
        asset_id TEXT PRIMARY KEY, source_id TEXT NOT NULL, location TEXT NOT NULL,
        caption TEXT NOT NULL, filename TEXT NOT NULL, mime TEXT NOT NULL,
        bytes_len INTEGER NOT NULL, digest TEXT NOT NULL UNIQUE)""")
    db.execute("""CREATE TABLE IF NOT EXISTS media_asset_locations (
        asset_id TEXT NOT NULL, source_id TEXT NOT NULL, location TEXT NOT NULL,
        caption TEXT NOT NULL, origin TEXT NOT NULL,
        PRIMARY KEY (asset_id, source_id, location))""")
    db.execute("""CREATE TABLE IF NOT EXISTS answer_photos (
        photo_id TEXT PRIMARY KEY, unit_id TEXT NOT NULL, phase TEXT NOT NULL,
        filename TEXT NOT NULL, note TEXT NOT NULL, created_at TEXT NOT NULL)""")


def member(archive, name):
    if archive.getinfo(name).file_size > MAX_IMAGE:
        raise ValueError("Office 部件超过 32 MiB")
    return archive.read(name)


def xml(archive, name):
    return ET.fromstring(member(archive, name))


def relationships(archive, part):
    folder, name = posixpath.split(part)
    try:
        tree = xml(archive, posixpath.join(folder, "_rels", name + ".rels"))
    except KeyError:
        return {}
    result = {}
    for element in tree.iter(PACKAGE + "Relationship"):
        if element.get("TargetMode", "").lower() == "external":
            continue
        target = unquote(element.get("Target", ""))
        path = posixpath.normpath(target.lstrip("/") if target.startswith("/") else posixpath.join(folder, target))
        result[element.get("Id")] = (element.get("Type", "").rsplit("/", 1)[-1], path)
    return result


def media_refs(node, relations, folder):
    for element in node.iter():
        for attribute in (REL + "embed", REL + "id"):
            kind, path = relations.get(element.get(attribute), ("", ""))
            if kind == "image" and path.startswith(folder + "/") and PurePosixPath(path).suffix.lower() in MIMES:
                yield path


def drawing_lines(node):
    paragraphs = list(node.iter(DRAW + "p")) or [node]
    lines = []
    for paragraph in paragraphs:
        line = "".join((item.text or "") if item.tag == DRAW + "t" else "\n"
                       for item in paragraph.iter() if item.tag in (DRAW + "t", DRAW + "br"))
        if line.strip():
            lines.append(line.strip())
    return lines


def note_lines(node):
    for shape in node.iter(PRESENTATION + "sp"):
        placeholder = shape.find(".//" + PRESENTATION + "ph")
        if placeholder is not None and placeholder.get("type", "body") != "body":
            continue
        yield from drawing_lines(shape)


def presentation(archive):
    slides = []
    for name in archive.namelist():
        match = re.fullmatch(r"ppt/slides/slide(\d+)\.xml", name)
        if match:
            slides.append((int(match[1]), name))
    for number, part in sorted(slides):
        node = xml(archive, part)
        relations = relationships(archive, part)
        lines = drawing_lines(node)
        for kind, target in relations.values():
            if kind == "notesSlide" and target.startswith("ppt/notesSlides/"):
                notes = list(note_lines(xml(archive, target)))
                if notes:
                    lines.extend(["讲稿备注", *notes])
        yield f"p{number}", "\n".join(lines), list(dict.fromkeys(media_refs(node, relations, "ppt/media")))


def document(archive):
    part = "word/document.xml"
    body = xml(archive, part).find(WORD + "body")
    if body is None:
        raise ValueError("DOCX 缺少正文")
    relations = relationships(archive, part)
    lines, images, section = [], [], 1
    for node in body.iter(WORD + "p"):
        style = node.find(f"{WORD}pPr/{WORD}pStyle")
        level = node.find(f"{WORD}pPr/{WORD}outlineLvl")
        heading = style is not None and re.match(r"heading|标题", style.get(WORD + "val", ""), re.I)
        if (heading or level is not None) and (lines or images):
            yield f"s{section}", "\n".join(lines), list(dict.fromkeys(images))
            lines, images, section = [], [], section + 1
        separators = {WORD + "tab": "\t", WORD + "br": "\n", WORD + "cr": "\n"}
        value = "".join((element.text or "") if element.tag == WORD + "t" else separators[element.tag]
                        for element in node.iter() if element.tag == WORD + "t" or element.tag in separators).strip()
        if value:
            lines.append(value)
        images.extend(media_refs(node, relations, "word/media"))
    if lines or images:
        yield f"s{section}", "\n".join(lines), list(dict.fromkeys(images))


def images_in(path):
    paths = sorted(path.rglob("*")) if path.is_dir() else (path,)
    for item in paths:
        if item.is_file() and not item.is_symlink() and item.suffix.lower() in MIMES:
            with item.open("rb") as file:
                content = file.read(MAX_IMAGE + 1)
            if len(content) > MAX_IMAGE:
                raise ValueError("原图超过 32 MiB")
            yield item.relative_to(path).as_posix() if path.is_dir() else item.name, content


def archive_image(db, folder, source_id, location, caption, origin, name, content, created):
    digest = md5(content, usedforsecurity=False).hexdigest()
    row = db.execute("SELECT asset_id FROM media_assets WHERE digest=?", (digest,)).fetchone()
    if row:
        asset_id = row[0]
    else:
        extension = PurePosixPath(name).suffix.lower()
        number = db.execute("SELECT coalesce(max(CAST(substr(asset_id, 5) AS INTEGER)), 0) FROM media_assets"
                            " WHERE asset_id LIKE 'IMG-%'").fetchone()[0] + 1
        folder.mkdir(parents=True, exist_ok=True)
        while True:
            asset_id = f"IMG-{number:03d}"
            target = folder / (asset_id + extension)
            try:
                with target.open("xb") as output:
                    created.append(target)
                    output.write(content)
                break
            except FileExistsError:
                number += 1
        db.execute("INSERT INTO media_assets VALUES (?,?,?,?,?,?,?,?)",
                   (asset_id, source_id, location, caption, target.name, MIMES[extension], len(content), digest))
    db.execute("INSERT OR IGNORE INTO media_asset_locations VALUES (?,?,?,?,?)",
               (asset_id, source_id, location, caption, origin))
    return asset_id


# This intentionally accepts only direct, uncompressed text with standard ASCII
# font encodings. Full PDF layout, font mapping and scanned pages go to AI Agent.
PDF_OBJECT = re.compile(rb"(?ms)^(\d+)\s+0\s+obj\b(.*?)^endobj\b")
PDF_LITERAL = rb"\((?:\\[\\()nrtbf]|[^\\()\r\n])*\)"
PDF_TOKEN = re.compile(PDF_LITERAL + rb"|/[A-Za-z0-9_.-]+|[+-]?(?:\d+(?:\.\d*)?|\.\d+)|[A-Za-z][A-Za-z*]*")
PDF_VARS = {b"Tf": 2, b"Tc": 1, b"Tw": 1, b"Tz": 1, b"TL": 1, b"Tr": 1, b"Ts": 1,
            b"Td": 2, b"TD": 2, b"Tm": 6, b"T*": 0}
PDF_FONTS = {base + suffix for base in (b"Helvetica", b"Courier")
             for suffix in (b"", b"-Bold", b"-Oblique", b"-BoldOblique")}
PDF_FONTS.update(b"Times-" + suffix for suffix in (b"Roman", b"Bold", b"Italic", b"BoldItalic"))
PDF_ESCAPES = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f"}


def plain_pdf_stream(obj):
    stream = re.fullmatch(rb"\s*<<\s*/Length\s+(\d+)\s*>>\s*stream\r?\n(.*?)endstream\s*", obj, re.S)
    if not stream or not (raw := stream[2]) or len(raw) not in (int(stream[1]), int(stream[1]) + 1, int(stream[1]) + 2):
        return None
    content = raw[:int(stream[1])]
    if raw[len(content):] not in (b"", b"\n", b"\r\n"):
        return None
    tokens = list(PDF_TOKEN.finditer(content))
    if PDF_TOKEN.sub(b"", content).strip():
        return None
    lines, args = [], []
    in_text = False
    for token in tokens:
        val = token[0]
        if val in (b"BT", b"ET") and not args:
            if (val == b"BT") == in_text:
                return None
            in_text = val == b"BT"
            lines.append("\n")
        elif in_text and val == b"Tj" and len(args) == 1 and args[0].startswith(b"("):
            literal = re.sub(rb"\\(.)", lambda m: PDF_ESCAPES.get(m[1], m[1]), args[0][1:-1])
            lines.append(literal.decode("ascii"))
            args.clear()
        elif in_text and val in PDF_VARS and len(args) == PDF_VARS[val]:
            if val in (b"Td", b"TD", b"Tm", b"T*"):
                lines.append("\n")
            args.clear()
        elif val.startswith((b"(", b"/")) or re.fullmatch(rb"[0-9.+-]+", val):
            args.append(val)
        else:
            return None
    return "".join(lines).strip() if not in_text and not args else None


def plain_pdf(content):
    if (not re.search(rb"%%EOF\s*$", content) or not content.isascii()
            or re.search(rb"/(?:Filter|ObjStm|Encrypt|XObject|ToUnicode|Encoding|FontFile[23]?|Image|Type3)\b", content)):
        return []
    fonts = re.findall(rb"/BaseFont\s*/([A-Za-z0-9-]+)", content)
    if not fonts or any(font not in PDF_FONTS for font in fonts):
        return []
    objects = dict(PDF_OBJECT.findall(content))
    roots = [body for body in objects.values() if re.search(rb"/Type\s*/Pages\b", body)]
    if len(roots) != 1 or not (kids := re.search(rb"/Kids\s*\[((?:\s*\d+\s+0\s+R)+)\s*\]", roots[0])):
        return []
    pages = re.findall(rb"(\d+)\s+0\s+R", kids[1])
    page_objects = {key for key, body in objects.items() if re.search(rb"/Type\s*/Page\b", body)}
    if len(pages) != len(page_objects) or set(pages) != page_objects:
        return []
    chunks = []
    for number, page in enumerate(pages, 1):
        leaf = objects.get(page, b"")
        ref = re.search(rb"/Contents\s+(\d+)\s+0\s+R", leaf)
        if not ref or not re.search(rb"/Type\s*/Page\b", leaf):
            return []
        text = plain_pdf_stream(objects.get(ref[1], b""))
        if text is None:
            return []
        if text:
            chunks.append((f"p{number}", text))
    return chunks


def ingest_pdf(workspace, path, source_id, title, origin, doc_role):
    with path.open("rb") as file:
        content = file.read(MAX_IMAGE + 1)
    if not content.lstrip().startswith(b"%PDF-"):
        raise ValueError("文件没有有效的 PDF 文件头")
    chunks = plain_pdf(content) if len(content) <= MAX_IMAGE else []
    if not chunks:
        return {"needs_teleagent_native_pdf": True, "hint": PDF_HINT, "doc_role": doc_role or "slides"}
    if source_id is not None and not material_index.IDENTIFIER.fullmatch(source_id):
        raise ValueError("invalid material source_id")
    if origin is not None and origin not in material_index.ORIGINS:
        raise ValueError("不支持该原件来源")
    digest = sha256(content).hexdigest()
    workspace.root.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(workspace.db)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        material_index.prepare(db)
        return material_index.ingest_original(db, source_id or "M-" + digest[:12],
                                              material_index.value(title or path.stem, "title"),
                                              "pdf", origin or "material", path.name, digest, chunks, doc_role=doc_role)


def ingest(workspace, path, *, source_id=None, title=None, origin=None, caption=None, doc_role=None):
    material_index.validate_doc_role(doc_role)
    path = Path(path)
    ext = path.suffix.lower()
    if path.is_file() and ext == ".pdf":
        return ingest_pdf(workspace, path, source_id, title, origin, doc_role)
    if path.is_file() and ext in (".md", ".txt", ".json"):
        return workspace.ingest(path, source_id=source_id, title=title, origin=origin, doc_role=doc_role)
    kind = {".pptx": "ppt", ".docx": "note"}.get(ext) if path.is_file() else None
    origin = origin or "material"
    if origin not in material_index.ORIGINS:
        raise ValueError("不支持该原件来源")
    title = material_index.value(title or path.stem, "title")
    if source_id is not None and not material_index.IDENTIFIER.fullmatch(source_id):
        raise ValueError("invalid material source_id")
    workspace.root.mkdir(parents=True, exist_ok=True)
    created = []
    try:
        with closing(sqlite3.connect(workspace.db)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            prepare(db)
            material_index.prepare(db)
            if kind:
                with ZipFile(path) as archive:
                    pages = list(presentation(archive) if ext == ".pptx" else document(archive))
                    identity = sha256()
                    with path.open("rb") as handle:
                        for block in iter(lambda: handle.read(65536), b""):
                            identity.update(block)
                    source = source_id or "M-" + identity.hexdigest()[:12]
                    chunks = [(location, body) for location, body, _ in pages if body]
                    result = material_index.ingest_original(db, source, title, kind, origin, path.name,
                                                            identity.hexdigest(), chunks, doc_role=doc_role,
                                                            default_role="textbook" if ext == ".docx" else "slides")
                    ids = []
                    for location, _, names in pages:
                        for name in names:
                            label = f"第{location[1:]}{'页' if kind == 'ppt' else '节'}配图"
                            ids.append(archive_image(db, workspace.root / IMAGE_DIR, source, location,
                                                     caption or f"{label}：{PurePosixPath(name).name}",
                                                     origin, name, member(archive, name), created))
            else:
                ids, image_digest = [], sha256()
                for index, (name, content) in enumerate(images_in(path), 1):
                    image_digest.update(sha256(content).digest())
                    source = source_id or "M-" + sha256(str(path.resolve()).encode()).hexdigest()[:12]
                    ids.append(archive_image(db, workspace.root / IMAGE_DIR, source, f"img{index}",
                                             caption or name, origin, name, content, created))
                if not ids:
                    raise ValueError("没有可归档的图像或不支持该原件类型")
                result = (material_index.ingest_original(db, source, title, "photo_ocr", origin, path.name,
                                                         image_digest.hexdigest(), [], doc_role=doc_role)
                          if doc_role else {"source_id": source, "title": title, "origin": origin,
                                            "doc_role": "slides", "chunks_added": 0})
            result["asset_ids"] = list(dict.fromkeys(ids))
    except BaseException as error:
        for target in created:
            target.unlink(missing_ok=True)
        if isinstance(error, (BadZipFile, ET.ParseError, KeyError)):
            raise ValueError("无法读取 Office 原件，文件格式或内部引用有误") from error
        raise
    return result


def table_exists(db, name):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone() is not None


def assets_in(db):
    if not table_exists(db, "media_assets"):
        return []
    db.row_factory = sqlite3.Row
    if table_exists(db, "media_asset_locations"):
        rows = db.execute("""SELECT a.asset_id, a.filename, a.mime,
            COALESCE(l.source_id,a.source_id) source_id, COALESCE(l.location,a.location) location,
            COALESCE(l.caption,a.caption) caption, COALESCE(l.origin,'material') origin
            FROM media_assets a LEFT JOIN media_asset_locations l USING(asset_id)
            ORDER BY source_id, location, a.asset_id""")
    else:
        rows = db.execute("""SELECT asset_id, filename, mime, source_id, location, caption,
            'material' origin FROM media_assets ORDER BY source_id, location, asset_id""")
    result = [dict(row) for row in rows]
    return result


_cache = ContextVar("course_image_cache", default=None)


@contextmanager
def picture_cache(root):
    folder = root.resolve() / ".media-cache"
    try:
        folder.mkdir(exist_ok=True)
        if folder.resolve() != folder or not folder.is_dir():
            folder = None
    except OSError:
        folder = None
    token = _cache.set(folder)
    try:
        yield
    finally:
        _cache.reset(token)


def atomic_bytes(target, payload):
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            handle.write(payload)
            handle.close()
            os.replace(temp, target)
        finally:
            temp.unlink(missing_ok=True)


def optimize_picture(content, mime, *, max_edge=1600, max_bytes=500_000):
    folder = _cache.get()
    if not folder or mime not in {"image/jpeg", "image/png", "image/webp", "image/bmp"}:
        return _encode_picture(content, mime, max_edge=max_edge, max_bytes=max_bytes)
    key = f"v1-{sha256(content).hexdigest()}-{mime[6:]}-{max_edge}-{max_bytes}"
    path = folder / key
    if path.is_file() and not path.is_symlink() and path.stat().st_size <= MAX_IMAGE + 512:
        try:
            header, _, data = path.read_bytes().partition(b"\n")
            kind, w, h, digest = json.loads(header)
            if kind in MIMES.values() and sha256(data).hexdigest() == digest:
                return data or content, kind, (int(w), int(h))
        except (ValueError, TypeError, OSError):
            pass
    data, kind, size = _encode_picture(content, mime, max_edge=max_edge, max_bytes=max_bytes)
    if size:
        encoded = data if data != content else b""
        header = json.dumps([kind, *size, sha256(encoded).hexdigest()]).encode()
        try:
            atomic_bytes(path, header + b"\n" + encoded)
        except OSError:
            pass  # Read-only caches must not prevent publication.
    return data, kind, size


def prepare_pictures(workspace, figures):
    folder = _cache.get()
    if folder is None:
        return
    tasks = []
    if workspace.db.is_file():
        with closing(sqlite3.connect(workspace.db)) as db:
            for name in dict.fromkeys(row["filename"] for row in assets_in(db)):
                tasks.append((Path(IMAGE_DIR) / name, "", 1600, 500_000))
    for row, _ in figures:
        tasks.append((row.get("file"), row.get("data_uri"), 1200, 160_000))

    def warm(task):
        file, uri, edge, limit = task
        token = _cache.set(folder)
        try:
            if isinstance(uri, str) and uri:
                match = re.fullmatch(r"data:(image/(?:png|jpeg|webp));base64,([A-Za-z0-9+/=]+)", uri)
                if not match or len(match[2]) > 12*1024*1024:
                    return
                mime, data = match[1], b64decode(match[2], validate=True)
            elif isinstance(file, (str, Path)):
                path = (workspace.root / file).resolve()
                mime = MIMES.get(path.suffix.lower())
                if not mime or not path.is_relative_to(workspace.root) or not path.is_file() or path.stat().st_size > MAX_IMAGE:
                    return
                data = path.read_bytes()
            else:
                return
            optimize_picture(data, mime, max_edge=edge, max_bytes=limit)
        except (OSError, ValueError):
            pass
        finally:
            _cache.reset(token)

    with ThreadPoolExecutor(max_workers=min(3, os.cpu_count() or 1)) as pool:
        for _ in pool.map(warm, tasks):
            pass


def offline_svg(root, name):
    """Accept only standalone drawing primitives from the course gallery."""
    path = (root / name).resolve()
    if not path.is_relative_to(root / IMAGE_DIR) or not path.is_file() or path.stat().st_size > 1024 * 1024:
        return None
    raw = path.read_bytes()
    if b"<!" in raw or b"\0" in raw:
        return None
    try:
        svg = ET.fromstring(raw.decode("utf-8-sig"))
    except (ValueError, ET.ParseError):
        return None
    ns = "{http://www.w3.org/2000/svg}"
    if svg.tag != ns+"svg" or "viewBox" not in svg.attrib:
        return None
    tags = {"svg","g","path","rect","circle","ellipse","line","polyline","polygon","text","tspan","title","desc"}
    attrs = set("xmlns width height viewBox x y x1 x2 y1 y2 cx cy r rx ry d points fill stroke stroke-width "
                "stroke-linecap stroke-linejoin stroke-dasharray font-family font-size font-weight text-anchor "
                "dominant-baseline opacity fill-opacity stroke-opacity transform dx dy".split())
    for node in svg.iter():
        if node.tag.removeprefix(ns) not in tags or any(
                k not in attrs or re.search(r"url|[\\:]", v, re.I) for k, v in node.attrib.items()):
            return None
    return "data:image/svg+xml;base64," + b64encode(raw).decode("ascii")


def _encode_picture(content, mime, *, max_edge=1600, max_bytes=500_000):
    """Create a compact browser image while leaving the input bytes untouched."""
    if mime not in {"image/jpeg", "image/png", "image/webp", "image/bmp"}:
        return content, mime, None
    try:
        pil = import_module("PIL.Image")
        ops = import_module("PIL.ImageOps")
    except ImportError:
        return content, mime, None
    try:
        with pil.open(BytesIO(content), formats=["JPEG", "PNG", "WEBP", "BMP"]) as source:
            original = source.size
            if max(original) <= max_edge and len(content) <= max_bytes:
                return content, mime, original
            if getattr(source, "is_animated", False):
                return content, mime, original
            frame = ops.exif_transpose(source)
            frame.thumbnail((max_edge, max_edge), pil.Resampling.LANCZOS)
            alpha = "A" in frame.getbands() or "transparency" in frame.info
            if alpha:
                rgba = frame.convert("RGBA")
                alpha = rgba.getchannel("A").getextrema()[0] < 255
                if not alpha:
                    frame = rgba.convert("RGB")
            out = BytesIO()
            if alpha:
                mime_out = "image/png"
                frame.convert("RGBA").save(out, format="PNG", optimize=True)
            else:
                mime_out = "image/jpeg"
                frame.convert("RGB").save(out, format="JPEG", quality=82, optimize=True, progressive=True)
            result = out.getvalue()
            if len(result) >= len(content) and max(original) <= max_edge:
                return content, mime, original
            return result, mime_out, frame.size
    except (OSError, ValueError, SyntaxError, OverflowError, pil.DecompressionBombError):
        return content, mime, None


def to_data_uri(workspace_root, asset_id, *, max_bytes=MAX_IMAGE, optimization=None):
    root = Path(workspace_root)
    if not (root / "progress.sqlite").is_file():
        return ""
    with closing(sqlite3.connect(root / "progress.sqlite")) as db:
        row = (db.execute("SELECT filename,mime FROM media_assets WHERE asset_id=?", (asset_id,)).fetchone()
               if table_exists(db, "media_assets") else None)
    if row is None:
        return ""
    name, mime = row
    folder = (root / IMAGE_DIR).resolve()
    target = (folder / name).resolve()
    if target.parent != folder or MIMES.get(target.suffix.lower()) != mime or not target.is_file():
        return ""
    with target.open("rb") as handle:
        content = handle.read(max_bytes + 1)
    if len(content) > max_bytes:
        return ""
    if optimization is not None:
        before = len(content)
        content, mime, size = optimize_picture(content, mime)
        optimization.append({"asset": asset_id, "before_bytes": before, "after_bytes": len(content),
                             "width": size[0] if size else None, "height": size[1] if size else None})
    return f"data:{mime};base64," + b64encode(content).decode("ascii")


def picture_metadata(value):
    """Normalize optional illustration metadata from source records or sidecars."""
    if isinstance(value, list):
        value = {"highlights": value}
    if not isinstance(value, dict):
        return {}
    result = {}
    if value.get("layout") == "detail-wide" or value.get("role") == "detail":
        result.update(layout="detail-wide", role="detail")
    parent = value.get("detailOf")
    if isinstance(parent, str) and re.fullmatch(r"[\w.-]{1,100}", parent):
        result.update(detailOf=parent, layout="detail-wide", role="detail")
    marks = value.get("highlights")
    if isinstance(marks, list):
        result["highlights"] = []
        for mark in marks[:100]:
            if not isinstance(mark, dict):
                continue
            coords = [mark.get(key) for key in ("x", "y", "w", "h")]
            if not all(type(v) in (int, float) and 0 <= v <= 100 for v in coords):
                continue
            x, y, w, h = coords
            if not 0 < w <= 100-x or not 0 < h <= 100-y:
                continue
            color = mark.get("color")
            result["highlights"].append(dict(x=x, y=y, w=w, h=h,
                color={"amber": "yellow", "rose": "pink", "sky": "blue", "mint": "mint", "yellow": "yellow",
                       "pink": "pink", "blue": "blue"}.get(color, "yellow") if isinstance(color, str) else "yellow",
                label=str(mark.get("label") or "")[:120], note=str(mark.get("note") or "")[:500]))
    return result


def read_picture_metadata(workspace_root, filename, origin=""):
    folder = (Path(workspace_root) / IMAGE_DIR).resolve()
    image = (folder / filename).resolve()
    if image.parent != folder:
        return {}
    result = {}
    for candidate in (image.with_suffix(".highlights.json"), image.with_suffix(image.suffix + ".highlights.json")):
        try:
            candidate = candidate.resolve()
            if candidate.parent == folder and candidate.stat().st_size <= 128_000:
                result.update(picture_metadata(json.loads(candidate.read_text(encoding="utf-8-sig"))))
        except (OSError, ValueError):
            continue
    if not result.get("layout") and origin == "detail":
        result.update(role="detail", layout="detail-wide")
    return result


def crop_png(content, left, top, width, height):
    """Crop an 8-bit RGB or RGBA non-interlaced PNG in pixel coordinates."""
    if not content.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("PNG image required")
    source_w, source_h, depth, mode, compression, filt, interlace = struct.unpack(">IIBBBBB", content[16:29])
    if depth != 8 or mode not in (2, 6) or any((compression, filt, interlace)):
        raise ValueError("Use a non-interlaced RGB or RGBA PNG")
    if not (0 <= left < left+width <= source_w and 0 <= top < top+height <= source_h and
            source_w * source_h <= 16_000_000):
        raise ValueError("Crop outside the image or image too large")
    compressed = []
    cursor = 8
    while cursor+12 <= len(content):
        size, kind = struct.unpack(">I4s", content[cursor:cursor+8])
        if size > len(content)-cursor-12:
            raise ValueError("Incomplete PNG chunk")
        if kind == b"IDAT":
            compressed.append(content[cursor+8:cursor+8+size])
        cursor += 12+size
    channels = 3 if mode == 2 else 4
    stride = source_w*channels
    expected = (stride+1)*source_h
    raw = zlib.decompressobj().decompress(b"".join(compressed), expected+1)
    if len(raw) != expected:
        raise ValueError("Invalid PNG pixel data")
    prior = bytearray(stride)
    output = bytearray()
    for y in range(top+height):
        offset = y*(stride+1)
        filter_type = raw[offset]
        row = bytearray(raw[offset+1:offset+1+stride])
        if filter_type not in range(5):
            raise ValueError("Unknown PNG filter")
        if filter_type:
            for x, value in enumerate(row):
                a = row[x-channels] if x >= channels else 0
                b = prior[x]
                c = prior[x-channels] if x >= channels else 0
                if filter_type == 4:
                    p = a+b-c
                    delta = min((a,b,c), key=lambda candidate: abs(p-candidate))
                else:
                    delta = (a,b,(a+b)//2)[filter_type-1]
                row[x] = (value+delta)&255
        if y >= top:
            output += b"\0"+row[left*channels:(left+width)*channels]
        prior = row

    def chunk(kind, data):
        return struct.pack(">I", len(data))+kind+data+struct.pack(">I", zlib.crc32(kind+data))

    header = struct.pack(">IIBBBBB", width, height, 8, mode, 0, 0, 0)
    return content[:8]+chunk(b"IHDR", header)+chunk(b"IDAT", zlib.compress(output))+chunk(b"IEND", b"")
