"""Create the student-facing Word guide and its independent SVG image."""

import argparse
from html import escape
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from render_study_map import render_map
from learning_progress import baseline_label
from student_materials import annotation, source_label


WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
OFFICE_REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
TYPE_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
MASTERY_LABELS = {"new": "没学过", "heard": "学过但讲不清", "explain": "能讲但不熟练",
                  "apply": "能独立完成常见题", "unknown": "还不确定"}
PRIORITY_LABELS = {"high": "复习重点", "normal": "常规复习", "unknown": "考试重点待确认"}


def require_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be non-empty text")
    return value.strip()


def paragraph(value, *, size=22, color="272A25", bold=False, before=0, after=105,
              keep_next=False, page_before=False):
    weight = "<w:b/>" if bold else ""
    pagination = "<w:keepNext/>" if keep_next else ""
    if page_before:
        pagination += "<w:pageBreakBefore/>"
    return (
        f'<w:p><w:pPr>{pagination}<w:spacing w:before="{before}" w:after="{after}" '
        'w:line="286" w:lineRule="auto"/></w:pPr><w:r><w:rPr>'
        '<w:rFonts w:ascii="Microsoft YaHei" w:hAnsi="Microsoft YaHei" '
        'w:eastAsia="Microsoft YaHei"/>'
        f'{weight}<w:color w:val="{color}"/><w:sz w:val="{size}"/></w:rPr>'
        f'<w:t xml:space="preserve">{escape(value, quote=False)}</w:t></w:r></w:p>'
    )


def heading(value, *, page_before=False):
    return paragraph(value, size=28, color="21594C", bold=True, before=175, after=90,
                     keep_next=True, page_before=page_before)


def topic_table(rows, *, framework=False):
    widths = (1660, 2880, 5160) if framework else (1660, 2420, 5620)
    last_header = "你的起点与考试线索" if framework else "可能怎么考及练习方向"
    vertical_padding = 45 if framework else 85
    return table(("课程板块", "主要内容", last_header), widths, rows, vertical_padding)


def table(headers, widths, rows, vertical_padding=45):
    borders = "".join(
        f'<w:{edge} w:val="single" w:sz="4" w:color="D3D5CE"/>'
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV")
    )
    output = [
        '<w:tbl><w:tblPr><w:tblW w:w="9700" w:type="dxa"/>'
        f"<w:tblBorders>{borders}</w:tblBorders>"
        f'<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="{vertical_padding}" w:type="dxa"/>'
        f'<w:left w:w="105" w:type="dxa"/><w:bottom w:w="{vertical_padding}" w:type="dxa"/>'
        '<w:right w:w="105" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>',
        *(f'<w:gridCol w:w="{width}"/>' for width in widths),
        "</w:tblGrid>",
    ]
    for index, row in enumerate([headers, *rows]):
        header = index == 0
        output.append("<w:tr><w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if header else "") + "</w:trPr>")
        for width, value in zip(widths, row):
            fill = "E5EFE9" if header else ("FFFFFF" if index % 2 else "F8F7F3")
            output.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>'
                f'<w:shd w:fill="{fill}"/><w:vAlign w:val="center"/></w:tcPr>'
                f'{paragraph(value, size=21, bold=header, after=0)}</w:tc>'
            )
        output.append("</w:tr>")
    return "".join([*output, "</w:tbl>"])


