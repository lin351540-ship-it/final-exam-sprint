"""Render the single-file course portal from the compiler's existing course model."""

from base64 import b64encode, b64decode
from binascii import Error as Base64Error
from contextlib import closing
from hashlib import sha256
import json
import mimetypes
from pathlib import Path
import re
import sqlite3

import book_interaction
import crash_course
from inbox_paths import read_json
from uuid import uuid4
import exam_recall
import portal_front
import material_index
import media_extract
import portal_export
import portal_flagship
import portal_guide
import portal_liquid_glass
import portal_annotations
import portal_ai
import portal_ai_icons
import portal_ai_study
import portal_reader
import portal_modules
import quiz_content
import portal_quiz
import portal_shortcuts
import portal_memory
import portal_ui
import portal_tools
import portal_tarot
import portal_playground
import portal_vfx
import pet_registry
import portal_appearance_studio
import portal_audio
import portal_game_fx
import portal_mobile_games
import portal_pet_mobile
try:
    import portal_boardgames
except ImportError:
    portal_boardgames = None
import render_books
import review_ui
import skin_registry
import source_refs
import theme_registry

try:
    import portal_theme_ui
except ImportError:
    portal_theme_ui = None

from render_books import items, text


def json_script(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).replace("</", "<\\/")


def fields(row, *names):
    return {name: text(row.get(name)) for name in names}


def sprint_fields(row):
    return {name: row[name] for name in (
        "plain_logic", "mnemonic", "recite_skeleton", "linked_small_questions",
        "full_analysis", "model_answer", "scoring_points", "common_traps", "source_trace",
    ) if row.get(name)}


def check_key(chapter_id, kind, *parts):
    # Preserve the keys used by already saved HTML copies and memory capsules.
    value = 2166136261
    for character in "\0".join(parts):
        value = ((value ^ ord(character)) * 16777619) & 0xFFFFFFFF
    return f"{chapter_id}.{kind}.{value:x}"


QUIZ_RULES = (
    ("选择题", r"(?:^|\s)[A-DＡ-Ｄ][.．、:：)）]|选择|哪一项|下列|不属于"),
    ("判断题", r"判断|对错|是否正确|正确与否|对还是错"),
    ("填空题", r"填空|_{2,}|＿{2,}|[（(]\s*[）)]"),
    ("名词解释", r"名词解释|定义|概念|什么是|含义"),
    ("识图与机制", r"图|产状|剖面|结构|公式|机制|机理|判别|过程"),
    ("论述与分析", r"论述|对比|比较|分析|意义|原因|影响|关系|评价|案例"),
)
QUIZ_TYPES = tuple(name for name, _ in QUIZ_RULES) + ("简答题",)
CARD_TYPES = {"term": "名词解释", "diagram": "识图与机制", "flex": "论述与分析"}


def classify_quiz_type(q, a="", explicit=""):
    specified = quiz_content.canonical(explicit)
    if specified:
        return specified
    question, answer = text(q), text(a).strip(" 。.!！")
    if re.search(r"多项选择|多选", question):
        return "多项选择题"
    for name, pattern in QUIZ_RULES:
        if re.search(pattern, question) or (name == "判断题" and answer in
                                           {"对", "错", "正确", "错误", "是", "否", "√", "×"}):
            return name
    for name, pattern in QUIZ_RULES:
        if re.search(pattern, answer):
            return name
    return "简答题"


def derived_quizzes(chapter):
    for row in chapter["exam_table"]:
        point, answer = row["point"], row["must_remember"]
        if point and answer:
            kind = classify_quiz_type(point)
            yield {"q": f"说明「{point}」的关键点。", "a": answer,
                   "hint": row["exam_pattern"], "source": row["source"],
                   "type": kind if kind in {"名词解释", "识图与机制"} else "简答题"}
    for row in chapter["concepts"]:
        answer = row["answer"] or row["definition"] or row["body"]
        if row["title"] and answer:
            yield {"q": f"什么是「{row['title']}」？", "a": answer, "source": row["source"], "type": "名词解释"}
    for section in chapter["full"]:
        answer = section["body"] or "\n".join(filter(None, section["points"]))
        image = next((picture for picture in section["pictures"] if picture["id"]), None)
        if not answer and not image:
            continue
        heading = section["heading"] or chapter["title"]
        kind = "识图与机制" if image or classify_quiz_type(heading) == "识图与机制" else "简答题"
        question = f"结合原图说明「{heading}」中的关键信息。" if image else f"概括「{heading}」的要点。"
        yield {"q": question, "a": answer or "回看原图及图注，核对自己指出的信息。",
               "source": section["source"], "type": kind, "picture": image}


