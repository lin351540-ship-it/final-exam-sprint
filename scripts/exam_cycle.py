"""Exchange mock-paper instructions and decisions with the teaching AI."""

from contextlib import closing, contextmanager
from hashlib import sha256
import json
import math
import sqlite3

import learning_progress as progress
from feedback_format import FieldError, normalize_exam_score
from render_handoff import QUESTION_MIX, ZERO_HINT, feedback_block
import study_outline


@contextmanager
def session(path, guide):
    progress.object_value(guide, "guide")
    route = progress.route_for(guide, guide.get("course"))
    with closing(sqlite3.connect(path)) as db, db:
        progress.prepare(db)
        outline = study_outline.bind(db, guide, route, required=True)
        db.execute("""CREATE TABLE IF NOT EXISTS exams (
            attempt INTEGER PRIMARY KEY, task_id TEXT UNIQUE, request TEXT,
            plan TEXT, report_hash TEXT, result TEXT)""")
        db.execute("""CREATE TABLE IF NOT EXISTS exam_session (
            slot INTEGER PRIMARY KEY, goal TEXT, closed INTEGER DEFAULT 0)""")
        yield db, outline


def assessment(db, outline):
    settings = db.execute("SELECT goal, closed FROM exam_session WHERE slot = 1").fetchone()
    goal = json.loads(settings[0]) if settings else None
    closed = bool(settings and settings[1])
    pending = db.execute("SELECT task_id FROM exams WHERE result IS NULL").fetchone()
    units = study_outline.coverage(db, outline, details=True)
    complete = all(unit["mastered_for_learning"] for unit in units)
    latest, latest_mock = None, None
    for (raw,) in db.execute("SELECT result FROM exams WHERE result IS NOT NULL ORDER BY attempt"):
        latest = json.loads(raw)
        if latest["mode"] == "mock":
            latest_mock = {key: latest.get(key) for key in ("task_id", "earned", "total", "summary")}
    actions = {"practice": "practice_or_retest", "mock": "retest_full_mock", "ready_to_stop": "ask_student_to_stop"}
    if closed:
        action = "closed"
    elif not complete:
        action = "continue_learning"
    elif pending:
        action = "wait_for_answers"
    elif not latest:
        action = "issue_mock"
    else:
        action = actions.get(latest.get("recommendation"), "retest_full_mock")
    return {"course": outline["course"], "outline_id": outline["outline_id"], "units": units, "goal": goal,
            "latest_mock": latest_mock, "teacher_feedback": latest, "learning_complete": complete,
            "ready_to_close": action in ("closed", "ask_student_to_stop"), "closed": closed, "action": action,
            "pending": pending[0] if pending else None}


def status(path, guide):
    with session(path, guide) as (db, outline):
        return assessment(db, outline)


def score_values(earned, total):
    if (type(earned) not in (int, float) or type(total) not in (int, float)
            or not math.isfinite(earned) or not math.isfinite(total) or not 0 <= earned <= total or not total):
        raise ValueError("scores must be numbers within the teacher's reported total")
    return earned, total


def exam_goal(raw):
    raw = progress.object_value(raw, "student's goal")
    if raw.get("confirmed") is not True:
        raise ValueError("confirm the student's goal first")
    target, scale = raw.get("target"), raw.get("scale")
    if target is not None or scale is not None:
        score_values(target, scale)
    return {"label": progress.text(raw.get("label"), "student target label"), "target": target, "scale": scale}


def scope_ids(raw, outline):
    if not isinstance(raw, list) or any(not isinstance(key, str) for key in raw):
        raise ValueError("focus_units must list IDs from the original outline")
    known = {unit["id"] for unit in outline["units"]}
    if len(set(raw)) != len(raw) or any(key not in known for key in raw):
        raise ValueError("focus_units must list distinct IDs from the original outline")
    return raw


def issue(path, guide, spec):
    with session(path, guide) as (db, outline):
        return issue_in(db, outline, path, spec)


