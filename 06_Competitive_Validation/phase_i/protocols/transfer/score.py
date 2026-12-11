"""Score deidentified block receipts. This process has no agent or task-loading interface."""

import argparse
from collections import Counter
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import statistics

BASE = {"persist", "reset", "no_retrieval", "no_promotion"}
METERS = ("compute_hours", "elapsed_minutes", "human_minutes", "cost_currency_units", "peak_memory_gib")
HASH = re.compile(r"[0-9a-f]{64}")
FAMILYWISE_ALPHA = Fraction(1,20)


def require(ok, text):
    if not ok:
        raise ValueError(text)


def sha_ref(ref):
    require(isinstance(ref,str) and HASH.fullmatch(ref), "Expected an opaque SHA-256 commitment")


def finite(n):
    return isinstance(n,(int,float)) and not isinstance(n,bool) and math.isfinite(n)


def probability(n, k):
    return Fraction(math.comb(n,k), 2**n)


def paired(effects, margin, alpha):
    ordered = sorted(effects)
    n = len(ordered)
    # Each tail error at rank k is bounded by P[Bin(n,1/2) < k].
    # Rank zero denotes an unbounded tail; never substitute a sample extreme.
    tail = Fraction()
    one_sided_rank = two_sided_rank = 0
    for i in range(n):
        tail += probability(n,i)
        if tail > alpha:
            break
        one_sided_rank = i+1
        if tail <= alpha/2:
            two_sided_rank = i+1
    lower = ordered[two_sided_rank-1] if two_sided_rank else None
    upper = ordered[n-two_sided_rank] if two_sided_rank else None
    output = {"scored_blocks":n, "median":statistics.median(ordered) if n else None,
              "one_sided_median_lower_bound":ordered[one_sided_rank-1] if one_sided_rank else None,
              "two_sided_median_interval":{"lower":lower,"upper":upper,"order_statistic_rank":two_sided_rank,
                                           "bounded":bool(two_sided_rank),"per_tail_alpha":float(alpha/2)},
              "margin":margin, "wins_above_margin":None, "ties_at_margin":None, "exact_one_sided_p":None,
              "directional_sign_test_passed":None, "numeric_criterion":"UNKNOWN"}
    if n and margin is not None:
        wins = sum(x>margin for x in ordered)
        p = sum((probability(n,i) for i in range(wins,n+1)),Fraction())
        output.update(wins_above_margin=wins,ties_at_margin=ordered.count(margin),exact_one_sided_p=float(p),
                      directional_sign_test_passed=p<=alpha,
                      numeric_criterion="MET" if lower is not None and lower>margin and p<=alpha else "NOT_ESTABLISHED")
    return output


def select_arms(profile):
    arms = profile["initial_state_commitments"]
    require(BASE < set(arms) and all(a.startswith("external_") for a in set(arms)-BASE), "Missing D01 arm or external comparison")
    for h in arms.values():
        sha_ref(h)
    require(arms["persist"] == arms["no_retrieval"], "Retrieval ablation must start at persistent checkpoint")
    require(profile["declared_pretraining_state"] == arms["reset"], "Reset did not restore declared initial state")
    for name in ("evaluation_mode_commitments","training_mode_commitments"):
        require(set(profile[name])==set(arms), "Missing frozen evaluation/training mode")
        for h in profile[name].values():
            sha_ref(h)
    train=profile["training_mode_commitments"]
    require(train["persist"]==train["reset"]==train["no_retrieval"] and train["persist"]!=train["no_promotion"],
            "Training or promotion ablation differs from declared design")
    require(profile["evaluation_mode_commitments"]["persist"] != profile["evaluation_mode_commitments"]["no_retrieval"],
            "Retrieval ablation needs a distinct frozen evaluation mode")
    return sorted(arms)


