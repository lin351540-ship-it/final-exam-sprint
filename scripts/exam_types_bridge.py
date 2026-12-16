"""Resolve exam formats and exchange the offline prediction documents."""

from contextlib import closing
import json
import re
import sqlite3
import unicodedata
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import unquote
from zipfile import ZIP_DEFLATED, ZipFile

from course_brief import inputs, read, table_exists
from inbox_paths import atomic_text, checked
from quiz_content import TYPES, TOKEN, canonical, format_evidence

SCHEMA = "qimo-exam-types-v1"
INPUT = "exam-types-input.json"
SUMMARY = "已知题型说明.txt"
CONFIRMED = "exam-types-confirmed.json"
RETURN = "exam-types-return.json"
MAX_INPUT = 2 * 1024 * 1024
CORE = {
    "单选": "选择题", "多选": "多项选择题", "填空": "填空题", "判断": "判断题",
    "简答": "简答题", "论述": "论述题", "读图": "读图分析题", "计算分析": "计算分析题",
}
SOURCE_LABELS = {
    "student_input": "你的输入", "past_exam_or_audio": "试卷或课堂资料",
    "teleagent_predicted_confirmed": "已确认预测", "external_ai_predicted": "跨 AI 预测返还",
}
TYPE_PATTERN = re.compile(TOKEN + "|" + "|".join(map(re.escape, CORE)))
FAKE_EXAM = re.compile(r"模拟|预测|自测|模考|练习卷|仿真|sample|mock", re.I)


def name_of(value):
    if not isinstance(value, str):
        return ""
    name = unicodedata.normalize("NFKC", value).strip()
    return canonical(name) or CORE.get(name) or (name if re.fullmatch(r"[\w /、·（）()-]{1,40}", name) else "")


def parsed_text(text):
    text = unicodedata.normalize("NFKC", text)
    matches = list(TYPE_PATTERN.finditer(text))
    rows = []
    for i, match in enumerate(matches):
        follow = text[match.end():matches[i+1].start() if i+1 < len(matches) else len(text)]
        follow = re.split(r"[\n、，,；;。]", follow, 1)[0]
        row = {"type": name_of(match[0])}
        for key, pattern in (("count", r"(\d{1,3})\s*(?:题|空|道)"), ("points", r"(\d{1,3})\s*分")):
            if n := re.search(pattern, follow):
                row[key] = int(n[1])
        rows.append(row)
    return rows


def normalize(data, source, *, optional=False):
    if not isinstance(data, dict):
        raise ValueError("题型文件应为一个 JSON 对象。")
    if data.get("schema") not in (None, SCHEMA):
        raise ValueError(f"题型文件格式应为 {SCHEMA}。")
    raw = data.get("raw_text") or ""
    if not isinstance(raw, str) or len(raw) > 16000:
        raise ValueError("题型说明须为 16000 字以内的文本。")
    entries = data.get("question_types", data.get("types", []))
    if not isinstance(entries, list) or len(entries) > 100:
        raise ValueError("question_types 须为不超过 100 项的数组。")
    result = {}
    # Parse the original to retain quantities when the intake page supplied name-only entries.
    for candidate in [*parsed_text(raw), *entries]:
        item = {"type": candidate} if isinstance(candidate, str) else candidate
        if not isinstance(item, dict):
            continue
        kind = name_of(item.get("type") or item.get("name") or item.get("question_type"))
        if not kind:
            continue
        row = result.setdefault(kind, {"type": kind})
        for dest, aliases in (("count", ("count","question_count","recommended_count")),
                              ("points", ("points","total_points","score"))):
            value = next((item.get(key) for key in aliases if key in item), None)
            if isinstance(value, str) and value.isdecimal():
                value = int(value)
            if type(value) is int and 0 < value <= 999:
                row[dest] = value
        if isinstance(item.get("count_hint"), str) and (hint:=re.search(r"\d{1,3}",item["count_hint"])) and int(hint[0])>0:
            row.setdefault("count",int(hint[0]))
        for key in ("target_chapters","sample_prompts"):
            if isinstance(item.get(key),list):
                row[key]=[redact(value)[:210] for value in item[key][:32] if isinstance(value,str)]
        for key in ("evidence", "reason", "confidence", "count_hint", "weight_hint", "focus"):
            if isinstance(item.get(key), str):
                row[key] = redact(item[key])[:600]
            elif key == "confidence" and type(item.get(key)) in (int,float) and 0<=item[key]<=1:
                row[key] = item[key]
    if not optional and not result:
        raise ValueError("没有可用题型。请填写 question_types 数组，至少提供一种题型。")
    return {"schema": SCHEMA, "source": source, "raw_text": raw,
            "question_types": list(result.values()),
            **{key:redact(data[key])[:600] for key in ("course","source_ai","notes") if isinstance(data.get(key),str)},
            **({"confirmed_by_student": True} if source == "teleagent_predicted_confirmed" or data.get("confirmed_by_student") is True else {})}


