"""Controls, seals and the predeclared decision for all profiles."""
from collections import Counter, defaultdict
from statistics import mean

from ...kit.engine import digest, need
from .. import control
from ..native import methods
from .induction import LABELS, forecast

BLOCKS = 3
PAIRS = 12
PILOT = 18
PRIMARY = ("previous_eic", "repeat_last")


def observed(batch):
    return {d: {key: [p["events"][key]["response"] for p in trials] for key in trials[0]["events"]}
            for d, trials in batch.items()}


def vote(rows, key):
    labels = [p["events"][key]["response"] for p in rows]
    counts = Counter(labels)
    return max(reversed(labels), key=counts.get)


def controls(history, anchors, split):
    baselines = dict(repeat_last=observed(anchors), pooled={}, matched={}, previous_eic={})
    for d, trials in anchors.items():
        for i, anchor in enumerate(trials):
            rows = history[d] + [anchor]
            matched = [p for p in rows if p["dose"] == anchor["dose"]]
            for key in anchor["events"]:
                for name, sample in (("pooled", rows), ("matched", matched)):
                    baselines[name].setdefault(d, {}).setdefault(key, []).append(vote(sample, key))
    earlier = {d: v[-7:-3] for d, v in history.items()}
    for i in range(PAIRS):
        control.checkpoint(f"Rebuilding the prior EIC comparison {i+1}/{PAIRS}")
        current = {d: v[-3:] + [anchors[d][i]] for d, v in history.items()}
        legacy, _ = methods.choose(current, split, [earlier])
        for d, values in methods.predict(legacy, current).items():
            for key, value in values.items():
                baselines["previous_eic"].setdefault(d, {}).setdefault(key, []).append(value)
    return baselines


def predictions(history, anchors, split, growth, first, incumbent):
    programs = dict(evolved=growth["selected"], no_library=growth["cold"], frozen=first)
    if incumbent:
        programs["incumbent"] = incumbent
    forecasts = {k: forecast(program, growth["records"], history, anchors) for k, program in programs.items()}
    forecasts.update(controls(history, anchors, split))
    return forecasts


def validate(values, catalog, actual=False, *, width=PAIRS):
    need(isinstance(values, dict) and values.keys() == catalog.keys() and len(values) == 30,
         "Incomplete profile coverage.")
    for d, endpoints in values.items():
        need(isinstance(endpoints, dict) and endpoints and endpoints.keys() == catalog[d]["goals"].keys(),
             "Incomplete endpoint coverage.")
        for seq in endpoints.values():
            need(type(seq) is list and len(seq) == width and all(x in LABELS or (x is None and not actual) for x in seq),
                 "Incomplete or invalid observation vector.")


def assess(forecasts, actual, catalog):
    validate(actual, catalog, actual=True)
    required = {"evolved", "frozen", "no_library", "repeat_last", "pooled", "matched", "previous_eic"}
    need(isinstance(forecasts, dict) and set(forecasts) in (required, required | {"incumbent"}),
         "Missing or unknown study control.")
    scores, by_profile = {}, {d: {} for d in actual}
    for name, values in forecasts.items():
        # Only the prior EIC interface supports an explicit abstention.
        validate(values, catalog, actual=name != "previous_eic")
        by_kernel = defaultdict(list)
        hits = skipped = total = 0
        for d, targets in actual.items():
            pairs = [(pred, outcome) for key, seq in targets.items()
                     for pred, outcome in zip(values[d][key], seq, strict=True)]
            count = sum(a == b for a, b in pairs)
            hits += count
            total += len(pairs)
            skipped += sum(a is None for a, _ in pairs)
            by_profile[d][name] = dict(correct=count, n=len(pairs))
            by_kernel[catalog[d]["kernel"]].append(count / len(pairs))
        need(total == 101 * PAIRS and len(by_kernel) == 28, "Unexpected panel structure.")
        macro = mean(p[name]["correct"] / p[name]["n"] for p in by_profile.values())
        scores[name] = dict(correct=hits, n=total, skipped=skipped, macro=round(macro, 10),
                            grouped=round(mean(map(mean, by_kernel.values())), 10))
    return scores, by_profile


def verdict(blocks):
    need(len(blocks) == BLOCKS, "The prospective test is incomplete.")
    rows = [b["scores"] for b in blocks]
    need(all(r.keys() == rows[0].keys() for r in rows), "Missing controls.")
    primary = [all(row["evolved"][metric] > row[control][metric] for control in PRIMARY
                   for metric in ("correct", "macro")) for row in rows]
    totals = {key: dict(correct=sum(r[key]["correct"] for r in rows), n=sum(r[key]["n"] for r in rows),
                        macro=mean(r[key]["macro"] for r in rows), grouped=mean(r[key]["grouped"] for r in rows),
                        skipped=sum(r[key]["skipped"] for r in rows)) for key in rows[0]}
    replace = "incumbent" not in totals or totals["evolved"]["correct"] > totals["incumbent"]["correct"]
    profiles = {}
    for d in sorted(blocks[0]["profiles"]):
        counts = [b["profiles"][d] for b in blocks]
        profiles[d] = dict(n=sum(v["evolved"]["n"] for v in counts),
                           **{key: sum(v[key]["correct"] for v in counts) for key in totals})
    return dict(passed=primary, sustained=all(primary), replaces=replace, totals=totals, profiles=profiles)


def seal(index, growth, forecasts, anchors):
    return digest([index, growth, forecasts, anchors])
