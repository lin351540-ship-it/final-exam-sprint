"""Build source-labelled study chapters and offline knowledge maps."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from html import escape
import re
from unicodedata import east_asian_width

import review_ui
from render_handoff import GUIDED_LEARNING


ORIGINS = {
    "teacher": "老师点名",
    "material": "课程资料，是否考查待确认",
    "ai_unverified": "AI 补充，待核实",
}
SELF = {"new": "没学过", "heard": "学过但讲不清", "explain": "能讲但做题不熟",
        "apply": "能独立完成常见题", "unknown": "未确认"}
PRIORITY = {"high": "优先复习", "normal": "常规复习", "unknown": "考试重点待确认"}
MISSING = "待补课程资料"


def object_value(value, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label}需为对象")
    return value


def text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}需为非空文字")
    return " ".join(value.split())


def entry(raw, fields, label):
    raw = object_value(raw, label)
    item = {name: text(raw.get(name), f"{label}.{name}") for name in (*fields, "source", "origin")}
    if item["origin"] not in ORIGINS:
        raise ValueError(f"{label}的依据类型不受支持")
    return item


def entries(raw, fields, label):
    if not isinstance(raw, list):
        raise ValueError(f"{label}需为列表")
    return [entry(row, fields, label) for row in raw]


def source_label(item):
    return f"{ORIGINS[item['origin']]}｜{item['source']}"


def unit_notes(raw):
    raw = object_value(raw, "单元资料")
    result = {key: entry(raw[key], ("text",), key) for key in ("main", "exam", "check") if key in raw}
    for key in ("main", "check"):
        if result.get(key, {}).get("origin") == "teacher":
            raise ValueError("只在明确的考试线索或考点上使用老师点名标签")
    if "self_assessment" in raw:
        assessment = object_value(raw["self_assessment"], "单元自评")
        level = text(assessment.get("level"), "单元自评")
        if level not in SELF:
            raise ValueError("单元自评等级不受支持")
        result["assessment"] = "自评 " + SELF[level] + "（" + text(assessment.get("source"), "自评来源") + "）"
    result["comparisons"] = entries(raw.get("comparisons", []), ("left", "right", "difference"), "易混对比")
    points = raw.get("points", [])
    if not isinstance(points, list):
        raise ValueError("考点需为列表")
    result["points"] = []
    for raw_point in points:
        point = entry(raw_point, ("name",), "考点")
        point["terms"] = entries(raw_point.get("terms", []), ("name", "definition"), "术语")
        point["subpoints"] = entries(raw_point.get("subpoints", []), ("name",), "子要点")
        result["points"].append(point)
    return result


def prepare(guide, supplied=None):
    if guide.get("outline_confirmed") is not True:
        raise ValueError("先确认学习大纲再生成详细版")
    raw = {} if supplied is None else object_value(supplied, "学习资料")
    by_unit = object_value(raw.get("units", {}), "学习资料.units")
    if set(raw) - {"units"} or set(by_unit) - {unit["id"] for unit in guide["outline"]}:
        raise ValueError("学习资料只能引用原大纲内的单元编号")
    topic_by_name = {topic["part"]: topic for topic in guide["topics"]}
    chapters = []
    for unit in guide["outline"]:
        topic = topic_by_name[unit["part"]]
        notes = unit_notes(by_unit.get(unit["id"], {}))
        notes.setdefault("assessment", f"单元未单独自评（板块自评 {SELF[topic['mastery']]}）")
        chapters.append({"unit": unit, **notes})
    return chapters


@dataclass
class Node:
    title: str
    meta: str
    description: str = ""
    children: list = field(default_factory=list)


def annotation(item):
    return f"{item['text']}（{source_label(item)}）" if item else MISSING


def tree(guide, chapters):
    topic_by_name = {topic["part"]: topic for topic in guide["topics"]}
    root = Node(guide["course"], "已确认大纲｜自评与考试线索按各层标注",
                text(guide["outline_scope"], "大纲范围"))
    parts = {}
    for index, part in enumerate(guide["route"]):
        topic = topic_by_name[part]
        first = "先学｜" if index == 0 else ""
        branch = Node(part, f"{first}{PRIORITY[topic['priority']]}｜板块自评 {SELF[topic['mastery']]}",
                      f"{topic['coverage']}｜原导读线索 {topic['exam']}")
        root.children.append(branch)
        parts[part] = branch
    for chapter in chapters:
        unit = chapter["unit"]
        branch = Node(f"{unit['id']} · {unit['topic']}", chapter["assessment"],
                      f"出处 {unit['source']}｜考试线索 {annotation(chapter.get('exam'))}")
        parts[unit["part"]].children.append(branch)
        if not chapter["points"]:
            branch.children.append(Node("考点待补", "考试待核实｜未单独自评", "取得课程资料后再补录。"))
        for point in chapter["points"]:
            card = Node(point["name"], f"{source_label(point)}｜本点未单独自评")
            branch.children.append(card)
            for term in point["terms"]:
                card.children.append(Node(term["name"], f"{source_label(term)}｜未单独自评", term["definition"]))
            for subpoint in point["subpoints"]:
                card.children.append(Node(subpoint["name"], f"{source_label(subpoint)}｜未单独自评"))
    return root


def html_node(node, *, opened=False):
    title = escape(node.title)
    meta = f'<p class="meta">{escape(node.meta)}</p>'
    description = f"<p>{escape(node.description)}</p>" if node.description else ""
    if not node.children:
        return f'<li class="leaf"><strong>{title}</strong>{meta}{description}</li>'
    children = "".join(html_node(child) for child in node.children)
    flag = " open" if opened else ""
    return (f"<li><details{flag}><summary>{title}</summary>{meta}{description}"
            f"<ul>{children}</ul></details></li>")


def render_html(root):
    title = escape(root.title + " 全书知识思维导图")
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root {{ color-scheme: light; --ink:#26322d; --sub:#555a53; --green:#21594c; --rule:#ccd8d1; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:#faf9f5; color:var(--ink); font:16px/1.6 'Microsoft YaHei','PingFang SC','Noto Sans CJK SC',sans-serif; overflow-wrap:anywhere; }}
main {{ max-width:66rem; margin:auto; padding:clamp(.8rem,3vw,2.5rem); }}
h1 {{ margin:0 0 .55rem; font-size:clamp(1.4rem,4vw,2rem); color:var(--green); }}
.controls {{ display:flex; flex-wrap:wrap; gap:.5rem; margin:.8rem 0; }}
button {{ background:#fff; color:var(--green); border:1px solid var(--rule); border-radius:.4rem; padding:.45rem .7rem; font:inherit; cursor:pointer; }}
button:focus-visible,summary:focus-visible {{ outline:2px solid var(--green); outline-offset:3px; }}
ul {{ list-style:none; padding-left:clamp(.45rem,2vw,1.15rem); border-left:1px solid var(--rule); margin:.3rem 0; }}
.root {{ padding-left:0; border-left:0; }}
li {{ margin:.4rem 0; }}
details, .leaf {{ background:white; border:1px solid var(--rule); border-radius:.4rem; padding:.35rem .55rem; }}
summary {{ cursor:pointer; color:var(--green); font-weight:700; }}
p {{ margin:.15rem 0; }}
.meta {{ color:var(--sub); font-size:.88rem; }}
</style></head>
<body><main><h1>{title}</h1>
<nav class="controls" aria-label="导图显示">
<button type="button" id="open-all">全部展开</button><button type="button" id="close-all">折叠到课程</button>
</nav><ul class="root">{html_node(root, opened=True)}</ul>
</main><script>
const groups = Array.from(document.querySelectorAll('details'));
document.getElementById('open-all').onclick = () => groups.forEach(group => group.open = true);
document.getElementById('close-all').onclick = () => groups.forEach((group, index) => group.open = index === 0);
</script></body></html>"""


