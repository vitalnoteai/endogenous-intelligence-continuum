"""An observation-driven loop. No world, generator or scoring code enters the worker."""
import json
import math
import subprocess
import sys
import tempfile
import time
from hashlib import sha256
from pathlib import Path

from ..kit.engine import digest, js, need, op
from . import control, reflection, synthesis as language

WORKER = Path(language.__file__)
DEFAULT = list(language.OPS)


def search(rows, limits, order=DEFAULT, macros=()):
    message = dict(rows=rows, order=order, macros=macros, **limits)
    with tempfile.TemporaryDirectory() as tmp:
        worker = Path(tmp, "synthesis.py")
        worker.write_bytes(WORKER.read_bytes())
        try:
            process = subprocess.run([sys.executable, "-I", "-S", "-B", str(worker)],
                                     input=js(message), cwd=tmp, capture_output=True,
                                     text=True, timeout=15)
        except subprocess.TimeoutExpired:
            raise ValueError("Search timed out. Reduce graph size or the visit budget.") from None
        need(process.returncode == 0, "Synthesis stopped without a valid submission.")
        result = json.loads(process.stdout)
    need(result["visits"] <= limits["budget"], "Visit budget exceeded.")
    return result


def summarize(fit):
    return {k: v for k, v in fit.items() if k not in ("rivals", "program")}


@op(40)
def strategy(system, width):
    # Reuse only the exact order and fragments that earned the last preference.
    for row in system.db.db.execute("SELECT run FROM episodes WHERE kind='learn' AND valid=1 ORDER BY seq DESC LIMIT 50"):
        report = system.record(row[0])[1]
        decision = report["comparison"]
        if decision and report["program"]["width"] == width:
            if decision["decision"] == "prefer learned order" and all(
                    system.record(key, history=True)[0]["valid"] for key in decision["sources"]):
                review = report.get("review")
                study = reflection.active_study(system)
                if (review and review["method"]) != (study and study["run"]):
                    break  # Repeat the paired assessment under the current reviewer.
                parents = [report["run"], *decision["sources"]]
                if study:
                    parents.append(study["run"])
                return decision["order"], decision["fragments"], True, list(dict.fromkeys(parents))
            break
    library = [r for r in system.library() if r["program"]["width"] == width]
    codes = [code for r in library for _, code in r["program"]["terms"] if len(code) > 1]
    fragments = [list(c) for c in dict.fromkeys(map(tuple, codes))][:12]
    order = system.propose(DEFAULT, codes)
    # A strategy can earn priority only after shadow evaluation on another
    # task. It cannot change the language, permissions, score or budget.
    return order, fragments, False, [r["run"] for r in library if any(len(t[1]) > 1 for t in r["program"]["terms"])]


def pending(system, scope):
    revisions = system.db.db.execute(
        "SELECT run FROM episodes WHERE kind IN ('outcome','revision') AND valid=1 ORDER BY seq DESC LIMIT 50")
    for (run,) in revisions:
        record = system.record(run)[1]
        replacement = record.get("replacement")
        if replacement and replacement.get("scope") == scope:
            return run, replacement["program"]
    return None, None