def chapter_quizzes(row, chapter, *, extra=()):
    candidates = [quiz for quiz in items(row.get("quizzes")) if isinstance(quiz, dict) and text(quiz.get("q")).strip()]
    candidates.extend(extra)
    fallback = not candidates
    unique = {}
    for quiz in derived_quizzes(chapter) if fallback else candidates:
        question = text(quiz["q"])
        if question in unique:
            continue
        answer = text(quiz.get("a") or quiz.get("model_answer") or quiz.get("sample_answer")
                      or quiz.get("full_answer"))
        hint = text(quiz.get("hint"))
        source = render_books.source(quiz) or (hint if source_refs.PATTERN.search(hint) else "")
        source = source or render_books.source(row) or next(
            (section["source"] for section in chapter["full"] if section["source"]), "")
        explicit = quiz.get("type") or quiz.get("qtype")
        picture = quiz_content.picture_ref(quiz)
        kind = (quiz_content.canonical(explicit) or
                ("识图题" if not explicit and (picture or quiz.get("picture")) else
                 classify_quiz_type(question, answer, explicit)))
        if kind == "选择题" and (quiz.get("multiple") is True or
                len(quiz_content.rows(quiz.get("correct_options") or quiz.get("answer"))) > 1):
            kind = "多项选择题"
        anchor = text(quiz.get("anchor") or quiz.get("anchorId"))
        if anchor not in {f"point-{i}" for i in range(len(chapter["full"]))}:
            anchor = next((f"point-{i}" for i, section in enumerate(chapter["full"])
                           if (section["heading"] and section["heading"] in question) or
                           (source and section["source"] == source)), "")
        unique[question] = {
            "id": sha256(json_script([chapter["unit"], question]).encode()).hexdigest()[:16],
            "q": question, "a": answer, "hint": hint, "type": kind, "spec": quiz_content.scoring_spec(quiz, question, answer, kind),
            "anchor": anchor, "generated": fallback, "explanation": text(quiz.get("explanation")),
            "chapter": chapter["id"], "source": source or ("章节资料 · 自编练习" if fallback else "章节自测"),
            "teacherFocus": quiz.get("teacherFocus") is True,
            "sourceRef": " ".join(match[0] for match in source_refs.PATTERN.finditer(source)),
            "checkKey": check_key(chapter["id"], "quiz", question),
            **sprint_fields(quiz),
        }
        if picture:
            unique[question]["picture"] = picture
        if fallback and len(unique) == 3:
            break
    return list(unique.values())


def is_priority(row):
    priority = row.get("priority")
    return priority is True or priority == "high" or bool(row.get("high"))


def teacher_focus(row, teacher_ids, *citations):
    if is_priority(row) or any(row.get(field) for field in ("teacherFocus", "must_memorize", "warn", "conflicts")):
        return True
    for citation in citations:
        if citation.strip().casefold() in teacher_ids:
            return True
        if any(source.casefold() in teacher_ids for source, _ in material_index.ANCHOR_REF.findall(citation)):
            return True
        if any((match[1] or match[3]).casefold() in teacher_ids
               for match in source_refs.PATTERN.finditer(citation)):
            return True
    return False


def teacher_materials(workspace):
    with closing(sqlite3.connect(workspace.db)) as db:
        if not material_index.index_exists(db):
            return set(), [], [], False, False
        archived = {value for row in read_json(workspace.root / "manifest.json").get("sources", {}).values()
                    for value in row.get("superseded", [])}
        rows = db.execute("""
            SELECT source_id, origin, doc_role, location, body, kind
            FROM materials LEFT JOIN material_chunks USING(source_id)
            WHERE (origin='teacher' AND doc_role<>'past_exam') OR doc_role='syllabus' OR kind='audio_transcript'
            ORDER BY source_id, chunk_id
        """)
        teacher_ids, highlights, syllabus = set(), [], []
        has_audio = has_highlights = False
        for source, origin, role, location, body, kind in rows:
            if source in archived:
                continue
            if origin == "teacher" or kind == "audio_transcript":
                teacher_ids.add(source.casefold())
                has_audio |= kind == "audio_transcript"
                has_highlights |= origin == "teacher" and kind != "audio_transcript" and role != "syllabus"
            if body and body.strip():
                target = syllabus if role == "syllabus" else highlights
                target.append({"body": body.strip(), "source": f"[{source}#{location}]",
                               "teacherSource": origin == "teacher"})
        return teacher_ids, highlights, syllabus, has_audio, has_highlights


def guide_prompts(value):
    if isinstance(value,str):
        value=[value]
    return [text(row if isinstance(row,str) else row.get("question") or row.get("text") or row.get("prompt"))
            for row in items(value) if isinstance(row,(str,dict))]


def study_illustration(workspace,row):
    src=row.get("data_uri")
    if not src and isinstance(row.get("file"),str):
        path=(workspace.root / row["file"]).resolve()
        if not path.is_relative_to(workspace.root.resolve()) or not path.is_file() or path.stat().st_size>8*1024*1024:
            return None
        mime=mimetypes.guess_type(path.name)[0]
        src=f"data:{mime};base64,"+b64encode(path.read_bytes()).decode()
    if not isinstance(src,str):
        return None
    match=re.fullmatch(r"data:image/(png|jpeg|webp|gif);base64,([A-Za-z0-9+/=]+)",src)
    if not match or len(match[2])>12*1024*1024:
        return None
    try:
        raw=b64decode(match[2],validate=True)
    except Base64Error:
        return None
    signatures={"png":bytes.fromhex("89504e470d0a1a0a"),"jpeg":bytes.fromhex("ffd8"),"webp":b"RIFF","gif":b"GIF8"}
    if not raw.startswith(signatures[match[1]]):
        return None
    content, mime, _ = media_extract.optimize_picture(raw, "image/"+match[1], max_edge=1200, max_bytes=160_000)
    if content != raw:
        src = f"data:{mime};base64,"+b64encode(content).decode("ascii")
    return {"src":src,"role":"study_illustration",**fields(row,"title","caption","memory_hook","section_id","chapter_id")}


