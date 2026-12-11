"""Resolve scoped executable mechanisms against authenticated kernels and their evidence."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
# ID, scope, operator, evidence, verifier, prerequisites, invariant, limitation, work unit
SPECS = [
    ("recovery_section","D02 D03 D04","mechanisms/reachability/section:backward",
     "mechanisms/reachability/results","mechanisms/reachability/section",["dispatch"],
     "minimum pre-step stock equals max(0, required close + release - usable spare charge)",
     "fixed demand suffix, given opening wear, immediate service, single continuous store","exact prefix and reverse scans"),
    ("projection","D01 D03 D04","mechanisms/reuse/study:solve","mechanisms/reuse/results","mechanisms/reuse/study",
     ["capacity"],"monotone grid, min and max answers equal or enumerate",
     "unguarded reuse fails when charging binds","plant evaluations and distinct designs"),
    ("dispatch","D02 D03 D04","matched_tests/reserve_dispatch/feasibility/boundary:continuous",
     "matched_tests/reserve_dispatch/feasibility/results","matched_tests/reserve_dispatch/feasibility/check",
     [],"R_next=R-release+efficiency*charge, B_next=decay*B+beta*release",
     "one store, no simultaneous release and charge, immediate service, nonnegative coefficients","one dispatch per interval"),
    ("capacity","D02 D03 D04","mechanisms/search:minimum","mechanisms/results","mechanisms/check",
     ["dispatch"],"every offered unit served, full closing stock and bounded wear at all four terminal checks",
     "gain is a required transformation, installation unverified","72 designs per profile and 24 paired traces"),
    ("carryover","D05","matched_tests/d05_frontier/frontier:certificate","matched_tests/d05_frontier/summary",
     "matched_tests/d05_frontier/check",[],"fresh flow, losses, draw, storage, spill, fixed closing floor",
     "required process rates have no hardware proof","annual reservoir balances"),
    ("prediction_ceiling","D06","matched_tests/d06_predictions/check:analyze","matched_tests/d06_predictions/certificate",
     "matched_tests/d06_predictions/check",[],"absolute MAE advantage <= mean absolute prediction difference",
     "same labels, grouped weights and frozen predictors only","102 paired predictions"),
    ("rack_slots","D14","cooling/dispatch:project","cooling/results","cooling/check",[],
     "sum of assigned work fixed under peak ceiling","eight interchangeable racks, temperature can increase","up to 65 slot bounds per interval"),
    ("string_headroom","D15","matched_tests/d15_transfer/redistribute:dispatch","matched_tests/d15_transfer/summary",
     "matched_tests/d15_transfer/check",[],"per-module charge, thermal and energy accounts",
     "voltage integration changes two feasibility conclusions","quarter-hour steps and string bisections"),
    ("equipment","D16","fab_balance/sizing:optimize","fab_balance/results","fab_balance/check",[],
     "n_i >= ceil(q / rate_i), common purchase, count and connected power ceilings",
     "nominal tool ceiling cannot certify disturbed yield","integer rate breakpoints"),
    ("carrier_return","D17","obligation_clearance/account:manufacturing","obligation_clearance/findings","obligation_clearance/account",
     [],"price the entire cohort through completion and account for carrier return",
     "carrier restoration remains open","cohorts and price cases"),
    ("clearance","D23","obligation_clearance/account:window","obligation_clearance/findings","obligation_clearance/account",
     [],"price completed, waiting and moving work through the common cutoff",
     "inventory restoration remains open","daily ledger and price cases"),
    ("freight","D21","freight/run:prioritize","freight/findings","freight/check",[],
     "offered = delivered + moving + waiting","earlier final clearance can worsen cutoff service","trains and days"),
    ("transfer_duty","D24","field_costs/d24_mechanism/check:overhead","field_costs/d24_mechanism/results",
     "field_costs/d24_mechanism/check",[],"duty divided by efficiency plus overhead","modeled efficiency, no plant qualification","hourly balances"),
    ("calendar","D25","water_timing/transfer/schedule:schedule","water_timing/transfer/results","water_timing/transfer/check",
     [],"0 <= withdrawal <= cap, sum planned depths = opening budget","early termination can change applied volume","110 decisions, seven prior weather days"),
    ("settlement","D30","causal_followup/d30_timing/run:plan_batch","causal_followup/d30_timing/findings",
     "causal_followup/d30_timing/check",[],"preserve funded balances and obligations","rejected on delay and available cash","instruction intervals")
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build():
    inventory = json.loads((ROOT/"source_inventory/inventory.json").read_bytes())
    kernels = {r["domain_id"]:r["kernel_sha256"] for r in inventory["domains"]}
    result = {}
    for name,domains,source,receipt,verify,deps,rule,limit,unit in SPECS:
        module,fn = source.split(":")
        path = ROOT/(module+".py")
        node, = [x for x in ast.parse(path.read_bytes()).body if isinstance(x,ast.FunctionDef) and x.name==fn]
        verifier = verify+".py"
        evidence = receipt+".json"
        result[name] = dict(domains=domains.split(),source=module+".py",symbol=fn,arguments=ast.unparse(node.args),
                            source_sha256=sha(path),verifier=verifier,verifier_sha256=sha(ROOT/verifier),
                            kernels={d:kernels[d] for d in domains.split()},requires=deps,invariant=rule,
                            limit=limit,work_unit=unit,evidence=evidence,evidence_sha256=sha(ROOT/evidence),
                            stage="development",admitted=False)
    for key in result:
        order(key,result,())
    return result


def order(name,items,stack):
    if name in stack:
        raise ValueError("Dependency cycle")
    row = items[name]
    return [v for k in row["requires"] for v in order(k,items,(*stack,name))]+[name]


def resolve(items,name,domain,stage):
    op = items[name]
    if domain not in op["domains"] or stage!=op["stage"]:
        raise ValueError("Unsupported domain or evidence partition")
    return list(dict.fromkeys(order(name,items,())))


if __name__=="__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--write",action="store_true")
    ap.add_argument("--verify",nargs=2,metavar=("NAME","DOMAIN"))
    args = ap.parse_args()
    items = build()
    target = HERE/"registry.json"
    if args.write:
        target.write_bytes((json.dumps(items,indent=2)+"\n").encode())
    if items!=json.loads(target.read_bytes()):
        raise ValueError("Stale mechanism registry")
    for name,op in items.items():
        for domain in op["domains"]:
            resolve(items,name,domain,"development")
            for d,stage in [(domain,"final"),("D00","development")]:
                try:
                    resolve(items,name,d,stage)
                except ValueError:
                    continue
                raise ValueError("Scope incorrectly accepted")
    if args.verify:
        for name in resolve(items,*args.verify,"development"):
            path = ROOT/items[name]["verifier"]
            subprocess.run([sys.executable,"-B",str(path)],cwd=path.parent,check=True)
    print(len(items),"development mechanisms, no promotion")
