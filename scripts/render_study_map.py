"""Render a compact study framework as a standalone SVG."""

import argparse
from html import escape
import json
from pathlib import Path
import textwrap


WIDTH = 600
FONT_FAMILY = "'Microsoft YaHei','PingFang SC','Noto Sans CJK SC',sans-serif"
INK = "#26322c"
MUTED = "#5d6259"
ACCENT = "#21594c"
LINE = "#88a69a"
PAPER = "#faf8f2"


def lines(value, field, limit, max_lines):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be non-empty text")
    wrapped = textwrap.wrap(" ".join(value.split()), width=limit)
    if len(wrapped) > max_lines:
        raise ValueError(f"{field} is too long; shorten the map text")
    return wrapped


def text(row_lines, x, y, size, color, weight=400):
    line_height = size + 9
    return [
        f'<text x="{x}" y="{y + index * line_height}" fill="{color}" '
        f'font-size="{size}" font-weight="{weight}">{escape(line)}</text>'
        for index, line in enumerate(row_lines)
    ]


def render_map(data):
    if not isinstance(data, dict):
        raise ValueError("map must be a JSON object")
    title = lines(data.get("title"), "title", 15, 2)
    branches = data.get("branches")
    flat = bool(data.get("flat"))
    minimum, maximum = (1, 7) if flat else (2, 5)
    if not isinstance(branches, list) or not minimum <= len(branches) <= maximum:
        raise ValueError(f"include {minimum} to {maximum} branches")

    cards = []
    y = 75 + 41 * len(title)
    for index, branch in enumerate(branches):
        if not isinstance(branch, dict):
            raise ValueError(f"branch {index + 1} must be an object")
        heading = lines(branch.get("title"), f"branch {index + 1} title", 17, 2)
        detail = lines(branch.get("detail"), f"branch {index + 1} detail", 23, 3)
        height = 31 * len(heading) + 27 * len(detail) + 34
        cards.append((y, height, heading, detail))
        y += height + 12

    height = y + 16
    highlight_first = bool(data.get("highlight_first"))
    first_y, first_height, _, _ = cards[0]
    last_connector = cards[-1][0] + 29
    nest = highlight_first and not flat
    main_end = first_y + 29 if nest else last_connector
    output = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="map-title">',
        f'<title id="map-title">{escape(data["title"])}</title>',
        f'<rect width="{WIDTH}" height="{height}" fill="{PAPER}"/>',
        f'<g font-family="{FONT_FAMILY}">',
        *text(title, 34, 60, 32, ACCENT, 700),
        f'<path d="M 47 {66 + 41 * (len(title) - 1)} V {main_end}" '
        f'fill="none" stroke="{LINE}" stroke-width="2"/>',
    ]
    if nest:
        output.append(
            f'<path d="M 101 {first_y + first_height} V {last_connector}" '
            f'fill="none" stroke="{LINE}" stroke-width="2"/>'
        )
    for index, (y, card_height, heading, detail) in enumerate(cards):
        fill = "#E5EFE9" if index == 0 and highlight_first else "#ffffff"
        x = 112 if index and nest else 74
        connector = 101 if index and nest else 47
        output.extend([
            f'<path d="M {connector} {y + 29} H {x}" stroke="{LINE}" stroke-width="2"/>',
            f'<circle cx="{connector}" cy="{y + 29}" r="4" fill="{ACCENT}"/>',
            f'<rect x="{x}" y="{y}" width="{564 - x}" height="{card_height}" rx="12" '
            f'fill="{fill}" stroke="#dedfd5"/>',
            *text(heading, x + 20, y + 32, 22, INK, 700),
            *text(detail, x + 20, y + 34 + 31 * len(heading), 18, MUTED),
        ])
    return "\n".join([*output, "</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map_json", type=Path)
    parser.add_argument("output_svg", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.map_json.read_text(encoding="utf-8-sig"))
        args.output_svg.write_text(render_map(data), encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
