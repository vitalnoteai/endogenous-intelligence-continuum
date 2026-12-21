"""Use the research engine on local measurements, or inspect frozen research decisions."""
from contextlib import closing
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from pydantic import Field

from ..contracts import Result, Skill
from ..kit.engine import need
from .journal import Journal
from .sources import Project

STUDY = Path(__file__).resolve().parents[2]/"verification"/"p10"


class Discovery(Project):
    probe: str = Field("",max_length=48,title="Optional test input",
                       description="Enter a number to evaluate each approved formula in its range. "
                                   "Try 1 for all three. Leave blank for a CSV study.")
    csv_text: str = Field("", max_length=65536, title="Optional measurements",
                          description="Leave blank for the reviewed formulas. To start a new investigation, "
                                      "supply 72–512 rows with header x,y or x,y,w and positive weights. "
                                      "Use distinct positive inputs.",
                          json_schema_extra={"accept":".csv"})


def equations(nodes):
    names,rows = [],[]
    for i,(op,*args) in enumerate(nodes):
        if op=="x":
            names.append("x")
        elif op=="c":
            names.append(str(args[0]))
        else:
            a = names[args[0]]
            rhs = f"{op}({a})" if len(args)==1 else f"{a} {op} {names[args[1]]}"
            names.append("output" if i==len(nodes)-1 else f"v{i}")
            rows.append(dict(name=names[-1],expression=rhs))
    return rows


def empirical(text):
    from .discovery.proposals import propose, challenge
    from .discovery.graph import identity
    reader = csv.reader(io.StringIO(text.strip()))
    header = next(reader,[])
    need(header in (["x","y"],["x","y","w"]), "Expected x,y or x,y,w.")
    rows = []
    for row in reader:
        need(len(row)==len(header), "Each row must have the same columns.")
        try:
            x,y,w = [float(c) for c in (row if len(row)==3 else [*row,"1"])]
        except ValueError:
            raise ValueError("Use finite numeric columns.") from None
        need(1e-9<=x<=1e9 and 1e-9<=w<=1e9 and math.isfinite(y) and abs(y)<=1e9,
             "Use positive inputs and weights from 1e-9 to 1e9 and finite outcomes of magnitude at most 1e9.")
        rows.append([x,y,w])
    need(72<=len(rows)<=512 and len({r[0] for r in rows})==len(rows), "Use 72 to 512 distinct input values.")
    rows.sort()

    def packet(bins):
        sample = [row for i,row in enumerate(rows) if i%6 in bins]
        return dict(zip("xyw",map(list,zip(*sample))),limits=dict(ops=14,constants=6,unary=2))

    train,fit,rank,test = map(packet,((0,2,5),(1,),(3,),(4,)))
    hypothesis,ledger = propose(train,fit,rank)
    observed = challenge(hypothesis["nodes"],test)
    need(all(math.isfinite(observed[k]) for k in ("error","answer","single")), "Unstable on held-out inputs.")
    passed = observed["error"]<=hypothesis["predicted_upper"]
    return dict(title="Local measurements",status="prediction held" if passed else "prediction missed",
                reason="No independent review or originality check. This is an interpolation test.",
                attempts=len(ledger["search"]),hypothesis=hypothesis,measurements=rows,
                test_count=len(test["x"]),witness=observed,source=identity([train,fit,rank,test]),
                frontier=[dict(model=r["model"],error=r["evidence"]["error"]) for r in ledger["finalists"]])


def published(folder=STUDY):
    from .discovery.graph import cost
    from verification.p10.report import compute
    from cryptography.exceptions import InvalidSignature
    need((folder/"report.json").is_file(),"Review bundle unavailable. Supply a CSV to run a local study.")
    report = json.loads((folder/"report.json").read_bytes())
    try:
        need(compute(folder)==report,"The review summary changed. Reproduce the study.")
    except (InvalidSignature,KeyError,OSError) as exc:
        raise ValueError("The review evidence failed verification.") from exc
    nominations = json.loads((folder/"nominations.json").read_bytes())
    need(len(nominations)==len(report["trials"]), "Incomplete trial report.")
    items = []
    for n,r in zip(nominations,report["trials"],strict=True):
        raw = (folder/n["proposal"]).read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        need(sha==n["sha256"]==r["source"] and r["id"]==n["field"]+str(n["attempt"]),
             "The reviewed file changed. Run the full P10 replay.")
        hypothesis = json.loads(raw)
        need(cost(hypothesis["nodes"])==hypothesis["development"]["budget"], "Formula cost changed.")
        items.append(dict(**r,hypothesis=hypothesis))
    return items


