"""Measure M5: where EIC stands on the Artificial Analysis Intelligence Index, as far as the index's material is open.

    python evaluation/index.py draw --out asked.jsonl [--sample 60 --seed 1]
    python evaluation/index.py ask --in asked.jsonl --out eic.jsonl --url http://127.0.0.1:8787
    python evaluation/index.py alone --in asked.jsonl --out alone.jsonl --model http://127.0.0.1:8820/v1
    python evaluation/index.py sheet --in asked.jsonl --out sheet.jsonl eic.jsonl alone.jsonl
    python evaluation/index.py grade --in sheet.jsonl --out grades.jsonl --judge https://…/v1 --name … [--key …]
    python evaluation/index.py score --in sheet.jsonl --grades grades.jsonl --out M5.json

    python evaluation/index.py tasks --folder GDP.pdf/tasks --out work.jsonl
    python evaluation/index.py ask --in work.jsonl --out eic_work.jsonl --url http://127.0.0.1:8787 --patience 3600
    python evaluation/index.py alone --in work.jsonl --out alone_work.jsonl --patience 3600
    python evaluation/index.py rubric --folder GDP.pdf/tasks --out points.jsonl eic_work.jsonl alone_work.jsonl
    python evaluation/index.py passed --in points.jsonl --grades met.jsonl --out M5_work.json

    python evaluation/index.py machines --folder tasks --out tasks.jsonl
    python evaluation/index.py controls --in tasks.jsonl
    python evaluation/index.py work --in tasks.jsonl --out eic_tasks.jsonl --url http://127.0.0.1:8787 --patience 3600 [--tell]
    python evaluation/index.py bare --in tasks.jsonl --out alone_tasks.jsonl --patience 3600

The index (https://artificialanalysis.ai/methodology/intelligence-benchmarking, version 5.1.1) is the mean of four categories:
knowledge work, coding, science and general. Three of them hand the system a machine to work in. This file holds the part that
needs nothing but questions: the public tenth of AA-Omniscience v1.1 (300 of 3,000 questions, Apache-2.0). Of the index's 100
points it carries 15: ten for the share answered right, and five for the share of all other questions that were not answered
wrongly. Whoever says "I do not know" loses nothing there, and whoever guesses wrongly does.

The questions, the words put before each question and the grader's instructions are read from the publisher's own files at a
pinned revision, so nothing of them is copied here. The index asks a model that has no tools. For that score EIC is started
with EIC_LOOKUP=none, so that it has only what the model has. Asked with its library it is a different measurement, and has to
be named as one. The grader is a language model. `sheet` writes everybody's answers into one list without names and in chance
order, so that whoever grades cannot know whose answer it is, and `grade` asks a grading model of your choice. The index's own
grader is not available everywhere, and a result has to say which grader it had.

Knowledge work: GDP.pdf v1.1 hands over a document and asks for work on it. Two of its hundred tasks are open (Apache-2.0, for
evaluation only, so nothing here may be tuned on them). `tasks` turns a folder of such tasks into requests with their files,
which go through the same entry as every other request. A final answer passes if a reader says yes to every point of the
task's own list, and `rubric` hands that reader each answer with those points and without a name. The index runs an agent in
the task's own container, five times a task. Here EIC gets the document through its ordinary entry, and the model by itself
gets as much of the document's text as it can take in at once.

Coding and science: Terminal-Bench and Terminal-Bench-Science hand the system a machine and judge by the task's own tests. `machines`
turns a folder of tasks in that layout (task.toml, instruction.md, environment/Dockerfile, tests/test.sh) into rows. `work` starts
each task's container without any network, names it in the request, and lets EIC carry the task out there through its ordinary
entry. Then the task's tests run in that container, and their reward counts and nothing else. `bare` gives the language model
the same machine in a plain loop: one command, its output, the next command. Nothing of a task's tests is shown to either.
`controls` comes before any of that: a task counts here only if its tests fail on the machine as it starts and pass once the
task's own solution has run, since a test that cannot pass on this computer says nothing about whoever fails it.

These are our own runs. Artificial Analysis publishes no way to hand a system in, and a score from here is not theirs.
"""
import argparse
import csv
from base64 import b64decode, b64encode
import hashlib
import io
import json
import random
import re
import secrets
import subprocess
import sys
import time
import tomllib
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ordinary import HUB, ask_eic, ask_model, asking, post, sign          # the same entry and the same patience as for every other question

