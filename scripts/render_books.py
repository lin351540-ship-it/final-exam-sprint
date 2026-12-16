"""Render four self-contained, source-labelled review books."""

from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
from html import escape
from pathlib import Path
import json

import book_interaction
from book_interaction import VARIANTS
import exam_cycle
import learning_progress
import material_index
import media_extract
import review_ui
import source_refs
import student_materials


BASE_CSS = review_ui.CSS + """
figure{margin:14px 0}figure button,.photo-button{border:0;background:transparent;padding:0;max-width:100%;text-align:left}
figure img{display:block;max-height:420px;object-fit:contain;background:white}
dialog{background:var(--surface);color:var(--ink);border:1px solid var(--line);border-radius:var(--radius);
width:min(960px,96vw);max-height:94dvh;overflow:auto}dialog::backdrop{background:#000c}
dialog img{display:block;max-height:78dvh;margin:12px auto;object-fit:contain;background:white}
"""

BOOK_CSS = """
.wrap{display:grid;grid-template-columns:212px minmax(0,1fr);max-width:1240px;margin:auto}
nav{position:sticky;top:0;height:100dvh;overflow:auto;background:var(--surface);padding:20px 14px;
border-right:1px solid var(--line);z-index:2}
nav a{display:block;text-decoration:none;font-size:13px;color:var(--muted);padding:7px 10px;border-radius:var(--inner);transition:background-color .15s,color .15s}
nav a:hover{background:var(--surface-2);color:var(--ink)}nav summary{font-weight:650;font-size:13px;cursor:pointer;padding:2px 4px}
main{min-width:0;max-width:860px;padding:32px clamp(18px,4vw,52px)}
header{padding-bottom:16px;border-bottom:1px solid var(--line)}
.book-heading{display:flex;align-items:center;justify-content:space-between;gap:12px}
h1{font-size:23px;line-height:1.24;letter-spacing:-.02em;margin:.2em 0}.book-heading button{flex-shrink:0;width:36px;height:36px;padding:0;display:inline-flex;align-items:center;justify-content:center}
h2{font-size:18px;font-weight:600;letter-spacing:-0.01em;margin:.2em 0 .75em}h3{font-size:15.5px;font-weight:650;margin:.5em 0 .35em}
.book-section{padding:22px 0 18px;border-bottom:1px solid var(--line);scroll-margin-top:48px}
article{margin:14px 0 18px}article p{white-space:pre-line}.intuition,.formula,.warn,.quiz,.exam-notice,.cross-card{
padding:13px 15px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--line);margin:12px 0}
.formula{background:var(--surface-2);box-shadow:none;white-space:pre;font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:13px;font-variant-numeric:tabular-nums}
.formula small{display:block;font:600 13px/1.4 "PingFang SC","Microsoft YaHei",sans-serif;color:var(--muted);letter-spacing:.03em;margin-bottom:6px}
.warn{background:var(--warn-bg);border-color:color-mix(in srgb,var(--warn) 25%,var(--line));border-left:3px solid var(--warn);box-shadow:none}
.cross-card{background:var(--surface);border-left:3px solid var(--danger)}
.cross-card h3{margin-top:0;color:var(--ink)}
.cross-chapter{display:inline-block;padding:2px 8px;border-radius:999px;border:1px solid var(--line);
font-size:13px;font-weight:600;background:var(--surface-2);color:var(--ink);margin:0 5px 4px 0;text-decoration:none}
.cross-chapter:hover{border-color:var(--ink)}
summary{cursor:pointer}.origin{display:block;margin-top:8px;font-size:13px}
.exam-matrix,.exam-table{width:100%;border-collapse:collapse;color:var(--ink);font-size:13px;background:var(--surface);
border-top:1.5px solid var(--ink);border-bottom:1.5px solid var(--ink);margin:10px 0}
.exam-matrix th,.exam-table th,.exam-matrix td,.exam-table td{text-align:left;vertical-align:top;padding:9px 8px;
border-bottom:1px solid var(--line);overflow-wrap:anywhere}
.exam-matrix th,.exam-table th{background:var(--surface-2);color:var(--ink);font-size:13px;font-weight:700;
letter-spacing:.02em;border-bottom:1px solid var(--ink);white-space:nowrap}
.exam-matrix td:first-child,.exam-matrix td:nth-child(4){font-variant-numeric:tabular-nums;white-space:nowrap}
.exam-matrix th:first-child{width:54px}.exam-matrix th:nth-child(2){min-width:168px;width:29%}.exam-matrix th:nth-child(3){width:86px}.exam-matrix th:nth-child(4){width:76px}
.exam-matrix tr.tier-row-never{background:var(--surface-2);color:var(--muted)}
.exam-table{table-layout:fixed}.exam-table th:first-child{width:25%}.exam-table th:nth-child(2){width:24%}
.pattern-badge{display:inline-block;padding:1px 7px;border-radius:999px;background:var(--danger-bg);color:var(--danger);
font-size:13px;font-weight:600;margin:0 6px 4px 0;white-space:nowrap}
:root[data-embed="1"] .wrap{display:block;max-width:100%}
:root[data-embed="1"] nav{position:sticky;top:0;height:38px;overflow:visible;border:0;border-bottom:1px solid var(--line);padding:0 14px;background:var(--glass);backdrop-filter:saturate(180%) blur(20px);
-webkit-backdrop-filter:saturate(180%) blur(20px);box-shadow:inset 0 1px 0 var(--highlight)}
:root[data-embed="1"] nav summary{line-height:37px;font-size:13px}
:root[data-embed="1"] nav .toc-index{position:absolute;top:37px;left:0;right:0;background:var(--surface);border-bottom:1px solid var(--line);padding:8px 14px;max-height:46dvh;overflow:auto;box-shadow:0 8px 24px rgba(0,0,0,.12)}
:root[data-embed="1"] .book-heading:has(+ .book-meta){padding:0}
:root[data-embed="1"] main{max-width:820px;margin:auto;padding:12px clamp(14px,3vw,32px) 24px}:root[data-embed="1"] header{padding:0 0 10px}
:root[data-embed="1"] header h1{font-size:18px}
@media(max-width:700px){
.wrap{display:block}nav{position:sticky;top:0;height:40px;overflow:visible;border:0;border-bottom:1px solid var(--line);padding:0 14px;
background:var(--glass);backdrop-filter:saturate(180%) blur(20px);
-webkit-backdrop-filter:saturate(180%) blur(20px);box-shadow:inset 0 1px 0 var(--highlight)}
nav summary{line-height:39px}nav .toc-index{position:absolute;top:39px;left:0;right:0;background:var(--surface);
border-bottom:1px solid var(--line);padding:8px 14px;max-height:45dvh;overflow:auto;box-shadow:0 8px 24px rgba(0,0,0,.12)}
main{padding:16px 14px 24px}ul,ol{padding-left:18px}h2{font-size:18px}
}
@media(max-width:640px){
.exam-table,.exam-table tbody,.exam-table tr,.exam-table td,
.exam-matrix,.exam-matrix tbody,.exam-matrix tr,.exam-matrix td{display:block;width:100%}
.exam-table,.exam-matrix{border:0;background:transparent}
.exam-table thead,.exam-matrix thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.exam-table tr,.exam-matrix tr{border:1px solid var(--line);padding:10px 12px;margin:0 0 10px;border-radius:var(--radius);background:var(--surface)}
.exam-matrix tr.tier-row-never{border-style:dashed;box-shadow:none}
.exam-table td,.exam-matrix td{display:grid;grid-template-columns:68px minmax(0,1fr);gap:4px 8px;padding:4px 0;border:0;white-space:normal}
.exam-table td::before,.exam-matrix td::before{content:attr(data-label);color:var(--muted);font-size:13px;font-weight:600;padding-top:1px}
.exam-table td>*,.exam-matrix td>*{min-width:0}
}
"""

