"""Offline course intake and opt-in, loopback-only streaming upload."""
import argparse
import errno
from contextlib import closing, nullcontext
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import stat
import sys
from tempfile import NamedTemporaryFile
from threading import Thread, Timer
from urllib.parse import quote, unquote, urlsplit
import webbrowser
from zipfile import BadZipFile, ZipFile

from ai_memory import config_lock
from course_brief import AUDIO_SUFFIXES, SUFFIXES
from inbox_paths import (
    BLOCK, LARGE_PDF, atomic_text, checked, component, directory, now, read_json, write_json,
)
import exam_types_bridge as exam_types
import material_index
import media_extract
import evidence_scan
import pdf_slicer
from drop_adapter_ui import html

MANIFEST = "inbox-manifest.json"
ROLES = {"textbook": "textbook", "slides": "slides", "exam": "past_exam", "notes": "notes", "audio": "notes"}
MAX_FILE = 2 * 1024 * BLOCK
MAX_FILES = 4000
SHA = re.compile(r"[a-f0-9]{64}")
OCR_NOTICE = "按块交由 AI Agent 原生 PDF/OCR 工具提取，其余资料照常出书。"
AUDIO_NOTICE = "请助手立即调用 AI Agent 原生语音转写能力（或 auto_asr.py）提取文字（标注为课堂重点）后放回原件目录重跑 build；其余资料已先行照常出书。"


def metadata(name, role, digest, size, stored=None):
    name = component(name)
    if ((Path(name).suffix.lower() not in SUFFIXES | {".srt", ".vtt"}
             and not name.casefold().endswith(".transcript.json")) or not isinstance(role, str) or role not in ROLES
            or not isinstance(digest, str) or not SHA.fullmatch(digest)
            or type(size) is not int or not 0 < size <= MAX_FILE):
        raise ValueError(f"投递文件格式、角色、大小或摘要无效：{name}")
    stored = component(stored if stored is not None else digest + Path(name).suffix.lower())
    if Path(stored).suffix.lower() != Path(name).suffix.lower():
        raise ValueError("投递清单中的文件后缀不一致")
    return {"name": name, "path": "raw/" + stored, "role": role, "sha256": digest, "size": size}


def validate(value):
    if value.get("version") != 1 or not isinstance(value.get("files"), list) or len(value["files"]) > MAX_FILES:
        raise ValueError("投递交接单版本或文件列表无效")
    course = component(value.get("course"))
    rows, paths, hashes = [], set(), set()
    for row in value["files"]:
        if not isinstance(row, dict):
            raise ValueError("无效的投递文件记录")
        path = row.get("path")
        if not isinstance(path, str) or not path.startswith("raw/"):
            raise ValueError("投递文件必须放在 raw/ 内")
        entry = metadata(row.get("name"), row.get("role"), row.get("sha256"), row.get("size"), path[4:])
        key = path.casefold()
        if key in paths or entry["sha256"] in hashes:
            raise ValueError("交接单包含重复的文件路径或摘要")
        paths.add(key)
        hashes.add(entry["sha256"])
        rows.append({**row, **entry})
    return {**value, "course": course, "files": rows}


def empty(course):
    return {"version": 1, "course": course, "files": []}


def bundle(package):
    infos = package.infolist()
    if len(infos) > MAX_FILES + 3:
        raise ValueError("ZIP 文件数量超限")
    extra = {exam_types.INPUT, exam_types.SUMMARY}
    names = {}
    for info in infos:
        name = info.orig_filename
        if name != info.filename or (name != MANIFEST and name not in extra and not name.startswith("raw/")):
            raise ValueError("ZIP 包含交接单以外的路径")
        if name in extra and info.file_size > 64 * 1024:
            raise ValueError("题型说明文件过大")
        if name != MANIFEST and name not in extra:
            component(name[4:])
        mode = stat.S_IFMT(info.external_attr >> 16)
        if (name.casefold() in names or mode not in (0, stat.S_IFREG)
                or info.flag_bits & 1 or info.file_size > MAX_FILE):
            raise ValueError("ZIP 包含重复路径、链接、加密文件或超限文件")
        names[name.casefold()] = info
    if MANIFEST not in names or names[MANIFEST].file_size > 8 * BLOCK:
        raise ValueError("ZIP 缺少有效的投递交接单")
    manifest = validate(json.loads(package.read(MANIFEST)))
    if {row["path"] for row in manifest["files"]} | {MANIFEST} != {info.filename for info in infos if info.filename not in extra}:
        raise ValueError("ZIP 文件和交接单不一致")
    if any(package.getinfo(row["path"]).file_size != row["size"] for row in manifest["files"]):
        raise ValueError("ZIP 内文件大小与交接单不一致")
    return manifest


