"""Real research tasks through the ordinary door: a goal, the data, and nothing about how it is done.

The tasks come from ASI-Bench (https://arxiv.org/abs/2608.17271), from its public practice set with the seed 31415, which
includes reference results. EIC gets the text of the level that names only the goal, and the files in data/. It never gets the
references: they stay in this program, which reads them after EIC has handed over its work.

What this program computes is its own comparison with those references and not the official score of ASI-Bench, which comes from
a program of its authors. The rule was fixed before the first task of the final sample was given to EIC.

    python research.py ask --tasks <folder of tasks> --only <task> [<task> …] --out runs/first --url http://127.0.0.1:8714 --patience 5400
    python research.py alone --tasks … --only … --out runs/alone --model http://127.0.0.1:8820/v1     the language model without EIC
    python research.py compare --tasks … --out runs/first
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from base64 import b64decode, b64encode
from pathlib import Path

LEVEL = "prompt_b3.md"          # only the goal and the data


def call(url, body=None, seconds=60, patience=0):
    """One exchange with EIC. patience: seconds for which it is asked again if nobody answers, as a page does while EIC is started again."""
    order = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    until = time.time() + patience
    while True:
        try:
            with urllib.request.urlopen(order, timeout=seconds) as reply:
                return reply.read()
        except (urllib.error.URLError, ConnectionError, TimeoutError) as error:
            if isinstance(error, urllib.error.HTTPError) and error.code < 500 or time.time() > until:
                raise
            time.sleep(3)


def spoken(url, body, seconds):
    """What a language model says, word by word as it comes, so that a slow machine loses nothing. When the time is up, what is there counts."""
    until, said = time.time() + seconds, []
    order = urllib.request.Request(url, data=json.dumps({**body, "stream": True}).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(order, timeout=600) as reply:           # reading a long request takes a while before the first word
            for line in reply:
                if line.startswith(b"data: {"):
                    said.append((json.loads(line[6:])["choices"] or [{}])[0].get("delta", {}).get("content") or "")
                if time.time() > until:
                    break
    except TimeoutError:
        pass
    return "".join(said)


def task(folder, name):
    """(text, files) of one task, as a person would hand it over."""
    home = next(iter(sorted(Path(folder).glob(f"{name}*"))))
    data = home / "data"
    return (home / LEVEL).read_text(encoding="utf-8"), [{"name": p.relative_to(data).as_posix(), "base64": b64encode(p.read_bytes()).decode()} for p in sorted(data.rglob("*")) if p.is_file()] if data.is_dir() else []


def kept(out, name, view, files, seconds):
    """Lay down what came back: the files, the account of them and every step."""
    home = Path(out) / name
    for path, body in files:
        (home / "files" / path).parent.mkdir(parents=True, exist_ok=True)
        (home / "files" / path).write_bytes(body)
    home.mkdir(parents=True, exist_ok=True)
    (home / "view.json").write_text(json.dumps({**view, "seconds": round(seconds, 1)}, ensure_ascii=False, indent=1), encoding="utf-8")


def ask(args):
    """Give EIC the tasks one after another through eic.request, and wait as a person would."""
    for name in args.only:
        text, files = task(args.tasks, name)
        began, door = time.time(), f"{args.url}/api/skills/eic.request"
        view = json.loads(call(door, {"project": args.project, **({"regarding": args.regarding} if args.regarding else {"request": text, "files": files, "within_seconds": args.patience}), "wait_seconds": 5}, patience=60))["result"]["data"]
        told = 0
        while view["status"] == "open" and time.time() - began < args.patience + 60:
            view = json.loads(call(door, {"project": args.project, "regarding": view["id"], "wait_seconds": 20}, 90, 120))["result"]["data"]
            for step in view["steps"][told:]:
                print(f"{time.time() - began:7.0f}s  {step['how']:14} {step['status']:8} {' '.join(str(step.get('error') or step.get('result') or step.get('what') or '').split())[:230]}", flush=True)
            told = len(view["steps"])
        files = [(f["name"], call(f"{args.url}/api/work/{args.project}/{view['id']}/{f['name']}")) for f in view["files"]]
        kept(args.out, name, view, files, time.time() - began)
        print(f"{name}: {view['status']} after {time.time() - began:.0f}s, sure {view['confidence']}, {len(files)} files\n{view['answer']}\n", flush=True)


def alone(args):
    """The language model without EIC: the same text, the beginning of every file, one reply, and its program is run once in the same sealed room."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from bridge.eic import program as P
    for name in args.only:
        text, files = task(args.tasks, name)
        began, shown = time.time(), []
        for f in files[:12]:
            body = b64decode(f["base64"])
            shown.append(f"data/{f['name']} ({len(body)} bytes)" + ("" if b"\0" in body[:2000] else ":\n" + body[:900].decode("utf-8", "replace")))
        order = f"{text}\n\nThe files in data/:\n\n" + "\n\n".join(shown) + (f"\n\n… and {len(files) - 12} more" if len(files) > 12 else "") + "\n\nReply with the complete analysis.py in one ```python block. It is run once, alone, for at most 150 seconds."
        body = {"messages": [{"role": "user", "content": order}], "max_tokens": 10000 if args.think else 6000, "temperature": 0.2, "chat_template_kwargs": {"enable_thinking": bool(args.think)}, **({"reasoning_budget_tokens": args.think} if args.think else {})}
        said = spoken(f"{args.model}/chat/completions", body, args.patience)
        source = max(re.findall(r"```(?:python|py)?[^\n]*\n(.*?)(?:```|\Z)", said, re.S), key=len, default=said)
        room = Path(args.out).resolve() / name / "room"
        for f in files:
            (room / "data" / f["name"]).parent.mkdir(parents=True, exist_ok=True)
            (room / "data" / f["name"]).write_bytes(b64decode(f["base64"]))
        out = P.run(source, folder=room, seconds=150, memory=3_000_000_000, name="analysis.py")
        work = room / "work"
        kept(args.out, name, {"answer": said, "confidence": None, "ran": out["ok"], "error": out.get("error"), "printed": out["out"]}, [(p.relative_to(work).as_posix(), p.read_bytes()) for p in work.rglob("*") if p.is_file() and p.relative_to(work).parts[0] != "data"], time.time() - began)
        print(f"{name}: {'ran' if out['ok'] else 'did not run: ' + str(out.get('error'))} after {time.time() - began:.0f}s", flush=True)


