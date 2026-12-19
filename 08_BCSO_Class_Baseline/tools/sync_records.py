#!/usr/bin/env python3
"""Bring record front matter and field 1 back in step with the canonical tables.

When a release changes a class's label, parent or definition, every record that
quotes it is out of date. This rewrites only the mechanical parts:

  * front matter `label:` and `parent:`
  * the definition quoted in field 1 (Identity)
  * the words "Frozen definition" / "frozen parent", which stopped being true when
    RC-2.2 was superseded

It does not touch the prose in any other field. Where a definition changed, the
record's scope notes, necessary conditions, falsifier and findings may now argue
against the definition they sit under; those need reading, and the script lists
the records it changed so they can be reviewed.

    python3 tools/sync_records.py --dry-run
    python3 tools/sync_records.py
"""

import argparse
import re
import sys

from bcso_records import load_classes, parse_record, record_path, RECORDS, MAX_TIER

FM_FIELD = "^({key}):[ \t]*(.*)$"
QUOTED = re.compile(r'"([^"]{20,})"')


def section_1_bounds(text):
    start = text.find("\n## 1. Identity")
    if start < 0:
        return None
    nxt = text.find("\n## 2.", start)
    return (start, nxt if nxt > 0 else len(text))


def sync(path, row, apply_changes):
    text = path.read_text(encoding="utf-8")
    original = text
    notes = []

    for key in ("label", "parent"):
        want = row[key]
        m = re.search(FM_FIELD.format(key=key), text, re.M)
        if m and m.group(2).strip() != want:
            notes.append("%s %s -> %s" % (key, m.group(2).strip(), want))
            text = text[:m.start()] + "%s: %s" % (key, want) + text[m.end():]

    bounds = section_1_bounds(text)
    if bounds:
        head, body, tail = text[:bounds[0]], text[bounds[0]:bounds[1]], text[bounds[1]:]
        want = " ".join(row["definition"].split())
        if want not in " ".join(body.split()):
            quotes = QUOTED.findall(body)
            if len(quotes) == 1:
                body = body.replace('"%s"' % quotes[0], '"%s"' % row["definition"])
                notes.append("definition requoted")
            else:
                notes.append("DEFINITION NOT REQUOTED (%d quoted strings in field 1)" % len(quotes))
        # the release is no longer frozen: say which release the quote comes from
        body = body.replace("Frozen definition:", "RC-3.0 definition:")
        body = body.replace("frozen parent", "RC-3.0 parent")
        body = body.replace("Frozen parent", "RC-3.0 parent")
        body = body.replace("Development record. RC-3.0 is a draft release; the frozen RC-2.2 core "
                            "controls where the two meet.",
                            "Development record against the canonical RC-3.0 release; RC-2.2 is archived "
                            "in archive/RC-2.2/.")
        text = head + body + tail

    if text == original:
        return []
    if not notes:
        notes.append("release wording updated")
    if apply_changes:
        path.write_text(text, encoding="utf-8")
    return notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    classes = load_classes()
    touched = 0
    unresolved = []
    for cid, row in sorted(classes.items()):
        # the record file is named from the label, which a release may change
        candidates = list(RECORDS.glob("*/%s_*.md" % cid.replace(":", "_")))
        if not candidates:
            continue
        path = candidates[0]
        notes = sync(path, row, not args.dry_run)
        if notes:
            touched += 1
            print("%s %s: %s" % (cid, row["label"], "; ".join(notes)))
            if any("NOT REQUOTED" in n for n in notes):
                unresolved.append(cid)
        # a label change also changes the file name the tools expect
        want_path = record_path(row)
        if want_path != path:
            if args.dry_run:
                print("  rename -> %s" % want_path.name)
            else:
                path.rename(want_path)

    print("\n%d records changed (tiers through %d)" % (touched, MAX_TIER))
    if unresolved:
        print("field 1 holds more than one quoted string, requote by hand: " + ", ".join(unresolved))
        return 1
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
    sys.exit(main())
