"""Audit the student-facing course before publishing a standalone portal."""

from base64 import b64decode
from binascii import Error as Base64Error
from functools import lru_cache
from html.parser import HTMLParser
from importlib import import_module
from io import BytesIO
import json
from pathlib import Path
import re
import struct
from xml.etree import ElementTree

import crash_course
import quiz_content

import review_ui
from asset_packer import ASSETS, STUDIO_ART, studio_image_format
from theme_registry import THEMES, detect_discipline

LIMIT = 5
LEAKS = {
    "internal-code": re.compile(r"(?<![\w-])U\d{2,}(?:[-_.](?:S|Q|P|C)?\d+)*(?![\w-])", re.I | re.ASCII),
    "local-path": re.compile(r"(?:(?<![A-Za-z0-9])[A-Z]:[\\/]|/(?:Users|home)/[^/\s]+/|(?:原件|素材图库)[\\/])", re.I),
    "forbidden-copy": re.compile(r"验收|演示|测试题单|NotebookLM|API\s*Key|"
                                 r"作为(?:一个|一名)?\s*(?:AI助手|AI语言模型|人工智能助手|语言模型)|"
                                 r"(?:复制|粘贴|发送)(?:以下|上述|这段)?(?:内容|提示词|文字)?(?:给|到)\s*(?:聊天\s*)?(?:AI|ChatGPT|DeepSeek)|"
                                 r"你是(?:一个|一名)?(?:专业的)?(?:复习助手|AI助手)|以下是(?:我)?为你(?:整理|生成)的", re.I),
    "raw-markdown": re.compile(r"\*{2,}"),
}
VISIBLE = frozenset({
    "course", "title", "subtitle", "source_note", "scope", "source", "page",
    "topic", "body", "heading", "label", "caption", "imageCaption", "memory_hook", "alt",
    "q", "a", "prompt", "answer", "options", "buckets", "examples", "intro", "summary",
    "hint", "warn", "note", "notes", "point", "bullets", "points", "one_sentence",
    "intuition", "must_memorize", "cram_points", "cram", "must", "fullAnswer", "explanation",
    "key_points", "guided_prompts", "guidedPrompts", "exam_advice", "slide_view", "book_view",
    "framework", "sample_answer", "scoring_points", "common_mistakes", "model_answer",
    "intro_flow", "cross_summary", "location", "plainHook", "oneLineTakeaway", "core", "pitfalls",
    "crashOverview", "crash", "question", "why", "trap_tip", "formula_chain", "teacherHighlights",
})
V52_VISIBLE = frozenset({
    "teacher_key_points", "tables", "flow_chain", "grid_cards", "inline_checks", "one_sentence_list",
    "source_audit", "sprint_priority", "cross_summary_structured", "plain_logic", "mnemonic",
    "recite_skeleton", "linked_small_questions", "source_trace", "full_analysis", "common_traps",
})
V52_LEAK = re.compile(r"测试|Base\s*URL|localStorage|\b(?:JSON|Markdown)\b", re.I)
STRUCTURAL = frozenset({"id", "unit", "unit_id", "chapter", "chapter_id", "section_id", "sectionRef",
                        "sourceRef", "checkKey", "anchor", "src", "file", "asset_id",
                        "providers", "sourceLabels", "coverage_report", "assetAliases", "markdown"})
MARKDOWN = re.compile(r"\*\*([^*\r\n]+)\*\*")
TEMPLATE = re.compile(
    r"怎样用自己的话讲清|如果由你来.{0,8}解释.{0,32}会怎么|先说依据[，、 ]*再举一个例子|"
    r"先说明原因[，、 ]*再举例|用自己的话.{0,4}(?:解释|说说).{0,30}(?:例子|例说明)")
AUDIO_ABSENT = re.compile(r"(?:暂未|尚未|未提供|没有)(?:录入|整理|提交|上传|收到|收录)?(?:单独)?(?:课堂)?录音")
AUDIO_SOURCE = re.compile(r"(?:课堂录音|录音转写|课堂转写|课上录音)")


