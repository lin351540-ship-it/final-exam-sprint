"""Local, resumable PDF and classroom evidence for the normal course workflow."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
from hashlib import sha256
import importlib.metadata
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys

import material_index
import pdf_slicer

REVISION = 5  # Preserve existing transcript identities.
PDF_REVISION = 6
BATCH = 20
TRANSCRIPT_SUFFIXES = (".srt", ".vtt", ".transcript.json", ".transcript.txt", ".transcript.md", ".txt", ".md")
RETRY = {"ocr_failed", "ocr_pending", "page_failed", "asr_failed", "asr_pending", "transcript_failed"}
CUE = re.compile(r"(?:这道题必考|考试会考|考试要考|考试考点|考试重点|必考|会出题|会考|重点考|不考|考试不考|只考|考的是|会出[填选判简论识]|(?:作为|是)[简答识图论述]题)")
CLOCK = re.compile(r"(?:(\d+):)?(\d{2}):(\d{2})[,.](\d{3})")
PAGE = re.compile(r"^(?:p\.?\s*|第\s*)?(\d+)\s*(?:页)?$", re.I)


def file_hash(path):
    with path.open("rb") as stream:
        return sha256_stream(stream)


def sha256_stream(stream):
    digest = sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
    return digest.hexdigest()


def identity(*parts):
    return sha256(json.dumps(parts, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def version(package):
    try:
        return importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        return ""


def config(args=None):
    tessdata = getattr(args, "ocr_data", None) or os.environ.get("QIMO_OCR_DATA")
    languages = getattr(args, "ocr_languages", None) or os.environ.get("QIMO_OCR_LANGUAGES", "chi_sim+eng")
    model = getattr(args, "asr_model", None) or os.environ.get("QIMO_ASR_MODEL")
    tools = {"force_ocr": bool(getattr(args, "force_ocr", False))}
    if tessdata:
        folder = Path(tessdata).resolve()
        names = languages.split("+")
        if not all(re.fullmatch(r"[a-zA-Z0-9_]+", name) for name in names):
            raise ValueError("OCR 语言请填写 chi_sim+eng 等本地语言代码")
        tools["ocr"] = (str(folder), languages, [(name, file_hash(p) if (p := folder / (name + ".traineddata")).is_file() else "")
                                                  for name in names])
    if model:
        folder = Path(model).resolve()
        files = sorted((p for p in folder.iterdir() if p.is_file()), key=lambda p: p.name) if folder.is_dir() else []
        tools["asr"] = (str(folder), [(p.name, p.stat().st_size, p.stat().st_mtime_ns, p.stat().st_ctime_ns)
                                     for p in files], version("faster-whisper"))
    return tools


def prepare(db):
    material_index.prepare(db)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS scan_cache(
            signature TEXT, position INTEGER, status TEXT, location TEXT, body TEXT,
            details TEXT, PRIMARY KEY(signature, position)
        );
        CREATE TABLE IF NOT EXISTS scan_active(
            source_key TEXT PRIMARY KEY, source_id TEXT, signature TEXT, filename TEXT,
            source_path TEXT, digest TEXT, kind TEXT, details TEXT, published TEXT
        );
        CREATE INDEX IF NOT EXISTS scan_active_id ON scan_active(source_id);
        CREATE TABLE IF NOT EXISTS scan_retired(source_id TEXT PRIMARY KEY);
    """)


def row(position, status, location, body="", **details):
    return {"position": position, "status": status, "location": location, "body": body, **details}


def store_row(db, signature, entry):
    fields = ("position", "status", "location", "body")
    db.execute("INSERT OR REPLACE INTO scan_cache VALUES (?,?,?,?,?,?)",
               (signature, *(entry[key] for key in fields), json.dumps(
                   {key: value for key, value in entry.items() if key not in fields}, ensure_ascii=False)))


def checkpoint(db, signature, entry):
    with db:
        store_row(db, signature, entry)


def checkpoints(db, signature):
    return {n: row(n, status, loc, body, **json.loads(extra)) for n, status, loc, body, extra in db.execute(
        "SELECT position,status,location,body,details FROM scan_cache WHERE signature=? ORDER BY position", (signature,))}