def decoded(text):
    decoder = json.JSONDecoder()
    fences = [match[1] for match in re.finditer(r"(?ms)^[ \t]*\x60{3,}(?:json)?[ \t]*\r?\n(.*?)^[ \t]*\x60{3,}", text, re.I)]
    for candidate in [*fences, text]:
        for match in re.finditer(r"\{", candidate):
            try:
                value, _ = decoder.raw_decode(candidate, match.start())
            except (ValueError, RecursionError):
                continue
            if isinstance(value, dict) and ("question_types" in value or "types" in value):
                return value
    raise ValueError("未找到包含 question_types 的合法 JSON 对象。可直接导入 JSON，或导入含 JSON 代码块的 Markdown。")


def load_text(path):
    if not path.is_file() or path.stat().st_size > MAX_INPUT:
        raise ValueError("请选择存在且不超过 2 MB 的题型文件。")
    return path.read_text(encoding="utf-8-sig")


def save(workspace, value, *, external=False):
    text = load_text(Path(value)) if external else value
    if external:
        data = decoded(text)
        if not isinstance(data.get("question_types"),list) or not data["question_types"]:
            raise ValueError("外部返还文件须包含非空的 question_types 数组。")
    else:
        if len(value) < 700 and not any(c in value for c in "\r\n{}"):
            try:
                candidate = Path(value)
                if candidate.is_file():
                    text = load_text(candidate)
            except OSError:
                pass
        data = decoded(text) if "{" in text else {"raw_text": text}
    label = "external_ai_predicted" if external else "teleagent_predicted_confirmed"
    payload = normalize(data, label)
    path = workspace.root / (RETURN if external else CONFIRMED)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_text(path, json.dumps(payload, ensure_ascii=False, indent=2))
    return {"status":"resolved","path":str(path),**payload}


def indexed(workspace):
    if not workspace.db.is_file():
        return []
    with closing(sqlite3.connect(workspace.db.as_uri() + "?mode=ro", uri=True)) as db:
        if not table_exists(db, "materials"):
            return []
        db.row_factory = sqlite3.Row
        role = "m.doc_role" if "doc_role" in {row[1] for row in db.execute("PRAGMA table_info(materials)")} else "'slides'"
        return [dict(row) for row in db.execute(f"""SELECT m.source_id, m.filename, m.title, m.kind, {role} role,
                c.location, c.body, m.digest FROM materials m LEFT JOIN material_chunks c USING(source_id)
                ORDER BY m.rowid,c.chunk_id""")]


def local_texts(workspace, indexed_rows):
    known={Path(row["filename"]).name.casefold() for row in indexed_rows}
    for path in inputs(workspace.root / "原件"):
        if path.name.casefold() in known or path.suffix.lower() not in {".txt",".md"} or path.name == SUMMARY:
            continue
        try:
            text=path.read_text(encoding="utf-8-sig")
        except (OSError,UnicodeError):
            continue
        if text.strip():
            yield path,text