def check_profile(p):
    arms = select_arms(p)
    require(p["mode"] in ("synthetic_control","deidentified_receipts"), "Unsupported receipt mode")
    for k in ("build_manifest","escrow_roster","blinded_verifier","public_information","resource_policy","training_cost_ledger","adjudication_policy"):
        sha_ref(p["commitments"][k])
    require(finite(p["alpha"]) and Fraction(str(p["alpha"]))==FAMILYWISE_ALPHA, "Familywise two-sided 95% coverage requires alpha 0.05")
    fams = p["families"]
    require(isinstance(fams,dict) and fams, "No declared evaluation families")
    adjusted = FAMILYWISE_ALPHA/(len(fams)*(len(arms)-1))
    seen = set()
    for group in fams.values():
        require(type(group["direction"]) is int and group["direction"] in (-1,1) and isinstance(group["native_unit"],str) and bool(group["native_unit"].strip()), "Unspecified native quantity")
        require(group["stratum"] in ("new_problem_known_domain","held_back_technical_domain"), "Unknown transfer stratum")
        require(group["blocks"] and len(group["blocks"])==len(set(group["blocks"])), "Duplicate/empty block roster")
        for item in group["blocks"]:
            sha_ref(item)
            require(item not in seen, "Independent block reused across families")
            seen.add(item)
        require(set(group["margins"])==set(arms)-{"persist"}, "Missing contrast")
        require(all(m is None or (finite(m) and m>=0) for m in group["margins"].values()), "Invalid practical margin")
        cc, fc = group["min_competence_fraction"], group["max_critical_failures"]
        require(cc is None or finite(cc) and 0<=cc<=1, "Invalid competence requirement")
        require(fc is None or type(fc) is int and fc>=0, "Invalid critical-failure ceiling")
        require(set(group["per_block_meter_caps"])==set(METERS), "Resource meter scope differs")
        require(all(v is None or finite(v) and v>=0 for v in group["per_block_meter_caps"].values()), "Invalid resource cap")
    return arms,adjusted


def check_records(profile, records, arms):
    pairs = {}
    for r in records:
        fam, block, arm = r["family"], r["block_commitment"], r["arm"]
        require(fam in profile["families"] and block in profile["families"][fam]["blocks"] and arm in arms, "Undeclared family, block or arm")
        key = fam,block,arm
        require(key not in pairs, "Duplicate execution receipt")
        require(r["training_mode_commitment"]==profile["training_mode_commitments"][arm] and
                r["initial_state_commitment"]==profile["initial_state_commitments"][arm] and
                r["evaluation_mode_commitment"]==profile["evaluation_mode_commitments"][arm], "Unfrozen state or altered ablation")
        for k in ("public_information","resource_policy","blinded_verifier"):
            require(r[k]==profile["commitments"][k], "Asymmetric information, verifier or resource policy")
        sha_ref(r["adjudication_receipt"])
        require(r["endpoint"] is None or finite(r["endpoint"]), "Invalid scored endpoint")
        require(all(v is None or type(v) is bool for v in (r["competent"],r["critical_failure"])), "Invalid protected observation")
        require(set(r["meters"])==set(METERS) and all(v is None or finite(v) and v>=0 for v in r["meters"].values()), "Invalid meter record")
        pairs[key]=r
    return pairs


def gates(rows, group):
    n = len(rows)
    known = [r for r in rows if r is not None]
    cc, fc = group["min_competence_fraction"],group["max_critical_failures"]
    findings = {}
    for key, threshold, is_floor in (("competent",cc,True),("critical_failure",fc,False)):
        yes = sum(r[key] is True for r in known)
        missing = n - sum(r[key] is not None for r in known)
        outcome = "UNKNOWN"
        if threshold is not None:
            if is_floor and (yes+missing)/n < threshold or not is_floor and yes>threshold:
                outcome = "FAILED"
            elif not missing:
                outcome = "MET"
        findings[key] = {"observed_true":yes,"unknown":missing,"criterion":threshold,"status":outcome}
    for m,cap in group["per_block_meter_caps"].items():
        values = [r["meters"][m] for r in known if r["meters"][m] is not None]
        status = "UNKNOWN"
        if cap is not None:
            if any(v>cap for v in values):
                status = "FAILED"
            elif len(values)==n:
                status = "MET"
        findings[m] = {"values_by_observed_block":values,"observed_maximum":max(values,default=None),"missing":n-len(values),"limit":cap,"status":status}
    return findings