def resolve_study_art(workspace, data):
    """Return the same validated chapter/section bindings for audit and display."""
    sections = {}
    illustrations = [(row, "") for row in items(data.get("study_illustrations")) if isinstance(row, dict)]
    for chapter, anchor in review_ui.chapter_ids(data):
        if chapter.get("title") == "原件图录":
            continue
        chapter_id = str(chapter.get("unit_id") or anchor)
        illustrations.extend((row, anchor) for row in items(chapter.get("study_illustrations")) if isinstance(row, dict))
        for index, section in enumerate(row for row in items(chapter.get("full_sections")) if isinstance(row, dict)):
            heading, body, source = text(section.get("heading")), text(section.get("body")), render_books.source(section)
            locator = text(section.get("section_id") or section.get("id"))
            sections[(anchor, index)] = {
                "chapter_id": chapter_id, "chapter": text(chapter.get("title")) or anchor,
                "section_id": locator or f"point-{index}", "section": heading or f"第 {index+1} 节",
                "aliases": {locator, heading, f"point-{index}", check_key(anchor, "point", heading, body, source)} - {""},
            }

    images = {}
    for row, fallback in illustrations:
        chapter_id = text(row.get("chapter_id")) or fallback
        section_id = text(row.get("section_id"))
        matches = [key for key, section in sections.items()
                   if (not chapter_id or chapter_id in (key[0], section["chapter_id"]))
                   and section_id in section["aliases"]]
        if len(matches) != 1:
            continue
        figure = study_illustration(workspace, row)
        if figure:
            figure.pop("chapter_id")
            figure.pop("section_id")
            figure["source"] = "AI 助记示意图"
            images.setdefault(matches[0], []).append(figure)
    return sections, images


def convert_section(row, teacher_ids):
    pictures = [{"id": image, "caption": image, "source": ""} if isinstance(image, str) else
                {"id": image.get("asset_id"), "caption": text(image.get("caption")), "source": render_books.source(image), **media_extract.picture_metadata(image)}
                for image in items(row.get("assets")) if isinstance(image, (str, dict))]
    return {**fields(row, "heading", "body", "warn", "hint"), "sectionRef":text(row.get("section_id") or row.get("id")),
            **{key: row[key] for key in ("tables", "flow_chain", "grid_cards") if row.get(key)},
            "guidedPrompts":guide_prompts(row.get("guided_prompts")), "source": render_books.source(row),
            "points": [text(item) for item in [*items(row.get("bullets")), *items(row.get("formulas"))]],
            "pictures": pictures, "teacherFocus": teacher_focus(row, teacher_ids, render_books.source(row))}


def inbox_appendix(db, workspace, chapters):
    receipt = workspace.root / "inbox-receipt.json"
    if not receipt.is_file():
        return []
    linked = {source for chapter in chapters for section in chapter["full"]
              for source, _ in material_index.ANCHOR_REF.findall(section["source"])}
    deposited = dict.fromkeys(source for row in read_json(receipt).get("files", {}).values()
                             for source in row.get("sources", []) if source not in linked)
    if not deposited or not material_index.index_exists(db):
        return []
    appendix = []
    for source in deposited:
        rows = db.execute("""
            SELECT m.title,c.location,c.body FROM materials m
            JOIN material_chunks c USING(source_id)
            WHERE m.source_id=? AND m.doc_role<>'past_exam' ORDER BY c.chunk_id
        """, (source,)).fetchall()
        if rows:
            appendix.append({"title": rows[0][0], "sections": [
                {"source": f"[{source}#{location}]", "body": body} for _, location, body in rows]})
    return appendix


def outline_unit_id(row, unit_id, known):
    """Join a numbered authored C chapter to the same numbered outline U unit."""
    if unit_id in known:
        return unit_id
    match = re.fullmatch(r"C(\d+)", unit_id)
    heading = re.match(r"第\s*(\d+)\s*单元", text(row.get("title")))
    if match and heading and int(match[1]) == int(heading[1]):
        candidate = f"U{int(match[1]):02}"
        if candidate in known:
            return candidate
    return unit_id


