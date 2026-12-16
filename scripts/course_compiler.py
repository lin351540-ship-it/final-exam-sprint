"""Compile course sources into offline books and distribution packages."""

from collections import defaultdict
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import tempfile
import sys
from uuid import uuid4
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile

import ai_memory
import android_release
import coverage_report
import evidence_scan
import exam_types_bridge
import learning_progress
import material_index
import media_extract
import render_books
import render_flashcards
import render_portal
import review_ui
from course_brief import AUDIO_SUFFIXES, SUFFIXES, artifact_paths, brief, guide_units, inputs, manifest_path, portal_path, read


COMMANDS = ("open", "open-inbox", "scan", "scan-status", "doctor", "brief", "exam-map", "build", "progress", "export", "inspect-types",
            "confirm-types", "pack-type-predict", "import-type-return", "check-coverage")
NO_EXAMS = "暂未导入历年真题，自动走纯章节版，不生成分值"
EXAM_PLACEHOLDER = re.compile(r"不存在.{0,6}真题|无(?:历年|往年)?真题|暂无.{0,8}真题|未(?:提供|导入|录入).{0,8}真题|^以下为模拟")
SIMULATED_EXAM = re.compile(r"模拟|练习卷|自测卷|模考|预测卷|仿真卷|AI.{0,5}(?:生成|编写)|\bmock\b|\bpractice\b", re.I)
MATRIX_NOTICE = "按真题原文匹配，命中次数用于安排复习，不代表分值。"


def doctor(workspace):
    root = workspace.root
    existing = next((path for path in (root, *root.parents) if path.exists()), root)
    try:
        with tempfile.TemporaryFile(dir=existing) as probe:
            probe.write("汉字".encode())
            probe.seek(0)
            utf8 = probe.read().decode() == "汉字"
        writable = True
    except OSError:
        writable, utf8 = False, "汉字".encode().decode() == "汉字"
    try:
        free = round(shutil.disk_usage(existing).free / 1024 ** 3, 2)
    except OSError:
        free = None
    version = ".".join(map(str, sys.version_info[:3]))
    supported = sys.version_info >= (3, 10)
    browser = any(
        Path(p).is_file() for p in (
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        )
    )
    native = "not_applicable"
    try:
        android_release.sdk_paths()
        android_release.java_tool("java")
        if not android_release.config_path().is_file():
            android_release.java_tool("keytool")
        android = {"status": "ready", "engine": "android-sdk", "message": "已自动探测本机 JDK 与 Android SDK，可自动签名生成 Android APK。"}
    except (android_release.AndroidBuildError, OSError) as error:
        if (Path(__file__).resolve().parents[1] / "android" / "base-shell.apk").is_file():
            android = {"status": "ready", "engine": "pure-python-v2",
                       "message": "已启用零 SDK 纯 Python APK 打包签名引擎（v1+v2 双重签名），无需 JDK / Android SDK 即可直出可装 APK。"}
        else:
            android = {"status": "not_ready", "message": str(error)}
    import auto_asr
    asr_status = "cached_offline" if auto_asr.is_ready_offline() else ("auto_bootstrap" if auto_asr.auto_enabled() else "disabled")
    asr = {
        "status": asr_status,
        "engine": "sensevoice-small-int8 (sherpa-onnx + PyAV)",
        "cache_dir": str(auto_asr.asr_home()),
        "message": {"cached_offline": "本地语音引擎与模型已缓存。",
                    "auto_bootstrap": "首次遇到录音将尝试联网安装语音引擎与模型，失败可补交字幕。",
                    "disabled": "自动下载已关闭且离线组件不全，可补交字幕。"}[asr_status],
    }
    summary = ("环境就绪，可以直接出书。" if writable and utf8 and supported
               else "请使用 Python 3.10 或更新版本，并选择可写的课程目录。")
    return {"python_version": version, "python_supported": supported, "stdlib_only": True,
            "utf8_ready": utf8, "workspace_writable": writable, "disk_free_gb": free, "android": android, "asr": asr,
            "optional_enhancements": {"browser_available": browser, "native_shell_available": native,
                                      "notice": "双栏工作台与指定浏览器均为可选项，缺失不影响离线书与问 AI。"},
            "summary_zh": summary + (" 可选双栏增强已就绪。" if native is True else " 可用普通浏览器打开离线书。")}


def exam_map(workspace, manifest=None):
    guide = read(workspace.guide_path)
    if manifest is None:
        manifest = read(manifest_path(workspace))
    archived = {value for row in manifest.get("sources", {}).values() for value in row.get("superseded", [])}
    exams = []
    with closing(sqlite3.connect(workspace.db if workspace.db.is_file() else ":memory:")) as db:
        if material_index.index_exists(db):
            material_index.ensure_doc_role(db)
            ids = {source for source, title, filename in db.execute(
                "SELECT source_id,title,filename FROM materials WHERE doc_role='past_exam'")
                if not SIMULATED_EXAM.search(title+" "+filename) and not EXAM_PLACEHOLDER.search(title+" "+filename)}
            ids -= archived | material_index.retired_sources(db)
            normalized = material_index.normalized
            exams = [(rowid, source, location, line.strip(), normalized(line))
                     for rowid, source, location, body in db.execute(
                         "SELECT chunk_id,source_id,location,body FROM material_chunks ORDER BY source_id,chunk_id")
                     if source in ids and not re.search(r"(?:本卷|以下|此卷).{0,8}(?:模拟|自测|AI生成)", body[:120])
                     for line in re.split(r"(?<=[。！？；])|\r?\n", body)
                     if line.strip() and not EXAM_PLACEHOLDER.search(line.strip())]
            scanned = {source for (source,) in db.execute("SELECT DISTINCT source_id FROM media_assets")
                       } if media_extract.table_exists(db, "media_assets") else set()
            ids.intersection_update({row[1] for row in exams} | scanned)
        else:
            ids = set()
        fts = media_extract.table_exists(db, "material_chunk_fts")
        chapters = []
        for unit in guide_units(guide):
            topic = re.sub(r"^第[一二三四五六七八九十百零\d]+[章节篇]\s*[：:、.]?\s*", "", unit["topic"])
            phrases = [material_index.normalized(value.strip()) for value in [
                topic, *render_books.items(unit.get("keywords"))] if isinstance(value, str) and value.strip()]
            terms = {term for phrase in phrases for term in material_index.terms(phrase)}
            candidates = set()
            if fts and terms:
                query = " OR ".join(map(material_index.encoded, sorted(terms)[:64]))
                candidates = {rowid for (rowid,) in db.execute(
                    "SELECT rowid FROM material_chunk_fts WHERE tokens MATCH ?", (query,))}
            evidence, matching_books = {}, set()
            for rowid, source, location, line, folded in sorted(exams, key=lambda row: row[0] not in candidates):
                if any(phrase in folded for phrase in phrases):
                    hit = {"anchor": f"[{source}#{location}]", "snippet": line}
                    if folded not in evidence or (hit["anchor"], line) < (evidence[folded]["anchor"], evidence[folded]["snippet"]):
                        evidence[folded] = hit
                    matching_books.add(source)
            # Evidence output is independent of whether the optional FTS index is present.
            hits = sorted(evidence.values(), key=lambda row: (row["anchor"], row["snippet"]))
            frequency = len(matching_books)
            tier = ("core" if frequency >= 2 else "important" if frequency else "never") if ids else None
            chapters.append({"unit_id": unit["id"], "topic": unit["topic"], "hit_count": len(hits),
                             "suggested_tier": tier, "evidence": hits})
    return {"past_exam_count": len(ids), "has_past_exams": bool(ids), "chapters": chapters,
            "notice": MATRIX_NOTICE if ids else NO_EXAMS}


