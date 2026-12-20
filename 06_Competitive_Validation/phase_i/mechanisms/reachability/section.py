"""Conditional C1.0 accessibility and restoration sections for a one-store model."""
import argparse
from collections import Counter
from fractions import Fraction as F
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from search import cases, plant

HERE = Path(__file__).resolve().parent


def backward(system, initial, start, recovery):
    demands,K,M,G,eta,decay,beta,lam,limit = system
    wear = initial
    flows = []
    for t in range(start,36):
        demand,source = demands[t]
        gap = demand-max(0,source-lam*wear)
        release = max(0,gap)
        if release>M:
            return None
        wear = decay*wear+beta*release
        if recovery and t>=32 and lam*wear>limit:
            return None
        flows.append((t,release,eta*min(G,max(0,-gap))))
    required = F(0)
    for t,release,inflow in reversed(flows):
        if recovery and t>=32:
            required=K
        required=max(F(0),required+release-inflow)
        if required>K:
            return None
    return required


def forward(system, initial, start, recovery, stock):
    demands,K,M,G,eta,decay,beta,lam,limit = system
    wear = initial
    for t in range(start,36):
        work,supply = demands[t]
        available = max(0,supply-lam*wear)
        direct = min(work,available)
        withdrawn = min(stock,M,work-direct)
        if direct+withdrawn<work:
            return False
        stored = min(K-stock,eta*G,eta*(available-direct))
        stock += stored-withdrawn
        wear = wear*decay+beta*withdrawn
        if recovery and t>=32 and (stock!=K or lam*wear>limit):
            return False
    return True


def sections():
    rows = []
    counts = {}
    for case in cases():
        for scope in ("critical","both"):
            stream = case["inputs"]
            if scope=="critical":
                stream = [[c,0,f] for c,_,f in stream]
            system = plant(dict(case,inputs=stream),(0,0,0,1,1),True)
            K = system[1]
            domain = case["domain"]
            stats = counts.setdefault(domain+"_"+scope,Counter())
            for start,loss in itertools.product(range(33),(0,4,8)):
                initial = F(case["profile"]["capacity"])*loss/100/system[-2]
                thresholds = []
                for recovery in (False,True):
                    threshold = backward(system,initial,start,recovery)
                    if threshold is None:
                        if forward(system,initial,start,recovery,K):
                            raise ValueError("False infeasibility")
                    elif (not forward(system,initial,start,recovery,threshold)
                          or (threshold>0 and forward(system,initial,start,recovery,threshold*F(999999,1000000)))):
                        raise ValueError("Threshold not tight")
                    thresholds.append(threshold)
                s,r = thresholds
                if r is not None and (s is None or r<s):
                    raise ValueError("Recovery cannot enlarge access")
                label = ("inaccessible" if s is None else "no_restoration" if r is None else
                         "more_stock_for_recovery" if r>s else "same_minimum")
                stats[label]+=1
                if start==loss==0:
                    stats["original_"+label]+=1
                rows.append([domain,case["seed"],scope,start,loss,*[str(q) if q is not None else None for q in thresholds]])
    if len(rows)!=14256:
        raise ValueError("Section count")
    return rows,counts


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    rows,counts = sections()
    payload = json.dumps(rows,separators=(",",":")).encode()
    summary = dict(columns=["domain","seed","scope","start","opening_capacity_loss_pct","S_minimum","SR_minimum"],
                   rows=len(rows),payload_sha256=hashlib.sha256(payload).hexdigest(),counts=counts,
                   protocol_sha256=hashlib.sha256((HERE/"protocol.json").read_bytes()).hexdigest(),
                   continuous_stability_B="unidentified")
    data = HERE/"sections.json.gz"
    report = HERE/"results.json"
    if parser.parse_args().write:
        data.write_bytes(gzip.compress(payload,mtime=0))
        report.write_bytes((json.dumps(summary,indent=2)+"\n").encode())
    if gzip.decompress(data.read_bytes())!=payload or json.loads(report.read_bytes())!=summary:
        raise ValueError("Reachability differs")
    print(json.dumps(counts))
