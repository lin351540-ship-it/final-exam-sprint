"""Index supplied course material in the course ledger."""
from contextlib import closing
from hashlib import md5
import json
from pathlib import Path
import re
import sqlite3
import unicodedata

KINDS = ("ppt", "pdf", "photo_ocr", "note", "audio_transcript")
ORIGINS = ("teacher", "material")
DOC_ROLES = ("past_exam", "slides", "textbook", "notes", "syllabus")
IMAGE_MIMES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
         ".gif": "image/gif", ".webp": "image/webp", ".bmp": "image/bmp", ".svg": "image/svg+xml"}
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
ANCHOR_REF = re.compile(r"\[([A-Za-z0-9][A-Za-z0-9_.-]{0,63})#([^\]#\r\n]+)\]")
PAGE = re.compile(r"^\s*(?:-{3,}\s*)?(?:page\s+(\d+)|第\s*(\d+)\s*页)\s*(?:-{3,})?\s*$", re.I)


def normalized(value):
    return unicodedata.normalize("NFKC", value).casefold()


def terms(value):
    tokens = re.findall(r"[\u3400-\u9fff]+|[^\W_\u3400-\u9fff]+", normalized(value))
    return tuple(dict.fromkeys(term for word in tokens for term in (
        [word[i:i + 2] for i in range(len(word) - 1)] if len(word) > 1 and "\u3400" <= word[0] <= "\u9fff"
        else [word]
    )))


def encoded(term):
    return "x" + term.encode("utf-8").hex()


def prepare(db):
    db.execute("""CREATE TABLE IF NOT EXISTS materials (
        source_id TEXT PRIMARY KEY, title TEXT NOT NULL, kind TEXT NOT NULL, origin TEXT NOT NULL,
        filename TEXT NOT NULL, digest TEXT NOT NULL UNIQUE, doc_role TEXT NOT NULL DEFAULT 'slides')""")
    ensure_doc_role(db)
    db.execute("""CREATE TABLE IF NOT EXISTS material_chunks (
        chunk_id INTEGER PRIMARY KEY, source_id TEXT NOT NULL REFERENCES materials(source_id),
        location TEXT NOT NULL, body TEXT NOT NULL, digest TEXT NOT NULL, UNIQUE(source_id, digest))""")


def ensure_doc_role(db):
    if "doc_role" in {row[1] for row in db.execute("PRAGMA table_info(materials)")}:
        return
    try:
        db.execute("ALTER TABLE materials ADD COLUMN doc_role TEXT NOT NULL DEFAULT 'slides'")
    except sqlite3.OperationalError:
        if "doc_role" not in {row[1] for row in db.execute("PRAGMA table_info(materials)")}:
            raise


def count_by_role(db, role):
    if not index_exists(db):
        return 0
    ensure_doc_role(db)
    return db.execute("SELECT count(*) FROM materials WHERE doc_role=?", (role,)).fetchone()[0]


def validate_doc_role(role):
    if role is not None and role not in DOC_ROLES:
        raise ValueError("不支持该资料角色")
    return role


def duplicate_role(db, source_id, stored, requested):
    if requested is not None and requested != stored:
        db.execute("UPDATE materials SET doc_role=? WHERE source_id=?", (requested, source_id))
        return requested
    return stored


def fts_available(db):
    try:
        db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS material_chunk_fts USING fts5(tokens)")
        return True
    except sqlite3.OperationalError as error:
        if "no such module" not in str(error).lower() or "fts5" not in str(error).lower():
            raise
        return False


def index_exists(db):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='materials'").fetchone()


def count(db):
    return db.execute("SELECT count(*) FROM materials").fetchone()[0] if index_exists(db) else 0


def split_text(body):
    page, section, section_lines = None, 0, []
    chunks = []
    for line in [*body.splitlines(), ""]:
        marker = PAGE.fullmatch(line)
        heading = re.match(r"^\s*#{1,6}\s", line)
        if marker or heading or not line.strip():
            if section_lines:
                section += 1
                chunks.append({"location": f"p{page}.s{section}" if page else f"s{section}",
                               "text": "\n".join(section_lines)})
                section_lines = []
            if marker:
                page = marker[1] or marker[2]
                section = 0
        if line.strip() and not marker:
            section_lines.append(line)
    return chunks


def value(text, field):
    if not isinstance(text, str) or not text.strip() or "\x00" in text:
        raise ValueError(f"{field} must be non-empty text")
    return text.strip()


