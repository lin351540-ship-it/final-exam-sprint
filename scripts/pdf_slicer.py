"""Extract page-addressed PDF study chunks with bounded per-stream reads."""
import argparse
from dataclasses import dataclass
from hashlib import sha256
import json
import mmap
from pathlib import Path
import re
import sys
import zlib

from inbox_paths import BLOCK, LARGE_PDF, atomic_text, checked, component, directory, read_json, write_json

LIMIT = 16 * BLOCK
OBJECT = re.compile(rb"(?:^|[\r\n])[ \t]*(\d{1,10})\s+(\d{1,5})\s+obj\b")
TOKEN = re.compile(rb"[\x00\t\n\f\r ]+|%[^\r\n]*|<<|>>|[\[\]()<>]|/?[^\x00\t\n\f\r ()<>\[\]{}/%]+|.", re.S)
ESCAPES = {ord(a): ord(b) for a, b in zip("nrtbf", "\n\r\t\b\f")}
PDF_DOC = dict(zip(range(0x80, 0x9F), "•†‡…—–ƒ⁄‹›−‰„“”‘’‚™ﬁﬂŁŒŠŸŽıłœšž"))
PDF_DOC.update(dict(zip(range(0x18, 0x20), "˘ˇˆ˙˝˛˚˜")))
PDF_DOC[0xA0] = "€"


@dataclass(frozen=True)
class Ref:
    number: int
    generation: int = 0


@dataclass(frozen=True)
class Word:
    value: bytes


class Syntax:
    def __init__(self, data, start=0, end=None):
        self.data, self.pos = data, start
        self.end = len(data) if end is None else end

    def token(self):
        while self.pos < self.end:
            match = TOKEN.match(self.data, self.pos, self.end)
            self.pos = match.end()
            token = match.group()
            if token.strip(b"\0\t\n\f\r ") and not token.startswith(b"%"):
                return token
        return b""

    def literal(self):
        depth, out = 1, bytearray()
        while self.pos < self.end:
            char = self.data[self.pos]
            self.pos += 1
            if char == 92:
                if self.pos == self.end:
                    break
                char = self.data[self.pos]
                self.pos += 1
                if char in (10, 13):
                    if char == 13 and self.data[self.pos:self.pos + 1] == b"\n":
                        self.pos += 1
                    continue
                if 48 <= char <= 55:
                    digits = bytes([char])
                    while len(digits) < 3 and self.pos < self.end and 48 <= self.data[self.pos] <= 55:
                        digits += bytes([self.data[self.pos]])
                        self.pos += 1
                    char = int(digits, 8) & 255
                else:
                    char = ESCAPES.get(char, char)
            elif char in (40, 41):
                depth += 1 if char == 40 else -1
                if not depth:
                    return bytes(out)
            out.append(char)
        raise ValueError("PDF 字符串不完整")

    def value(self, token=None, depth=0):
        if depth > 40:
            raise ValueError("PDF 字典嵌套过深")
        token = self.token() if token is None else token
        if token == b"(":
            return self.literal()
        if token == b"<":
            end = self.data.find(b">", self.pos, self.end)
            if end < 0:
                raise ValueError("PDF 十六进制字符串不完整")
            digits = b"".join(self.data[self.pos:end].split()).replace(b"\0", b"")
            self.pos = end + 1
            return bytes.fromhex((digits + b"0" * (len(digits) % 2)).decode("ascii"))
        if token == b"[":
            result = []
            while (item := self.token()) and item != b"]":
                result.append(self.value(item, depth + 1))
            if not item:
                raise ValueError("PDF 数组不完整")
            return result
        if token == b"<<":
            result = {}
            while (key := self.token()).startswith(b"/"):
                result[pdf_name(key)] = self.value(depth=depth + 1)
            if key != b">>":
                raise ValueError("PDF 字典不完整")
            return result
        if token.startswith(b"/"):
            return pdf_name(token)
        if re.fullmatch(rb"[+-]?\d{1,20}", token):
            saved = self.pos
            following = self.token()
            if token.isdigit() and following.isdigit() and len(following) <= 5 and self.token() == b"R":
                return Ref(int(token), int(following))
            self.pos = saved
            return int(token)
        return Word(token)


def pdf_name(value):
    return re.sub(rb"#([a-fA-F0-9]{2})", lambda m: bytes([int(m[1], 16)]), value).decode("latin1")