def role_for(path):
    name = path.stem.casefold()
    if not SIMULATED_EXAM.search(name) and not EXAM_PLACEHOLDER.search(name) and any(
            word in name for word in ("真题", "往年", "历年", "past exam", "past-exam", "past_exam")):
        return "past_exam"
    if "大纲" in name or "syllabus" in name:
        return "syllabus"
    return {".pptx": "slides", ".docx": "textbook"}.get(path.suffix.lower(), "notes")


def source_files(workspace, folder, manifest, save, directory_required, tools, metrics):
    files = inputs(folder)
    if not files and not directory_required:
        files = [path for path in sorted(workspace.root.glob("*"))
                 if path.is_file() and not path.is_symlink() and path.suffix.lower() in SUFFIXES]
        folder = workspace.root

    related = [p for parent in {path.parent for path in files} for p in parent.iterdir()
               if p.is_file() and not p.is_symlink()]
    pairs = evidence_scan.transcript_candidates(related)
    transcript_files = {p for choices in pairs.values() for p in choices}
    managed = {".pdf", *AUDIO_SUFFIXES}
    # Classroom evidence is processed first. The pairing is based on original filenames.
    files.sort(key=lambda item: (item.suffix.lower() not in AUDIO_SUFFIXES and not evidence_scan.explicit_transcript(item),
                                item.as_posix().casefold()))
    warnings = []
    for path in files:
        if path in transcript_files:
            continue
        if path.name in {exam_types_bridge.INPUT, exam_types_bridge.SUMMARY, exam_types_bridge.RETURN, exam_types_bridge.CONFIRMED}:
            continue
        if folder == workspace.root and path.parent == workspace.root and path.name == ai_memory.custom_path().name:
            continue
        key = path.relative_to(folder).as_posix()
        with path.open("rb") as handle:
            # hashlib.file_digest is available starting with Python 3.11.
            digest = sha256()
            for block in iter(lambda: handle.read(256 * 1024), b""):
                digest.update(block)
        digest = digest.hexdigest()
        source = manifest["sources"].get(key, {})
        explicit = evidence_scan.explicit_transcript(path)
        if path.suffix.lower() in managed or explicit:
            superseded = [*source.get("superseded", []), source.get("source_id")]
            scan_key = "directory/" + key.casefold()
            result = evidence_scan.scan(workspace, path, scan_key, role_for(path), tools,
                                        digest=digest, title=key, transcripts=(path,) if explicit else pairs.get(path, ()),
                                        superseded=superseded)
            result["superseded"] = list(dict.fromkeys(sid for sid in superseded if sid and sid != result["source_id"]))
            manifest["sources"][key] = result
            metrics.append(result)
            if result.get("warning"):
                warnings.append(result["warning"])
            save(manifest_path(workspace), manifest)
            continue
        if source.get("sha256") != digest or source.get("status") == "error":
            role = role_for(path)
            prefix = "E" if role == "past_exam" else "M"
            source_id = prefix + sha256(f"{key}:{digest}".encode()).hexdigest()[:15]
            entry = {"sha256": digest, "role": role, "status": "ready",
                     "superseded": list(dict.fromkeys([*source.get("superseded", []), *(
                         [source["source_id"]] if source.get("source_id") else [])]))}
            try:
                if path.suffix.lower() in (".md", ".txt"):
                    if not path.read_text(encoding="utf-8-sig").strip():
                        raise ValueError("文件没有可用文字")
                    result = material_index.ingest(workspace.db, path, title=path.stem, doc_role=role,
                                                   source_id=source_id)
                else:
                    result = media_extract.ingest(workspace, path, doc_role=role, source_id=source_id)
                entry.update(source_id=result["source_id"])
                entry["superseded"] = [item for item in entry["superseded"] if item != result["source_id"]]
                if not result.get("chunks_added") and not result.get("asset_ids") and not result.get("duplicate"):
                    entry.update(status="error", warning=f"《{key}》没有可用的文字或图片。")
            except (OSError, ValueError, UnicodeError, sqlite3.Error):
                entry.update(status="error", warning=f"《{key}》无法读取，请检查格式或 UTF-8 编码。")
            if entry["status"] == "error" and source.get("source_id"):
                entry["source_id"] = source["source_id"]
            manifest["sources"][key] = source = entry
            save(manifest_path(workspace), manifest)
        if source.get("warning"):
            warnings.append(source["warning"])
    return warnings


HEADING = re.compile(r"^(?:#{1,6}\s+(.+)|((?:第[一二三四五六七八九十百零\d]+[章节篇].*)))$")


