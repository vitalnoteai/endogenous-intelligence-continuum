"""Trials V1, V4 and V5: questions that other people wrote, asked through EIC's ordinary entry and of its language model alone.

    python evaluation/ordinary.py draw --half development --each 3 --seed 1 --out asked.jsonl
    python evaluation/ordinary.py course [--bedside] --half development --kinds 8 --each 6 --seed 1 --out course.jsonl
    python evaluation/ordinary.py ask --in asked.jsonl --out eic.jsonl --url http://127.0.0.1:8787
    python evaluation/ordinary.py alone --in asked.jsonl --out alone.jsonl --model http://127.0.0.1:8820/v1 [--think]
    python evaluation/ordinary.py compare --out V1.json eic.jsonl alone.jsonl [more.jsonl ...]
    python evaluation/ordinary.py ask --tell --pause 120 --in course.jsonl --out told.jsonl          every outcome is told, as a person would
    python evaluation/ordinary.py learnt --out V4.json told.jsonl untold.jsonl

A course is a row of requests in which the same kinds come back again and again, mixed by chance. With --tell EIC hears after each answer
whether it was right, and what would have been, and has some time to itself before the next request. Without it, EIC hears nothing.
The two runs differ in nothing else, so the difference between them is what experience was worth. With --bedside the course is made of
clinical calculations: a patient's note, and a score or a value to be worked out from it. Which calculations belong to which half is decided
by a fingerprint of their name, so the final half holds other calculations than the ones used while EIC was built.

Questions and keys come from public sets, downloaded at a pinned revision and drawn by chance. Half of each set, decided by
a fingerprint of the question, is for development. The other half is only drawn once the code is finished. Scoring is done
by code, the same for everyone. Two of the 25 kinds of wish are left out, because checking them needs language data that is
not in the package: the number of sentences, and how often words are in capitals. Needs pyarrow and, for the set `puzzles`, reasoning-gym. It never runs inside EIC.
"""
import argparse
import csv
import hashlib
import io
import json
import random
import re
import string
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from math import comb
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
LAST = "\n\nEnd with a line that holds only the final answer, like this: Answer: …"
HUB = "https://huggingface.co/datasets"
SETS = {    # name: (dataset, revision, file, what it is about)
    "trivia": ("mandarjoshi/trivia_qa", "0f7faf33a3908546c6fd5b73a660e0f8ff173c2f", "rc.nocontext/validation-00000-of-00001.parquet", "general knowledge"),
    "facts": ("google/simpleqa-verified", "0dc97e0d28d8233463e005cdc4475cc2a13ba2dc", "simpleqa_verified.csv", "hard facts"),
    "sums": ("openai/gsm8k", "740312add88f781978c0658806c59bc2815b9866", "main/test-00000-of-00001.parquet", "everyday arithmetic in words"),
    "fields": ("TIGER-Lab/MMLU-Pro", "b189ec765aa7ed75c8acfea42df31fdae71f97be", "data/test-00000-of-00001.parquet", "fourteen fields, from law to engineering"),
    "clinic": ("GBaker/MedQA-USMLE-4-options", "0fb93dd23a7339b6dcd27e241cb9b5eca62d4d18", "phrases_no_exclude_test.jsonl", "clinical cases"),
    "wishes": ("google/IFEval", "966cd89545d6b6acfd7638bc708b98261ca58e84", "ifeval_input_data.jsonl", "writing under exact instructions"),
    "logic": ("lukaemon/bbh", "982bb89fd79532a8ac676a61fc42eb1aeec63f99", "{}/test-00000-of-00001.parquet", "logic, language and dates"),
    "reading": ("hotpotqa/hotpot_qa", "1908d6afbbead072334abe2965f91bd2709910ab", "distractor/validation-00000-of-00001.parquet", "questions about several texts"),
    "code": ("google-research-datasets/mbpp", "4bb6404fdc6cacfda99d4ac4205087b89d32030c", "full/test-00000-of-00001.parquet", "small programs"),
    "puzzles": ("reasoning-gym", "0.1.25", "", "puzzles made fresh, so nobody can have seen them"),
}
BEDSIDE = ("nsk7153/MedCalc-Bench-Verified", "58fc3de568bfc53a68f32327e58f60dc6eaa17f8", "test_data.csv", "scores and values worked out from patients' notes")          # for courses only
LOGIC = ("boolean_expressions causal_judgement date_understanding disambiguation_qa formal_fallacies geometric_shapes hyperbaton logical_deduction_five_objects movie_recommendation multistep_arithmetic_two navigate "
         "object_counting penguins_in_a_table reasoning_about_colored_objects ruin_names snarks sports_understanding temporal_sequences tracking_shuffled_objects_five_objects web_of_lies word_sorting").split()