def open_pdf(path):
    try:
        import pymupdf
    except ImportError:
        return None
    # MuPDF can emit parser diagnostics to stdout. Keep stdout reserved for CLI JSON.
    pymupdf.TOOLS.mupdf_display_errors(False)
    pymupdf.TOOLS.mupdf_display_warnings(False)
    try:
        return pymupdf.open(path)
    except pymupdf.mupdf.FzErrorBase as error:
        raise ValueError(str(error)) from error


def run_ocr(page, position, ocr):
    from pymupdf.mupdf import FzErrorBase
    try:
        if os.name == "nt" and not ocr[0].isascii():
            # Tesseract's narrow file API can open "." in a Unicode working directory.
            command = [sys.executable, "-B", "-X", "utf8", str(Path(__file__).with_name("ocr_page.py")),
                       page.parent.name, str(position), ocr[1]]
            return subprocess.run(command, cwd=ocr[0], capture_output=True, encoding="utf-8",
                                  check=True, timeout=240).stdout.strip()
        return page.get_text(sort=True, textpage=page.get_textpage_ocr(
            language=ocr[1], dpi=160, full=True, tessdata=ocr[0])).strip()
    except (FzErrorBase, subprocess.SubprocessError) as error:
        raise RuntimeError(f"本地 OCR 无法完成（{type(error).__name__}）") from error


def read_pdf_page(page, position, ocr, counts, fallback, force=False):
    loc = f"p{position}"
    try:
        text = page.get_text(sort=True).strip()
        counts["text_pages"] += 1
        if text and (not pdf_slicer.readable(' '.join(text.splitlines())) or re.search(r"[\x00-\x08\x0e-\x1f]", text)):
            text = fallback(position)
            counts["legacy_text_pages"] += bool(text)
        min_area = page.rect.get_area() * .15
        images = page.get_image_info()
        tokens = re.findall(r"[\u3400-\u9fff]|[A-Za-z0-9]+", text)
        garbled = re.search(r"[\ufffd\ue000-\uf8ff]|\(cid:\d+\)|[?？]{4,}", text)
        strong = len(tokens) >= 80 and not garbled
        needs_ocr = force or not text or bool(garbled) or (not strong and any(
            (image["bbox"][2] - image["bbox"][0]) * (image["bbox"][3] - image["bbox"][1]) >= min_area
            for image in images
        ))
    except Exception as error:
        return row(position, "page_failed", loc, error=str(error))
    if not needs_ocr:
        return row(position, "text", loc, text, images=len(images))
    if not ocr or not all(digest for _, digest in ocr[2]):
        return row(position, "ocr_pending", loc, text, images=len(images), reason="缺少已配置的本地 OCR 语言数据")
    counts["ocr_attempted"] += 1
    try:
        extracted = run_ocr(page, position, ocr)
    except (RuntimeError, ValueError, OSError) as error:
        return row(position, "ocr_failed", loc, text, images=len(images), error=str(error))
    if not extracted:
        return row(position, "ocr_pending", loc, text, images=len(images), reason="OCR 无可用文字，待人工核对")
    counts["ocr_completed"] += 1
    # Some OCR engines insert spaces between each Chinese glyph.
    extracted = re.sub(r"(?<=[\u3400-\u9fff])[ \t]+(?=[\u3400-\u9fff])", "", extracted)
    if text:
        native_lines = {material_index.normalized(line) for line in text.splitlines() if line.strip()}
        extra = [line for line in extracted.splitlines()
                 if line.strip() and material_index.normalized(line) not in native_lines]
        extracted = "\n".join([text, *extra])
    return row(position, "ocr", loc, extracted, images=len(images))


def store_batch(db, signature, entries):
    with db:
        for entry in entries:
            store_row(db, signature, entry)