LIGHTBOX = '<dialog id="lightbox" aria-label="原图"><button type="button" id="close-image">关闭原图</button><img alt=""><p></p></dialog>'
LIGHTBOX_JS = """
const lightbox=document.getElementById('lightbox');
function showImage(src,caption){const pic=lightbox.querySelector('img');pic.src=src;pic.alt=caption;
lightbox.querySelector('p').textContent=caption;if(!lightbox.open)lightbox.showModal()}
document.getElementById('close-image').addEventListener('click',()=>lightbox.close());
lightbox.addEventListener('click',e=>{if(e.target===lightbox)lightbox.close()});
document.addEventListener('click',e=>{const pic=e.target.closest('[data-lightbox]')?.querySelector('img');
if(pic)showImage(pic.src,pic.alt)});
"""

THEME_JS = review_ui.THEME_JS

BOOK_JS = THEME_JS + LIGHTBOX_JS + """
theme('review-book-theme:'+document.querySelector('h1').dataset.course);
const contents=document.querySelector('nav details');
const narrow=matchMedia('(max-width:700px)');
if(narrow.matches||qimoEmbed)contents.open=false;
contents.addEventListener('click',e=>{if(e.target.closest('a')&&(narrow.matches||qimoEmbed))contents.open=false});
function revealChapter(){
 const anchor=document.getElementById(location.hash.slice(1));
 const pruned=anchor?.querySelector('details.pruned-chapter');
 if(pruned)pruned.open=true
}
window.addEventListener('hashchange',revealChapter);
if(location.hash)revealChapter();
"""


