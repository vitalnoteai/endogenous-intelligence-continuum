"""Trial V1: questions that other people wrote, asked through EIC's ordinary entry and of its language model alone.

    python evaluation/ordinary.py draw --half development --each 3 --seed 1 --out asked.jsonl
    python evaluation/ordinary.py ask --in asked.jsonl --out eic.jsonl --url http://127.0.0.1:8787
    python evaluation/ordinary.py alone --in asked.jsonl --out alone.jsonl --model http://127.0.0.1:8820/v1 [--think]
    python evaluation/ordinary.py compare --out V1.json eic.jsonl alone.jsonl [more.jsonl ...]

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
    "trivia": ("mandarjoshi/trivia_qa", "main", "rc.nocontext/validation-00000-of-00001.parquet", "general knowledge"),
    "facts": ("google/simpleqa-verified", "main", "simpleqa_verified.csv", "hard facts"),
    "sums": ("openai/gsm8k", "main", "main/test-00000-of-00001.parquet", "everyday arithmetic in words"),
    "fields": ("TIGER-Lab/MMLU-Pro", "main", "data/test-00000-of-00001.parquet", "fourteen fields, from law to engineering"),
    "clinic": ("GBaker/MedQA-USMLE-4-options", "main", "phrases_no_exclude_test.jsonl", "clinical cases"),
    "wishes": ("google/IFEval", "main", "ifeval_input_data.jsonl", "writing under exact instructions"),
    "logic": ("lukaemon/bbh", "main", "{}/test-00000-of-00001.parquet", "logic, language and dates"),
    "reading": ("hotpotqa/hotpot_qa", "main", "distractor/validation-00000-of-00001.parquet", "questions about several texts"),
    "code": ("google-research-datasets/mbpp", "main", "full/test-00000-of-00001.parquet", "small programs"),
    "puzzles": ("reasoning-gym", "0.1.25", "", "puzzles made fresh, so nobody can have seen them"),
}
LOGIC = ("boolean_expressions causal_judgement date_understanding disambiguation_qa formal_fallacies geometric_shapes hyperbaton logical_deduction_five_objects movie_recommendation multistep_arithmetic_two navigate "
         "object_counting penguins_in_a_table reasoning_about_colored_objects ruin_names snarks sports_understanding temporal_sequences tracking_shuffled_objects_five_objects web_of_lies word_sorting").split()


# ---------------------------------------------------------------- questions

def fetch(name, part="", cache=Path("cache")):
    data, revision, file, _ = SETS[name]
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


def every(name, seed):
    """[(question, key, how it is scored)] of one set."""
    if name == "puzzles":
        import reasoning_gym as rg
        from reasoning_gym.factory import DATASETS
        kinds = sorted(json.loads((HOME / "evaluation" / "split.json").read_text())["development"])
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
                if not {"length_constraints:number_sentences", "change_case:capital_word_frequency"} & set(r["instruction_id_list"])]
    if name == "reading":
        out = []
        for r in rows:
            texts = "\n\n".join(f"{t}\n{''.join(s)}" for t, s in zip(r["context"]["title"], r["context"]["sentences"]))
            out.append((f"{texts}\n\n{r['question']}{LAST}", [r["answer"]], "text"))
        return out
    return [(f"{r['text']} It has to pass these tests:\n" + "\n".join(r["test_list"]), {"tests": r["test_list"], "setup": r["test_setup_code"]}, "code") for r in rows]


def half(question):
    return "development" if hashlib.sha256(question.encode()).digest()[0] % 2 else "final"


def draw(which, each, seed, sets):
    out = []
    for name in sets:
        rows = [r for r in every(name, seed) if name == "puzzles" or half(r[0]) == which]
        for i, (question, key, how) in enumerate(random.Random(f"{seed}{name}").sample(rows, min(each, len(rows)))):
            out.append({"id": f"{name}-{seed}-{i}", "set": name, "question": question, "key": key, "how": how})
    return out


# ---------------------------------------------------------------- scoring, by code alone

def bare(text):
    text = re.sub(r"\b(a|an|the)\b", " ", str(text).lower().translate(str.maketrans("", "", string.punctuation.replace("-", "") + "’“”")).replace("-", " "))
    return " ".join(text.split())


def final(answer):
    """What an answer gives as its last word."""
    marked = re.findall(r"answer\s*(?:is)?\s*[::]\s*(.+)", answer.replace("**", "").replace("$", ""), re.I)
    lines = [l for l in answer.replace("**", "").split("\n") if l.strip()]
    return (marked[-1] if marked else lines[-1] if lines else "").strip().strip("*`. ")


def right(row, answer):
    how, key = row["how"], row["key"]
    if not answer or not answer.strip():
        return False
    if how == "number":
        told = [float(n.replace(",", "")) for n in re.findall(r"-?\d[\d,]*(?:\.\d+)?", final(answer))]
        return bool(told) and any(abs(t - float(key[0])) < 1e-6 * max(1, abs(float(key[0]))) for t in (told[-1], told[0]))
    if how == "choice":
        said = final(answer)
        letter = re.match(r"\(?([A-J])\)?(?:[.):\s]|$)", said)
        return letter[1] == key[0] if letter else bare(said) == bare(key[1])
    if how == "text":
        said = bare(final(answer))
        for k in map(bare, key):
            if not k:
                continue
            if said == k or len(said.split()) <= len(k.split()) + 8 and re.search(rf"(?:^| ){re.escape(k)}(?: |$)", said):
                return True
        return False
    if how == "puzzle":
        import reasoning_gym as rg
        data = rg.create_dataset(key["kind"], size=1, seed=key["seed"])
        return data.score_answer(final(answer), data[0]) >= 0.99
    if how == "code":
        sys.path[:0] = [str(HOME)] if str(HOME) not in sys.path else []
        from bridge.eic.program import run
        blocks = re.findall(r"```(?:python|py)?[ \t]*\n(.*?)```", answer, re.S)
        return bool(run("\n".join([key["setup"] or "", max(blocks, key=len) if blocks else answer, *key["tests"]]), seconds=10)["ok"])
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
    view = post(door, {"project": args.project, "request": row["question"], "wait_seconds": min(280, args.patience), "within_seconds": args.patience}, 330)["result"]["data"]
    while view["status"] == "open" and time.time() - began < args.patience:
        view = post(door, {"project": args.project, "regarding": view["id"], "wait_seconds": min(280, max(1, args.patience - (time.time() - began)))}, 330)["result"]["data"]
    basis = view["basis"] or {}
    return {"answer": view["answer"], "sure": view["confidence"], "ground": basis.get("ground") or basis.get("standing"), "asked back": view["question"], "note": view["note"], "status": view["status"], "request": view["id"],
            "state": {k: view[k] for k in ("meaning", "need", "truth", "change", "success")}, "steps": view["steps"], "searched": basis.get("searched"), "sources": basis.get("sources")}


def ask_model(row, args):
    body = {"messages": [{"role": "user", "content": row["question"]}], "temperature": 0.3 if not args.think else 0.6, "max_tokens": 6000 if args.think else 2000, "seed": 1, "chat_template_kwargs": {"enable_thinking": args.think}}
    said = post(f"{args.model}/chat/completions", body, 900)
    return {"answer": said["choices"][0]["message"].get("content") or "", "tokens": said["usage"]["completion_tokens"]}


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
        got["right"] = bool(right(row, got["answer"] or ""))
        with out.open("a") as sheet:
            sheet.write(json.dumps(got, ensure_ascii=False) + "\n")
        print(f"{'right' if got['right'] else 'WRONG'} {got['id']:14} {got['seconds']:6}s {str(got.get('ground', '')):15} {final(got['answer'] or '')[:70]!r}  key {str(row['key'])[:60]!r}", flush=True)
    with ThreadPoolExecutor(args.at_once) as pool:
        list(pool.map(one, (r for r in rows if r["id"] not in done)))


def sign(better, worse):
    """Chance of a lead at least this large if neither were better (exact, one-sided)."""
    n = better + worse
    return sum(comb(n, k) for k in range(better, n + 1)) / 2 ** n if n else 1.0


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
    p.add_argument("do", choices=("draw", "ask", "alone", "compare"))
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
    p.add_argument("--at-once", type=int, default=1)
    a = p.parse_args()
    if a.do == "draw":
        Path(a.out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in draw(a.half, a.each, a.seed, a.sets.split(","))))
    elif a.do == "compare":
        compare(a.files, a.out)
    else:
        asking(a, ask_eic if a.do == "ask" else ask_model, "EIC" if a.do == "ask" else "model alone, thinking" if a.think else "model alone")
