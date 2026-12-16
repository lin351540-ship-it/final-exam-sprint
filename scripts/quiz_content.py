"""Normalize grounded quiz answers and detect formats declared by course sources."""
import re
import unicodedata

GROUPS = {
    "多项选择题": "多项选择题 多项选择 多选题 多选",
    "选择题": "单项选择题 单项选择 单选题 单选 选择题",
    "判断题": "判断题 是非题 对错题 判断",
    "填空题": "填空题 填空",
    "名词解释": "名词解释题 名词解释",
    "简答题": "简答题 简答",
    "识图题": "识图题 读图题 成矿模式图读图题 读图分析题 识图分析题 读图分析 识图分析",
    "识图与机制": "识图与机制",
    "论述与分析": "论述与分析 综合分析题 案例分析题 论述题 对比题 案例分析 论述",
}
TYPES = {alias: name for name, sequence in GROUPS.items() for alias in sequence.split()}
TOKEN = "|".join(map(re.escape, sorted(TYPES, key=len, reverse=True)))
HEADER = re.compile(r"^[\s#]*(?:(?:第?[一二三四五六七八九十\d]+(?:部分|题)?)[、.．:\s：]+)?"
                    rf"({TOKEN})(?=[\s:：（(、。，,或／/]|$)")
DECLARATION = re.compile(r"(?:考试题型|试卷题型|往年题型|题型(?:包括|有|设置|为)?)\s*(?:包括|有|为)?\s*[:：]?\s*"
                         rf"((?:{TOKEN}).{{0,100}})")
CHOICE = re.compile(r"(?<![A-Za-z])([A-HＡ-Ｈ])\s*[.．、:：)）]\s*(.+?)(?=\s+[A-HＡ-Ｈ]\s*[.．、:：)）]|\r?\n|$)")


def string(value):
    return value.strip() if isinstance(value, str) else ""


def canonical(value):
    return TYPES.get(string(value))


def picture_ref(item):
    picture = item.get("picture")
    ref = dict(picture) if isinstance(picture, dict) else {"id": string(picture)}
    asset = string(ref.get("id") or ref.get("asset_id")) or string(item.get("asset_id"))
    return {**ref, "id": asset} if asset else None


def rows(value):
    return value if isinstance(value, (list, tuple)) else ()


def fold(value):
    return unicodedata.normalize("NFKC", string(value)).upper()


def options_from(quiz, question):
    source = quiz.get("options") or quiz.get("choices")
    entries = source.items() if isinstance(source, dict) else enumerate(rows(source))
    options = []
    for fallback, item in entries:
        default = chr(65 + fallback) if isinstance(fallback, int) and fallback < 26 else str(fallback)
        if isinstance(item, dict):
            label = string(item.get("id") or item.get("label")) or default
            value = string(item.get("text") or item.get("value"))
        else:
            explicit = CHOICE.fullmatch(string(item))
            label, value = explicit.groups() if explicit else (default, string(item))
        if value and len(options) < 26:
            options.append({"id": fold(label), "text": value})
    if not options:
        options = [{"id": fold(match[1]), "text": match[2].strip()} for match in CHOICE.finditer(question)]
    return list({item["id"]: item for item in options}.values())


def answer_ids(raw, options):
    keys = {value["id"] for value in options}
    result = []
    for value in rows(raw) or (raw,):
        value = re.sub(r"^(?:参考答案|正确答案|答案)\s*[:：]?\s*", "", fold(value))
        if value in keys:
            result.append(value)
            continue
        same = [item["id"] for item in options if fold(item["text"]) == value]
        if len(same) == 1:
            result.extend(same)
            continue
        letters = re.match(r"^([A-Z](?:[\s、,，/]*[A-Z])*)(?=$|[\s.、,，:：。)）(（])", value)
        if letters:
            group = re.findall(r"[A-Z]", letters[1])
            if all(key in keys for key in group):
                result.extend(group)
    return list(dict.fromkeys(result))


def aliases(value):
    if isinstance(value, dict):
        primary = string(value.get("text") or value.get("answer") or value.get("keyword"))
        alternatives = rows(value.get("aliases")) or rows(value.get("synonyms")) or rows(value.get("keywords"))
        return list(dict.fromkeys(filter(None, [primary, *map(string, alternatives)])))
    if isinstance(value, str):
        return list(dict.fromkeys(filter(None, re.split(r"\s*[|｜]\s*", value.strip()))))
    return list(dict.fromkeys(filter(None, map(string, rows(value)))))


