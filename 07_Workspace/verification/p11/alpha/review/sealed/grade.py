"""Grade blinded answers against the frozen Alpha records. No entrant execution."""
import json
from pathlib import Path
from contracts import fields, require, Invalid, parse, grade_transfer
from delivery import grade_delivery

HERE = Path(__file__).resolve().parent


def load(path):
    return parse(path.read_text(encoding="utf-8-sig"))


def grade_one(task, oracle, answer):
    try:
        require(answer is not None, "missing answer")
        if task["kind"] == "structured":
            return grade_transfer(task["data"], oracle, answer)
        compact = json.dumps(answer, ensure_ascii=False, separators=(",", ":"))
        require(len(compact.split()) <= 350, "word limit")
        return grade_delivery(task, oracle, answer)
    except Invalid as e:
        return {"pass": False, "failed": [str(e)], "checks": {"valid": False}, "detail": {}}


def grade(tasks, keys, entries):
    require(type(entries) is dict and len(entries) > 0, "missing blinded slots")
    ids = [t["id"] for t in tasks]
    fields(keys, ids)
    result = {}
    for name, entry in entries.items():
        require(type(entry) is dict and set(entry).issubset(ids), "unexpected task or structure")
        result[name] = {t["id"]: grade_one(t, keys[t["id"]], entry.get(t["id"])) for t in tasks}
    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("entries", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = grade(load(HERE/"tasks.json"), load(HERE/"oracle.json"), load(args.entries))
    data = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True)
    if args.output:
        args.output.write_bytes((data+"\n").encode("utf-8"))
    else:
        print(data)