def extract_batch(path, positions, tools, child=True):
    # MuPDF is not thread safe. Each process owns its document; only the parent writes SQLite.
    counts = Counter()
    rows = []
    fallback_text = None

    def fallback(page):
        nonlocal fallback_text
        if fallback_text is None:
            _, fallback_text = pdf_slicer.inspect(path, 20)
        return fallback_text.get(page, "")

    ocr = tools.get("ocr")
    # In a dedicated worker the cwd workaround needs no extra Python process per page.
    previous = None
    if child and os.name == "nt" and ocr and not ocr[0].isascii() and Path(ocr[0]).is_dir():
        previous = os.getcwd()
        os.chdir(ocr[0])
        ocr = (".", *ocr[1:])
    try:
        with open_pdf(path) as document:
            for position in positions:
                try:
                    entry = read_pdf_page(document[position - 1], position, ocr, counts, fallback,
                                          tools.get("force_ocr", False))
                except Exception as error:
                    entry = row(position, "page_failed", f"p{position}", error=str(error))
                rows.append(entry)
    finally:
        if previous:
            os.chdir(previous)
    return rows, counts


def extract_pending(db, path, signature, pending, tools, counts):
    if not pending:
        return
    path = path.resolve()
    workers = min(6, max(2, os.cpu_count() or 2), (len(pending) + 7) // 8)
    pdf_tools = {key: tools.get(key) for key in ("ocr", "force_ocr")}
    batches = [pending[i:i+BATCH] for i in range(0, len(pending), BATCH)]
    if (workers == 1 or len(batches) == 1) and not (
            os.name == "nt" and tools.get("ocr") and not tools["ocr"][0].isascii()):
        for batch in batches:
            rows, metrics = extract_batch(path, batch, pdf_tools, False)
            store_batch(db, signature, rows)
            counts.update(metrics)
        return
    # Keep at most one batch per child in flight, including on large image-only documents.
    from concurrent.futures import wait, FIRST_COMPLETED
    from collections import deque
    queue = deque(batches)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        active = {}
        while True:
            while queue and len(active) < workers:
                batch = queue.popleft()
                active[pool.submit(extract_batch, path, batch, pdf_tools)] = batch
            if not active:
                break
            for future in wait(active, return_when=FIRST_COMPLETED).done:
                batch = active.pop(future)
                try:
                    rows, metrics = future.result()
                except Exception:
                    rows, metrics = extract_batch(path, batch, pdf_tools, False)
                store_batch(db, signature, rows)
                counts.update(metrics)


def pdf_pages(db, path, signature, cache, tools, counts):
    try:
        document = open_pdf(path)
        if document is None:
            images = {}
            metadata, texts = pdf_slicer.inspect(path, 20, image_counts=images)
            rows = []
            for position in range(1, metadata["pages"] + 1):
                if position in cache:
                    counts["reused"] += 1
                    continue
                text = texts.get(position, "").strip()
                rows.append(row(position, "ocr_pending", f"p{position}", text,
                                images=images.get(position, 0), reason="基础提取器无法核验扫描区域，待 PyMuPDF 或人工逐页核对"))
                counts["text_pages"] += 1
                if len(rows) == BATCH:
                    store_batch(db, signature, rows)
                    rows.clear()
            store_batch(db, signature, rows)
            def flatten(nodes, level=1):
                for node in nodes:
                    yield {"level": level, "title": node["title"], "page": node["page"]}
                    yield from flatten(node.get("children", ()), level + 1)

            return {"bookmarks": list(flatten(metadata["bookmarks"])), "pages": metadata["pages"],
                    "engine": "pdf_slicer"}
        with document:
            if document.needs_pass or not document.page_count:
                raise ValueError("PDF 需要密码或没有可访问页")
            try:
                bookmarks = [{"level": level, "title": title, "page": page}
                             for level, title, page in document.get_toc() if page > 0]
                bookmark_error = {}
            except Exception as error:
                bookmarks = []
                bookmark_error = {"bookmark_error": str(error)}
            pending = []
            for position in range(1, document.page_count + 1):
                previous = cache.get(position, {})
                if previous and (previous["status"] not in RETRY or
                                 (previous["status"] == "ocr_pending" and not (tools.get("ocr") and all(digest for _, digest in tools["ocr"][2])))):
                    counts["reused"] += 1
                    continue
                pending.append(position)
            extract_pending(db, path, signature, pending, tools, counts)
            return {"bookmarks": bookmarks, "pages": document.page_count, "engine": "PyMuPDF", **bookmark_error}
    except (OSError, ValueError, RuntimeError) as error:
        checkpoint(db, signature, row(0, "page_failed", "document", error=str(error)))
        return {"bookmarks": [], "pages": None, "engine": "unavailable"}


def seconds(value):
    match = CLOCK.fullmatch(value)
    if not match:
        raise ValueError("无法解析字幕时间戳：" + value)
    hours, minutes, whole, milli = (int(number or 0) for number in match.groups())
    return hours * 3600 + minutes * 60 + whole + milli / 1000


def time_label(value):
    millis = round(value * 1000)
    whole, milli = divmod(millis, 1000)
    minutes, second = divmod(whole, 60)
    hour, minute = divmod(minutes, 60)
    return f"{hour:02d}:{minute:02d}:{second:02d}.{milli:03d}"


def transcript_rows(path):
    text = path.read_text(encoding="utf-8-sig")
    suffix = path.suffix.casefold()
    if suffix == ".json":
        raw = json.loads(text)
        if not isinstance(raw, dict) or not isinstance(raw.get("segments"), list):
            raise ValueError("转写 JSON 需要 segments 列表")
        segments = []
        for item in raw["segments"]:
            if not isinstance(item, dict) or not isinstance(item.get("text"), str):
                raise ValueError("转写段需要 text 字段")
            segments.append((item.get("start"), item.get("end"), item["text"]))
    elif suffix in {".srt", ".vtt"}:
        segments = []
        for block in re.split(r"\n[ \t]*\n", text.strip()):
            lines = block.splitlines()
            if lines and lines[0].startswith(("NOTE", "STYLE", "REGION")):
                continue
            for i, line in enumerate(lines):
                if "-->" in line:
                    left, right = line.split("-->", 1)
                    segments.append((seconds(left.strip()), seconds(right.strip().split()[0]),
                                     "\n".join(lines[i+1:])))
                    break
    else:
        segments = [(None, None, paragraph) for paragraph in re.split(r"\n[ \t]*\n", text.strip())]
    for start, end, body in segments:
        body = body.strip()
        if not body:
            continue
        if start is None and end is None:
            yield body, {}
        elif (type(start) in (float, int) and type(end) in (float, int) and 0 <= start <= end < 10**8):
            yield body, {"start": start, "end": end}
        else:
            raise ValueError("转写时间须为非负秒数，开始时间不晚于结束时间")


def explicit_transcript(path):
    return path.suffix.casefold() in {".srt", ".vtt"} or path.name.casefold().endswith(
        (".transcript.json", ".transcript.md", ".transcript.txt"))


def transcript_candidates(files):
    """Pair adjacent files by their exact filename stem, preferring timestamped formats."""
    by_name = {(p.parent, p.name.casefold()): p for p in files}
    result = {}
    for audio in files:
        if audio.suffix.casefold() not in AUDIO_SUFFIXES:
            continue
        choices = [by_name[(audio.parent, audio.stem.casefold() + ext)]
                   for ext in TRANSCRIPT_SUFFIXES if (audio.parent, audio.stem.casefold() + ext) in by_name]
        result[audio] = choices
    return result


AUDIO_SUFFIXES = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".opus", ".wma"}