def draft_guide(workspace, manifest):
    if not workspace.db.is_file():
        return None
    with closing(sqlite3.connect(workspace.db)) as db:
        if not material_index.index_exists(db):
            return None
        material_index.ensure_doc_role(db)
        inactive = {value for row in manifest["sources"].values() for value in row.get("superseded", [])}
        inactive.update(material_index.retired_sources(db))
        marks = {}
        if media_extract.table_exists(db, "scan_active"):
            marks = {sid: {f"p{item['page']}": item["title"] for item in json.loads(raw).get("bookmarks", []) if item["level"] == 1}
                     for sid, raw in db.execute("SELECT source_id,details FROM scan_active WHERE kind='pdf'")}
        docs = defaultdict(list)
        for sid, title, role, location, body in db.execute("""
                SELECT m.source_id,m.title,m.doc_role,c.location,c.body
                FROM materials m LEFT JOIN material_chunks c USING(source_id)
                ORDER BY m.rowid,c.chunk_id"""):
            if sid not in inactive:
                docs[sid, title, role].append((location, body))
        assets = media_extract.assets_in(db)
    substantive = {sid for (sid, _, _), rows in docs.items() if any(body for _, body in rows)}
    substantive.update(row["source_id"] for row in assets if row["source_id"] not in inactive)
    if not substantive:
        return None
    groups = []
    course_docs = [key for key in docs if key[2] != "past_exam" and key[0] in substantive]
    for sid, title, role in course_docs or [key for key in docs if key[0] in substantive]:
        current = []
        label = title
        for location, body in docs[sid, title, role]:
            line = (body or "").split("\n", 1)[0].strip()
            heading = HEADING.fullmatch(line)
            name = marks.get(sid, {}).get(location) or ((heading.group(1) or heading.group(2)) if heading else None)
            if not name and role == "textbook" and (location or "").startswith("s") and line:
                name = line[:96]
            if name:
                if current:
                    groups.append((label, current))
                label, current = name, []
            if location:
                current.append(f"[{sid}#{location}]")
        current.extend(f'[{sid}#{row["location"]}]' for row in assets if row["source_id"] == sid)
        groups.append((label, list(dict.fromkeys(current))))
    units = []
    for topic, anchors in groups:
        number = len(units) + 1
        part = topic if all(row["part"] != topic for row in units) else f"{topic}（第 {number} 节）"
        units.append({"id": f"U{number:02}", "topic": topic, "part": part, "source": " ".join(anchors) or topic})
    if not units:
        return None
    # The learning route accepts seven sections. Keep every unit and its anchors.
    if len(units) > 7:
        for i, row in enumerate(units):
            row["topic"] = row["part"]
            row["part"] = f"第 {1 + 7 * i // len(units)} 组"
    route = list(dict.fromkeys(row["part"] for row in units))
    course = workspace.root.name
    return {"course": course, "outline_confirmed": True, "auto_generated": True,
            "outline_scope": "按课程原件的标题和章节整理，考试范围以老师说明为准。",
            "focus": "按章复习课程原件", "exam_focus": "题型以真实资料为准", "sources": "已导入课程原件",
            "route": route,
            "topics": [{"part": part, "coverage": "、".join(row["topic"] for row in units if row["part"] == part),
                        "exam": "待核对", "mastery": "heard", "priority": "normal"} for part in route], "outline": units}


def merge_rows(old, new, keys):
    def identity(row):
        return next((row[key] for key in keys if row.get(key)), None)

    merged = list(old)
    positions = {identity(row): i for i, row in enumerate(merged) if identity(row)}
    for row in new:
        key = identity(row)
        if key in positions:
            index = positions[key]
            merged[index] = {**merged[index], **row}
        else:
            if key:
                positions[key] = len(merged)
            merged.append(row)
    return merged


def merge_content(base, incoming):
    result = {**base, **incoming}
    for field, keys in (("chapters", ("unit_id", "id", "title")), ("concept_groups", ("title",)),
                        ("conflicts", ("topic",)), ("cross_links", ("title",))):
        if field in base or field in incoming:
            previous, current = base.get(field, []), incoming.get(field, [])
            if field == "chapters":
                # A first build adds outline IDs even to title-only manuscripts.
                # Match a later partial update only when its fallback is unambiguous.
                aliases = {}
                unique = []
                for chapter in previous:
                    unit = chapter.get("unit_id")
                    if unit and aliases.get(("unit_id", unit)) == chapter:
                        continue
                    unique.append(chapter)
                    for field_name in keys:
                        if chapter.get(field_name):
                            alias = (field_name, chapter[field_name])
                            aliases[alias] = None if alias in aliases else chapter
                previous = unique

                def restore_unit(chapter):
                    if chapter.get("unit_id"):
                        return chapter
                    field_name = "id" if chapter.get("id") else "title"
                    match = aliases.get((field_name, chapter.get(field_name)))
                    if match and match.get("unit_id"):
                        return {**chapter, "unit_id": match["unit_id"]}
                    return chapter

                current = [restore_unit(chapter) for chapter in current]
                previous_ids = {str(row.get("unit_id") or row.get("id")) for row in previous}
                replaced = set()
                for row in current:
                    key = str(row.get("unit_id") or row.get("id") or "")
                    outline_id = render_portal.outline_unit_id(row, key, previous_ids)
                    if outline_id != key:
                        replaced.add(outline_id)
                previous = [row for row in previous if str(row.get("unit_id") or row.get("id")) not in replaced]
            result[field] = merge_rows(previous, current, keys)
    for field in ("quick_list", "cross_summary"):
        if field in base and field in incoming:
            result[field] = [*base[field], *(item for item in incoming[field] if item not in base[field])]
    return result