def read_blocks(stream, size):
    while size:
        block = stream.read(min(BLOCK, size))
        if not block:
            raise ValueError("文件长度不足，投递未完成")
        size -= len(block)
        yield block


def copy_checked(stream, target, size, digest=None):
    """Write and verify in 1 MiB blocks before atomically publishing."""
    target = checked(target)
    directory(target.parent)
    checksum = sha256()
    with NamedTemporaryFile(dir=target.parent, delete=False) as handle:
        tmp = Path(handle.name)
        try:
            for block in read_blocks(stream, size):
                handle.write(block)
                checksum.update(block)
            actual = checksum.hexdigest()
            if digest is not None and actual != digest:
                raise ValueError("文件 SHA-256 与交接单不一致")
            handle.close()
            os.replace(tmp, checked(target))
            return actual
        finally:
            handle.close()
            tmp.unlink(missing_ok=True)


def stream_digest(handle):
    checksum = sha256()
    for block in iter(lambda: handle.read(BLOCK), b""):
        checksum.update(block)
    return checksum.hexdigest()


def file_matches(path, row):
    path = checked(path)
    if not path.is_file() or path.stat().st_size != row["size"]:
        return False
    with path.open("rb") as handle:
        return stream_digest(handle) == row["sha256"]


def is_pdf(row):
    return Path(row["name"]).suffix.lower() == ".pdf"


def pdf_summary(row):
    if row.get("ocr_plan") or row.get("status") == "needs_ocr":
        return "pending_ocr"
    if row.get("pdf_type"):
        return "indexed" if row.get("synced_at") else "sliced"
    return "waiting" if is_pdf(row) else None


def synopsis(manifest, path, kind):
    files = manifest["files"]
    pdfs = [{"name": row["name"], "large": row["size"] > LARGE_PDF, "pages": row.get("pages"),
             "chunks": row.get("chunks", 0), "status": pdf_summary(row),
             "ocr_plan": row.get("ocr_plan")} for row in files if is_pdf(row)]
    return {"course": manifest["course"], "path": str(path), "kind": kind, "file_count": len(files),
            "pending_files": sum(not row.get("synced_at") for row in files),
            "has_large_pdf": any(row["large"] or (row["pages"] or 0) > 20 for row in pdfs),
            "pdfs": pdfs, "updated_at": manifest.get("updated_at"), "synced_at": manifest.get("synced_at")}


def zip_receipt(path):
    return path.with_name(path.name + ".sync.json")


def merged_status(manifest, receipt):
    synced = receipt.get("files", {})
    return {**manifest, "synced_at": receipt.get("synced_at", manifest.get("synced_at")),
            "files": [{**row, **synced.get(row["sha256"], {})} for row in manifest["files"]]}


def scan(root, workspace_receipt=None):
    root = checked(root)
    items, warnings = [], []
    if not root.exists():
        return {"courses": items, "warnings": warnings}
    paths = [root] if root.is_file() or checked(root / MANIFEST).exists() else sorted(root.iterdir())
    for path in paths:
        try:
            checked(path)
            if path.is_dir() and checked(path / MANIFEST).is_file():
                manifest = validate(read_json(path / MANIFEST))
                if workspace_receipt:
                    manifest = merged_status(manifest, workspace_receipt)
                items.append(synopsis(manifest, path, "directory"))
            elif path.suffix.lower() == ".zip" and path.is_file():
                with ZipFile(path) as package:
                    manifest = merged_status(bundle(package), workspace_receipt or read_json(zip_receipt(path)))
                items.append(synopsis(manifest, path, "zip"))
        except (OSError, ValueError, TypeError, BadZipFile, KeyError) as error:
            warnings.append(f"《{path.name}》无法扫描：{error}")
    return {"courses": items, "warnings": warnings}


