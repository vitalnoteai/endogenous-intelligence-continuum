"""Generate portable, script-free artifacts from the caller's data and text."""
import base64
import csv
import io
import re
from decimal import Decimal
from html import escape
from pathlib import Path

from pydantic import Field, field_validator

from .contracts import Inputs, Result, Skill


_LOGO = (Path(__file__).resolve().parents[1] / "brand/eic-vector-cut.svg").read_bytes()
_LOGO_URI = "data:image/svg+xml;base64," + base64.b64encode(_LOGO).decode("ascii")


class _Document(Inputs):
    title: str = Field(min_length=1, max_length=80, description="Title for the exported document")

    @field_validator("*")
    @classmethod
    def printable(cls, value: str) -> str:
        if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", value):
            raise ValueError("Remove unsupported control characters")
        value = value.removeprefix("\ufeff").strip()
        if not value:
            raise ValueError("Supply nonblank text")
        return value


class Chart(_Document):
    csv_text: str = Field(
        min_length=1, max_length=12000, json_schema_extra={"accept": ".csv"},
        description="Two columns with headers, then 1–50 label and number pairs. Negative values are allowed.",
    )


def _chart_rows(content):
    try:
        records = [r for r in csv.reader(io.StringIO(content, newline=""), strict=True) if r]
    except csv.Error as error:
        raise ValueError("Check CSV quoting") from error
    if not 2 <= len(records) <= 51:
        raise ValueError("Supply a header followed by 1–50 rows")
    for index, row in enumerate(records, 1):
        if len(row) != 2 or not all(cell.strip() for cell in row):
            raise ValueError(f"Row {index} needs two populated columns")
        left, right = (cell.strip() for cell in row)
        if len(left) > 36 or len(right) > 22 or any("\n" in c or "\r" in c for c in row):
            raise ValueError(f"Use a single line for row {index}, up to 36 and 22 characters respectively")
        if index > 1 and not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]{1,3})?", right):
            raise ValueError(f"Use a decimal number in the second column of row {index}")
        yield left, right


def _text(value, x, y, size, width, *, anchor="start", color="#ECF6FF", weight=400):
    # Fit long labels without truncating the exported values.
    units = sum(1.05 if c in "WM@%" or not c.isascii() else 0.72 for c in value)
    fit = f' textLength="{width}" lengthAdjust="spacingAndGlyphs"' if units * size > width else ""
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}"{fit}>{escape(value)}</text>')


def chart(args: Chart) -> Result:
    (category, measure), *rows = _chart_rows(args.csv_text)
    values = [Decimal(value) for _, value in rows]
    low, high = min(0, *values), max(0, *values)
    span = high - low or 1
    origin = 380 + float(-low / span) * 540
    height = 166 + 48 * len(rows)
    description = "; ".join(f"{label}: {value}" for label, value in rows)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" '
        f'viewBox="0 0 1200 {height}" role="img" aria-labelledby="title description" '
        'font-family="Inter, Arial, sans-serif">',
        f'<title id="title">{escape(args.title)}</title>',
        f'<desc id="description">{escape(measure)} by {escape(category)}. {escape(description)}</desc>',
        '<defs><linearGradient id="bar"><stop stop-color="#338CFF"/>'
        '<stop offset="1" stop-color="#53EDDC"/></linearGradient></defs>',
        '<rect width="100%" height="100%" fill="#050F21" rx="16"/>',
        f'<image href="{_LOGO_URI}" x="1056" y="28" width="102" height="34"/>',
        _text(args.title, 40, 56, 31, 970, weight=700),
        _text(category, 40, 114, 17, 314, color="#53EDDC", weight=600),
        _text(measure, 1160, 114, 17, 220, anchor="end", color="#53EDDC", weight=600),
        f'<path d="M40 132H1160 M{origin:.3f} 132V{height - 34}" stroke="#61788F"/>',
    ]
    for i, ((label, number), value) in enumerate(zip(rows, values)):
        y = 156 + 48 * i
        width = float(abs(value) / span) * 540
        x, fill = (origin - width, "#FFB166") if value < 0 else (origin, "url(#bar)")
        parts.extend([
            _text(label, 40, y + 6, 18, 314),
            f'<rect x="{x:.3f}" y="{y - 10}" width="{width:.3f}" height="20" rx="4" fill="{fill}"/>',
            _text(number, 1160, y + 6, 18, 220, anchor="end", weight=600),
        ])
    return Result(
        summary=f"Charted {len(rows)} values for {measure} by {category}.",
        data={"filename": "chart.svg", "media_type": "image/svg+xml", "text": "\n".join(parts + ["</svg>"])},
        sources=["Submitted CSV"],
        limitations=["Bars use a linear scale including zero. Very small values may be visible only as labels."],
    )