def ingest(db_path, path, *, source_id=None, title=None, kind=None, origin=None, doc_role=None):
    path = Path(path)
    body = path.read_text(encoding="utf-8-sig")
    raw = json.loads(body) if path.suffix.lower() == ".json" else {"chunks": split_text(body)}
    if not isinstance(raw, dict):
        raise ValueError("material JSON must be an object")
    return ingest_structured(db_path, raw, source_id=source_id, title=title, kind=kind,
                             origin=origin, doc_role=doc_role, filename=path.name)


def ingest_structured(db_path, raw, *, source_id=None, title=None, kind=None, origin=None,
                      doc_role=None, filename="material.json"):
    if not isinstance(raw, dict):
        raise ValueError("material JSON must be an object")
    doc_role = validate_doc_role(doc_role if doc_role is not None else raw.get("doc_role"))
    source_id = source_id if source_id is not None else raw.get("source_id")
    title = value(title if title is not None else raw.get("title", Path(filename).stem), "title")
    kind = kind if kind is not None else raw.get("kind", "note")
    origin = origin if origin is not None else raw.get("origin", "material")
    filename = value(raw.get("filename", filename), "filename")
    if kind not in KINDS or origin not in ORIGINS:
        raise ValueError("unsupported material kind or origin")
    if source_id is not None and (not isinstance(source_id, str) or not IDENTIFIER.fullmatch(source_id)):
        raise ValueError("invalid material source_id")
    if not isinstance(raw.get("chunks"), list) or not raw["chunks"]:
        raise ValueError("material requires at least one text chunk")
    chunks, seen = [], set()
    for chunk in raw["chunks"]:
        if not isinstance(chunk, dict):
            raise ValueError("each material chunk must be an object")
        location = value(chunk.get("location"), "location")
        if any(char in location for char in "[]#\r\n"):
            raise ValueError("invalid material location")
        raw_text = value(chunk.get("text"), "chunk text")
        digest = md5(" ".join(raw_text.split()).encode(), usedforsecurity=False).hexdigest()
        if digest not in seen:
            chunks.append((location, raw_text, digest))
            seen.add(digest)
    document_digest = md5(json.dumps([kind, origin, sorted(seen)]).encode(), usedforsecurity=False).hexdigest()
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        prepare(db)
        duplicate = db.execute("SELECT source_id, title, origin, doc_role FROM materials WHERE digest=?",
                               (document_digest,)).fetchone()
        if duplicate:
            role = duplicate_role(db, duplicate[0], duplicate[3], doc_role)
            return dict(zip(("source_id", "title", "origin"), duplicate[:3]), doc_role=role,
                        chunks_added=0, total_materials=count(db), duplicate=True)
        source_id = source_id or "M-" + document_digest[:12]
        if db.execute("SELECT 1 FROM materials WHERE source_id=?", (source_id,)).fetchone():
            raise ValueError("source_id already belongs to different material")
        role = doc_role or "slides"
        db.execute("INSERT INTO materials VALUES (?, ?, ?, ?, ?, ?, ?)",
                   (source_id, title, kind, origin, filename, document_digest, role))
        add_chunks(db, source_id, title, chunks)
        return {"source_id": source_id, "title": title, "origin": origin, "doc_role": role, "chunks_added": len(chunks),
                "total_materials": count(db), "duplicate": False}


def ingest_original(db, source_id, title, kind, origin, filename, file_digest, chunks,
                    *, doc_role=None, default_role="slides"):
    """Index an original while preserving repeated text at distinct source locations."""
    identity = "office:" + md5(
        json.dumps([source_id, kind, origin, file_digest]).encode(), usedforsecurity=False
    ).hexdigest()
    validate_doc_role(doc_role)
    previous = db.execute("SELECT title, origin, digest, doc_role FROM materials WHERE source_id=?", (source_id,)).fetchone()
    if previous:
        if previous[2] != identity:
            raise ValueError("source_id already belongs to different material")
        role = duplicate_role(db, source_id, previous[3], doc_role)
        return {"source_id": source_id, "title": previous[0], "origin": previous[1], "doc_role": role,
                "chunks_added": 0, "total_materials": count(db), "duplicate": True}
    role = doc_role or default_role
    db.execute("INSERT INTO materials VALUES (?,?,?,?,?,?,?)", (source_id, title, kind, origin, filename, identity, role))
    add_chunks(db, source_id, title, (
        (location, body, md5((location + chr(0) + body).encode(), usedforsecurity=False).hexdigest())
        for location, body in chunks
    ))
    return {"source_id": source_id, "title": title, "origin": origin, "doc_role": role,
            "chunks_added": len(chunks), "total_materials": count(db), "duplicate": False}