def first_practice(data, course, readiness):
    practice = data.get("practice")
    if not isinstance(practice, dict):
        raise ValueError("practice must be an object")
    topic = require_text(practice.get("topic"), "practice topic")
    mode = readiness["mode"]
    basis = paragraph(f"起步依据  {require_text(readiness.get('basis'), 'readiness basis')}")
    if mode == "needs_tutor":
        intro = require_text(readiness.get("intro"), "readiness intro")
        gap = require_text(readiness.get("gap"), "readiness gap")
        title = f"先弄懂 {topic}"
        content = [
            basis, heading(title), paragraph(f"刚才简单讲了  {intro}"),
            paragraph(f"你还卡在  {gap}", bold=True),
            paragraph("下一步  把这个卡点交给「AI 带学交接」。先用一个例子弄懂，再做一道短题核对。"),
        ]
        svg = render_map({
            "title": f"{course} 复习路线",
            "highlight_first": True,
            "branches": [
                {"title": title, "detail": intro},
                {"title": "把卡点交给带学 AI", "detail": gap},
                {"title": "听懂后怎么走", "detail": "先做一道短题核对，再试更完整的练习。"},
            ],
        })
        return content, svg

    task = require_text(practice.get("task"), "practice task")
    verify_at = require_text(practice.get("verify_at"), "practice verify_at")
    if_pass = require_text(practice.get("if_pass"), "practice if_pass")
    if_stuck = require_text(practice.get("if_stuck"), "practice if_stuck")
    criteria = practice.get("criteria")
    if not isinstance(criteria, list) or not 2 <= len(criteria) <= 3:
        raise ValueError("include 2 or 3 practice criteria")
    checks = [require_text(item, "practice criterion") for item in criteria]
    title = f"{'跟着例子试一步' if mode == 'guided' else '现在练'} {topic}"
    introduction = []
    if mode == "guided":
        intro = require_text(readiness.get("intro"), "readiness intro")
        introduction = [paragraph(f"刚才简单讲了  {intro}")]
    content = [
        basis, heading(title), *introduction, paragraph(task),
        paragraph(f"核对位置  {verify_at}"),
        paragraph("过关标准", bold=True, after=45, keep_next=True),
        *(paragraph(f"{index}. {item}", after=55) for index, item in enumerate(checks, 1)),
        paragraph(f"答到了  {if_pass}"),
        paragraph(f"卡住了  {if_stuck}"),
    ]
    diagram = render_map({
        "title": f"{course} 复习路线",
        "highlight_first": True,
        "branches": [
            {"title": title, "detail": "按导读的提示试一步，再核对。"
             if mode == "guided" else "做完导读首页这一题，按过关标准核对。"},
            {"title": "答到了 下一步", "detail": if_pass},
            {"title": "卡住了 回去核对", "detail": if_stuck},
        ],
    })
    return content, diagram


def course_framework(course, topics, sequence, exam_focus, focus, sources, baseline=None):
    sections = {}
    for item in topics:
        part = require_text(item.get("part"), "section name")
        if part in sections:
            raise ValueError("section names must be unique")
        mastery = require_text(item.get("mastery"), "section mastery")
        priority = require_text(item.get("priority"), "section priority")
        if mastery not in MASTERY_LABELS or priority not in PRIORITY_LABELS:
            raise ValueError("unsupported section mastery or priority")
        sections[part] = (item, MASTERY_LABELS[mastery], PRIORITY_LABELS[priority])
    if (not isinstance(sequence, list) or any(not isinstance(part, str) for part in sequence)
            or len(sequence) != len(sections) or set(sequence) != set(sections)):
        raise ValueError("route must list every course section once")
    start = sequence[0]
    rows = []
    branches = []
    for index, part in enumerate(sequence, 1):
        item, mastery, priority = sections[part]
        gap = item.get("gap")
        learner = f"自评：{mastery}"
        if gap:
            learner += f"，{require_text(gap, 'section gap')}"
        rows.append((f"{index}. {part}", item["coverage"], f"{learner}。{priority}。{item['exam']}"))
        branches.append({"title": f"{'先学' if index == 1 else index} · {part}",
                         "detail": f"{priority} · 自评：{mastery}"})
    content = [heading("优先复习什么"), paragraph(exam_focus),
               heading(f"从 {start} 开始"), paragraph(focus)]
    if baseline:
        content.append(paragraph(f"基础来源  {baseline}"))
    content.extend([
               paragraph("把《给AI的带学任务》交给聊天 AI，请它从这一块带你学。"),
               heading("课程板块与建议顺序"), topic_table(rows, framework=True),
               paragraph(f"依据和待确认  {sources}", size=19, color="5D6259", before=90)])
    svg = render_map({"title": f"{course} 复习框架", "branches": branches,
                      "flat": True, "highlight_first": True})
    return "".join(content), svg