def portal_data(workspace, data, cards, state, mapped):
    chapters = []
    teacher_ids, teacher_highlights, syllabus, has_audio, has_highlights = teacher_materials(workspace)
    conflicts = [value for value in items(data.get("conflicts")) if isinstance(value, dict)]
    units = {row["id"]: row for row in state.get("units", [])}
    matches = {row["unit_id"]: row for row in mapped["chapters"]}
    anchors = sorted({hit["anchor"].split("#", 1)[0]
                      for row in mapped["chapters"] for hit in row.get("evidence", [])})
    exam_numbers = {anchor: number for number, anchor in enumerate(anchors, 1)}

    def exam_hits(match):
        return [{**fields(hit, "anchor", "snippet"),
                 "label": f'真题 #{exam_numbers[hit["anchor"].split("#", 1)[0]]}'}
                for hit in match.get("evidence", [])]

    concept_rows = [row for row in items(data.get("concept_groups")) if isinstance(row, dict)]
    used_concepts = set()
    used_units = set()
    outline_ids = {}
    for row, anchor in review_ui.chapter_ids(data):
        unit_id = str(row.get("unit_id") or anchor)
        outline_id = outline_unit_id(row, unit_id, units)
        unit = units.get(outline_id, {})
        used_units.add(outline_id)
        outline_ids[unit_id] = outline_id
        sections = [convert_section(value, teacher_ids) for value in items(row.get("full_sections"))
                    if isinstance(value, dict)]
        chapter_conflicts = [value for value in items(row.get("conflicts")) if isinstance(value, dict)]
        chapter_conflicts.extend(value for value in conflicts if
                                 str(value.get("chapter_id") or value.get("unit_id") or value.get("chapter") or "")
                                 in (unit_id, anchor) or value.get("topic") == row.get("title"))
        warnings = list(dict.fromkeys(filter(None, [text(row.get("warn")), *(s["warn"] for s in sections)])))
        links = {section["source"] for section in sections if section["source"]}
        concepts = []
        for index, value in enumerate(concept_rows):
            key = value.get("unit_id") or value.get("chapter_id") or value.get("chapter")
            if (key and str(key) in (unit_id, anchor)) or (not key and (
                    value.get("title") == row.get("title") or render_books.source(value) in links)):
                used_concepts.add(index)
                concepts.append(concept(value))
        match = matches.get(outline_id, {})
        chapter = {"id": anchor, "unit": unit_id, "title": text(row.get("title")) or anchor,
                         "high": bool(is_priority(row) or match.get("hit_count")),
                         "teacherFocus": bool(chapter_conflicts or any(s["teacherFocus"] for s in sections)
                                              or teacher_focus(row, teacher_ids, render_books.source(row),
                                                               text(unit.get("source")))),
                         "warn": warnings,
                         "conflicts": [fields(value, "topic", "location", "slide_view", "book_view", "exam_advice", "source")
                                       for value in chapter_conflicts],
                         "examHits": match.get("hit_count", 0),
                         "gallery": not unit and row.get("title") == "原件图录",
                         "status": "mastered" if unit.get("mastered_for_learning") else
                                   "review" if unit.get("error_notes") else "unseen",
                         "exams": exam_hits(match),
                         "exam_table": [{**fields(value, "point", "exam_pattern", "must_remember"),
                                         "source": render_books.source(value)}
                                        for value in items(row.get("exam_table")) if isinstance(value, dict)],
                         "full": sections, "intro": text(row.get("intuition")), "summary": text(row.get("one_sentence")),
                         "must": text(row.get("must_memorize")), "cram": text(row.get("cram_points")),
                         "concepts": concepts}
        chapter["teacher_key_points"] = text(row.get("teacher_key_points"))
        chapter["inline_checks"] = [fields(value, "q", "a", "source") for value in items(row.get("inline_checks"))
                                    if isinstance(value, dict) and value.get("q")]
        for entry in concepts:
            entry["teacherFocus"] = teacher_focus(entry, teacher_ids, entry["source"])
        chapter["guidedPrompts"]=guide_prompts(row.get("guided_prompts"))
        chapter["quiz"] = [] if chapter["gallery"] else chapter_quizzes(row, chapter)
        for question in chapter["quiz"]:
            question["teacherFocus"] = teacher_focus(question, teacher_ids, question["source"], question["hint"])
        chapters.append(chapter)
    for unit_id, unit in units.items():
        if unit_id not in used_units:
            anchor = unit_id
            while any(chapter["id"] == anchor for chapter in chapters):
                anchor += "-pending"
            chapters.append({"id": anchor, "unit": unit_id, "title": unit["topic"], "status": "unseen",
                             "high": bool(matches.get(unit_id, {}).get("hit_count")), "full": [], "concepts": [],
                             "quiz": [], "exams": exam_hits(matches.get(unit_id, {})),
                             "examHits": matches.get(unit_id, {}).get("hit_count", 0),
                             "teacherFocus": teacher_focus(unit, teacher_ids, text(unit.get("source"))),
                             "warn": [], "conflicts": [],
                             "exam_table": [], "pending": True})
    order = {key: index for index, key in enumerate(units)}
    chapters.sort(key=lambda row: order.get(outline_ids.get(row["unit"], row["unit"]), len(order)))
    chapter_for_unit = {chapter["unit"]: chapter["id"] for chapter in chapters}

    raw_essays = data.get("essay_zone")
    if isinstance(raw_essays, dict):
        raw_essays = raw_essays.get("questions") or raw_essays.get("items")
    essay_zone = []
    declaration = data.get("exam_question_types", workspace.guide().get("exam_question_types"))
    locked_kinds = {item["type"] for item in state.get("exam_types_status", {}).get("question_types", [])}
    available = [chapter for chapter in chapters if not chapter.get("gallery") and not chapter.get("pending")]
    for row in items(raw_essays):
        if not isinstance(row, dict):
            continue
        prompt = text(row.get("q") or row.get("question") or row.get("prompt") or row.get("title")).strip()
        if not prompt:
            continue
        picture = quiz_content.picture_ref(row)
        kind = quiz_content.canonical(row.get("type") or row.get("qtype"))
        if kind != "识图与机制" and (picture or row.get("picture")):
            kind = "识图题"
        kind = kind or "论述与分析"
        essay = {**row, "q": prompt, "type": kind, "picture": picture}
        essay_zone.append(essay)
        if kind != "识图题" and kind not in locked_kinds:
            continue
        unit = row.get("chapter_id") or row.get("unit_id") or row.get("chapter")
        chapter = next((ch for ch in available if unit in (ch["id"], ch["unit"])), None)
        if chapter is None:
            chapter = next((ch for ch in available if any(q["q"].strip() == prompt for q in ch["quiz"])),
                           next(iter(available), None))
        if chapter is None:
            continue
        existing = next((q for q in chapter["quiz"] if q["q"].strip() == prompt and not q["generated"]), None)
        if existing:
            for key in (*sprint_fields(essay), "picture"):
                if not existing.get(key) and essay.get(key):
                    existing[key] = essay[key]
            if kind == "识图题":
                existing["type"] = kind
        else:
            quiz, = chapter_quizzes({}, chapter, extra=(essay,))
            quiz["teacherFocus"] = teacher_focus(quiz, teacher_ids, quiz["source"], quiz["hint"])
            chapter["quiz"].append(quiz)

    flashcards = []
    occurrences = {}
    for row in cards.get("cards", []):
        identity = (text(row.get("unit_id")), text(row.get("cat")), text(row.get("title")), text(row.get("asset_id")))
        ordinal = occurrences.get(identity, 0)
        occurrences[identity] = ordinal + 1
        key = sha256(json_script([identity, ordinal]).encode()).hexdigest()[:24]
        flashcards.append({"q": text(row.get("q") or row.get("title")), **fields(row, "title", "hint", "plainLogic", "reciteItems", "fullAnswer", "diffNote", "page",
                                    "asset_id", "imageCaption"), "id": key,
                           "chapter": chapter_for_unit.get(identity[0], ""), "mastered": bool(row.get("mastered")),
                           "qtype": classify_quiz_type(row.get("title"), row.get("fullAnswer"),
                                                       row.get("qtype") or CARD_TYPES.get(identity[1], ""))})
    card_chapters = {card["chapter"] for card in flashcards}
    for chapter in chapters:
        if chapter["id"] in card_chapters:
            continue
        for quiz in chapter["quiz"]:
            flashcards.append({"id": quiz["id"] + ".card", "chapter": chapter["id"], "qtype": quiz["type"],
                               "q": quiz["q"], "title": quiz["q"], "hint": quiz["hint"], "fullAnswer": quiz["a"],
                               "plainLogic": "", "reciteItems": "", "diffNote": "", "imageCaption": "",
                               "page": quiz["source"], "asset_id": (quiz.get("picture") or {}).get("id")})

    pictures = {}
    image_optimization = []
    excluded = []
    referenced = {ref["id"] for chapter in chapters for section in chapter["full"] for ref in section["pictures"]}
    referenced.update(card.get("asset_id") for card in flashcards)
    referenced.update(quiz["picture"]["id"] for chapter in chapters for quiz in chapter["quiz"] if quiz.get("picture"))
    diagram_assets = {quiz["picture"]["id"] for chapter in chapters for quiz in chapter["quiz"]
                      if quiz["type"] == "识图题" and quiz.get("picture")}
    diagram_assets.update(essay["picture"]["id"] for essay in essay_zone
                          if essay["type"] == "识图题" and essay.get("picture"))
    with closing(sqlite3.connect(workspace.db)) as db:
        source_labels = source_refs.materials_from(db)
        for item in [*teacher_highlights, *syllabus]:
            item["sourceRef"] = item["source"]
            source, location = material_index.ANCHOR_REF.fullmatch(item["source"]).groups()
            item["source"] = source_refs.label(source, location, source_labels)
        appendix = inbox_appendix(db, workspace, chapters)
        evidence = list(db.execute("""SELECT m.title,c.body FROM materials m
                        JOIN material_chunks c USING(source_id) ORDER BY c.chunk_id""")) if material_index.index_exists(db) else []
        resolution = state.get("exam_types_status", {})
        known = [{**item, "type": quiz_content.canonical(item["type"]) or item["type"]}
                 for item in resolution.get("question_types", [])]
        resolution = {**resolution, "question_types": known}
        locked=resolution.get("locked_protocol") or (resolution.get("source")=="past_exam_or_audio" and not declaration)
        if locked:
            declaration={"has_explicit_types":True,"types":[item["type"] for item in known]}
        formats = quiz_content.format_evidence(declaration, evidence, chapters, data.get("cram_by_type"))
        if locked:
            by_name={entry["type"]:entry for entry in formats}
            formats=[by_name.get(item["type"],{"type":item["type"],"items":[],"sources":[]}) for item in known]
            for entry,item in zip(formats,known):
                entry["focus"]=item.get("focus","")
                entry["samples"]=item.get("sample_prompts",[])
                if not entry["items"]:
                    chapter_matches=[ch for ch in chapters if str(ch["id"]) in item.get("target_chapters",[]) or
                                     str(ch["unit"]) in item.get("target_chapters",[])]
                    samples=[(ch,p) for ch in (chapter_matches or chapters) if not ch.get("gallery") for p in ch["full"] if p["body"]][:12]
                    entry["items"]=[{"q":p["heading"] or ch["title"],"a":p["body"],"source":p["source"],
                                     "chapter":ch["id"],"reference_only":True} for ch,p in samples]
        authored = [quiz for chapter in chapters for quiz in chapter["quiz"] if not quiz["generated"]]
        known_names = [item["type"] for item in known]
        if (resolution.get("source") == "student_input" and declaration and
                "选择题" in known_names and "多项选择题" not in known_names and
                any(quiz["type"] == "多项选择题" for quiz in authored)):
            known.insert(known_names.index("选择题")+1, {"type": "多项选择题"})
            if not any(entry["type"] == "多项选择题" for entry in formats):
                choice_index = next((i for i, entry in enumerate(formats) if entry["type"] == "选择题"), len(formats))
                formats.insert(choice_index+1, {"type": "多项选择题", "items": [], "sources": []})
        for entry in formats:
            bank = [quiz for quiz in authored if quiz["type"] == entry["type"]]
            entry["count"] = len(bank)
            if bank:
                entry["items"] = bank
        for image in media_extract.assets_in(db):
            key = image["asset_id"]
            source_label = source_labels.get(image["source_id"].casefold(), "")
            if key not in pictures and key not in excluded:
                metadata = media_extract.read_picture_metadata(workspace.root, image["filename"], image["origin"])
                if key not in referenced and metadata.get("detailOf") not in referenced and any(re.search(r"备用照片|备份照片", value or "")
                                                for value in (image["filename"], image["caption"], source_label)):
                    excluded.append(key)
                    continue
                uri = media_extract.to_data_uri(workspace.root, key,
                                                optimization=None if key in diagram_assets else image_optimization)
                if uri:
                    pictures[key] = {"src": uri, "caption": image["caption"],
                                     "source": f'[{image["source_id"]}#{image["location"]}]',
                                     **metadata}
    for value in items(data.get("materials")):
        if isinstance(value, dict) and isinstance(value.get("asset_id"), str) and value["asset_id"] in pictures:
            pictures[value["asset_id"]].update(media_extract.picture_metadata(value))
    for chapter in chapters:
        for section in chapter["full"]:
            current = {ref["id"]: ref for ref in section["pictures"]}
            for key, ref in current.items():
                if key in pictures:
                    pictures[key].update(media_extract.picture_metadata(ref))
            ordered = {}
            for key, ref in current.items():
                parent = pictures.get(key, {}).get("detailOf")
                if parent in current:
                    continue
                ordered[key] = ref
                for detail_id, detail in pictures.items():
                    if detail.get("detailOf") == key:
                        ordered[detail_id] = current.get(detail_id, {"id": detail_id})
            section["pictures"] = list(
                (ordered | {key: ref for key, ref in current.items() if key not in ordered}).values())
    linked = {picture["id"] for chapter in chapters for section in chapter["full"] for picture in section["pictures"]}
    course = text(data.get("course")) or workspace.root.name
    for chapter in chapters:
        for section in chapter["full"]:
            section["checkKey"] = check_key(chapter["id"], "point", section["heading"], section["body"], section["source"])
    _, study_art = state.get("resolved_study_art") or resolve_study_art(workspace, data)
    illustration_count = 0
    for chapter in chapters:
        for index, section in enumerate(chapter["full"]):
            for figure in study_art.get((chapter["id"], index), []):
                illustration_count += 1
                asset_id = f"study-illustration-{illustration_count}"
                pictures[asset_id] = figure
                section.setdefault("studyArt", []).append(asset_id)
    tree = {"title": course, "children": []}
    for chapter in chapters:
        children = []
        for index, section in enumerate(chapter["full"]):
            anchor = f"point-{index}"
            section["anchorId"] = anchor
            children.append({"sectionId": section["checkKey"], "anchorId": anchor,
                             "title": section["heading"] or "考点", "summary": section["body"][:180],
                             "isKey": section["teacherFocus"] or chapter["high"]})
        tree["children"].append({"id": chapter["id"], "title": chapter["title"],
                                 "shortTitle": chapter["title"], "mastery": chapter["status"],
                                 "sectionCount": len(children), "children": children})
    intro = data.get("intuition_intro")
    intro_flow = items(intro.get("flow_chain")) if isinstance(intro, dict) else []
    intro_copy = {key: value for key, value in intro.items() if key != "flow_chain"} if intro_flow else intro
    payload = {
        "map": tree,
        "course": course, "scope": text(data.get("source_note")), "subtitle": text(data.get("subtitle")),
        "id": state.get("course_identity") or sha256(str(workspace.root).encode()).hexdigest()[:24],
        "days": state.get("days_left"), "examDate": state.get("countdown_date"), "chapters": chapters, "cards": flashcards,
        "quizTypes": list(dict.fromkeys(quiz["type"] for chapter in chapters for quiz in chapter["quiz"])),
        "exam_type_resolution": {key:value for key,value in resolution.items() if key!="raw_text"},
        "coverage_report": state.get("coverage_report",{}),"coverage_appendix":state.get("coverage_appendix",[]),
        "has_past_exams": mapped["has_past_exams"], "matrixNote": mapped["notice"] if mapped["has_past_exams"] else "",
        "examCount": mapped["past_exam_count"], "pictures": pictures,
        "exam_question_types": {"has_explicit_types": bool(formats), "types": [group["type"] for group in formats]},
        "cram_by_type": formats,
        "authoredExamBank": bool(data.get("exam_question_types") or resolution.get("locked_protocol")),
        "gallery": [key for key, picture in pictures.items() if key not in linked and picture.get("role") != "study_illustration"], "inboxAppendix": appendix,
        "teacherHighlights": teacher_highlights,
        "has_teacher_audio": has_audio or data.get("has_teacher_audio") is True,
        "has_teacher_highlights": has_highlights or data.get("has_teacher_highlights") is True,
        "teacher_audio_indexed": has_audio, "teacher_highlights_indexed": has_highlights, "syllabus": syllabus,
        "image_optimization": {"assets": image_optimization, "excluded": excluded,
                               "before_bytes": sum(row["before_bytes"] for row in image_optimization),
                               "after_bytes": sum(row["after_bytes"] for row in image_optimization)},
        "concept_map": data.get("concept_map") or [],
        "essay_zone": essay_zone,
        "intro": text(intro_copy), "intro_flow": intro_flow,
        "concepts": [concept(row) for index, row in enumerate(concept_rows) if index not in used_concepts],
        "links": [fields(row, "title", "why", "formula_chain", "trap_tip", "source")
                  for row in items(data.get("cross_links")) if isinstance(row, dict)],
        "conflicts": [fields(row, "topic", "location", "slide_view", "book_view", "exam_advice")
                      for row in conflicts],
        **{key: data[key] for key in ("one_sentence_list", "cross_summary", "cross_summary_structured", "source_audit",
                                     "sprint_priority") if data.get(key)},
        "providers": {"domestic": {**book_interaction.DOMESTIC_OFFICIAL,
                                   "Kimi": "https://www.kimi.com/", "通义千问": "https://www.qianwen.com/",
                                   "文心一言": "https://yiyan.baidu.com/", "讯飞星火": "https://xinghuo.xfyun.cn/desk"},
                      "international": book_interaction.GLOBAL_OFFICIAL},
    }
    payload = source_refs.presentation(payload, source_labels, preserve_refs=True)
    payload["sourceLabels"] = source_labels
    payload["themeBundle"] = theme_registry.build_theme_bundle(course, chapters, data.get("keywords"))
    # check-coverage also consumes portal_data directly, without calling render.
    return crash_course.attach_crash_data(payload)