def text(value):
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return "\n".join(map(text, value))
    if isinstance(value, dict):
        return "：".join(filter(None, map(text, value.values())))
    return str(value)


def esc(value):
    return escape(text(value), quote=True)


def items(value):
    return value if isinstance(value, (list, tuple)) else [value] if value else []


def paragraphs(value, label=""):
    return "".join(f"<p>{esc(label)}{esc(item)}</p>" for item in items(value) if text(item))


def bullets(value):
    rendered = "".join(f"<li>{esc(item)}</li>" for item in items(value) if text(item))
    return f"<ul>{rendered}</ul>" if rendered else ""


def source(row):
    label = student_materials.ORIGINS.get(row.get("origin"), "")
    return "｜".join(filter(None, (label, row.get("source"))))


def json_template(value):
    return esc(json.dumps(value, ensure_ascii=True, separators=(",", ":")))


def page_html(title, body, css, js, *, hub=False):
    def digest(value):
        return "'sha256-" + b64encode(sha256(value.encode()).digest()).decode() + "'"
    policy = (f"default-src 'none'; script-src {digest(js)}; style-src {digest(css)}; "
              "img-src data:; base-uri 'none'; object-src 'none'; form-action 'none'")
    if hub:
        policy += "; img-src data: blob: 'self'; connect-src 'self'; frame-src 'self'"
        policy = policy.replace("img-src data:; ", "")
    return (f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="{policy}">'
            f'<title>{esc(title)}</title><style>{css}</style></head><body>{body}<script>{js}</script></body></html>')


def load_input(path):
    value = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError("输入 JSON 顶层须为对象")
    return value


def course_content(workspace):
    guide = workspace.guide()
    notes = workspace.root / "student-notes.json"
    chapters = student_materials.prepare(guide, load_input(notes) if notes.is_file() else None)
    with exam_cycle.session(workspace.db, guide) as (db, outline):
        state = exam_cycle.assessment(db, outline)
        assets = media_extract.assets_in(db)
        manifest_path = workspace.root / "manifest.json"
        manifest = load_input(manifest_path) if guide.get("auto_generated") and manifest_path.is_file() else {}
        current = {old: entry.get("source_id") for entry in manifest.get("sources", {}).values()
                   for old in entry.get("superseded", [])}
        assets = [image for image in assets if image["source_id"] not in current]
        by_anchor = defaultdict(list)
        for image in assets:
            by_anchor[image["source_id"], image["location"]].append(image)
        for chapter, unit in zip(chapters, state["units"]):
            chapter.update(unit=unit)
            refs = material_index.ANCHOR_REF.findall(unit.get("source", ""))
            if guide.get("auto_generated") and refs:
                ordered = list(dict.fromkeys((current.get(sid, sid), location) for sid, location in refs))
                chapter["excerpts"] = []
                if material_index.index_exists(db):
                    for sid, location in ordered:
                        hit = db.execute("""SELECT title,origin,body FROM materials JOIN material_chunks
                                          USING(source_id) WHERE source_id=? AND location=?""", (sid, location)).fetchone()
                        if hit:
                            chapter["excerpts"].append({"source_id": sid, "location": location, "title": hit[0],
                                                        "origin": hit[1], "snippet": hit[2], "anchor": f"[{sid}#{location}]"})
                anchors = set(ordered)
            else:
                chapter["excerpts"] = material_index.search_for_unit(db, unit["topic"], unit.get("source", ""), limit=5)
                anchors = {(hit["source_id"], hit["location"]) for hit in chapter["excerpts"]}
                anchors.update(refs)
            chapter["images"] = [image for anchor in sorted(anchors) for image in by_anchor[anchor]]
            chapter["priority"] = any(item["part"] == unit["part"] and item.get("priority") == "high"
                                      for item in guide["topics"])
    return guide, chapters, assets