def score(profile, records):
    arms, alpha = check_profile(profile)
    pairs = check_records(profile,records,arms)
    families = {}
    for fam,g in profile["families"].items():
        blocks = g["blocks"]
        row = {a:[pairs.get((fam,b,a)) for b in blocks] for a in arms}
        protected = {a:gates(row[a],g) for a in arms}
        arm_endpoints = {a:[{"block":b,"native_endpoint":r["endpoint"] if r is not None else None,
                             "adjudication_receipt":r["adjudication_receipt"] if r is not None else None}
                            for b,r in zip(blocks,row[a],strict=True)] for a in arms}
        effects = {}
        for alt in sorted(set(arms)-{"persist"}):
            ds,missing,competence_pairs,critical_pairs = [],[],Counter(),Counter()
            for b,first,second in zip(blocks,row["persist"],row[alt],strict=True):
                for key,counts in (("competent",competence_pairs),("critical_failure",critical_pairs)):
                    label = ",".join("unknown" if rec is None or rec[key] is None else str(rec[key]).lower() for rec in (first,second))
                    counts[label]+=1
                if first is None or second is None or first["endpoint"] is None or second["endpoint"] is None:
                    missing.append(b)
                else:
                    effect=g["direction"]*(first["endpoint"]-second["endpoint"])
                    require(finite(effect),"Nonfinite paired effect")
                    ds.append((b,effect))
            result = paired([v for _,v in ds],g["margins"][alt],alpha)
            result.update(missing_scored_pairs=missing,paired_oriented_effects=ds,paired_competence=dict(competence_pairs),
                          paired_critical_failures=dict(critical_pairs))
            if missing:
                result["numeric_criterion"]="UNKNOWN_INCOMPLETE"
            checks = [r["status"] for r in protected["persist"].values()]
            # A comparator breach of a resource ceiling is recorded as an
            # unmatched comparison; scores cannot establish equal-resources gain.
            alt_resources = [protected[alt][m]["status"] for m in METERS]
            result["scored_component"] = ("FAILED_PROTECTED_GATE" if "FAILED" in checks else
                                          "UNMATCHED_RESOURCE" if "FAILED" in alt_resources else
                                          "UNKNOWN" if "UNKNOWN" in checks+alt_resources else result["numeric_criterion"])
            effects[alt]=result
        families[fam]={"stratum":g["stratum"],"native_unit":g["native_unit"],"direction":g["direction"],
                       "planned_blocks":len(blocks),"arm_endpoints":arm_endpoints,"protected":protected,"contrasts":effects}
    return {"mode":profile["mode"],"familywise_two_sided_coverage":0.95,
            "planned_contrasts":len(families)*(len(arms)-1),"per_contrast_alpha":float(alpha),"families":families,
            "persistent_state_equals_pretraining":profile["initial_state_commitments"]["persist"]==profile["declared_pretraining_state"],
            "production_qualification":"UNASSESSED",
            "boundary":"The checker verifies paired receipt structure and arithmetic. Custody signatures, independent authorship, strongest competitor, training/build integrity and practical-margin authority require external verification."}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--receipts",type=Path,required=True,help="Deidentified manifest and already-adjudicated block receipts; no tasks or solutions")
    args=p.parse_args()
    obj=json.loads(args.receipts.read_bytes())
    print(json.dumps(score(obj["profile"],obj["records"]),indent=2,allow_nan=False))


if __name__=="__main__":
    main()
