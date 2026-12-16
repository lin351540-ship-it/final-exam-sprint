"""Import the serialized course data from a Qimo HTML book and compile it locally."""
from base64 import b64decode
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unicodedata

from render_portal import render


class CourseJSON(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.blocks = []
        self.inside_course = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        self.inside_course = (tag == "script" and attributes.get("id") == "qimo-course"
                              and attributes.get("type") == "application/json")
        if self.inside_course:
            self.blocks.append("")

    def handle_data(self, data):
        if self.inside_course:
            self.blocks[-1] += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.inside_course = False


IMAGE_SIGNATURES = {
    "jpeg": lambda raw: raw.startswith(b"\xff\xd8\xff"),
    "png": lambda raw: raw.startswith(b"\x89PNG\r\n\x1a\n"),
    "gif": lambda raw: raw.startswith((b"GIF87a", b"GIF89a")),
    "webp": lambda raw: raw.startswith(b"RIFF") and raw[8:12] == b"WEBP",
}


def picture_digest(picture):
    image = re.fullmatch(r"data:image/(jpeg|png|gif|webp);base64,([A-Za-z0-9+/=]+)", picture["src"])
    if not image:
        raise ValueError("图片必须为内嵌的 JPEG、PNG、GIF 或 WebP。")
    raw = b64decode(image[2], validate=True)
    if not IMAGE_SIGNATURES[image[1]](raw):
        raise ValueError("图片内容与声明格式不一致。")
    return sha256(raw).hexdigest()


def reject_duplicate_keys(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError("课程 JSON 含重复字段。")
        result[name] = value
    return result


def read_reference(source):
    raw = source.read_bytes()
    parser = CourseJSON()
    parser.feed(raw.decode("utf-8-sig"))
    parser.close()
    if len(parser.blocks) != 1:
        raise ValueError("附件需要包含唯一的 qimo-course 课程数据。请附期末复习总册 HTML。")
    payload = json.loads(parser.blocks[0], object_pairs_hook=reject_duplicate_keys)
    try:
        title = payload["course"]
        if not isinstance(title, str) or not title.strip() or not re.fullmatch(r"[a-f0-9]{24}", payload["id"]):
            raise ValueError("课程名或课程标识无效。")
        if not isinstance(payload["chapters"], list) or not payload["chapters"]:
            raise ValueError("附件缺少课程章节。")
        if not isinstance(payload["cards"], list):
            raise ValueError("闪卡格式无效。")
        pictures = payload["pictures"]
        hashes = {asset_id: picture_digest(picture) for asset_id, picture in pictures.items()}
        chapters, missing = [], []
        seen = set()
        for chapter in payload["chapters"]:
            chapter_id = chapter["id"]
            if chapter_id in seen:
                raise ValueError("存在重复章节标识。")
            seen.add(chapter_id)
            anchors = set()
            for index, section in enumerate(chapter["full"]):
                anchor = section.get("anchorId") or f"point-{index}"
                if anchor in anchors:
                    raise ValueError("存在重复小节锚点。")
                anchors.add(anchor)
                art = section.get("studyArt", [])
                if not art or any(pictures.get(item, {}).get("role") != "study_illustration" for item in art):
                    missing.append({"chapter": chapter_id, "anchor": anchor, "heading": section["heading"]})
                for ref in section.get("pictures", []):
                    if ref["id"] not in hashes:
                        raise ValueError(f"小节引用图片缺失：{chapter_id}/{anchor}/{ref['id']}。")
            for quiz in chapter["quiz"]:
                ref = quiz.get("picture") or {}
                if ref and ref.get("id") not in hashes:
                    raise ValueError(f"章节识图题引用图片缺失：{chapter_id}/{ref.get('id')}。")
            chapters.append({"id": chapter_id, "sections": len(chapter["full"]), "quizzes": len(chapter["quiz"])})
        for alias in payload.get("assetAliases", {}).values():
            if alias not in hashes:
                raise ValueError("正文资源映射引用了不存在的图片。")
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError("附件的章节、题库或图片结构不完整。") from exc
    return payload, {
        "source_sha256": sha256(raw).hexdigest(), "chapters": chapters,
        "cards": len(payload["cards"]), "picture_count": len(hashes),
        "illustration_count": sum(p.get("role") == "study_illustration" for p in pictures.values()),
        "missing_illustrations": missing, "image_sha256": hashes,
    }


def safe_stem(title):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", unicodedata.normalize("NFC", title)).strip(" .")[:80]
    return (name or "课程") + "-期末复习总册"


def render_reference(payload):
    # Use packaged rendering modules. The source script, styles and progress never enter the build.
    return render(None, None, None, None, None, payload=payload, preserve_reference=True)

