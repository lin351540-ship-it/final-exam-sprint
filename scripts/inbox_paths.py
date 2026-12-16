"""Filesystem boundaries shared by the inbox and PDF index."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import stat
from tempfile import NamedTemporaryFile
import unicodedata

BLOCK = 1024 * 1024
LARGE_PDF = 10 * BLOCK
RESERVED = re.compile(r"(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³]|CONIN\$|CONOUT\$)(?: *\.|$)", re.I)
ILLEGAL = re.compile(r'[<>:"/\\|?*\x00-\x1f\x7f]')


def component(name):
    if (not isinstance(name, str) or not name or name != name.strip(" .") or
            len(name.encode("utf-8")) > 200 or ILLEGAL.search(name) or RESERVED.match(name) or
            ILLEGAL.search(unicodedata.normalize("NFKC", name)) or
            RESERVED.match(unicodedata.normalize("NFKC", name)) or
            unicodedata.normalize("NFKC", name).strip(" .") == ""):
        raise ValueError("课程名或文件名含路径符号、保留设备名或超长字符")
    return name


def checked(path):
    """Reject links and Windows reparse points, including ancestors and broken links."""
    path = Path(os.path.abspath(path))
    for entry in (*reversed(path.parents), path):
        try:
            info = entry.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError(f"投递路径包含链接或重解析点：{entry.name}")
        if entry == path and not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
            raise ValueError(f"投递路径不是普通文件或目录：{entry.name}")
    return path


def directory(path):
    path = checked(path)
    path.mkdir(parents=True, exist_ok=True)
    return checked(path)


def read_json(path):
    path = checked(path)
    if not path.exists():
        return {}
    with path.open("rb") as handle:
        data = handle.read(8 * BLOCK + 1)
    if len(data) > 8 * BLOCK:
        raise ValueError("交接单超过 8 MiB")
    result = json.loads(data)
    if not isinstance(result, dict):
        raise ValueError("交接单须为 JSON 对象")
    return result


def atomic_text(path, content):
    path = checked(path)
    directory(path.parent)
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(content.encode("utf-8"))
            handle.close()
            os.replace(temporary, checked(path))
        finally:
            handle.close()
            temporary.unlink(missing_ok=True)


def write_json(path, payload):
    atomic_text(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def now():
    return datetime.now(timezone.utc).isoformat()