def concept(row):
    return {**fields(row, "title", "answer", "body", "warn", "example", "definition"),
            "source": render_books.source(row)}


def course_markdown(data):
    aliases = {asset_id: alias for alias, asset_id in data["assetAliases"].items()}

    def image_markdown(asset_id, details):
        picture = data["pictures"].get(asset_id, {})
        caption = details.get("caption") or picture.get("caption") or "原图"
        source = details.get("source") or picture.get("source")
        label = " · ".join(dict.fromkeys(filter(None, (caption, source))))
        label = " ".join(label.split()).replace("[", "［").replace("]", "］")
        return f"![{label}](qimo-asset://{aliases[asset_id]})" if asset_id in aliases else "原图：" + label

    lines = [f'# {data["course"]}', data["scope"]]
    for chapter in data["chapters"]:
        lines.extend((f'## {chapter["title"]}', chapter.get("intro"), chapter.get("summary"), chapter.get("must")))
        for section in chapter["full"]:
            if section["heading"]:
                lines.append(f'### {section["heading"]}')
            lines.extend([section["body"], *("- " + value for value in section["points"]), "> 易错提醒："+section["warn"] if section["warn"] else "",
                          *(image_markdown(item["id"], item) for item in section["pictures"]),
                          *(image_markdown(asset_id, {}) for asset_id in section.get("studyArt", [])),
                          section["source"]])
        for row in chapter["concepts"]:
            lines.extend((f'### {row["title"]}', row["answer"] or row["definition"] or row["body"],
                          row["example"], row["warn"], row["source"]))
        for card in chapter["quiz"]:
            lines.extend((f'### 自测 · {card["type"]}：{card["q"]}',
                          f'参考答案：{card["a"]}' if card.get("a") else "",
                          f'思考提示：{card["hint"]}' if card.get("hint") else "",
                          f'来源：{card["source"]}' if card.get("source") else ""))
        for hit in chapter["exams"]:
            lines.append(f'- {hit["label"]} {hit["snippet"]}')
    if data["concepts"]:
        lines.append("## 核心概念")
        for row in data["concepts"]:
            lines.extend((f'### {row["title"]}', row["answer"] or row["definition"] or row["body"], row["source"]))
    if data["conflicts"]:
        lines.append("## 口径对照")
        for row in data["conflicts"]:
            lines.extend((f'### {row["topic"]}', row["slide_view"], row["book_view"], row["exam_advice"]))
    if data["teacherHighlights"]:
        lines.append("## 课堂资料摘录")
        for row in data["teacherHighlights"]:
            lines.extend((row["body"], row["source"]))
    if data["links"]:
        lines.append("## 章节联系")
        for row in data["links"]:
            lines.extend((f'### {row["title"]}', row["why"], row["formula_chain"], row["trap_tip"], row["source"]))
    if data["inboxAppendix"]:
        lines.append("## 补充投递资料")
        for item in data["inboxAppendix"]:
            lines.append(f'### {item["title"]}')
            for section in item["sections"]:
                lines.extend((section["body"], section["source"]))
    if data["gallery"]:
        lines.append("## 原件图录")
        lines.extend(image_markdown(asset_id, {}) for asset_id in data["gallery"])
    if data["cards"]:
        lines.append("## 考前冲刺闪卡")
        for card in data["cards"]:
            lines.extend((f'### {card["title"]}', card["hint"], card.get("plainLogic"), card.get("reciteItems"),
                          card.get("fullAnswer"), card.get("diffNote"), card.get("pageLabel") or card.get("page")))
    markdown = "\n\n".join(value for value in lines if value).strip() + "\n"
    return source_refs.clean(markdown, data.get("sourceLabels", {}))


