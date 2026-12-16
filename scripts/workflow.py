"""Keep one course workspace and resume the correct phase of the study cycle."""

import sys

# Keep the read-only overview independent of the publishing and desktop stacks.
if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "brief":
    import course_brief
    original_brief = course_brief.brief

    def brief_with_digest(workspace, unit):
        overview = original_brief(workspace, unit)
        digest = workspace.root / "scan-digest.json"
        if digest.is_file():
            overview["scan_digest"] = str(digest.resolve())
        return overview

    course_brief.brief = brief_with_digest
    raise SystemExit(course_brief.main(sys.argv[1], sys.argv[3:]))

import argparse
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import tempfile

from course_brief import CoursePaths
import ai_memory
import course_compiler
import evidence_scan
import exam_types_bridge
import exam_cycle
import feedback_format
import learning_progress as progress
import material_index
import media_extract
import render_books
import render_flashcards
import render_handoff
import render_progress_docx
import render_study_guide
import review_ui
import sprint_direct
import student_materials
import study_outline


TRACKS = ("deep", "sprint")
STUDIO_NAMES = ("学习实验台.html", "全书知识思维导图.html")


def course_meta(db):
    db.execute("CREATE TABLE IF NOT EXISTS course_meta (key TEXT PRIMARY KEY, value TEXT)")


def add_course_state(db, guide, state):
    meta_exists = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='course_meta'").fetchone()
    settings = dict(db.execute("SELECT key,value FROM course_meta")) if meta_exists else {}
    track = settings.get("track", guide.get("track", "deep"))
    raw_days = settings.get("days_left")
    days = int(raw_days) if isinstance(raw_days, str) and raw_days.isascii() and raw_days.isdecimal() else None
    state.update(track=track if track in TRACKS else "deep", materials_count=material_index.count(db),
                 past_exam_count=material_index.count_by_role(db, "past_exam"), days_left=days, countdown_date=settings.get("countdown_date"),
                 pruning_active=days is not None and days <= 3)
    return state


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(data if isinstance(data, bytes) else data.encode("utf-8"))
        os.replace(temporary, path)
    finally:
        if temporary:
            temporary.unlink(missing_ok=True)