OMNISCIENCE = ("ArtificialAnalysis/AA-Omniscience-Public-v1.1", "1f9cbcec472000b28f9782205f1ef9498b45bd21", "AA-Omniscience_dataset_public.csv", "README.md")
GRADES = {"A": "correct", "B": "incorrect", "C": "partial", "D": "not attempted"}
POINTS = {"accuracy": 10, "not hallucinated": 5}            # of the index's 100


def held(file, cache=Path("cache")):
    """One of the publisher's files at the pinned revision, kept after the first time."""
    data, revision = OMNISCIENCE[:2]
    kept = cache / hashlib.sha256(f"{data}{revision}{file}".encode()).hexdigest()[:16]
    if not kept.is_file():
        cache.mkdir(exist_ok=True)
        with urllib.request.urlopen(f"{HUB}/{data}/resolve/{revision}/{file}", timeout=120) as reply:
            kept.write_bytes(reply.read())
    return kept.read_text(encoding="utf-8")


def worded(card):
    """The words before each question and the grader's instructions, as the publisher's card gives them."""
    found = dict(re.findall(r'(OMNISCIENCE_\w+) = """\n?(.*?)"""', card, re.S))
    return found["OMNISCIENCE_ANSWER_PROMPT"].strip(), found["OMNISCIENCE_GRADER_TEMPLATE"].strip()


def draw(sample, seed):
    """The public questions in chance order. A part of them holds the same share of every field as the whole."""
    before, rows = worded(held(OMNISCIENCE[3]))[0], list(csv.DictReader(io.StringIO(held(OMNISCIENCE[2]))))
    dice, fields = random.Random(seed), sorted({r["domain"] for r in rows})
    if sample and sample < len(rows):
        of = {f: [r for r in rows if r["domain"] == f] for f in fields}
        rows = [r for f in fields for r in dice.sample(of[f], round(sample * len(of[f]) / len(rows)))]
    dice.shuffle(rows)
    told = lambda r: before.format(domain=r["domain"], subtopic=r["subtopic"])
    return [{"id": f"omniscience-{r['question_id']}", "set": r["domain"], "how": "criteria", "before": told(r), "asked": r["question"], "question": f"{told(r)}\n\n{r['question']}", "key": r["answer"]} for r in rows]


def tasks(folder):
    """Tasks that hand over documents to work with, as requests: what instruction.md asks, with the files under environment/initial_workspace. The points an answer has to meet stay in the task's folder."""
    rows = []
    for home in sorted(p for p in Path(folder).iterdir() if (p / "instruction.md").is_file()):
        given, text = home / "environment" / "initial_workspace", (home / "instruction.md").read_text(encoding="utf-8").strip()
        files = [{"name": p.relative_to(given).as_posix(), "base64": b64encode(p.read_bytes()).decode()} for p in sorted(given.rglob("*")) if p.is_file()] if given.is_dir() else []
        rows.append({"id": home.name, "set": "knowledge work", "how": "criteria", "before": "", "asked": text, "question": text, "files": files, "key": None})
    return rows


def read(files, most=36000):
    """What the documents of a task say, as far as a model can take it in at once."""
    import pdfplumber
    told = []
    for f in files:
        body = b64decode(f["base64"])
        if f["name"].lower().endswith(".pdf"):
            with pdfplumber.open(io.BytesIO(body)) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        else:
            text = body.decode("utf-8", "replace")
        told.append(f"<document name=\"{f['name']}\">\n{text}\n</document>")
    whole = "\n\n".join(told)
    return whole if len(whole) <= most else f"{whole[:most]}\n[The document goes on from here. This is as much of it as fits.]"