def visible_fields(value, path=(), within=False):
    """Walk visible prose without inspecting IDs, asset locations, or base64 data."""
    if isinstance(value, str):
        if within:
            yield ".".join(path), value
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from visible_fields(item, (*path, str(index + 1)), within)
    elif isinstance(value, dict):
        for key, item in value.items():
            if key not in STRUCTURAL:
                yield from visible_fields(item, (*path, key), within or key in VISIBLE or key in V52_VISIBLE)


class VisibleMarkup(HTMLParser):
    """Collect initial page copy, including accessible control labels."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ignore = 0
        self.copy = []
        self.remote = False
        self.launcher_link = False
        self.courses = []
        self.read_course = False
        self.scripts = []
        self.read_script = False

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            attributes = dict(attrs)
            self.read_course = attributes.get("id") == "qimo-course"
            self.read_script = not self.ignore and "src" not in attributes and attributes.get("type", "") in {
                "", "text/javascript", "application/javascript", "module",
            }
            if self.read_course:
                self.courses.append(None)
        for name, value in attrs:
            if not value:
                continue
            resource = name in {"src", "poster", "background", "xlink:href"} or (
                name == "href" and tag in {"image", "feimage", "use", "link", "base"}) or (
                name == "data" and tag == "object")
            if resource and _REMOTE.match(value.strip()):
                self.remote = True
            if name == "srcset" and _REMOTE_SRCSET.search(value):
                self.remote = True
            if name == "style" and _REMOTE_CSS.search(value):
                self.remote = True
            if name in {"href", "download", "action", "src"} and _LEGACY_LAUNCHER.search(value):
                self.launcher_link = True
        if tag in {"script", "style", "template"}:
            self.ignore += 1
        elif not self.ignore:
            self.copy.extend(value for name, value in attrs
                             if name in {"title", "aria-label", "placeholder", "alt"} and value)

    def handle_endtag(self, tag):
        if tag == "script":
            self.read_course = False
            self.read_script = False
        if tag in {"script", "style", "template"}:
            self.ignore = max(0, self.ignore - 1)

    def handle_data(self, data):
        if self.read_script:
            self.scripts.append(data)
        if self.read_course:
            try:
                self.courses[-1] = json.loads(data)
            except (ValueError, RecursionError):
                self.courses[-1] = None
        if not self.ignore and data.strip():
            self.copy.append(data.strip())


# Official chat destinations are user-initiated links. Only resources loaded by
# the page and the offline theme data are checked as external dependencies.
_NETWORK = r"(?:(?:https?|ftp|wss?):)?//"
_REMOTE = re.compile(r"^" + _NETWORK, re.I)
_REMOTE_SRCSET = re.compile(r"(?:^|[\s,])" + _NETWORK, re.I)
_REMOTE_CSS = re.compile(r"""(?:url\(\s*|@import\s+)['"]?\s*""" + _NETWORK, re.I)
_PLACEHOLDER = re.compile(
    r"(?<![\w.])__(?!QIMO_THEME_BUNDLE__)[A-Z][A-Z0-9_]*__|\{\{\s*[A-Za-z_][\w.-]*\s*\}\}|@@[A-Z][A-Z0-9_]*@@")
_REMOTE_IMAGE = re.compile(r"""\b(?:src|poster)\s*=\s*['"]?\s*""" + _NETWORK, re.I)
_AUTOSAVE = re.compile(r"\bwindow\.scheduleAutoOverwriteHTML\s*=\s*(?:function\b|\(\s*\)\s*=>)")
_LEGACY_LAUNCHER = re.compile(r"\.cmd\b|(?:双击|重新打开|请用)[^。！\n]{0,35}(?:直存)?启动器", re.I)
_STUDIO_URI = re.compile(r"data:image/(webp|png);base64,([A-Za-z0-9+/=]+)")


def _webp(value):
    prefix = "data:image/webp;base64,"
    if not isinstance(value, str) or not value.startswith(prefix):
        return False
    try:
        blob = b64decode(value[len(prefix):], validate=True)
    except (ValueError, Base64Error):
        return False
    return (len(blob) >= 20 and blob[:4] == b"RIFF" and blob[8:12] == b"WEBP"
            and int.from_bytes(blob[4:8], "little") + 8 == len(blob))


def _inspect_bundle(bundle, report, location):
    if not isinstance(bundle, dict):
        report("theme-bundle", location, "缺少 themeBundle 课程主题数据。")
        return
    themes = bundle.get("themes")
    key = bundle.get("detectedDiscipline")
    if not (isinstance(themes, dict) and set(themes) == set(THEMES) and isinstance(key, str) and key in themes):
        report("theme-bundle", location, "主学科无效或缺少学科主题。")
    elif not all(isinstance(row, dict) and row.get("id") == name
                 and all(row.get(k) for k in ("name", "enSeries", "volTag", "paletteLight", "paletteDark", "story"))
                 and isinstance(row.get("verticalKeywords"), list) and len(row["verticalKeywords"]) == 4
                 and isinstance(row.get("accords"), list) and len(row["accords"]) == 3
                 for name, row in themes.items()):
        report("theme-bundle", location, "学科故事、调色板或关键词不完整。")
    if not isinstance(bundle.get("quotes"), list) or not bundle["quotes"]:
        report("theme-bundle", location, "缺少离线名言。")
    art = bundle.get("quoteBackdrops")
    cover = bundle.get("coverDataUri")
    if (cover != "" and not _webp(cover)) or not (
            isinstance(art, list) and len(art) <= 4 and
            all(isinstance(row, dict) and row.get("id") and row.get("label") and row.get("mood")
                and _webp(row.get("dataUri")) for row in art)):
        report("theme-image", location, "封面或画报底图不是有效的内嵌 WebP，或底图多于四张。")
    raw = json.dumps(bundle, ensure_ascii=False)
    if re.search(r'https?://|"\s*' + _NETWORK, raw, re.I):
        report("external-image", location, "离线主题中包含网络地址。")
    if _PLACEHOLDER.search(raw):
        report("placeholder", location, "主题数据含未替换占位符。")


def _studio_uri(value):
    match = _STUDIO_URI.fullmatch(value) if isinstance(value, str) else None
    if match:
        try:
            return studio_image_format(b64decode(match[2], validate=True)) == match[1]
        except (ValueError, Base64Error):
            pass
    return False


_GOLDEN_STUDIO = {"hero_popout_starling", "pet_idle", "pet_study", "pet_cheer", "pet_celebrate",
                  "boss_slime", "boss_golem", "boss_dragon"}


def inspect_golden(parser, report):
    if parser is not None:
        if not any(_AUTOSAVE.search(script) for script in parser.scripts):
            report("autosave-engine", "总册", "缺少内嵌的 HTML 原地自动覆盖脚本。")
        if parser.launcher_link or any(_LEGACY_LAUNCHER.search(text) for text in (*parser.copy, *parser.scripts)):
            report("autosave-legacy", "总册", "仍有旧版启动方式的说明。")


def _inspect_studio_art(bundle, embedded, assets, golden, report):
    if not isinstance(bundle, dict):
        return
    for key, directory in STUDIO_ART.items():
        if not golden and key != "studioArt":
            continue
        art = bundle.get(key, {})
        if not isinstance(art, dict) or ((assets / directory).is_dir() and not art):
            report("studio-art-missing", key, "缺少本地离线精装素材。")
        elif not all(isinstance(name, str) and name and _studio_uri(value) for name, value in art.items()):
            report("studio-art-invalid", key, "精装素材须为有效的内嵌 WebP 或 PNG。")
        if isinstance(embedded, dict) and embedded.get(key) != bundle.get(key):
            report("studio-art-embedded", key, "页面精装素材与课程数据不一致。")


def inspect_theme(payload, page="", *, parser=None, golden=False, assets=ASSETS):
    """Validate both the compiler data and the actual serialized course, including rebuilds."""
    errors = []

    def report(code, location, message):
        errors.append(dict(code=code, location=location, message=message))

    bundle = payload.get("themeBundle")
    _inspect_bundle(bundle, report, "课程数据")
    embedded_bundle = None
    sources = [payload]
    if page:
        if parser is None:
            parser = VisibleMarkup()
            parser.feed(page)
            parser.close()
        if len(parser.courses) != 1 or not isinstance(parser.courses[0], dict):
            report("theme-bundle", "总册", "页面缺少唯一、合法的课程 JSON。")
        else:
            embedded = parser.courses[0]
            sources.append(embedded)
            embedded_bundle = embedded.get("themeBundle")
            if any(embedded.get(key) != payload.get(key) for key in ("course", "id")):
                report("cross-course-leak", "总册", "页面课程名或身份与本课不一致。")
            if embedded_bundle != bundle:
                report("cross-course-leak", "学科主题", "页面主题与本课不一致。")
                _inspect_bundle(embedded_bundle, report, "总册")
        if parser.remote or _REMOTE_CSS.search(page) or _REMOTE_IMAGE.search(page):
            report("external-image", "总册", "页面引用了外部资源。")
        if _PLACEHOLDER.search(page):
            report("placeholder", "总册", "页面中含未替换占位符。")
    if golden:
        inspect_golden(parser, report)
        art = bundle.get("studioArt") if isinstance(bundle, dict) else None
        missing = _GOLDEN_STUDIO.difference(art if isinstance(art, dict) else ())
        if missing:
            report("golden-studio-missing", "studioArt", "缺少必备立绘 " + ", ".join(sorted(missing)))
        icon = Path(assets).parent / "android/res/mipmap-xxxhdpi/ic_launcher.png"
        try:
            valid_icon = studio_image_format(icon.read_bytes()) == "png"
        except OSError:
            valid_icon = False
        if not valid_icon:
            report("golden-launcher-icon", "Android", "缺少有效的 xxxhdpi 桌面图标 ic_launcher.png。")
    _inspect_studio_art(bundle, embedded_bundle, Path(assets), golden, report)
    for source in sources:
        pictures = source.get("pictures") or {}
        if isinstance(pictures, dict) and any(
                isinstance(p, dict) and _REMOTE.match(str(p.get("src", "")).strip()) for p in pictures.values()):
            report("external-image", "课程原图", "原图引用了外部图片。")
            break
    # Cross-discipline isolation check: guarantee course name, splash & discipline metadata match THIS course 100%
    course_name = str(payload.get("course") or "").strip()
    disc_id = bundle.get("detectedDiscipline") if isinstance(bundle, dict) else ""
    disc_meta = (bundle.get("themes") or {}).get(disc_id) if isinstance(bundle, dict) else None
    expected = detect_discipline(course_name)
    if expected != "editorial" and expected != disc_id:
        report("cross-course-leak", "学科主题", "主学科与课程名称不一致。")
    if not course_name:
        report("course-missing", "课程数据", "缺少课程名称 course 字段。")
    if not isinstance(disc_meta, dict) or not str(disc_meta.get("enSeries") or "").strip():
        report("discipline-meta-missing", "学科主题", f"学科 {disc_id!r} 缺少英文刊头 enSeries。")
    if page and disc_id and disc_id != "earth" and not re.search(r"地质|矿床|矿物|岩石", course_name):
        if "说明图中的矿床成因类型" in page:
            report("cross-course-leak", "总册", "非地学课程中检测到残留的地质学默认题干文案。")
        if '>EARTH CHRONICLES</div>' in page:
            report("cross-course-splash-leak", "开屏动画", "非地学课程静态开屏中检测到硬编码 EARTH CHRONICLES。")
    return {"passed": not errors, "errors": errors}


def question_front(value):
    value = MARKDOWN.sub(r"\1", str(value or "")).strip()
    return bool(value and (
        value.endswith(("?", "？")) or
        re.search(r"^(?:请|试)?(?:简述|试述|论述|分析|说明|比较|列举|写出|判断|计算|指出|画出|解释|辨析|描述|填入|选择)", value)
        or re.search(r"什么|如何|怎样|为何|为什么|哪[些个项一]", value)
    ))


def template_key(value):
    value = re.sub(r"[「『“《][^」』”》]+[」』”》]", "某处", value)
    value = re.sub(r"^[\d.、 ]+|\d+", "", value)
    value = re.sub(r"[\W_]", "", value)
    if TEMPLATE.search(value):
        return "通用解释后举例"
    return value


def inspect_v52(data, report, stats):
    def list_rows(value):
        return value if isinstance(value, list) else []

    def nonblank(value):
        return isinstance(value, str) and bool(value.strip())

    def table(table, location):
        headers = table.get("headers") if isinstance(table, dict) else None
        rows = table.get("rows") if isinstance(table, dict) else None
        if not (headers and isinstance(headers, list) and all(map(nonblank, headers)) and
                rows and isinstance(rows, list) and all(
                    isinstance(row, list) and len(row) == len(headers) and all(
                        isinstance(cell, (str, int, float)) and not isinstance(cell, bool) for cell in row)
                    for row in rows)):
            report("table-shape", location, "对比表须有非空表头和数据行，每行列数须与表头一致。", advisory=True)
        else:
            stats["tables"] += 1

    def skeleton(item, location):
        if "recite_skeleton" not in item:
            if any(item.get(key) for key in ("plain_logic", "mnemonic")):
                report("recite-skeleton", location, "三层抢记卡缺少背诵骨架。", advisory=True)
            return
        parts = item["recite_skeleton"]
        if not (parts and isinstance(parts, list) and all(isinstance(part, dict) and
                nonblank(part.get("title")) and nonblank(part.get("one_line")) for part in parts)):
            report("recite-skeleton", location, "背诵骨架须包含分点标题和一句话采分点。", advisory=True)
        else:
            stats["recall_cards"] += 1

    for index, (chapter, _) in enumerate(review_ui.chapter_ids(data), 1):
        location = f"第 {index} 章"
        for section_index, section in enumerate(list_rows(chapter.get("full_sections")), 1):
            if not isinstance(section, dict) or "tables" not in section:
                continue
            tables = section["tables"]
            if not isinstance(tables, list):
                report("table-shape", f"{location}第 {section_index} 节", "对比表须按列表编排。", advisory=True)
            for table_index, value in enumerate(list_rows(tables), 1):
                table(value, f"{location}第 {section_index} 节第 {table_index} 张表")
        for quiz_index, item in enumerate(list_rows(chapter.get("quizzes")), 1):
            if isinstance(item, dict):
                skeleton(item, f"{location}第 {quiz_index} 题")
    cross = data.get("cross_summary_structured")
    if isinstance(cross, dict):
        for index, block in enumerate(list_rows(cross.get("blocks")), 1):
            if isinstance(block, dict) and "table" in block:
                table(block["table"], f"跨章串联第 {index} 组")
    essays = data.get("essay_zone")
    if isinstance(essays, dict):
        essays = essays.get("questions") or essays.get("items")
    for index, item in enumerate(list_rows(essays), 1):
        if isinstance(item, dict):
            skeleton(item, f"压轴大题第 {index} 题")



def inspect_exam_bank(data, payload, chapters, report):
    declaration = data.get("exam_question_types")
    if isinstance(declaration, dict):
        declaration = [] if declaration.get("has_explicit_types") is False else declaration.get("types")
    declared = list(quiz_content.rows(declaration))
    for resolution in (payload.get("exam_type_resolution"), data.get("exam_types_status")):
        if isinstance(resolution, dict) and (
            resolution.get("locked_protocol") or resolution.get("locked") or
            resolution.get("status") == "locked" or resolution.get("source_label") == "书稿中的已知题型"
        ):
            declared.extend(quiz_content.rows(resolution.get("question_types") or resolution.get("types")))

    def kind(entry):
        name = entry.get("type") or entry.get("name") if isinstance(entry, dict) else entry
        return quiz_content.canonical(name) or quiz_content.string(name)

    questions = [quiz for chapter in chapters for quiz in chapter["quiz"] if not quiz.get("generated")]
    present = {kind(quiz) for quiz in questions}
    for name in dict.fromkeys(filter(None, map(kind, declared))):
        if name not in present:
            report("locked-type-empty", name, f"已锁定题型「{name}」在自测题库中为 0 题。")

    pictures = payload.get("pictures", {})

    @lru_cache(maxsize=None)
    def valid_picture(asset):
        picture = pictures.get(asset, {})
        if picture.get("role") == "study_illustration":
            return False
        header, sep, content = picture.get("src", "").partition(",")
        if not sep or not re.fullmatch(r"data:image/[\w.+-]+;base64", header):
            return False
        try:
            raw = b64decode(content, validate=True)
            if header == "data:image/svg+xml;base64":
                return ElementTree.fromstring(raw).tag.split("}")[-1] == "svg"
            try:
                Image = import_module("PIL.Image")
            except ImportError:
                if header == "data:image/png;base64":
                    return raw.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR") and raw.endswith(b"IEND\xaeB`\x82")
                if header == "data:image/jpeg;base64":
                    return raw.startswith(b"\xff\xd8\xff") and raw.endswith(b"\xff\xd9")
                if header == "data:image/gif;base64":
                    return raw.startswith((b"GIF87a", b"GIF89a")) and raw.endswith(b";") and len(raw) > 14
                if header == "data:image/webp;base64":
                    return len(raw) >= 20 and raw[:4] == b"RIFF" and raw[8:12] == b"WEBP" and struct.unpack_from("<I", raw, 4)[0] + 8 == len(raw)
                if header == "data:image/bmp;base64":
                    return len(raw) >= 26 and raw.startswith(b"BM") and struct.unpack_from("<I", raw, 2)[0] == len(raw)
                return False
            with Image.open(BytesIO(raw)) as image:
                image.verify()
            return True
        except (Base64Error, OSError, SyntaxError, ValueError, ElementTree.ParseError):
            return False

    for quiz in [*questions, *payload.get("essay_zone", [])]:
        if kind(quiz) != "识图题":
            continue
        ref = quiz_content.picture_ref(quiz)
        if not ref or not valid_picture(ref["id"]):
            report("diagram-original-missing", f"识图题 · {quiz['q']}",
                   "识图题须绑定可读取的课堂或教材原图。")


def inspect_crash(payload, parser, report, stats):
    chapters = [c for c in payload.get("chapters", []) if not c.get("gallery")]
    stats["crash_chapters"] = []
    if not chapters:
        return
    if parser and len(parser.courses) == 1 and isinstance(parser.courses[0], dict):
        embedded = parser.courses[0]
        actual = [(c.get("id"), c.get("crash")) for c in embedded.get("chapters") or []
                  if isinstance(c, dict) and not c.get("gallery")]
        if (actual != [(c.get("id"), c.get("crash")) for c in chapters]
                or embedded.get("crashOverview") != payload.get("crashOverview")):
            report("crash-embedded", "总册", "页面速成数据与课程不一致，请重新编译。")
    total = 0
    for index, chapter in enumerate(chapters, 1):
        location = f"第 {index} 章"
        crash = chapter.get("crash")
        if not isinstance(crash, dict) or not crash:
            report("crash-missing", location, "缺少速成学习数据。")
            continue
        hook = crash.get("plainHook")
        if not isinstance(hook, str) or not hook.strip() or len(hook) > 70:
            report("crash-hook", location, "白话直觉须为 1 至 70 字。")
        if chapter.get("pending"):
            continue
        sections = chapter.get("full", [])
        try:
            rows = crash["skeleton"]
            if (not isinstance(rows, list) or len(rows) > 6 or
                    not isinstance(crash["oneLineTakeaway"], str) or len(crash["oneLineTakeaway"]) > 85 or
                    not isinstance(crash["pitfalls"], list) or len(crash["pitfalls"]) > 3 or
                    any(not isinstance(p, str) or len(p) > 60 for p in crash["pitfalls"]) or
                    not isinstance(crash["quickChecks"], list) or len(crash["quickChecks"]) > 3 or
                    any(not q["q"].strip() or not q["a"].strip() for q in crash["quickChecks"]) or
                    any(type(row["sourceSectionIdx"]) is not int
                        or not 0 <= row["sourceSectionIdx"] < len(sections)
                        or row.get("anchorId") != (sections[row["sourceSectionIdx"]].get("anchorId")
                                                  or f'point-{row["sourceSectionIdx"]}')
                        or not isinstance(row["keywords"], list) or len(row["warn"]) > 50
                        or not 0 < len(row["core"].strip()) <= 65 for row in rows)):
                raise ValueError
            full, short = crash_course.full_char_count(chapter), crash_course.crash_char_count(crash)
            if not 3 <= crash["estMinutes"] <= 12:
                raise ValueError
            total += crash["estMinutes"]
        except (KeyError, TypeError, AttributeError, ValueError):
            report("crash-structure", location, "速成字段、主干长度、原文索引或阅读时长有误。")
            continue
        stats["crash_chapters"].append({"chapter": chapter["title"], "full": full, "crash": short})
        if (crash.get("fullCharCount") != full or crash.get("crashCharCount") != short
                or crash.get("compressionRatio") != (round(short/full, 4) if full else 0)):
            report("crash-count", location, "速成字数或比例与实际内容不符。")
        if (full and short >= full) or (full >= 400 and (not rows or short >= full * .65)):
            report("crash-compression", location, "速成字数须少于详细版。长章须有主干，且字数低于详细版的 65%。")
    overview = payload.get("crashOverview")
    if (not isinstance(overview, dict) or not isinstance(overview.get("steps"), list)
            or len(overview["steps"]) != 3 or overview.get("estMinutes") != total):
        report("crash-overview", "总册", "速成三步路线缺失或总时长不符。")


def inspect(data, payload, coverage, page="", *, strict=False, golden=False):
    errors, warnings, seen = [], [], set()
    stats = {"checks": 9 if strict else 7, "chapter_quiz_counts": [], "cards": 0, "tables": 0, "recall_cards": 0,
             "guided_prompts": 0, "guided_sections": 0,
             "illustration_coverage": coverage.get("illustration_coverage", {}),
             "pictures": payload.get("image_optimization", {}),
             "facts": {key: payload.get(key, False) for key in
                       ("has_teacher_audio", "has_teacher_highlights", "has_past_exams")}}

    def report(code, location, message, *, advisory=False):
        issue = (code, location, message)
        if issue not in seen:
            seen.add(issue)
            target = warnings if advisory and not strict else errors
            target.append(dict(code=code, location=location, message=message))

    if data.get("course") and payload.get("course") and data["course"] != payload["course"]:
        report("cross-course-leak", "课程名称", "书稿与总册名称不一致。")
    expected_copy = dict(visible_fields(payload, ("总册",)))
    copy = list(visible_fields(data)) + list(expected_copy.items())
    parser = None
    if page:
        parser = VisibleMarkup()
        parser.feed(page)
        parser.close()
        copy.extend(("页面", line) for line in parser.copy)
        if len(parser.courses) == 1 and isinstance(parser.courses[0], dict):
            actual = dict(visible_fields(parser.courses[0], ("总册",)))
            if actual != expected_copy:
                copy.extend(actual.items())
                if any(actual.get(loc) != expected_copy.get(loc) for loc in actual.keys() | expected_copy.keys()
                       if loc.startswith("总册.chapters.")):
                    report("cross-course-leak", "总册", "页面章节与本课内容不一致。")
    theme = inspect_theme(payload, page, parser=parser, golden=golden)
    stats["theme_passed"] = theme["passed"]
    for issue in theme["errors"]:
        report(**issue)
    for location, value in copy:
        cleaned = re.sub(r"[\u200b-\u200d\ufeff]", "", MARKDOWN.sub(r"\1", value))
        if V52_VISIBLE.intersection(location.split(".")) and V52_LEAK.search(cleaned):
            report("forbidden-copy", location, "可见文字含内部用语。")
        for code, pattern in LEAKS.items():
            if pattern.search(cleaned):
                report(code, location, {
                    "internal-code": "可见文字含内部章节编号。",
                    "local-path": "可见文字含本地资料路径。",
                    "forbidden-copy": "可见文字含内部用语。",
                    "raw-markdown": "可见文字含未配对的 Markdown 星号。",
                }[code])
                # Report the location and category only, never echo a leaked path.

    inspect_v52(data, report, stats)
    inspect_crash(payload, parser, report, stats)

    for key, actual in stats["facts"].items():
        declared = data.get(key)
        if isinstance(declared, bool) and declared != actual:
            report("fact-disagreement", key, "书稿的事实声明与已索引资料不一致。")
    for location, text in visible_fields(data):
        if ((AUDIO_ABSENT.search(text) and stats["facts"]["has_teacher_audio"])
                or (location.endswith((".source", ".page")) and AUDIO_SOURCE.search(text)
                    and not AUDIO_ABSENT.search(text) and not stats["facts"]["has_teacher_audio"])):
            report("fact-disagreement", location, "录音口径与已索引资料不一致。")

    chapters = {chapter["id"]: chapter for chapter in payload.get("chapters", []) if not chapter.get("gallery")}
    if strict:
        inspect_exam_bank(data, payload, chapters.values(), report)
    for index, chapter in enumerate(chapters.values(), 1):
        count = len(chapter["quiz"])
        stats["chapter_quiz_counts"].append({"chapter": chapter["title"], "count": count})
        if count < LIMIT:
            report("quiz-minimum", f"第 {index} 章", f"仅 {count} 题，至少需要 {LIMIT} 题。", advisory=True)
    for index, card in enumerate(payload.get("cards", []), 1):
        stats["cards"] += 1
        front = card.get("q") or card.get("title", "")
        chapter = chapters.get(card.get("chapter"), {})
        if not question_front(front) or front.strip() == chapter.get("title", "").strip():
            report("card-front", f"第 {index} 张闪卡", "正面须是有内容的问句，并区别于章名。", advisory=True)

    templates = {}
    for chapter, _ in review_ui.chapter_ids(data):
        locations = [(chapter.get("title", ""), chapter)]
        locations.extend((section.get("heading", ""), section) for section
                         in chapter.get("full_sections", []) if isinstance(section, dict))
        for index, (location, row) in enumerate(locations):
            values = row.get("guided_prompts", [])
            if isinstance(values, str):
                values = [values]
            prompts = [value for value in values if isinstance(value, str) and value.strip()] if isinstance(values, list) else []
            stats["guided_prompts"] += len(prompts)
            if index and prompts:
                stats["guided_sections"] += 1
            for value in prompts:
                templates.setdefault(template_key(value), []).append(location)
    for locations in templates.values():
        if len(locations) >= 3:
            report("guidance-template", locations[0], f"同类导学句式出现 {len(locations)} 次。", advisory=True)
    illustration = stats["illustration_coverage"]
    if illustration.get("missing_sections"):
        report("illustration-coverage", "助记插图", "仅覆盖 {illustrated_sections}/{total_sections} 节。".format(**illustration),
               advisory=True)
    return {"passed": not errors, "errors": errors, "warnings": warnings, "stats": stats}
