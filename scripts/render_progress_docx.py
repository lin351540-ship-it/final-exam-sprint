"""Write a compact student-facing progress sheet."""

import argparse
from html import escape, unescape
import re
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from learning_progress import load


WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
RELS = "http://schemas.openxmlformats.org/package/2006/relationships"
DOCUMENT_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument"
TYPES = "http://schemas.openxmlformats.org/package/2006/content-types"
OUTCOMES = {"objective_met": "本轮目标已达标", "needs_review": "本轮还有一处要补",
            "incomplete": "本轮还有验收待完成"}
MASTERY_LABELS = {"new": "没学过", "heard": "听过但讲不清", "explain": "能讲但做题不熟",
                  "apply": "能独立做常见题", "unknown": "暂不确定"}


def paragraph(value, *, size=23, color="25302C", bold=False, next_line=False):
    clean = escape(re.sub(r"\*{1,3}|\x60", "", unescape(value)), quote=False)
    clean = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", "", clean)
    weight = "<w:b/>" if bold else ""
    keep = "<w:keepNext/>" if next_line else ""
    return (
        f'<w:p><w:pPr>{keep}<w:spacing w:after="145" w:line="360" w:lineRule="auto"/>'
        '</w:pPr><w:r><w:rPr>'
        '<w:rFonts w:ascii="Microsoft YaHei" w:hAnsi="Microsoft YaHei" w:eastAsia="Microsoft YaHei" w:cs="Microsoft YaHei"/>'
        f'{weight}<w:sz w:val="{size}"/><w:color w:val="{color}"/></w:rPr>'
        f'<w:t xml:space="preserve">{clean}</w:t></w:r></w:p>'
    )


def heading(value):
    return paragraph(value, size=29, color="21594C", bold=True, next_line=True)


def render(receipt, context=None):
    course, number = receipt["course"], receipt["round"]
    content = [
        paragraph(f"{course} 复习进度", size=42, bold=True, next_line=True),
        paragraph(f"第 {number} 轮  ·  {receipt['part']}", color="58645E"),
        heading("学习反馈  " + OUTCOMES[receipt["outcome"]]),
        paragraph(receipt["topic"]),
        paragraph(receipt["summary"]),
    ]
    sprint = receipt.get("decision_source") == "teleagent_sprint"
    if sprint:
        content.append(paragraph("验收来源：期末复习官直通模式"))
    if receipt.get("one_liner"):
        content.append(paragraph(receipt["one_liner"]))
    mnemonic = receipt.get("mnemonic")
    if mnemonic:
        content.extend([heading("突击口诀"), paragraph(mnemonic["rhyme"] if isinstance(mnemonic, dict) else mnemonic)])
        if isinstance(mnemonic, dict):
            content.extend(paragraph(f"{row['key']} → {row['term']}") for row in mnemonic["term_map"])
    if receipt.get("readiness_basis"):
        content.append(paragraph(f"本轮基础来源  {receipt['readiness_basis']}"))
    if receipt.get("reminder"):
        content.extend([heading("带学老师的建议"), paragraph(receipt["reminder"])])
    if context is not None:
        if context["previous"] != receipt or context["round"] != number + 1 or context["course"] != course:
            raise ValueError("the student sheet and plan must refer to the same progress")
        content.extend([
            heading(f"第 {context['round']} 轮学什么"),
            paragraph(f"{context['part']}  ·  {context['topic']}", bold=True),
            paragraph(context["reason"]),
            paragraph(f"你对这个小专题的自评为「{MASTERY_LABELS[context['mastery']]}」。"),
        ])
        if context.get("readiness_basis"):
            content.append(paragraph(f"下一轮基础依据  {context['readiness_basis']}"))
        if context.get("gap"):
            content.append(paragraph(context["gap"]))
        content.extend([
            paragraph("在 AI Agent 中继续突击练习。" if context.get("mode") == "teleagent_sprint"
                      else "把新一轮带学 Markdown 发给聊天 AI，学完后将反馈带回 AI Agent。"),
            paragraph(f"下一轮任务编号  {context['task_id']}", size=19, color="58645E"),
        ])
    output = BytesIO()
    with ZipFile(output, "w", ZIP_DEFLATED) as file:
        file.writestr("[Content_Types].xml",
            f'<Types xmlns="{TYPES}"><Default Extension="rels" '
            'ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Override PartName="/word/document.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        file.writestr("_rels/.rels", f'<Relationships xmlns="{RELS}">'
            f'<Relationship Id="rId1" Type="{DOCUMENT_REL}" Target="word/document.xml"/></Relationships>')
        file.writestr("word/document.xml", f'<w:document xmlns:w="{WORD}"><w:body>{"".join(content)}'
            '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1050" w:right="1270" '
            'w:bottom="1050" w:left="1270" w:header="400" w:footer="400" w:gutter="0"/></w:sectPr>'
            '</w:body></w:document>')
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--next", dest="context", type=Path)
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".docx":
            raise ValueError("output must be a Word document")
        context = load(args.context) if args.context else None
        args.output.write_bytes(render(load(args.receipt), context))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