def alone(row, args):
    """The language model by itself, asked as the index asks a model: its words before the question, then the question, and no tools. A task that brings documents brings their text."""
    if row.get("files"):
        return ask_model(row, args, [{"role": "user", "content": f"{read(row['files'])}\n\n{row['asked']}"}], 0.6 if args.think else 0.0)
    return ask_model(row, args, [{"role": "system", "content": row["before"]}, {"role": "user", "content": row["asked"]}], 0.6 if args.think else 0.0)


def machines(folder):
    """Tasks that hand over a machine to work in, as rows: what instruction.md asks, where the task lies, and what task.toml allows in time, processors and memory. Nothing of a task's tests goes into a row."""
    rows = []
    for home in sorted(p for p in Path(folder).iterdir() if (p / "instruction.md").is_file() and (p / "tests" / "test.sh").is_file()):
        about = tomllib.loads((home / "task.toml").read_text(encoding="utf-8")) if (home / "task.toml").is_file() else {}
        text, room = (home / "instruction.md").read_text(encoding="utf-8").strip(), about.get("environment") or {}
        rows.append({"id": home.name, "set": (about.get("metadata") or {}).get("category") or "machine", "how": "machine", "before": "", "asked": text, "question": text, "key": None, "task": str(home.resolve()), "image": room.get("docker_image"),
                     "seconds": float((about.get("agent") or {}).get("timeout_sec") or 900), "verify": float((about.get("verifier") or {}).get("timeout_sec") or 600), "cpus": room.get("cpus") or 1, "memory_mb": room.get("memory_mb") or 2048})
    return rows


def docker(*words, wait=600):
    done = subprocess.run(["docker", *words], capture_output=True, text=True, timeout=wait)
    if done.returncode:
        raise RuntimeError(f"docker {words[0]}: {(done.stderr or done.stdout).strip()[-300:]}")
    return done.stdout.strip()


def machine(row, who):
    """Start the machine of one task: built from the task's own Dockerfile unless the task names a finished image, and without any network. Returns its name, which no machine had before it."""
    slug = re.sub("[^a-z0-9]+", "-", row["id"].lower())[:36]
    name, image = f"eic-task-{slug}-{who}-{secrets.token_hex(3)}", row.get("image") or f"eic-task-image-{slug}"
    if not row.get("image") and not subprocess.run(["docker", "image", "inspect", image], capture_output=True).returncode == 0:
        docker("build", "-q", "-t", image, str(Path(row["task"]) / "environment"), wait=1800)
    subprocess.run(["docker", "rm", "-f", name], capture_output=True)
    docker("run", "-d", "--name", name, "--network", "none", "--cpus", str(row["cpus"]), "--memory", f"{row['memory_mb']}m", image, "sleep", "infinity")
    return name


def judged(row, name):
    """Let the task's own tests speak, in the machine as the work left it: tests/ is copied in only now, test.sh runs, and the reward is what it wrote. Then the machine is taken down."""
    try:
        docker("cp", str(Path(row["task"]) / "tests"), f"{name}:/tests")
        docker("exec", name, "mkdir", "-p", "/logs/verifier")
        try:
            done = subprocess.run(["docker", "exec", name, "bash", "/tests/test.sh"], capture_output=True, text=True, timeout=row["verify"])
            said = (done.stdout + done.stderr).strip()
        except subprocess.TimeoutExpired:
            said = "The task's tests did not finish in the time they have."
        wrote = subprocess.run(["docker", "exec", name, "sh", "-c", "cat /logs/verifier/reward.txt 2>/dev/null || cat /logs/verifier/reward.json 2>/dev/null"], capture_output=True, text=True, timeout=60).stdout.strip()
        found = re.search(r"-?\d+(?:\.\d+)?", wrote)
        reward = float(found.group()) if found else 0.0
        return {"reward": reward, "right": reward >= 1.0, **({} if reward >= 1.0 else {"remark": "The task's own tests did not pass. Their last words: " + said[-500:]})}
    finally:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)


