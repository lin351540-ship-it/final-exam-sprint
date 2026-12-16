"""Read teacher feedback in JSON, short field lines or Markdown sections."""

import json
import re


LABELS = {
    "kind": ("类型", "反馈类型"),
    "schema_version": ("版本", "格式版本"),
    "course": ("课程", "课程名称", "课名"),
    "task_id": ("任务编号", "任务号", "任务 id"),
    "unit_id": ("单元编号", "单元", "大纲单元"),
    "round": ("轮次", "带学轮次"),
    "attempt": ("考试轮次",),
    "outline_id": ("大纲编号", "原大纲编号"),
    "outcome": ("学习结论", "学习结果", "达标状态", "验收结论"),
    "summary": ("小结", "总结", "学习小结", "总结反馈", "评估摘要", "摘要"),
    "evidence": ("依据", "作答依据", "验收依据", "证据", "判断依据"),
    "reminder": ("提醒", "补练提醒", "建议提醒"),
    "score": ("分数", "成绩", "得分"),
    "total": ("卷面总分", "总分", "本卷满分", "试卷满分"),
    "focus_units": ("薄弱单元", "专项单元"),
    "recommendation": ("下一步建议", "下一步", "推荐动作"),
}
ALIASES = {alias.casefold(): key for key, variants in LABELS.items() for alias in (key, *variants)}
KINDS = {"带学": "learning_feedback", "带学反馈": "learning_feedback", "学习反馈": "learning_feedback",
         "考试": "exam_feedback", "考试反馈": "exam_feedback", "批改反馈": "exam_feedback"}
OUTCOMES = {"达标": "objective_met", "已达标": "objective_met", "全单元达标": "objective_met",
            "需补练": "needs_review", "需要补练": "needs_review", "仍需补练": "needs_review",
            "证据不足": "incomplete", "未完成": "incomplete"}
RECOMMENDATIONS = {"专项": "practice", "专项练习": "practice", "全卷复测": "mock",
                   "再考一套全卷": "mock", "可结束": "ready_to_stop", "建议结束": "ready_to_stop"}
REQUIRED = {
    "learning_feedback": ("task_id", "course", "unit_id", "round", "outcome", "summary", "evidence"),
    "exam_feedback": ("task_id", "course", "outline_id", "attempt", "recommendation", "summary", "evidence"),
}
FENCE = re.compile(r"^[ \t]*`{3,}(?:[ \t]*[\w-]+)?[ \t]*\n(.*?)^[ \t]*`{3,}[ \t]*$", re.M | re.S)
HEADING = re.compile(r"^#{1,6}\s+")
BULLET = re.compile(r"^(?:[-+*]|\d+\.)\s+")
TRUNCATED = object()
SCORE_NUMBER = r"[0-9]+(?:\.[0-9]+)?"
TOTAL_IN_TEXT = re.compile(
    rf"(卷面总分|试卷总分|本卷满分|本卷总分|试卷满分|总分|满分)\s*(?:[:：]|为|是)?\s*"
    rf"({SCORE_NUMBER})(?![0-9.%％/／])"
)
SCORE_FRACTION = re.compile(
    rf"^(?:(?:本次(?:模拟考试|模拟卷|全卷|模拟|考试|专项)?|本卷|卷面|实际)\s*)?"
    rf"(?:得分|成绩|分数)\s*(?:[:：]|为|是)?\s*({SCORE_NUMBER})\s*[/／]\s*"
    rf"({SCORE_NUMBER})(?![0-9.%％/／])"
)
CONTEXT_ONLY = re.compile(r"上一?轮|上一?次|前一次|上一套|历次|此前|之前|往年|目标|及格线|预计|假设|假定|如果|若|可能|并非|不是|不以|折算")
PARTIAL_CONTEXT = re.compile(r"单元|分项|第[一二三四五六七八九十0-9]+题|选择题|简答题|论述题")
UNSURE_AFTER = re.compile(r"\s*分?\s*(?:至|到|或|左右|以上|以下|～|[-–—]\s*[0-9]|为目标|作为目标)")


