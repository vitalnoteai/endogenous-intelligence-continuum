"""Grow a vocabulary from earlier observations, with chronological checks in a second interpreter."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys

from ...kit.engine import digest, need
from . import runtime

WORKER = Path(__file__).with_name("discover.py")
LABELS = ("gains", "losses", "ties")


def encode(event):
    return [LABELS.index(event["response"]), event["dose"], event["size"]]


def tracks(history):
    for domain, pairs in sorted(history.items()):
        for key in sorted(pairs[0]["events"]):
            yield domain, key, [encode(p["events"][key]) for p in pairs]


def search(rows, records):
    packet = dict(rows=rows, definitions=records, classes=len(LABELS))
    with TemporaryDirectory(prefix="eic-language-") as folder:
        path = Path(folder) / "induce.py"
        path.write_bytes(WORKER.read_bytes())
        try:
            process = subprocess.run([sys.executable, "-I", "-B", str(path)], cwd=folder,
                                     input=json.dumps(packet, allow_nan=False), timeout=90,
                                     text=True, capture_output=True)
        except subprocess.TimeoutExpired:
            raise ValueError("Operator discovery timed out.") from None
    need(process.returncode == 0, "Operator discovery failed. Install requirements-native.txt.")
    return json.loads(process.stdout)


def loss(score):
    return score["brier"] + (1 - score["correct"] / score["n"])


def rank(row):
    return (round((loss(row["fit"]) + loss(row["check"])) / 2, 10), row["cost"])


def grow(history, records, incumbent=None):
    # Withhold the last six time steps of every profile from expression generation.
    # Every score uses only observations strictly before the predicted target.
    rows = [seq for _, _, seq in tracks(history)]
    need(rows and len({len(r) for r in rows}) == 1 and 10 <= len(rows[0]) <= 64,
         "Use complete, equal-length development histories.")
    training = [r[:-6] for r in rows]
    library = runtime.definitions(records)
    results = search(training, records)
    choices = results["finalists"]
    if incumbent:
        choices.append(dict(tree=incumbent, origin="incumbent", cost=runtime.nodes(incumbent)))
    cutoff = len(rows[0]) - 6
    checked = []
    for row in choices:
        code = runtime.compile_steps(row["tree"], library)
        fitted = runtime.evaluate(code, training, 3)
        need(fitted == row.get("fit", fitted), "Independent operator replay disagrees with search.")
        row.update(fit=fitted, check=runtime.evaluate(code, rows, cutoff))
        checked.append(row)
    ordered = sorted(checked, key=rank)
    cold = next(r for r in ordered if r["origin"] == "base")
    best = ordered[0]
    reference = runtime.evaluate(runtime.compile_steps("hit", {}), rows, cutoff)
    # Learn new signatures from useful programs, favoring distinct arguments.
    # A generated name depends only on the definition, never the observations.
    added, signatures = [], set()
    selected = best["tree"]
    for row in ordered:
        tree = row["tree"]
        if (not isinstance(tree, list) or loss(row["check"]) >= loss(reference)
                or len(added) >= 4 or len(library) >= 24):
            continue
        entry, call = runtime.generalize(tree)
        signature = tuple(call[1:])
        if (not signature or entry["name"] in library or signature in signatures
                or (tree[0] in library and all(isinstance(arg, str) for arg in tree[1:]))):
            continue
        entry["inputs"] = list(signature)
        proposed = runtime.definitions([*library.values(), entry])
        need(runtime.expand(call, proposed) == runtime.expand(tree, library), "Invalid abstraction.")
        if row is best:
            selected = call
        added.append(entry)
        signatures.add(signature)
        library = proposed
    need(runtime.expand(selected, library) == runtime.expand(best["tree"], library), "Program changed.")
    return dict(records=[*records, *added], additions=[entry["name"] for entry in added],
                incumbent=incumbent, selected=selected, cold=cold["tree"], tried=results["tried"],
                fit_rows=len(rows) * (cutoff - 3), check_rows=len(rows) * 6, reference=reference,
                origin=best["origin"], candidates=ordered, input_digest=digest(training))


def forecast(program, records, history, anchors):
    code = runtime.compile_steps(program, runtime.definitions(records))
    output = {}
    for d, key, seq in tracks(history):
        for i, trial in enumerate(anchors[d]):
            x = encode(trial["events"][key])
            answer, _ = runtime.predict(code, [*seq, x], x[1])
            output.setdefault(d, {}).setdefault(key, []).append(LABELS[answer])
    return output
