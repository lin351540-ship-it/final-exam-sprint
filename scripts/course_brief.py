"""Read the course summary without loading compilation or browser modules."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import sys

from book_interaction import VARIANTS
import material_index
from evidence_scan import explicit_transcript
import study_outline


AUDIO_SUFFIXES = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".opus", ".wma"}
SUFFIXES = {".pptx", ".docx", ".md", ".txt", ".pdf", *material_index.IMAGE_MIMES, *AUDIO_SUFFIXES}


class CoursePaths:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.guide_path = self.root / "guide.json"
        self.db = self.root / "progress.sqlite"


def read(path):
    if not path.is_file():
        return {}
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError("输入 JSON 顶层须为对象")
    return value


def manifest_path(workspace):
    return workspace.root / "manifest.json"


def inputs(folder):
    return sorted((path for path in folder.rglob("*") if path.is_file() and not path.is_symlink()
                   and (path.suffix.lower() in SUFFIXES or explicit_transcript(path))), key=lambda path: path.as_posix().casefold())


def portal_path(workspace):
    course = str(read(workspace.guide_path).get("course") or workspace.root.name)
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', course).strip(' .')[:100] or '课程'
    return workspace.root / "导读" / (name + "-期末复习总册.html")


def artifact_paths(workspace, *, legacy_split=False):
    result = {"books": {}}
    if legacy_split:
        guide = workspace.root / "导读"
        result["books"] = {key: str(path) for key, title in VARIANTS.items()
                           if (path := guide / "复习套书" / (title + ".html")).is_file()}
        for key, name in (("flashcards", "考前冲刺记背卡.html"),
                          ("studio", "学习实验台.html"), ("mind_map", "全书知识思维导图.html")):
            if (guide / name).is_file():
                result[key] = str(guide / name)
    portal = portal_path(workspace)
    if portal.is_file():
        result["portal"] = str(portal)
    return result


def guide_units(guide):
    return guide.get("outline") or [
        {"id": f"U{i:02}", "topic": row["part"], "part": row["part"], "source": row.get("coverage", "")}
        for i, row in enumerate(guide.get("topics", []), 1)]


def table_exists(db, name):
    return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone() is not None


def count(db, table):
    return db.execute(f"SELECT count(*) FROM {table}").fetchone()[0] if table_exists(db, table) else 0


def brief(workspace, unit_id=None):
    guide = read(workspace.guide_path)
    if not guide and not workspace.db.is_file():
        found = sorted(set(inputs(workspace.root / "原件") + [
            path for path in workspace.root.glob("*") if path.is_file() and path.suffix.lower() in SUFFIXES]))
        return {"initialized": False, "input_files_found": [str(path) for path in found]}
    manifest = read(manifest_path(workspace))
    artifacts = artifact_paths(workspace, legacy_split=manifest.get("legacy_split", True))
    units = guide_units(guide)
    next_unit = None
    path = workspace.db if workspace.db.is_file() else ":memory:"
    with closing(sqlite3.connect(path)) as db:
        state = {}
        if table_exists(db, "course_meta"):
            state = dict(db.execute("SELECT key,value FROM course_meta"))
        days = state.get("days_left", "")
        days = int(days) if days.isascii() and days.isdecimal() else None
        done = set()
        outline = study_outline.snapshot(guide, guide.get("route")) if guide.get("outline_confirmed") else None
        if outline and table_exists(db, "reviews"):
            done = {row["id"] for row in study_outline.coverage(db, outline) if row["mastered_for_learning"]}
        selected = next((row for row in units if row["id"] == unit_id), None) if unit_id else next(
            (row for row in units if row["id"] not in done), None)
        if unit_id and not selected:
            raise ValueError("没有找到指定章节，请核对章节编号。")
        if selected:
            excerpts = material_index.search_for_unit(db, selected["topic"], selected.get("source", ""), limit=3)
            anchors = set(material_index.ANCHOR_REF.findall(selected.get("source", "")))
            anchors.update((row["source_id"], row["location"]) for row in excerpts)
            image_paths = []
            if anchors and table_exists(db, "media_assets"):
                from media_extract import IMAGE_DIR, assets_in
                image_paths = [str(workspace.root / IMAGE_DIR / row["filename"])
                               for row in assets_in(db) if (row["source_id"], row["location"]) in anchors]
            next_unit = {**selected, "excerpts": excerpts, "images": list(dict.fromkeys(image_paths))}
        archived = {value for row in manifest.get("sources", {}).values() for value in row.get("superseded", [])}
        past_exams = material_index.count_by_role(db, "past_exam")
        if archived and past_exams:
            past_exams -= sum(sid in archived for (sid,) in db.execute(
                "SELECT source_id FROM materials WHERE doc_role='past_exam'"))
        records = []
        if table_exists(db, "ai_chat_memory"):
            fields = ("memory_id", "provider", "unit_id", "summary", "source_mode", "created_at")
            records = [dict(zip(fields, row)) for row in db.execute(
                "SELECT " + ",".join(fields) + " FROM ai_chat_memory ORDER BY created_at DESC,rowid DESC LIMIT 3")]
        counts = {"materials": material_index.count(db), "past_exams": past_exams,
                  "images": count(db, "media_assets"), "memories": count(db, "ai_chat_memory"),
                  "answers": count(db, "answer_photos"), "books": len(artifacts["books"])}
    return {"initialized": True, "workspace": str(workspace.root), "course": guide.get("course", workspace.root.name),
            "outline_confirmed": guide.get("outline_confirmed", False), "track": state.get("track", guide.get("track", "deep")),
            "days_left": days, "pruning_active": days is not None and days <= 3,
            "manifest": manifest, "counts": counts, "next_unit": next_unit,
            "recent_memories": records, "artifacts": artifacts, "primary_entry": artifacts.get("portal")}


def main(root, argv):
    parser = argparse.ArgumentParser(prog="workflow.py <workspace> brief")
    parser.add_argument("--unit")
    parser.add_argument("--inbox-root", type=Path)
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        workspace = CoursePaths(root)
        result = brief(workspace, args.unit)
        receipt = workspace.root / "inbox-receipt.json"
        notices = []
        local_receipt = {}
        if receipt.is_file():
            from inbox_paths import read_json
            local_receipt = read_json(receipt)
            notices.extend(warning for row in local_receipt.get("files", {}).values()
                           for warning in row.get("warnings", []))
        if args.inbox_root:
            from drop_adapter import overview
            result["inbox"] = overview(args.inbox_root, result.get("course", workspace.root.name), local_receipt.get("sync"))
            notices.extend(result["inbox"]["warnings"])
        if notices or args.inbox_root:
            result["warnings"] = list(dict.fromkeys(notices))
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error) as error:
        print(json.dumps({"accepted": False, "message": "无法读取课程概况。", "detail": str(error)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
