"""Lock the student's agreed outline and derive coverage from reviewed learning."""

from hashlib import sha256
import json
import re


def snapshot(guide, route):
    if "outline" not in guide:
        return None
    if guide.get("outline_confirmed") is not True:
        raise ValueError("confirm the full study outline before issuing tracked tasks")
    scope = guide.get("outline_scope")
    rows = guide["outline"]
    if not isinstance(scope, str) or not scope.strip() or not isinstance(rows, list) or not rows:
        raise ValueError("the confirmed outline requires its textbook scope and ordered study units")
    units = []
    for row in rows:
        keys = ("id", "part", "topic", "source")
        if not isinstance(row, dict) or any(not isinstance(row.get(k), str) or not row[k].strip() for k in keys):
            raise ValueError("each outline unit requires an id, section, topic and source")
        unit = {key: row[key].strip() for key in keys}
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,29}", unit["id"]) or unit["part"] not in route:
            raise ValueError("invalid outline unit id or section")
        units.append(unit)
    if (list(dict.fromkeys(row["part"] for row in units)) != route
            or [route.index(row["part"]) for row in units] != sorted(route.index(row["part"]) for row in units)
            or len({row["id"] for row in units}) != len(units)
            or len({(row["part"], row["topic"]) for row in units}) != len(units)):
        raise ValueError("outline units must be unique, ordered and cover every section in the original route")
    legacy = guide.get("legacy_evidence", {})
    if (not isinstance(legacy, dict) or any(
        key not in {unit["id"] for unit in units} or not isinstance(task_id, str) or not task_id.strip()
        for key, task_id in legacy.items()
    ) or len(set(legacy.values())) != len(legacy)):
        raise ValueError("legacy evidence must map each confirmed unit to one distinct earlier task")
    value = {"course": guide["course"], "route": route, "scope": scope.strip(), "units": units,
             "legacy_evidence": legacy}
    value["outline_id"] = sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]
    return value


def bind(db, guide, route, *, required=False):
    value = snapshot(guide, route)
    db.execute("CREATE TABLE IF NOT EXISTS outline_lock (slot INTEGER PRIMARY KEY, definition TEXT)")
    stored = db.execute("SELECT definition FROM outline_lock WHERE slot = 1").fetchone()
    if stored and json.loads(stored[0]) != value:
        raise ValueError("the confirmed outline cannot be changed or removed inside this study session")
    if required and not value:
        raise ValueError("mock exams require the confirmed full study outline")
    if value and not stored:
        for (raw,) in db.execute("SELECT receipt FROM reviews"):
            receipt = json.loads(raw)
            if receipt.get("course") != value["course"] or receipt.get("route") != route:
                raise ValueError("previous work belongs to a different course or route")
        db.execute("INSERT INTO outline_lock VALUES (1, ?)", (json.dumps(value, ensure_ascii=False),))
    return value


def coverage(db, outline, *, details=False):
    complete = set()
    by_topic = {(u["part"], u["topic"]): u["id"] for u in outline["units"]}
    reviews = {unit["id"]: [] for unit in outline["units"]}
    for (raw,) in db.execute("SELECT receipt FROM reviews ORDER BY round"):
        receipt = json.loads(raw)
        if receipt.get("outline_id") == outline["outline_id"]:
            unit_id = receipt["unit_id"]
            counts = True
        elif "outline_id" not in receipt:
            unit_id = by_topic.get((receipt["part"], receipt["topic"]))
            counts = outline["legacy_evidence"].get(unit_id) == receipt["task_id"]
        else:
            continue
        if counts and receipt["outcome"] == "objective_met":
            complete.add(unit_id)
        if details and unit_id in reviews:
            reviews[unit_id].append(receipt)
    units = [{**unit, "mastered_for_learning": unit["id"] in complete} for unit in outline["units"]]
    if details:
        for unit in units:
            history = reviews[unit["id"]]
            latest = history[-1] if history else {}
            notes = [note for review in history for note in review_notes(review)]
            unit.update(attempts=len(history), last_outcome=latest.get("outcome"),
                        decision_source=latest.get("decision_source"),
                        last_reviewed=latest.get("recorded_at"),
                        error_notes=list(dict.fromkeys(notes)),
                        mnemonic=latest_detail(history, "mnemonic"),
                        one_liner=latest_detail(history, "one_liner"),
                        review_history=[review["summary"] for review in history if review.get("summary")])
    return units


def review_notes(review):
    notes = review.get("error_notes")
    if isinstance(notes, str):
        return [notes]
    return [note for note in notes if isinstance(note, str)] if isinstance(notes, list) else []


def latest_detail(history, name):
    return next((review[name] for review in reversed(history) if review.get(name)), None)


def next_unit(db, outline):
    return next((unit for unit in coverage(db, outline) if not unit["mastered_for_learning"]), None)


def match(unit, fields):
    if unit is None:
        raise ValueError("all outline units have learning evidence; proceed to mock practice")
    if (fields.get("unit_id"), fields.get("part"), fields.get("topic")) != (
        unit["id"], unit["part"], unit["topic"],
    ):
        raise ValueError(f"continue the next unfinished outline unit: {unit['id']} {unit['topic']}")