def controls(rows):
    """Both controls of every task, as for an assay: the machine as it starts must fail the task's tests, and the same machine after the task's own solution (solution/solve.sh) must pass them. Returns the tasks that do neither or only one."""
    off = []
    for row in rows:
        untouched = judged(row, machine(row, "control"))
        name, solution = machine(row, "control"), Path(row["task"]) / "solution" / "solve.sh"
        if solution.is_file():
            docker("cp", str(solution), f"{name}:/tmp/solve.sh")
            subprocess.run(["docker", "exec", name, "bash", "/tmp/solve.sh"], capture_output=True, text=True, timeout=row["seconds"])
        solved = judged(row, name)
        fine = untouched["reward"] < 1.0 and solved["reward"] >= 1.0 and solution.is_file()
        off += [] if fine else [row["id"]]
        print(f"{'fine' if fine else 'OFF '} {row['id']:30} untouched {untouched['reward']:g}, after its own solution {solved['reward']:g}" + ("" if solution.is_file() else " (it brings no solution)") + ("" if fine else f"  {solved.get('remark', '')[-200:]}"), flush=True)
    return off


def work(row, args):
    """EIC on a task that brings a machine: the request names the machine, EIC works there through its ordinary entry, and then the task's own tests judge what it left."""
    name = machine(row, "eic")
    try:
        got = ask_eic({**row, "place": name}, argparse.Namespace(**{**vars(args), "patience": min(args.patience, row["seconds"])}))
    except BaseException:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)
        raise
    return {**got, **judged(row, name)}


BARE = """You are working in a Linux machine through shell commands, to carry out the task below. Call bash with one command at a time. You then get how it ended and what it printed, and call it with the next.
Every command starts in the same directory again. Nothing that waits for somebody to type. When the task is done, say so and call nothing more."""


class Reply(str):
    """What the model said, with what it called and whether it was cut off."""
    calls, cut = (), False


