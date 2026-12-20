"""Synthesize temporal response predictors. No domain names enter an induction packet."""
from itertools import combinations
from statistics import median

from ...kit.engine import digest, need
from .. import streams
from ..reasoning import infer_new
from .instruments import SWITCHES
import json
import math


def classify(study, entry, pair):
    measurements = [dict(endpoint=key, direction=direction,
                         reference=pair["reference"]["values"][key], probe=pair["probe"]["values"][key])
                    for key, direction in entry["goals"].items()]
    classified = infer_new(study, json.dumps(dict(measures=measurements)))
    need(classified["state"] == "prediction", "Comparison procedures disagree on the measured set.")
    labels = {key: goal for goal, r in classified["results"].items() if goal != "tradeoff" for key in r["members"]}
    events = {}
    for m in measurements:
        a, b = m["reference"], m["probe"]
        # Independent check of the learned comparison before treating it as evidence.
        expected = "ties" if math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) else (
            "gains" if (a < b) == (m["direction"] == "higher") else "losses")
        need(labels.get(m["endpoint"]) == expected, "The observed comparison failed independent replay.")
        events[m["endpoint"]] = dict(response=expected, size=abs(b - a) / max(abs(a), abs(b), 1e-12),
                                     dose=pair["dose"], direction=m["direction"])
    return events


def next_dose(d, history, errors):
    """Explore a different strength, or replicate a disputed measurement."""
    if d in SWITCHES:
        return 1, "binary intervention"
    if not history:
        return 1, "initial contrast"
    previous = history[-1]
    if errors:
        return previous["dose"], "repeat after a prediction error"
    series = list(previous["events"].values())
    observed = sum(event["response"] != "ties" for event in series)
    priority = (.5, 1.5, 1) if 2 * observed >= len(series) else (1.5, .5, 1)
    counts = {dose: sum(p["dose"] == dose for p in history) for dose in priority}
    return min(priority, key=counts.get), "test sensitivity" if 2 * observed >= len(series) else "test a larger change"


def tasks(episodes):
    for history in episodes:
        for domain, rounds in sorted(history.items()):
            for key in sorted(rounds[0]["events"]):
                yield domain, key, [r["events"][key] for r in rounds]


def encodings():
    fields = ("response", "size", "direction", "dose")
    return [list(combo) for width in (1, 2, 3) for combo in combinations(fields, width)]


def token(row, fields, cut):
    return "~".join(str(int(row[k] > cut)) if k == "size" else str(row[k]) for k in fields)


def fit(episodes, variants):
    rows = list(tasks(episodes))
    cut = median(row["size"] for _, _, seq in rows for row in seq[:-1])
    packets = []
    for fields, window in variants:
        traces = []
        for _, _, seq in rows:
            x = [token(r, fields, cut) for r in seq[:-1]]
            y = [r["response"] for r in seq[1:]]
            # A reset boundary is a hypothesis too. Pool short overlapping
            # histories when the data do not support a longer recurrence.
            width = min(window or len(x), len(x))
            traces.extend((x[i:i+width], y[i:i+width]) for i in range(len(x) - width + 1))
        packets.append(traces)
    return [dict(fields=f, window=w, cut=cut, machine=m)
            for (f, w), m in zip(variants, streams.invent(packets))]


def predict(method, history):
    table = streams.index(method["machine"])
    predictions = {}
    for d, key, seq in tasks([history]):
        inputs = [token(r, method["fields"], method["cut"]) for r in seq[-method["window"]:]]
        output = streams.execute_chain([table], inputs)
        predictions.setdefault(d, {})[key] = output[-1] if output else None
    return predictions


def actual(history):
    return {d: {k: e["response"] for k, e in rows[-1]["events"].items()} for d, rows in history.items()}


def assess(forecast, observed):
    need(forecast.keys() == observed.keys() and all(forecast[d].keys() == observed[d].keys() for d in observed),
         "Inconsistent forecast coverage.")
    cases = [(forecast[d][k], v) for d, values in observed.items() for k, v in values.items()]
    return dict(n=len(cases), matches=sum(a == b for a, b in cases), abstained=sum(a is None for a, b in cases))


def choose(history, split, earlier=()):
    """Choose the representation on the last discovery transition, grouped by kernel."""
    variants = [(fields, window) for fields in encodings() for window in (1, 2, 0)]
    board = [dict(fields=f, window=w, matches=0, n=0, abstained=0, states=0) for f, w in variants]
    for part in range(4):
        learn = [{d: rows for d, rows in h.items() if split[d] != part} for h in [*earlier, history]]
        withheld = {d: rows for d, rows in history.items() if split[d] == part}
        inputs = {d: rows[:-1] for d, rows in withheld.items()}
        candidates = fit(learn, variants)
        for result, machine in zip(board, candidates):
            metrics = assess(predict(machine, inputs), actual(withheld))
            for k, v in metrics.items():
                result[k] += v
            result["states"] += machine["machine"]["states"]
    decision = min(board, key=lambda row: (-row["matches"], row["abstained"], row["states"], len(row["fields"])))
    selected = fit([*earlier, history], [(decision["fields"], decision["window"])])[0]
    return selected, board


def seal(history, initial, selected, incumbent):
    predictions = dict(first=predict(initial, history), last_observation=actual(history),
                       candidate=predict(selected, history))
    if incumbent:
        predictions["incumbent"] = predict(incumbent, history)
    return predictions, digest([selected, predictions])


def verdict(predictions, outcomes):
    scores = {key: assess(value, outcomes) for key, value in predictions.items()}
    chosen = scores["candidate"]
    eligible = (not chosen["abstained"] and chosen["n"] > 0 and
                chosen["matches"] >= max(scores[k]["matches"] for k in ("first", "last_observation"))
                and ("incumbent" not in scores or chosen["matches"] > scores["incumbent"]["matches"]))
    return scores, eligible
