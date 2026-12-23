"""Independent evaluation of EIC through the entry every user has.

This program never imports EIC. It starts sessions over HTTP exactly as a person would: ask, answer
the question EIC comes back with, receive an answer, say whether it was right, then ask new things
of the same kind. Tasks and scoring come from reasoning-gym, which knows nothing of EIC.

    python evaluate.py --split development --url http://127.0.0.1:8714 --out result.json
"""
import argparse
import json
import random
import re
import subprocess
import time
import urllib.error
import urllib.request
import warnings
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
make = Lock()


def post(url, body, timeout):
    data = json.dumps(body).encode()
    call = urllib.request.Request(url + "/api/skills/eic.request", data, {"Content-Type": "application/json", "Content-Length": str(len(data))})
    try:
        with urllib.request.urlopen(call, timeout=timeout) as reply:
            return json.load(reply)["result"]["data"]
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"{error.code}: {error.read()[:300]!r}") from None


def tasks(family, count, seed):
    import reasoning_gym
    with make:
        data = reasoning_gym.create_dataset(family, size=count, seed=seed)
        rows, seen = [], set()
        for i in range(count):
            row = data[i]
            if row["question"] not in seen and row["answer"] is not None:
                seen.add(row["question"])
                rows.append(row)
    return data, rows


def tokens(text):
    return Counter(re.findall(r"\w+|[^\w\s]", text.lower()))


def nearest(question, shown):
    """What copying the answer of the most similar worked example would score."""
    mine = tokens(question)
    return max(shown, key=lambda r: sum((mine & tokens(r["question"])).values()) / (1 + sum((mine | tokens(r["question"])).values())))["answer"]


