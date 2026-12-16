"""Trace imported sources to study content without treating a draft as evidence."""

from collections import defaultdict
from contextlib import closing
import re
import sqlite3
from pathlib import Path

import exam_types_bridge
import media_extract
import material_index
from course_brief import inputs, manifest_path, read
import review_ui

REFERENCE = re.compile(r"(?<![\w-])([a-z]-?[a-f\d]{6,}(?:-c\d+)?)(?:#[\w.-]+)?",re.I)


def references(values):
    if isinstance(values, str):
        return {match[1].casefold() for match in REFERENCE.finditer(values)}
    if isinstance(values, dict):
        return references(list(values.values()))
    if isinstance(values, list):
        return set().union(*(references(value) for value in values))
    return set()


def audit(workspace, data=None, manifest=None, art_plan=None):
    data = read(workspace.root / review_ui.SNAPSHOT) if data is None else data
    manifest = read(manifest_path(workspace)) if manifest is None else manifest
    sources = {}
    source_keys = {}
    superseded = {old for entry in manifest.get("sources", {}).values() for old in entry.get("superseded",[])}

    if workspace.db.is_file():
        with closing(sqlite3.connect(workspace.db)) as db:
            superseded.update(material_index.retired_sources(db))

    def source(key,title,ids=(),status=""):
        entry = sources.setdefault(key,{"title":exam_types_bridge.redact(title),"ids":set(),
                                       "text":[],"images":set(),"status":status})
        for source_id in ids:
            if source_id:
                source_keys[source_id.casefold()] = key
                entry["ids"].add(source_id.casefold())
        return entry

    for title,row in manifest.get("sources",{}).items():
        source(row.get("sha256") or title,Path(title.replace("\\","/")).name,[row.get("source_id")],row.get("status",""))
    paired = {row.get("transcript") for row in manifest.get("sources", {}).values() if row.get("transcript")}
    known=set(manifest.get("sources",{}))
    original=workspace.root / "原件"
    for path in inputs(original):
        relative=path.relative_to(original).as_posix()
        if relative not in known and path.name not in paired | {exam_types_bridge.INPUT,exam_types_bridge.SUMMARY}:
            source(relative,path.name,status="尚未编入大纲或索引")
    for digest,row in read(workspace.root / "inbox-receipt.json").get("files",{}).items():
        details=row.get("details") or {}
        name=details.get("name") or details.get("title")
        if not name and digest in sources:
            name=sources[digest]["title"]
        source(digest,name or "投递资料",row.get("sources",[]),details.get("status",""))
    for row in exam_types_bridge.indexed(workspace):
        if row["source_id"] in superseded:
            continue
        key=source_keys.get(row["source_id"].casefold(),row["digest"])
        entry=source(key,row["title"],[row["source_id"]])
        if entry["title"]=="投递资料":
            entry["title"]=exam_types_bridge.redact(row["title"])
        if row["body"]:
            entry["text"].append((row["location"],row["body"]))

    image_sources={}
    if workspace.db.is_file():
        with closing(sqlite3.connect(workspace.db.as_uri()+"?mode=ro",uri=True)) as db:
            for image in media_extract.assets_in(db):
                sid=image["source_id"].casefold()
                key=source_keys.get(sid)
                if key is not None:
                    sources[key]["images"].add(image["asset_id"])
                    image_sources[image["asset_id"]]=sid

    used=defaultdict(set)
    distribution=[]
    for row,anchor in review_ui.chapter_ids(data):
        sections=[s for s in row.get("full_sections",[]) if isinstance(s,dict)]
        groups={
            "详细学习":[row.get("source"),sections,row.get("guided_prompts")],
            "突击记忆":[row.get("must_memorize"),row.get("cram_points"),row.get("exam_table")],
            "自测":[row.get("quizzes")],
        }
        for branch,values in groups.items():
            for sid in references(values):
                used[sid].add(branch)
        assets=[image.get("asset_id") if isinstance(image,dict) else image
                for section in sections for image in section.get("assets",[])]
        for asset_id in assets:
            if isinstance(asset_id,str) and asset_id in image_sources:
                used[image_sources[asset_id]].add("原图")
        distribution.append({"chapter":exam_types_bridge.redact(row.get("title") or anchor),
                             "points":len(sections),
                             "memory":sum(bool(row.get(key)) for key in ("must_memorize","cram_points","exam_table")),
                             "quiz":len(row.get("quizzes") or []),"images":len([a for a in assets if a])})
    rows=[]
    appendix=[]
    for entry in sources.values():
        found=set().union(*(used[sid] for sid in entry["ids"]))
        # Any documented relationship is reported. Pending extraction needs explicit user review.
        direct=bool(found)
        if entry["text"] or entry["images"]:
            found.add("资料全文与原图核对")
            appendix.append({"title":entry["title"],"text":entry["text"],"images":sorted(entry["images"])})
        covered=bool(found) and entry["status"] not in {"needs_transcribe","needs_ocr","error"}
        rows.append({"title":entry["title"],"covered":covered,"direct_mapping":direct,
                     "sections":sorted(found),"text_blocks":len(entry["text"]),"images":len(entry["images"]),
                     **({"warning":entry["status"] or "未匹配到章节、已提取文字或原图"} if not covered else {})})
    if art_plan is None:
        from render_portal import resolve_study_art
        art_plan = resolve_study_art(workspace, data)
    sections, images = art_plan
    missing = [{key: value for key, value in section.items() if key != "aliases"}
               for index, section in sections.items() if index not in images]
    illustrated = len(sections) - len(missing)
    coverage = {"total_sections": len(sections), "illustrated_sections": illustrated,
                "percent": round(100 * illustrated / len(sections), 2) if sections else None,
                "missing_sections": missing}
    warnings = [row["title"] for row in rows if not row["covered"]]
    if missing:
        warnings.append(f"助记插图覆盖 {illustrated}/{len(sections)} 节，还有 {len(missing)} 节待补。")
    count=sum(row["covered"] for row in rows)
    return {"source_total":len(rows),"covered_count":count,
            "coverage_percent":round(100*count/len(rows),2) if rows else None,
            "direct_chapter_mapping_count":sum(row["direct_mapping"] for row in rows),
            "sources":rows,"chapters":distribution,"illustration_coverage":coverage,"warnings":warnings},appendix
