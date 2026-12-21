"""Checkpointed batches. Each finished item is appended and synced before the next is
reported, so a killed process loses at most the items still running. Resume skips
finished items, discards a torn last line and refuses if the runtime changed."""
import json
import os
import secrets
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .checker import check_answer
from .home import OperatorError, read_json, root, write_json
from .runtime import run_job, verify

SUITES = Path(__file__).resolve().parent / "suites"


def load_suite(name):
    path = SUITES / f"{name}.json"
    if not path.exists():
        raise OperatorError(f"Unknown suite {name}. Bundled: " + ", ".join(p.stem for p in SUITES.glob("*.json")))
    return read_json(path)


def create(rid, suites, st, purpose):
    verify(rid, st)
    bid = time.strftime("%Y%m%d-%H%M%S-") + secrets.token_hex(3)
    folder = root() / "batches" / bid
    folder.mkdir(parents=True)
    write_json(folder / "plan.json", dict(id=bid, runtime=rid, digest=st["runtimes"][rid]["digest"],
                                          suites=list(suites), purpose=purpose))
    return bid


def done_items(folder):
    path = folder / "results.jsonl"
    if not path.exists():
        return {}
    raw = path.read_bytes()
    good, out = 0, {}
    for line in raw.split(b"\n"):
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            break  # torn final line from an interruption
        out[row["id"]] = row
        good += len(line) + 1
    if good < len(raw):
        with open(path, "r+b") as f:
            f.truncate(good)
    return out


def classify(item, result):
    if result.get("status") != "answered":
        return "declined", result.get("reason", "")
    ans = result["answer"]
    ok, why = check_answer(item["project"], item.get("change"), ans)
    if not ok:
        return "wrong", "independent check failed: " + why
    for k, v in item["expect"].items():
        if ans.get(k) != v:
            return "wrong", f"{k} {ans.get(k)} != reference {v}"
    return "matched", why


def run(bid, st, workers=None, stop_after=None, timeout=300):
    folder = root() / "batches" / bid
    if not (folder / "plan.json").exists():
        raise OperatorError(f"Unknown batch {bid}.")
    plan = read_json(folder / "plan.json")
    verify(plan["runtime"], st)
    if st["runtimes"][plan["runtime"]]["digest"] != plan["digest"]:
        raise OperatorError("Runtime changed since this batch started. Start a new batch.")
    items = [it for s in plan["suites"] for it in load_suite(s)["items"]]
    seen = done_items(folder)
    todo = [it for it in items if it["id"] not in seen]
    lock = threading.Lock()
    finished = 0
    with open(folder / "results.jsonl", "a", encoding="utf-8") as out, \
            ThreadPoolExecutor(workers or max(1, (os.cpu_count() or 2) - 1)) as pool:
        futures = {pool.submit(run_job, plan["runtime"], it["project"], it.get("change"), timeout): it
                   for it in todo}
        for fut in as_completed(futures):
            it = futures[fut]
            res = fut.result()
            verdict, why = classify(it, res)
            row = dict(id=it["id"], verdict=verdict, why=why, answer=res.get("answer"))
            with lock:
                out.write(json.dumps(row, default=int) + "\n")
                out.flush()
                os.fsync(out.fileno())
                finished += 1
            print(f"  {it['id']}: {verdict}", flush=True)
            if stop_after and finished >= stop_after:
                print("Stopping early on request (simulated interruption).", flush=True)
                os._exit(75)
    return summary(bid)


def summary(bid):
    folder = root() / "batches" / bid
    plan = read_json(folder / "plan.json")
    rows = done_items(folder)
    total = sum(len(load_suite(s)["items"]) for s in plan["suites"])
    counts = {v: sum(r["verdict"] == v for r in rows.values()) for v in ("matched", "declined", "wrong")}
    return dict(id=bid, runtime=plan["runtime"], purpose=plan["purpose"], total=total, finished=len(rows),
                complete=len(rows) == total, **counts,
                matched_ids=sorted(k for k, r in rows.items() if r["verdict"] == "matched"),
                wrong_ids=sorted(k for k, r in rows.items() if r["verdict"] == "wrong"))