def inspect(workspace, content=None):
    for fname, source in ((INPUT,"student_input"),(CONFIRMED,"teleagent_predicted_confirmed"),
                          (RETURN,"external_ai_predicted")):
        path = workspace.root / fname
        if path.is_file():
            try:
                record = normalize(json.loads(load_text(path)), source, optional=fname==INPUT)
            except (ValueError, UnicodeError) as error:
                raise ValueError(f"{fname} 无效：{error}") from None
            if record["question_types"]:
                return {"status":"resolved",**record,"source_label":SOURCE_LABELS[source],"locked_protocol":True}
        if fname == INPUT and not path.is_file() and (workspace.root / SUMMARY).is_file():
            parsed = normalize({"raw_text":load_text(workspace.root / SUMMARY)}, source, optional=True)
            if parsed["question_types"]:
                return {"status":"resolved",**parsed,"source_label":SOURCE_LABELS[source]}
        if fname == INPUT:
            materials = indexed(workspace)
            materials.extend({"title":path.stem,"body":body,"role":"past_exam" if re.search(r"往年|真题|历年",path.stem)
                              else "notes"} for path,body in local_texts(workspace,materials))
            for real_exam in (True, False):
                evidence = [(row["title"],row["body"]) for row in materials if row["body"] and
                            (row["role"]=="past_exam")==real_exam and not FAKE_EXAM.search(row["title"])]
                groups = format_evidence(None,evidence,[])
                if groups:
                    types = {}
                    for _, body in evidence:
                        for line in body.splitlines():
                            if re.search(r"题型|^.{0,12}题[：:（(]|每题|共.{0,5}题",line):
                                for item in parsed_text(line):
                                    types[item["type"]] = {**types.get(item["type"],{}),**item}
                    found = normalize({"question_types":[types.get(entry["type"],{"type":entry["type"]})
                                                       for entry in groups]}, "past_exam_or_audio", optional=True)
                    if found["question_types"]:
                        return {"status":"resolved",**found,"source_label":
                                "往年试卷" if real_exam else "课堂录音或课件"}
    declaration = (content or {}).get("exam_question_types") or read(workspace.guide_path).get("exam_question_types")
    if isinstance(declaration,list):
        declaration={"types":declaration}
    if isinstance(declaration,dict) and declaration.get("has_explicit_types") is not False:
        record = normalize(declaration,"student_input",optional=True)
        if record["question_types"]:
            return {"status":"resolved",**record,"source_label":"书稿中的已知题型"}
    return {"status":"missing_need_choice","question_types":[],
            "message":"资料中未找到已知题型。正式出册前请选择路线 A：由 AI Agent 预测并确认，或路线 B：导出预测包，请其他 AI 预测后导入。",
            "routes":{"A":"confirm-types","B":["pack-type-predict","import-type-return"]}}


LOCAL_PATH = re.compile(r'''(?:file:\s*/{1,3}|(?<![a-z0-9])[a-z]:[\\/]|\\\\|(?<![\w:/])//(?=[\w.-]+/))[^\r\n"'<>|，。；、）】]*|(?<![^\s（(\[=：:『「])/(?=[^\s/]+)[^\s"'<>|，。；、（）【】]+''', re.I)
SECRET = re.compile(r"(?i)\b(?:sk-[\w-]{12,}|bearer\s+[\w.-]{12,}|(?:api[_ -]?key|access[_ -]?token)\s*[:=]\s*[\w.-]+)")


def redact(text):
    value = str(text)
    for _ in range(2):
        value = re.sub(r"(?:%[\da-f]{2})+", lambda m: unquote(m[0],errors="replace"),value,flags=re.I)
    return SECRET.sub("[已隐去]", LOCAL_PATH.sub("[本机路径已隐去]",value))