def map_image(image):
    return {**image, "source": f'[{image["source_id"]}#{image["location"]}]'}


def automatic(workspace):
    guide, chapters, all_images = course_content(workspace)
    result = {"course": guide["course"], "subtitle": guide.get("focus"), "source_note": guide.get("sources"),
              "intuition_intro": {"main_lines": guide.get("route"), "route_tips": guide.get("outline_scope")},
              "chapters": [], "concept_groups": [], "quick_list": []}
    matched = set()
    for chapter in chapters:
        unit = chapter["unit"]
        main, exam, check = (chapter.get(key, {}) for key in ("main", "exam", "check"))
        full = [{**hit, "heading": hit["title"], "body": hit["snippet"], "source": hit["anchor"]}
                for hit in chapter["excerpts"]]
        full.extend({**point, "heading": point["name"],
                     "bullets": [item["name"] for item in point["subpoints"]]} for point in chapter["points"])
        full.extend({**comparison, "heading": f'{comparison["left"]} / {comparison["right"]}',
                     "warn": comparison["difference"]} for comparison in chapter["comparisons"])
        if main:
            full.insert(0, {**main, "heading": "要点", "body": main["text"]})
        if exam:
            full.append({**exam, "heading": "考试线索", "body": exam["text"]})
        if unit["error_notes"]:
            full.append({"heading": "练习错因", "warn": unit["error_notes"], "source": "本课程复习回传"})
        images = [map_image(image) for image in chapter["images"]]
        matched.update(image["asset_id"] for image in images)
        if images:
            full.append({"heading": "资料原图", "assets": images})
        if not full:
            full.append({"heading": unit["topic"], "body": unit.get("source") or guide.get("outline_scope"),
                         "source": "已确认大纲"})
        memory = text(unit["mnemonic"])
        must = [item["text"] for item in (main, exam) if item] + ([memory] if memory else [])
        if not must and full[0].get("body"):
            must = items(full[0]["body"])[:2]
        priority = chapter["priority"] or exam.get("origin") == "teacher"
        result["chapters"].append({
            "id": unit["id"], "title": unit["topic"], "intuition": main.get("text"),
            "must_memorize": must, "full_sections": full,
            "quizzes": [{"q": check.get("text") or f"独立说明{unit['topic']}的要点",
                         "a": unit["one_liner"] or main.get("text") or full[0].get("body") or "回看本节原文",
                         "hint": check.get("source") or unit.get("source")}],
            "cram_points": [item for item in must if priority],
            "one_sentence": unit["one_liner"], "priority": priority})
        for point in chapter["points"]:
            for term in point["terms"]:
                result["concept_groups"].append({**term, "title": term["name"], "answer": term["definition"],
                                                 "assets": images})
        if unit["one_liner"]:
            result["quick_list"].append(unit["one_liner"])
    remaining = [map_image(image) for image in all_images if image["asset_id"] not in matched]
    if remaining:
        result["chapters"].append({"title": "原件图录", "full_sections": [
            {"heading": "按出处浏览原图", "assets": remaining}]})
    if not result["concept_groups"]:
        result["concept_groups"] = [{"title": row["title"], "unit_id": row.get("id"), "answer": row.get("one_sentence") or row.get("intuition")
                                     or row["full_sections"][0].get("body"),
                                     "assets": [image for section in row["full_sections"]
                                                for image in section.get("assets", [])],
                                     "source": row["full_sections"][0].get("source")}
                                    for row in result["chapters"] if row.get("id")]
    return result


def pictures(root, assets, fallback=""):
    figures = []
    for image in items(assets):
        if isinstance(image, str):
            image = {"asset_id": image}
        uri = media_extract.to_data_uri(root, image["asset_id"])
        if not uri:
            continue
        caption = image.get("caption") or image["asset_id"]
        figures.append(f'<figure><button type="button" data-lightbox aria-label="放大原图">'
                       f'<img loading="lazy" src="{uri}" alt="{esc(caption)}"></button>'
                       f'<figcaption>{esc(caption)}<small>{esc(source(image) or fallback)}</small></figcaption></figure>')
    return "".join(figures)