def decoded(raw, codec=None):
    for bom, encoding in ((b"\xfe\xff", "utf-16-be"), (b"\xff\xfe", "utf-16-le"), (b"\xef\xbb\xbf", "utf-8")):
        if raw.startswith(bom):
            return raw[len(bom):].decode(encoding, "replace")
    if codec:
        return raw.decode(codec, "replace")
    return "".join(PDF_DOC.get(byte, chr(byte)) for byte in raw)


class Document:
    def __init__(self, data):
        self.data, self.objects, self.streams = data, {}, {}
        self.incomplete = False
        self.scan()
        for ref, item in list(self.objects.items()):
            if isinstance(item, dict) and item.get("/Type") == "/ObjStm":
                self.object_stream(ref, item)

    def scan(self):
        position = 0
        while match := OBJECT.search(self.data, position):
            ref = Ref(int(match[1]), int(match[2]))
            start = match.end()
            syntax = Syntax(self.data, start, min(start + LIMIT, len(self.data)))
            position = start
            try:
                value = syntax.value()
            except (ValueError, OverflowError):
                self.incomplete = True
                continue
            self.objects[ref] = value
            self.streams.pop(ref, None)
            trailer = syntax.token()
            if trailer in (b"stream", b"endobj"):
                position = syntax.pos
            if isinstance(value, dict) and trailer == b"stream":
                start = syntax.pos
                start += 2 if self.data[start:start + 2] == b"\r\n" else 1
                length = self.resolve(value.get("/Length"))
                end = start + length if isinstance(length, int) and 0 <= length <= len(self.data) - start else -1
                if end < 0 or not self.data[end:end + 20].lstrip().startswith(b"endstream"):
                    end = self.data.find(b"endstream", start)
                if end < 0:
                    self.incomplete = True
                    break
                self.streams[ref] = (start, end)
                position = end

    def resolve(self, value):
        seen = set()
        while isinstance(value, Ref) and value not in seen:
            seen.add(value)
            value = self.objects.get(value)
        return None if isinstance(value, Ref) else value

    def dictionary(self, value):
        value = self.resolve(value)
        return value if isinstance(value, dict) else {}

    def stream(self, ref):
        if ref not in self.streams:
            return b""
        start, end = self.streams[ref]
        filters = self.resolve(self.dictionary(ref).get("/Filter"))
        if end - start <= LIMIT:
            body = self.data[start:end]
            if filters is None:
                return body
            if filters in ("/FlateDecode", ["/FlateDecode"], "/Fl", ["/Fl"]):
                try:
                    inflater = zlib.decompressobj()
                    inflated = inflater.decompress(body, LIMIT + 1)
                    if len(inflated) <= LIMIT and inflater.eof:
                        return inflated
                except zlib.error:
                    pass
        self.incomplete = True
        return b""

    def object_stream(self, ref, item):
        body = self.stream(ref)
        count, first = item.get("/N"), item.get("/First")
        if not (isinstance(count, int) and isinstance(first, int) and 0 < first <= len(body)):
            return
        fields = body[:first].split()
        if len(fields) != 2 * count:
            self.incomplete = True
            return
        try:
            offsets = [(int(fields[i]), first + int(fields[i + 1])) for i in range(0, len(fields), 2)]
            for index, (number, start) in enumerate(offsets):
                end = offsets[index + 1][1] if index + 1 < len(offsets) else len(body)
                if first <= start < end <= len(body):
                    self.objects.setdefault(Ref(number), Syntax(body, start, end).value())
        except (ValueError, OverflowError):
            self.incomplete = True

    def pages(self, catalog):
        seen = set()
        pending = [(catalog.get("/Pages"), None)]
        while pending:
            ref, inherited = pending.pop()
            if not isinstance(ref, Ref) or ref in seen:
                continue
            seen.add(ref)
            page = self.dictionary(ref)
            resources = page.get("/Resources", inherited)
            kids = self.resolve(page.get("/Kids"))
            if page.get("/Type") == "/Page":
                yield ref, page, resources
            elif isinstance(kids, list):
                pending.extend((child, resources) for child in reversed(kids))

    def outlines(self, catalog, pages):
        named = {key.lstrip("/").encode("latin1"): val for key, val in self.dictionary(catalog.get("/Dests")).items()}
        pending, seen = [self.dictionary(catalog.get("/Names")).get("/Dests")], set()
        while pending:
            target = pending.pop()
            if isinstance(target, Ref):
                if target in seen:
                    continue
                seen.add(target)
            item = self.dictionary(target)
            values = self.resolve(item.get("/Names"))
            if isinstance(values, list):
                named.update((key, val) for key, val in zip(values[::2], values[1::2]) if isinstance(key, bytes))
            kids = self.resolve(item.get("/Kids"))
            if isinstance(kids, list):
                pending.extend(kids)
        seen.clear()

        def walk(ref, depth):
            output = []
            while isinstance(ref, Ref) and ref not in seen and depth <= 32:
                seen.add(ref)
                item = self.dictionary(ref)
                action = self.dictionary(item.get("/A"))
                dest = self.resolve(item.get("/Dest", action.get("/D") if action.get("/S") == "/GoTo" else None))
                if isinstance(dest, str):
                    dest = dest.lstrip("/").encode("latin1")
                if isinstance(dest, bytes):
                    dest = self.resolve(named.get(dest))
                if isinstance(dest, dict):
                    dest = self.resolve(dest.get("/D"))
                page = pages.get(dest[0]) if isinstance(dest, list) and dest and isinstance(dest[0], Ref) else None
                title = self.resolve(item.get("/Title"))
                if isinstance(title, bytes):
                    output.append({"title": " ".join(decoded(title).split()), "page": page,
                                   "children": walk(item.get("/First"), depth + 1)})
                ref = item.get("/Next")
            return output

        return walk(self.dictionary(catalog.get("/Outlines")).get("/First"), 0)

    def text(self, page, resources, cmaps, budget=64 * 1024):
        fonts = self.dictionary(self.dictionary(resources).get("/Font"))
        contents = page.get("/Contents")
        streams = self.resolve(contents)
        streams = streams if isinstance(streams, list) else [contents]
        lines, font, characters = [], None, 0
        for ref in streams:
            if not isinstance(ref, Ref):
                continue
            syntax = Syntax(self.stream(ref))
            active, args = False, []
            try:
                while token := syntax.token():
                    if not active:
                        if token == b"BT":
                            active = True
                        elif token == b"BI":
                            # Skip inline-image bytes rather than interpreting raster data as text.
                            end = re.search(rb"\sEI(?=\s|$)", syntax.data[syntax.pos:])
                            if end is None:
                                break
                            syntax.pos += end.end()
                        continue
                    value = syntax.value(token)
                    if not isinstance(value, Word) or re.fullmatch(rb"[+-]?(?:\d*\.\d+|\d+\.)", value.value):
                        args.append(value)
                        continue
                    if token == b"ET":
                        active = False
                    if token == b"Tf" and len(args) >= 2:
                        font = args[-2] if isinstance(args[-2], str) else None
                    if token in (b"Tj", b"TJ", b"'", b'"') and args:
                        info = self.dictionary(fonts.get(font))
                        cmap = info.get("/ToUnicode")
                        if isinstance(cmap, Ref) and cmap not in cmaps:
                            cmaps[cmap] = unicode_map(self.stream(cmap))
                        mapping = cmaps.get(cmap, {}) if isinstance(cmap, Ref) else {}
                        encoding = self.resolve(info.get("/Encoding"))
                        if isinstance(encoding, dict):
                            encoding = encoding.get("/BaseEncoding")
                        values = args[-1] if isinstance(args[-1], list) else [args[-1]]
                        line = " ".join("".join(font_text(raw, mapping, encoding, info.get("/Subtype"))
                                                for raw in values if isinstance(raw, bytes)).split())
                        if readable(line):
                            lines.append(line[:budget - characters])
                            characters += len(line) + 1
                            if characters >= budget:
                                self.incomplete = True
                                return "\n".join(lines)
                    args.clear()
            except (ValueError, OverflowError):
                self.incomplete = True
        return "\n".join(lines)