# ---------------------------------------------------------------- questions

def fetch(name, part="", cache=Path("cache")):
    data, revision, file, _ = BEDSIDE if name == "bedside" else SETS[name]
    file = file.format(part)
    held = cache / hashlib.sha256(f"{data}{revision}{file}".encode()).hexdigest()[:16]
    if not held.is_file():
        cache.mkdir(exist_ok=True)
        with urllib.request.urlopen(f"{HUB}/{data}/resolve/{revision}/{file}", timeout=120) as reply:
            held.write_bytes(reply.read())
    raw = held.read_bytes()
    if file.endswith(".parquet"):
        import pyarrow.parquet as pq
        return pq.read_table(io.BytesIO(raw)).to_pylist()
    return list(csv.DictReader(io.StringIO(raw.decode()))) if file.endswith(".csv") else [json.loads(line) for line in raw.decode().splitlines() if line.strip()]


def options(question, choices):
    return question + "\n\n" + "\n".join(f"{letter}. {text}" for letter, text in choices)


NUMBERS = dict(zip("one two three four five six seven eight nine ten eleven twelve".split(), range(1, 13)))
COUNTED = {"num_placeholders": r"placeholder", "num_highlights": r"(?:highlighted )?(?:section|part|phrase|text|area)", "num_bullets": r"bullet"}


def at_odds(question, wants):
    """Does the key of a writing question want another number than the question itself names beside the thing that is counted? Then whoever does what it says is marked wrong."""
    for kind, wanted in wants.items():
        said = {NUMBERS.get(n) or int(n) for n in re.findall(rf"\b(\d+|{'|'.join(NUMBERS)})\s+(?:\w+[\s-]+){{0,2}}?{COUNTED[kind]}", question.lower())} if kind in COUNTED and wanted is not None else ()
        if said and int(wanted) not in said:
            return True
    return False


def every(name, seed, which="development"):
    """[(question, key, how it is scored)] of one set."""
    if name == "puzzles":
        import reasoning_gym as rg
        from reasoning_gym.factory import DATASETS
        kinds = sorted(json.loads((HOME / "evaluation" / "split.json").read_text())["development" if which == "development" else "held_out"])
        out = []
        for kind in kinds:
            row = rg.create_dataset(kind, size=1, seed=seed)[0] if kind in DATASETS else None
            if row and len(row["question"]) < 6000:
                out.append((row["question"] + LAST, {"kind": kind, "seed": seed}, "puzzle"))
        return out
    if name == "logic":
        return [(r["input"] + LAST, [r["target"]], "text") for part in LOGIC for r in fetch(name, part)]
    rows = fetch(name)
    if name == "trivia":
        return [(r["question"] + LAST, [r["answer"]["value"], *r["answer"]["aliases"]], "text") for r in rows]
    if name == "facts":
        return [(r["problem"] + LAST, [r["answer"]], "text") for r in rows]
    if name == "sums":
        return [(r["question"] + LAST, [r["answer"].split("####")[-1].strip().replace(",", "")], "number") for r in rows]
    if name == "fields":
        return [(options(r["question"], zip(string.ascii_uppercase, r["options"])) + LAST, [r["answer"], r["options"][r["answer_index"]]], "choice") for r in rows]
    if name == "clinic":
        return [(options(r["question"], sorted(r["options"].items())) + LAST, [r["answer_idx"], r["answer"]], "choice") for r in rows]
    if name == "wishes":
        return [(r["prompt"], {"instruction_id_list": r["instruction_id_list"], "kwargs": [{k: v for k, v in kw.items() if v is not None} for kw in r["kwargs"]], "prompt": r["prompt"]}, "wishes") for r in rows
                if not {"length_constraints:number_sentences", "change_case:capital_word_frequency"} & set(r["instruction_id_list"])
                and not ("punctuation:no_comma" in r["instruction_id_list"] and any("," in (kw.get("prompt_to_repeat") or "") for kw in r["kwargs"]))      # nobody can repeat a comma and use none
                and not any(at_odds(r["prompt"], kw) for kw in r["kwargs"])]
    if name == "reading":
        out = []
        for r in rows:
            texts = "\n\n".join(f"{t}\n{''.join(s)}" for t, s in zip(r["context"]["title"], r["context"]["sentences"]))
            out.append((f"{texts}\n\n{r['question']}{LAST}", [r["answer"]], "text"))
        return out
    return [(f"{r['text']} It has to pass these tests:\n" + "\n".join(r["test_list"]), {"tests": r["test_list"], "setup": r["test_setup_code"]}, "code") for r in rows]