def scoring_spec(quiz, question, answer, kind):
    if kind in ("选择题", "多项选择题", "判断题"):
        options = options_from(quiz, question)
        key = quiz.get("correct_options", quiz.get("correct", quiz.get("answers", quiz.get("answer", answer))))
        if kind == "判断题" and not options:
            options = [{"id": "T", "text": "正确"}, {"id": "F", "text": "错误"}]
            folded = string(key).strip("。.!！")
            key = "T" if key is True or folded in ("对", "正确", "是", "√") else (
                "F" if key is False or folded in ("错", "错误", "否", "×") else key)
        correct = answer_ids(key, options)
        if len(options) >= 2 and correct and (kind == "多项选择题" or len(correct) == 1):
            return {"kind": "multiple" if kind == "多项选择题" else "single", "options": options, "correct": correct}
    elif kind == "填空题":
        slots = len(re.findall(r"_{2,}|＿{2,}|[（(]\s*[）)]", question))
        supplied = rows(quiz.get("blanks")) or rows(quiz.get("answers"))
        if supplied and (slots < 2 or len(supplied) == slots):
            blanks = [aliases(slot) for slot in supplied] if slots != 1 else [
                list(dict.fromkeys(alias for slot in supplied for alias in aliases(slot)))]
        elif slots <= 1:
            blanks = [aliases(re.sub(r"^(?:参考答案|答案)[：:]\s*", "", answer))]
        else:
            blanks = [aliases(part) for part in re.split(r"\s*[；;\n、]\s*", answer)]
        if all(blanks) and (not slots or len(blanks) == slots):
            return {"kind": "fill", "blanks": blanks}
    else:
        points = [aliases(point) for point in rows(quiz.get("key_points"))]
        if not points:
            explicit = re.findall(r"\*\*([^*\n]+)\*\*|「([^」\n]+)」", answer)
            derived = [a or b for a, b in explicit] or [
                clause.strip(" -•。") for clause in re.split(r"[；;。\n]", answer)
                if 2 <= len(clause.strip()) <= 48]
            points = [[point] for point in dict.fromkeys(filter(None, derived))]
        if any(points):
            return {"kind": "written", "points": [point for point in points if point][:16]}
    return {"kind": "review"}


def format_evidence(declaration, materials, chapters, prepared=None):
    if isinstance(declaration, dict) and declaration.get("has_explicit_types") is False:
        return []
    groups = {}

    def group(kind):
        return groups.setdefault(kind, {"type": kind, "items": [], "sources": []})

    def norm_q(text):
        return re.sub(r"[\s？?。．.！!：:]+$", "", re.sub(r"\s+", " ", string(text)))

    def add(kind, prompt, answer, source, chapter="", *, details=None):
        record = group(kind)
        prompt = string(prompt)
        ans = string(answer)
        if not prompt:
            return
        key_q = norm_q(prompt)
        for existing in record["items"]:
            if norm_q(existing["q"]) == key_q:
                if not existing["a"] and ans:
                    existing["a"] = ans
                if not existing["chapter"] and chapter:
                    existing["chapter"] = chapter
                if not existing["source"] and source:
                    existing["source"] = source
                if details and existing["chapter"] == chapter:
                    existing.update(details)
                return
        if len(record["items"]) < 32:
            record["items"].append({"q": prompt, "a": ans, "source": source, "chapter": chapter, **(details or {})})

    def add_meta(kind, item):
        answer = item.get("a") or item.get("answer") or item.get("summary") or item.get("key_points")
        if isinstance(answer, list):
            answer = "\n".join(filter(None, map(string, answer)))
        add(kind, item.get("q") or item.get("question") or item.get("point") or item.get("title"), answer,
            string(item.get("source")), string(item.get("chapter")))

    metadata = declaration.get("types") if isinstance(declaration, dict) else declaration
    for item in rows(metadata):
        kind = canonical(item.get("type") or item.get("name")) if isinstance(item, dict) else canonical(item)
        if kind:
            group(kind)
            if isinstance(item, dict):
                for row in rows(item.get("items") or item.get("entries") or item.get("quick_notes")):
                    if isinstance(row, dict):
                        add_meta(kind, row)
    if isinstance(declaration, dict):
        for item in rows(declaration.get("items")):
            if isinstance(item, dict) and (kind := canonical(item.get("type"))):
                add_meta(kind, item)
    for source, body in materials:
        current, captured = "", ""
        for line in string(body).splitlines():
            line = line.strip()
            known = DECLARATION.search(line)
            header = HEADER.match(line)
            if known or header:
                names = re.findall(TOKEN, known[1]) if known else [header[1]]
                for name in names:
                    record = group(TYPES[name])
                    if source and source not in record["sources"]:
                        record["sources"].append(source)
                if header:
                    current = TYPES[header[1]]
                    prompt = line[header.end():].strip(" ：:。；;、")
                    captured = prompt if re.search(r"[？?]|^第?\d+[.、．]", prompt) else ""
                    add(current, captured, "", source)
            elif current and re.match(r"^第?\d+\s*[.．、]", line):
                captured = line
                add(current, captured, "", source)
            elif current and captured and re.match(r"^(参考答案|答案|答题要点)[：:]", line):
                for entry in group(current)["items"]:
                    if entry["q"] == captured and not entry["a"]:
                        entry["a"] = re.split(r"[：:]", line, maxsplit=1)[1].strip()
                        break
    if isinstance(prepared, dict):
        for name, entries in prepared.items():
            if canonical(name) in groups:
                for item in rows(entries):
                    if isinstance(item, dict):
                        add_meta(canonical(name), item)
    for chapter in chapters:
        if not chapter.get("gallery"):
            for item in chapter["quiz"]:
                if item["type"] in groups and not item.get("generated"):
                    ans = string(item.get("a"))
                    if not ans and isinstance(item.get("spec"), dict):
                        spec = item["spec"]
                        opts = {o["id"]: o["text"] for o in spec.get("options") or [] if isinstance(o, dict)}
                        correct = [f"{cid} · {opts[cid]}" if cid in opts else cid for cid in spec.get("correct") or []]
                        if correct:
                            ans = "答案：" + "、".join(correct)
                    keys = ("picture", "plain_logic", "mnemonic", "recite_skeleton", "linked_small_questions",
                            "full_analysis", "model_answer", "scoring_points", "common_traps", "source_trace")
                    add(item["type"], item["q"], ans, item["source"], chapter["id"],
                        details={key: item[key] for key in keys if item.get(key)})
    return list(groups.values())