def audio_rows(db, path, signature, cache, tool, counts, transcripts):
    if transcripts:
        if cache and all(item["status"] == "provided" for item in cache.values()):
            counts["reused"] += len(cache)
            return {"transcript": next(iter(cache.values()))["transcript"], "segments": len(cache)}
        failed = []
        for transcript in transcripts:
            try:
                segments = list(transcript_rows(transcript))
                if not segments:
                    raise ValueError("转写文件没有可用文字")
            except (OSError, ValueError, UnicodeError, IndexError) as error:
                failed.append({"file": transcript.name, "error": str(error)})
                continue
            with db:
                db.execute("DELETE FROM scan_cache WHERE signature=?", (signature,))
                for position, (body, span) in enumerate(segments, 1):
                    store_row(db, signature, row(position, "provided", f"t{position}", body,
                                                 transcript=transcript.name, **span))
            counts["transcript_read"] += len(segments)
            return {"transcript": transcript.name, "segments": len(segments), "unreadable_transcripts": failed}
        checkpoint(db, signature, row(0, "transcript_failed", "audio", files=failed))
        # An explicitly configured local model remains available when all supplied transcripts are invalid.
        if path.suffix.casefold() not in AUDIO_SUFFIXES:
            return {"transcript": transcripts[0].name, "segments": None, "unreadable_transcripts": failed}
    if tool and tool[1] and tool[2]:
        from local_transcribe import transcribe
        result = transcribe(db, path, signature, cache, tool[0], counts)
        return {**result, **({"unreadable_transcripts": failed} if transcripts else {})}
    # Zero-config built-in SenseVoice-Small INT8 ONNX engine (auto-bootstraps once, then 100% offline!)
    import auto_asr
    result = auto_asr.transcribe_auto(db, path, signature, cache, counts)
    return {**result, **({"unreadable_transcripts": failed} if transcripts else {})}