def session(family, a):
    began = time.time()
    out = {"family": family, "examples": 0, "questions": [], "delivered": False, "first": None, "fresh": None, "before": None, "after": None, "error": None}
    try:
        data, rows = tasks(family, 1 + a.examples + 2 * a.fresh + 12, a.seed)
        fresh, again = rows[1 + a.examples:1 + a.examples + a.fresh], rows[1 + a.examples + a.fresh:1 + a.examples + 2 * a.fresh]
        if len(fresh) < 5:                      # families with few distinct tasks
            cut = max(1, (len(rows) - 1) * 2 // 3)
            rows, fresh, again = rows[:1 + cut], rows[1 + cut:1 + cut + a.fresh], []
        pool = rows[1:1 + a.examples]
        right = lambda row, answer: answer is not None and float(data.score_answer(answer, row)) >= 0.99

        def score(batch, tell=False):
            good, sure, seconds, notes = 0, [], [], []
            for row in batch:
                start = time.time()
                v = post(a.url, {"project": a.project, "request": row["question"], "wait_seconds": a.quick}, a.quick + 60)
                if v["question"] and v["guess"] is not None:        # nothing more to show it, so take its best guess
                    v = post(a.url, {"project": a.project, "regarding": v["id"], "settle": True, "wait_seconds": a.quick}, a.quick + 60)
                seconds.append(time.time() - start)
                fine = right(row, v["answer"])
                good += fine
                if v["answer"] is not None:
                    sure.append([v["confidence"], bool(fine), v["verified"]])
                    if tell:
                        post(a.url, {"project": a.project, "regarding": v["id"], "wait_seconds": 0,
                                     "outcome": {"correct": bool(fine), "answer": None if fine else str(row["answer"])}}, 60)
                elif len(notes) < 2:
                    notes.append(f"{v['status']} {v['gap']}")
            return {"right": good, "asked": len(batch), "answered": len(sure), "sure": sure, "seconds": round(sorted(seconds)[len(seconds) // 2], 2) if seconds else 0, "notes": notes}

        view = post(a.url, {"project": a.project, "request": rows[0]["question"], "wait_seconds": a.quick}, a.quick + 60)
        end, settled = time.time() + a.seconds, False
        while view["status"] != "delivered" and time.time() < end:
            if view["question"]:
                wanted = max(2, int((view["wanted"] or {}).get("examples") or 6))
                give, pool = pool[:wanted], pool[wanted:]
                out["questions"].append({"gap": view["gap"], "asked for": wanted, "given": len(give), "after": round(time.time() - began, 1), "text": view["question"][:260]})
                if not give:
                    settled, view = True, post(a.url, {"project": a.project, "regarding": view["id"], "settle": True, "wait_seconds": min(30, max(5, end - time.time()))}, 90)
                    break
                out["examples"] += len(give)
                view = post(a.url, {"project": a.project, "regarding": view["id"], "examples": [{"request": r["question"], "answer": str(r["answer"])} for r in give],
                                    "wait_seconds": min(60, max(1, end - time.time()))}, 120)
            else:
                view = post(a.url, {"project": a.project, "regarding": view["id"], "wait_seconds": min(30, max(1, end - time.time()))}, 90)
        if view["status"] != "delivered" and not settled:       # out of time: take the best it has
            view = post(a.url, {"project": a.project, "regarding": view["id"], "settle": True, "wait_seconds": a.quick}, 90)
        out["seconds"] = round(time.time() - began, 1)
        shown = rows[1:1 + out["examples"]]
        out["copying"] = sum(right(r, str(nearest(r["question"], shown))) for r in fresh) / len(fresh) if shown else 0.0
        if view["status"] == "delivered":
            out["delivered"], out["first"] = True, right(rows[0], view["answer"])
            out["verified"], out["confidence"] = view["verified"], view["confidence"]
            out["method"] = str((view["basis"] or {}).get("method", (view["basis"] or {}).get("skill")))[:400]
            out["fresh"] = score(fresh)
            if again and a.outcomes and out["fresh"]["right"] < len(fresh):
                # The yardstick is a second set of requests, asked before and after. Comparing with the first set would
                # flatter EIC: it is only here because some of those went wrong, and bad luck does not repeat itself.
                out["before"] = score(again)
                learn = score(fresh, tell=True)     # the first requests once more, now saying what was right
                time.sleep(a.reflect)
                out["after"] = {**score(again), "told": learn["asked"]}
    except Exception as error:
        out["error"] = f"{type(error).__name__}: {error}"[:300]
    out["total"] = round(time.time() - began, 1)
    f = out["fresh"] or {"right": 0, "asked": a.fresh}
    line = f"{family:28} {f['right']:>2}/{f['asked']:<2} {'verified   ' if out.get('verified') else 'provisional' if out['delivered'] else '-          '} ex {out['examples']:>2} {out.get('seconds', 0):>6}s  copy {out.get('copying', 0):.2f}"
    line += f"  told, then {out['before']['right']} -> {out['after']['right']} of {out['after']['asked']}" if out["after"] else ""
    print(line, "|", (out.get("method") or out["error"] or (out["questions"][-1]["text"] if out["questions"] else ""))[:a.show], flush=True)
    return out


def commit():
    """The commit this workspace is at, and whether it has been changed since."""
    ask = lambda *words: subprocess.run(["git", "-C", str(HERE.parent), *words], capture_output=True, text=True).stdout.strip()
    return ask("rev-parse", "HEAD") + (" with changes" if ask("status", "--porcelain", "--", ".") else "")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--split", default="development", choices=("development", "held_out"))
    p.add_argument("--families", nargs="*")
    p.add_argument("--url", default="http://127.0.0.1:8714")
    p.add_argument("--project", default="evaluation")
    p.add_argument("--examples", type=int, default=24)
    p.add_argument("--fresh", type=int, default=20)
    p.add_argument("--seconds", type=float, default=60, help="how long a session waits for a first answer")
    p.add_argument("--quick", type=float, default=8, help="how long to wait for each later answer")
    p.add_argument("--reflect", type=float, default=30, help="how long to leave it alone with reported outcomes before testing again")
    p.add_argument("--together", type=int, default=2, help="sessions in progress at once")
    p.add_argument("--seed", type=int, default=2024)
    p.add_argument("--outcomes", action="store_true", help="after the clean test, report outcomes and test again on new requests")
    p.add_argument("--show", type=int, default=120)
    p.add_argument("--commit", default=commit(), help="the code the server runs. Read from git when it is not given")
    p.add_argument("--out")
    a = p.parse_args()
    split = json.loads((HERE / "split.json").read_text())
    families = a.families or split[a.split]
    random.Random(a.seed).shuffle(families)
    began = time.time()
    with ThreadPoolExecutor(a.together) as pool:
        rows = list(pool.map(lambda f: session(f, a), families))
    asked = [r["fresh"] for r in rows if r["fresh"]]
    full = [r["family"] for r in rows if r["fresh"] and r["fresh"]["right"] == r["fresh"]["asked"]]
    share = sum((r["fresh"]["right"] / r["fresh"]["asked"]) if r["fresh"] else 0 for r in rows) / len(rows)
    sure = [s for f in asked for s in f["sure"]]
    said = lambda v: [s for s in sure if s[2] is v]
    summary = {"split": a.split, "families": len(rows), "every fresh request right": len(full), "mean share right": round(share, 4),
               "copying the nearest example": round(sum(r.get("copying", 0) for r in rows) / len(rows), 4),
               "answers called verified": [sum(s[1] for s in said(True)), len(said(True))], "answers called provisional": [sum(s[1] for s in said(False)), len(said(False))],
               "minutes": round((time.time() - began) / 60, 1), "errors": [r["family"] for r in rows if r["error"]]}
    print(json.dumps(summary, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps({"summary": summary, "settings": {k: v for k, v in vars(a).items() if k != "out"}, "sessions": rows}, indent=1))


if __name__ == "__main__":
    main()