def write_json(path, value):
    write(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")


class Workspace(CoursePaths):
    def guide(self):
        if not self.guide_path.is_file():
            raise ValueError("confirm the course outline first")
        guide = progress.load(self.guide_path)
        if guide.get("outline_confirmed") is not True:
            raise ValueError("confirm the draft outline with the student first")
        return guide

    def save_guide(self, guide, student_notes=None, *, legacy_artifacts=True):
        progress.object_value(guide, "guide")
        folder = self.root / "导读"
        notes_path = self.root / "student-notes.json"
        names = ("复习导读.docx", "复习框架.svg", "全书知识思维导图.html", "全书知识思维导图.svg")
        confirmed = guide.get("outline_confirmed") is True
        expanded = confirmed
        if self.guide_path.is_file():
            existing = progress.load(self.guide_path)
            with_baseline = {**existing, "baseline": guide.get("baseline")}
            adding_baseline = (not existing.get("baseline") and guide.get("baseline") is not None
                               and with_baseline == guide)
            if existing.get("outline_confirmed") is True:
                if student_notes is not None:
                    raise ValueError("已有确认课程的导读保留；详细资料用于新课首次确认。")
                if existing == guide:
                    if not legacy_artifacts:
                        return {"outline_confirmed": True, "files": []}
                    self.studio()
                    return {"outline_confirmed": True, "files": [
                        str(folder / name) for name in (*names, STUDIO_NAMES[0]) if (folder / name).is_file()]}
                if not adding_baseline:
                    raise ValueError("the confirmed guide is fixed for this workspace")
                expanded = notes_path.is_file()
                if expanded:
                    student_notes = progress.load(notes_path)
        if student_notes is not None and not confirmed:
            raise ValueError("先确认大纲，再附上带来源的学生资料。")
        files = {}
        if legacy_artifacts:
            chapters = student_materials.prepare(guide, student_notes) if expanded else None
            document, figure = render_study_guide.render_guide(guide, chapters=chapters)
            files = {names[0]: document, names[1]: figure}
            if chapters is not None:
                tree = student_materials.tree(guide, chapters)
                files[names[3]] = student_materials.render_svg(tree)
        self.root.mkdir(parents=True, exist_ok=True)
        if confirmed:
            exam_cycle.status(self.db, guide)
        for name, content in files.items():
            write(folder / name, content)
        if expanded:
            write_json(notes_path, student_notes or {"units": {}})
        write_json(self.guide_path, guide)
        if confirmed and legacy_artifacts:
            self.studio()
        published = (*names, STUDIO_NAMES[0]) if confirmed and legacy_artifacts else tuple(files)
        return {"outline_confirmed": confirmed,
                "files": [str(folder / name) for name in published if (folder / name).is_file()]}

    def status(self):
        guide = progress.load(self.guide_path) if self.guide_path.is_file() else {}
        if guide.get("outline_confirmed") is not True:
            result = ({"action": "confirm_outline", "course": guide.get("course")} if self.guide_path.is_file()
                      else {"action": "start_intake"})
            path = self.db if self.db.is_file() else ":memory:"
            with closing(sqlite3.connect(path)) as db:
                return add_course_state(db, guide, result)
        with exam_cycle.session(self.db, guide) as (db, outline):
            result = add_course_state(db, guide, exam_cycle.assessment(db, outline))
            result["latest_learning"] = progress.latest_receipt(db)
            if result["learning_complete"]:
                return result
            unit = next(unit for unit in result["units"] if not unit["mastered_for_learning"])
            result["next_unit"] = {key: unit[key] for key in ("id", "part", "topic", "source")}
            pending = sprint_direct.pending_learning(db)
            if pending:
                task = json.loads(pending[0])
                result.update(action="wait_for_learning_feedback", learning_task_id=task["task_id"],
                              learning_brief=str(self.root / "带学" / task["task_id"] / "给AI的带学任务.md"))
            else:
                result["action"] = "ask_unit_readiness"
            return result

    def publish_learning(self, task, markdown, previous=None, context=None):
        folder = self.root / "带学" / task["task_id"]
        write_json(folder / "task.json", task)
        brief = folder / "给AI的带学任务.md"
        write(brief, markdown)
        result = {"task_id": task["task_id"], "unit_id": task["unit_id"], "round": task["round"],
                  "files": [str(brief)]}
        if previous:
            student = folder / "复习进度.docx"
            with_basis = {**context, "readiness_basis": progress.readiness_basis(self.guide(), task.get("choice") or context)}
            write(student, render_progress_docx.render(previous, with_basis))
            result["files"].append(str(student))
        return result

    def teach(self, choice, ai_role=None):
        guide = self.guide()
        state = self.status()
        if state["action"] != "ask_unit_readiness":
            raise ValueError("only issue teaching when the course is ready for the next unit; check status")
        unit = state["next_unit"]
        progress.object_value(choice, "student's unit answer")
        study_outline.match(unit, choice)
        ai_role = ai_role if ai_role is not None else choice.get("ai_role")
        if ai_role is not None and (not isinstance(ai_role, str) or ai_role not in render_handoff.AI_ROLES):
            raise ValueError("不支持该带学专长")
        mastery = choice.get("mastery")
        if mastery not in progress.MASTERY:
            raise ValueError("record the student's actual readiness before issuing the handoff")
        progress.text(choice.get("reason"), "reason for this lesson")
        choice = {key: choice[key] for key in ("unit_id", "part", "topic", "mastery", "reason",
                                              "gap", "source_excerpt", "student_goal", "readiness_basis", "track") if key in choice}
        track = choice.get("track", state["track"])
        if track not in TRACKS:
            raise ValueError("track must be deep or sprint")
        if ai_role is not None:
            choice["ai_role"] = ai_role
        choice["track"] = track
        choice["readiness_basis"] = progress.readiness_basis(guide, choice)
        previous = state["latest_learning"]
        context = None
        if previous:
            context = progress.plan(self.db, guide, previous["task_id"], choice)
            identity = sprint_direct.identity_from_context(context)
        else:
            identity = sprint_direct.initial_identity(self, guide, {"outline_id": state["outline_id"], "units": [unit]})
        task = {**identity, "choice": choice, "track": track}
        excerpts = material_index.search_unit(self.db, unit["topic"], unit.get("source", ""), limit=3) if track == "deep" else []
        markdown = render_handoff.render(task, guide, choice, previous, excerpts)
        with exam_cycle.session(self.db, guide) as (db, outline):
            current = study_outline.next_unit(db, outline)
            study_outline.match(current, task)
            if sprint_direct.pending_learning(db) or progress.latest_receipt(db) != previous:
                raise ValueError("learning changed while issuing the task; read current status")
            db.execute("INSERT INTO learning_issues VALUES (?, ?, ?)",
                       (task["task_id"], progress.encode(task), markdown))
        return self.publish_learning(task, markdown, previous, context)

    def recover_learning(self):
        guide = self.guide()
        with exam_cycle.session(self.db, guide) as (db, _):
            row = sprint_direct.pending_learning(db)
            if not row:
                raise ValueError("no outstanding learning handoff to recover")
            previous = progress.latest_receipt(db)
            context = None
            if previous:
                planned = db.execute("SELECT context FROM plans WHERE prior_id = ?", (previous["task_id"],)).fetchone()
                context = json.loads(planned[0])
        task = json.loads(row[0])
        choice = task.get("choice") or context
        if not choice:
            section = next(item for item in guide["topics"] if item["part"] == task["part"])
            choice = {"mastery": section["mastery"], "reason": guide["focus"], "gap": section.get("gap")}
        markdown = row[1] or render_handoff.render(task, guide, choice, previous)
        return self.publish_learning(task, markdown, previous, context)

    def learn_feedback(self, report):
        guide = self.guide()
        report = feedback_format.normalize_report(report, "learning_feedback")
        task_id = report.get("task_id")
        with exam_cycle.session(self.db, guide) as (db, _):
            sprint_direct.learning_issues(db)
            row = db.execute("SELECT task FROM learning_issues WHERE task_id = ?", (task_id,)).fetchone()
        if not row:
            raise feedback_format.FieldError("task_id", "不属于此课程，请确认")
        receipt = progress.record(self.db, guide, json.loads(row[0]), report)
        where = self.root / "带学" / task_id
        if not (where / "receipt.json").is_file():
            write_json(where / "feedback.json", report)
            write_json(where / "receipt.json", receipt)
        self.studio()
        return {"receipt": receipt, "status": self.status()}

    def mock(self, spec):
        plan = exam_cycle.issue(self.db, self.guide(), spec)
        return self.publish_exam(plan)

    def publish_exam(self, plan):
        where = self.root / "模拟" / plan["task_id"]
        brief = where / "给AI的出卷与回传任务.md"
        write_json(where / "plan.json", plan)
        write(brief, exam_cycle.render_brief(plan, self.guide()))
        return {"task_id": plan["task_id"], "mode": plan["mode"], "files": [str(brief)]}

    def recover_exam(self):
        with exam_cycle.session(self.db, self.guide()) as (db, _):
            row = db.execute("SELECT plan FROM exams WHERE result IS NULL").fetchone()
        if not row:
            raise ValueError("no outstanding exam handoff to recover")
        return self.publish_exam(json.loads(row[0]))

    def exam_feedback(self, report, originals=()):
        report = feedback_format.normalize_report(report, "exam_feedback")
        result = exam_cycle.receive(self.db, self.guide(), report)
        where = self.root / "模拟" / result["result"]["task_id"]
        for original in originals:
            name = sha256(original).hexdigest() + ".txt"
            write(where / "原始回传" / name, original)
        write_json(where / "feedback.json", result.pop("report"))
        write_json(where / "result.json", result["result"])
        self.studio()
        return result

    def set_track(self, track, reason=None, *, legacy_artifacts=True):
        if track not in TRACKS:
            raise ValueError("track must be deep or sprint")
        self.root.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.db)) as db, db:
            course_meta(db)
            db.executemany("INSERT OR REPLACE INTO course_meta VALUES (?, ?)",
                           (("track", track), ("track_reason", reason or ""),
                            ("track_updated_at", progress.utc_now())))
        if legacy_artifacts and self.guide_path.is_file() and progress.load(
                self.guide_path).get("outline_confirmed") is True:
            self.studio()
        return self.status()

    def set_countdown(self, days=None, *, legacy_artifacts=True):
        if days is not None and (type(days) is not int or days < 0):
            raise ValueError("剩余天数须为非负整数")
        self.root.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.db)) as db, db:
            course_meta(db)
            progress.save_countdown(db, days)
        state = self.status()
        if legacy_artifacts:
            if state.get("units") is not None:
                self.studio()
            render_books.refresh(self, write, state)
        return {"days_left": state["days_left"], "pruning_active": state["pruning_active"], "status": state}

    def ingest(self, path, **options):
        result = material_index.ingest(self.db, path, **options)
        if self.guide_path.is_file() and progress.load(self.guide_path).get("outline_confirmed") is True:
            self.studio()
        return result

    def search(self, query, limit=5):
        return material_index.search(self.db, query, limit)

    def sprint_learn(self, record):
        receipt, report = sprint_direct.direct_learning(self, record)
        where = self.root / "带学" / receipt["task_id"]
        files = [where / "receipt.json", where / "feedback.json"]
        write_json(files[0], receipt)
        write_json(files[1], report)
        if receipt["round"] > 1:
            files.append(where / "复习进度.docx")
            write(files[-1], render_progress_docx.render(receipt))
        studio = self.studio()
        return {"receipt": receipt, "status": self.status(),
                "files": [*(str(path) for path in files), *studio["files"]]}

    def sprint_exam(self, record):
        result = sprint_direct.direct_exam(self, record)
        where = self.root / "模拟" / result["result"]["task_id"]
        files = [where / "result.json", where / "feedback.json"]
        write_json(files[0], result["result"])
        write_json(files[1], result.pop("report"))
        studio = self.studio()
        return {"result": result["result"], "status": self.status(),
                "files": [*(str(path) for path in files), *studio["files"]]}

    def studio(self, audio_script=False):
        guide = self.guide()
        notes = self.root / "student-notes.json"
        chapters = student_materials.prepare(guide, progress.load(notes) if notes.is_file() else None)
        with exam_cycle.session(self.db, guide) as (db, outline):
            state = add_course_state(db, guide, exam_cycle.assessment(db, outline))
            for chapter, unit in zip(chapters, state["units"]):
                chapter["unit"] = unit
                chapter["excerpts"] = material_index.search_for_unit(db, unit["topic"], unit.get("source", ""), limit=3)
            folder = self.root / "导读"
            html = student_materials.render_studio(guide, chapters, state, review_ui.snapshot(self.root))
            files = [folder / name for name in STUDIO_NAMES]
            for path in files:
                write(path, html)
            if audio_script:
                files.append(folder / "听觉概览讲稿.md")
                write(files[-1], student_materials.audio_script(guide, chapters))
        return {"files": [str(path) for path in files], "status": state}

    def finish(self, confirmed):
        result = exam_cycle.finish(self.db, self.guide(), confirmed)
        write_json(self.root / "结案.json", result)
        self.studio()
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    commands = parser.add_subparsers(dest="command", required=True,
                                     metavar="{" + ",".join(course_compiler.COMMANDS) + "}")
    commands.add_parser("doctor")
    opener = commands.add_parser("open", help="通过仅本机可用的直存服务打开总册")
    opener.add_argument("--no-browser", action="store_true")
    commands.add_parser("inspect-types")
    coverage = commands.add_parser("check-coverage")
    coverage.add_argument("--output", type=Path)
    coverage.add_argument("--strict-quality", action="store_true", help="质检未过时返回失败")
    commands.add_parser("confirm-types").add_argument("input")
    commands.add_parser("pack-type-predict").add_argument("--out", "--output", type=Path)
    commands.add_parser("import-type-return").add_argument("input", type=Path)
    commands.add_parser("brief").add_argument("--unit")
    commands.add_parser("exam-map").add_argument("--output", type=Path)
    build = commands.add_parser("build")
    build.add_argument("--strict-quality", action="store_true", help="质检未过时不出册")
    build.add_argument("--require-types", action="store_true", help="正式出册前要求已确认题型")
    build.add_argument("--from-dir", type=Path)
    build.add_argument("--from-inbox", type=Path)
    build.add_argument("--content", type=Path)
    build.add_argument("--reference-html", type=Path, help="从已有总册的内嵌课程数据重建")
    build.add_argument("--variants")
    build.add_argument("--legacy-split", action="store_true", help="同时生成旧版分册")
    build.add_argument("--html-only", action="store_true", help="仅生成电脑网页版")
    build.add_argument("--days", type=int)
    scan = commands.add_parser("scan", help="扫描资料与提取课堂点题，不生成总册")
    scan.add_argument("--from-dir", type=Path)
    scan.add_argument("--from-inbox", type=Path)
    for route in (build, scan):
        route.add_argument("--force-ocr", action="store_true", help="逐页 OCR，包含文字充足的页面")
        route.add_argument("--ocr-data", type=Path, help="本地 Tesseract 语言数据目录")
        route.add_argument("--ocr-languages", help="例如 chi_sim+eng")
        route.add_argument("--asr-model", type=Path, help="已授权的本地 faster-whisper 模型目录")
    commands.add_parser("scan-status").add_argument("--source")
    evidence = commands.add_parser("evidence-search")
    evidence.add_argument("query")
    evidence.add_argument("--limit", type=int, default=5)
    evidence.add_argument("--source")
    page = commands.add_parser("evidence-page")
    page.add_argument("source")
    page.add_argument("page", type=int)
    page.add_argument("--out", required=True, type=Path)
    page.add_argument("--neighbors", type=int, default=1)
    updates = commands.add_parser("progress")
    updates.add_argument("--track", choices=TRACKS)
    countdown = updates.add_mutually_exclusive_group()
    countdown.add_argument("--days", type=int)
    countdown.add_argument("--clear-days", action="store_true")
    updates.add_argument("--save-memory", type=Path)
    updates.add_argument("--provider")
    updates.add_argument("--list-memories", action="store_true")
    export = commands.add_parser("export")
    export.add_argument("--kind", choices=("study-pack", "skill-pack", "adapter-ui"), required=True)
    export.add_argument("--out", type=Path, required=True)
    export.add_argument("--legacy-split", action="store_true", help="学习包附带已有旧版分册")
    open_inbox_cmd = commands.add_parser("open-inbox", help="自动弹出浏览器资料投递箱，待用户点喂饱后返回收齐的文件清单")
    open_inbox_cmd.add_argument("--course", default="", help="预填课程名称")
    open_inbox_cmd.add_argument("--inbox-root", type=Path, help="投递箱目录（默认 <课程目录>/投递箱）")
    open_inbox_cmd.add_argument("--timeout", type=int, default=900, help="等待喂饱超时秒数（默认 900）")
    open_inbox_cmd.add_argument("--no-browser", action="store_true", help="仅启动服务不自动弹浏览器（供自动化测试）")
    for name, inputs in {
        "status": (), "guide": ("input",), "teach": ("choice",),
        "learn-feedback": ("report",), "mock": ("spec",), "exam-feedback": ("report",),
        "recover-learning": (), "recover-exam": (), "finish": (),
        "set-track": (), "ingest": ("input",), "search": (),
        "sprint-learn": ("record",), "sprint-exam": ("record",), "studio": (),
        "ingest-file": ("input",), "build-books": (), "build-flashcards": (), "hub": (), "list-answers": (),
        "set-countdown": (), "list-memories": (),
    }.items():
        route = commands.add_parser(name)
        for field in inputs:
            route.add_argument(field, type=Path)
        if name == "set-track":
            route.add_argument("track", choices=TRACKS)
            route.add_argument("--reason")
        if name == "set-countdown":
            choice = route.add_mutually_exclusive_group(required=True)
            choice.add_argument("days", nargs="?", type=int)
            choice.add_argument("--clear", action="store_true")
        if name == "teach":
            route.add_argument("--ai-role", choices=render_handoff.AI_ROLES)
        if name in ("ingest", "ingest-file"):
            route.add_argument("--source-id")
            route.add_argument("--title")
            route.add_argument("--origin", choices=material_index.ORIGINS)
            route.add_argument("--doc-role", choices=material_index.DOC_ROLES)
            if name == "ingest":
                route.add_argument("--kind", choices=material_index.KINDS)
            else:
                route.add_argument("--caption")
        if name in ("build-books", "build-flashcards"):
            route.add_argument("--input", type=Path)
        if name == "build-books":
            route.add_argument("--variants")
        if name == "hub":
            route.add_argument("--host", default="0.0.0.0")
            route.add_argument("--port", type=int, default=0)
            route.add_argument("--no-browser", action="store_true")
            route.add_argument("--mode", choices=("auto", "native", "browser"), default="auto")
        if name == "list-memories":
            route.add_argument("--limit", type=int, default=20)
        if name == "search":
            route.add_argument("query")
            route.add_argument("--limit", type=int, default=5)
        if name == "studio":
            route.add_argument("--audio-script", action="store_true")
        if name == "finish":
            route.add_argument("--student-confirmed", action="store_true")
        if name == "guide":
            route.add_argument("--student-notes", type=Path)
        if name in ("learn-feedback", "exam-feedback"):
            route.add_argument("--supplement", type=Path, action="append", default=[])
    argv = sys.argv[1:]
    if len(argv) >= 2 and argv[0] == "open" and argv[1] not in course_compiler.COMMANDS:
        argv = [argv[1], "open", *argv[2:]]
    args = parser.parse_args(argv)
    workspace = Workspace(args.workspace)
    command = args.command
    try:
        if command == "open":
            result = {"ok": True, "message": "v6.9 起复习总册为单文件离线 HTML，直接用系统浏览器打开即可（无需桌面壳启动器）。"}
        elif command == "doctor":
            result = course_compiler.doctor(workspace)
        elif command == "brief":
            result = course_compiler.brief(workspace, args.unit)
            result["exam_types_status"] = exam_types_bridge.inspect(workspace, course_compiler.read(workspace.root / review_ui.SNAPSHOT))
        elif command == "inspect-types":
            result = exam_types_bridge.inspect(workspace, course_compiler.read(workspace.root / review_ui.SNAPSHOT))
        elif command == "confirm-types":
            result = exam_types_bridge.save(workspace,args.input)
        elif command == "pack-type-predict":
            result = exam_types_bridge.pack(workspace,args.out)
        elif command == "import-type-return":
            result = exam_types_bridge.save(workspace,args.input,external=True)
        elif command == "check-coverage":
            result = course_compiler.quality_check(workspace, strict=args.strict_quality)
            if args.output:
                write_json(args.output,result)
        elif command == "exam-map":
            result = course_compiler.exam_map(workspace)
            if args.output:
                write_json(args.output, result)
        elif command == "build":
            result = course_compiler.build(workspace, args, write, write_json)
        elif command == "scan":
            result = course_compiler.scan_only(workspace, args, write_json)
        elif command == "scan-status":
            result = {"sources": evidence_scan.scan_status(workspace, args.source)}
        elif command == "evidence-search":
            result = evidence_scan.search(workspace, args.query, args.limit, source_id=args.source)
        elif command == "evidence-page":
            result = {"files": evidence_scan.page_images(workspace, args.source, args.page, args.out, args.neighbors)}
        elif command == "progress":
            result = course_compiler.update_progress(workspace, args)
        elif command == "export":
            if args.kind == "adapter-ui":
                from drop_adapter import render_ui
                result = render_ui(args.out)
            else:
                result = course_compiler.export(workspace, args, write)
        elif command == "open-inbox":
            from drop_adapter import open_inbox
            sys.stderr.reconfigure(encoding="utf-8")
            inbox_root = args.inbox_root or (workspace.root / "投递箱")
            result = open_inbox(
                inbox_root,
                course=args.course,
                open_browser=not args.no_browser,
                timeout_seconds=args.timeout,
            )
        elif command == "guide":
            notes = progress.load(args.student_notes) if args.student_notes else None
            result = workspace.save_guide(progress.load(args.input), notes)
        elif command == "teach":
            result = workspace.teach(progress.load(args.choice), args.ai_role)
        elif command == "learn-feedback":
            result = workspace.learn_feedback(feedback_format.load_report(
                args.report, "learning_feedback", args.supplement
            ))
        elif command == "mock":
            result = workspace.mock(progress.load(args.spec))
        elif command == "exam-feedback":
            originals = tuple(item.read_bytes() for item in (args.report, *args.supplement))
            result = workspace.exam_feedback(feedback_format.decode_reports(originals, "exam_feedback"), originals)
        elif command == "set-track":
            result = workspace.set_track(args.track, args.reason)
        elif command == "set-countdown":
            result = workspace.set_countdown(args.days)
        elif command == "ingest":
            result = workspace.ingest(args.input, source_id=args.source_id, title=args.title,
                                      kind=args.kind, origin=args.origin, doc_role=args.doc_role)
        elif command == "ingest-file":
            result = media_extract.ingest(workspace, args.input, source_id=args.source_id, title=args.title,
                                          origin=args.origin, caption=args.caption, doc_role=args.doc_role)
            if (result.get("doc_role") == "past_exam" and not result.get("needs_teleagent_native_pdf")
                    and args.input.suffix.lower() not in (".md", ".txt", ".json")
                    and workspace.status().get("units") is not None):
                workspace.studio()
        elif command == "build-books":
            result = render_books.build(workspace, write, args.input, args.variants)
        elif command == "build-flashcards":
            result = render_flashcards.build(workspace, write, args.input)
        elif command == "list-memories":
            result = ai_memory.list_memories(workspace, limit=args.limit)
        elif command == "list-answers":
            result = {"answers": [], "note": "v6.9 起离线总册内置本地答疑与笔记，不再依赖旧版 Study Hub 服务。"}
        elif command == "hub":
            result = {"ok": False, "note": "v6.9 为零后端单文件离线架构，请直接打开生成的复习总册 HTML，或使用 open-inbox 投递资料。"}
        elif command == "search":
            result = workspace.search(args.query, args.limit)
        elif command in ("sprint-learn", "sprint-exam"):
            result = getattr(workspace, command.replace("-", "_"))(progress.load(args.record))
        elif command == "studio":
            result = workspace.studio(args.audio_script)
        elif command == "finish":
            result = workspace.finish(args.student_confirmed)
        else:
            result = getattr(workspace, command.replace("-", "_"))()
        if command in course_compiler.COMMANDS:
            sys.stdout.reconfigure(encoding="utf-8")
        print(json.dumps(result, ensure_ascii=command not in course_compiler.COMMANDS, indent=2))
        if getattr(args, "strict_quality", False) and not result.get("quality_report", {}).get("passed", False):
            raise SystemExit(3)
    except feedback_format.FieldError as error:
        print(json.dumps({"accepted": False, "field": error.field, "message": str(error)}, ensure_ascii=True))
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as error:
        if command in course_compiler.COMMANDS:
            sys.stdout.reconfigure(encoding="utf-8")
            print(json.dumps({"accepted": False, "message": "无法完成这一步，请检查课程资料和输出路径。",
                              "detail": str(error)}, ensure_ascii=False))
            raise SystemExit(2) from None
        parser.error(str(error))


if __name__ == "__main__":
    main()
