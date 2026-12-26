"""Work out the figures of WHAT_IS_BROKEN.md from the tables beside this file: python numbers.py"""
import csv
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
read = lambda name: list(csv.DictReader(open(HERE / name, newline="")))
requests, steps, findings, lessons, tools = map(read, ("requests.csv", "steps.csv", "findings.csv", "lessons.csv", "tools.csv"))
NEVER = ("apply rule, use tool, try tool, use skill, recheck, tune, compress, tell apart, standing orders, explore world, "
         "set a target, calibrate, compare, decide, join, take apart, write part, report").split(", ")

seen, first = set(), []
for r in requests:
    if r["question"] not in seen:
        first.append(r)
    seen.add(r["question"])
told, wrong = [r for r in requests if r["first_told"]], [r for r in requests if r["first_told"] == "wrong"]
met = [r for r in first if r["first_told"]]
print(f"requests {len(requests)}, different questions {len(first)}, asked again word for word {len(requests) - len(first)}")
print(f"outcome told {len(told)}, never told {len(requests) - len(told)}; first answer right {len(told) - len(wrong)}, called wrong {len(wrong)}")
print(f"at the first meeting: told {len(met)}, right {sum(r['first_told'] == 'right' for r in met)}")
print("what went wrong:", dict(Counter(r["what_went_wrong"] for r in wrong).most_common()))
again = Counter(r["question"] for r in wrong)
print("questions called wrong three times:", [[int(r["number"]) for r in wrong if r["question"] == q] for q, n in again.items() if n >= 3])

bad_key = lambda r: r["what_went_wrong"] == "marked wrong though right" and "logic puzzle" not in r["detail"]
check = Counter((r["own_check"] or "no check", "right" if r["first_told"] == "right" or bad_key(r) else "wrong") for r in told)
print("EIC's own check against the truth:", dict(check))

gaps = [f for f in findings if f["way"] == "gap"]
print(f"something named missing {len(gaps)} times in {len({g['request'] for g in gaps})} requests")
print("look-ups:", dict(Counter(f["status"] for f in findings if f["way"] == "look up")))
print("tries to make a tool:", dict(Counter(s["came_to"] for s in steps if s["step"] == "make tool")), "| tools", len(tools), "tested", sum(int(t["tested"]) for t in tools), "used", sum(int(t["uses"]) for t in tools))
print("lessons:", dict(Counter(x["status"] for x in lessons)))
print("steps that never ran:", [n for n in NEVER if not any(s["step"] == n for s in steps)])
timed = [(float(s["seconds"]), s["came_to"]) for s in steps if s["seconds"] and float(s["seconds"])]
print(f"seconds in all steps {sum(t for t, _ in timed):.0f}, in steps that brought nothing {sum(t for t, end in timed if end == 'nothing'):.0f}")