def check_box(key):
    stable = sha256(text(key).encode()).hexdigest()[:16]
    return f'<label class="book-check"><input type="checkbox" data-check="{stable}">已吃透</label>'


def quiz(rows):
    return "".join(f'<details class="quiz"><summary>{esc(row.get("q"))}</summary>'
                   f'{paragraphs(row.get("a"))}<small>{esc(row.get("hint"))}</small>'
                   f'{check_box(row["q"])}</details>' for row in items(rows) if row.get("q"))


def must_memorize(points):
    return ("<h3>必背</h3>" + bullets(points) + check_box("必背")) if points else ""


def section_content(root, section, *, brief=False):
    answer = "" if brief else paragraphs(section.get("body")) + bullets(section.get("bullets"))
    formulas = "".join(f'<div class="formula"><small>核心公式</small>{esc(value)}</div>' for value in items(section.get("formulas")))
    warn = f'<div class="warn">{paragraphs(section["warn"])}</div>' if section.get("warn") else ""
    attribution = source(section)
    return (f'<article><div class="point-title"><h3>{esc(section.get("heading"))}</h3>{book_interaction.ASK_BUTTON}</div>{answer}{formulas}{warn}'
            f'{pictures(root, section.get("assets"), attribution)}<small class="origin">{esc(attribution)}</small></article>')


def chapter_content(root, row, variant):
    sections = items(row.get("full_sections"))
    if variant == "cram":
        points = row.get("cram_points")
        highlighted = [section for section in sections if section.get("origin") == "teacher"
                       or section.get("priority") is True]
        if points or row.get("priority"):
            highlighted = sections
        teacher_images = [image for section in sections for image in items(section.get("assets"))
                          if isinstance(image, dict) and image.get("origin") == "teacher"]
        if teacher_images and not highlighted:
            highlighted = [{"heading": "老师点名原图", "assets": teacher_images}]
        if not (points or highlighted or row.get("one_sentence") or row.get("must_memorize") or sections):
            return ""
        return (must_memorize(points or row.get("must_memorize") or row.get("one_sentence")) +
                "".join(section_content(root, section, brief=section.get("origin") != "teacher")
                        for section in highlighted if section.get("assets") or section.get("origin") == "teacher") +
                (paragraphs(sections[0].get("body")) if sections and not (points or highlighted) else "") +
                paragraphs(row.get("one_sentence"), "简答先记这句：") + quiz(row.get("quizzes")))
    lead = ""
    if variant == "zero":
        lead = ('<div class="intuition"><h3>先懂这个</h3>' + paragraphs(row.get("intuition")) + "</div>"
                if row.get("intuition") else "")
    lead += must_memorize(row.get("must_memorize"))
    return lead + "".join(section_content(root, section) for section in sections) + quiz(row.get("quizzes"))


def exam_table(rows):
    if not rows:
        return ""
    labels = ("教材考点", "真题考法", "必记结论")
    body = []
    for row in items(rows):
        point = (f'<strong class="pattern-badge">{esc(row["freq_badge"])}</strong>'
                 if row.get("freq_badge") else "") + esc(row.get("point"))
        fields = (point, esc(row.get("exam_pattern")), esc(row.get("must_remember")))
        body.append("<tr>" + "".join(f'<td data-label="{label}"><div>{value}</div></td>'
                                     for label, value in zip(labels, fields)) + "</tr>")
    headers = "".join(f'<th scope="col">{label}</th>' for label in labels)
    return (f'<div class="table-wrap"><table class="exam-table"><thead><tr>{headers}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div>')