def chapter_guide(chapters):
    content = [heading("逐单元导读", page_before=True)]
    glossary, comparisons, plan = [], [], []
    for number, chapter in enumerate(chapters, 1):
        unit = chapter["unit"]
        title = f"{unit['id']}  {unit['topic']}"
        content.extend([
            heading(title),
            paragraph(f"本单元的位置  第 {number}/{len(chapters)} 单元 · {unit['part']}｜{unit['source']}"),
            paragraph(chapter["assessment"], size=20, color="5D6259"),
            paragraph("一句话主线  " + annotation(chapter.get("main"))),
            paragraph("核心概念与必背定义", bold=True, keep_next=True),
        ])
        if not chapter["points"]:
            content.append(paragraph("待补课程资料。"))
        for point in chapter["points"]:
            content.append(paragraph(point["name"] + "（" + source_label(point) + "）"))
            for term in point["terms"]:
                glossary.append((term["name"], term["definition"], source_label(term)))
                content.append(paragraph(f"{term['name']}  {term['definition']}（{source_label(term)}）", size=21))
            for subpoint in point["subpoints"]:
                content.append(paragraph(f"{subpoint['name']}（{source_label(subpoint)}）", size=21))
        content.append(paragraph("易混点对比", bold=True, keep_next=True))
        if not chapter["comparisons"]:
            content.append(paragraph("待补课程资料。"))
        for pair in chapter["comparisons"]:
            row = f"{pair['left']} / {pair['right']}", pair["difference"], source_label(pair)
            comparisons.append(row)
            content.append(paragraph(f"{row[0]}  {row[1]}（{row[2]}）"))
        content.extend([
            paragraph("与考试重点的关系  " + annotation(chapter.get("exam"))),
            paragraph("学完的验收标准  " + annotation(chapter.get("check"))),
        ])
        goal = chapter.get("main", {}).get("text", "按资料确认本单元主线")
        check = chapter.get("check", {}).get("text", "与教学 AI 确认验收方式")
        plan.append((str(number), title, goal, check, "待学"))
    content.append(heading("附录一  名词速查", page_before=True))
    if glossary:
        content.append(table(("术语", "一句话定义", "出处"), (2070, 4400, 3230), list(dict.fromkeys(glossary))))
    else:
        content.append(paragraph("课程资料尚未提供可列出的定义。"))
    content.append(heading("易混概念对比表"))
    if comparisons:
        content.append(table(("概念对", "区别", "出处"), (2500, 4300, 2900), list(dict.fromkeys(comparisons))))
    else:
        content.append(paragraph("待补课程资料。"))
    content.extend([
        heading("附录二  起始冲刺计划"),
        paragraph("按确认的大纲安排。轮次为开课时的建议，实际可能随补练调整。"),
        table(("建议轮次", "单元", "目标", "验收方式", "状态"), (1100, 1800, 2850, 3050, 900), plan),
    ])
    return "".join(content)


