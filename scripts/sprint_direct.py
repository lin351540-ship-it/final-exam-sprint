"""Register in-chat learning and exams through the normal course validators."""
from hashlib import sha256
import json

import exam_cycle
import feedback_format
import learning_progress as progress
import study_outline


def learning_issues(db):
    db.execute("""CREATE TABLE IF NOT EXISTS learning_issues (
        task_id TEXT PRIMARY KEY, task TEXT, markdown TEXT)""")


def pending_learning(db):
    learning_issues(db)
    return db.execute("""SELECT task, markdown FROM learning_issues AS i
        WHERE NOT EXISTS (SELECT 1 FROM reviews AS r WHERE r.task_id = i.task_id)""").fetchone()


def request_hash(record):
    return sha256(progress.encode(record).encode("utf-8")).hexdigest()


def initial_identity(workspace, guide, outline):
    unit = outline["units"][0]
    token = sha256(progress.encode([outline["outline_id"], str(workspace.root)]).encode("utf-8")).hexdigest()[:16]
    return {"course": guide["course"], "round": 1, "task_id": "learn-1-" + token,
            "unit_id": unit["id"], "part": unit["part"], "topic": unit["topic"]}


def identity_from_context(context):
    return {key: context[key] for key in ("course", "round", "task_id", "unit_id", "part", "topic")}


def direct_learning(workspace, raw):
    guide = workspace.guide()
    progress.object_value(raw, "sprint learning record")
    fingerprint = request_hash({key: val for key, val in raw.items() if key != "task_id"})
    with exam_cycle.session(workspace.db, guide) as (db, outline):
        row = pending_learning(db)
        latest = progress.latest_receipt(db)
        explicit_id = raw.get("task_id")
        # A batch retry returns the original receipt and can republish incomplete files.
        if latest and (explicit_id == latest["task_id"] or
                       (explicit_id is None and not row and raw.get("unit_id") == latest.get("unit_id"))):
            replay = db.execute("SELECT task FROM learning_issues WHERE task_id=?", (latest["task_id"],)).fetchone()
            replay_task = json.loads(replay[0]) if replay else {}
            if latest["decision_source"] == "teleagent_sprint" and latest.get("request_hash") == fingerprint:
                return latest, learning_report(raw, replay_task, latest["mastery"], latest["reason"])
        unit = study_outline.next_unit(db, outline)
        if unit is None:
            raise ValueError("all outline units already have learning evidence")
        choice = {"unit_id": raw.get("unit_id"), "part": raw.get("part", unit["part"]),
                  "topic": raw.get("topic", unit["topic"]), "track": "sprint"}
        study_outline.match(unit, choice)
        defaults = next(topic for topic in guide["topics"] if topic["part"] == unit["part"])
        choice["mastery"] = raw.get("mastery", defaults["mastery"])
        if choice["mastery"] not in progress.MASTERY:
            raise ValueError("unsupported mastery")
        choice["reason"] = progress.text(raw.get("reason", "考前突击原地直通学习"), "reason")
        if raw.get("readiness_basis"):
            choice["readiness_basis"] = progress.text(raw["readiness_basis"], "readiness_basis")
        elif (guide.get("baseline") or {}).get("mastery") != choice["mastery"]:
            choice["readiness_basis"] = "考前突击原地快刷评定"
        if row:
            task = json.loads(row[0])
            study_outline.match(unit, task)
            if explicit_id != task["task_id"]:
                raise ValueError("task_id must match the outstanding learning handoff")
        else:
            task = initial_identity(workspace, guide, outline)
            if latest:
                planned = db.execute("SELECT context FROM plans WHERE prior_id=?", (latest["task_id"],)).fetchone()
                context = json.loads(planned[0]) if planned else progress.plan_in(db, guide, latest["task_id"], choice)
                task = identity_from_context(context)
                study_outline.match(unit, task)
            if explicit_id is not None and explicit_id != task["task_id"]:
                raise ValueError("task_id must match the current learning round")
            task.update(choice=choice, track="sprint", mode="teleagent_sprint")
            db.execute("INSERT INTO learning_issues VALUES (?, ?, ?)", (task["task_id"], progress.encode(task), ""))
        report = learning_report(raw, task, choice["mastery"], choice["reason"])
        receipt = progress.record_in(db, guide, outline, task, report, sprint=True, request_hash=fingerprint)
        return receipt, report


def learning_report(raw, task, mastery, reason):
    keys = ("outcome", "summary", "evidence", "reminder", "mnemonic", "error_notes", "one_liner")
    return feedback_format.normalize_report(
        {**{key: raw[key] for key in keys if key in raw},
         **{key: task[key] for key in ("task_id", "course", "unit_id", "round")},
         "mastery": mastery, "reason": reason}, "learning_feedback")


def direct_exam(workspace, raw):
    guide = workspace.guide()
    progress.object_value(raw, "sprint exam record")
    fingerprint = request_hash(raw)
    with exam_cycle.session(workspace.db, guide) as (db, outline):
        state = exam_cycle.assessment(db, outline)
        if state["closed"] or not state["learning_complete"]:
            raise ValueError("mock practice requires an open session with all outline units reported complete")
        spec = {key: raw[key] for key in ("mode", "basis", "focus_units") if key in raw}
        spec["goal"] = raw.get("goal", {**(state["goal"] or {}), "confirmed": state["goal"] is not None})
        prior = state["teacher_feedback"] or {}
        if not state["pending"] and prior.get("request_hash") == fingerprint:
            row = db.execute("SELECT plan FROM exams WHERE task_id=?", (prior["task_id"],)).fetchone()
            plan = json.loads(row[0])
        else:
            plan = exam_cycle.issue_in(db, outline, workspace.db, spec)
        keys = ("score", "recommendation", "focus_units", "summary", "evidence", "error_notes")
        report = feedback_format.normalize_report(
            {**{key: raw[key] for key in keys if key in raw},
             **{key: plan[key] for key in ("task_id", "course", "outline_id", "attempt")}}, "exam_feedback")
        return exam_cycle.receive_in(db, outline, report, sprint=True, request_hash=fingerprint)