def retire(db, source_id):
    if source_id:
        db.execute("INSERT OR IGNORE INTO scan_retired VALUES (?)", (source_id,))


def publish(db, key, sid, signature, path, digest, kind, title, role, entries, metadata, superseded):
    content = [(entry["location"], entry["body"]) for entry in entries if entry["body"]]
    published = identity(content)
    with db:
        previous = db.execute("SELECT source_id,published FROM scan_active WHERE source_key=?", (key,)).fetchone()
        indexed = 0
        if not previous or previous != (sid, published):
            if db.execute("SELECT 1 FROM materials WHERE source_id=?", (sid,)).fetchone():
                if material_index.fts_available(db):
                    db.execute("DELETE FROM material_chunk_fts WHERE rowid IN "
                               "(SELECT chunk_id FROM material_chunks WHERE source_id=?)", (sid,))
                db.execute("DELETE FROM material_chunks WHERE source_id=?", (sid,))
                db.execute("DELETE FROM materials WHERE source_id=?", (sid,))
            if content:
                material_index.ingest_original(db, sid, title, kind, "teacher" if kind == "audio_transcript" else "material",
                                               path.name, signature, content, doc_role=role)
                indexed = len(content)
        for old in {*superseded, previous[0] if previous else None} - {sid}:
            retire(db, old)
        db.execute("DELETE FROM scan_retired WHERE source_id=?", (sid,))
        db.execute("INSERT OR REPLACE INTO scan_active VALUES (?,?,?,?,?,?,?,?,?)",
                   (key, sid, signature, title, str(path.resolve()), digest, kind,
                    json.dumps(metadata, ensure_ascii=False), published))
    return indexed


def scan(workspace, path, key, role, tools, *, digest=None, title=None, transcripts=(), superseded=()):
    kind = "pdf" if path.suffix.casefold() == ".pdf" else "audio_transcript"
    digest = digest or file_hash(path)
    title = title or path.name
    transcript_key = [(transcript.name, file_hash(transcript)) for transcript in transcripts]
    from auto_asr import auto_enabled
    asr_sig = tools.get("asr") or ("auto_sensevoice_v1" if auto_enabled() else "asr_disabled")
    options = ((version("PyMuPDF"), tools.get("ocr"), tools.get("force_ocr", False)) if kind == "pdf" else
               (transcript_key, asr_sig))
    signature = identity(PDF_REVISION if kind == "pdf" else REVISION, kind, digest, options)
    sid = ("E" if role == "past_exam" else "M") + identity(key, role, signature)[:19]
    counts = Counter()
    with closing(sqlite3.connect(workspace.db, timeout=30)) as db:
        prepare(db)
        cache = checkpoints(db, signature)
        previous = db.execute("SELECT details FROM scan_active WHERE signature=? LIMIT 1", (signature,)).fetchone()
        complete = (kind != "pdf" or (previous and len(cache) == json.loads(previous[0]).get("pages")))
        reusable = previous and complete and cache and all(entry["status"] not in RETRY for entry in cache.values())
        if reusable:
            metadata = json.loads(previous[0])
            counts["reused"] += len(cache)
        else:
            metadata = (pdf_pages(db, path, signature, cache, tools, counts) if kind == "pdf" else
                        audio_rows(db, path, signature, cache, tools.get("asr"), counts, transcripts))
        if metadata.get("pages") or metadata.get("segments"):
            with db:
                db.execute("DELETE FROM scan_cache WHERE signature=? AND position=0", (signature,))
        entries = list((cache if reusable else checkpoints(db, signature)).values())
        counts["indexed"] = publish(db, key, sid, signature, path, digest, kind, title, role, entries, metadata, superseded)
    states = Counter(entry["status"] for entry in entries)
    pending = sum(states[status] for status in RETRY)
    status = ("needs_ocr" if kind == "pdf" else "needs_transcribe") if pending else "ready"
    return {"source_id": sid, "role": role, "sha256": digest, "status": status, "states": dict(states),
            "metrics": {key: counts[key] for key in ("text_pages", "legacy_text_pages", "ocr_attempted", "ocr_completed", "transcript_read",
                                                         "asr_attempted", "asr_completed", "reused", "indexed")},
            **metadata, **({"warning": f"《{title}》有 {pending} 项待核对（{'OCR 或抽页' if kind == 'pdf' else '课堂转写'}），见 scan-status。"} if pending else {})}


