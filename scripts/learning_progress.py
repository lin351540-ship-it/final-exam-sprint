"""Record the tutor's reported decisions and carry the agreed outline forward."""

import argparse
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3

import study_outline
from feedback_format import FieldError, load_report


MASTERY = ("new", "heard", "explain", "apply", "unknown")
IDENTITY = ("course", "round", "task_id")


def text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be non-empty text")
    return value.strip()


def object_value(value, field):
    if not isinstance(value, dict):
        raise ValueError(f"{field} must be an object")
    return value


def route_for(guide, course):
    object_value(guide, "guide")
    text(course, "course")
    route = guide.get("route")
    if guide.get("course") != course:
        raise ValueError("guide and task must be from the same course")
    if not isinstance(route, list) or not 1 <= len(route) <= 7:
        raise ValueError("guide must contain a route with 1 to 7 sections")
    sections = [text(part, "route section") for part in route]
    if len(set(sections)) != len(sections):
        raise ValueError("route sections must be unique")
    return sections


def baseline_label(baseline):
    if baseline is None:
        return None
    object_value(baseline, "student baseline")
    source = {"self_report": "学生自述", "unit_answer": "学生对本单元的确认"}.get(baseline.get("source"))
    if not source or baseline.get("mastery") not in MASTERY:
        raise ValueError("请记录真实的基础来源和掌握程度。")
    return f"{source} · {text(baseline.get('detail'), 'student baseline statement')}"


def readiness_basis(guide, choice):
    if choice.get("readiness_basis"):
        return text(choice["readiness_basis"], "readiness basis")
    baseline = guide.get("baseline")
    if baseline and baseline.get("mastery") == choice.get("mastery"):
        return "沿用" + baseline_label(baseline)
    return "该轮资料未记录基础来源"


def make_receipt(guide, task, report):
    for value, name in ((task, "task"), (report, "report")):
        object_value(value, name)
    course = text(task.get("course"), "course")
    task_id = text(task.get("task_id"), "task_id")
    number = task.get("round")
    if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{3,63}", task_id)
            or type(number) is not int or number < 1):
        raise ValueError("invalid task identity")
    if report.get("kind") != "learning_feedback" or report.get("schema_version") != 2:
        raise FieldError("schema_version", "请教学 AI 确认")
    for key in IDENTITY:
        if report.get(key) != task[key] or (key == "round" and type(report[key]) is not int):
            raise FieldError(key, "与原任务不同，请确认")
    route = route_for(guide, course)
    part = text(task.get("part"), "task section")
    topic = text(task.get("topic"), "task topic")
    if part not in route:
        raise ValueError("task section does not appear in the guide route")
    outcome = report.get("outcome")
    if outcome not in ("objective_met", "needs_review", "incomplete"):
        raise ValueError("the teaching AI must state its decision for this outline unit")
    receipt = {"course": course, "round": number, "task_id": task_id, "route": route,
               "part": part, "topic": topic, "outcome": outcome, "decision_source": "teaching_ai",
               "summary": text(report.get("summary"), "teaching AI summary"),
               "evidence": text(report.get("evidence"), "teaching AI evidence or reason for incomplete assessment")}
    if report.get("reminder"):
        receipt["reminder"] = text(report["reminder"], "teaching AI suggestion")
    if task.get("choice"):
        receipt["readiness_basis"] = readiness_basis(guide, task["choice"])
    return receipt


def save_countdown(db, days):
    db.execute("DELETE FROM course_meta WHERE key IN ('days_left', 'countdown_date')")
    if days is not None:
        db.execute("INSERT INTO course_meta VALUES ('days_left', ?)", (str(days),))
        if days <= (date.max - date.today()).days:
            deadline = date.today() + timedelta(days=days)
            db.execute("INSERT INTO course_meta VALUES ('countdown_date', ?)", (deadline.isoformat(),))


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def errors(raw):
    if raw is None:
        return []
    if isinstance(raw, str):
        raw = [raw]
    if not isinstance(raw, list):
        raise ValueError("error_notes must be text or a list of text")
    return [text(note, "error note") for note in raw]


def mnemonic(raw):
    if raw is None or isinstance(raw, str):
        return text(raw, "mnemonic") if raw is not None else None
    object_value(raw, "mnemonic")
    rows = raw.get("term_map")
    if not isinstance(rows, list):
        raise ValueError("mnemonic.term_map must be a list")
    return {"rhyme": text(raw.get("rhyme"), "mnemonic rhyme"),
            "term_map": [{key: text(object_value(row, "term map row").get(key), key)
                          for key in ("key", "term")} for row in rows]}


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def prepare(db):
    db.execute("BEGIN IMMEDIATE")
    db.execute("""CREATE TABLE IF NOT EXISTS reviews (
        round INTEGER PRIMARY KEY, task_id TEXT UNIQUE, input_hash TEXT, receipt TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS plans (
        prior_id TEXT PRIMARY KEY, context TEXT)""")


def latest_receipt(db):
    row = db.execute("SELECT receipt FROM reviews ORDER BY round DESC LIMIT 1").fetchone()
    return json.loads(row[0]) if row else None


def record(path, guide, task, report):
    route = route_for(guide, task.get("course"))
    with closing(sqlite3.connect(path)) as db, db:
        prepare(db)
        outline = study_outline.bind(db, guide, route)
        return record_in(db, guide, outline, task, report)