def overview(root, course, workspace_receipt=None):
    result = scan(root, workspace_receipt)
    result["courses"] = [item for item in result["courses"] if item["course"] == course]
    for item in result["courses"]:
        for pdf in item["pdfs"]:
            if pdf["status"] == "pending_ocr":
                result["warnings"].append(f"《{pdf['name']}》待 OCR。{OCR_NOTICE}")
    return result


def describe_pdf(result):
    return {"pdf_type": result["type"], "pages": result["pages"], "chunks": len(result["chunks"]),
            "ocr_plan": result.get("ocr_plan")}


def is_audio(row):
    return Path(row["name"]).suffix.lower() in AUDIO_SUFFIXES or row.get("role") == "audio"


def index_file(workspace, row, target):
    role = ROLES[row["role"]]
    title = Path(row["name"]).stem
    sid = ("E-" if role == "past_exam" else "I-") + row["sha256"][:32]
    if is_audio(row):
        return {"audio": True, "status": "needs_transcribe"}, [], [f"《{row['name']}》为音频资料。{AUDIO_NOTICE}"]
    if not is_pdf(row):
        return {}, [media_extract.ingest(workspace, target, doc_role=role, title=title, source_id=sid)], []
    chunk_dir = workspace.root / "chunks"
    result = pdf_slicer.slice_pdf(target, chunk_dir, display_name=row["name"])
    indexed = []
    for part in result["chunks"]:
        if part.get("markdown"):
            name = component(part["markdown"])
            label = part.get("title") or f"{title}（第 {part['start_page']}–{part['end_page']} 页）"
            indexed.append(material_index.ingest(workspace.db, checked(chunk_dir / name), title=label,
                                                kind="pdf", doc_role=role, source_id=sid + "-" + part["id"]))
    warnings = []
    if result.get("ocr_plan"):
        warnings.append(f"《{row['name']}》有页面未读到可用文字。{OCR_NOTICE}")
    elif result["parser_partial"]:
        warnings.append(f"《{row['name']}》的部分 PDF 结构无法识别。建议核对原页。")
    return describe_pdf(result), indexed, warnings


def lock(path):
    checked(path.with_suffix(path.suffix + ".lock"))
    return config_lock(path)


def save_types(folder, payload):
    record = exam_types.normalize(payload,"student_input",optional=True)
    write_json(checked(folder / exam_types.INPUT),record)
    atomic_text(checked(folder / exam_types.SUMMARY),record["raw_text"])
    return record


def intake_types(source, archive):
    for name in (exam_types.INPUT,exam_types.SUMMARY):
        if archive:
            if name not in archive.namelist():
                continue
            text=archive.read(name).decode("utf-8-sig")
        else:
            path=checked(source.parent / name)
            if not path.is_file():
                continue
            text=exam_types.load_text(path)
        value=json.loads(text) if name==exam_types.INPUT else {"raw_text":text}
        return exam_types.normalize(value,"student_input",optional=True)
    return None


