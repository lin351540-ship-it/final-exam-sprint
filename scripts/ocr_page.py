"""Windows helper for Tesseract builds which cannot open Unicode data paths."""

import sys


def main():
    import pymupdf
    source, page, languages = sys.argv[1:]
    with pymupdf.open(source) as document:
        target = document[int(page) - 1]
        extracted = target.get_textpage_ocr(language=languages, dpi=200, full=True, tessdata=".")
        print(target.get_text(sort=True, textpage=extracted), end="")


if __name__ == "__main__":
    main()