def record_in(db, guide, outline, task, report, *, sprint=False, request_hash=None):
    task_id = text(task.get("task_id"), "task ID")
    signature = sha256(encode([task, report]).encode("utf-8")).hexdigest()
    prior = db.execute("SELECT input_hash, receipt FROM reviews WHERE task_id = ?", (task_id,)).fetchone()
    if prior:
        if prior[0] != signature:
            raise ValueError("this task_id already has different feedback")
        return json.loads(prior[1])
    receipt = make_receipt(guide, task, report)
    receipt["recorded_at"] = utc_now()
    if sprint:
        receipt.update(decision_source="teleagent_sprint", track="sprint", request_hash=request_hash,
                       mastery=report["mastery"], reason=report["reason"],
                       mnemonic=mnemonic(report.get("mnemonic")),
                       one_liner=text(report["one_liner"], "one_liner") if report.get("one_liner") else None,
                       error_notes=errors(report.get("error_notes")))
    elif "error_notes" in report:
        receipt["error_notes"] = errors(report["error_notes"])
    if not sprint and task.get("track") in ("deep", "sprint"):
        receipt["track"] = task["track"]
    if outline:
        receipt["unit_id"] = task.get("unit_id")
        receipt["outline_id"] = outline["outline_id"]
        study_outline.match(study_outline.next_unit(db, outline), receipt)
        if report.get("unit_id") != receipt["unit_id"]:
            raise FieldError("unit_id", "与原任务不同，请确认")
    latest = latest_receipt(db)
    if latest is None:
        if receipt["round"] != 1 or receipt["part"] != receipt["route"][0]:
            raise ValueError("the first feedback must match round 1 and the guide's first section")
    else:
        pending = db.execute("SELECT context FROM plans WHERE prior_id = ?", (latest["task_id"],)).fetchone()
        issued = json.loads(pending[0]) if pending else {}
        keys = (*IDENTITY, "part", "topic", "route")
        if outline:
            keys += ("unit_id", "outline_id")
        if any(receipt[key] != issued.get(key) for key in keys):
            raise ValueError("feedback must match the next task issued from the latest round")
    db.execute("INSERT INTO reviews VALUES (?, ?, ?, ?)",
               (receipt["round"], task_id, signature, encode(receipt)))
    return receipt


def plan(path, guide, prior_id, choice):
    with closing(sqlite3.connect(path)) as db, db:
        prepare(db)
        return plan_in(db, guide, prior_id, choice)


def plan_in(db, guide, prior_id, choice):
    object_value(choice, "student choice")
    part = text(choice.get("part"), "next section")
    topic = text(choice.get("topic"), "next topic")
    mastery = text(choice.get("mastery"), "next topic mastery")
    if mastery not in MASTERY:
        raise ValueError("unsupported next topic mastery")
    latest = latest_receipt(db)
    if latest is None or latest["task_id"] != prior_id:
        raise ValueError("the next plan must follow the latest accepted feedback")
    route = route_for(guide, latest["course"])
    if route != latest["route"]:
        raise ValueError("use the same confirmed course route")
    outline = study_outline.bind(db, guide, route)
    if outline:
        unit = study_outline.next_unit(db, outline)
        study_outline.match(unit, choice)
    else:
        index = route.index(latest["part"])
        if latest["outcome"] != "objective_met" and part != latest["part"]:
            raise ValueError("incomplete or weak work must stay in the current section")
        if part not in route[index:index + 2]:
            raise ValueError("choose the current or the next section in the guide route")
    number = latest["round"] + 1
    series = sha256(encode([latest["course"], prior_id]).encode("utf-8")).hexdigest()[:12]
    context = {"course": latest["course"], "route": route, "round": number,
               "task_id": f"sprint-r{number}-{series}", "part": part, "topic": topic,
               "mastery": mastery, "reason": text(choice.get("reason"), "next rationale"),
               "previous": latest}
    if outline:
        context.update(unit_id=unit["id"], outline_id=outline["outline_id"], unit_source=unit["source"])
    if choice.get("gap"):
        context["gap"] = text(choice["gap"], "next topic gap")
    if choice.get("track") in ("deep", "sprint"):
        context["track"] = choice["track"]
    previous_plan = db.execute("SELECT context FROM plans WHERE prior_id = ?", (prior_id,)).fetchone()
    if previous_plan:
        existing = json.loads(previous_plan[0])
        comparable = {key: value for key, value in context.items() if key != "track"}
        if {key: value for key, value in existing.items() if key != "track"} != comparable:
            raise ValueError("this round already has a different next plan")
        return existing
    db.execute("INSERT OR IGNORE INTO plans VALUES (?, ?)", (prior_id, encode(context)))
    return context


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    receive = sub.add_parser("record")
    for field in ("ledger", "guide", "task", "report"):
        receive.add_argument(field, type=Path)
    choose = sub.add_parser("plan")
    choose.add_argument("ledger", type=Path)
    choose.add_argument("guide", type=Path)
    choose.add_argument("prior_id")
    choose.add_argument("choice", type=Path)
    for command in (receive, choose):
        command.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        guide = load(args.guide)
        if args.command == "record":
            result = record(args.ledger, guide, load(args.task), load_report(args.report))
        else:
            result = plan(args.ledger, guide, args.prior_id, load(args.choice))
        args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