def scan_status(workspace, source_id=None):
    """Return every page or segment, including pending ones, without dumping all text."""
    if not workspace.db.is_file():
        return []
    with closing(sqlite3.connect(workspace.db)) as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='scan_active'").fetchone():
            return []
        result = []
        for sid, signature, title, digest, kind, details in db.execute(
                "SELECT source_id,signature,filename,digest,kind,details FROM scan_active ORDER BY filename"):
            if source_id and sid != source_id:
                continue
            entries = list(checkpoints(db, signature).values())
            entries = [{key: val for key, val in entry.items() if key not in {"body", "segments"}} for entry in entries]
            result.append({"source_id": sid, "title": title, "sha256": digest, "kind": kind,
                           **json.loads(details), "coverage": entries})
        return result


POINT = re.compile(CUE.pattern + r"|一定考|必出|重点|考点|要掌握|要记住|不(?:会|用|需)考|不在考试范围|必背|识图题|名词解释|简答题")
NEGATIVE = re.compile(r"不(?:会|用|需)?考|不在考试范围|不列入考试|不要求掌握")


def bookmark_tree(bookmarks):
    tree, stack = [], []
    for item in bookmarks:
        level = item.get("level", 1)
        while stack and stack[-1][0] >= level:
            stack.pop()
        node = {"title": item["title"], "page": item["page"]}
        (stack[-1][1].setdefault("children", []) if stack else tree).append(node)
        stack.append((level, node))
    return tree