def ingest(course, workspace, inbox_root=None, from_zip=None, *, scan_tools=None):
    """Import a directory or a verified archive and retain a retryable per-file receipt."""
    from workflow import Workspace

    course = component(course)
    workspace = Workspace(directory(workspace))
    for relative in ("progress.sqlite", "progress.sqlite-journal", "progress.sqlite-wal", "progress.sqlite-shm",
                     "原件", "chunks", media_extract.IMAGE_DIR, "inbox-receipt.json"):
        checked(workspace.root / relative)
    if from_zip is None:
        root = checked(inbox_root)
        folder = root if checked(root / MANIFEST).is_file() else checked(root / course)
        source = checked(folder / MANIFEST)
        if not source.is_file():
            raise ValueError(f"未找到《{course}》的投递交接单")
    else:
        source = checked(from_zip)
    receipt_path = workspace.root / "inbox-receipt.json"
    with lock(receipt_path), (lock(source) if scan_tools is None else nullcontext()), (ZipFile(source) if from_zip else nullcontext()) as archive:
        manifest = bundle(archive) if archive else validate(read_json(source))
        if manifest["course"] != course:
            raise ValueError(f"投递交接单属于《{manifest['course']}》，请核对课程名")
        types = intake_types(source,archive)
        imported = read_json(receipt_path) or {"version": 1, "files": {}}
        target_folder = directory(workspace.root / "投递资料")
        warnings, added, duplicates = [], 0, 0
        synced = {}
        scan_results = []
        if scan_tools is not None:
            # Stage and verify every member before pairing by original name, regardless of upload order.
            by_name = {Path(row["name"]): row for row in manifest["files"]}
            transcript_pairs = evidence_scan.transcript_candidates(list(by_name))
            paired = {name for choices in transcript_pairs.values() for name in choices}
            explicit = {name for name in by_name if evidence_scan.explicit_transcript(name)}
            stage = directory(workspace.root / "投递转写")
            for name in paired | explicit:
                member = by_name[name]
                target = checked(stage / member["sha256"] / name.name)
                directory(target.parent)
                with (archive.open(member["path"]) if archive else checked(source.parent / member["path"]).open("rb")) as handle:
                    if not file_matches(target, member):
                        copy_checked(handle, target, member["size"], member["sha256"])
                    elif stream_digest(handle) != member["sha256"]:
                        raise ValueError(f"投递文件 SHA-256 与交接单不一致：{name}")
            manifest["files"].sort(key=lambda record: not is_audio(record))
        for row in manifest["files"]:
            digest = row["sha256"]
            extension = Path(row["name"]).suffix
            stored = checked(target_folder / (digest + extension.lower()))
            raw = checked(source.parent / row["path"]) if not archive else None
            if raw is not None and (not raw.is_file() or raw.stat().st_size != row["size"]):
                raise ValueError(f"投递文件缺失或已改变：{row['name']}")
            previous = imported["files"].get(digest, {})
            if not previous or not file_matches(stored, row):
                with (archive.open(row["path"]) if archive else raw.open("rb")) as handle:
                    copy_checked(handle, stored, row["size"], digest)
            else:
                with (archive.open(row["path"]) if archive else raw.open("rb")) as handle:
                    if stream_digest(handle) != digest:
                        raise ValueError(f"投递文件 SHA-256 与交接单不一致：{row['name']}")
            if scan_tools is not None:
                source_name = Path(row["name"])
                if source_name in paired:
                    row["synced_at"] = now()
                    synced[digest] = {"synced_at": row["synced_at"]}
                    continue
                if is_pdf(row) or is_audio(row) or source_name in explicit:
                    choices = [source_name] if source_name in explicit else transcript_pairs.get(source_name, ())
                    transcript_paths = [checked(stage / by_name[name]["sha256"] / name.name) for name in choices]
                    key = "inbox/" + source_name.name.casefold()
                    old = [sid for item in imported["files"].values()
                           if item.get("details", {}).get("name") == source_name.name
                           for sid in item["sources"]]
                    scan_input = transcript_paths[0] if source_name in explicit else stored
                    result = evidence_scan.scan(workspace, scan_input, key, ROLES[row["role"]], scan_tools,
                                                digest=digest, title=row["name"], transcripts=transcript_paths,
                                                superseded=[*old, *previous.get("sources", [])])
                    for previous_digest, record in list(imported["files"].items()):
                        if previous_digest != digest and record.get("details", {}).get("name") == source_name.name:
                            del imported["files"][previous_digest]
                    details = {**result, "name": row["name"], "pdf_type": "page_indexed" if is_pdf(row) else None,
                               "chunks": sum(result["states"].values())}
                    notice = [result["warning"]] if result.get("warning") else []
                    warnings.extend(notice)
                    scan_results.append(result)
                    imported["files"][digest] = {"role": row["role"], "details": details, "warnings": notice,
                                                 "chunk_files": [], "sources": [result["source_id"]]}
                    write_json(receipt_path, imported)
                    row.update(details, synced_at=now())
                    synced[digest] = {k: row[k] for k in ("synced_at", "status", "pdf_type", "pages", "chunks") if k in row}
                    added += not bool(previous)
                    duplicates += bool(previous)
                    continue
                if source_name.suffix.lower() in {".srt", ".vtt", ".json"}:
                    warnings.append(f"《{row['name']}》尚未匹配同名录音")
                    continue
            if (previous and previous.get("role") == row["role"] and workspace.db.is_file()
                    and all(checked(workspace.root / "chunks" / name).is_file()
                            for name in previous.get("chunk_files", []))):
                duplicates += 1
                details = previous["details"]
                warnings.extend(previous.get("warnings", []))
            else:
                try:
                    details, indexed, notices = index_file(workspace, row, stored)
                    if is_pdf(row):
                        pdfs = read_json(workspace.root / "chunks" / "pdf-index.json")
                        record = next(item for item in pdfs["pdfs"] if item["sha256"] == digest)
                        files = [part["markdown"] for part in record["chunks"] if part.get("markdown")]
                        if record.get("ocr_plan"):
                            files.append(record["ocr_plan"])
                    else:
                        files = []
                except (ValueError, OSError, KeyError, BadZipFile, sqlite3.Error) as error:
                    warnings.append(f"《{row['name']}》暂未入库：{error}")
                    continue
                added += not bool(previous)
                warnings.extend(notices)
                if indexed or is_pdf(row):
                    imported["files"][digest] = {"role": row["role"], "details": details, "warnings": notices,
                                                  "chunk_files": files, "sources": [item["source_id"] for item in indexed]}
                    write_json(receipt_path, imported)
            row.update(details, synced_at=now())
            synced[digest] = {"synced_at": row["synced_at"]}
        if types is not None:
            save_types(workspace.root,types)
        manifest["synced_at"] = now()
        if scan_tools is not None:
            # Keep status in the workspace. External inbox members are read-only.
            receipt = imported.get("sync", {})
            old = receipt.get("files", {})
            imported["sync"] = {"synced_at": manifest["synced_at"], "files": {**old, **synced}}
            write_json(receipt_path, imported)
        elif archive:
            write_json(zip_receipt(source), {"synced_at": manifest["synced_at"],
                       "files": {row["sha256"]: {key: row[key] for key in ("synced_at", "pdf_type", "pages", "chunks", "ocr_plan")
                                                 if key in row} for row in manifest["files"]}})
        else:
            write_json(source, manifest)
    return {**synopsis(manifest, source, "zip" if from_zip else "directory"),
            "added": added, "duplicates": duplicates, "warnings": list(dict.fromkeys(warnings)),
            **({"scan_sources": scan_results} if scan_tools is not None else {}),
            **({"exam_types":types} if types is not None else {})}