def render(workspace, data, cards, state, mapped, *, payload=None, preserve_reference=False):
    if payload is None:
        payload = portal_data(workspace, data, cards, state, mapped)
    crash_course.attach_crash_data(payload)
    # Reference HTML contributes course content only. Rebuild its theme from the local library.
    if preserve_reference or "themeBundle" not in payload:
        payload["themeBundle"] = theme_registry.build_theme_bundle(
            payload["course"], payload.get("chapters"), (data or payload).get("keywords"))
    if not preserve_reference:
        pictures = payload["pictures"]
        aliases = {key: key for key in pictures if re.fullmatch(r"IMG-[0-9]+", key)}
        available = (f"IMG-{index:03}" for index in range(1, len(pictures) + 1))
        for key in pictures:
            if key not in aliases:
                alias = next(value for value in available if value not in aliases)
                aliases[alias] = key
        payload["assetAliases"] = aliases
        payload["markdown"] = course_markdown(payload)
    payload = {**payload, "examRecall": exam_recall.recall_payload(payload)}
    try:
        import portal_wps_save
        wps_save_js = portal_wps_save.JS
    except ImportError:
        wps_save_js = ""
    shell = portal_ui.BODY
    theme_css = theme_js = ""
    if portal_theme_ui is not None:
        theme_css = portal_theme_ui.theme_css()
        theme_js = portal_theme_ui.theme_js()
        slots = portal_theme_ui.theme_hero_html(payload) + portal_theme_ui.theme_quote_card_html(payload)
        anchor = '<main id="work">'
        shell = shell.replace(anchor, anchor + slots, 1) if anchor in shell else slots + shell
    boardgames_js = portal_boardgames.JS if portal_boardgames is not None else ""
    boardgames_css = portal_boardgames.CSS if portal_boardgames is not None else ""
    scripts = "\n".join((
        '"use strict";', portal_export.JS, portal_memory.JS,
        "window.__QIMO_THEME_BUNDLE__ = course.themeBundle;",
        portal_audio.JS, portal_game_fx.JS,
        source_refs.JS, portal_liquid_glass.JS, portal_reader.JS, portal_modules.JS, portal_quiz.JS,
        portal_annotations.JS, portal_shortcuts.JS, portal_tools.JS, portal_tarot.JS, portal_ai_icons.JS,
        portal_ai_study.JS, portal_flagship.JS, portal_front.JS, wps_save_js, theme_js,
        portal_mobile_games.JS, boardgames_js, portal_playground.JS, portal_vfx.JS,
        portal_appearance_studio.JS, portal_pet_mobile.JS, portal_ai.JS,
    ))
    body = shell + portal_tools.BODY + portal_playground.BODY + portal_vfx.BODY + portal_appearance_studio.BODY + portal_pet_mobile.BODY + portal_guide.render() + f'<script type="application/json" id="qimo-course">{json_script(payload)}</script>'
    body += '<script type="application/json" id="qimo-embedded-state">{}</script>'
    # Restrict executable markup by hash. Direct chat is initiated explicitly by the student.
    appearance_css = "\n".join((
        portal_audio.CSS,
        portal_game_fx.CSS,
        portal_appearance_studio.CSS,
        portal_mobile_games.CSS,
        boardgames_css,
        skin_registry.build_skins_css(),
        pet_registry.build_pets_css(),
    ))
    page = render_books.page_html(payload["course"] + " · 期末复习总册", body,
                                  portal_ui.CSS + portal_tools.CSS + portal_tarot.CSS + portal_playground.CSS + portal_vfx.CSS + portal_pet_mobile.CSS + portal_flagship.CSS + portal_ui.HANDOUT_CSS + portal_front.CSS + portal_liquid_glass.CSS + theme_css + appearance_css, scripts)
    policy = "form-action 'none'; connect-src 'self'; frame-src https:"
    page = page.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="color-scheme" content="light dark">', 1)
    page = page.replace('<title>', f'<meta name="qimo-file" content="{uuid4().hex}.0"><title>', 1)
    return page.replace("form-action 'none'", policy, 1)