def kernels():
    """Build binary64 callables from the verified graphs, once per study load."""
    return _kernels(published())


def _kernels(items):
    import numpy as np
    from .discovery.graph import evaluate
    limits = {"A":(.1,10.),"C":(-8.,8.),"E":(1e-4,2*math.pi)}
    def compile_graph(study):
        lo,hi = limits[study["id"][0]]
        graph = study["hypothesis"]["nodes"]
        def predict(x):
            data = np.asarray(x,dtype=np.float64)
            need(np.all((lo<=data)&(data<=hi)),f"Input outside [{lo}, {hi}].")
            return evaluate(graph,data)
        return predict
    return {s["id"]:compile_graph(s) for s in items if s["status"]=="accepted"}


def probe_items(items, value):
    from scipy.optimize import brentq
    from scipy.special import gammaincinv,ndtr
    x = float(value)
    need(math.isfinite(x),"Use a finite test input.")
    reference = {"A":lambda: gammaincinv(2*x,.5),"C":lambda: x*ndtr(x),
                 "E":lambda: brentq(lambda y:y*math.tanh(y)-x,x,x+2,xtol=1e-20)}
    available = _kernels(items)
    hits = 0
    for item in items:
        name = item["id"]
        if name not in available:
            continue
        try:
            approx = float(available[name](x))
        except ValueError:
            continue
        exact = float(reference[name[0]]())
        item["probe"] = dict(input=x,estimate=approx,reference=exact,absolute_error=abs(exact-approx))
        hits += 1
    need(hits,"The input is outside every approved range.")


def investigate(args):
    need(not (args.probe.strip() and args.csv_text.strip()),"Choose either a test input or measurements.")
    try:
        studies = [empirical(args.csv_text)] if args.csv_text.strip() else published()
        if args.probe.strip():
            probe_items(studies,args.probe)
    except ModuleNotFoundError:
        raise ValueError("Install the scientific dependencies from requirements-native.txt.") from None
    for s in studies:
        s["equations"] = equations(s["hypothesis"]["nodes"])
    if args.csv_text.strip():
        s = studies[0]
        summary = (f"EIC tried {s['attempts']} structures. The predicted error ceiling "
                   f"{'held' if s['status']=='prediction held' else 'failed'} on {s['test_count']} withheld rows.")
        state = s["status"]
    else:
        accepted = sum(s["status"]=="accepted" for s in studies)
        summary = (f"Two AI reviewers accepted {accepted} of {len(studies)} submitted formulas. "
                   "One further application stopped before submission.")
        state = "reviewed"
    with closing(Journal(args.project)) as journal:
        journal.begin("discovery",sources=[s["source"] for s in studies])
        for s in studies:
            journal.event("test-hypothesis",target=s["title"],model=s["hypothesis"]["model"],
                          predicted=s["hypothesis"]["predicted_upper"],result=s["status"],reason=s["reason"])
        data = dict(type="discovery",target="Numerical research" if state=="reviewed" else "Local measurements",
                    state=state,studies=studies)
        with journal.commit(data):
            pass
    return Result(summary=summary,data=data,sources=[s["source"] for s in studies],
                  limitations=["Empirical tests cover specific inputs and arithmetic budgets. "
                               "The review cannot establish universal novelty or an all-input bound."])


SKILLS = [Skill("eic.discover","Investigate a formula",
                "Inspect numerical research and failed tests, or fit and challenge a formula on new measurements.",
                ["Discover","Invent","Validate"],Discovery,investigate,persistent=True)]
