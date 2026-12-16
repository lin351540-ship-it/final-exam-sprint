"""Build the reader's recall list from traceable course evidence."""

from difflib import SequenceMatcher
import re
import unicodedata

import source_refs

# A source needs an explicit exam statement, not just an important topic.
EXAM_STATEMENT = re.compile(
    r"(?:这题|这道题|考试|期末|本次|试卷|我会).{0,22}(?:一定考|肯定考|必考|会考|要考|会出)|"
    r"(?:^|[。；：:\n])\s*(?:必考|考试必考|期末必考)\s*[:：]"
)
NEGATED = re.compile(r"不(?:一定|确定|会|是|考)|未必|可能|待确认|高频|推测|是否|不代表")
TEXTBOOK_TITLE = re.compile(r"教材第[一二三四五六七八九十\d]+[章节]|课本\s*·\s*\S")
TEXTBOOK_LOCATION = re.compile(r"第\s*[一二三四五六七八九十\d]+\s*[页节章]|书\s*p\s*\d+", re.I)
BOOK_LINE = re.compile(r"^(?:[-*•]\s*)?(?:[【\[]?(?:复习结论|教材正文|教材要点|定义)[】\]]?\s*[:：]\s*)?")


def display_source(value):
    return re.sub(r"课程资料，是否考查待确认[｜|]\s*", "", value).strip()


LOCATION = re.compile(r"\s*·\s*第\s*\d+\s*[章节页](?:\s*·\s*第\s*\d+\s*节)?$")
TEACHER_SOURCE = re.compile(r"(?:老师|教师|任课教师).*(?:课堂|录音|考纲|考点|复习范围)|课堂.*(?:老师|教师)")
CATEGORY = re.compile(r"^#{2,6}\s+(.+)$")
LIST_ITEM = re.compile(r"^(?:[-*•]|\d+[.、．)])\s+(.+)")
INTERNAL = re.compile(r"(?i)(?:origin|kind)\s*=|录入|口径.{0,4}审计|两口径包全|请(?:生成|输出|编写|整理|核查)")

def source_identity(row, labels):
    source = display_source(str(row.get("source") or ""))
    ref = str(row.get("sourceRef") or "")
    anchor = source_refs.PATTERN.fullmatch(ref)
    if anchor and anchor[2]:
        key = (anchor[1] or anchor[3]).casefold()
        if key in labels and (row.get("teacherSource") is True or
                              ("teacherSource" not in row and TEACHER_SOURCE.search(labels[key]))):
            return key, source if source != labels[key] else source + " · " + anchor[2]
    # Older books stored only the human-readable syllabus citation.
    base = LOCATION.sub("", source)
    if base != source and base in labels.values() and TEACHER_SOURCE.search(base):
        return base, source
    return None


def clean_parenthetical(match):
    value = match[1]
    if not INTERNAL.search(value):
        return match[0]
    parts = [part for part in re.split(r"[；;]", value) if not INTERNAL.search(part)]
    return "（"+"；".join(parts)+"）" if parts else ""

def public_material(text):
    if re.match(r"^\s*>?\s*来源说明\s*[:：]", text):
        return ""
    # Drop editorial instructions in explanatory parentheticals while keeping preceding source text.
    text = re.sub(r"[（(]([^（）()]*)[）)]", clean_parenthetical, text)
    chunks = re.split(r"(?<=[。！？；])", text)
    return "".join(chunk for chunk in chunks if not INTERNAL.search(chunk)).strip()


def normalized(text):
    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"[\W_]", "", text)


def without_parentheses(text):
    return re.sub(r"（[^（）]*）|\([^()]*\)", "", text)


def find_question(prompt, questions, question_type, order):
    if question_type == "名词解释":
        term = normalized(prompt)
        return next((q for q in questions if normalized(q.get("q", "")) == "名词解释"+term),
                    next((q for q in questions if term and term in normalized(q.get("q", ""))), None))
    if question_type == "识图题":
        # A numbered classroom prompt is tied to the actual illustration in the question bank.
        numbered = re.compile(r"(?:识图题|原图|图)\s*"+str(order)+r"(?!\d)")
        selected = [q for q in questions if q.get("picture") and
                    (numbered.search(q.get("q", "")) or numbered.search(q["picture"].get("question_caption", "")))]
        return selected[0] if len(selected) == 1 else None
    if question_type == "简答题":
        prompt = normalized(without_parentheses(prompt))
        ranked = [(SequenceMatcher(None, prompt, normalized(without_parentheses(q.get("q", "")))).ratio(), q)
                  for q in questions]
        rate, result = max(ranked, default=(0, None), key=lambda row: row[0])
        if rate >= 0.65:
            return result
        if result and len(prompt) >= 8 and rate >= 0.48 and prompt[:6] in normalized(result.get("q", "")):
            return result
        return None
    return None