def half(question):
    return "development" if hashlib.sha256(question.encode()).digest()[0] % 2 else "final"


def course(which, kinds, each, seed, bedside=False):
    """The same kinds of request again and again, mixed by chance: clinical calculations, or tasks in logic and language and puzzles made fresh."""
    dice, pool = random.Random(f"course{seed}"), []
    if bedside:
        csv.field_size_limit(10 ** 8)
        notes = {}
        for r in fetch("bedside"):
            if half(r["Calculator Name"]) == which and r["Output Type"] in ("decimal", "integer") and len(r["Patient Note"]) < 4500:
                notes.setdefault(r["Calculator Name"], []).append((f"{r['Patient Note'].strip()}\n\n{r['Question'].strip()}{LAST}", [r["Lower Limit"], r["Upper Limit"]], "range", r["Ground Truth Answer"]))
        pool = [(name, dice.sample(rows, each)) for name, rows in sorted(notes.items()) if len(rows) >= each]
    else:
        pool = puzzling(which, each, seed, dice)
    dice.shuffle(pool)
    left, out = [[name, list(rows)] for name, rows in pool[:kinds]], []
    while left:
        name, rows = one = dice.choice(left)
        question, key, how, truth = rows.pop(0)
        out.append({"id": f"{name}-{seed}-{each - len(rows) - 1}", "set": name, "question": question, "key": key, "how": how, "truth": truth})
        left = [x for x in left if x is not one or rows]
    return out


def puzzling(which, each, seed, dice):
    import reasoning_gym as rg
    from reasoning_gym.factory import DATASETS
    pool = []
    for part in LOGIC:
        rows = [r for r in fetch("logic", part) if half(r["input"] + LAST) == which]
        pool.append((part, [(r["input"] + LAST, [r["target"]], "text", r["target"]) for r in dice.sample(rows, min(each, len(rows)))]))
    for kind in json.loads((HOME / "evaluation" / "split.json").read_text())["development" if which == "development" else "held_out"]:
        if kind in DATASETS:
            data = rg.create_dataset(kind, size=each, seed=seed)
            made = [(data[i]["question"] + LAST, {"kind": kind, "seed": seed, "size": each, "at": i}, "puzzle", str(data[i]["answer"])) for i in range(each)]
            if max(len(q) for q, *_ in made) < 1500:
                pool.append((kind, made))
    return pool


def draw(which, each, seed, sets):
    out = []
    for name in sets:
        rows = [r for r in every(name, seed, which) if name == "puzzles" or half(r[0]) == which]
        for i, (question, key, how) in enumerate(random.Random(f"{seed}{name}").sample(rows, min(each, len(rows)))):
            out.append({"id": f"{name}-{seed}-{i}", "set": name, "question": question, "key": key, "how": how})
    return out


# ---------------------------------------------------------------- scoring, by code alone

def bare(text):
    text = re.sub(r"\b(a|an|the)\b", " ", str(text).lower().translate(str.maketrans("", "", string.punctuation.replace("-", "") + "’“”")).replace("-", " "))
    return " ".join(text.split())