def issue_in(db, outline, path, spec):
    progress.object_value(spec, "exam handoff")
    if any(key in spec for key in ("questions", "rubric", "difficulty")):
        raise ValueError("questions, difficulty and grading criteria belong to the teaching AI")
    goal = exam_goal(spec.get("goal"))
    mode = spec.get("mode")
    basis = progress.text(spec.get("basis"), "actual exam clues or note that the format is unknown")
    minutes = spec.get("minutes")
    if mode not in ("mock", "practice") or (minutes is not None and (type(minutes) is not int or minutes < 1)):
        raise ValueError("choose full mock or focused practice; time is optional if unknown")
    state = assessment(db, outline)
    if state["closed"] or not state["learning_complete"]:
        raise ValueError("mock practice requires an open session with all outline units reported complete")
    if state["goal"] and any(state["goal"].get(key) != goal[key] for key in goal):
        raise ValueError("use the student target already agreed for this exam session")
    if mode == "practice" and not state["latest_mock"]:
        raise ValueError("start with a full mock before issuing a focused practice file")
    ids = scope_ids(spec.get("focus_units", []), outline)
    prior = state["teacher_feedback"] or {}
    focus = ids or prior.get("focus_units", [])
    if mode == "practice" and not focus:
        raise ValueError("use the units identified by the teaching AI or specified by the student")
    scope = [unit for unit in outline["units"] if mode == "mock" or unit["id"] in focus]
    draft = {"mode": mode, "basis": basis, "minutes": minutes, "goal": goal, "scope": scope, "focus_units": focus}
    signature = progress.encode(draft)
    outstanding = db.execute("SELECT request, plan FROM exams WHERE result IS NULL").fetchone()
    if outstanding:
        if signature != outstanding[0]:
            raise ValueError("return the outstanding feedback or recover the same handoff")
        return json.loads(outstanding[1])
    attempt = db.execute("SELECT COUNT(*) + 1 FROM exams").fetchone()[0]
    token = sha256(progress.encode([outline["outline_id"], attempt, draft, str(path)]).encode("utf-8")).hexdigest()[:12]
    unit_summaries = {}
    for (raw,) in db.execute("SELECT receipt FROM reviews ORDER BY round"):
        lesson = json.loads(raw)
        unit_summaries[(lesson["part"], lesson["topic"])] = lesson["summary"]
    learning_feedback = {unit["id"]: unit_summaries[(unit["part"], unit["topic"])] for unit in scope
                         if (unit["part"], unit["topic"]) in unit_summaries}
    plan = {**draft, "outline_id": outline["outline_id"], "course": outline["course"],
            "attempt": attempt, "task_id": f"exam-{attempt}-{token}", "previous_mock": state["latest_mock"],
            "teacher_feedback": state["teacher_feedback"], "learning_feedback": learning_feedback}
    db.execute("INSERT OR IGNORE INTO exam_session (slot, goal) VALUES (1, ?)", (progress.encode(goal),))
    db.execute("INSERT INTO exams (attempt, task_id, request, plan) VALUES (?, ?, ?, ?)",
               (attempt, plan["task_id"], signature, progress.encode(plan)))
    return plan


def receive(path, guide, report):
    with session(path, guide) as (db, outline):
        return receive_in(db, outline, report)


def receive_in(db, outline, report, *, sprint=False, request_hash=None):
    progress.object_value(report, "exam feedback")
    task_id = progress.text(report.get("task_id"), "exam task ID")
    row = db.execute("SELECT plan, report_hash, result FROM exams WHERE task_id = ?", (task_id,)).fetchone()
    if not row:
        raise FieldError("task_id", "不属于此课程，请确认")
    previous_signature = sha256(progress.encode(report).encode("utf-8")).hexdigest()
    report = normalize_exam_score(report)
    signature = sha256(progress.encode(report).encode("utf-8")).hexdigest()
    if row[1]:
        if row[1] not in (signature, previous_signature):
            raise ValueError("this exam already has different feedback")
        result = json.loads(row[2])
    else:
        plan = json.loads(row[0])
        if report.get("kind") != "exam_feedback" or report.get("schema_version") != 2:
            raise FieldError("schema_version", "请教学 AI 确认")
        for key in ("course", "outline_id", "attempt"):
            if report.get(key) != plan[key] or (key == "attempt" and type(report[key]) is not int):
                raise FieldError(key, "与原任务不同，请确认")
        recommendation = report.get("recommendation")
        focus = scope_ids(report.get("focus_units", []), outline)
        if recommendation not in ("practice", "mock", "ready_to_stop") or (recommendation == "practice" and not focus):
            raise ValueError("the teaching AI must state its recommendation and any units to practice")
        score = report.get("score")
        earned, total = None, None
        if score is not None:
            try:
                earned, total = score_values(score["earned"], score["total"])
            except (ValueError, OverflowError) as error:
                raise FieldError("score", "得分或总分超出有效范围，请确认") from error
        if recommendation == "ready_to_stop" and not (
            (plan["mode"] == "mock" and score is not None)
            or (assessment(db, outline)["latest_mock"] or {}).get("earned") is not None
        ):
            raise ValueError("ask the teaching AI to include the evidence from a full mock before stopping")
        result = {"task_id": task_id, "mode": plan["mode"], "earned": earned, "total": total,
                  "recommendation": recommendation, "focus_units": focus, "decision_source": "teaching_ai",
                  "summary": progress.text(report.get("summary"), "teaching AI summary"),
                  "evidence": progress.text(report.get("evidence"), "teaching AI reason and evidence")}
        if sprint:
            result.update(decision_source="teleagent_sprint", error_notes=progress.errors(report.get("error_notes")),
                          recorded_at=progress.utc_now(), track="sprint", request_hash=request_hash)
        db.execute("UPDATE exams SET report_hash = ?, result = ? WHERE task_id = ?",
                   (signature, progress.encode(result), task_id))
    return {"result": result, "status": assessment(db, outline), "report": report}