def matrix_content(data, state):
    stats = data.get("exam_stats")
    if not isinstance(stats, dict) or not stats:
        if state.get("past_exam_count"):
            note = f'往年卷子已经放进来 {state["past_exam_count"]} 份，等分值整理好，这里就能看到各章重点。'
        else:
            note = review_ui.NO_EXAMS
        return (f'<div class="exam-notice"><p>{note}</p>'
                '<small>可用 <code>ingest-file --doc-role past_exam</code> 登记真题原件。</small></div>')
    rows = []
    for key, row in review_ui.exam_matrix(data).items():
        tier = row.get("tier") if row.get("tier") in review_ui.TIERS else ""
        rows.append(
            f'<tr class="tier-row-{tier}">'
            f'<td data-label="章节编号"><div>{esc(key)}</div></td>'
            f'<td data-label="章节"><div>{esc(row.get("title"))}</div></td>'
            f'<td data-label="重要度"><div>{review_ui.tier_badge({**row, "score_range": None})}</div></td>'
            f'<td data-label="分值区间"><div>{esc(row.get("score_range"))}</div></td>'
            f'<td data-label="典型考点"><div>{esc(row.get("typical_points"))}</div></td></tr>'
        )
    headlines = paragraphs(stats.get("summary_headline"))
    papers = stats.get("paper_count")
    if isinstance(papers, int) and not isinstance(papers, bool) and papers >= 0:
        headlines += f'<small>根据 {papers} 套历年真题整理</small>'
    columns = "".join(f'<th scope="col">{label}</th>' for label in
                      ("章节编号", "章节", "重要度", "分值区间", "典型考点"))
    return (headlines + f'<div class="table-wrap" tabindex="0"><table class="exam-matrix"><thead>'
            f'<tr>{columns}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')


def cross_link_cards(data, anchors):
    cards = []
    for row in items(data.get("cross_links")):
        chips = "".join(f'<a class="cross-chapter" href="#{esc(key)}">{esc(key)}</a>' if key in anchors
                        else f'<span class="cross-chapter">{esc(key)}</span>'
                        for key in items(row.get("involved_chapters")) if isinstance(key, str))
        chain = (f'<div class="formula"><small>核心公式</small>{esc(row["formula_chain"])}</div>'
                 if row.get("formula_chain") else "")
        cards.append(f'<article class="cross-card"><h3>{esc(row.get("title"))}</h3>{chips}{chain}'
                     f'{paragraphs(row.get("trap_tip"))}</article>')
    return "".join(cards)