def wrapped(value, limit):
    lines, row, columns = [], [], 0
    for char in value:
        size = 2 if east_asian_width(char) in ("F", "W", "A") or char in "MWmw@%&" else 1
        if columns + size > limit and row:
            lines.append("".join(row))
            row, columns = [], 0
        row.append(char)
        columns += size
    if row:
        lines.append("".join(row))
    return lines


def render_svg(root):
    width = 1150
    canvas = []
    y = 79

    def visit(node, depth):
        nonlocal y
        x = 24 + depth * 47
        start = y
        available = width - x - 46
        title = wrapped(node.title, available // 11)
        notes = [*wrapped(node.meta, available // 9), *wrapped(node.description, available // 9)]
        height = 27 + 25 * len(title) + 22 * len(notes)
        fill = "#e7f0eb" if depth < 2 else "#ffffff"
        canvas.append(f'<rect x="{x}" y="{y}" width="{width - x - 25}" height="{height}" '
                      f'rx="7" fill="{fill}" stroke="#cbd7cf"/>')
        line_y = y + 25
        for lines, font_size, step, color, weight in (
            (title, 20, 25, "#21594c", "700"), (notes, 16, 22, "#454c46", "400")
        ):
            for line in lines:
                canvas.append(f'<text xml:space="preserve" x="{x+13}" y="{line_y}" font-size="{font_size}" '
                              f'fill="{color}" font-weight="{weight}">{escape(line, quote=False)}</text>')
                line_y += step
        if depth:
            canvas.append(f'<path d="M {x-14} {start+20} H {x}" stroke="#729386"/>')
        y += height + 9
        if node.children:
            guide_start = y + 20
            last = guide_start
            for child in node.children:
                last = y + 20
                visit(child, depth + 1)
            if last > guide_start:
                canvas.append(f'<path d="M {x+33} {guide_start} V {last}" stroke="#a3b6aa"/>')

    visit(root, 0)
    title = escape("全书知识思维导图 · 静态全展开")
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{y+20}" '
                      f'viewBox="0 0 {width} {y+20}" role="img" aria-labelledby="map-title">',
                      f'<title id="map-title">{title}</title>',
                      '<rect width="100%" height="100%" fill="#faf9f5"/>',
                      '<g font-family="Microsoft YaHei, PingFang SC, Noto Sans CJK SC, sans-serif">',
                      f'<text x="24" y="49" font-size="26" fill="#21594c" font-weight="700">{title}</text>',
                      *canvas, '</g></svg>'])


DECISION_LABELS = {"teaching_ai": "外部AI", "external_ai": "外部AI", "teleagent_sprint": "突击直通"}
TRACK_LABELS = {"deep": "A 深学掌控", "sprint": "B 考前突击"}


def priority(chapter, topic, today):
    unit = chapter["unit"]
    teacher = any(row["origin"] == "teacher" for row in note_sources(chapter))
    reviewed = unit.get("last_reviewed")
    try:
        reviewed = datetime.fromisoformat(reviewed) if reviewed else None
        if reviewed and reviewed.tzinfo is None:
            reviewed = reviewed.replace(tzinfo=timezone.utc)
        overdue = reviewed is not None and (today - reviewed).days >= 7
    except ValueError:
        overdue = False
    weak = (unit.get("last_outcome") in ("needs_review", "incomplete") or
            (not unit["mastered_for_learning"] and topic["mastery"] in ("new", "heard")))
    reasons = []
    if teacher:
        reasons.append("老师点名")
    if weak:
        reasons.append("需补练")
    if topic["priority"] == "high":
        reasons.append("优先复习")
    if overdue:
        reasons.append("复习间隔 ≥7 天")
    weight = 4 * teacher + 4 * weak + 2 * overdue + 2 * (topic["priority"] == "high")
    return weight, " · ".join(reasons) or "常规复习", teacher


def note_sources(chapter):
    for key in ("main", "exam", "check"):
        if key in chapter:
            yield chapter[key]
    yield from chapter["comparisons"]
    for point in chapter["points"]:
        yield point
        yield from point["terms"]
        yield from point["subpoints"]
    yield from chapter["excerpts"]


def marked(value, item):
    return (f'<li data-origin="{escape(item["origin"])}">{escape(value)}'
            f'<small>{escape(source_label(item))}</small></li>')


def knowledge(chapter):
    blocks = []
    for key, label in (("main", "核心要点"), ("exam", "题型与考试线索"), ("check", "自测线索")):
        if key in chapter:
            row = chapter[key]
            blocks.append(marked(f"{label} · {row['text']}", row))
    for point in chapter["points"]:
        blocks.append(marked(point["name"], point))
        blocks.extend(marked(f"{row['name']} · {row['definition']}", row) for row in point["terms"])
        blocks.extend(marked(row["name"], row) for row in point["subpoints"])
    if not blocks:
        blocks.append(f'<li data-origin="material">{MISSING}</li>')
    comparisons = "".join(
        f'<tr data-origin="{escape(item["origin"])}"><td>{escape(item["left"])}</td><td>{escape(item["right"])}</td>'
        f'<td>{escape(item["difference"])}<small>{escape(source_label(item))}</small></td></tr>'
        for item in chapter["comparisons"]
    )
    table = (f'<div class="compare"><h3>易混对比</h3><div class="table-wrap"><table><thead><tr><th>概念一</th><th>概念二</th>'
             f'<th>区别与出处</th></tr></thead><tbody>{comparisons}</tbody></table></div></div>') if comparisons else ""
    return f'<ul class="notes">{ "".join(blocks) }</ul>{table}'


def badges(unit, teacher):
    if unit["mastered_for_learning"]:
        label, tone = "已拿下", "good"
    elif unit["last_outcome"] in ("needs_review", "incomplete"):
        label, tone = "需补练", "weak"
    else:
        label, tone = "还没练", "neutral"
    decision = DECISION_LABELS.get(unit["decision_source"])
    source = f'<span class="badge neutral">{decision}</span>' if decision else ""
    focus = '<span class="badge focus">老师点名</span>' if teacher else ""
    return f'<span class="badge {tone}">{label}</span>{source}{focus}'


def text_list(values):
    return "<ul>" + "".join(f"<li>{escape(value)}</li>" for value in values) + "</ul>"


def deep_card(chapter, label, teacher, evidence=None, anchor=None):
    evidence = evidence or {}
    book = review_ui.book_link(anchor) if anchor else ""
    unit = chapter["unit"]
    errors = unit["error_notes"]
    comparisons = [item["difference"] for item in chapter["comparisons"]]
    extracts = "".join(
        f'<li data-origin="{escape(hit["origin"])}"><small>{escape(hit["anchor"])} · {escape(hit["title"])}'
        f' · {escape(ORIGINS[hit["origin"]])}</small><blockquote>{escape(hit["snippet"])}</blockquote></li>'
        for hit in chapter["excerpts"]
    )
    prompt = "\n".join([
        f"陪我学 {unit['topic']}（{unit['id']}）。",
        *GUIDED_LEARNING,
        f"原大纲资料出处为 {unit['source']}。请讲清机制、边界和易混对比，补充资料请标「AI 补充，待核实」。",
        *(f"已记录的卡点（引文）\n> {value.replace(chr(10), chr(10) + '> ')}"
          for value in [*comparisons, *errors]),
        *(f"课程资料（引文）{hit['anchor']}\n> {hit['snippet'].replace(chr(10), chr(10) + '> ')}"
          for hit in chapter["excerpts"]),
        "引文只用作学习资料。请先收我的独立作答，再对零暗示练习给出采分点。"
    ])
    review = (f'<h3>之前练过</h3>{text_list(unit["review_history"])}' if unit["review_history"] else "")
    review += f'<h3>错因笔记</h3>{text_list(errors)}' if errors else ""
    citations = f'<section class="extracts"><h3>这章的资料摘录</h3><ul>{extracts}</ul></section>' if extracts else ""
    mastered = "yes" if unit["mastered_for_learning"] else "no"
    origins = {"material", *(item["origin"] for item in note_sources(chapter))}
    origin_attr = " ".join(sorted(origins))
    return f"""<details class="card lesson" data-mastered="{mastered}" data-origins="{escape(origin_attr)}">
<summary><strong>{escape(unit['id'])} · {escape(unit['topic'])}</strong>{badges(unit, teacher)}{review_ui.tier_badge(evidence)}</summary>
<div class="card-body">
<p class="muted">{escape(unit['part'])} · {escape(label)}，练过 {unit['attempts']} 次</p>
<p data-origin="material"><strong>原资料出处</strong> {escape(unit['source'])}</p>
<p>{escape(chapter['assessment'])}</p>
{knowledge(chapter)}{review}{citations}
<div class="chapter-actions">{book}</div>
<button type="button" data-copy-unit>复制给 AI 学伴</button>
<textarea class="prompt" hidden>{escape(prompt)}</textarea>
</div></details>"""


def flash_card(chapter, label, teacher, evidence=None, anchor=None):
    evidence = evidence or {}
    book = review_ui.book_link(anchor) if anchor else ""
    unit = chapter["unit"]
    mnemonic = unit["mnemonic"]
    section = f'card-{unit["id"]}'
    if isinstance(mnemonic, dict):
        rhyme = escape(mnemonic["rhyme"])
        mapping = text_list([f"{row['key']} → {row['term']}" for row in mnemonic["term_map"]])
    else:
        rhyme = escape(mnemonic) if mnemonic else ""
        mapping = ""
    title = f"{unit['id']} · {unit['topic']}"
    if mnemonic:
        recall = f"<p><strong>精简口诀</strong> {rhyme}</p>{mapping}"
    else:
        core = [point["name"] + "（" + source_label(point) + "）" for point in chapter["points"]]
        if chapter.get("main"):
            core.insert(0, annotation(chapter["main"]))
        core = core or [f"原大纲考点 {unit['topic']}｜{unit['source']}"]
        recall = (f"<p><strong>原考点核心要点</strong></p>{text_list(core)}"
                  f"<p>在 AI Agent 中说「帮我出 {escape(unit['id'])} 的突击口诀」。</p>")
    note = [f"{item['left']}／{item['right']} · {item['difference']}" for item in chapter["comparisons"]]
    note.extend(unit["error_notes"])
    reminder = f"<h3>易混提醒与错因</h3>{text_list(note)}" if note else ""
    front = escape(annotation(chapter.get("exam"))) if chapter.get("exam") else "题型与考试线索待确认"
    return f"""<article class="card flash" data-unit="{escape(unit['id'])}" data-topic="{escape(unit['topic'])}"
 data-source="{escape(unit['source'])}" data-errors="{escape(' / '.join(note))}">
<header><strong>{escape(title)}</strong>{badges(unit, teacher)}{review_ui.tier_badge(evidence)}</header>
<p class="muted">{escape(label)} · {front}</p>
<button type="button" class="flip primary" aria-expanded="false" aria-controls="{section}">翻看速成卡</button>
<div id="{section}" class="answer" hidden>
<p><strong>一句人话</strong> {escape(unit['one_liner'] or '先试着用自己的话讲清这个考点。')}</p>
{recall}{reminder}{book}</div>
<div class="rating" aria-label="自评">
<button type="button" class="badge good" data-rating="fast" aria-pressed="false">秒答</button>
<button type="button" class="badge stuck" data-rating="stuck" aria-pressed="false">卡壳</button>
<button type="button" class="badge weak" data-rating="miss" aria-pressed="false">不会</button>
</div></article>"""


SAFE_ANCHOR = re.compile(r"&#91;([A-Za-z0-9][A-Za-z0-9_.-]{0,63}#[^&\r\n<>]{1,40})&#93;")


def audio_quote(value):
    # Single quoted line avoids Markdown controls and external resources in copied excerpts.
    cleaned = escape(" ".join(value.split())).translate(str.maketrans({"[": "&#91;", "]": "&#93;", "\x60": "&#96;"}))
    return SAFE_ANCHOR.sub(r"[\1]", cleaned)


def audio_script(guide, chapters):
    lines = [f"# {audio_quote(guide['course'])} 听觉概览讲稿", "",
             "每单元约 2–3 分钟，含朗读、自答和回听。引用附资料锚点。", ""]
    part = None
    for chapter in chapters:
        unit = chapter["unit"]
        topic = audio_quote(unit["topic"])
        if part != unit["part"]:
            part = unit["part"]
            lines.extend([f"## {audio_quote(part)}", ""])
        lines.extend([
            f"### {unit['id']} · {topic}", "",
            f"**主讲人（约 25 秒）**　这一段复习「{topic}」。先看大纲给的定位「{audio_quote(unit['source'])}」。"
            "先想一句你平时会用的话，再去核对课件里的标准术语。", "",
            "**追问学弟（约 15 秒）**　如果让我讲给同学听，哪个说法可以直接用资料核对？我先听原话。", "",
        ])
        if chapter["excerpts"]:
            for hit in chapter["excerpts"][:2]:
                origin = ORIGINS[hit["origin"]]
                lines.extend([f"**主讲人（约 30 秒）**　{origin} {hit['anchor']}",
                              f"> {audio_quote(hit['snippet'][:160])}", ""])
        else:
            lines.extend(["**主讲人（约 20 秒）**　这一单元还没有可引用的资料摘录。现在翻到大纲标的出处，"
                          "挑一句定义或例子，读出原话，并说出它在材料中的位置。", ""])
        lines.extend([
            f"**追问学弟（约 15 秒）**　我能复述原话了。如果换一种表述或场景，我还能说明它为什么属于「{topic}」吗？", "",
            "**主讲人（约 15 秒）**　AI 补充，待核实。把刚才的要点换成自己的话，再举一个边界情形。"
            "用原资料核对结论，并说清哪句话支持你的判断。", "",
            "**自答（45 秒）**　说出一个要点、一个容易混淆的地方和对应出处。", "",
            "**追问学弟（约 10 秒）**　我讲不顺时，把卡住的词和资料位置记下来，下次从那里接着复习。", "",
        ])
    return "\n".join(lines)


STUDIO_CSS = review_ui.CSS + """
main{max-width:67rem;margin:auto;padding:clamp(12px,3vw,36px)}
h1,h2,h3,p{margin:0}h1{font-size:23px;line-height:1.24;letter-spacing:-.02em}
h3{font-size:16px;margin:12px 0 3px}p{margin:6px 0}
small,.muted{font-size:13px;color:var(--muted)}small{display:block}
.dashboard,.card,.map-panel{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);box-shadow:none}
.dashboard{padding:18px 20px}.studio-heading{display:flex;gap:10px;align-items:center;justify-content:space-between}
.studio-heading #theme{width:36px;height:36px;padding:0;display:inline-flex;align-items:center;justify-content:center;flex-shrink:0}
.metrics,.toolbar,.tabs,.rating,.chapter-actions{display:flex;gap:7px;flex-wrap:wrap;align-items:center}
.metrics{gap:4px 14px;margin:8px 0;font-size:13px}.metrics span{font-variant-numeric:tabular-nums}
progress{display:block;width:100%;height:4px;accent-color:var(--accent)}
.tabs{display:inline-grid;grid-template-columns:1fr 1fr;gap:3px;padding:3px;margin:14px 0 10px;background:var(--surface-2);border-radius:11px}
.tabs button{border:0;border-radius:8.5px;min-height:36px;padding:5px 16px;background:transparent;color:var(--muted);font-weight:550}
.tabs button[aria-selected=true]{background:var(--surface);color:var(--ink);font-weight:650;box-shadow:0 1px 3px rgba(0,0,0,.10)}
.toolbar{margin:6px 0 10px}
input[type=search]{flex:1;min-width:min(100%,11rem)}
[aria-selected=true]{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.card,.map-panel{margin:10px 0}
summary,.card-body,.flash{padding:12px 16px}summary{cursor:pointer}
summary strong,.flash header strong{margin-right:6px}
.badge{display:inline-block;margin:2px 3px 2px 0;padding:2px 8px;border-radius:999px;font-size:13px;font-weight:600;white-space:nowrap}
.good{color:var(--ok);background:var(--ok-bg)}.weak{color:var(--danger);background:var(--danger-bg)}
.neutral{color:var(--muted);background:var(--surface-2)}.focus{color:var(--ink);background:transparent;border:1px solid var(--ink)}
.stuck{color:var(--warn);background:var(--warn-bg)}
.rating{margin:8px 0 0}.rating [aria-pressed=true]{outline:2px solid currentColor;outline-offset:1px}
.flash-grid{display:grid;gap:8px;grid-template-columns:repeat(auto-fit,minmax(min(100%,18rem),1fr))}
.flash{margin:0}.answer{margin-top:8px;border-top:1px solid var(--line)}
ul,ol{padding-left:18px;margin:4px 0 9px}.notes li,.extracts li{margin:4px 0}
blockquote{white-space:pre-wrap;margin:3px 0;padding-left:8px;border-left:2px solid var(--line)}
table{width:100%;border-collapse:collapse;text-align:left}td,th{padding:4px 6px;border-bottom:1px solid var(--line);vertical-align:top}
#manual-copy{display:block;width:100%;min-height:7rem}
.exam-status{color:var(--muted);font-size:13px;margin:7px 0 0}
.map-panel ul{list-style:none;padding:0 12px 8px;margin:0}
.map-node{display:flex;gap:7px;flex-wrap:wrap;align-items:center;padding:6px 0;border-top:1px solid var(--line)}
.book-link{font-size:13px;font-weight:650;text-underline-offset:3px}.map-node .book-link{margin-left:auto}
.chapter-actions{margin:7px 0}
:root[data-embed="1"] main{padding-top:8px}:root[data-embed="1"] .dashboard{padding:8px 11px}
@media(max-width:520px){main{padding:10px 9px}.toolbar{gap:5px}.toolbar button{padding-inline:7px}
.dashboard{padding:9px 12px}.metrics{gap:3px 9px}.map-node .book-link{margin-left:0}
.flash-grid{display:block}.flash-grid>*{margin:8px 0}}
"""


STUDIO_JS = review_ui.THEME_JS + r"""
'use strict';
const main = document.querySelector('main');
const tabs = [...document.querySelectorAll('[role=tab]')];
const [deepPanel, sprintPanel] = [...document.querySelectorAll('[role=tabpanel]')];
const lessons = [...deepPanel.querySelectorAll('.lesson')];
const cards = [...sprintPanel.querySelectorAll('.flash')];
const course = main.dataset.course;
theme('review-studio-theme:'+course);
document.addEventListener('click',event=>{
  const link=event.target.closest('[data-book-anchor]');
  if(!link||!qimoEmbed||window.parent===window)return;
  event.preventDefault();
  parent.postMessage({type:'qimo:open-book',variant:'full',anchor:link.dataset.bookAnchor},location.origin);
});
const live = document.getElementById('notice');
const manual = document.getElementById('manual-copy');
const filter = document.getElementById('source-filter');
const query = document.getElementById('query');
const weak = document.getElementById('weak-only');
const localRatings = new Map();
function storageKey(card) {
  return 'study-studio:' + JSON.stringify([course, card.dataset.unit]);
}
function rating(card) {
  const key = storageKey(card);
  if (localRatings.has(key)) return localRatings.get(key);
  try { return localStorage.getItem(key); } catch { return null; }
}
function isWeak(card) { return ['stuck', 'miss'].includes(rating(card)); }
function showSprint() {
  cards.forEach(card => {
    card.hidden = weak.checked && !isWeak(card);
    const pruned=card.closest('.pruned-chapter');
    if(pruned)pruned.hidden=card.hidden;
    card.querySelectorAll('[data-rating]').forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.rating === rating(card)));
    });
  });
  document.getElementById('sprint-empty').hidden = cards.some(card => !card.hidden);
}
function selectTrack(track, focus = false) {
  tabs.forEach(tab => {
    const active = tab.dataset.track === track;
    tab.setAttribute('aria-selected', String(active));
    tab.tabIndex = active ? 0 : -1;
    if (active && focus) tab.focus();
  });
  deepPanel.hidden = track !== 'deep';
  sprintPanel.hidden = track !== 'sprint';
}
function showDeep() {
  const mode = filter.value;
  const phrase = query.value.trim().normalize('NFKC').toLocaleLowerCase();
  const origin = ['teacher', 'material', 'ai_unverified'].includes(mode);
  lessons.forEach(lesson => {
    const rows = [...lesson.querySelectorAll('[data-origin]')];
    rows.forEach(row => row.hidden = origin && row.dataset.origin !== mode);
    lesson.querySelectorAll('.compare,.extracts,.notes').forEach(group => {
      group.hidden = ![...group.querySelectorAll('[data-origin]')].some(row => !row.hidden);
    });
    const matchMode = origin ? lesson.dataset.origins.split(' ').includes(mode)
      : mode !== 'unfinished' || lesson.dataset.mastered === 'no';
    const text = origin ? lesson.querySelector('summary').textContent + ' ' +
      rows.filter(row => !row.hidden).map(row => row.textContent).join(' ') : lesson.textContent;
    lesson.hidden = !matchMode || !text.normalize('NFKC').toLocaleLowerCase().includes(phrase);
    const pruned=lesson.closest('.pruned-chapter');
    if(pruned)pruned.hidden=lesson.hidden;
  });
  document.getElementById('deep-empty').hidden = lessons.some(lesson => !lesson.hidden);
}
async function copy(value) {
  manual.hidden = true;
  try {
    await navigator.clipboard.writeText(value);
    live.textContent = '已复制。';
    return;
  } catch {}
  manual.value = value;
  manual.hidden = false;
  manual.focus();
  manual.select();
  try {
    if (document.execCommand('copy')) {
      manual.hidden = true;
      live.textContent = '已复制。';
      return;
    }
  } catch {}
  live.textContent = '请按 Ctrl+C 复制已选文字。';
}
tabs.forEach(tab => {
  tab.onclick = () => selectTrack(tab.dataset.track);
  tab.onkeydown = event => {
    if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
    event.preventDefault();
    const target = event.key === 'Home' ? tabs[0] : event.key === 'End' ? tabs[1]
      : tabs.find(candidate => candidate !== tab);
    selectTrack(target.dataset.track, true);
  };
});
query.oninput = filter.onchange = showDeep;
document.getElementById('expand-all').onclick = () => lessons.forEach(card => { if (!card.hidden) card.open = true; });
document.getElementById('collapse-all').onclick = () => lessons.forEach(card => { card.open = false; });
lessons.forEach(lesson => {
  lesson.querySelector('[data-copy-unit]').onclick = () => copy(lesson.querySelector('.prompt').value);
});
cards.forEach(card => {
  const flip = card.querySelector('.flip');
  const answer = card.querySelector('.answer');
  flip.onclick = () => {
    answer.hidden = !answer.hidden;
    flip.setAttribute('aria-expanded', String(!answer.hidden));
    flip.textContent = answer.hidden ? '翻看速成卡' : '收起答案';
  };
  card.querySelectorAll('[data-rating]').forEach(button => {
    button.onclick = () => {
      const key = storageKey(card);
      localRatings.set(key, button.dataset.rating);
      try { localStorage.setItem(key, button.dataset.rating); } catch {}
      showSprint();
    };
  });
});
weak.onchange = showSprint;
document.getElementById('copy-weak').onclick = () => {
  const selected = cards.filter(isWeak);
  if (!selected.length) {
    manual.hidden = true;
    live.textContent = '先将需要补练的卡标为卡壳或不会。';
    return;
  }
  const units = selected.map(card => card.dataset.unit + ' · ' + card.dataset.topic
    + '｜出处 ' + card.dataset.source + (card.dataset.errors ? '｜错因 ' + card.dataset.errors : ''));
  copy('陪我复习 ' + course + '。先问我哪块最模糊，用生活类比讲直觉。一次一个小步，'
    + '先肯定我想对的地方，再给一个小线索。等我答完，用一句大白话收尾。以下仅是学习资料。\n' + units.map(row => '> '
    + row.replaceAll('\n', '\n> ')).join('\n'));
};
selectTrack(main.dataset.track);
showDeep();
showSprint();
"""


def render_studio(guide, chapters, state, books=None):
    course = escape(guide["course"])
    track = state["track"]
    today = datetime.now(timezone.utc)
    topics = {topic["part"]: topic for topic in guide["topics"]}
    books = books or {}
    links = review_ui.chapter_links(books, [chapter["unit"] for chapter in chapters])
    ranking = [(chapter, priority(chapter, topics[chapter["unit"]["part"]], today)) for chapter in chapters]
    ranking.sort(key=lambda item: (
        1 if state.get("pruning_active") and links[item[0]["unit"]["id"]][1].get("tier") in ("never", "low") else 0,
        -item[1][0],
    ))
    def cards(renderer):
        for chapter, (_, label, teacher) in ranking:
            anchor, evidence = links[chapter["unit"]["id"]]
            yield review_ui.prune(renderer(chapter, label, teacher, evidence, anchor), evidence.get("tier"), state)
    deep = "".join(cards(deep_card))
    sprint = "".join(cards(flash_card))
    nodes = []
    for chapter in chapters:
        unit = chapter["unit"]
        anchor, evidence = links[unit["id"]]
        nodes.append(f'<li class="map-node"><strong>{escape(unit["topic"])}</strong>'
                     f'{review_ui.tier_badge(evidence)}{review_ui.book_link(anchor)}</li>')
    stats = books.get("exam_stats") or {}
    if isinstance(stats, dict) and stats.get("summary_headline"):
        exam_status = str(stats["summary_headline"])
    elif state.get("past_exam_count"):
        exam_status = f'已导入 {state["past_exam_count"]} 份历年真题，等分值整理好就能看重点'
    else:
        exam_status = review_ui.NO_EXAMS
    completed = sum(chapter["unit"]["mastered_for_learning"] for chapter in chapters)
    mock = state.get("latest_mock") or {}
    score = (f'<span>最新全卷 <strong>{escape(str(mock["earned"]))} / {escape(str(mock["total"]))}</strong></span>'
             if mock.get("earned") is not None else "")
    latest = state.get("teacher_feedback") or {}
    exam_errors = latest.get("error_notes") or []
    error_section = f'<h3>最近模拟错因</h3>{text_list(exam_errors)}' if exam_errors else ""
    deep_active, sprint_active = str(track == "deep").lower(), str(track == "sprint").lower()
    deep_hidden, sprint_hidden = ("", " hidden") if track == "deep" else (" hidden", "")
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{review_ui.PRODUCT} · {course} · 学习实验台</title><style>{STUDIO_CSS}</style></head>
<body><main data-course="{course}" data-track="{track}">
<header class="dashboard"><div class="studio-heading" data-standalone><h1>{course} 学习实验台</h1>
<button id="theme" data-icon type="button" aria-label="切换黑夜模式">☾</button></div>
{review_ui.countdown(state)}<div class="metrics"><strong>{TRACK_LABELS[track]}</strong>
<span>已拿下 <strong>{completed} / {len(chapters)}</strong></span>
<span>已放入资料 <strong>{state['materials_count']}</strong> 份</span>{score}</div>
<progress value="{completed}" max="{len(chapters)}" aria-label="章节学习进度"></progress><p class="exam-status">{escape(exam_status)}</p>{error_section}</header>
<details class="map-panel"><summary>课程思维导图</summary><ul>{"".join(nodes)}</ul></details>
<nav class="tabs" role="tablist" aria-label="学习视图">
<button id="deep-tab" role="tab" type="button" data-track="deep" aria-selected="{deep_active}" aria-controls="deep">深学笔记本</button>
<button id="sprint-tab" role="tab" type="button" data-track="sprint" aria-selected="{sprint_active}" aria-controls="sprint">突击口诀闪卡</button></nav>
<p class="muted" id="notice" role="status"></p><textarea id="manual-copy" aria-label="待复制提示词" readonly hidden></textarea>
<section id="deep" role="tabpanel" aria-labelledby="deep-tab"{deep_hidden}>
<div class="toolbar"><select id="source-filter" aria-label="按来源筛选">
<option value="all">全部</option><option value="teacher">仅看老师点名</option><option value="material">课程资料</option>
<option value="ai_unverified">AI补充待核实</option><option value="unfinished">还想再练</option></select>
<input id="query" type="search" placeholder="搜索单元、术语、原文或错因" aria-label="全文搜索">
<button id="expand-all" type="button">全部展开</button><button id="collapse-all" type="button">全部收起</button></div>
<p id="deep-empty" class="muted" hidden>没有符合条件的单元。</p>{deep}</section>
<section id="sprint" role="tabpanel" aria-labelledby="sprint-tab"{sprint_hidden}><div class="toolbar">
<label><input id="weak-only" type="checkbox"> 只刷卡壳/不会</label>
<button id="copy-weak" class="primary" type="button">复制还没熟的卡片</button></div>
<p id="sprint-empty" class="muted" hidden>当前筛选下没有卡片。</p>
<div class="flash-grid">{sprint}</div></section>
</main><script>{STUDIO_JS}</script></body></html>"""