def finish(path, guide, confirmed=False):
    with session(path, guide) as (db, outline):
        state = assessment(db, outline)
        if confirmed is not True or not state["ready_to_close"]:
            raise ValueError("completion requires the teaching AI's recommendation and explicit student confirmation")
        db.execute("UPDATE exam_session SET closed = 1 WHERE slot = 1")
        return assessment(db, outline)


def render_brief(plan, guide):
    mode = "全卷模拟" if plan["mode"] == "mock" else "专项练习"
    goal = plan["goal"]
    previous = plan.get("previous_mock")
    teacher = plan.get("teacher_feedback")
    scope = plan.get("scope")
    if scope is None:
        prior = {question["unit_id"] for question in plan.get("questions", [])}
        scope = [unit for unit in guide["outline"] if plan["mode"] == "mock" or unit["id"] in prior]
    lines = [
        f"# {plan['course']} {mode}交接", "",
        f"任务编号 {plan['task_id']}。原大纲 {plan['outline_id']}。本次轮次 {plan['attempt']}。", "",
        "你是负责这轮考试的教学老师。请用你的思考能力设计题型、题数、题目、难度、答案和评分标准。结合学生实际作答批改，并由你判断是否达标及下一步。", "",
        "## 学生情况和出题方向", "",
        f"- 学生目标 {goal['label']}",
        f"- 老师、习题或样卷已知信息 {plan['basis']}",
    ]
    if goal.get("target") is not None:
        lines.append(f"- 已确认的分数目标 {goal['target']}/{goal['scale']}")
    if plan.get("minutes"):
        lines.append(f"- 学生说明的时间 {plan['minutes']} 分钟")
    if previous and previous.get("earned") is not None:
        lines.append(f"- 最近一次全卷回传 {previous['earned']}/{previous['total']}")
    if teacher and teacher.get("summary"):
        lines.append(f"- 上轮聊天 AI 的结论 {teacher['summary']}")
        if teacher.get("evidence"):
            lines.append(f"- 上轮结论的依据 {teacher['evidence']}")
    lines += ["", "## 原大纲的范围", ""]
    lines += [f"- {unit['id']} {unit['part']} · {unit['topic']}｜{unit['source']}" for unit in scope]
    learning = plan.get("learning_feedback", {})
    if learning:
        lines += ["", "## 已有带学回传", ""]
        lines += [f"- {unit['id']} {learning[unit['id']]}" for unit in scope if unit["id"] in learning]
    if plan.get("focus_units"):
        lines.append("本次优先关注 " + "、".join(plan["focus_units"]) + "。")
    lines += [
        "", "## 出卷后怎么带学生", "",
        "已知考试设置照实参考。设置缺失时，请你提出模拟方案并说明设定，必要时直接问学生。把题目映射到上述大纲编号。复测时设计等价新题。",
        ZERO_HINT, QUESTION_MIX,
        "先交 Word 或 PDF 学生卷。留存原题、参考答案和评分标准，等学生提交独立答案后再批改并讲评。",
        "由你结合全卷成绩、大纲各单元的证据和学生目标判断是否继续。专项证据用于对应单元；若现有证据不足以确认目标，请建议复测并说明缺什么。学生可以看到你的反馈建议。", "",
        "## 交给学生带回的报告", "",
        "请用 Markdown 或 JSON 给学生以下报告，并让他交回 AI Agent。summary 写你判定的成绩与掌握情况，evidence 写实际作答依据、失分点和仍未验证的范围。",
        '有成绩时，score 必须填对象，earned 填实际得分，total 填本卷总分。填写示例为 {"earned": 95, "total": 100}。示例数字请换成真实成绩。未出分时将整个 score 填 null。',
        "recommendation 填 practice（要补薄弱单元，并给 focus_units）、mock（要用全卷检验）、ready_to_stop（你已核对全卷和各单元证据，达到学生目标，等待学生自己确认）。编号照抄。", "",
    ]
    report = {"kind": "exam_feedback", "schema_version": 2,
              **{key: plan[key] for key in ("course", "task_id", "outline_id", "attempt")},
              "score": {"earned": None, "total": None}, "summary": None, "evidence": None,
              "focus_units": [], "recommendation": None}
    return "\n".join([*lines, *feedback_block(report)])