def build(workspace, args, write, write_json):
    path = manifest_path(workspace)
    if getattr(args, "from_inbox", None):
        from inbox_paths import checked
        checked(args.workspace)
        for target in (path, path.with_suffix(".json.lock"), workspace.guide_path,
                       workspace.db, *(workspace.db.with_name(workspace.db.name + suffix)
                                       for suffix in ("-journal", "-wal", "-shm")),
                       workspace.root / review_ui.SNAPSHOT, workspace.root / "student-notes.json"):
            checked(target)
        for folder in (args.from_dir or workspace.root / "原件", workspace.root / "导读",
                       workspace.root / media_extract.IMAGE_DIR):
            checked(folder)
            for parent, dirs, files in os.walk(folder):
                for name in [*dirs, *files]:
                    checked(Path(parent) / name)
    workspace.root.mkdir(parents=True, exist_ok=True)
    with ai_memory.config_lock(path):
        if getattr(args, "reference_html", None):
            if args.from_dir or args.from_inbox or args.content or args.legacy_split or args.days is not None or args.variants:
                raise ValueError("参考总册重建请单独使用 --reference-html。")
            return build_reference(workspace, args, write, write_json, path)
        with media_extract.picture_cache(workspace.root):
            result = build_locked(workspace, args, write, write_json, path)
        result["scan_digest"] = str((workspace.root / "scan-digest.json").resolve())
        return result


def embed_theme_library(payload):
    """Carry the rest of the packaged gallery without changing the selected artwork."""
    from base64 import b64encode
    from asset_packer import ASSETS, image_files, studio_image_format

    bundle = payload.get("themeBundle") or {}
    selected = {bundle.get("coverDataUri")}
    selected.update(row["dataUri"] for row in bundle.get("quoteBackdrops", []))
    gallery = {}
    for path in image_files(ASSETS / "themes", suffixes={".webp"}):
        raw = path.read_bytes()
        if studio_image_format(raw) != "webp":
            raise ValueError(f"无效的离线主题图片 {path.name}")
        uri = "data:image/webp;base64," + b64encode(raw).decode("ascii")
        if uri not in selected:
            gallery[path.relative_to(ASSETS / "themes").as_posix()] = uri
    payload["offlineThemeArt"] = gallery


def compile_portal(workspace, data, cards, state, mapped):
    payload = render_portal.portal_data(workspace, data, cards, state, mapped)
    embed_theme_library(payload)
    markup = render_portal.render(workspace, data, cards, state, mapped, payload=payload)
    return payload, markup


def build_reference(workspace, args, write, write_json, path):
    from reference_html import read_reference, render_reference, safe_stem

    payload, verification = read_reference(args.reference_html)
    warnings = []
    if verification["missing_illustrations"]:
        warnings.append("参考总册有缺图小节，请查看 missing_illustrations。")
        if args.strict_quality:
            return {"needs_input": False, "quality_rejected": True, "files": [],
                    "reference": verification, "quality_report": {"passed": False}, "warnings": warnings}
    manifest = read(path)
    identity = manifest.get("course_identity")
    if ((identity and (identity != payload["id"] or manifest.get("content_mode") != "reference_html"))
            or manifest.get("course", payload["course"]) != payload["course"]
            or read(workspace.guide_path).get("course", payload["course"]) != payload["course"]):
        raise ValueError("请为参考总册使用独立课程目录，或沿用本课上次的重建目录。")
    portal = workspace.root / "导读" / (safe_stem(payload["course"]) + ".html")
    if portal.resolve() == args.reference_html.resolve():
        raise ValueError("请将输入附件与输出目录分开。")
    payload.pop("themeBundle", None)  # render_reference regenerates the selection locally.
    embed_theme_library(payload)
    markup = render_reference(payload)
    import quality_gate
    theme_report = quality_gate.inspect({}, payload, payload.get("coverage_report") or {}, markup,
                                        strict=args.strict_quality, golden=True)
    if not theme_report["passed"]:
        return {"needs_input": False, "quality_rejected": True, "files": [], "reference": verification,
                "quality_report": theme_report, "warnings": warnings}
    android = {"status": "skipped" if args.html_only else "pending"}
    manifest.update(course=payload["course"], course_identity=payload["id"], content_mode="reference_html", golden_template="6.8.0",
                    reference_source_sha256=verification["source_sha256"],
                    build_status="pending", android=android, artifacts={}, artifact_states={})
    version = manifest.get("android_version_code", 0)
    if not args.html_only:
        version += 1
        manifest["android_version_code"] = version
    write_json(path, manifest)
    if not portal.is_file() or portal.read_bytes() != markup.encode("utf-8"):
        write(portal, markup)
    files = [str(portal)]
    artifacts = {"portal": str(portal)}
    if not args.html_only:
        try:
            android = android_release.release(portal, payload, version, manifest.get("android_certificate_sha256"))
            manifest["android_certificate_sha256"] = android["certificate_sha256"]
            artifacts["android_apk"] = android["path"]
            files.append(android["path"])
        except (android_release.AndroidBuildError, OSError, BadZipFile) as error:
            message = str(error) if isinstance(error, android_release.AndroidBuildError) else "APK 文件读写失败。"
            android = {"status": "failed", "message": message}
            warnings.append("本次生成了 HTML，APK 生成失败：" + message)
    now = learning_progress.utc_now()
    chapters = {row["id"]: {"status": "ready", "title": chapter["title"], "anchor": row["id"]}
                for row, chapter in zip(verification["chapters"], payload["chapters"])}
    manifest.update(artifacts=artifacts, android=android, generated_at=now, chapters=chapters,
                    primary_entry=str(portal), build_status="partial" if android["status"] == "failed" else "ready",
                    artifact_states={file: {"status": "ready", "generated_at": now} for file in files})
    write_json(path, manifest)
    return {"needs_input": False, "files": files, "portal_html": str(portal), "primary_entry": str(portal),
            "artifacts": artifacts, "android": android, "reference": verification, "manifest": str(path),
            "quality_report": {"passed": not verification["missing_illustrations"], "theme_passed": True,
                               "errors": theme_report["errors"], "warnings": []},
            "chapters": chapters, "warnings": warnings}