def add_chunks(db, source_id, title, chunks):
    use_fts = fts_available(db)
    for location, raw_text, digest in chunks:
        cursor = db.execute("INSERT INTO material_chunks(source_id,location,body,digest) VALUES (?,?,?,?)",
                            (source_id, location, raw_text, digest))
        if use_fts:
            db.execute("INSERT INTO material_chunk_fts(rowid,tokens) VALUES (?,?)",
                       (cursor.lastrowid, " ".join(map(encoded, terms(title + " " + raw_text)))))


def search(db_path, query, limit=5):
    query = normalized(value(query, "query"))
    if type(limit) is not int or limit < 1:
        raise ValueError("limit must be a positive integer")
    if not Path(db_path).is_file():
        return []
    with closing(sqlite3.connect(db_path)) as db:
        return search_in(db, query, limit)


def retired_sources(db):
    if not db.execute("SELECT 1 FROM sqlite_master WHERE name='scan_retired'").fetchone():
        return set()
    return {row[0] for row in db.execute("SELECT source_id FROM scan_retired")}


def search_in(db, query, limit=5, *, origin=None, source_id=None):
    query = normalized(value(query, "query"))
    if not index_exists(db):
        return []
    needles = terms(query)
    hits = set()
    if needles and db.execute("SELECT 1 FROM sqlite_master WHERE name='material_chunk_fts'").fetchone():
        try:
            hits = {row[0] for row in db.execute("SELECT rowid FROM material_chunk_fts WHERE tokens MATCH ?",
                                                (" OR ".join(map(encoded, needles[:64])),))}
        except sqlite3.OperationalError as error:
            if "no such module" not in str(error).lower() or "fts5" not in str(error).lower():
                raise
    results = []
    retired = retired_sources(db)
    for rowid, source_id, title, kind, origin, location, body in db.execute("""
        SELECT c.chunk_id,m.source_id,m.title,m.kind,m.origin,c.location,c.body
        FROM material_chunks AS c JOIN materials AS m USING(source_id)
        WHERE (? IS NULL OR m.origin=?) AND (? IS NULL OR m.source_id=?)""", (origin, origin, source_id, source_id)):
        if source_id in retired:
            continue
        folded, name = normalized(body), normalized(title)
        at = folded.find(query)
        title_hit = query in name
        if at < 0 and not title_hit and needles and rowid not in hits:
            # The SQL text is authoritative even when the optional FTS index is absent or partial.
            if not any(term in folded or term in name for term in needles):
                continue
        matched = [term for term in needles if term in folded]
        title_terms = sum(term in name for term in needles)
        min_hits = min(3, max(1, (len(needles) + 1) // 2))
        if at < 0 and not title_hit and (len(matched) + title_terms < min_hits):
            continue
        score = (100 + 5 * len(needles)) * (at >= 0) + 30 * title_hit + 4 * len(matched) + title_terms
        if not score:
            continue
        # Slice original text by original offsets even if normalization expands characters.
        actual = re.search(re.escape(query), body, re.I)
        start = max(0, actual.start() - 45) if actual else 0
        end = max(start + 260, actual.end()) if actual else 260
        results.append({"source_id": source_id, "title": title, "kind": kind, "origin": origin,
                        "location": location, "anchor": f"[{source_id}#{location}]",
                        "snippet": body[start:end], "score": score})
    return sorted(results, key=lambda hit: (-hit["score"], hit["source_id"], hit["location"]))[:limit]


def search_for_unit(db, topic, source="", limit=3):
    if not index_exists(db):
        return []
    picked, seen = [], set()
    retired = retired_sources(db)
    for source_id, location in ANCHOR_REF.findall(source or ""):
        if source_id in retired:
            continue
        row = db.execute("""
            SELECT m.source_id, m.title, m.kind, m.origin, c.location, c.body
            FROM material_chunks AS c JOIN materials AS m USING(source_id)
            WHERE m.source_id = ? AND c.location = ?""", (source_id, location)).fetchone()
        if row and (row[0], row[4]) not in seen:
            seen.add((row[0], row[4]))
            picked.append({"source_id": row[0], "title": row[1], "kind": row[2], "origin": row[3],
                           "location": row[4], "anchor": f"[{row[0]}#{row[4]}]",
                           "snippet": row[5][:260], "score": 1000})
    if len(picked) >= limit:
        return picked[:limit]
    for hit in search_in(db, topic, limit=limit + len(picked)):
        key = (hit["source_id"], hit["location"])
        if key not in seen:
            seen.add(key)
            picked.append(hit)
    return picked[:limit]


def search_unit(db_path, topic, source="", limit=3):
    if not Path(db_path).is_file():
        return []
    with closing(sqlite3.connect(db_path)) as db:
        return search_for_unit(db, topic, source, limit)
