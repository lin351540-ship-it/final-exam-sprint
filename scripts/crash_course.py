"""Build a short, source-linked reading track from the local course alone."""
import math
import re


STEPS = ["先用一句白话理解本章", "沿主干记关键词，核对易错点", "合上答案自测，卡住再读原文"]
PAIRS = dict(zip("（(【[「『“《", "）)】]」』”》"))
END = "。！？!?"


def _text(value):
    return re.sub(r"\*\*([^*\n]+)\*\*", r"\1", value).strip() if isinstance(value, str) else ""


def _lines(value):
    return value if isinstance(value, (list, tuple)) else [value]


def _phrases(value, limit):
    """Prefer whole sentences. Only shorten at punctuation outside paired marks."""
    for line in _lines(value):
        for sentence in re.split(r"(?<=[。！？!?])|(?<=\.)\s+|[\r\n]+", _text(line)):
            sentence = sentence.strip()
            if not sentence:
                continue
            stack, stops, clauses = [], [], []
            for i, char in enumerate(sentence):
                if i > limit:
                    break
                if char in PAIRS:
                    stack.append(PAIRS[char])
                elif char in PAIRS.values():
                    if not stack or stack.pop() != char:
                        break
                elif not stack and char in "；;，：:":
                    (stops if char in "；;" else clauses).append(i)
            else:
                if not stack:
                    stops.append(len(sentence))
            for stop in reversed(clauses + stops):
                part = sentence[:stop].rstrip("，,：:；; ")
                if not part or part.endswith(("、", "包括", "如下", "分别为", "分为", "例如", "比如", "有以下")):
                    continue
                if stop < len(sentence):
                    if sentence[stop] == "，" and len(part) < 12:
                        continue
                    if re.search(r"(?:[二三四五六七八九十\d][大种项类步].{0,10}|划分|分为|包括|依次为)：", part):
                        continue
                    if sentence[stop:].startswith(("，以及", "，或是", "，而是", "，才能", "，但并非")):
                        continue
                    if sentence[stop] in "：:" and not re.search(r"是|指|想成|想象成|包括|需要", part):
                        continue
                if not part.endswith(tuple(END + ".")):
                    part += "。"
                if len(part) <= limit:
                    yield part


def _first(limit, *values):
    return next((s for value in values for s in _phrases(value, limit)), "")


def _cores(section):
    """Keep independent definitions and conclusions, never wrap a raw substring."""
    options = []
    body = _text(section.get("body"))
    # Long lists with explanatory brackets can often fit in full without their glosses.
    compact = re.sub(r"（(?![^（）]*(?:不包括|不适用|仅|否定|除外|限制))[^（）]*）(?=[、；。])", "", body)
    for value in (section.get("points"), body, compact, section.get("hint")):
        for phrase in _phrases(value, 65):
            # A prefix of a longer chosen sentence is not a second conclusion.
            if any(s.startswith(phrase.rstrip("。")) or phrase.startswith(s.rstrip("。")) for s in options):
                continue
            options.append(phrase)
    candidates = []
    for i, phrase in enumerate(options):
        if len(phrase) < 35 and i + 1 < len(options) and 35 <= len(phrase + options[i+1]) <= 65:
            if not phrase.startswith(options[i+1][:8]) and not options[i+1].startswith(phrase[:8]):
                phrase += options[i+1]
        candidates.append(phrase)
    return sorted(candidates, key=lambda s: len(s) < 35)


def _keywords(heading, core):
    terms = re.findall(r"「([^」]{2,10})」", core)
    title = re.sub(r"（[^（）]*）|的(?:定义|概念|特点|成因|总体特征)$", "", heading)
    terms.extend(re.split(r"[\s、，：·/]|以及|及其|与|和|的", title))
    return list(dict.fromkeys(t for t in terms if 2 <= len(t) <= 12 and t not in {"定义", "特点", "概念", "总体特征"}))[:3]


def _skeleton(sections):
    selected = []
    for idx, section in enumerate(sections):
        cores = _cores(section)
        if cores:
            selected.append((idx, section, cores))
    if len(selected) > 6:
        # Keep both ends and spread the remaining slots across the chapter.
        selected = [selected[round(i * (len(selected)-1) / 5)] for i in range(6)]
    rows = []
    for rank in range(3):
        for idx, section, cores in selected:
            if rank and len(rows) >= 3:
                break
            if rank >= len(cores):
                continue
            core = cores[rank]
            if any(core in row["core"] or row["core"] in core for row in rows):
                continue
            heading = _text(section.get("heading")) or f"第 {idx+1} 节"
            rows.append({"heading": heading, "core": core, "keywords": _keywords(heading, core),
                         "warn": "", "sourceSectionIdx": idx, "anchorId": section.get("anchorId") or f"point-{idx}"})
    rows.sort(key=lambda row: row["sourceSectionIdx"])
    for index, row in enumerate(rows, 1):
        row["index"] = f"{index:02d}"
    return rows