def portal_cards(workspace, data, provided):
    def normalize(rows, chapter=""):
        cards = []
        for row in rows or []:
            if not isinstance(row, dict):
                continue
            question = row.get("q") or row.get("question") or row.get("front") or row.get("title")
            answer = row.get("a") or row.get("answer") or row.get("back") or row.get("fullAnswer")
            if question and answer:
                cards.append({**row, "title": question, "q": question, "fullAnswer": answer,
                              "page": row.get("page") or row.get("source", ""),
                              "unit_id": row.get("unit_id") or row.get("chapter_id") or row.get("chapter") or chapter})
        return cards

    explicit = data.get("flashcards") or data.get("cards") or []
    if isinstance(explicit, dict):
        explicit = explicit.get("cards", [])
    authored = normalize(explicit)
    for chapter, anchor in review_ui.chapter_ids(data):
        authored.extend(normalize(chapter.get("flashcards") or chapter.get("cards"), chapter.get("unit_id") or anchor))
    if authored:
        return {"cards": authored}

    cards = render_flashcards.automatic(workspace)
    if provided:
        ready = {row.get("unit_id") for row, _ in review_ui.chapter_ids(data)}
        cards["cards"] = [card for card in cards["cards"] if card.get("unit_id") in ready or not card.get("unit_id")]
        for row, anchor in review_ui.chapter_ids(data):
            main = row.get("must_memorize") or row.get("one_sentence")
            if not main:
                main = [section.get("body") for section in row.get("full_sections", []) if section.get("body")]
            if main and not row.get("quizzes"):
                title = row.get("title") or "本章"
                question = f"「{title}」应掌握哪些要点？"
                cards["cards"].append({"title": question, "q": question, "fullAnswer": main, "cat": "short",
                                       "priority": bool(row.get("priority")), "page": row.get("source", ""),
                                       "unit_id": row.get("unit_id") or anchor})
    return cards


def resolve_art(workspace, data, *, warm=False):
    figures = [(row, "") for row in render_portal.items(data.get("study_illustrations")) if isinstance(row, dict)]
    for chapter, anchor in review_ui.chapter_ids(data):
        figures.extend((row, anchor) for row in render_portal.items(chapter.get("study_illustrations"))
                       if isinstance(row, dict))
    if warm:
        media_extract.prepare_pictures(workspace, figures)
    sections, images = render_portal.resolve_study_art(workspace, data)
    for row, fallback in figures:
        name = row.get("file")
        if not isinstance(name, str) or not name.lower().endswith(".svg") or row.get("data_uri"):
            continue
        chapter = row.get("chapter_id") or fallback
        matches = [key for key, section in sections.items()
                   if (not chapter or chapter in (key[0], section["chapter_id"]))
                   and row.get("section_id") in section["aliases"]]
        if len(matches) == 1:
            uri = media_extract.offline_svg(workspace.root, name)
            if uri:
                images.setdefault(matches[0], []).append({
                    "src": uri, "role": "study_illustration", "source": "离线 SVG 助记示意图",
                    **render_portal.fields(row, "title", "caption", "memory_hook")})
    return sections, images


def quality_check(workspace, *, strict=False):
    """Audit the current authored snapshot and the most recent page if present."""
    import quality_gate

    manifest = read(manifest_path(workspace))
    golden = bool(manifest.get("golden_template"))
    if manifest.get("content_mode") == "reference_html":
        # Reference rebuilds have neither an authored snapshot nor a local question database.
        from reference_html import read_reference

        target = (manifest.get("artifacts") or {}).get("portal")
        portal = Path(target).resolve() if target else None
        if not portal or not portal.is_relative_to(workspace.root.resolve()) or not portal.is_file():
            raise ValueError("参考总册尚未完成生成。")
        payload, verification = read_reference(portal)
        coverage = payload.get("coverage_report") or {}
        report = quality_gate.inspect({}, payload, coverage, portal.read_text(encoding="utf-8-sig"),
                                      strict=strict, golden=golden)
        if verification["missing_illustrations"]:
            report["passed"] = False
            report["errors"].append({"code": "illustration-coverage", "location": "参考总册",
                                     "message": "参考总册有缺图小节。"})
        return {**coverage, "quality_report": report}

    data = read(workspace.root / review_ui.SNAPSHOT)
    art = resolve_art(workspace, data)
    coverage, appendix = coverage_report.audit(workspace, data, art_plan=art)
    portal = portal_path(workspace)
    if not workspace.db.is_file():
        return {**coverage, "quality_report": quality_gate.inspect(data, {}, coverage, strict=strict)}
    state = {**workspace.status(), "course_identity": manifest.get("course_identity"), "resolved_study_art": art, "coverage_report": coverage, "coverage_appendix": appendix,
             "exam_types_status": exam_types_bridge.inspect(workspace, data)}
    cards = portal_cards(workspace, data, manifest.get("content_mode") == "provided")
    payload = render_portal.portal_data(workspace, data, cards, state, exam_map(workspace, manifest))
    page = portal.read_text(encoding="utf8") if portal.is_file() else ""
    return {**coverage, "quality_report": quality_gate.inspect(data, payload, coverage, page,
                                                               strict=strict, golden=golden)}


def scan_sources(workspace, args, save, manifest=None):
    path = manifest_path(workspace)
    manifest = read(path) if manifest is None else manifest
    manifest.setdefault("version", 1)
    manifest.setdefault("sources", {})
    workspace.root.mkdir(parents=True, exist_ok=True)
    scan_path = workspace.root / "scan-run.json"
    if getattr(args, "from_inbox", None):
        from inbox_paths import checked
        checked(scan_path)
        checked(workspace.root / "scan-digest.json")
    tools = evidence_scan.config(args)
    metrics = []
    folder = (args.from_dir or workspace.root / "原件").resolve()
    warnings = source_files(workspace, folder, manifest, save, args.from_dir is not None, tools, metrics)
    inbox = []
    if getattr(args, "from_inbox", None):
        from drop_adapter import ingest_from
        guide = read(workspace.guide_path)
        inbox = ingest_from(args.from_inbox, guide.get("course") or workspace.root.name, workspace.root, scan_tools=tools)
        warnings.extend(warning for report in inbox for warning in report["warnings"])
        metrics.extend(item for report in inbox for item in report.get("scan_sources", []))
    points = evidence_scan.point_candidates(workspace)
    matches = {}
    for point in points:
        query = point["query"]
        if query not in matches:
            matches[query] = evidence_scan.search(workspace, query, limit=3, materials_only=True) if query else {}
        point["evidence"] = matches[query]
    digest = workspace.root / "scan-digest.json"
    summary = evidence_scan.scan_digest(workspace, manifest)
    media_extract.atomic_bytes(digest, json.dumps(summary, ensure_ascii=False, separators=(",", ":")).encode())
    scan_run = {"sources": metrics, "teacher_points": points, "warnings": list(dict.fromkeys(warnings)),
                "scan_digest": str(digest.resolve())}
    save(scan_path, scan_run)
    manifest["scan_report"] = scan_path.name
    save(path, manifest)
    return warnings, inbox