def render(root, data, variant, state=None):
    data = source_refs.presentation(data, source_refs.materials_at(root))
    state = state or {}
    course, sections = data.get("course") or root.name, []
    title = f"{course} · {VARIANTS[variant]}"
    chapter_pairs = list(review_ui.chapter_ids(data))
    matrix = review_ui.exam_matrix(data)

    def add(name, markup, anchor=None, *, memory="", tier=None):
        sections.append((anchor or f"book-part-{len(sections) + 1}", name, markup, text(memory)[:640], tier))

    if variant in ("full", "cram"):
        add("历年真题怎么考", matrix_content(data, state), "exam-matrix")
        cross = cross_link_cards(data, {anchor for _, anchor in chapter_pairs})
        if cross:
            add("哪几章常放在一起考", cross, "cross-links")
    if variant == "zero":
        intro = data.get("intuition_intro") or {}
        add(intro.get("title") or "0　开始之前：建立学科直觉与主线",
            bullets(intro.get("main_lines")) + bullets(intro.get("overview_points"))
            + paragraphs(intro.get("route_tips"), "先学什么："))
    if variant == "concepts":
        for index, group in enumerate(items(data.get("concept_groups")), 1):
            content = (bullets(group.get("terms")) + paragraphs(group.get("answer"))
                       + section_content(root, {**group, "formulas": group.get("formula")}))
            related = next((row for row, anchor in chapter_pairs
                            if group.get("unit_id") and group["unit_id"] in (row.get("unit_id"), anchor)), None)
            add(f'{index}. {text(group.get("title"))}', content,
                memory=(related or {}).get("must_memorize") or group.get("answer"))
        if not any(group.get("assets") for group in items(data.get("concept_groups"))):
            figures = "".join(pictures(root, section.get("assets"), source(section))
                              for row in items(data.get("chapters")) for section in items(row.get("full_sections")))
            if figures:
                add("概念配图", figures)
        checks = "".join(quiz(row.get("quizzes")) for row in items(data.get("chapters")))
        if checks:
            add("概念自测", checks)
    else:
        for row, anchor in chapter_pairs:
            evidence = matrix.get(anchor) or matrix.get(row.get("unit_id"), {})
            rendered = chapter_content(root, row, variant)
            tier = evidence.get("tier")
            if variant in ("full", "cram"):
                if not rendered and state.get("pruning_active") and tier in ("never", "low"):
                    rendered = chapter_content(root, row, "full")
                rendered = exam_table(row.get("exam_table")) + rendered
            if rendered or variant == "full":
                content = review_ui.tier_badge(evidence) + rendered
                content = review_ui.prune(content, tier, state)
                memory = row.get("must_memorize") or row.get("cram_points") or row.get("one_sentence")
                if not memory:
                    memory = [section.get("body") for section in items(row.get("full_sections")) if section.get("body")]
                add(row.get("title") or anchor, content, anchor, memory=memory, tier=tier)
    if variant in ("zero", "full") and data.get("cross_summary"):
        add("考前串联", bullets(data["cross_summary"]))
    if data.get("quick_list"):
        add("速记清单", bullets(data["quick_list"]))
    if data.get("conflicts"):
        conflicts = "".join(f'<article class="warn"><h3>{esc(row.get("topic"))}</h3>'
                            f'{paragraphs(row.get("slide_view"), "课件：")}'
                            f'{paragraphs(row.get("book_view"), "教材：")}'
                            f'{paragraphs(row.get("exam_advice"), "考试时这样写：")}</article>'
                            for row in items(data["conflicts"]))
        add("教材与课件答案冲突提醒", conflicts)
    if variant == "full" and data.get("templates"):
        add("简答答题模板", "".join(f'<h3>{esc(row.get("title"))}</h3>{bullets(row.get("steps"))}'
                                    for row in items(data["templates"])))
    if not sections:
        add("复习范围", "<p>当前课程暂无已登记的重点或概念。请按学习大纲核对原件。</p>")
    toc = "".join(f'<a href="#{esc(anchor)}">{esc(name)}</a>' for anchor, name, *_ in sections)
    anchors = {anchor for _, anchor in chapter_pairs}
    main = "".join(f'<section class="book-section" id="{esc(anchor)}" data-book-chapter data-memory="{esc(memory)}"'
                   f' data-low="{str(tier in ("low", "never")).lower()}"'
                   f'{" data-review-chapter" if anchor in anchors else ""}>'
                   f'<div class="chapter-title"><h2>{esc(name)}</h2>{book_interaction.ASK_BUTTON}</div>'
                   f'{markup}</section>' for anchor, name, markup, memory, tier in sections)
    body = (f'<div class="wrap"><nav><details open><summary>复习目录</summary>'
            f'<div class="toc-index">{toc}</div></details></nav>'
            f'<main data-countdown="{str(bool(state.get("pruning_active"))).lower()}"><header><div class="book-heading">'
            f'<h1 data-course="{esc(course)}" data-variant="{variant}">{esc(title)}</h1><button id="theme" data-icon data-standalone '
            f'type="button" aria-label="切换黑夜模式">☾</button></div>{review_ui.countdown(state, standalone=True)}'
            f'<div class="book-meta" data-standalone>{paragraphs(data.get("subtitle"))}'
            f'<small>{esc(data.get("source_note"))}</small></div>{book_interaction.CONTROLS}</header>'
            f'{main}</main></div>{LIGHTBOX}{book_interaction.drawer()}')
    return page_html(f"{review_ui.PRODUCT} · {title}", body, BASE_CSS + BOOK_CSS + book_interaction.CSS, BOOK_JS + book_interaction.JS)


def output_books(workspace, write, data, selected, state):
    folder = workspace.root / "导读" / "复习套书"
    files = []
    for key in selected:
        target = folder / (VARIANTS[key] + ".html")
        write(target, render(workspace.root, data, key, state))
        files.append(str(target))
    return files


def refresh(workspace, write, state):
    folder = workspace.root / "导读" / "复习套书"
    selected = [key for key, name in VARIANTS.items() if (folder / (name + ".html")).is_file()]
    if selected:
        data = review_ui.snapshot(workspace.root)
        if not data and state.get("units") is None:
            return
        output_books(workspace, write, data or automatic(workspace), selected, state)


def selected_variants(variants):
    selected = list(dict.fromkeys(key.strip() for key in variants.split(","))) if variants else list(VARIANTS)
    if any(key not in VARIANTS for key in selected):
        raise ValueError("variants 必须选自 zero,full,concepts,cram")
    return selected


def build(workspace, write, input_path=None, variants=None):
    selected = selected_variants(variants)
    data = load_input(input_path) if input_path else automatic(workspace)
    state = workspace.status()
    files = output_books(workspace, write, data, selected, state)
    if input_path:
        write(workspace.root / review_ui.SNAPSHOT, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        if state.get("units") is not None:
            workspace.studio()
    return {"files": files}