# ---------------------------------------------------------------- comparing with the references

MARKS = r"(?:^|_)(?:ref|refs|reference|true|truth|gt|ground_truth|expected|solution)(?=_|$)"


def plain(name):
    return re.sub(r"_+", "_", re.sub(MARKS, "_", Path(name).stem.lower())).strip("_")


def alike(a, b):
    """Is a list of results the same as the reference: numbers that explain at least nine tenths of its spread or lie within a tenth of it, or nine tenths of the labels."""
    import numpy as np
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape:
        return None
    try:
        a, b = a.astype(float), b.astype(float)
    except (TypeError, ValueError):
        return bool(np.mean(a.astype(str) == b.astype(str)) >= 0.9)
    good = np.isfinite(b)
    if not good.any() or not np.isfinite(a[good]).all():
        return False if good.any() else None
    a, b = a[good], b[good]
    if set(np.unique(b)) <= {-1.0, 0.0, 1.0} and b.size > 3:
        return bool(np.mean(a == b) >= 0.9)
    spread, size = float(((b - b.mean()) ** 2).sum()), float(np.median(np.abs(b)))
    return bool(spread > 0 and 1 - float(((a - b) ** 2).sum()) / spread >= 0.9 or float(np.median(np.abs(a - b))) <= 0.1 * size or np.allclose(a, b, atol=1e-9))