def _checks(chapter, cards, skeleton):
    """A question must be self-contained without pictures, choices or a grader."""
    checks = []

    def add(q, a, kind):
        q, a = _text(q), _text(a)
        if q and a and len(q) <= 70 and len(a) <= 75 and not any(item["q"] == q for item in checks):
            checks.append({"q": q, "a": a, "type": kind or "自测"})

    for item in chapter.get("quiz", []):
        if item.get("picture") or item.get("asset_id") or "识图" in _text(item.get("type")):
            continue
        spec = item.get("spec") or {}
        q, kind = item.get("q"), item.get("type")
        if spec.get("kind") == "fill":
            blanks = spec.get("blanks") or []
            if blanks and all(isinstance(b, list) and b and _text(b[0]) for b in blanks):
                add(q, "、".join(b[0] for b in blanks), kind)
        elif spec.get("options"):
            options = {o.get("id"): _text(o.get("text")) for o in spec["options"] if isinstance(o, dict)}
            correct = spec.get("correct") or []
            if set(options.values()) == {"正确", "错误"} and len(correct) == 1:
                add(q, options.get(correct[0]), kind or "判断题")
        elif not re.search(r"下列|以下哪|如图|看图", _text(q)):
            if kind and _text(q).startswith(kind + "："):
                q = q.split("：", 1)[1]
            add(q, item.get("a"), kind)
        if len(checks) >= 2:
            return checks
    for item in [*chapter.get("inline_checks", []), *cards]:
        if not item.get("asset_id"):
            add(item.get("q"), item.get("a") or item.get("reciteItems") or item.get("fullAnswer"), "简答")
    for concept in chapter.get("concepts", []):
        if concept.get("title"):
            add(f"什么是{concept['title']}？", concept.get("definition") or concept.get("answer"), "概念")
    for row in skeleton:
        # Derive a cloze only if the answer can be copied exactly from this statement.
        word = next((k for k in row["keywords"] if k in row["core"]), None)
        if word and len(row["core"]) > len(word) + 6:
            add(row["core"].replace(word, "____"), word, "填空")
    for row in skeleton:
        add(f"怎样用一句话概括「{row['heading']}」？", row["core"], "回想")
    return checks[:2]


def _count(*values):
    return sum(len(re.sub(r"\s+", "", _text(v))) for v in values)


def full_char_count(chapter):
    """Count prose only, excluding tables, figures, sources, quiz bank and controls."""
    total = _count(chapter.get("intro"), chapter.get("must"))
    for section in chapter.get("full", []):
        total += _count(section.get("heading"), section.get("body"), *_lines(section.get("points")),
                        section.get("hint"), section.get("warn"))
    return total


def crash_char_count(crash):
    total = _count(crash["plainHook"], crash["oneLineTakeaway"], *crash["pitfalls"])
    for row in crash["skeleton"]:
        total += _count(row["heading"], row["core"], *row["keywords"], row["warn"])
    return total + sum(_count(q["type"], q["q"], q["a"]) for q in crash["quickChecks"])


def _build(chapter, cards):
    sections = chapter.get("full", [])
    skeleton = _skeleton(sections)
    intro, summary, must = (chapter.get(key) for key in ("intro", "summary", "must"))
    full = full_char_count(chapter)
    hook = _first(45 if full < 1000 else 70, intro, summary, [c.get("plainLogic") for c in cards],
                  [s.get("hint") for s in sections], must)
    takeaway = _first(85, must, summary, [r["core"] for r in skeleton], intro)
    if not hook or hook == takeaway:
        title = _text(chapter.get("title"))
        hook = f"怎么理解「{title}」？" if title and len(title) <= 60 else hook or _first(70, takeaway)
    if not hook:
        hook = "本章书稿待补充。" if chapter.get("pending") else _first(70, chapter.get("title"))
    crash = {"plainHook": hook, "oneLineTakeaway": takeaway, "skeleton": skeleton,
             "pitfalls": [], "quickChecks": _checks(chapter, cards, skeleton), "fullCharCount": full}
    # A chapter of several short sections has less room for headings and prompts.
    while len(skeleton) > 3 and crash_char_count(crash) > full * .40:
        skeleton.pop(-2)
        skeleton[-1]["index"] = f"{len(skeleton):02d}"
    # Spend remaining space on distinct warnings. A reminder appears in one place only.
    budget = int(full * .40) - crash_char_count(crash)
    seen = set()
    for value in [*_lines(chapter.get("warn")), *(s.get("warn") for s in sections)]:
        warning = _first(60, value)
        if warning and warning not in seen and len(warning) <= budget:
            crash["pitfalls"].append(warning)
            seen.add(warning)
            budget -= len(warning)
            if len(seen) >= 2:
                break
    for row in skeleton:
        value = sections[row["sourceSectionIdx"]].get("warn")
        warning = _first(50, value)
        if warning and _first(60, value) not in seen and warning not in seen and len(warning) <= budget:
            row["warn"] = warning
            budget -= len(warning)
            seen.add(warning)
    count = crash_char_count(crash)
    crash.update(crashCharCount=count, compressionRatio=round(count / full, 4) if full else 0,
                 estMinutes=max(3, min(12, math.ceil(count / 140) + 1)))
    return crash


def attach_crash_data(payload):
    """Enrich in place so the caller, gate and embedded JSON see the same chapters."""
    total = 0
    for chapter in payload.get("chapters", []):
        if chapter.get("gallery"):
            continue
        current = chapter.get("crash")
        if not isinstance(current, dict) or type(current.get("estMinutes")) is not int or not {
            "estMinutes", "plainHook", "oneLineTakeaway", "skeleton", "pitfalls", "quickChecks",
            "fullCharCount", "crashCharCount", "compressionRatio"
        }.issubset(current):
            cards = [c for c in payload.get("cards", []) if c.get("chapter") == chapter.get("id")]
            chapter["crash"] = _build(chapter, cards)
        if not chapter.get("pending"):
            total += chapter["crash"]["estMinutes"]
    payload["crashOverview"] = {"estMinutes": total, "steps": STEPS.copy()}
    return payload