HEX = rb"<([a-fA-F0-9]+)>"


def unicode_map(body):
    result = {}
    try:
        for block in re.findall(rb"beginbfchar(.*?)endbfchar", body, re.S):
            for key, val in re.findall(HEX + rb"\s*" + HEX, block):
                result[bytes.fromhex(key.decode())] = bytes.fromhex(val.decode()).decode("utf-16-be", "replace")
        for block in re.findall(rb"beginbfrange(.*?)endbfrange", body, re.S):
            for start, stop, sequence, array in re.findall(HEX + rb"\s*" + HEX + rb"\s*(?:" + HEX + rb"|\[(.*?)\])",
                                                          block, re.S):
                first, last = int(start, 16), int(stop, 16)
                if len(start) > 8 or last - first > 65535:
                    continue
                entries = re.findall(HEX, array) if array else []
                for index, code in enumerate(range(first, last + 1)):
                    if len(result) >= 65536:
                        return result
                    if sequence:
                        value = (int(sequence, 16) + index).to_bytes(len(sequence) // 2, "big")
                    elif index < len(entries):
                        value = bytes.fromhex(entries[index].decode())
                    else:
                        break
                    result[code.to_bytes(len(start) // 2, "big")] = value.decode("utf-16-be", "replace")
    except (ValueError, OverflowError):
        pass
    return result


def font_text(raw, mapping, encoding, subtype):
    if raw.startswith((b"\xfe\xff", b"\xff\xfe", b"\xef\xbb\xbf")):
        return decoded(raw)
    if mapping:
        lengths = sorted({len(code) for code in mapping}, reverse=True)
        pos, text = 0, []
        while pos < len(raw):
            for length in lengths:
                key = raw[pos:pos + length]
                if key in mapping:
                    text.append(mapping[key])
                    pos += length
                    break
            else:
                text.append("\ufffd")
                pos += lengths[-1]
        return "".join(text)
    if subtype == "/Type0":
        codec = {"/UniGB-UCS2-H": "utf-16-be", "/UniGB-UCS2-V": "utf-16-be",
                 "/GBK-EUC-H": "gbk", "/GB-EUC-H": "gb2312",
                 "/UniCNS-UCS2-H": "utf-16-be"}.get(encoding) if isinstance(encoding, str) else None
        return decoded(raw, codec) if codec else ""
    if encoding == "/WinAnsiEncoding":
        return decoded(raw, "cp1252")
    if encoding == "/MacRomanEncoding":
        return decoded(raw, "mac_roman")
    return decoded(raw)


def readable(line):
    valid = sum(char.isalnum() for char in line)
    noise = sum(not char.isprintable() or char == "\ufffd" or 0xE000 <= ord(char) <= 0xF8FF for char in line)
    return valid >= 2 and valid >= len(line) * .25 and noise <= len(line) * .05


def spans(count, outlines, chunk_pages, triggered):
    if not count:
        return []
    if not triggered:
        return [(1, count, None)]
    boundaries = {}
    for row in outlines:
        page = row["page"]
        if page and 1 <= page <= count:
            boundaries.setdefault(page, row["title"])
    if not boundaries:
        return [(start, min(start + chunk_pages - 1, count), None)
                for start in range(1, count + 1, chunk_pages)]
    boundaries.setdefault(1, None)
    starts = [*sorted(boundaries), count + 1]
    output = []
    for start, stop in zip(starts, starts[1:]):
        size = stop - start
        parts = 1 if size <= 30 else (size + min(chunk_pages, 30) - 1) // min(chunk_pages, 30)
        output.extend((start + size*i//parts, start + size*(i+1)//parts - 1, boundaries[start])
                      for i in range(parts))
    return output


def inspect(path, chunk_pages, *, image_counts=None):
    size = path.stat().st_size
    if not size:
        raise ValueError("PDF 文件为空")
    with path.open("rb") as handle, mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_READ) as mapped:
        if b"%PDF-" not in mapped[:1024]:
            raise ValueError("文件没有有效的 PDF 文件头")
        digest = sha256()
        for offset in range(0, size, BLOCK):
            digest.update(mapped[offset:offset + BLOCK])
        document = Document(mapped)
        catalog = next((obj for obj in reversed(document.objects.values())
                        if isinstance(obj, dict) and obj.get("/Type") == "/Catalog"), {})
        encrypted = re.search(rb"/Encrypt\s+\d+\s+\d+\s+R\b", mapped[max(0, size - BLOCK):]) is not None
        pages = list(document.pages(catalog))
        if not pages:
            pages = [(ref, obj, obj.get("/Resources")) for ref, obj in document.objects.items()
                     if isinstance(obj, dict) and obj.get("/Type") == "/Page"]
        declared = document.resolve(document.dictionary(catalog.get("/Pages")).get("/Count"))
        count = declared if isinstance(declared, int) and len(pages) <= declared <= 100000 else len(pages)
        refs = {ref: number for number, (ref, _, _) in enumerate(pages, 1)}
        bookmarks = document.outlines(catalog, refs) if not encrypted else []
        if image_counts is not None and not encrypted:
            for number, (_, _, resource) in enumerate(pages, 1):
                xobjects = document.dictionary(document.dictionary(resource).get("/XObject"))
                image_counts[number] = sum(document.dictionary(item).get("/Subtype") == "/Image"
                                           for item in xobjects.values())
        text, cmaps = {}, {}
        if not encrypted:
            remaining = 32 * BLOCK
            for number, (_, page, resource) in enumerate(pages, 1):
                if remaining <= 0:
                    document.incomplete = True
                    break
                line = document.text(page, resource, cmaps, min(64 * 1024, remaining))
                if line:
                    text[number] = line
                    remaining -= len(line)
        characters = sum(char.isalnum() for line in text.values() for char in line)
        rich = bool(count and len(text) >= max(1, (count + 4) // 5) and characters >= count * 8)
        return dict(filename=path.name, sha256=digest.hexdigest(), size_bytes=size, pages=count,
                    type="text_rich" if rich else "scanned_or_image", bookmarks=bookmarks,
                    parser_partial=encrypted or document.incomplete or len(pages) != count or not count,
                    sliced=count > chunk_pages or size > LARGE_PDF), text


def slice_pdf(path, output, chunk_pages=20, *, display_name=None):
    if not 1 <= chunk_pages <= 10000:
        raise ValueError("每块页数须在 1–10000 之间")
    path, output = checked(path), directory(output)
    index_path = output / "pdf-index.json"
    index = read_json(index_path) or {"version": 1, "pdfs": []}
    result, text = inspect(path, chunk_pages)
    result["filename"] = component(display_name or path.name)
    slug = Path(result["filename"]).stem[:40].rstrip(" .") or "课本"
    previous = next((row for row in index["pdfs"] if row["sha256"] == result["sha256"]), None)
    used = {row.get("output_stem", "").casefold() for row in index["pdfs"]}
    if previous:
        slug = previous.get("output_stem", slug)
    elif slug.casefold() in used:
        slug += "-" + result["sha256"][:12]
    component(slug + ".md")
    result["output_stem"], result["chunks"] = slug, []
    ocr = []
    for number, (start, end, title) in enumerate(
            spans(result["pages"], result["bookmarks"], chunk_pages, result["sliced"]), 1):
        row = {"id": f"c{number:02}", "start_page": start, "end_page": end, "title": title}
        result["chunks"].append(row)
        available = [page for page in range(start, end + 1) if page in text]
        if result["type"] == "text_rich" and available:
            name = f"{slug}-c{number:02}-p{start:03}-{end:03}.md"
            heading = f"# {title}\n\n" if title else ""
            paragraphs = [f"第 {page} 页\n{heading if i == 0 else ''}{text[page]}"
                          for i, page in enumerate(available)]
            atomic_text(output / name, "\n\n".join(paragraphs) + "\n")
            row["markdown"] = name
        if result["type"] == "scanned_or_image" or len(available) < end - start + 1:
            if result["type"] == "scanned_or_image":
                row["status"] = "pending_ocr"
            ocr.append({**row, "status": "pending_ocr",
                        "instruction": f"用 AI Agent 原生 PDF/OCR 工具提取第 {start}–{end} 页，保留原页码。"})
    if ocr or not result["pages"]:
        name = slug + "-ocr-plan.json"
        write_json(output / name, {"filename": result["filename"], "status": "pending_ocr", "chunks": ocr,
                                  "instruction": "按块交由 AI Agent 原生 PDF/OCR 工具提取，页数未知时先读取原 PDF 页数。"})
        result["ocr_plan"] = name
    index["pdfs"] = [row for row in index["pdfs"] if row["sha256"] != result["sha256"]] + [result]
    write_json(index_path, index)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="chunks 输出目录")
    parser.add_argument("--chunk-pages", type=int, default=20)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(slice_pdf(args.pdf, args.out, args.chunk_pages), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