class Slides(_Document):
    sections: str = Field(
        min_length=1, max_length=24000, json_schema_extra={"accept": ".txt,.md"},
        description="Up to 30 slides. Start each with a heading of up to 120 characters on its own line, followed by up to 700 characters of plain text. A blank line always begins the next slide, so there is none within a slide.",
    )


_STYLE = """
*{box-sizing:border-box}
html{scroll-snap-type:y proximity;color:#ecf6ff;background:#050f21;font:18px Inter,Arial,sans-serif}
body,h2,p{margin:0}
section{scroll-snap-align:start;min-height:100vh;min-height:100svh;padding:5vh 7vw;overflow-wrap:anywhere;
 display:flex;flex-direction:column;gap:6vh;background:radial-gradient(ellipse at 90% 0%,#102d49,transparent 64%)}
header,footer,nav{display:flex;gap:1rem;align-items:center}
header{padding-bottom:1.25rem;border-bottom:1px solid #314861;font-size:clamp(.85rem,1.7vw,1.2rem)}
header img{width:clamp(72px,10vw,114px);height:auto}
article{margin:auto 0;max-width:65rem}
h2{font:700 clamp(2rem,5.6vw,5rem)/1.08 'Space Grotesk',Arial,sans-serif;letter-spacing:-.035em}
p{font-size:clamp(1.1rem,2.3vw,2rem);line-height:1.5;white-space:pre-wrap;color:#c2d7eb;margin-top:1.3rem}
footer{justify-content:space-between;flex-wrap:wrap;color:#53eddc;font-variant-numeric:tabular-nums}
a{padding:.7rem 1rem;color:#ecf6ff;border:1px solid #405572;text-decoration:none;border-radius:10px}
a:last-child{background:linear-gradient(105deg,#53eddc,#b6ff78);color:#050f21;font-weight:600}
a:focus-visible{outline:3px solid #338cff;outline-offset:4px}
@media print{section{break-before:page;background:white;color:#050f21;min-height:0}
section:first-child{break-before:auto}p,footer{color:#0c1d33}nav{display:none}}
"""


def slides(args: Slides) -> Result:
    blocks = re.split(r"\n(?:[ \t]*\n)+", args.sections.replace("\r\n", "\n").replace("\r", "\n"))
    if len(blocks) > 30:
        raise ValueError("Use up to 30 slides per deck")
    title = escape(args.title)
    parts = [
        '<!doctype html><html lang="en"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:">""",
        f"<title>{title}</title><style>{_STYLE}</style></head><body>",
    ]
    for i, block in enumerate(blocks, 1):
        heading, _, body = block.strip().partition("\n")
        if not heading or len(heading) > 120 or len(body) > 700:
            raise ValueError(f"Slide {i} needs a heading up to 120 characters and body up to 700 characters. Its first line has {len(heading)} characters and the rest {len(body)}. A blank line begins a new slide.")
        links = f'<a href="#slide-{i - 1}">Back</a>' if i > 1 else ""
        if i < len(blocks):
            links += f'<a href="#slide-{i + 1}">Next</a>'
        elif i > 1:
            links += '<a href="#slide-1">Start</a>'
        parts.extend([
            f'<section id="slide-{i}" aria-labelledby="heading-{i}">',
            f'<header><img alt="EIC" src="{_LOGO_URI}"><span>{title}</span></header>',
            f'<article><h2 id="heading-{i}">{escape(heading)}</h2><p>{escape(body)}</p></article>',
            f'<footer>{i:02} / {len(blocks):02}<nav>{links}</nav></footer></section>',
        ])
    return Result(
        summary=f"Created {len(blocks)} {'slides' if len(blocks) > 1 else 'slide'} for {args.title}.",
        data={"filename": "slides.html", "media_type": "text/html", "text": "\n".join(parts + ["</body></html>"])},
        sources=["Submitted sections"],
        limitations=["Plain text is preserved. Open the HTML in a browser to navigate or print."],
    )


SKILLS = [
    Skill("artifact.chart", "Bar chart", "Turn two-column CSV into a labeled SVG chart.",
          ["Images", "Build"], Chart, chart),
    Skill("artifact.slides", "Slide deck", "Turn supplied sections into an offline HTML presentation.",
          ["Slides", "Write"], Slides, slides),
]