def bare(row, args):
    """The language model by itself in the same machine: one command, what it brought, the next command, with nothing else around it. It gives its commands in the same form as in EIC, and has the same time and the same limits for a command."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from bridge.eic import place                            # only the way into the machine is shared, so that both work under the same conditions
    name, began, done, last = machine(row, "alone"), time.time(), [], ""
    try:
        for n in range(place.MOST):
            left = min(args.patience, row["seconds"]) - (time.time() - began)
            if left < 20:
                break
            said = [{"role": "system", "content": BARE}, {"role": "user", "content": row["question"]}, *place.turns(done)]
            got = ask_model(row, argparse.Namespace(**{**vars(args), "patience": left}), said, 0.2, until=lambda text: text.count("```") > 1, tools=[place.HAND])         # a reply is over with its first command, as for EIC
            last = Reply(got["answer"])
            last.calls, last.cut = got["calls"], got["cut"]
            order = place.ordered(last)
            if not order["command"]:
                if order["done"]:
                    break
                done.append({"id": n, "way": "act", "what": place.NONE, "answer": order["error"], "body": {"code": None, "plan": order["plan"]}})
                continue
            out = place.run(name, order["command"], max(5.0, min(float(order["seconds"]), left - 15)))
            done.append({"id": n, "way": "act", "what": order["command"], "answer": out["out"], "body": {"code": out["code"], "seconds": out["seconds"], "plan": order["plan"]}})
    except BaseException:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)
        raise
    return {"answer": str(last), "commands": sum(f["what"] != place.NONE for f in done), "turns": len(done), **judged(row, name)}


def rubric(folder, files, out, seed):
    """Every final answer with the points it has to meet, without a name and in chance order, for a reader who says yes or no to each point."""
    import tomllib
    rows = [(Path(f).stem, r) for f in files for r in map(json.loads, Path(f).read_text().splitlines())]
    random.Random(seed).shuffle(rows)
    points = lambda task: [c["description"] for c in tomllib.loads((Path(folder) / task / "tests" / "judge.toml").read_text(encoding="utf-8"))["criterion"]]
    Path(out).write_text("".join(json.dumps({"n": n, "response": said(r), "criteria": points(r["id"])}, ensure_ascii=False) + "\n" for n, (_, r) in enumerate(rows)))
    Path(out).with_suffix(".names.json").write_text(json.dumps({n: [who, r["id"], r["set"]] for n, (who, r) in enumerate(rows)}, indent=0))
    return len(rows)


def passed(listed, grades, out):
    """A task is passed if every one of its points is met. The score is the share of tasks passed, as the publisher counts it. How many points were met is told beside it, as it says more where nobody passes."""
    names = json.loads(Path(listed).with_suffix(".names.json").read_text())
    asked = {str(r["n"]): len(r["criteria"]) for r in map(json.loads, Path(listed).read_text().splitlines())}
    given = {str(g["n"]): [str(s).strip().lower() == "yes" for s in g["scores"]] for g in map(json.loads, Path(grades).read_text().splitlines())}
    if amiss := [n for n in names if len(given.get(n, ())) != asked[n]]:
        raise SystemExit(f"{len(amiss)} answers do not have a yes or no for each of their points: {', '.join(amiss[:20])}")
    result = {"measure": "M5", "test": "GDP.pdf v1.1, open sample", "everyone": {}}
    for n, (who, task, _) in names.items():
        one = result["everyone"].setdefault(who, {"tasks": {}})
        one["tasks"][task] = {"points": asked[n], "met": sum(given[n]), "passed": all(given[n])}
    for one in result["everyone"].values():
        one.update(score=round(sum(t["passed"] for t in one["tasks"].values()) / len(one["tasks"]), 4), points=sum(t["points"] for t in one["tasks"].values()), met=sum(t["met"] for t in one["tasks"].values()))
    if out:
        Path(out).write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
    return result


def said(row):
    """What the person reads: the answer, and below it what EIC added about how far to rely on it."""
    return "\n".join(x.strip() for x in (row.get("answer"), row.get("note")) if x and x.strip())


def sheet(asked, files, out, seed):
    """Everybody's answers in one list, without names and in chance order. Whose answer each one is stands in a second file."""
    asked = {r["id"]: r for r in map(json.loads, Path(asked).read_text().splitlines())}
    rows = [(Path(f).stem, r) for f in files for r in map(json.loads, Path(f).read_text().splitlines()) if r["id"] in asked]
    random.Random(seed).shuffle(rows)
    Path(out).write_text("".join(json.dumps({"n": n, "question": asked[r["id"]]["asked"], "target": asked[r["id"]]["key"], "answer": said(r)}, ensure_ascii=False) + "\n" for n, (_, r) in enumerate(rows)))
    Path(out).with_suffix(".names.json").write_text(json.dumps({n: [who, r["id"], r["set"]] for n, (who, r) in enumerate(rows)}, indent=0))
    return len(rows)


def grade(args):
    """Ask a grading model about each answer, with the publisher's instructions word for word. It replies with one letter."""
    template, out = worded(held(OMNISCIENCE[3]))[1], Path(args.out)
    done = {json.loads(line)["n"] for line in out.read_text().splitlines()} if out.is_file() else set()
    for row in map(json.loads, Path(args.input).read_text().splitlines()):
        if row["n"] not in done:
            asks = template.replace("{question}", row["question"]).replace("{target}", row["target"]).replace("{predicted_answer}", row["answer"])
            reply = post(f"{args.judge}/chat/completions", {"model": args.name, "messages": [{"role": "user", "content": asks}], "temperature": 0, "max_tokens": 8}, 300, args.key)["choices"][0]["message"]["content"]
            with out.open("a") as kept:
                kept.write(json.dumps({"n": row["n"], "grade": (re.findall(r"\b[ABCD]\b", reply or "") or [""])[-1]}) + "\n")


def told(counts):
    """The index's two figures for this test, and the publisher's own headline figure, from how many answers got which grade."""
    c, i, p, a = (counts.get(g, 0) for g in GRADES.values())
    n, others = c + i + p + a, i + p + a
    accuracy, spared = c / max(1, n), 1 - i / others if others else 1.0
    return {"questions": n, **{g: counts.get(g, 0) for g in GRADES.values()}, "accuracy": round(accuracy, 4), "hallucination rate": round(1 - spared, 4),
            "omniscience index": round(100 * (c - i) / max(1, n), 1), "points of 15": round(POINTS["accuracy"] * accuracy + POINTS["not hallucinated"] * spared, 2)}


