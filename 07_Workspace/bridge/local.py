"""Bounded EIC skills that operate on supplied content entirely in memory."""

import csv
import difflib
import io
import json
import re
from decimal import Decimal, localcontext
from typing import Literal

from pydantic import Field

from .contracts import Inputs, Result, Skill


TEXT = {"accept": ".txt,.md,.csv,.json,.log"}
MAX_ROWS = 5_000
DISPLAY = 50
NUMERIC_RULE = "Decimal values allow up to 40 significant digits and adjusted exponents from -100 to 100."


def _names(raw: str, limit: int = 64) -> list[str]:
    """A single CSV record also permits quoted terms containing commas."""
    if not raw.strip():
        return []
    try:
        values = [v.strip() for v in next(csv.reader([raw], strict=True, skipinitialspace=True))]
    except csv.Error as exc:
        raise ValueError("Check the quoting in the comma-separated list.") from exc
    if len(values) > limit or len(set(values)) != len(values) or any(not 1 <= len(v) <= 120 for v in values):
        raise ValueError(f"Supply up to {limit} distinct, nonempty names or terms of at most 120 characters.")
    return values


def _csv(text: str) -> tuple[list[str], list[dict]]:
    reader = csv.reader(io.StringIO(text.removeprefix("\ufeff"), newline=""), strict=True)
    try:
        fields = [v.strip() for v in next(reader, [])]
        if not 1 <= len(fields) <= 64 or len(set(fields)) != len(fields) or not all(fields):
            raise ValueError("Use 1 to 64 unique, nonempty CSV headers.")
        if any(len(v) > 120 or "\n" in v or "\r" in v for v in fields):
            raise ValueError("CSV headers must fit on one line of at most 120 characters each.")
        records = []
        for n, values in enumerate(reader, 1):
            if n > MAX_ROWS:
                raise ValueError(f"Use at most {MAX_ROWS} records.")
            if len(values) != len(fields):
                raise ValueError(f"CSV data row {n} has {len(values)} fields. Expected {len(fields)}.")
            records.append(dict(zip(fields, values)))
        return fields, records
    except csv.Error as exc:
        raise ValueError(f"Malformed CSV at line {reader.line_num}. Check delimiters and quotes.") from exc


def _decimal(raw: str) -> Decimal | None:
    if len(raw) <= 64 and re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]{1,3})?", raw):
        value = Decimal(raw)
        if len(value.as_tuple().digits) <= 40 and abs(value.adjusted()) <= 100:
            return value
    return None


class Profile(Inputs):
    csv_text: str = Field(min_length=1, max_length=100_000, description="Comma-separated data with a header row.",
                          json_schema_extra={"accept": ".csv"})


def profile(args: Profile) -> Result:
    fields, records = _csv(args.csv_text)
    if not records:
        raise ValueError("Add at least one data row after the CSV headers.")
    rows = []
    for field in fields:
        values = [record[field].strip() for record in records]
        numbers, non_numeric = [], []
        for i, value in enumerate(values, 1):
            if value:
                number = _decimal(value)
                if number is None:
                    non_numeric.append(i)
                else:
                    numbers.append(number)
        row = {"column": field, "missing": values.count(""), "distinct": len(set(values) - {""}),
               "numeric": len(numbers), "non_numeric": len(non_numeric), "non_numeric_examples": non_numeric[:5]}
        if numbers:
            with localcontext() as ctx:
                # Exact for the allowed exponent range, significant digits and record count.
                ctx.prec = 256
                total = sum(numbers)
                ctx.prec = 20
                row.update(min=str(min(numbers)), max=str(max(numbers)), total=str(total),
                           mean=str(total / len(numbers)))
        rows.append(row)
    missing = sum(r["missing"] for r in rows)
    return Result(summary=f"Profiled {len(records)} data rows and {len(fields)} columns. Found {missing} blank cells.",
                  data={"count": len(records), "rows": rows}, sources=["Supplied CSV, data rows numbered from 1"],
                  limitations=["Values are trimmed. Statistics use numeric cells only. Means round to 20 significant digits.",
                               "Examples show the first five nonnumeric data row numbers per column.", NUMERIC_RULE])


class Search(Inputs):
    text: str = Field(min_length=1, max_length=100_000, description="Text to search.", json_schema_extra=TEXT)
    terms: str = Field(min_length=1, max_length=512, description="Up to 12 comma-separated words or phrases.")
    match: Literal["any", "all"] = Field(default="any", description="Require any or all terms on the same line.")


def search(args: Search) -> Result:
    terms = _names(args.terms, 12)
    if not terms:
        raise ValueError("Supply at least one search term.")
    patterns = [re.compile(re.escape(term), re.IGNORECASE) for term in terms]
    rows = []
    count = 0
    for line_no, line in enumerate(args.text.splitlines(), 1):
        hits = [hit for pattern in patterns if (hit := pattern.search(line))]
        if not hits or (args.match == "all" and len(hits) != len(patterns)):
            continue
        count += 1
        if len(rows) < DISPLAY:
            pos = min(hit.start() for hit in hits)
            start = max(0, pos - 60)
            rows.append({"line": line_no, "column": pos + 1, "matches": [hit.group() for hit in hits],
                         "excerpt": line[start:start + 240]})
    return Result(summary=f"Found {count} matching lines. Showing {len(rows)}.",
                  data={"count": count, "rows": rows}, sources=["Supplied text, line and column numbers start at 1"],
                  limitations=["Literal, case-insensitive search. Each column points to the first match on that line."])


