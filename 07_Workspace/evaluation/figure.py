"""Draw one run: for every kind of request, the share EIC got right beside the better of two simple guesses.

    python evaluation/figure.py evaluation/results/trained.json --out evaluation/results/kinds.svg
"""
import argparse
import json
from html import escape
from pathlib import Path

ROW, LEFT, WIDE, TOP = 17, 210, 420, 74
INK, SOFT, GRID, SURFACE, EIC, GUESS = "#191919", "#666666", "#e4e4e4", "#ffffff", "#257de0", "#f47230"


def shares(run):
    """[(kind, share right, share the better guess gets)], best first. A kind that never got as far as a question has neither and comes last."""
    rows = [(s["family"], (s["fresh"] or {}).get("right", 0) / max(1, (s["fresh"] or {}).get("asked", 1)), max(s["copying"], s["commonest"])) if "copying" in s else
            (s["family"], None, None) for s in run["sessions"]]
    return sorted(rows, key=lambda r: (r[1] is None, -(r[1] or 0), r[2] or 0, r[0]))


def draw(rows, title):
    x, height = lambda share: LEFT + share * WIDE, TOP + ROW * len(rows) + 34
    text = lambda at, y, said, anchor="start", fill=SOFT, size=11, more="": f'<text x="{at:.1f}" y="{y:.1f}" text-anchor="{anchor}" fill="{fill}" font-size="{size}"{more}>{escape(said)}</text>'
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LEFT + WIDE + 40} {height}" width="{LEFT + WIDE + 40}" height="{height}" font-family="system-ui, sans-serif" role="img">',
           f"<title>{escape(title)}</title>", f'<rect width="100%" height="100%" fill="{SURFACE}"/>', text(12, 24, title, fill=INK, size=14, more=' font-weight="600"')]
    for at, colour, said in ((12, EIC, "EIC"), (62, GUESS, "better of two simple guesses: copy the most similar example, or give the commonest answer")):
        out += [f'<circle cx="{at + 5}" cy="43" r="{6 if colour == EIC else 3.2}" fill="{colour}"/>', text(at + 14, 47, said)]
    for share in (0, 0.25, 0.5, 0.75, 1):
        out += [f'<line x1="{x(share):.1f}" x2="{x(share):.1f}" y1="{TOP - 6}" y2="{height - 28}" stroke="{GRID}"/>', text(x(share), height - 12, f"{share:.0%}", "middle")]
    for i, (kind, right, guess) in enumerate(rows):
        y = TOP + ROW * i + ROW / 2
        out.append(text(LEFT - 12, y + 4, kind.replace("_", " "), "end", INK))
        if right is None:
            out.append(text(LEFT + 9, y + 4, "never asked"))
            continue
        out += [f'<line x1="{x(min(right, guess)):.1f}" x2="{x(max(right, guess)):.1f}" y1="{y}" y2="{y}" stroke="{GRID}" stroke-width="2"/>']
        out += [f'<circle cx="{x(share):.1f}" cy="{y}" r="{size}" fill="{colour}"/>' for share, colour, size in ((right, EIC, 6), (guess, GUESS, 3.2))]     # a ring where both are equal
    return "\n".join([*out, "</svg>"]) + "\n"


if __name__ == "__main__":
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("run", type=Path)
    ask.add_argument("--out", type=Path, required=True)
    given = ask.parse_args()
    found = shares(json.loads(given.run.read_text()))
    never = sum(right is None for _, right, _ in found)
    given.out.write_text(draw(found, f"Share of new requests answered correctly, {len(found)} kinds" + (f", {never} of them never asked" if never else "")))