def split(points, temporal):
    ids = list(range(len(points)))
    if not temporal:
        # Labels and names never influence partition membership.
        ids.sort(key=lambda i: digest(points[i]))
    cutoff = len(ids) // 4
    test = ids[-cutoff:]
    n = min(len(ids) - cutoff, max(12, len(ids) // 2))
    return ids[:n], ids[n:-cutoff], test


@op(21)
def probe(system, fit, points, pool, observed):
    """Use model disagreement, then coverage, to break accidental agreements."""
    contenders = [fit["program"], *fit["rivals"]]
    spans = [max(c) - min(c) or 1 for c in zip(*(points[i] for i in pool))]

    def rank(i):
        y = [language.predict(p, points[i]) for p in contenders]
        distance = min(sum(((u - v) / scale) ** 2 for u, v, scale in zip(x, points[i], spans))
                       for x, _ in observed)
        return max(y) - min(y), distance, i, y

    gap, distance, i, estimates = max(map(rank, pool))
    return i, dict(disagreement=gap, distance=distance, predictions=estimates)


def audit(program, x):
    """Cross-check the postfix interpreter by independently walking each tree backwards."""
    def evaluate(tokens):
        token = next(tokens)
        if type(token) is int:
            return x[token]
        b, a = evaluate(tokens), evaluate(tokens)
        return {"+": a+b, "-": a-b, "*": a*b, "min": min(a, b), "max": max(a, b)}[token]

    values = []
    for multiplier, code in program["terms"]:
        tokens = reversed(code)
        values.append(multiplier * evaluate(tokens))
        need(next(tokens, None) is None, "Unconsumed graph.")
    prediction = program["bias"] + math.fsum(values)
    for op, edge in program.get("readout", ()):
        need(op in ("min", "max"), "Invalid output transformation.")
        if (op == "min" and prediction > edge) or (op == "max" and prediction < edge):
            prediction = edge
    need(prediction == language.predict(program, x), "Independent interpreter mismatch.")
    return prediction


def assessment(program, examples, tolerance):
    errors = [abs(audit(program, x) - y) for x, y in examples]
    return dict(n=len(errors), matches=sum(e <= tolerance for e in errors),
                max_error=max(errors), mean_error=math.fsum(errors) / len(errors))


@op(38)
def verify_submission(system, artifact, withheld, tolerance):
    program = artifact["code"]
    need(artifact["hash"] == digest(program), "Changed submission.")
    score = assessment(program, withheld, tolerance)
    # Check portability under reordered inputs, distinct from generalization
    # to new tasks. Reference-kit transfer requires this check to be exact.
    permutation = list(reversed(range(program["width"])))
    remapped = dict(program, terms=[[v, system.remap(code, permutation)] for v, code in program["terms"]])
    hits = sum(audit(remapped, x[::-1]) == audit(program, x) for x, _ in withheld)
    return dict(**score, transfer_n=len(withheld), transfer_hits=hits)


def acquire(system, schema, points, measure, source, limits, probes, selection=None):
    """The caller owns the outcome channel. Only requested values are revealed."""
    control.checkpoint("Checking observations")
    scope = digest(schema)
    need(24 <= len(points) <= 256, "Use 24–256 complete, distinct feature vectors after lagging.")
    need(len(set(map(tuple, points))) == len(points), "Repeated inputs may leak across evaluation partitions.")
    train, pool, test = split(points, schema["lags"])
    # Check before exposing a duplicate set to the evaluator, then check again at commit.
    if any(system.db.db.execute("SELECT 1 FROM exposures WHERE scope=? AND point=?",
                                (scope, digest(x))).fetchone() for x in points):
        raise ValueError("Previously submitted input in this scope. Use fresh observations or inspect history.")
    width = len(points[0])
    system.begin("learn", schema=schema, source=source, limits=limits, probes=probes, selection=selection,
                 operators=DEFAULT, synthesis_sha256=sha256(WORKER.read_bytes()).hexdigest())
    tolerance = limits["tolerance"]
    prior = system.active(scope)
    order, fragments, enabled, influences = strategy(system, width)
    default = dict(version=language.VERSION, width=width, bias=0, terms=[[1, [0]]])
    revision, shadow_candidate = pending(system, scope) if not prior else (None, None)
    incumbent = prior["program"] if prior else shadow_candidate or default
    system.event("partition", train=train, pool=pool, test=test, inputs=points, prior=incumbent)
    rows = [(points[i], measure(i)) for i in train]
    sample = [dict(id=i, x=x, y=y) for i, (x, y) in zip(train, rows)]
    pages = system.repack(system.context(sample, 4096, 512, 512))
    rows = []
    for page in pages:
        columns = system.recode(page)
        rows.extend(zip(columns["x"], columns["y"]))
    system.event("observations", rows=sample)
    errors = [dict(error=y - language.predict(incumbent, x)) for x, y in rows
              if abs(y - language.predict(incumbent, x)) > tolerance]
    question = system.question(errors, schema["target"], dict(observed=len(rows), missing=len(pool)))
    route = system.route([], question, True, len(rows))
    system.event("decision", route=route, question=question, prior_error=language.loss(incumbent, rows))
    # An unqualified default is always challenged, even if the first examples happen to fit.
    attempts, acquired, comparison = [], [], None
    reuse = (prior is not None or revision is not None) and route == "reuse"
    guided = bool(fragments and enabled)

    @op(8)
    def run_search(system, use_history):
        control.checkpoint("Testing candidate programs")
        started = time.monotonic()
        system.event("search-start", guided=use_history, order=order if use_history else DEFAULT,
                     fragments=fragments if use_history else [], observations=len(rows))
        fit = search(rows, limits, order if use_history else DEFAULT, fragments if use_history else ())
        attempts.append(dict(guided=use_history, observations=len(rows), **summarize(fit),
                             elapsed_ms=round((time.monotonic()-started)*1000, 2)))
        system.event("search", **attempts[-1], graph=fit["program"])
        return fit

    if reuse:
        fit = dict(program=incumbent, rivals=[], visits=0, projections=0)
    else:
        fit = run_search(system, guided)
    for _ in range(min(probes, len(pool))):
        control.checkpoint("Selecting a measurement")
        i, details = probe(system, fit, points, pool, rows)
        # One fresh challenge protects an apparent match. Stop when the
        # candidates agree or the objective is already irreducible on this pool.
        if acquired and details["disagreement"] <= tolerance:
            break
        system.event("probe-request", index=i, x=points[i], **details)
        y = measure(i)
        system.event("probe-response", index=i, value=y)
        rows.append((points[i], y))
        pool.remove(i)
        acquired.append(dict(index=i, observed=y, **details))
        if abs(details["predictions"][0] - y) > tolerance:
            reuse = False
            fit = run_search(system, guided)

    # Equalize the final observation sets for the two arms. A shadow score
    # cannot rescue the submitted graph on this evaluation.
    shadow = None
    if not reuse and fragments:
        if attempts[-1]["observations"] != len(rows):
            fit = run_search(system, guided)
        shadow = run_search(system, not guided)
    control.checkpoint("Verifying the selected method")
    program = fit["program"]
    artifact = dict(code=program, hash=digest(program))
    stage = system.stage(artifact, prior["program"] if prior else None)
    system.event("sealed", candidate=artifact, shadow=shadow and shadow["program"],
                 forecasts=[language.predict(program, points[i]) for i in test])
    withheld = [(points[i], measure(i)) for i in test]
    score = verify_submission(system, artifact, withheld, tolerance)
    baseline = assessment(incumbent, withheld, tolerance)
    within = language.loss(program, rows) <= tolerance
    portable = score["transfer_n"] == score["transfer_hits"]
    state = system.maturity(system.verify(score) and within, portable, len(rows), True)
    accepted = system.activate(stage, state)
    if shadow:
        other = assessment(shadow["program"], withheld, tolerance)
        def arm(model, metrics):
            return dict(**metrics, visits=model["visits"], projections=model["projections"],
                        train_error=language.loss(model["program"], rows))
        current, alternative = arm(fit, score), arm(shadow, other)
        learned, plain = (current, alternative) if guided else (alternative, current)
        faster = (learned["visits"] + learned["projections"] < plain["visits"] + plain["projections"])
        improved = faster and state == "trial" and max(learned["max_error"], learned["train_error"]) <= tolerance
        comparison = dict(learned=learned, unguided=plain, used_history=guided, order=order, sources=influences,
                          fragments=fragments, decision="prefer learned order" if improved else "restore default")
    result = dict(schema=schema, scope=scope, source=source, limits=limits, program=program,
                  program_sha256=artifact["hash"], prior=prior and prior["run"],
                  state=state, route=("recheck" if revision else "reuse") if reuse else "construct",
                  revision_source=revision, observations=len(rows),
                  probes=acquired, attempts=attempts, comparison=comparison, score=score,
                  baseline=baseline, training_error=language.loss(program, rows),
                  observed_span=max(y for _, y in withheld) - min(y for _, y in withheld),
                  question=question, context_pages=len(pages), selection=selection,
                  envelope=[[min(c), max(c)] for c in zip(*(x for x, y in rows + withheld))])
    review = reflection.review(system, baseline, score, comparison)
    if review:
        result["review"] = review
    system.event("evaluation", rows=[dict(id=i, x=x, y=y) for i, (x, y) in zip(test, withheld)],
                 score=score, baseline=baseline)
    # Results refer to every method that contributed to the proposed graph.
    # A certificate for a rejected graph never confers execution rights.
    parents = ([prior["run"] if prior else revision] if reuse else influences if guided else [])
    if selection and selection.get("pilot"):
        parents = [*parents, selection["pilot"]]
    with system.commit(result, parents) as q:
        control.checkpoint("Saving the evidence")
        system.claim(scope, points)
        if state == "trial" and accepted == artifact:
            q("INSERT OR REPLACE INTO bindings VALUES(?,?)", (scope, system.run))
        elif prior and (not system.verify(baseline) or language.loss(incumbent, rows) > tolerance):
            result["withdrawn"] = system.invalidate(prior["run"])
    control.checkpoint("Trial recorded", committed=True)
    return result
