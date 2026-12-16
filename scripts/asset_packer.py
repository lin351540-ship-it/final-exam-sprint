"""Prepare the offline art library. Pillow is only required for conversion."""

import argparse
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile


ASSETS = Path(__file__).resolve().parents[1] / "assets"
IMAGE_SUFFIXES = {".webp", ".png", ".jpg", ".jpeg"}
STUDIO_ART = {"uiIcons": "ui-icons", "pomodoroArt": "pomodoro", "tarotArt": "tarot", "studioArt": "studio"}
LIMIT = 1_500_000


def image_files(root, *, recursive=True, suffixes=IMAGE_SUFFIXES):
    """Only local art, never raw sources, links or unrelated files in the archive."""
    root = Path(root)
    if not root.is_dir() or root.is_symlink() or root.resolve() != root.parent.resolve() / root.name:
        return
    resolved = root.resolve()
    for path in sorted(root.rglob("*") if recursive else root.iterdir()):
        relative = path.relative_to(root)
        if (path.suffix.lower() in suffixes and path.is_file() and not path.is_symlink()
                and path.resolve() == resolved / relative
                and not any(part.startswith(".") for part in relative.parts)):
            yield path


def studio_image_format(raw):
    """Recognize the two standalone raster formats used by the studio library."""
    if (len(raw) >= 20 and raw[:4] == b"RIFF" and raw[8:12] == b"WEBP"
            and int.from_bytes(raw[4:8], "little") + 8 == len(raw)
            and raw[12:16] in {b"VP8 ", b"VP8L", b"VP8X"}):
        fmt = "webp"
    elif raw.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR") and raw.endswith(b"IEND\xaeB`\x82"):
        fmt = "png"
    else:
        return ""
    try:
        from PIL import Image
    except ImportError:
        return fmt
    try:
        with Image.open(BytesIO(raw), formats=[fmt.upper()]) as image:
            image.verify()
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        return ""
    return fmt


def studio_images(assets, directory):
    assets = Path(assets)
    if (directory not in STUDIO_ART.values() or assets.is_symlink()
            or assets.resolve() != assets.parent.resolve() / assets.name):
        return
    suffixes = {".webp"} if directory == STUDIO_ART["studioArt"] else {".webp", ".png"}
    for path in image_files(assets / directory, recursive=False, suffixes=suffixes):
        try:
            blob = path.read_bytes()
        except OSError:
            continue
        if studio_image_format(blob) == path.suffix.lower()[1:]:
            yield path, blob


def studio_image_files(assets, directory):
    for path, _ in studio_images(assets, directory):
        yield path


def _studio_entries(assets):
    for directory in STUDIO_ART.values():
        for path, blob in studio_images(assets, directory):
            yield f"{directory}/{path.name}", blob


def _studio_report(entries):
    files = [{"name": name, "bytes": len(blob)} for name, blob in entries.items()]
    size = sum(row["bytes"] for row in files)
    return {"files": files, "count": len(files), "total_bytes": size, "total_KB": round(size / 1024, 2)}


def studio_art_report(assets=ASSETS):
    return _studio_report(dict(_studio_entries(assets)))


def convert(source, cover):
    from PIL import Image, ImageOps

    with Image.open(source) as image:
        image = ImageOps.exif_transpose(image)
        size = (720, 960) if cover else (840, 525) if image.width > image.height else (840, 1050)
        mode = "RGBA" if "A" in image.getbands() or "transparency" in image.info else "RGB"
        image = ImageOps.fit(image.convert(mode), size, method=Image.Resampling.LANCZOS)
        buffer = BytesIO()
        image.save(buffer, "WEBP", quality=82 if cover else 80, method=6)
        return buffer.getvalue()


def pack(raw, output=None, archive=None, *, studio_assets=None):
    """Encode before writing so an over-budget set never replaces the library."""
    inputs = {}
    for path in image_files(raw):
        name = path.stem.lower()
        kind, _, identifier = name.partition("_")
        if kind not in ("cover", "quote") or not identifier:
            continue
        key = f"{kind}s/{name}.webp"
        if key in inputs:
            raise ValueError(f"素材重名，请只保留一个源文件：{name}")
        inputs[key] = path
    studio = dict(_studio_entries(studio_assets)) if studio_assets is not None else {}
    if not inputs and not studio:
        raise ValueError("未找到 cover_* 或 quote_* 原图。")
    files = {name: convert(path, name.startswith("covers/")) for name, path in inputs.items()}
    size = sum(map(len, files.values()))
    # An extension can grow beyond a standard 16-image set.
    report = {"files": [{"name": name, "bytes": len(blob), "KB": round(len(blob) / 1024, 2)}
                        for name, blob in files.items()],
              "count": len(files), "total_bytes": size, "total_KB": round(size / 1024, 2),
              "budget_bytes": LIMIT, "within_budget": size <= LIMIT}
    if studio_assets is not None:
        report["studio_art"] = _studio_report(studio)
        report["combined_total_bytes"] = size + report["studio_art"]["total_bytes"]
    if len(files) <= 16 and size > LIMIT:
        report["error"] = "超出 1.5 MB，请更换大图后重试。未写入素材。"
        return report
    if output:
        for name, blob in files.items():
            target = Path(output) / name
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.is_file() or target.read_bytes() != blob:
                target.write_bytes(blob)
    if archive:
        if isinstance(archive, (str, Path)):
            Path(archive).parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(archive, "w", ZIP_STORED) as bundle:
            for entries in (files, studio):
                for name, blob in entries.items():
                    bundle.writestr(name, blob)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=ASSETS / "raw")
    parser.add_argument("--output", type=Path, help="默认写入 assets/themes；只传 --zip 时仅生成扩展包")
    parser.add_argument("--zip", type=Path, help="独立素材包，解压后将根目录交给 QIMO_THEME_DIR")
    parser.add_argument("--dry-run", action="store_true", help="仅在内存测量，不写文件")
    parser.add_argument("--include-studio-art", action="store_true", help="统计图标、番茄、塔罗和 Studio 素材，并随 --zip 一起打包")
    args = parser.parse_args()
    output = args.output or (None if args.zip else ASSETS / "themes")
    try:
        result = pack(args.raw, None if args.dry_run else output, None if args.dry_run else args.zip,
                      studio_assets=ASSETS if args.include_studio_art else None)
    except (OSError, ImportError, ValueError) as error:
        result = {"error": str(error)}
    print(json.dumps(result, ensure_ascii=False))
    return int("error" in result)


if __name__ == "__main__":
    raise SystemExit(main())