def columns(path):
    """{name of a result: its values} of a file, or {} if it holds none that can be compared."""
    import numpy as np
    import pandas as pd
    path = Path(path)
    if path.suffix == ".csv":
        t = pd.read_csv(path)
        return {str(c): t[c].to_numpy() for c in t}
    if path.suffix == ".npy":
        return {"": np.load(path, allow_pickle=False)}
    if path.suffix == ".npz":
        with np.load(path, allow_pickle=False) as z:
            return {k: z[k] for k in z.files}
    if path.suffix == ".json":
        out, walk = {}, [("", json.loads(path.read_text(encoding="utf-8")))]
        while walk:
            at, v = walk.pop()
            if isinstance(v, dict):
                walk += [(f"{at}.{k}".strip("."), x) for k, x in v.items()]
            elif isinstance(v, list) and v and not isinstance(v[0], (dict, list)):
                out[at] = np.asarray(v)
            elif isinstance(v, list):
                walk += [(f"{at}.{i}".strip("."), x) for i, x in enumerate(v)]
            elif v is not None:
                out[at] = np.asarray([v])
        return out
    return {}


def compare(args):
    """For every reference file with a result that the request asks for: the share of its results that are the same. What was asked for and not handed over is wrong."""
    for home in sorted(p for p in Path(args.out).iterdir() if (p / "view.json").is_file()):
        view, given = json.loads((home / "view.json").read_text(encoding="utf-8")), next(iter(sorted(Path(args.tasks).glob(f"{home.name}*"))))
        text, reference = (given / LEVEL).read_text(encoding="utf-8"), given / "reference"
        asked = {(plain(n), Path(n).suffix) for n in re.findall(r"[\w./-]+\.(?:csv|npy|npz|json)\b", text)}
        made = [p for p in (home / "files").rglob("*") if p.is_file()] if (home / "files").is_dir() else []
        rows = []
        for ref in sorted(p for p in reference.rglob("*") if p.is_file() and p.suffix in (".csv", ".npy", ".npz", ".json")):
            mine = next((p for p in made if plain(p.name) == plain(ref.name) and p.suffix == ref.suffix), None)
            if mine is None:
                rows += [{"file": ref.name, "same": 0, "of": 1, "why": "asked for and not handed over"}] if (plain(ref.name), ref.suffix) in asked else []
                continue
            try:
                a, b = columns(mine), columns(ref)
            except Exception as error:
                rows.append({"file": ref.name, "same": 0, "of": 1, "why": str(error)[:120]})
                continue
            shared = {k: k in a and alike(a[k], b[k]) for k in b if k in a or k and re.search(rf"(?<!\w){re.escape(k.split('.')[-1])}(?!\w)", text)}
            rows.append({"file": ref.name, "same": sum(bool(v) for v in shared.values()), "of": len(shared), "not the same": [k for k, v in shared.items() if not v][:12], "not handed over": [k for k in b if k not in a][:12]})
        score = sum(r["same"] / r["of"] for r in rows if r["of"]) / max(1, sum(bool(r["of"]) for r in rows))
        print(json.dumps({"task": home.name, "seconds": view["seconds"], "sure": view.get("confidence"), "files": len(made), "agrees": round(score, 3) if rows else None, "with": rows}, ensure_ascii=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("do", choices=["ask", "alone", "compare"])
    p.add_argument("--tasks", required=True)
    p.add_argument("--only", nargs="*", default=[])
    p.add_argument("--out", required=True)
    p.add_argument("--url", default="http://127.0.0.1:8714")
    p.add_argument("--project", default="research")
    p.add_argument("--regarding", default="", help="a request that was handed over before, to go on waiting for")
    p.add_argument("--model", default="http://127.0.0.1:8820/v1")
    p.add_argument("--think", type=int, default=0, help="word parts that the model alone may think for first")
    p.add_argument("--patience", type=float, default=5400)
    args = p.parse_args()
    sys.exit({"ask": ask, "alone": alone, "compare": compare}[args.do](args))