class FieldError(ValueError):
    def __init__(self, field, reason="缺少"):
        self.field = field
        self.reason = reason
        label = LABELS.get(field)
        name = f"{label[0]}（{field}）" if label else field
        super().__init__(f"{reason}「{name}」，请只补这一项。")


def field_name(label):
    return ALIASES.get(label.strip().strip('*_`"').strip().casefold())


def decode_value(key, value):
    if not value or value.casefold() in ("null", "none", "无", "（无）"):
        return None
    if key in ("round", "attempt", "schema_version") and re.fullmatch(r"\d+", value):
        return int(value)
    if key == "score":
        fraction = re.fullmatch(r"(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", value)
        if fraction:
            earned, total = (float(part) if "." in part else int(part) for part in fraction.groups())
            return {"earned": earned, "total": total}
    if key in ("score", "total"):
        number = re.fullmatch(rf"({SCORE_NUMBER})\s*分?", value)
        if number:
            return number_value(number[1])
    if key in ("focus_units", "score") and value.startswith(("[", "{")):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value
    if key == "focus_units":
        return re.split(r"\s*[,，、]\s*|\s+", value)
    return value


def number_value(value):
    return float(value) if "." in value else int(value)


def explicit_exam_totals(report, earned):
    totals = []
    for field in ("summary", "evidence"):
        value = report.get(field)
        if not isinstance(value, str):
            continue
        for clause in re.split(r"[，,。；;！？!?\n]", value):
            clause = clause.strip()
            fraction = SCORE_FRACTION.match(clause)
            if fraction and not UNSURE_AFTER.match(clause[fraction.end():]):
                actual, total = (number_value(part) for part in fraction.groups())
                if actual != earned:
                    raise FieldError("score", "与报告里明确写出的卷面得分不同，请确认")
                totals.append(total)
            for match in TOTAL_IN_TEXT.finditer(clause):
                prefix = clause[:match.start()]
                suffix = clause[match.end():]
                if CONTEXT_ONLY.search(prefix) or UNSURE_AFTER.match(suffix):
                    continue
                if match[1] in ("总分", "满分"):
                    if PARTIAL_CONTEXT.search(prefix) or not re.match(r"^\s*分?\s*(?:[）)]|$)", suffix):
                        continue
                totals.append(number_value(match[2]))
    return totals


def normalize_exam_score(report):
    """Convert explicit statements only; do not use the student's target scale as evidence."""
    report = dict(report)
    score = report.get("score")
    given_total = report.pop("total", None)
    if given_total is not None and type(given_total) not in (int, float):
        raise FieldError("total", "格式有误，请确认")
    if score is None:
        return report
    if type(score) in (int, float):
        totals = explicit_exam_totals(report, score)
        if given_total is not None:
            totals.append(given_total)
        if not totals:
            raise FieldError("total")
        if any(total != totals[0] for total in totals[1:]):
            raise FieldError("total", "有两种不同的")
        report["score"] = {"earned": score, "total": totals[0]}
    elif isinstance(score, dict):
        if score.get("earned") is None:
            raise FieldError("score", "缺少其中的实际得分，请确认")
        if score.get("total") is None:
            if given_total is None:
                raise FieldError("total")
            report["score"] = {**score, "total": given_total}
        elif given_total is not None and given_total != score["total"]:
            raise FieldError("total", "有两种不同的")
    else:
        raise FieldError("score", "格式有误，请确认")
    return report


def add_field(result, key, value):
    if key in result and result[key] not in (None, TRUNCATED) and value not in (None, TRUNCATED):
        if json.dumps(result[key], sort_keys=True) != json.dumps(value, sort_keys=True):
            raise FieldError(key, "有两种不同的")
    elif key not in result or result[key] in (None, TRUNCATED):
        result[key] = value


def segments_to_text(segments):
    value = ""
    for segment, wrapped in segments:
        if value and segment and not wrapped:
            value += " "
        value += segment
    return value