def recall_prompt(item, questions, order, pictures):
    group, answer = item["group"], item["answer"]
    first = answer.splitlines()[0].rstrip("：:。；")
    if "不考" in group or re.match(r"^[^：:]{1,40}[：:]\s*不考", first):
        item.update(title="明确不考", always=True)
        return item
    question_type = next((kind for keyword, kind in (("名词解释", "名词解释"), ("简答", "简答题"), ("读图", "识图题"))
                          if keyword in group), "")
    question = find_question(first, questions.get(question_type, []), question_type, order)
    if question_type == "名词解释":
        item["title"] = question["q"] if question else "名词解释 · "+first
    elif question_type == "识图题" and question and question["picture"]["id"] in pictures:
        original = question["q"]
        task = re.search(r"(?:作答|说明)[：:]\s*(.+)", original)
        instructions = task[1] if task else "说明图中核心结构与要素、关键特征及其对应机理与考点。"
        item.update(title=f"观察课堂原图第 {order} 张，{instructions}", picture=question["picture"]["id"],
                    pictureLabel=f"课堂原图 · 第 {order} 张")
    elif question:
        item["title"] = question["q"]
    else:
        # A colon outside any parenthetical separates a topic from its explanatory text.
        subject = re.match(r"^([^（）()：:]{1,55})[：:]", first)
        item["title"] = (subject[1]+" · 试着说出要点") if subject else first
    if question:
        solution = public_material(str(question.get("model_answer") or question.get("a") or ""))
        if solution and normalized(solution) != normalized(answer):
            item["solution"] = solution
    return item


def syllabus_items(rows, labels, course):
    result, categories, counts = [], {}, {}
    questions = {}
    for chapter in course["chapters"]:
        for question in chapter.get("quiz", []):
            if not question.get("generated"):
                questions.setdefault(question.get("type"), []).append(question)
    pictures = course.get("pictures") or {}
    seen = set()
    for row in rows:
        identity = source_identity(row, labels)
        if not identity:
            continue
        key, source = identity
        items = []
        for raw in str(row.get("body") or "").splitlines():
            line = public_material(raw)
            if not line:
                continue
            heading = CATEGORY.fullmatch(line)
            if heading:
                categories[key] = heading[1].strip()
                continue
            item = LIST_ITEM.fullmatch(line)
            if item and not raw.startswith(("  ", "\t")):
                items.append([item[1]])
            elif item and items:
                items[-1].append(item[1])
            elif categories.get(key) and not raw.lstrip().startswith("#") and len(line) <= 200:
                # Preserve instructions supplied to students within the cited outline.
                if len(line) >= 12 and re.search(r"明确|比较灵活|需要|掌握|不考|必考|重点", line):
                    token = (key, categories[key], line)
                    if token not in seen:
                        seen.add(token)
                        result.append({"title": "本题型说明", "group": categories[key], "answer": line, "source": source,
                                       "note": True})
        group = categories.get(key)
        for paragraphs in items:
            answer = "\n".join(paragraphs)
            token = (key, group, answer)
            if not group or token in seen:
                continue
            seen.add(token)
            counts[key, group] = counts.get((key, group), 0) + 1
            item = {"group": group, "answer": answer, "source": source}
            result.append(recall_prompt(item, questions, counts[key, group], pictures))
    return result


def teacher_items(rows, labels):
    result = []
    for row in rows:
        identity = source_identity(row, labels)
        if not identity:
            continue
        _, source = identity
        for line in str(row.get("body") or "").splitlines():
            quote = public_material(line)
            if len(quote) < 8 or len(quote) > 280 or NEGATED.search(quote) or not EXAM_STATEMENT.search(quote):
                continue
            match = re.search(r"(?:必考|会考|要考)\s*[:：]\s*(.+)", quote)
            topic = match[1].strip(" 。；") if match else ""
            title = topic or f"第 {len(result)+1} 条 · 回想老师点名的内容"
            result.append({"title": title, "answer": quote, "source": source})
    return result


def recall_payload(course):
    labels = course.get("sourceLabels") or {}
    teacher = syllabus_items(course.get("syllabus") or [], labels, course)
    teacher.extend(teacher_items(course.get("teacherHighlights") or [], labels))
    textbook = []
    if not teacher:
        for chapter in course["chapters"]:
            for section in chapter["full"]:
                source = display_source(str(section.get("source") or ""))
                if not (TEXTBOOK_TITLE.search(source) and TEXTBOOK_LOCATION.search(source)):
                    continue
                body = section.get("body") or ""
                sentences = [line.strip() for line in re.split(r"[\n。]", body)]
                first = next((line for line in sentences if 12 <= len(line) <= 240 and
                              not re.search(r"老师|考频|必考|AI|投喂|编写|模型|待确认", line)), "")
                title = section.get("heading") or ""
                if not first or not title:
                    continue
                textbook.append({"title": title, "answer": BOOK_LINE.sub("", first).strip()+"。",
                                 "source": source.split(" 大纲 · ", 1)[0]})
    return {"teacher": teacher, "textbook": textbook}