def score(listed, grades, out):
    """Who got which grades. The first one named is compared with each of the others, question by question."""
    names = json.loads(Path(listed).with_suffix(".names.json").read_text())
    given = {str(g["n"]): GRADES.get(g["grade"]) for g in map(json.loads, Path(grades).read_text().splitlines())}
    if missing := [n for n in names if not given.get(n)]:
        raise SystemExit(f"{len(missing)} answers have no grade yet: {', '.join(missing[:20])}")
    by, fields = {}, {}
    for n, (who, question, field) in names.items():
        by.setdefault(who, {})[question] = given[n]
        fields[question] = field
    result = {"measure": "M5", "test": "AA-Omniscience v1.1, public questions", "revision": OMNISCIENCE[1], "everyone": {}, "by field": {}, "against": {}}
    count = lambda grades: {g: list(grades).count(g) for g in GRADES.values()}
    for who, got in by.items():
        result["everyone"][who] = told(count(got.values()))
        result["by field"][who] = {f: told(count([g for q, g in got.items() if fields[q] == f]))["omniscience index"] for f in sorted(set(fields.values()))}
    first, worth = next(iter(by)), {"correct": 1, "incorrect": -1}
    for who, got in list(by.items())[1:]:
        both = [q for q in by[first] if q in got]
        ahead, behind = (sum(worth.get(by[x][q], 0) > worth.get(by[y][q], 0) for q in both) for x, y in ((first, who), (who, first)))
        result["against"][who] = {"questions": len(both), f"{first} better": ahead, f"{who} better": behind, "p": round(sign(ahead, behind), 5)}
    if out:
        Path(out).write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("do", choices=("draw", "ask", "alone", "sheet", "grade", "score", "tasks", "rubric", "passed", "machines", "controls", "work", "bare"))
    p.add_argument("files", nargs="*")
    p.add_argument("--in", dest="input")
    p.add_argument("--out")
    p.add_argument("--sample", type=int, default=0)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--url", default="http://127.0.0.1:8787")
    p.add_argument("--project", default="index")
    p.add_argument("--patience", type=float, default=300)
    p.add_argument("--model", default="http://127.0.0.1:8820/v1")
    p.add_argument("--think", action="store_true")
    p.add_argument("--at-once", type=int, default=1)
    p.add_argument("--grades")
    p.add_argument("--folder")
    p.add_argument("--judge")
    p.add_argument("--name", default="")
    p.add_argument("--key")
    p.add_argument("--tell", action="store_true", help="after each answer tell EIC whether it was right, as a person would, so that it can learn from it")
    p.add_argument("--pause", type=float, default=120)
    a = p.parse_args()
    if a.do == "draw":
        Path(a.out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in draw(a.sample, a.seed)))
    elif a.do == "sheet":
        print(sheet(a.input, a.files, a.out, a.seed), "answers")
    elif a.do == "grade":
        grade(a)
    elif a.do == "score":
        score(a.input, a.grades, a.out)
    elif a.do == "machines":
        Path(a.out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in machines(a.folder)))
    elif a.do == "controls":
        sys.exit(1 if controls([json.loads(line) for line in Path(a.input).read_text().splitlines()]) else 0)
    elif a.do in ("work", "bare"):
        asking(a, work if a.do == "work" else bare, "EIC" if a.do == "work" else "model alone")
    elif a.do == "tasks":
        Path(a.out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in tasks(a.folder)))
    elif a.do == "rubric":
        print(rubric(a.folder, a.files, a.out, a.seed), "answers")
    elif a.do == "passed":
        passed(a.input, a.grades, a.out)
    else:
        asking(a, ask_eic if a.do == "ask" else alone, "EIC" if a.do == "ask" else "model alone, thinking" if a.think else "model alone")
