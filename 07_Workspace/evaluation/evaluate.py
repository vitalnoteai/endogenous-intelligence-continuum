"""Independent evaluation of EIC through the entry every user has.

This program never imports EIC. It starts sessions over HTTP exactly as a person would: ask, answer
the question EIC comes back with, receive an answer, ask new things of the same kind, and say which
answers were right. Tasks and scoring come from reasoning-gym, which knows nothing of EIC.

    python evaluate.py --split development --url http://127.0.0.1:8714 --out result.json

The result file is written after every session. Started again with the same file, the program goes on
with the kinds it had not begun. One that was cut off is not repeated and counts as nothing right.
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
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from threading import Lock

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
GYM = "0.1.25"              # the version of reasoning-gym the protocol names
COLUMNS = ["right", "confidence", "called tested", "seconds", "asked to be shown more"]     # one row per answer. No confidence: EIC gave no answer, or no estimate
make = Lock()


def post(url, body, timeout, skill="eic.request"):
    data = json.dumps(body).encode()
    call = urllib.request.Request(f"{url}/api/skills/{skill}", data, {"Content-Type": "application/json", "Content-Length": str(len(data))})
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


def yardstick(data, shown, fresh):
    """What copying the most similar worked example, and what giving the commonest of their answers, would have scored."""
    usual = Counter(str(r["answer"]) for r in shown).most_common(1)
    part = lambda choose: sum(right(data, r, choose(r)) for r in fresh) / len(fresh) if shown and fresh else 0.0
    return {"copying": part(lambda r: str(nearest(r["question"], shown))), "commonest": part(lambda r: usual[0][0])}


def right(data, row, answer):
    return answer is not None and float(data.score_answer(answer, row)) >= 0.99


def sheets(family, a):
    """The question to begin with, the worked examples it can ask for, and two sets of questions it is judged by. Every condition gets the same."""
    data, rows = tasks(family, 1 + a.examples + 2 * a.fresh + 12, a.seed)
    fresh, second = rows[1 + a.examples:1 + a.examples + a.fresh], rows[1 + a.examples + a.fresh:1 + a.examples + 2 * a.fresh]
    if len(fresh) < 5:                          # families with few distinct tasks
        cut = max(1, (len(rows) - 1) * 2 // 3)
        rows, fresh, second = rows[:1 + cut], rows[1 + cut:1 + cut + a.fresh], []
    return data, rows[0], rows[1:1 + a.examples], fresh, second


def standing(url, project):
    """What EIC says is running there, what this project started from, and what it has met so far."""
    inside = post(url, {"project": project}, 60, "eic.state")
    return {"running": inside["running"], "started from": inside["started from"], "requests met": sum(inside["requests"].values()), "examples known": inside["examples"]}


UNHEARD = {"examples": 0, "delivered": False, "pushed": False, "fresh": None, "before": None, "alone": None, "after": None, "told": 0, "error": None}


def session(family, a, project=None):
    """One conversation about one kind of request, from the first question to the last."""
    began, project = time.time(), project or a.project
    out = {"family": family, **UNHEARD, "questions": []}
    try:
        data, opening, examples, fresh, second = sheets(family, a)
        # Until it is known how many examples it saw, it is held against copying from all of them. So a session that breaks off has a yardstick as well.
        out.update(yardstick(data, examples, fresh))
        out["start"] = standing(a.url, project)
        pool, ids, began = examples, [], time.time()

        def score(batch, keep=None, patience=0):
            """Ask each question once, and let nothing slip about the answers. patience: end with None if so many go unanswered at the start."""
            answers = []
            for row in batch:
                start = time.time()
                v = post(a.url, {"project": project, "request": row["question"], "wait_seconds": a.quick}, a.quick + 60)
                again = bool(v["question"])
                if again and v["guess"] is not None:            # there is nothing more to show it, so take its best guess
                    v = post(a.url, {"project": project, "regarding": v["id"], "settle": True, "wait_seconds": a.quick}, a.quick + 60)
                fine = right(data, row, v["answer"])
                answers.append([int(fine), v["confidence"] if v["answer"] is not None else None, int(bool(v["verified"])), round(time.time() - start, 2), int(again)])
                if keep is not None and v["answer"] is not None:
                    keep.append((v["id"], fine, str(row["answer"])))
                if len(answers) == patience and all(r[1] is None for r in answers):
                    return None
            return {"right": sum(r[0] for r in answers), "asked": len(batch), "answers": answers}

        view = post(a.url, {"project": project, "request": opening["question"], "wait_seconds": a.quick}, a.quick + 60)
        end = time.time() + a.seconds
        while view["status"] != "delivered" and time.time() < end:
            if view["question"]:
                wanted = max(2, int((view["wanted"] or {}).get("examples") or 6))
                give, pool = pool[:wanted], pool[wanted:]
                out["questions"].append({"gap": view["gap"], "asked for": wanted, "given": len(give), "after": round(time.time() - began, 1), "text": view["question"][:260]})
                if not give:
                    break
                out["examples"] += len(give)
                view = post(a.url, {"project": project, "regarding": view["id"], "examples": [{"request": r["question"], "answer": str(r["answer"])} for r in give],
                                    "wait_seconds": min(60, max(1, end - time.time()))}, 120)
            else:
                view = post(a.url, {"project": project, "regarding": view["id"], "wait_seconds": min(30, max(1, end - time.time()))}, 90)
        if view["status"] != "delivered":       # out of time or examples: take the best it has
            out["pushed"] = True
            view = post(a.url, {"project": project, "regarding": view["id"], "settle": True, "wait_seconds": min(30, max(a.quick, end - time.time()))}, 90)
        out["seconds"] = round(time.time() - began, 1)
        out.update(yardstick(data, examples[:out["examples"]], fresh))
        if view["status"] == "delivered":
            out["delivered"], out["first"] = True, bool(right(data, opening, view["answer"]))
            out["verified"], out["confidence"] = view["verified"], view["confidence"]
            out["method"] = str((view["basis"] or {}).get("method", (view["basis"] or {}).get("skill")))[:400]
            out["steps"] = (view["basis"] or {}).get("steps")
        # The opening request may be the one its method cannot handle. The others are asked all the same, unless it turns out to have nothing for them either.
        out["fresh"] = score(fresh, ids, patience=0 if out["delivered"] else 2)
        if out["fresh"]:
            faulty = a.outcomes and second and out["fresh"]["right"] < len(fresh)
            if faulty:
                # The yardstick is a second set of requests, never spoken about. It is asked three times: after a run-in in which
                # work still under way can end, after EIC was left alone for as long again, and after it was told about the first
                # set and left alone once more. Whatever time and a second look do by themselves shows between the first two.
                time.sleep(a.reflect)
                out["before"] = score(second)
                time.sleep(a.reflect)
                out["alone"] = score(second)
            if a.outcomes:                      # people say what was right as well as what was wrong
                for rid, fine, answer in ids:
                    post(a.url, {"project": project, "regarding": rid, "wait_seconds": 0, "outcome": {"correct": bool(fine), "answer": None if fine else answer}}, 60)
                    out["told"] += 1
            if faulty:
                time.sleep(a.reflect)
                out["after"] = score(second)
    except Exception as error:
        out["error"] = f"{type(error).__name__}: {error}"[:300]
    out["total"] = round(time.time() - began, 1)
    f = out["fresh"] or {"right": 0, "asked": a.fresh}
    line = f"{family:28} {f['right']:>2}/{f['asked']:<2} {'verified   ' if out.get('verified') else 'provisional' if out['delivered'] else '-          '} ex {out['examples']:>2} {out.get('seconds', 0):>6}s"
    line += f"  copy {max(out.get('copying', 0), out.get('commonest', 0)):.2f}"
    line += f"  {out['before']['right']}, alone {out['alone']['right']}, told {out['after']['right']} of {out['after']['asked']}" if out["after"] else ""
    print(line, "|", " ".join((out.get("method") or out["error"] or (out["questions"][-1]["text"] if out["questions"] else ""))[:a.show].split()), flush=True)
    return out


def commit():
    """The last commit that changed this workspace, and whether it has been changed since. The results themselves are no change."""
    ask = lambda *words: subprocess.run(["git", "-C", str(HERE.parent), *words, "--", ".", ":(exclude)evaluation/results"], capture_output=True, text=True).stdout.strip()
    return ask("log", "-1", "--format=%H") + (" with changes" if ask("status", "--porcelain") else "")


def gym():
    try:
        return version("reasoning-gym")
    except PackageNotFoundError:
        return None


def summary(rows, minutes):
    """What a reader wants to know first. The questions with pass marks are answered by analyse.py."""
    asked = [r["fresh"] for r in rows if r["fresh"]]
    answers = [x for f in asked for x in f["answers"] if x[1] is not None]
    said = lambda v: [x for x in answers if x[2] == v]
    mean = lambda values: round(sum(values) / len(rows), 4) if rows else None
    return {"kinds": len(rows), "every fresh request right": sum(f["right"] == f["asked"] for f in asked), "mean share right": mean((r["fresh"]["right"] / r["fresh"]["asked"]) if r["fresh"] else 0 for r in rows),
            "copying the nearest example": mean(r.get("copying", 0) for r in rows), "giving the commonest answer": mean(r.get("commonest", 0) for r in rows),
            "answers called tested": [sum(x[0] for x in said(1)), len(said(1))], "other answers": [sum(x[0] for x in said(0)), len(said(0))],
            "minutes": round(minutes, 1), "errors": [r["family"] for r in rows if r["error"]]}


class Record:
    """The result file. It is complete up to the last session at any moment."""

    def __init__(self, path, settings, start):
        self.path, self.lock, self.began = Path(path) if path else None, Lock(), time.time()
        self.held = {"settings": settings, "start": start, "columns": COLUMNS, "summary": None, "begun": [], "sessions": []}
        if self.path and self.path.exists():
            held = json.loads(self.path.read_text())
            if held["summary"]:
                raise SystemExit(f"{path} is finished. Nothing is run twice.")
            if held["settings"] != settings:
                raise SystemExit(f"{path} was begun with other settings.")
            self.held = {**held, "cut off": held.get("cut off", 0) + 1}
            done = {s["family"] for s in held["sessions"]}
            self.held["sessions"] += [{"family": f, **UNHEARD, "questions": [], "error": "the evaluation was cut off"} for f in held["begun"] if f not in done]
        self.save()

    def begin(self, family):
        with self.lock:
            self.held["begun"].append(family)
            self.save()

    def add(self, row):
        with self.lock:
            self.held["sessions"].append(row)
            self.save()

    def finish(self):
        self.held["summary"] = summary(self.held["sessions"], (time.time() - self.began) / 60)
        self.save()
        return self.held["summary"]

    def save(self):
        if self.path:
            line = lambda v: json.dumps(v, ensure_ascii=False)
            body = ",\n".join(f" {line(k)}: " + (line(v) if k != "sessions" else "[\n" + ",\n".join("  " + line(s) for s in v) + "\n ]") for k, v in self.held.items())
            draft = self.path.with_suffix(".part")
            draft.write_text("{\n" + body + "\n}\n", encoding="utf-8")
            draft.replace(self.path)


def options():
    """What can be asked for. The defaults are the settings of the held-out runs."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--split", default="development", choices=("development", "held_out"))
    p.add_argument("--families", nargs="*")
    p.add_argument("--url", default="http://127.0.0.1:8714")
    p.add_argument("--project", default="evaluation")
    p.add_argument("--apart", action="store_true", help="a new project for every kind, so that nothing learned on one can help with another")
    p.add_argument("--examples", type=int, default=24)
    p.add_argument("--fresh", type=int, default=20)
    p.add_argument("--seconds", type=float, default=60, help="how long a session waits for a first answer")
    p.add_argument("--quick", type=float, default=8, help="how long to wait for each later answer")
    p.add_argument("--reflect", type=float, default=30, help="how long to leave it alone before the second set of questions is asked again")
    p.add_argument("--together", type=int, default=2, help="sessions in progress at once")
    p.add_argument("--seed", type=int, default=2024)
    p.add_argument("--outcomes", action="store_true", help="after the clean test, report every outcome, and see whether that helps where there were mistakes")
    p.add_argument("--show", type=int, default=120)
    p.add_argument("--commit", help="the code the server runs. Read from git when it is not given")
    p.add_argument("--out")
    return p


def main():
    a = options().parse_args()
    a.commit = a.commit or commit()
    split = json.loads((HERE / "split.json").read_text())
    families = a.families or split[a.split]
    random.Random(a.seed).shuffle(families)
    place = {f: f"{a.project}-{i}" if a.apart else a.project for i, f in enumerate(families, 1)}       # numbered, because a name would tell EIC what is coming
    start = {**standing(a.url, place[families[-1]]), "at": time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime())}      # a project EIC refuses is this program's fault: stop before anything has begun
    record = Record(a.out, {**{k: v for k, v in vars(a).items() if k not in ("out", "show")}, "reasoning-gym": gym()}, start)
    for s in record.held["sessions"]:
        if "copying" not in s:                      # it was cut off, and is held against the same yardstick as the others
            data, _, examples, fresh, _ = sheets(s["family"], a)
            s.update(yardstick(data, examples, fresh))

    def go(family):
        record.begin(family)
        record.add(session(family, a, place[family]))
    left = [f for f in families if f not in record.held["begun"]]
    with ThreadPoolExecutor(a.together) as pool:
        list(pool.map(go, left))
    print(json.dumps(record.finish(), indent=1))


if __name__ == "__main__":
    main()