def scan_only(workspace, args, save):
    path = manifest_path(workspace)
    with ai_memory.config_lock(path):
        warnings, inbox = scan_sources(workspace, args, save)
        report = read(workspace.root / "scan-run.json")
    return {**report, "warnings": list(dict.fromkeys(warnings)), **({"inbox": inbox} if inbox else {})}


def build_locked(workspace, args, write, write_json, path):
    legacy_split = getattr(args, "legacy_split", False)
    selected = render_books.selected_variants(args.variants)
    if args.days is not None and args.days < 0:
        raise ValueError("剩余天数须为非负整数")
    if args.content and not args.content.is_file():
        raise ValueError("没有找到指定的书稿 JSON")
    incoming = read(args.content) if args.content else None
    if incoming is not None:
        for field in ("chapters", "concept_groups", "conflicts", "cross_links"):
            if field in incoming and (not isinstance(incoming[field], list) or
                                     not all(isinstance(row, dict) for row in incoming[field])):
                raise ValueError(f"书稿里的 {field} 须为对象列表")
    manifest = read(path)
    guide = read(workspace.guide_path)
    snapshot = workspace.root / review_ui.SNAPSHOT
    previous = read(snapshot)
    names = {str(item["course"]).strip() for item in (guide, previous, incoming or {}, manifest)
             if item.get("course")}
    if (len(names) > 1 or manifest.get("content_mode") == "reference_html"
            or (args.from_inbox and not guide.get("course") and names and workspace.root.name not in names)):
        raise ValueError("课程名称或来源不一致，请为不同课程使用独立目录。")
    warnings, inbox = scan_sources(workspace, args, write_json, manifest)
    if guide.get("outline_confirmed") is not True:
        generated = draft_guide(workspace, manifest)
        if generated and names:
            generated["course"] = next(iter(names))
        if not generated and incoming and incoming.get("chapters"):
            chapters = incoming["chapters"]
            guide = {"course": incoming.get("course") or workspace.root.name, "outline_confirmed": True,
                     "auto_generated": True, "focus": "按已提供书稿复习", "sources": "已提供书稿",
                     "exam_focus": "以老师课堂口径为准", "route": ["复习章节"],
                     "topics": [{"part": "复习章节", "coverage": "已提供书稿", "exam": "待核对",
                                 "mastery": "heard", "priority": "normal"}],
                     "outline_scope": "按已提供的章节书稿整理。",
                     "outline": [{"id": str(row.get("unit_id") or row.get("id") or f"U{i:02}"),
                                  "topic": row.get("title") or f"第 {i} 章", "part": "复习章节", "source": "已提供书稿"}
                                 for i, row in enumerate(chapters, 1)]}
            generated = guide
        if not generated:
            return {"needs_input": True, "message": "请放入课程原件，或先确认一份大纲。",
                    "warnings": warnings, **({"inbox": inbox} if inbox else {})}
        if guide.get("outline") and not incoming:
            generated = {**guide, "outline_confirmed": True, "auto_generated": True}
        guide = generated
        workspace.save_guide(guide, legacy_artifacts=legacy_split)
    if args.days is not None:
        # Set the counter first. The compiler publishes every selected page together below.
        with closing(sqlite3.connect(workspace.db)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS course_meta (key TEXT PRIMARY KEY, value TEXT)")
            learning_progress.save_countdown(db, args.days)
    state = workspace.status()
    mapped = exam_map(workspace, manifest)
    state["past_exam_count"] = mapped["past_exam_count"]
    explicit = manifest.get("content_mode") == "provided" or bool(previous and "content_mode" not in manifest)
    if incoming is not None or explicit:
        keep_automatic = incoming is not None and "chapters" not in incoming
        base = previous if explicit else render_books.automatic(workspace) if keep_automatic else {}
        data = merge_content(base, incoming or {})
        data.setdefault("course", guide["course"])
        manifest["content_mode"] = "provided"
    else:
        data = render_books.automatic(workspace)
        manifest["content_mode"] = "automatic"
    exam_types = exam_types_bridge.inspect(workspace, data)
    if exam_types["status"] != "resolved" and getattr(args,"require_types",False):
        return {"needs_input":True,"exam_types_status":exam_types,"files":[],
                "message":exam_types["message"],"warnings":warnings}
    by_unit = {row["unit_id"]: row for row in mapped["chapters"]}
    units = guide_units(guide)
    unit_ids = {row["topic"]: row["id"] for row in units}
    chapters = {}
    seen_outline_ids = set()
    for row, anchor in review_ui.chapter_ids(data):
        key = row.get("unit_id") or unit_ids.get(row.get("title")) or row.get("id") or anchor
        outline_id = render_portal.outline_unit_id(row, str(key), by_unit)
        seen_outline_ids.add(outline_id)
        if outline_id in by_unit:
            row.setdefault("unit_id", key)
            if by_unit[outline_id]["evidence"]:
                row.setdefault("priority", True)
        chapters[key] = {"status": "ready", "title": row.get("title") or key, "anchor": anchor,
                         "sha256": sha256(learning_progress.encode(row).encode()).hexdigest()}
    chapters = {**{row["id"]: {"status": "pending", "title": row["topic"]} for row in units if row["id"] not in seen_outline_ids}, **chapters}
    if not mapped["has_past_exams"]:
        data.pop("exam_stats", None)
    elif not data.get("exam_stats") or data["exam_stats"].get("derived_from_index"):
        chapter_ids = {row.get("unit_id"): anchor for row, anchor in review_ui.chapter_ids(data)}
        data["exam_stats"] = {"paper_count": mapped["past_exam_count"], "derived_from_index": True,
                             "summary_headline": MATRIX_NOTICE, "chapter_matrix": [
            {"chapter": chapter_ids.get(row["unit_id"], row["unit_id"]), "title": row["topic"],
             "tier": row["suggested_tier"], "typical_points": [hit["snippet"] for hit in row["evidence"][:3]]}
            for row in mapped["chapters"]]}
    if mapped["has_past_exams"] and not data.get("exam_stats", {}).get("chapter_matrix"):
        warnings.append("已有真题，但未能与当前章节匹配，请核对章节标题。")
    manifest.update(chapters=chapters, artifacts=artifact_paths(workspace, legacy_split=legacy_split),
                    legacy_split=legacy_split, build_status="pending")
    def write_if_changed(target, markup):
        if not target.is_file() or target.read_bytes() != markup.encode("utf-8"):
            write(target, markup)

    cards = portal_cards(workspace, data, manifest["content_mode"] == "provided")
    art_plan = resolve_art(workspace, data, warm=True)
    coverage, appendix = coverage_report.audit(workspace, data, manifest, art_plan)
    course_identity = manifest.get("course_identity")
    if not isinstance(course_identity, str) or not re.fullmatch(r"[a-f0-9]{24}", course_identity):
        course_identity = (sha256(str(workspace.root).encode()).hexdigest()[:24]
                           if portal_path(workspace).is_file() else uuid4().hex[:24])
    manifest["course_identity"] = course_identity
    manifest["course"] = data["course"]
    state.update(course_identity=course_identity, exam_types_status=exam_types, coverage_report=coverage, coverage_appendix=appendix,
                 resolved_study_art=art_plan)
    payload, markup = compile_portal(workspace, data, cards, state, mapped)
    import quality_gate
    strict = getattr(args, "strict_quality", False)
    report = quality_gate.inspect(data, payload, coverage, markup, strict=strict, golden=True)
    blocking = {"internal-code", "local-path", "forbidden-copy", "cross-course-leak"}
    if (not report["stats"]["theme_passed"] or (strict and not report["passed"])
            or any(issue["code"] in blocking for issue in report["errors"])):
        return {"needs_input": False, "files": [], "quality_rejected": True,
                "quality_report": report, "coverage_report": coverage,
                "exam_types_status": exam_types, "warnings": warnings}
    write_json(snapshot, data)
    # Invalidate the previous Android result before changing the HTML or signing a new package.
    android = {"status": "skipped"} if getattr(args, "html_only", False) else {"status": "pending"}
    code = manifest.get("android_version_code", 0)
    if android["status"] == "pending":
        code += 1
        manifest["android_version_code"] = code
    manifest["android"] = android
    manifest["golden_template"] = "6.8.0"
    write_json(path, manifest)

    portal = portal_path(workspace)
    markup = clean_portal(markup, export_roots(workspace))
    output_files = [str(portal)]
    if legacy_split:
        output_files.extend(render_books.output_books(workspace, write_if_changed, data, selected, state))
        flash = workspace.root / "导读" / render_flashcards.FILENAME
        write_if_changed(flash, render_flashcards.render(workspace.root, cards))
        output_files.append(str(flash))
        output_files.extend(workspace.studio()["files"])
    write_if_changed(portal, markup)
    artifacts = artifact_paths(workspace, legacy_split=legacy_split)
    if android["status"] == "pending":
        try:
            android = android_release.release(portal, payload, code, manifest.get("android_certificate_sha256"))
            manifest["android_certificate_sha256"] = android["certificate_sha256"]
            artifacts["android_apk"] = android["path"]
            output_files.insert(1, android["path"])
        except (android_release.AndroidBuildError, OSError, BadZipFile) as error:
            message = str(error) if isinstance(error, android_release.AndroidBuildError) else "APK 文件读写失败，请检查权限与剩余空间。"
            android = {"status": "failed", "message": message}
            warnings.append("已生成 HTML。Android APK 本次生成失败：" + message)
    published = set(output_files)
    artifacts["books"] = {key: value for key, value in artifacts["books"].items() if value in published}
    generated_at = learning_progress.utc_now()
    artifact_states = {location: {"status": "ready", "generated_at": generated_at}
                       for location in output_files}
    manifest.update(artifacts=artifacts, primary_entry=str(portal), artifact_states=artifact_states,
                    generated_at=generated_at, android=android,
                    build_status="partial" if android["status"]=="failed" else "ready")
    write_json(path, manifest)
    return {"needs_input": False, "portal_html": str(portal), "primary_entry": str(portal),
            "files": output_files, "artifacts": artifacts, "android": android,
            "manifest": str(path), "chapters": chapters, "exam_types_status": exam_types, "coverage_report": coverage, "quality_report": report, "warnings": list(dict.fromkeys(warnings)),
            **({"inbox": inbox} if inbox else {})}


def update_progress(workspace, args):
    if args.days is not None and args.days < 0:
        raise ValueError("剩余天数须为非负整数")
    legacy_artifacts = read(manifest_path(workspace)).get("legacy_split", True)
    if args.track:
        workspace.set_track(args.track, legacy_artifacts=legacy_artifacts)
    if args.days is not None or args.clear_days:
        workspace.set_countdown(args.days, legacy_artifacts=legacy_artifacts)
    saved = None
    if args.save_memory:
        content = args.save_memory.read_text(encoding="utf-8-sig")
        if args.save_memory.suffix.lower() == ".json":
            value = json.loads(content)
            content = value.get("content") if isinstance(value, dict) else value
        saved = ai_memory.save_memory(workspace, provider=args.provider or "本地笔记", content=content,
                                      source_mode="clipboard")
    result = brief(workspace)
    if saved is not None:
        result["saved_memory"] = saved
    if args.list_memories:
        result["local_memories"] = ai_memory.list_memories(workspace)
    return result


QUICK_START = """# 3步上手

1. 把课件、讲义和往年真题放到课程文件夹的「原件」里。
2. 运行 Python 3.10 或更新版本： python scripts/workflow.py 课程文件夹 build
3. 在「导读」打开课程的期末复习总册。先划出不懂的一段文字，再点「问 AI 这段」。
"""
PRIVATE_PATH = re.compile(
    r'''(?i)(?:file:(?:/{2,3})?(?:[A-Z](?::|%3a)/|/)|(?<![\w])[A-Z]:(?:\\+|/)|/(?:Users|home|mnt)/)[^\s<>"'，。；）\\]*(?:\\+[^\s<>"'，。；）\\]*)*''')


def clean_text(text, roots):
    for root in sorted({root for root in roots if len(root) > 3}, key=len, reverse=True):
        text = text.replace(root, "课程目录")
    return PRIVATE_PATH.sub("本地路径", text)


def clean_portal(markup, roots):
    """Redact private paths before re-encoding JSON, leaving the portal code intact."""
    pattern = re.compile(r'(<script type="application/json" id="qimo-(?:course|embedded-state)">)(.*?)(</script>)', re.S)

    def redact(value):
        if isinstance(value, str):
            return clean_text(value, roots)
        if isinstance(value, list):
            return [redact(item) for item in value]
        if isinstance(value, dict):
            return {key: redact(item) for key, item in value.items()}
        return value

    return pattern.sub(lambda match: match[1] + render_portal.json_script(redact(json.loads(match[2]))) + match[3], markup)


def export_roots(workspace):
    skill = Path(__file__).resolve().parent.parent
    return [value for folder in (workspace.root, skill, Path.home()) for value in (str(folder), folder.as_posix())]


def export(workspace, args, write):
    target = args.out.resolve()
    if target == workspace.root or target in workspace.root.parents:
        raise ValueError("请指定独立的导出目录或 ZIP 文件")
    skill = Path(__file__).resolve().parent.parent
    entries = {}
    portal = None
    art_files = set()
    if args.kind == "skill-pack":
        from asset_packer import STUDIO_ART, image_files, studio_image_files
        assets = skill / "assets"
        art_files.update(image_files(assets / "themes"))
        for directory in STUDIO_ART.values():
            art_files.update(studio_image_files(assets, directory))
        files = [skill / "SKILL.md", skill / "DESIGN.md", skill / "scripts" / "guide_assets.json",
                 assets / "quotes.json", assets / "discipline_stories.json",
                 *sorted(art_files),
                 skill / "android" / "classes.dex", skill / "android" / "CourseActivity.java",
                 *sorted((skill / "references").glob("*.md")),
                 *(path for path in sorted((skill / "scripts").glob("*.py")) if path.name != "test_e2e.py")]
        quick = skill / "3步上手.md"
        if quick.is_file():
            files.append(quick)
        else:
            entries["3步上手.md"] = QUICK_START.encode()
        adapter_ui = skill / "资料投递箱.html"
        if adapter_ui.is_file():
            files.append(adapter_ui)
        else:
            import drop_adapter_ui
            entries["资料投递箱.html"] = drop_adapter_ui.PAGE.replace("__SERVING__", "false").encode()
        base = skill
    else:
        artifacts = artifact_paths(workspace, legacy_split=getattr(args, "legacy_split", False))
        portal = artifacts.pop("portal", None)
        saved = read(manifest_path(workspace))
        if saved.get("content_mode") == "reference_html":
            artifacts = {"books": {}}
            portal = saved.get("artifacts", {}).get("portal")
            if not portal or not Path(portal).resolve().is_relative_to(workspace.root):
                raise ValueError("参考总册尚未完成生成。")
        if not portal or Path(portal).is_symlink():
            raise ValueError("当前课程暂无复习总册，请先运行 build")
        files = [Path(item) for item in (portal, *artifacts.pop("books").values(), *artifacts.values())]
        android = read(manifest_path(workspace)).get("android", {})
        if android.get("status") == "ready":
            version = android.get("version_code")
            page = Path(portal)
            apk = page.with_name(page.stem + f"-Android-{version}.apk")
            if (isinstance(version, int) and apk.is_file() and not apk.is_symlink()
                    and sha256(page.read_bytes()).hexdigest() == android.get("html_sha256")):
                files.append(apk)
        records = workspace.root / "学习记录"
        files.extend(path for path in sorted(records.rglob("*.md")) if not path.is_symlink())
        base = workspace.root
    roots = export_roots(workspace)
    for path in files:
        if path.is_symlink() or not path.is_file():
            continue
        if path.suffix in (".apk", ".dex") or path in art_files:
            name = path.name if path.suffix == ".apk" else path.relative_to(base).as_posix()
            entries[name] = path.read_bytes()
            continue
        text = path.read_text(encoding="utf-8-sig")
        # The offline HTML's CSP hashes must still match after any path redaction.
        before = text
        if path.suffix in (".py", ".java"):
            encoded = text.encode()
        else:
            if portal == str(path):
                text = clean_portal(text, roots)
            else:
                text = clean_text(text, roots)
            if text != before and path.suffix == ".html":
                from base64 import b64encode
                for tag in ("style", "script"):
                    blocks = re.compile(f"<{tag}>(.*?)</{tag}>", re.S)
                    for old, new in zip(blocks.findall(before), blocks.findall(text)):
                        hashes = [b64encode(sha256(value.encode()).digest()).decode() for value in (old, new)]
                        text = text.replace("sha256-" + hashes[0], "sha256-" + hashes[1])
            encoded = text.encode()
        name = path.name if portal == str(path) else path.relative_to(base).as_posix()
        entries[name] = encoded
    if target.suffix.lower() == ".zip":
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as folder:
            temporary = Path(folder) / "pack.zip"
            with ZipFile(temporary, "w", ZIP_DEFLATED) as archive:
                for name, value in entries.items():
                    archive.writestr(name, value)
            os.replace(temporary, target)
    else:
        destinations = [(target / name, data) for name, data in entries.items()]
        if any(not path.resolve().is_relative_to(target) for path, _ in destinations):
            raise ValueError("导出目标内存在指向其他位置的链接")
        for path, data in destinations:
            write(path, data)
    return {"kind": args.kind, "output": str(target), "files": sorted(entries)}

