"""Checked execution, invention and project-local composition of stream procedures."""
from contextlib import closing
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from pydantic import Field

from ..contracts import Result, Skill
from ..kit.engine import digest, need
from . import control
from .decisions import ID
from .journal import Journal
from .sources import Project, parse_object

WORKER = Path(__file__).with_name("automata.py")
NAME = r"[A-Za-z0-9_+.~-]{1,40}"


def encode(traces):
    inputs = sorted({v for x, _ in traces for v in x})
    outputs = sorted({v for _, y in traces for v in y})
    need(0 < len(inputs) <= 96 and 0 < len(outputs) <= 96, "Use at most 96 distinct event and response symbols.")
    ids = {v: i for i, v in enumerate(inputs)}
    labels = {v: i for i, v in enumerate(outputs)}
    return inputs, outputs, [[[ids[v] for v in x], [labels[v] for v in y]] for x, y in traces]


def invent(tasks):
    packets = [encode(traces) for traces in tasks]
    with TemporaryDirectory(prefix="eic-rules-") as tmp:
        worker = Path(tmp) / "infer.py"
        worker.write_bytes(WORKER.read_bytes())
        try:
            process = subprocess.run([sys.executable, "-I", "-S", "-B", str(worker)], cwd=tmp,
                                     input=json.dumps([p[-1] for p in packets]), capture_output=True,
                                     text=True, timeout=35)
        except subprocess.TimeoutExpired:
            raise ValueError("Stream search exceeded its time budget.") from None
        need(process.returncode == 0, "Procedure inference failed. Limit the training set to 1,024 distinct prefixes.")
        machines = json.loads(process.stdout)
    need(len(machines) == len(tasks), "Incomplete discovery.")
    for machine, (inputs, outputs, _), examples in zip(machines, packets, tasks):
        machine.update(inputs=inputs, outputs=outputs)
        check = evaluate([machine], examples)
        need(check["errors"] == machine["conflicts"], "Independent trace replay failed.")
    return machines


def index(machine):
    n = machine["states"]
    need(type(n) is int and 1 <= n <= 1024, "Invalid recurrent state count.")
    table = [{} for _ in range(n)]
    for src, symbol, emit, target, count in machine["edges"]:
        need(all(type(i) is int for i in (src, symbol, emit, target, count)) and
             0 <= src < n and 0 <= target < n and count > 0 and
             0 <= symbol < len(machine["inputs"]) and 0 <= emit < len(machine["outputs"]),
             "Invalid learned transition.")
        letter = machine["inputs"][symbol]
        need(letter not in table[src], "Ambiguous learned transition.")
        table[src][letter] = machine["outputs"][emit], target
    return table


def execute_chain(tables, symbols, trace=None):
    states, answer = [0] * len(tables), []
    for i, token in enumerate(symbols):
        item = token
        for j, table in enumerate(tables):
            pair = table[states[j]].get(item)
            if pair is None:
                return None
            item, states[j] = pair
        if trace is not None and len(trace) < 64:
            trace.append(dict(step=i + 1, event=token, output=item, states=list(states)))
        answer.append(item)
    return answer


def evaluate(chain, examples):
    tables = [index(m) for m in chain]
    errors = correct = unknown = 0
    for xs, ys in examples:
        out = execute_chain(tables, xs)
        if out is None:
            errors += len(ys)
            unknown += 1
        else:
            errors += sum(a != b for a, b in zip(out, ys, strict=True))
            correct += out == ys
    return dict(n=len(examples), matches=correct, errors=errors, abstained=unknown)


class Teach(Project):
    examples: str = Field(min_length=8, max_length=180000, json_schema_extra={"accept": ".json"},
                          description="JSON with a task name and grouped examples. Each example supplies group, "
                                      "input and output. Use one output symbol for each input event.")


class Apply(Project):
    method: str = Field(pattern=ID, description="An active stream procedure in this project.")
    events: str = Field(min_length=1, max_length=30000,
                        description="A sequence of up to 4,096 event symbols separated by spaces.")


def symbols(seq, limit):
    need(type(seq) is list and 1 <= len(seq) <= limit and
         all(type(k) is str and re.fullmatch(NAME, k) for k in seq), "Use a nonempty list of short symbols.")
    return seq


def split(raw):
    data = parse_object(raw)
    need(set(data) == {"name", "examples"}, "Supply a name and examples.")
    name = symbols([data["name"]], 1)[0]
    items = data["examples"]
    need(type(items) is list and 8 <= len(items) <= 192, "Supply 8–192 examples.")
    examples, ids = [], set()
    for item in items:
        need(type(item) is dict and set(item) == {"group", "input", "output"}, "Malformed stream example.")
        group = symbols([item["group"]], 1)[0]
        x, y = symbols(item["input"], 128), symbols(item["output"], 128)
        need(len(x) == len(y) and digest(x) not in ids, "Use distinct inputs and one label per event.")
        ids.add(digest(x))
        examples.append((group, x, y))
    groups = sorted({g for g, _, _ in examples}, key=digest)
    need(len(groups) >= 8, "Use at least eight source groups.")
    tests = set(groups[::4])
    return name, examples, tests, ids


