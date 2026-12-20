"""Select on discovery examples, seal every fold, then open the withheld cases."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from ...kit.engine import digest, need, op
from .. import control
from . import induction
from .collection import collection
from .evidence import Example, folds, packet, receipts
from .execution import Scene, evaluate, expression


BUDGET = 1500
WORKER = Path(induction.__file__)


def version():
    return digest([p.read_text(encoding="utf-8") for p in sorted(WORKER.parent.glob("*.py"))])


def search(payload):
    # Separate, ordinary local Python process. Only the fixed interpreter and
    # anonymized discovery packet are supplied. Never run generated source.
    with TemporaryDirectory(prefix="eic-relations-") as folder:
        script = Path(folder) / "discover.py"
        script.write_bytes(WORKER.read_bytes())
        try:
            result = subprocess.run([sys.executable, "-I", "-S", "-B", str(script)], cwd=folder,
                                    input=json.dumps(payload), capture_output=True, text=True,
                                    timeout=20, check=True)
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as exc:
            raise ValueError("Reasoning search failed or exceeded its time limit. No proposal accepted.") from exc
        return json.loads(result.stdout)


def prior_study(s, scope):
    row = s.db.db.execute("""
        SELECT e.run FROM episodes e JOIN results r USING(run)
        WHERE e.kind='reason' AND json_extract(r.body,'$.scope')=? ORDER BY seq DESC LIMIT 1
    """, (scope,)).fetchone()
    return s.record(row[0], history=True) if row else (None, None)


def prior_examples(s, previous):
    if not previous:
        return []
    data = next(e["examples"] for e in s.explain(previous["run"])["events"] if e["kind"] == "corpus")
    need(digest(data) == previous["corpus_hash"], "Stored examples changed.")
    return [Example(**row) for row in data]


def library_for(active):
    library = []
    if active:
        for fold in active["folds"]:
            for graph in fold["code"]["custom"]:
                if graph not in library:
                    library.append(graph)
    return library[:12]


@op(53)
def develop(s, study, training, library):
    message = packet(study, training, BUDGET, library)
    proposed = search(message)
    need(len(proposed) == len(study.goals), "Incomplete proposal.")
    for entry in proposed:
        for arm in ("cold", "warm"):
            trial = entry[arm]
            if trial is not None:
                trial["expression"] = expression(trial["graph"], study)
                need(0 < trial["visits"] <= BUDGET, "Invalid search budget.")
        options = [key for key in ("cold", "warm") if entry[key]]
        expected = min(options, key=lambda k: tuple(entry[k][v] for v in ("difference", "visits", "nodes")))
        need(entry["preferred"] == expected, "Proposal selection mismatch.")
    return dict(proposals=proposed, packet_hash=digest(message), training=len(training))


def graphs(entry, arm=None):
    return [r[arm or r["preferred"]]["graph"] for r in entry["proposals"]]


def refine(s, study, training, history, library, scenes):
    """Find counterexamples outside the current lesson, never outside discovery."""
    seed = sorted({r.group for r in training}, key=digest)[:2]
    lesson = history + [r for r in training if r.group in seed]
    pool = history + training
    rounds = []
    while True:
        control.checkpoint(f"Testing a proposal on {len(pool)} development cases")
        entry = develop(s, study, lesson, library)
        programs = graphs(entry)
        # Include the same coordinate augmentation when checking the worker's
        # reported errors. The unmodified pool below determines the next lesson.
        difference = [0] * len(programs)
        for row in lesson:
            views = [scenes[id(row.scene)]]
            if study.mirror:
                n, facts, edges = row.scene
                views.append(Scene([n, [facts[i] for i in study.mirror], edges]))
            for i, g in enumerate(programs):
                for scene in views:
                    difference[i] += len(scene.run(g, row.start) ^ set(row.answers[i]))
        for i, p in enumerate(entry["proposals"]):
            selected = p[p["preferred"]]
            need(selected["difference"] == difference[i] and selected["exact"] == (difference[i] == 0),
                 "Independent discovery replay disagreed.")
        errors = []
        for row in pool:
            predictions = [scenes[id(row.scene)].run(g, row.start) for g in programs]
            if any(p != set(y) for p, y in zip(predictions, row.answers)):
                errors.append(row)
        visits = sum(arm["visits"] for p in entry["proposals"] for arm in (p["cold"], p["warm"]) if arm)
        rounds.append(dict(input_hash=entry["packet_hash"], examples=len(lesson), tested=len(pool),
                           misses=len(errors), code=programs, visits=visits,
                           witnesses=[[r.domain, r.key] for r in errors[:5]]))
        if not errors or len(lesson) == len(pool):
            entry["rounds"] = rounds
            return entry
        include = {id(r) for r in lesson + errors}
        # After one targeted correction allow a final attempt with every
        # available discovery case. Do not iterate on evaluation failures.
        lesson = (pool if len(rounds) == 2 or len(include) == len(lesson)
                  else [r for r in pool if id(r) in include])


def score(study, rows, entry, scenes, training):
    # Score the frozen procedures with Python sets instead of worker bit masks.
    train = evaluate(study, graphs(entry), training, scenes)
    test = evaluate(study, graphs(entry), rows, scenes)
    initial = evaluate(study, entry["rounds"][0]["code"], rows, scenes)
    cold = evaluate(study, graphs(entry, "cold"), rows, scenes)
    results = []
    for i, candidate in enumerate(entry["proposals"]):
        results.append(dict(goal=study.goals[i], train=train[i], selected=test[i], initial=initial[i],
                            cold_test=cold[i], **candidate))
    return results


def totals(methods):
    rows = [m for fold in methods for section in fold["tests"].values() for m in section]
    return dict(n=sum(m["selected"]["n"] for m in rows),
                matches=sum(m["selected"]["matches"] for m in rows),
                initial_matches=sum(m["initial"]["matches"] for m in rows),
                cold_matches=sum(m["cold_test"]["matches"] for m in rows),
                composed=sum(m["preferred"] == "warm" for m in rows),
                visits=sum(r["visits"] for f in methods for group in f["rounds"].values() for r in group),
                procedures=len(rows))


def describe_domains(catalog, studies, split, methods, scenes):
    table = []
    for row in studies["outcomes"].rows:
        d = row.domain
        fold = methods[split[row.group]]
        codes = fold["code"]
        sets = [scenes[id(row.scene)].run(graph, row.start) for graph in codes["outcomes"]]
        resources = [r for r in studies["lineage"].rows if r.domain == d]
        lineage = evaluate(studies["lineage"], codes["lineage"], resources, scenes)
        counts = [len(v) for v in sets]
        matches = sum(test["matches"] for test in lineage)
        table.append(dict(domain=d, name=catalog[d]["name"], fold=fold["number"],
                          gains=counts[0], losses=counts[1], ties=counts[2], tradeoff=bool(sets[3]),
                          pair_matches=sum(a == set(b) for a, b in zip(sets, row.answers)),
                          meter_matches=matches, meters=len(resources), meter_tests=3 * len(resources)))
    return table


def study_project(s, raw):
    control.checkpoint("Checking the source evidence")
    native = not raw.strip()
    history, identifiers, library = [], [], []
    if native:
        studies, catalog, sources = receipts()
        split = folds(catalog)
        target = "30 recorded domains"
    else:
        study, identifiers = collection(raw)
        studies, catalog, sources = {"custom": study}, {}, {}
        split = folds({r.group: {"kernel": r.group} for r in study.rows})
        target = ", ".join(study.goals)
    schemas = {k: st.signature for k, st in studies.items()}
    scope = digest(["reason", schemas])
    meta, previous = prior_study(s, scope)
    active = s.active(scope)
    revision = version()
    if native and previous and previous["sources"] == sources and previous["version"] == revision:
        need(meta["valid"], "This panel was withdrawn. Inspect its history or supply new evidence.")
        return previous, True
    if not native and previous:
        need(not set(identifiers).intersection(previous["case_ids"]), "Previously scored input in this project.")
        identifiers.extend(previous["case_ids"])
        if meta["valid"] or active:
            history = prior_examples(s, previous if meta["valid"] else active)
            need(not set(split).intersection(r.group for r in history), "Supply new source groups.")
            need(len(history) + len(study.rows) <= 384, "Project capacity reached for this schema.")
            library = library_for(active)
    s.begin("reason", target=target, scope=scope, version=revision, budget=BUDGET)
    all_rows = history + [r for st in studies.values() for r in st.rows]
    scenes = {}
    for row in all_rows:
        if id(row.scene) not in scenes:
            scenes[id(row.scene)] = Scene(row.scene)
    corpus = [] if native else [asdict(r) for r in all_rows]
    if not native:
        s.event("corpus", examples=corpus)
    s.event("partition", groups=split, sources=sources, historical=len(history), library_hash=digest(library))
    sealed = []
    for index in range(4):
        results = {}
        for key, st in studies.items():
            control.checkpoint(f"Developing {key} procedures · fold {index + 1} of 4")
            training = [r for r in st.rows if split[r.group] != index]
            results[key] = refine(s, st, training, history, library, scenes)
        code = {key: graphs(arm) for key, arm in results.items()}
        stage = s.stage(dict(code=code, hash=digest(code)), None)
        s.event("sealed", fold=index + 1, proposals=digest(results), code=code,
                rounds={k: entry["rounds"] for k, entry in results.items()},
                packets={k: entry["packet_hash"] for k, entry in results.items()})
        sealed.append((results, stage))

    control.checkpoint("Independently checking the sealed procedures")
    methods, complete = [], True
    for index, (entries, stage) in enumerate(sealed):
        tests = {}
        for key, st in studies.items():
            control.checkpoint(f"Checking {key} · fold {index + 1} of 4")
            training = history + [r for r in st.rows if split[r.group] != index]
            withheld = [r for r in st.rows if split[r.group] == index]
            tests[key] = score(st, withheld, entries[key], scenes, training)
            for m in tests[key]:
                complete &= s.verify(m["train"]) and s.verify(m["selected"]) and m[m["preferred"]]["exact"]
        methods.append(dict(number=index + 1, tests=tests, rounds={k: e["rounds"] for k, e in entries.items()},
                            **stage["candidate"]))
        s.event("checked", fold=index + 1, score=digest(tests))

    # Reject tasks that provide no information about how to distinguish members.
    informative = all(any(r.answers[i] for r in st.rows) and
                      any(len(r.answers[i]) < r.scene[0] for r in st.rows)
                      for st in studies.values() for i in range(len(st.goals)))
    stats = totals(methods)
    state = s.maturity(complete, informative, stats["n"], True)
    domains = describe_domains(catalog, studies, split, methods, scenes) if native else []
    report = dict(type="reasoning", target=target, state=state, scope=scope, schemas=schemas, folds=methods,
                  budget=BUDGET, version=revision, sources=sources, case_ids=identifiers, score=stats,
                  split=split, history=len(history), reused=len(library), domains=domains,
                  informative=informative, corpus_hash=digest(corpus), catalog=catalog)
    if active and not native:
        old = [evaluate(study, fold["code"]["custom"], study.rows, scenes) for fold in active["folds"]]
        report["incumbent"] = dict(run=active["run"], failures=sum(m["difference"] > 0 for f in old for m in f))
    parents = [(previous if meta["valid"] else active)["run"]] if history else []
    control.checkpoint("Saving the evidence and decision")
    with s.commit(report, parents) as q:
        if active and (native or report["incumbent"]["failures"]):
            q("DELETE FROM bindings WHERE scope=?", (scope,))
            children = q("""SELECT child FROM links JOIN episodes ON child=run
                            WHERE parent=? AND kind='infer' AND valid=1""", (active["run"],)).fetchall()
            report["retired"] = [run for child, in children for run in s.invalidate(child)]
        if state == "trial":
            for _, stage in sealed:
                need(s.activate(stage, state) == stage["candidate"], "Activation mismatch.")
            q("INSERT OR REPLACE INTO bindings VALUES(?,?)", (scope, s.run))
    return report, False