PROMPT = """你好！请你担任高校资深课程命题分析专家。我刚上传了本门课程的《01-课程100%完整资料汇总.md》和《02-返还文件模板-exam-types-return.json》。目前我手里没有往年试卷，请你帮我通读全部课程资料，预测这门课期末考试最可能考查的题型结构，并严格按统一格式返还，方便我的复习系统自动读取并生成专属复习总册。

【你必须遵守的 5 条工作原则】
1. 必须先完整通读《01-课程100%完整资料汇总.md》的全部章节、课件重点、图解清单与课堂强调，严禁只看目录或前几页就草率下结论；
2. 严禁编造不存在的「往年真题年份、具体真题题号或历史真实分值」，你的判断应诚实标明是基于课程资料结构、高校同类专业课常见命题规律的合理预测；
3. 每个预测题型必须精准落到本门课真实存在的章节与核心知识点上，不能写空泛套话；
4. 题型名称使用中文规范简称（如：选择题、判断题、填空题、名词解释、简答题、论述题、计算题、识图分析题、材料分析题等），通常控制在 4–6 种核心题型，覆盖全课高频考点；
5. 输出内容不得使用混乱的星号堆砌，核心说明简洁清晰、方便大学生一眼看懂。

【你的回复必须严格包含以下两部分】
第一部分：用 5–8 行大白话告诉我你的预测理由和备考抓手，方便我直接核对是否需要增删改。
第二部分：紧接着单独给出一个完整的 JSON 代码块（必须严格遵循下方 `qimo-exam-types-v1` 协议字段，可直接保存为 `exam-types-return.json` 发回系统）：

```json
{
  "schema": "qimo-exam-types-v1",
  "course": "<填入课程全称>",
  "source": "external_ai_predicted",
  "source_ai": "<填入你的 AI 名称，如 豆包 / DeepSeek / Kimi / ChatGPT>",
  "confirmed_by_student": true,
  "question_types": [
    {
      "type": "<题型名称，如 名词解释>",
      "count_hint": "<建议题量，如 5-6题>",
      "weight_hint": "<建议权重，如 约15-20%>",
      "focus": "<该题型重点考什么，结合本课真实内容写 1 句话>",
      "target_chapters": ["C01", "C02"],
      "sample_prompts": ["<本课真实高频示例考点1>", "<本课真实高频示例考点2>"]
    }
  ],
  "notes": "<一句补充备考建议或口径说明>"
}
```

请务必保证 JSON 语法 100% 合法（双引号、无尾部多余逗号、无注释），让我可以直接把文件或整段回复发回给我的复习助手。谢谢！"""


def pack(workspace, output=None):
    course = read(workspace.guide_path).get("course") or workspace.root.name
    stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", redact(course)).strip(". ")[:100] or "课程"
    target = Path(output) if output else workspace.root / f"{stem}-跨AI题型预测包.zip"
    if target.suffix.lower() != ".zip":
        target = target / f"{stem}-跨AI题型预测包.zip"
    target = checked(target)
    target.parent.mkdir(parents=True,exist_ok=True)
    rows = indexed(workspace)
    from media_extract import assets_in
    from source_refs import ROLES

    parts = [f"# {course} · 已提取课程资料"]
    docs = {row["source_id"] for row in rows}
    last = None
    for row in rows:
        if last != row["source_id"]:
            last = row["source_id"]
            parts.append(f"## {row['title']}（{ROLES.get(row['role'],'资料')}）")
        if row["body"]:
            parts.append(f"### {row['location']}\n\n{row['body']}")
        else:
            parts.append("该条资料尚无可提取文本，可能仍需 OCR 或录音转写。")
    for path,body in local_texts(workspace,rows):
        parts.append(f"## {path.name}\n\n{body}")
        docs.add(path.name)
    if workspace.db.is_file():
        with closing(sqlite3.connect(workspace.db.as_uri()+"?mode=ro",uri=True)) as db:
            captions=[f"- {row['caption'] or '原图'}（{row['location']}）" for row in assets_in(db)]
        if captions:
            parts.append("## 图解清单\n\n"+"\n".join(captions))
    guide = read(workspace.guide_path)
    if guide:
        parts.append("## 大纲与老师划重点\n\n"+json.dumps(guide,ensure_ascii=False,indent=2))
    template = {"schema":SCHEMA,"course":redact(course),"source":"external_ai_predicted","source_ai":"",
                "confirmed_by_student":True,"question_types":[{"type":"简答题","count_hint":"4题",
                "weight_hint":"待确认","focus":"结合本课真实重点填写","target_chapters":[],"sample_prompts":[]}],
                "notes":""}
    with NamedTemporaryFile(dir=target.parent,suffix=".zip",delete=False) as handle:
        temporary=Path(handle.name)
    try:
        with ZipFile(temporary,"w",ZIP_DEFLATED) as archive:
            archive.writestr("00-请先发给其他AI的提示词.txt",PROMPT+"\n")
            archive.writestr("01-课程100%完整资料汇总.md",redact("\n\n".join(parts))+"\n")
            archive.writestr("02-返还文件模板-exam-types-return.json",json.dumps(template,ensure_ascii=False,indent=2))
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    return {"path":str(target),"materials":len(docs),"text_blocks":sum(bool(r["body"]) for r in rows),
            "not_extracted":sorted({redact(r["title"]) for r in rows if not r["body"]})}