def final(answer):
    """What an answer gives as its last word: the first line after the last "Answer:", or the last line of all. "Final answer:" may stand on a line of its own above it."""
    text = answer.replace("**", "").replace("$", "")
    marked = [m.end() for m in re.finditer(r"answer[^\S\n]*(?:is)?[^\S\n]*[::]", text, re.I)]
    for at in reversed(marked):
        if told := [l for l in text[at:].split("\n") if l.strip()]:
            return told[0].strip().strip("*`. ")
    lines = [l for l in text.split("\n") if l.strip()]
    return (lines[-1] if lines else "").strip().strip("*`. ")


def laid_out(answer, key):
    """Does an answer give a result of several lines, such as a grid? The same entries in the same order count, however the lines are divided, and whether they stand below the last "Answer:" or right above it."""
    entries = lambda text: re.findall(r"[^\s/|,;`*]+", re.sub(r"(?i)(?:final )?answer[^\S\n]*(?:is)?[^\S\n]*[::]", " ", text))
    told, wanted = entries(answer), entries(key)
    return any(told[i:i + len(wanted)] == wanted for i in range(max(0, len(told) - 2 * len(wanted)), len(told) - len(wanted) + 1))


def allowed(key):
    """A key without the note that some keys carry on what else counts, and the limits that the note names: "550 hp (acceptable range: anything between 544 and 556 hp)" names 550 hp, and says that anything from 544 to 556 is right.
    The note was read as a part of the answer, so "550 hp (410 kW)" counted as wrong. EIC took that for an outcome, held its sources to have misled it twice, and twelve minutes later trusted its own memory over a source that named the right author."""
    note = re.search(r"\s*\(\s*acceptable range\b([^()]*)\)\s*$", str(key), re.I)
    limits = [float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*(?:\.\d+)?", note[1])] if note else []
    return (str(key)[:note.start()], (min(limits), max(limits))) if len(limits) >= 2 else (str(key), None)


def right(row, answer):
    how, key = row["how"], row["key"]
    if not answer or not answer.strip():
        return False
    if how == "number":
        told = [float(n.replace(",", "")) for n in re.findall(r"-?\d[\d,]*(?:\.\d+)?", final(answer))]
        return bool(told) and any(abs(t - float(key[0])) < 1e-6 * max(1, abs(float(key[0]))) for t in (told[-1], told[0]))
    if how == "range":               # within the limits that come with the set, five per cent either way for a measured value and none for a score
        told = [float(n.replace(",", "")) for n in re.findall(r"-?\d[\d,]*(?:\.\d+)?", final(answer).replace("−", "-"))]
        low, high = sorted(map(float, key))
        return bool(told) and any(low - 1e-9 <= t <= high + 1e-9 for t in (told[-1], told[0]))
    if how == "choice":
        said = final(answer)
        letter = re.match(r"\(?([A-J])\)?(?:[.):\s]|$)", said)
        return letter[1] == key[0] if letter else bare(said) == bare(key[1])
    if how == "text" and (label := re.fullmatch(r"\(([A-Z])\)", str(key[0]).strip())):          # one of several choices, given by its letter or in its own words
        said, words = final(answer), re.search(rf"(?m)^\s*\({label[1]}\)\s*(\S.*?)\s*$", row.get("question", ""))
        letter = re.match(r"(?i)(?:(?:option|choice)\s+)?\(?([A-Z])(?:[).:,]|\s+[-–—]|\s*$)", said)
        return letter[1].upper() == label[1] if letter else bool(words) and bare(said) == bare(words[1])
    if how == "text":
        said, told = bare(final(answer)), [float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*(?:\.\d+)?", final(answer))]
        for k, limits in map(allowed, key):
            k = bare(k)
            if limits and told and any(limits[0] <= t <= limits[1] for t in (told[0], told[-1])):         # the first number or the last, as wherever a number is the answer
                return True
            if not k:
                continue
            if said == k or len(said.split()) <= len(k.split()) + 8 and re.search(rf"(?:^| ){re.escape(k)}(?: |$)", said) or k in ("yes", "no") and said.split()[:1] == [k]:          # "No, the two are not linked, as …" says no
                return True
        return False
    if how == "puzzle":
        import reasoning_gym as rg
        data = rg.create_dataset(key["kind"], size=key.get("size", 1), seed=key["seed"])
        puzzle = data[key.get("at", 0)]
        return data.score_answer(final(answer), puzzle) >= 0.99 or "\n" in str(puzzle["answer"]).strip() and laid_out(answer, str(puzzle["answer"]))
    if how == "code":
        sys.path[:0] = [str(HOME)] if str(HOME) not in sys.path else []
        from bridge.eic.program import run
        blocks = re.findall(r"```(?:python|py)?[ \t]*\n(.*?)```", answer, re.S)
        return any(run("\n".join([key["setup"] or "", block, *key["tests"]]), seconds=10)["ok"] for block in blocks or [answer])           # some answers show the tests or a second version in a block of their own
    sys.path[:0] = [str(Path(__file__).resolve().parent)]
    from wishes import followed        # the checks published with that set
    return followed(key, answer)


# ---------------------------------------------------------------- asking

def post(url, body, wait, key=None):
    call = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", **({"Authorization": f"Bearer {key}"} if key else {})})
    with urllib.request.urlopen(call, timeout=wait) as reply:
        return json.load(reply)


def ask_eic(row, args):
    """As a person would: ask, and look again until there is an answer or patience ends."""
    began, door = time.time(), f"{args.url}/api/skills/eic.request"
    view = post(door, {"project": args.project, "request": row["question"], **({"files": row["files"]} if row.get("files") else {}), **({"place": row["place"]} if row.get("place") else {}), "wait_seconds": min(280, args.patience), "within_seconds": args.patience}, 330)["result"]["data"]
    while view["status"] == "open" and time.time() - began < args.patience:
        view = post(door, {"project": args.project, "regarding": view["id"], "wait_seconds": min(280, max(1, args.patience - (time.time() - began)))}, 330)["result"]["data"]
    basis = view["basis"] or {}
    return {"answer": view["answer"], "sure": view["confidence"], "ground": basis.get("ground") or basis.get("standing"), "asked back": view["question"], "note": view["note"], "status": view["status"], "request": view["id"],
            "state": {k: view[k] for k in ("meaning", "need", "truth", "change", "success")}, "steps": view["steps"], "searched": basis.get("searched"), "sources": basis.get("sources")}


def tell(row, got, args):
    """What a person would say about the answer: right, or wrong and what would have been right or what was amiss. Then EIC has some time to itself."""
    door, truth = f"{args.url}/api/skills/eic.request", row.get("truth") or (allowed(row["key"][0])[0] if isinstance(row["key"], list) else None)         # the right answer, without a note of the key's own on what else counts
    remark = None if truth or got["right"] else "It does not do everything I asked for."
    if not got["right"] and row["how"] == "wishes":
        from wishes import missed
        remark = "It does not do this: " + "; ".join(missed(row["key"], got["answer"]))
    elif not got["right"] and row["how"] == "code":
        remark = "The code does not pass these tests: " + " ".join(row["key"]["tests"])
    elif not got["right"] and got.get("remark"):        # a task whose own tests have spoken
        remark = got["remark"]
    post(door, {"project": args.project, "regarding": got["request"], "outcome": {"correct": got["right"], **({} if got["right"] else {k: v for k, v in (("answer", truth), ("remark", remark)) if v})}, "wait_seconds": 1}, 60)
    began, quiet = time.time(), 0
    while time.time() - began < args.pause and quiet < 3:              # over as soon as it has thought over what it was told. What it does besides in its own time, practising or going back to an old request, has no end and is not waited for
        time.sleep(1)
        quiet = 0 if post(f"{args.url}/api/skills/eic.state", {"project": args.project}, 60)["result"]["data"]["to think over"] else quiet + 1
    return round(time.time() - began, 1)


def ask_model(row, args, messages=None, heat=None, until=None, tools=None):
    """The language model by itself. It has as much time as EIC has, and what it has said by then counts. until: says of what has been written so far whether the reply is over.
    tools: what it may call, as the model's server takes it. The reply is then over with its first call, which comes back as {"name", "arguments"} in calls."""
    body = {"messages": messages or [{"role": "user", "content": row["question"]}], "temperature": (0.3 if not args.think else 0.6) if heat is None else heat, "max_tokens": 6000, "seed": 1, "chat_template_kwargs": {"enable_thinking": args.think}, "stream": True,
            **({"tools": tools} if tools else {})}
    call, said, began, called, over = urllib.request.Request(f"{args.model}/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}), [], time.time(), {"name": "", "arguments": ""}, False
    with urllib.request.urlopen(call, timeout=900) as reply:
        for line in reply:
            if line.startswith(b"data: {"):
                for c in json.loads(line[6:]).get("choices") or ():
                    said += [c["delta"]["content"]] if (c.get("delta") or {}).get("content") else []
                    for part in (c.get("delta") or {}).get("tool_calls") or ():
                        over = over or bool(part.get("index"))            # a second call begins, so the first is complete
                        for key in ("name", "arguments") if not over else ():
                            called[key] += (part.get("function") or {}).get(key) or ""
            if time.time() - began > args.patience or over or until and until("".join(said)):
                break
    try:
        given = json.loads(called["arguments"] or "{}")
    except json.JSONDecodeError:
        given = None
    return {"answer": "".join(said), "tokens": len(said), "cut": time.time() - began > args.patience, **({"calls": [{"name": called["name"], "arguments": given if isinstance(given, dict) else None}] if called["name"] else []} if tools else {})}


def asking(args, how, who):
    rows, out = [json.loads(line) for line in Path(args.input).read_text().splitlines()], Path(args.out)
    done = {json.loads(line)["id"] for line in out.read_text().splitlines()} if out.is_file() else set()

    def one(row):
        began = time.time()
        try:
            got = how(row, args)
        except Exception as error:          # a question that broke counts as wrong, and says why
            got = {"answer": None, "broke": f"{type(error).__name__}: {error}"[:300]}
        got = {"id": row["id"], "set": row["set"], "who": who, "seconds": round(time.time() - began, 1), **got}
        if "right" not in got:                  # a task that brings its own tests has been judged by them already
            got["right"] = bool(right(row, got["answer"] or "")) if row["how"] != "criteria" else None       # criteria in words are judged afterwards, by a reader
        if args.tell and got.get("request") and (got["answer"] is not None or row.get("truth") or isinstance(row["key"], list)):
            got["thought over"] = tell(row, got, args)
        with out.open("a") as sheet:
            sheet.write(json.dumps(got, ensure_ascii=False) + "\n")
        print(f"{'right' if got['right'] else 'given' if got['right'] is None else 'WRONG'} {got['id']:14} {got['seconds']:6}s {str(got.get('ground', '')):15} {final(got['answer'] or '')[:70]!r}  key {str(row['key'])[:60]!r}", flush=True)
    with ThreadPoolExecutor(args.at_once) as pool:
        list(pool.map(one, (r for r in rows if r["id"] not in done)))


def sign(better, worse):
    """Chance of a lead at least this large if neither were better (exact, one-sided)."""
    n = better + worse
    return sum(comb(n, k) for k in range(better, n + 1)) / 2 ** n if n else 1.0


def learnt(files, out):
    """What experience was worth: the same course with every outcome told and with none, by how often a kind had been met before."""
    told, untold = [[json.loads(line) for line in Path(f).read_text().splitlines()] for f in files]
    others, met, by, pairs = {r["id"]: r for r in untold}, {}, {}, []
    for r in told:
        n = met[r["set"]] = met.get(r["set"], 0) + 1
        o = others.get(r["id"])
        if o:
            row = by.setdefault(n, {"questions": 0, "right with experience": 0, "right without": 0, "seconds with": [], "seconds without": []})
            row["questions"] += 1
            row["right with experience"] += r["right"]
            row["right without"] += o["right"]
            row["seconds with"].append(r["seconds"])
            row["seconds without"].append(o["seconds"])
            pairs.append((n, r, o))
    middle = lambda v: sorted(v)[len(v) // 2]
    for row in by.values():
        row["seconds with"], row["seconds without"] = middle(row["seconds with"]), middle(row["seconds without"])
    later = [(r, o) for n, r, o in pairs if n > max(met.values()) / 2]
    better, worse = sum(r["right"] and not o["right"] for r, o in later), sum(o["right"] and not r["right"] for r, o in later)
    sooner = sum(r["seconds"] < o["seconds"] for r, o in later)
    said = {"trial": "V4", "by how often the kind had come": by, "second half of the course": {"questions": len(later), "right with experience": sum(r["right"] for r, _ in later), "right without": sum(o["right"] for _, o in later),
            "only with": better, "only without": worse, "p": round(sign(better, worse), 5), "sooner with experience": sooner, "p of that": round(sign(sooner, len(later) - sooner), 5)}}
    if out:
        Path(out).write_text(json.dumps(said, indent=1))
    print(json.dumps(said, indent=1))


def compare(files, out):
    sheets = [{r["id"]: r for r in map(json.loads, Path(f).read_text().splitlines())} for f in files]
    eic, others = sheets[0], sheets[1:]
    ids = [i for i in eic if all(i in o for o in others)]
    told = {"trial": "V1", "questions": len(ids), "right": {}, "by set": {}, "against": {}}
    for f, sheet in zip(files, sheets):
        told["right"][Path(f).stem] = sum(sheet[i]["right"] for i in ids)
        for i in ids:
            told["by set"].setdefault(sheet[i]["set"], {}).setdefault(Path(f).stem, [0, 0])
            told["by set"][sheet[i]["set"]][Path(f).stem][0] += sheet[i]["right"]
            told["by set"][sheet[i]["set"]][Path(f).stem][1] += 1
    for f, o in zip(files[1:], others):
        better, worse = sum(eic[i]["right"] and not o[i]["right"] for i in ids), sum(o[i]["right"] and not eic[i]["right"] for i in ids)
        told["against"][Path(f).stem] = {"only EIC right": better, "only the model right": worse, "p": round(sign(better, worse), 5)}
    seconds = sorted(eic[i]["seconds"] for i in ids)
    answered = [i for i in ids if eic[i]["answer"]]
    told |= {"answered": len(answered) / max(1, len(ids)), "handed back": sum(bool(eic[i].get("asked back")) for i in ids), "median seconds": seconds[len(seconds) // 2] if seconds else None,
             "stated": round(sum(eic[i]["sure"] or 0 for i in answered) / max(1, len(answered)), 3), "share right": round(sum(eic[i]["right"] for i in answered) / max(1, len(answered)), 3)}
    if out:
        Path(out).write_text(json.dumps(told, indent=1))
    print(json.dumps(told, indent=1))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("do", choices=("draw", "course", "ask", "alone", "compare", "learnt"))
    p.add_argument("files", nargs="*")
    p.add_argument("--in", dest="input")
    p.add_argument("--out")
    p.add_argument("--half", default="development", choices=("development", "final"))
    p.add_argument("--each", type=int, default=3)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--sets", default=",".join(SETS))
    p.add_argument("--url", default="http://127.0.0.1:8787")
    p.add_argument("--project", default="trial")
    p.add_argument("--patience", type=float, default=300)
    p.add_argument("--model", default="http://127.0.0.1:8820/v1")
    p.add_argument("--think", action="store_true")
    p.add_argument("--kinds", type=int, default=8)
    p.add_argument("--bedside", action="store_true")
    p.add_argument("--tell", action="store_true")
    p.add_argument("--pause", type=float, default=120)
    p.add_argument("--at-once", type=int, default=1)
    a = p.parse_args()
    if a.do == "draw":
        Path(a.out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in draw(a.half, a.each, a.seed, a.sets.split(","))))
    elif a.do == "course":
        Path(a.out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in course(a.half, a.kinds, a.each, a.seed, a.bedside)))
    elif a.do == "compare":
        compare(a.files, a.out)
    elif a.do == "learnt":
        learnt(a.files, a.out)
    else:
        asking(a, ask_eic if a.do == "ask" else ask_model, "EIC" if a.do == "ask" else "model alone, thinking" if a.think else "model alone")