def render_guide(data, *, chapters=None):
    if not isinstance(data, dict):
        raise ValueError("guide must be a JSON object")
    course = require_text(data.get("course"), "course")
    focus = require_text(data.get("focus"), "focus")
    topics = data.get("topics")
    if not isinstance(topics, list) or not 1 <= len(topics) <= 7:
        raise ValueError("include 1 to 7 course topics")
    rows = []
    for index, topic in enumerate(topics, start=1):
        if not isinstance(topic, dict):
            raise ValueError(f"topic {index} must be an object")
        rows.append(tuple(require_text(topic.get(key), f"topic {index} {key}")
                          for key in ("part", "coverage", "exam")))
    readiness = data.get("readiness")
    has_practice = data.get("practice") is not None
    has_framework = "route" in data
    if not has_framework and has_practice and (not isinstance(readiness, dict)
                         or readiness.get("mode") not in ("practice", "guided", "needs_tutor")):
        raise ValueError("confirm the topic readiness before generating this guide")
    study_route = []
    if not has_framework and (not has_practice or readiness["mode"] != "needs_tutor"):
        study = data.get("study")
        if not isinstance(study, list) or not 2 <= len(study) <= 4:
            raise ValueError("include 2 to 4 study steps")
        steps = [require_text(step, f"study step {index}") for index, step in enumerate(study, 1)]
        study_route = [heading("从哪里开始学"), *(paragraph(f"{i}. {step}") for i, step in enumerate(steps, 1))]
    sources = require_text(data.get("sources"), "sources")
    title_and_focus = [
        paragraph(f"{course} 第一轮复习导读", size=43, color="20231E", bold=True, after=210),
        heading("优先复习什么"),
    ]
    course_table = topic_table(rows)
    source_note = paragraph(f"依据和待确认  {sources}", size=19, color="5D6259", before=90)
    if has_framework:
        framework, svg = course_framework(course, topics, data["route"],
                                          require_text(data.get("exam_focus"), "exam_focus"), focus, sources,
                                          baseline_label(data.get("baseline")))
        content = title_and_focus[0] + framework
        if "outline" in data:
            units = data["outline"]
            if not isinstance(units, list) or not units:
                raise ValueError("outline requires an ordered list of study units")
            status = "已确认学习大纲" if data.get("outline_confirmed") is True else "待确认学习大纲"
            content += heading(status, page_before=True)
            content += paragraph(require_text(data.get("outline_scope"), "outline scope"))
            ids, parts = set(), []
            for unit in units:
                if not isinstance(unit, dict):
                    raise ValueError("outline unit must be an object")
                unit_id, part, topic, locator = (require_text(unit.get(key), f"outline {key}")
                                                  for key in ("id", "part", "topic", "source"))
                if unit_id in ids or part not in data["route"]:
                    raise ValueError("outline units must use unique IDs and a section from the guide")
                ids.add(unit_id)
                parts.append(part)
                content += paragraph(f"{unit_id}  {part} · {topic}  |  {locator}")
            if data.get("outline_confirmed") is True and (
                list(dict.fromkeys(parts)) != data["route"]
                or parts != sorted(parts, key=data["route"].index)
            ):
                raise ValueError("the confirmed outline must follow the route and cover all its sections")
    elif has_practice:
        exam_focus = require_text(data.get("exam_focus"), "exam_focus")
        exercise, svg = first_practice(data, course, readiness)
        content = "".join([
            *title_and_focus, paragraph(f"考试线索  {exam_focus}"), paragraph(f"学习起点  {focus}"),
            *exercise, *study_route,
            heading("课程板块和可能怎么考", page_before=True), course_table, source_note,
        ])
    else:
        check = require_text(data.get("check"), "check")
        svg = render_map(data.get("map"))
        content = "".join([
            *title_and_focus, paragraph(focus), heading("课程板块和可能怎么考"), course_table,
            *study_route, paragraph(f"过关标准  {check}", bold=True), source_note,
        ])
    if chapters is not None:
        content += chapter_guide(chapters)
    buffer = BytesIO()
    with ZipFile(buffer, "w", ZIP_DEFLATED) as package:
        package.writestr("[Content_Types].xml",
            f'<Types xmlns="{TYPE_NS}">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/word/document.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
            '</Types>')
        package.writestr("_rels/.rels",
            f'<Relationships xmlns="{REL_NS}"><Relationship Id="rId1" '
            f'Type="{OFFICE_REL_NS}/officeDocument" Target="word/document.xml"/></Relationships>')
        package.writestr("word/document.xml",
            f'<w:document xmlns:w="{WORD_NS}"><w:body>{content}'
            '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/>'
            '<w:pgMar w:top="950" w:right="1270" w:bottom="950" w:left="1270" '
            'w:header="400" w:footer="400" w:gutter="0"/></w:sectPr></w:body></w:document>')
    return buffer.getvalue(), svg


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("guide_json", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    try:
        document, image = render_guide(json.loads(args.guide_json.read_text(encoding="utf-8-sig")))
        args.output_dir.mkdir(parents=True, exist_ok=True)
        (args.output_dir / "复习导读.docx").write_bytes(document)
        (args.output_dir / "复习框架.svg").write_text(image, encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