def parse_lines(body):
    result = {}
    key, segments = None, []

    def commit():
        if key:
            add_field(result, key, decode_value(key, segments_to_text(segments)))

    for line in body.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if key and stripped.startswith("↳"):
            segments.append((stripped[1:].lstrip(), True))
            continue
        filtered = BULLET.sub("", stripped)
        heading = HEADING.match(filtered)
        if heading:
            filtered = HEADING.sub("", filtered)
        match = re.match(r"^([^:：]+)[:：]\s*(.*)$", filtered)
        named = field_name(match[1]) if match else None
        if named:
            commit()
            key = named
            value = match[2]
            for marker in ("**", "__", "`"):
                if match[1].startswith(marker) and not match[1].rstrip().endswith(marker):
                    value = value.removeprefix(marker).lstrip()
            segments = [(value, False)] if value else []
        elif heading or field_name(filtered.rstrip(":：")):
            commit()
            key, segments = field_name(filtered.rstrip(":：")), []
        elif key:
            segments.append((filtered, line.startswith(("  ", "\t")) and stripped == filtered))
    commit()
    return result


def parse_feedback(content):
    body = content.strip()
    blocks = FENCE.findall(body)
    if len(blocks) > 1:
        raise FieldError("task_id", "有多段反馈，请确认对应的")
    if blocks:
        body = blocks[0].strip()
    if body.startswith("{"):
        try:
            parsed = json.loads(body, object_pairs_hook=unique_json)
        except json.JSONDecodeError:
            parsed = {}
            for line in body.splitlines():
                match = re.match(r'^\s*"([a-z_]+)"\s*:\s*(.*?)\s*,?\s*$', line)
                if match:
                    try:
                        add_field(parsed, match[1], json.loads(match[2]))
                    except json.JSONDecodeError:
                        if match[1] in LABELS:
                            add_field(parsed, match[1], TRUNCATED)
            return parsed
        if isinstance(parsed, dict):
            return parsed
    return parse_lines(body)


def unique_json(pairs):
    result = {}
    for key, value in pairs:
        if key in LABELS:
            add_field(result, key, value)
        elif key in result:
            raise FieldError(key, "重复出现，请确认")
        else:
            result[key] = value
    return result


def decode_reports(sources, kind=None):
    data = {}
    for source in sources:
        content = source.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
        for key, value in parse_feedback(content).items():
            add_field(data, key, value)
    return normalize_report(data, kind)


def load_report(path, kind=None, supplements=()):
    return decode_reports((item.read_bytes() for item in (path, *supplements)), kind)


def normalize_report(data, kind=None):
    if not isinstance(data, dict):
        raise FieldError("task_id")
    data = dict(data)
    for key, value in data.items():
        if value is TRUNCATED:
            raise FieldError(key, "看起来被截断了")
    for key, value in data.items():
        if isinstance(value, str):
            data[key] = value.strip() or None
    for key, translations in (("kind", KINDS), ("outcome", OUTCOMES), ("recommendation", RECOMMENDATIONS)):
        if isinstance(data.get(key), str):
            data[key] = translations.get(data[key], data[key])
    if kind in REQUIRED and data.get("schema_version") in (None, 2):
        if data.get("kind") not in (None, kind):
            raise FieldError("kind", "请确认")
        data.update(kind=kind, schema_version=2)
        for key in REQUIRED[kind]:
            if data.get(key) is None:
                raise FieldError(key)
        for key in ("course", "task_id", "summary", "evidence",
                    "unit_id" if kind == "learning_feedback" else "outline_id"):
            if not isinstance(data[key], str):
                raise FieldError(key, "格式有误，请确认")
        key = "round" if kind == "learning_feedback" else "attempt"
        if type(data[key]) is not int or data[key] < 1:
            raise FieldError(key, "格式有误，请确认")
        key = "outcome" if kind == "learning_feedback" else "recommendation"
        valid = OUTCOMES.values() if kind == "learning_feedback" else RECOMMENDATIONS.values()
        if not isinstance(data[key], str) or data[key] not in valid:
            raise FieldError(key, "请确认")
        if kind == "learning_feedback":
            data.setdefault("reminder", None)
        else:
            data.setdefault("score", None)
            if data.get("focus_units") is None:
                data["focus_units"] = []
            if data["recommendation"] == "practice" and not data["focus_units"]:
                raise FieldError("focus_units")
    elif kind in REQUIRED and data.get("schema_version") != 1:
        raise FieldError("schema_version", "请确认")
    return data