def scan_digest(workspace, manifest):
    import media_extract
    points, pdfs, images = [], [], []
    result = dict(teacher_points=points, pdfs=pdfs, images=images)
    if not workspace.db.is_file():
        return result
    retired = {sid for source in manifest.get("sources", {}).values() for sid in source.get("superseded", [])}

    def collect(sid, title, location, text, span, kind):
        for sentence in re.split(r"(?<=[。！？!?；;])|\n", text):
            if not POINT.search(sentence) and not NEGATIVE.search(sentence):
                continue
            label = ("不考" if NEGATIVE.search(sentence) else
                     "必考" if re.search("必考|一定考|必出", sentence) else "重点")
            point = dict(source_id=sid, title=title, location=location, kind=kind,
                         quote=sentence.strip(), category=label)
            if span.get("start") is not None:
                point.update(start=span["start"], end=span.get("end"), time=time_label(span["start"]))
            if location.startswith("p") and location[1:].isdigit():
                point["page"] = int(location[1:])
            points.append(point)

    with closing(sqlite3.connect(workspace.db)) as db:
        exists = lambda name: media_extract.table_exists(db, name)
        if exists("scan_retired"):
            retired.update(sid for sid, in db.execute("SELECT source_id FROM scan_retired"))
        scanned = set()
        if exists("scan_active"):
            for sid, signature, title, kind, raw in db.execute(
                    "SELECT source_id,signature,filename,kind,details FROM scan_active ORDER BY kind,filename"):
                if sid in retired:
                    continue
                scanned.add(sid)
                details = json.loads(raw)
                pages, ranking = [], []
                for n, location, body, status, extra in db.execute(
                        "SELECT position,location,body,status,details FROM scan_cache WHERE signature=? ORDER BY position",
                        (signature,)):
                    info = json.loads(extra)
                    if kind == "audio_transcript":
                        for segment in info.get("segments") or [dict(info, text=body)]:
                            collect(sid, title, location, segment["text"], segment, kind)
                    elif n:
                        chars = len("".join(body.split()))
                        hits = len(POINT.findall(body))
                        pages.append(dict(page=n, chars=chars, has_image=bool(info.get("images")), status=status))
                        ranking.append((hits / max(chars, 80), hits, chars, n))
                        if hits or NEGATIVE.search(body):
                            label = "pdf_notes" if re.search("笔记|重点|课堂|手写|notes", title, re.I) else "pdf_candidate"
                            collect(sid, title, location, body, {}, label)
                if kind == "pdf":
                    top = [dict(page=n, hits=hits) for _, hits, _, n in sorted(ranking, reverse=True)[:20]]
                    pdfs.append(dict(source_id=sid, title=title, bookmarks=bookmark_tree(details.get("bookmarks", [])),
                                     page_count=details.get("pages"), pages=pages, top_pages=top))
        if exists("material_chunks"):
            for sid, title, location, body, kind in db.execute(
                    "SELECT source_id,title,location,body,kind FROM materials JOIN material_chunks USING(source_id) "
                    "WHERE doc_role != 'past_exam' ORDER BY source_id,chunk_id"):
                if sid not in retired and sid not in scanned:
                    collect(sid, title, location, body, {}, kind)
        for asset in media_extract.assets_in(db):
            if asset["source_id"] not in retired:
                images.append({k: asset[k] for k in ("source_id", "location", "asset_id", "filename")})
    return result


def point_candidates(workspace, limit=30):
    if not workspace.db.is_file():
        return []
    result = []
    with closing(sqlite3.connect(workspace.db)) as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='scan_active'").fetchone():
            return result
        for sid, signature, title in db.execute(
                "SELECT source_id,signature,filename FROM scan_active WHERE kind='audio_transcript' ORDER BY filename"):
            for entry in checkpoints(db, signature).values():
                segments = entry.get("segments") or [{"text": entry["body"], **{
                    key: entry[key] for key in ("start", "end") if key in entry}}]
                for segment in segments:
                    for sentence in re.split(r"(?<=[。！？!?；;])|\n", segment["text"]):
                        cue = CUE.search(sentence)
                        if not cue:
                            continue
                        subject = (sentence[cue.end():].strip(" ：:，,。；;！!？?「」")
                                   or sentence[:cue.start()].strip(" ：:，,。；;！!？?「」"))
                        focus = {"title": title, "anchor": f"[{sid}#{entry['location']}]",
                                 "quote": sentence.strip(), "cue": cue[0], "query": subject}
                        if "start" in segment:
                            focus.update(start=segment["start"], end=segment["end"],
                                         time=time_label(segment["start"]))
                        result.append(focus)
                        if len(result) == limit:
                            return result
    return result


def enrich_hit(db, hit):
    record = db.execute("SELECT signature,details FROM scan_active WHERE source_id=?", (hit["source_id"],)).fetchone()
    if not record:
        return hit
    first = db.execute("SELECT position,status,details FROM scan_cache WHERE signature=? AND location=?",
                       (record[0], hit["location"])).fetchone()
    if not first:
        return hit
    position, status, extra = first
    hit = {**hit, "coverage_status": status, **json.loads(extra)}
    if hit["kind"] == "pdf":
        bookmarks = [mark for mark in json.loads(record[1]).get("bookmarks", []) if mark["page"] <= position]
        hit.update(page=position, bookmark=bookmarks[-1]["title"] if bookmarks else None,
                   context=[{"page": number, "status": state, "excerpt": body[:420]}
                            for number, state, body in db.execute(
                                "SELECT position,status,body FROM scan_cache WHERE signature=? AND position BETWEEN ? AND ? "
                                "ORDER BY position", (record[0], max(1, position-1), position+1))])
    return hit


