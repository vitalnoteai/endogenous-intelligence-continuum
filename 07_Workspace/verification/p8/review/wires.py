"""Independent worker inputs, receipt chain and simulator pricing."""
import ast
import hashlib
from pathlib import Path
import history
import laws
import score

IMAGE = "python@sha256:5e59aae31ff0e87511226be8e2b94d78c58f05216efda3b07dbbed938ec8583b"
require = laws.check
encode = lambda data: laws.canonical(data)+b"\n"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(tree):
    return encode(tree)[:-1]


def digest(tree):
    return sha(canonical(tree))


def kernel(root):
    path = root/"bridge"/"continuum"
    sequence = ["import json,hashlib,sys,resource,os", "from functools import lru_cache",
                "from math import isfinite", "from pathlib import Path"]
    for name, included in [
        ("../kit/engine", {"js", "digest", "need"}),
        ("language/induction", {"LABELS", "encode"}),
        ("investigation", {"design", "investigate"}),
        ("representations", None), ("gaps", None), ("procedures", None),
        ("construction", None), ("diagnosis", None), ("generations", None), ("campaigns", None)]:
        nodes = ast.parse((path/(name+".py")).read_bytes()).body
        for node in nodes:
            if isinstance(node, ast.ImportFrom) and node.level:
                continue
            key = node.targets[0].id if isinstance(node, ast.Assign) else getattr(node, "name", None)
            if included is None or key in included:
                sequence.append(ast.unparse(node))
    return "\n".join(sequence)


def worker(m, code, entry, batch, answers):
    require(m["stage"] == entry and m["image"] == IMAGE and m["kernel"] == sha(code.encode()), "runtime")
    require(m["network"] == ["lo"] and m["uid"] == 65534 and m["cores"] == "100000 100000"
            and m["memory"] == 384*1024**2, "worker isolation declarations")
    require(0 < m["rss_kib"] <= 384*1024 and 0 < m["cpu_us"] <= 120_000_000
            and 0 < m["host_us"] <= 150_000_000, "meter limit")
    frame = canonical(dict(entry=entry, code=code, jobs=batch))
    require(len(frame) == m["sent"] <= 32_000_000 and sha(frame) == m["wire"], "input wire mismatch")
    metered = {k:m[k] for k in ("cpu_us","rss_kib","uid","cores","memory","network")}
    response = encode(dict(data=answers, meter=metered))
    require(len(response) == m["received"] <= 64_000_000 and m["response"] == digest(answers),
            "worker response mismatch")





def stamp(path):
    return sha(path.read_bytes())


class Wires:
    def __init__(self,workspace,source,root,prev,seal,dev,jobs,records,tasks):
        code = kernel(workspace)
        self.root, self.code = root, code
        g = seal["generation"]
        self.records = records
        names = ("start.json","development.json.gz","seal.json","held.json","interruption.json",
                 "recovery.json","queue.json","meters.json","records.json.gz")
        history.same(score.load(root/"complete.json"),{p:stamp(root/p) for p in names},"manifest")
        require(not (root/"hold.json").exists(),"hold receipt")
        origin = dict(generation=g, prior=stamp(prev/"decision.json") if prev else None,
                      author=stamp(source/"author.py"),kernel=sha(code.encode()), image=IMAGE,
                      trial=stamp(workspace/"verification/p8/trial.py"),
                      store=stamp(workspace/"bridge/continuum/campaign_store.py"))
        history.same(score.load(root/"start.json"),origin,"start")
        self.head = digest(origin)
        self.seal = stamp(root/"seal.json")
        history.same(score.load(root/"development.json.gz"),dev,"development population")
        history.same(score.load(root/"held.json"),dict(sha256=digest(tasks),count=11520,seal=self.seal),
                     "held population")
        self.chain = []
        self.meters = score.load(root/"meters.json")
        require(len(self.meters) == 21+int(g==1),"response count")
        if g == 1:
            self.call("universal",[{}],[history.universal()])
        for phase in ("proposal","validation","audit"):
            replies = [seal["domains"][f][phase] for f in laws.FAMILIES]
            self.call("induce" if phase=="proposal" else "examine", jobs[phase],replies)
        self.inputs = {k:[] for k in score.ARMS}
        self.outputs = {k:[] for k in score.ARMS}
        self.batch = 0

    def call(self, stage, jobs, result):
        i = len(self.chain)
        claim = dict(sequence=i,stage=stage,jobs=digest(jobs),previous=self.head)
        meter = self.meters[i]
        worker(meter,self.code,stage,jobs,result)
        receipt = digest([digest(claim),result,meter])
        self.chain.append(dict(claim,receipt=receipt))
        self.head = digest(self.chain[-1])

    def submit(self, arm, job, result):
        self.inputs[arm].append(job)
        self.outputs[arm].append(result)
        if arm==score.ARMS[-1] and len(self.inputs[arm]) == 1920:
            for name in score.ARMS:
                require(len(self.inputs[name]) == len(self.outputs[name]) == 1920,"batch size")
                self.call("submit",self.inputs[name],self.outputs[name])
                self.inputs[name].clear()
                self.outputs[name].clear()
            self.batch += 1
            if self.batch == 2:
                cut = dict(head=self.head,committed=len(self.chain),batch=2,records=digest(self.records[:3840]),
                           held=stamp(self.root/"held.json"),seal=self.seal)
                history.same(score.load(self.root/"interruption.json"),cut,"interruption mismatch")
                history.same(score.load(self.root/"recovery.json"),dict(cut,reused=len(self.chain)),
                             "lost or duplicated work")

    def finish(self):
        require(len(self.chain) == len(self.meters) and self.batch == 6,"partial queue")
        queue = dict(events=self.chain,head=self.head,committed=len(self.chain))
        history.same(score.load(self.root/"queue.json"),queue,"final queue")

    def report(self):
        return dict(calls=len(self.meters),reused=len(self.meters)-12,final_head=self.head,
                    wall_worker_us=sum(m["host_us"] for m in self.meters),
                    cpu_worker_us=sum(m["cpu_us"] for m in self.meters),
                    peak_worker_kib=max(m["rss_kib"] for m in self.meters))