def ingest_from(selection, course, workspace, *, scan_tools=None):
    selection = checked(selection)
    if selection.suffix.lower() == ".zip" and selection.is_file():
        return [ingest(course, workspace, from_zip=selection, scan_tools=scan_tools)]
    result = overview(selection, course)
    if not result["courses"]:
        raise ValueError(f"投递箱中没有《{course}》的目录或投递包")
    return [ingest(item["course"], workspace, scan_tools=scan_tools, **{"from_zip" if item["kind"] == "zip" else "inbox_root": item["path"]})
            for item in result["courses"]]


def render_ui(output):
    atomic_text(output, html())
    return {"path": str(checked(output))}


def serve(root, port, *, course="", open_browser=False, timeout_seconds=0, return_summary=False):
    root = directory(root)
    if not 0 <= port <= 65535:
        raise ValueError("端口号须在 0 到 65535 之间")

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(60)
            super().setup()

        def log_message(self, *_):
            pass

        def response(self, status, body, content_type="application/json; charset=utf-8", token=None):
            body = (body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)).encode()
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Content-Security-Policy",
                             "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; form-action 'none'")
            if token:
                self.send_header("X-Next-Token", token)
            self.end_headers()
            self.wfile.write(body)

        def local(self):
            return (self.headers.get("Host") == host and self.headers.get("Origin") in (None, "http://" + host)
                    and self.headers.get("Sec-Fetch-Site") in (None, "same-origin", "none"))

        def do_GET(self):
            if not self.local() or urlsplit(self.path).path != "/":
                self.response(403, {"error": "仅允许打开本机投递入口"})
                return
            self.response(200, html(serving=True), "text/html; charset=utf-8")

        def request_course(self):
            name = component(unquote(self.headers.get("X-Course", ""), errors="strict"))
            if self.server.received and name != self.server.finished_course:
                raise ValueError("本批课程与已投递课程不同，请另开投递箱。")
            return name

        def do_POST(self):
            authorization = self.headers.get("Authorization", "")
            if (not self.local() or not authorization.isascii() or
                    not secrets.compare_digest(authorization, "Bearer " + self.server.token)):
                self.response(403, {"error": "投递口令无效或已使用"})
                return
            self.server.token = secrets.token_urlsafe(32)
            token = self.server.token
            req_path = urlsplit(self.path).path
            if req_path == "/shutdown":
                Thread(target=self.server.shutdown, daemon=True).start()
                self.response(200, {"stopped": True})
                return
            if req_path == "/finish":
                try:
                    raw_course = self.request_course() if self.headers.get("X-Course") else ""
                except ValueError as error:
                    self.response(400, {"error": str(error)}, token=token)
                    return
                self.server.finished = True
                if raw_course:
                    self.server.finished_course = raw_course
                Thread(target=self.server.shutdown, daemon=True).start()
                self.response(200, {"finished": True, "course": self.server.finished_course})
                return
            if req_path == "/exam-types":
                try:
                    length=int(self.headers.get("Content-Length",""))
                    if len(self.headers.get_all("Content-Length",[]))!=1 or self.headers.get("Transfer-Encoding") or not 1<=length<=65536:
                        raise ValueError("题型说明长度无效")
                    course_name = self.request_course()
                    payload=json.loads(self.rfile.read(length).decode("utf-8"))
                    folder=directory(root / course_name)
                    with lock(folder / MANIFEST):
                        result=save_types(folder,payload)
                    self.response(200,{"exam_types":result},token=token)
                except (OSError,ValueError,UnicodeError,TypeError) as error:
                    self.response(400,{"error":str(error)},token=token)
                return
            if req_path != "/upload":
                self.response(404, {"error": "未找到投递操作"}, token=token)
                return
            try:
                if self.headers.get("Transfer-Encoding") or len(self.headers.get_all("Content-Length", [])) != 1:
                    raise ValueError("上传须指定一个文件长度")
                course_name = self.request_course()
                size = int(self.headers.get("Content-Length", ""))
                row = metadata(unquote(self.headers.get("X-Filename", ""), errors="strict"),
                               self.headers.get("X-Role"), self.headers.get("X-Sha256"), size)
                folder = directory(root / course_name)
                manifest_path = folder / MANIFEST
                with lock(manifest_path):
                    manifest = validate(read_json(manifest_path) or empty(course_name))
                    if manifest["course"] != course_name:
                        raise ValueError("课程文件夹与交接单不一致")
                    existing = next((item for item in manifest["files"] if item["sha256"] == row["sha256"]), None)
                    if not existing and len(manifest["files"]) >= MAX_FILES:
                        raise ValueError("课程投递文件数量超限")
                    if existing:
                        row = existing
                        if row["size"] != size:
                            raise ValueError("相同摘要的投递文件长度不一致")
                    target = checked(folder / row["path"])
                    if existing and not is_pdf(row) and file_matches(target, row):
                        checksum = sha256()
                        for block in read_blocks(self.rfile, size):
                            checksum.update(block)
                        if checksum.hexdigest() != row["sha256"]:
                            raise ValueError("文件 SHA-256 与交接单不一致")
                    else:
                        copy_checked(self.rfile, target, size, row["sha256"])
                        if is_pdf(row):
                            row.update(describe_pdf(pdf_slicer.slice_pdf(target, folder / "chunks", display_name=row["name"])))
                        if not existing:
                            manifest["files"].append(row)
                        manifest["updated_at"] = now()
                        write_json(manifest_path, manifest)
                self.server.finished_course = course_name
                self.server.received = True
                self.response(200, {"file": row, "duplicate": bool(existing),
                                    "files_count": len(manifest["files"])}, token=token)
            except (OSError, ValueError, UnicodeError, KeyError, TypeError) as error:
                self.response(400, {"error": str(error)}, token=token)

    try:
        listener = HTTPServer(("127.0.0.1", port), Handler)
    except OSError as error:
        if not port or (error.errno != errno.EADDRINUSE and getattr(error, "winerror", None) not in (10013, 10048)):
            raise
        listener = HTTPServer(("127.0.0.1", 0), Handler)
    with listener as server:
        server.received = False
        host = f"127.0.0.1:{server.server_port}"
        server.token = secrets.token_urlsafe(32)
        server.finished = False
        server.finished_course = course.strip() if isinstance(course, str) else ""
        server.timed_out = False
        query = f"?course={quote(server.finished_course)}" if server.finished_course else ""
        url = f"http://{host}/{query}#{server.token}"
        browser_opened = False
        if open_browser:
            try:
                browser_opened = bool(webbrowser.open(url))
            except Exception:
                browser_opened = False
        if return_summary:
            print(json.dumps({"event": "inbox_ready", "url": url, "browser_opened": browser_opened,
                              "inbox_root": str(root)}, ensure_ascii=False), file=sys.stderr, flush=True)
        else:
            print(json.dumps({"url": url, "host": "127.0.0.1", "port": server.server_port,
                              "browser_opened": browser_opened}, ensure_ascii=False), flush=True)
        timer = None
        if timeout_seconds and timeout_seconds > 0:
            def _expire():
                server.timed_out = True
                server.shutdown()
            timer = Timer(timeout_seconds, _expire)
            timer.daemon = True
            timer.start()
        try:
            server.serve_forever(poll_interval=.2)
        except KeyboardInterrupt:
            pass
        finally:
            if timer:
                timer.cancel()
        if not return_summary:
            return None
        summary = overview(root, server.finished_course or None)
        courses = summary.get("courses", [])
        total_files = sum(int(item.get("file_count") or len(item.get("files") or [])) for item in courses)
        status = "ready" if total_files > 0 else ("timeout" if server.timed_out else "empty")
        return {
            "status": status,
            "finished_by_user": bool(server.finished),
            "timed_out": bool(server.timed_out),
            "browser_opened": browser_opened,
            "url": url,
            "inbox_root": str(root),
            "course": server.finished_course or (courses[0]["course"] if courses else ""),
            "files_count": total_files,
            "courses": courses,
        }


def open_inbox(inbox_root, course="", *, open_browser=True, timeout_seconds=900, port=0):
    return serve(
        inbox_root,
        port,
        course=course,
        open_browser=open_browser,
        timeout_seconds=timeout_seconds,
        return_summary=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("render-ui").add_argument("--out", required=True, type=Path)
    commands.add_parser("scan").add_argument("--inbox-root", required=True, type=Path)
    intake = commands.add_parser("ingest")
    source = intake.add_mutually_exclusive_group(required=True)
    source.add_argument("--inbox-root", type=Path)
    source.add_argument("--from-zip", type=Path)
    intake.add_argument("--course", required=True)
    intake.add_argument("--workspace", required=True, type=Path)
    service = commands.add_parser("serve")
    service.add_argument("--inbox-root", required=True, type=Path)
    service.add_argument("--port", default=0, type=int)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        if args.command == "serve":
            serve(args.inbox_root, args.port)
            return
        if args.command == "ingest":
            result = ingest(args.course, args.workspace, args.inbox_root, args.from_zip)
        elif args.command == "scan":
            result = scan(args.inbox_root)
        else:
            result = render_ui(args.out)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError, BadZipFile, sqlite3.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