def search(workspace, query, limit=5, *, materials_only=False, source_id=None):
    """Look up text or page/bookmark and widen weak hits with split terms and nearby pages."""
    if not workspace.db.is_file():
        return {"query": query, "expanded": False, "hits": []}
    query = query.strip()
    if not query or limit < 1:
        raise ValueError("检索词不能为空，条数须大于零")
    with closing(sqlite3.connect(workspace.db)) as db:
        have_scan = db.execute("SELECT 1 FROM sqlite_master WHERE name='scan_active'").fetchone()
        requested_page = PAGE.fullmatch(query) if source_id else None
        hits = []
        if have_scan and not materials_only:
            query_text = material_index.normalized(query)
            source_rows = db.execute("SELECT source_id,filename,signature,details FROM scan_active WHERE kind='pdf' "
                                     "AND (? IS NULL OR source_id=?)", (source_id, source_id))
            for sid, title, signature, details in source_rows:
                pages = ({int(requested_page[1])} if requested_page else
                         {mark["page"] for mark in json.loads(details).get("bookmarks", [])
                          if query_text in material_index.normalized(mark["title"])})
                for page in sorted(pages):
                    target = db.execute("SELECT body FROM scan_cache WHERE signature=? AND position=?",
                                        (signature, page)).fetchone()
                    if target:
                        hits.append({"source_id": sid, "title": title, "kind": "pdf", "origin": "material",
                                     "location": f"p{page}", "anchor": f"[{sid}#p{page}]",
                                     "snippet": target[0][:260], "score": 1000})
        origin = "material" if materials_only else None
        expanded = False
        if not requested_page:
            hits += material_index.search_in(db, query, limit=limit, origin=origin, source_id=source_id)
            if len(hits) < limit or max((hit["score"] for hit in hits), default=0) < 100:
                terms = list(dict.fromkeys(re.findall(r"[\w\u3400-\u9fff]+", query)))
                if len(terms) == 1 and len(terms[0]) >= 4 and re.search(r"[\u3400-\u9fff]", terms[0]):
                    middle = len(terms[0]) // 2
                    terms = [terms[0][:middle], terms[0][middle:]]
                for term in terms[:6]:
                    if term != query and len(term) > 1:
                        expanded = True
                        hits.extend(material_index.search_in(db, term, limit=limit, origin=origin, source_id=source_id))
        unique = {hit["anchor"]: hit for hit in sorted(hits, key=lambda hit: hit["score"])}
        ranked = sorted(unique.values(), key=lambda hit: (-hit["score"], hit["source_id"], hit["location"]))[:limit]
        if have_scan:
            ranked = [enrich_hit(db, hit) for hit in ranked]
    return {"query": query, "expanded": expanded, "hits": ranked}


def page_images(workspace, source_id, page, out, neighbors):
    """Render the source page(s) on demand. Keep the complete page, so figures and labels survive."""
    if page < 1 or not 0 <= neighbors <= 3:
        raise ValueError("页码至少为 1，相邻页范围为 0–3")
    if not workspace.db.is_file():
        raise ValueError("没有已索引的资料")
    with closing(sqlite3.connect(workspace.db)) as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='scan_active'").fetchone():
            raise ValueError("没有已索引的 PDF 来源")
        selected = db.execute("SELECT source_path,digest FROM scan_active WHERE source_id=? AND kind='pdf'",
                              (source_id,)).fetchone()
    if not selected:
        raise ValueError("没有匹配的 PDF 来源")
    path = Path(selected[0])
    if file_hash(path) != selected[1]:
        raise ValueError("PDF 已更换，请先重跑扫描")
    document = open_pdf(path)
    if document is None:
        raise ValueError("原页渲染需要本地 PyMuPDF")
    result = []
    with document:
        if not 1 <= page <= len(document):
            raise ValueError("页码超出 PDF 范围")
        out.mkdir(parents=True, exist_ok=True)
        for index in range(max(1, page-neighbors), min(len(document), page+neighbors)+1):
            output = out / f"{source_id}-p{index}.png"
            document[index-1].get_pixmap(dpi=160, alpha=False).save(output)
            result.append(str(output))
    return result