class Compare(Inputs):
    before: str = Field(max_length=30_000, description="Earlier text, up to 1,200 lines.", json_schema_extra=TEXT)
    after: str = Field(max_length=30_000, description="Revised text, up to 1,200 lines.", json_schema_extra=TEXT)
    context: int = Field(default=3, ge=0, le=10, description="Unchanged lines around each edit.")


def compare(args: Compare) -> Result:
    left, right = [s.replace("\r\n", "\n").replace("\r", "\n").splitlines(keepends=True)
                   for s in (args.before, args.after)]
    if max(len(left), len(right)) > 1200:
        raise ValueError("Compare at most 1,200 lines per version.")
    diff = list(difflib.unified_diff(left, right, "before", "after", n=args.context))
    added, removed = [sum(line.startswith(mark) for line in diff[2:]) for mark in "+-"]
    text = "".join(s if s.endswith("\n") else s + "\n\\ No newline at end of file\n" for s in diff)
    return Result(summary=f"Added {added} lines and removed {removed}." if diff else "No line changes.",
                  data={"added": added, "removed": removed, "text": text, "filename": "changes.diff"},
                  sources=["Supplied earlier text", "Supplied revised text"],
                  limitations=["Line endings are normalized to LF. A missing final newline counts as a change."])


def _object(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("Duplicate JSON object keys are ambiguous.")
    return record


def _json_number(token: str) -> Decimal:
    value = _decimal(token)
    if value is None:
        raise ValueError("Unsupported JSON number. " + NUMERIC_RULE)
    return value


def _json_records(content: str) -> list[dict]:
    try:
        obj = json.loads(content.removeprefix("\ufeff"), object_pairs_hook=_object,
                         parse_int=_json_number, parse_float=_json_number, parse_constant=_json_number)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON at line {exc.lineno}, column {exc.colno}.") from exc
    except RecursionError as exc:
        raise ValueError("JSON nesting is too deep.") from exc
    records = obj if isinstance(obj, list) else [obj]
    if len(records) > MAX_ROWS or not all(isinstance(row, dict) for row in records):
        raise ValueError(f"Use one JSON object or an array of up to {MAX_ROWS} objects.")
    return records


class Validate(Inputs):
    content: str = Field(min_length=1, max_length=100_000, description="CSV with headers or JSON records.",
                         json_schema_extra={"accept": ".csv,.json"})
    format: Literal["csv", "json"] = Field(default="csv", description="Format of the supplied records.")
    required_fields: str = Field(default="", max_length=512, description="Comma-separated fields that must have values.")
    numeric_fields: str = Field(default="", max_length=512, description="Comma-separated fields that must be numbers.")
    min_rows: int = Field(default=1, ge=1, le=MAX_ROWS, description="Minimum number of data rows.")


def validate(args: Validate) -> Result:
    required = _names(args.required_fields)
    numeric = set(_names(args.numeric_fields))
    checks = sorted(set(required) | numeric)
    records = _csv(args.content)[1] if args.format == "csv" else _json_records(args.content)
    issues = []
    count = 0

    def report(row, field, problem):
        nonlocal count
        count += 1
        if len(issues) < DISPLAY:
            issues.append({"row": row, "field": field, "problem": problem})

    if len(records) < args.min_rows:
        report(None, None, f"Expected at least {args.min_rows} records.")
    for n, record in enumerate(records, 1):
        for field in checks:
            value = record.get(field)
            if value is None or (isinstance(value, str) and not value.strip()):
                report(n, field, "Missing, null or blank")
            elif field in numeric:
                if args.format == "csv" and _decimal(value.strip()) is None:
                    report(n, field, "Expected a decimal number")
                elif args.format == "json" and not isinstance(value, Decimal):
                    report(n, field, "Expected a JSON number")
    return Result(summary=f"Checked {len(records)} records. Found {count} violations.",
                  data={"valid": count == 0, "count": len(records), "violations": count, "rows": issues},
                  sources=[f"Supplied {args.format.upper()} records, numbered from 1", "Supplied validation criteria"],
                  limitations=[f"Checks top-level fields by exact name. Shows at most {DISPLAY} violations.", NUMERIC_RULE])


class Document(Inputs):
    title: str = Field(min_length=1, max_length=160, description="One-line document title.")
    body: str = Field(min_length=1, max_length=60_000, description="Document body.", json_schema_extra=TEXT)
    format: Literal["markdown", "text"] = Field(default="markdown", description="Download format.")


def write(args: Document) -> Result:
    if not args.title.strip() or len(args.title.splitlines()) != 1 or not args.body.strip():
        raise ValueError("Supply a one-line title and nonempty text.")
    markdown = args.format == "markdown"
    text = ("# " if markdown else "") + args.title.strip() + "\n\n" + args.body
    return Result(summary=f"Prepared a document with {len(args.body.split())} body words.",
                  data={"text": text, "filename": "document.md" if markdown else "document.txt"},
                  sources=["Supplied title and body"], limitations=["The body is included verbatim."])


SKILLS = [
    Skill("data.profile", "Profile CSV", "Inspect missing values, distinct entries and numeric statistics.",
          ["Analyze", "Build"], Profile, profile),
    Skill("text.search", "Search text", "Locate literal terms with line numbers and excerpts.",
          ["Research", "Discover"], Search, search),
    Skill("text.compare", "Compare versions", "Compare two texts and export a unified diff.",
          ["Research", "Analyze", "Code"], Compare, compare),
    Skill("data.validate", "Validate records", "Check CSV or JSON against required fields, numbers and row counts.",
          ["Validate", "Analyze"], Validate, validate),
    Skill("document.write", "Prepare document", "Package your title and text as Markdown or plain text.",
          ["Write", "Build"], Document, write),
]