def learn(s, raw):
    name, rows, tests, ids = split(raw)
    scope = digest(["stream", name])
    groups = {g for g, _, _ in rows}
    seen = set(groups)
    held_ids = {digest(x) for g, x, _ in rows if g in tests}
    train = [(x, y) for g, x, y in rows if g not in tests]
    held = [(x, y) for g, x, y in rows if g in tests]
    earlier = s.db.db.execute("""SELECT run FROM episodes JOIN results USING(run)
           WHERE kind='stream' AND json_extract(body,'$.scope')=? ORDER BY seq DESC LIMIT 1""", (scope,)).fetchone()
    history, parent = [], []
    if earlier:
        meta, old = s.record(earlier[0], history=True)
        need(not ids.intersection(old["inputs_seen"]) and not groups.intersection(old["groups_seen"]),
             "Supply fresh inputs and source groups for this task.")
        ids.update(old["inputs_seen"])
        seen.update(old["groups_seen"])
        if meta["valid"]:
            history = old["corpus"]
            parent = [old["run"]]
    train = history + train
    need(sum(len(x) for x, _ in train) <= 8192, "The development corpus exceeds 8,192 events.")
    s.begin("stream", task=name, scope=scope)
    options = [([], None, train)]
    for key, in s.db.db.execute("""SELECT run FROM bindings JOIN episodes USING(run)
             WHERE kind='stream' ORDER BY seq DESC LIMIT 8"""):
        model = s.record(key)[1]
        if (len(model["chain"]) >= 4 or held_ids.intersection(model["inputs_seen"])
                or tests.intersection(model["groups_seen"])):
            continue
        tables = list(map(index, model["chain"]))
        transformed = [(execute_chain(tables, x), y) for x, y in train]
        if all(x is not None for x, _ in transformed):
            options.append((model["chain"], key, transformed))
    control.checkpoint("Inferring and folding execution histories")
    machines = invent([data for _, _, data in options])
    trials = []
    for machine, (chain, source, _) in zip(machines, options):
        proposal = chain + [machine]
        score = evaluate(proposal, train)
        trials.append(dict(chain=proposal, source=source, errors=score["errors"], new_states=machine["states"]))
    best = min(trials, key=lambda r: (r["errors"], r["new_states"], len(r["chain"])))
    s.event("sealed", code=digest(best["chain"]), train=len(train), held_groups=sorted(tests))
    control.checkpoint("Replaying withheld sequences")
    score = evaluate(best["chain"], held)
    active = s.active(scope)
    prior_errors = evaluate(active["chain"], train + held)["errors"] if active else 0
    qualified = (best["errors"] == 0 and s.verify(score) and
                 len({t for _, y in train for t in y}) > 1 and best["new_states"] <= 64)
    if best["source"]:
        dependency = s.record(best["source"])[1]
        ids.update(dependency["inputs_seen"])
        seen.update(dependency["groups_seen"])
        parent.append(best["source"])
    report = dict(type="stream", target=name, scope=scope, state="trial" if qualified else "held",
                  chain=best["chain"], source=best["source"], score=score, training=len(train),
                  corpus=[[x, y] for x, y in train + held], inputs_seen=sorted(ids), groups_seen=sorted(seen),
                  prior_errors=prior_errors,
                  candidates=[{k: v for k, v in t.items() if k != "chain"} for t in trials])
    control.checkpoint("Recording the learned procedure")
    with s.commit(report, parent) as q:
        if active and prior_errors:
            q("DELETE FROM bindings WHERE scope=?", (scope,))
            children = q("""SELECT child FROM links JOIN episodes ON child=run
                         WHERE parent=? AND kind='transduce' AND valid=1""", (active["run"],)).fetchall()
            report["retired"] = [r for key, in children for r in s.invalidate(key)]
        if qualified:
            q("INSERT OR REPLACE INTO bindings VALUES(?,?)", (scope, s.run))
    return report


def teach(args):
    with closing(Journal(args.project)) as s:
        result = learn(s, args.examples)
    m, score = result["chain"][-1], result["score"]
    return Result(summary=f"Learned {m['states']} states from {m['prefixes']} observed histories. "
                          f"{score['matches']} of {score['n']} withheld sequences matched in full. "
                          + ("Ready for trials." if result["state"] == "trial" else "Held for more evidence."),
                  data=result, sources=[result["run"]],
                  limitations=["Exact replay on this sample does not guarantee generalization."])


def apply(args):
    xs = symbols(args.events.split(), 4096)
    with closing(Journal(args.project)) as s:
        meta, model = s.record(args.method)
        need(meta["kind"] == "stream" and model["state"] == "trial" and model == s.active(model["scope"]),
             "Select an active stream procedure.")
        trace = []
        ys = execute_chain(list(map(index, model["chain"])), xs, trace)
        s.begin("transduce", method=args.method)
        result = dict(method=args.method, target=model["target"], events=xs, output=ys, trace=trace,
                      state="abstained" if ys is None else "prediction")
        with s.commit(result, [args.method]):
            pass
    return Result(summary="Unseen transition. Withheld the sequence." if ys is None else
                  f"Ran {len(model['chain'])} learned procedures over {len(xs)} events.",
                  data=result, sources=[args.method], limitations=["The trace preview covers up to 64 steps."])


SKILLS = [
    Skill("eic.induce", "Invent a stream procedure", "Infer executable state transitions and reuse prior procedures "
          "from grouped examples.", ["Discover", "Invent"], Teach, teach, persistent=True),
    Skill("eic.transduce", "Run a stream procedure", "Apply a learned method to an ordered event sequence.",
          ["Discover", "Analyze"], Apply, apply, persistent=True),
]
