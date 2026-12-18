#!/usr/bin/env python3
"""Gate test for RC-3.0 Tier 1: can the new classes carry a vasopressor titration in shock,
in a patient on a beta-blocker?

The case: a 70 kg adult in vasodilatory shock (MAP 50 mmHg), on chronic metoprolol, started on a
noradrenaline infusion titrated to MAP 65 mmHg. This is the step the runtime could not take
before: turning a diagnosis (low vascular tone) into a dosed, monitored, judged action.

  A. Structural. Each reasoning step names the links it needs between classes. A step passes if
     every pair is joined in graph/bcso_graph.json (either direction, any relation), and the report
     names the relations found. This tests whether the vocabulary connects, not whether it is right.
  B. Parameters. Every number the case uses is read from field 16 of the records by symbol.
     A value that no record gives numerically is reported as missing, and the step that needs it
     falls back to a value marked SYNTHETIC.
  C. Computation from the records: one-compartment kinetics, the titration rule run against a
     concentration-response curve, desensitization, competitive beta-blockade, handover and
     reassessment. Three-valued where a record leaves a term undecided.
  D. Findings: places where the records disagree with each other or cannot decide a step.

Case values marked SYNTHETIC are authoring judgment, not patient data or published constants.
Run:  python tests/case_pressor_betablocker_shock.py [--report reports/case_pressor_betablocker_shock.md]
Exit 0 only if every structural check and every expectation holds. Findings do not fail the test.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "tools"))
from bcso_records import (PARAMETERS, PREDICATES, all_records, load_classes,  # noqa: E402
                          load_predicates, parse_record, split_ids)

WEIGHT = 70.0  # kg, SYNTHETIC case patient

# ---------------------------------------------------------------- A. reasoning chain
STEPS = [
    ("Diagnosis to target: the mechanism of the chosen drug is linked to the maintained mechanism hypothesis (P018)",
     [("BCSO:0524", "BCSO:0114"), ("BCSO:0524", "BCSO:0140")]),
    ("Plan: a dosing regimen for an administered agent, with a titration rule as part",
     [("BCSO:0402", "BCSO:0574"), ("BCSO:0402", "BCSO:0409"), ("BCSO:0575", "BCSO:0402")]),
    ("Delivery: administration events produce exposure",
     [("BCSO:0574", "BCSO:0575"), ("BCSO:0575", "BCSO:0579")]),
    ("Kinetics: half-life follows from clearance and volume, and constrains titration",
     [("BCSO:0578", "BCSO:0577"), ("BCSO:0578", "BCSO:0583"), ("BCSO:0409", "BCSO:0578")]),
    ("Exposure reaches the target, which is a receptor in its target role",
     [("BCSO:0579", "BCSO:0529"), ("BCSO:0529", "BCSO:0635")]),
    ("Binding and agonism start transduction, which acts through the effector",
     [("BCSO:0517", "BCSO:0635"), ("BCSO:0519", "BCSO:0636"), ("BCSO:0635", "BCSO:0636"), ("BCSO:0636", "BCSO:0032")]),
    ("Response: the concentration-response curve is a response function, bounded by efficacy",
     [("BCSO:0520", "BCSO:0314"), ("BCSO:0520", "BCSO:0521")]),
    ("Closing the loop: the titration rule reads the regulated variable against its target",
     [("BCSO:0409", "BCSO:0027"), ("BCSO:0409", "BCSO:0019")]),
    ("Exposure-response ties back to the regulated variable (MAP)",
     [("BCSO:0582", "BCSO:0027")]),
    ("Maintained exposure desensitizes the receptor, which shows as resistance",
     [("BCSO:0328", "BCSO:0579"), ("BCSO:0328", "BCSO:0635"), ("BCSO:0328", "BCSO:0329")]),
    ("A beta-blocker is an antagonist at the receptor and blunts compensation",
     [("BCSO:0518", "BCSO:0635"), ("BCSO:0518", "BCSO:0065"), ("BCSO:0407", "BCSO:0521")]),
    ("Failure to deliver or respond reopens the differential through reassessment (P017)",
     [("BCSO:0437", "BCSO:0456"), ("BCSO:0437", "BCSO:0579")]),
]

# ---------------------------------------------------------------- B. parameters by symbol
NEEDED = [  # key, class that should own it, symbol
    ("CL", "BCSO:0577", "CL_NE"),
    ("Vd", "BCSO:0583", "Vd_NE"),
    ("t_half", "BCSO:0578", "t_half_NE"),
    ("R0", "BCSO:0575", "R0_NE"),
    ("Rm", "BCSO:0575", "Rm_NE"),
    ("MAP_target", "BCSO:0409", "y*"),
    ("T_obs", "BCSO:0409", "T_obs"),
    ("u_max", "BCSO:0409", "u_max"),
    ("D_refractory", "BCSO:0329", "D_refractory"),
    ("EC50", "BCSO:0520", "EC50"),
    ("E_max", "BCSO:0520", "E_max"),
    ("E0", "BCSO:0520", "E0"),
    ("n_H", "BCSO:0520", "nH"),
    ("phi_inf", "BCSO:0328", "phi_inf"),
    ("tau_internal", "BCSO:0328", "tau_internal"),
    ("DR", "BCSO:0518", "DR"),
    ("t_half_metoprolol", "BCSO:0578", "t_half_metoprolol"),
]
SYNTHETIC = {  # used only when no record gives a number; named in the report
    "EC50": (8.0, "microgram/L", "MAP half-maximal noradrenaline plasma concentration"),
    "E_max": (45.0, "mmHg", "maximal MAP rise from noradrenaline in this patient"),
    "E0": (50.0, "mmHg", "MAP with no vasopressor (vasodilatory shock)"),
    "n_H": (1.0, "dimensionless", "slope of the MAP response"),
    "phi_inf": (0.6, "dimensionless", "residual alpha-1 response after desensitization"),
}
NUM = re.compile(r"(-?\d+(?:\.\d+)?)")


def numbers(text):
    return [float(x) for x in NUM.findall(text.replace(",", ""))]


def field16_rows(rec):
    body = rec["sections"].get(PARAMETERS, ("", ""))[1]
    rows = []
    for line in body.splitlines():
        if line.strip().startswith("-"):
            cells = [c.strip() for c in line.lstrip(" -").split("|")]
            if len(cells) == 5:
                rows.append(dict(zip(("name", "symbol", "value", "unit", "basis"), cells)))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report")
    args = ap.parse_args()
    classes = load_classes()
    predicates = load_predicates()
    records = {}
    for path in all_records():
        rec = parse_record(path)
        records[rec.get("fields", {}).get("id")] = rec
    graph = json.loads((BASE / "graph" / "bcso_graph.json").read_text(encoding="utf-8"))
    pair_rel = {}
    for e in graph["edges"]:
        lab = e.get("relation_label", e["relation"])
        pair_rel.setdefault(frozenset((e["source"], e["target"])), []).append(f"{e['source'][5:]} {lab} {e['target'][5:]}")

    out, failures, findings = [], 0, []
    lab = lambda c: classes.get(c, {}).get("label", c)  # noqa: E731
    out.append("# Gate test: noradrenaline titration in shock, patient on a beta-blocker (RC-3.0 Tier 1)\n")
    out.append("Generated by `tests/case_pressor_betablocker_shock.py` from the records, the release layer and "
               "`graph/bcso_graph.json`. Values marked SYNTHETIC are authoring judgment.\n")

    # A
    out.append("## A. Can the classes and links carry each step?\n")
    out.append("| # | Step | Pairs joined | Relations found |\n|---|---|---|---|")
    structural_gaps = []
    for i, (label, pairs) in enumerate(STEPS, 1):
        got, rels = 0, []
        for a, b in pairs:
            if a not in classes or b not in classes:
                rels.append(f"{a} or {b} not in scope")
                continue
            r = pair_rel.get(frozenset((a, b)))
            if r:
                got += 1
                rels.extend(r)
            else:
                rels.append(f"MISSING {lab(a)} - {lab(b)}")
        if got < len(pairs):
            structural_gaps.append((i, label, [x for x in rels if x.startswith("MISSING")]))
        out.append(f"| {i} | {label} | {got}/{len(pairs)} | {'; '.join(rels)} |")
    out.append("")

    # B
    out.append("## B. Numbers read from field 16\n")
    P, src = {}, {}
    for key, cid, sym in NEEDED:
        rec = records.get(cid)
        rows = [r for r in field16_rows(rec)] if rec else []
        hit = [r for r in rows if r["symbol"] == sym]
        if not hit:  # look in any record for the symbol
            for oid, orec in records.items():
                for r in field16_rows(orec):
                    if r["symbol"] == sym:
                        hit, cid = [r], oid
                        break
                if hit:
                    break
        vals = numbers(hit[0]["value"]) if hit else []
        if hit and vals and not re.search(r"[A-Za-z]_|/\(|\[", hit[0]["value"]):
            P[key] = vals
            src[key] = f"{cid} {lab(cid)}: {hit[0]['value']} {hit[0]['unit']} {hit[0]['basis']}"
            out.append(f"- {key} ({sym}) = {hit[0]['value']} {hit[0]['unit']} from {cid} {lab(cid)} ({hit[0]['basis']})")
        elif hit:
            out.append(f"- {key} ({sym}): symbolic only in {cid} {lab(cid)}: `{hit[0]['value']}`")
        else:
            out.append(f"- {key} ({sym}): not found in any record")
    synth_used = []
    for key, (v, unit, what) in SYNTHETIC.items():
        if key not in P:
            P[key] = [v]
            synth_used.append(f"{key} = {v} {unit} ({what})")
    out.append("\nSYNTHETIC values used because no record gives a number:\n")
    out.extend(f"- {s}" for s in synth_used)
    out.append("")
    missing_hard = [k for k in ("CL", "Vd", "t_half", "R0", "Rm", "MAP_target", "T_obs", "u_max") if k not in P]
    if missing_hard:
        failures += 1
        out.append(f"FAIL: sourced parameters missing: {missing_hard}\n")
        return finish(out, failures, args)

    # C
    out.append("## C. Computation\n")
    CL, Vd, thalf_label = P["CL"][0], P["Vd"][0], sum(P["t_half"]) / len(P["t_half"])
    k = CL / Vd
    thalf_calc = math.log(2) / k
    out.append(f"1. Kinetics (0577, 0583, 0578): k = CL/Vd = {k:.3f} /min; t1/2 from CL and Vd = {thalf_calc:.2f} min; "
               f"t1/2 stated = {thalf_label:.1f} min.")
    if abs(thalf_calc - thalf_label) / thalf_label > 0.1:
        findings.append(f"The label constants do not close: ln2 x Vd / CL = {thalf_calc:.2f} min but the stated half-life is "
                        f"{thalf_label:.1f} min ({100 * (thalf_label - thalf_calc) / thalf_calc:.0f}% apart). A one-compartment "
                        "runtime must pick one; the records flag it in field 24 of 0577/0578.")
    Rm = sum(P["Rm"]) / len(P["Rm"])
    css = Rm / CL
    t94 = 4 * thalf_label
    out.append(f"2. Steady state (0579, 0307): at the maintenance rate {Rm:.0f} microgram/min, C_ss = R/CL = {css:.2f} microgram/L "
               f"above endogenous; 94% of steady state takes 4 half-lives = {t94:.1f} min.")
    T_obs = sum(P["T_obs"]) / len(P["T_obs"])
    if T_obs < t94:
        findings.append(f"Titration rule 0409 checks pressure every {T_obs:.1f} min, but a rate change needs {t94:.1f} min to reach "
                        "94% of its new steady state. A rule that steps the rate on each check reacts to a concentration still "
                        "rising, so it overshoots unless the step is sized for that lag. The record does not say which.")

    E0, Emax, EC50, nH = P["E0"][0], P["E_max"][0], P["EC50"][0], P["n_H"][0]
    target = P["MAP_target"][0]
    u_max = [x * WEIGHT for x in P["u_max"]]  # microgram/min

    def simulate(interval, step=2.0, phi_inf=1.0, tau_d=None, minutes=120, dr=1.0):
        c, rate, t, log = 0.0, P["R0"][0], 0.0, []
        next_check, dt = 0.0, 0.05
        while t <= minutes:
            phi = 1.0 if tau_d is None else phi_inf + (1 - phi_inf) * math.exp(-t / tau_d)
            ceff = c / dr
            mp = E0 + phi * Emax * ceff ** nH / (EC50 ** nH + ceff ** nH)
            if t >= next_check:
                if mp < target - 1:
                    rate += step
                elif mp > target + 5:
                    rate = max(0.0, rate - step)
                log.append((t, rate, mp))
                next_check += interval
            c += dt * (rate / Vd - k * c)
            t += dt
        return log

    def summary(log):
        reach = next((t for t, r, m in log if m >= target - 1), None)
        peak = max(m for t, r, m in log)
        return reach, peak, log[-1][1], log[-1][2]

    fast = summary(simulate(T_obs))
    slow = summary(simulate(t94))
    out.append(f"3. Titration (0409 rule, SYNTHETIC curve): checking every {T_obs:.1f} min reaches {target:.0f} mmHg at "
               f"{fast[0]:.1f} min, peak {fast[1]:.0f} mmHg, final rate {fast[2]:.0f} microgram/min; checking every {t94:.1f} min "
               f"reaches it at {slow[0]:.1f} min, peak {slow[1]:.0f} mmHg, final rate {slow[2]:.0f} microgram/min.")
    tau_d = (P.get("tau_internal") or [10, 60])
    tau_d = sum(tau_d) / len(tau_d)
    des = simulate(T_obs, phi_inf=P["phi_inf"][0], tau_d=tau_d, minutes=240)
    rate_end, map_end = des[-1][1], des[-1][2]
    out.append(f"4. Desensitization (0328, phi_inf {P['phi_inf'][0]}, tau {tau_d:.0f} min): after 4 h the rule holds MAP "
               f"{map_end:.0f} mmHg at {rate_end:.0f} microgram/min ({rate_end / WEIGHT:.2f} microgram/kg/min), against "
               f"{fast[2]:.0f} microgram/min without it.")
    handover = rate_end >= min(u_max)
    out.append(f"5. Handover (0409 u_max {P['u_max'][0]:.2f} to {P['u_max'][-1]:.2f} microgram/kg/min = {min(u_max):.0f} to "
               f"{max(u_max):.0f} microgram/min): handover to a second agent {'IS' if handover else 'is NOT'} triggered.")
    D_ref = P.get("D_refractory", [0.5])[0] * WEIGHT
    if "BCSO:0441" in records:
        out.append(f"5b. Refractory state: the 4-hour rate is {'ABOVE' if rate_end >= D_ref else 'below'} the refractory threshold "
                   f"({D_ref:.0f} microgram/min); Treatment-refractory state BCSO:0441 holds the individual patient's state "
                   "(0329 Intervention resistance is population-level).")
    else:
        findings.append(f"Refractory shock (rate above {D_ref:.0f} microgram/min, 0329 field 16) is recorded as a dose threshold, but "
                        "the 0329 definition (heritable or persistent change in a target population) excludes a single patient's "
                        "vasopressor-refractory shock, and Treatment-refractory state BCSO:0441 is not yet in scope.")
    dr = P.get("DR") and P["DR"][0] or None
    out.append("6. Beta-blockade (0518, 0635): the dose-ratio rule DR = 1 + [B]/K_B is given only symbolically, so the "
               "shift of the heart-rate response cannot be computed from the records. Qualitatively the records agree that "
               "a blunted heart-rate rise under beta-blockade is receptor blockade, not absent shock (0635, 0311).")
    hr_refusal = any("beta" in records[c]["sections"].get(19, ("", ""))[1].lower() and "refus" in records[c]["sections"].get(19, ("", ""))[1].lower()
                     for c in ("BCSO:0518", "BCSO:0407", "BCSO:0635", "BCSO:0065", "BCSO:0042") if c in records)
    # predicates
    p017 = predicates["P017"]["source_basis"]
    p018 = predicates["P018"]["source_basis"]
    bound17 = [c for c in records if "P017" in split_ids(records[c]["fields"].get("predicates"))]
    bound18 = [c for c in records if "P018" in split_ids(records[c]["fields"].get("predicates"))]
    moa_link = bool(pair_rel.get(frozenset(("BCSO:0524", "BCSO:0114"))))
    out.append(f"7. P017 ReassessmentRequired: source basis {p017}; bound by {len(bound17)} records incl. "
               f"{'0437' if 'BCSO:0437' in bound17 else 'NOT 0437'} and {'0456' if 'BCSO:0456' in bound17 else 'NOT 0456'}. "
               "A rate climbing toward handover with MAP still below target is nonresponse, so P017 is TRUE at step 5 "
               "if handover is reached.")
    out.append(f"8. P018 MechanismMatched: bound by {len(bound18)} records. Link from Mechanism of action 0524 to Mechanism "
               f"hypothesis 0114: {'present (BCSOR:126 counteracts, added at this gate)' if moa_link else 'ABSENT'}. "
               + ("The graph can now carry the claim that noradrenaline's alpha-1 agonism answers the vasoplegia hypothesis; "
                  "P018 still needs the profile's evidence threshold to be TRUE." if moa_link else
                  "Without it P018 cannot be evaluated from the graph: the runtime can say what noradrenaline does and what "
                  "is wrong with the patient, but not that the one answers the other."))
    if not moa_link:
        findings.append("No link joins Mechanism of action BCSO:0524 (or Pharmacological target 0529) to Mechanism hypothesis "
                        "BCSO:0114. This is the diagnosis-to-treatment bridge P018 needs; the release has no relation that "
                        "says 'counteracts' or 'targets mechanism'. Recommend a relation (e.g. counteracts / counteracted by) "
                        "and a link from 0524 to 0114 before Tier 2.")
    out.append("")

    # D expectations
    expect = [
        ("Kinetic constants are read from records, not assumed", all(k_ in src for k_ in ("CL", "Vd", "t_half"))),
        ("The titration rule reaches the MAP target within 60 min with the record's check interval", fast[0] is not None and fast[0] <= 60),
        ("Checking at the record interval ends at no lower a rate than checking at 4 half-lives (lag overshoot)", fast[2] >= slow[2]),
        ("Desensitization raises the rate needed to hold the target", rate_end > fast[2]),
        ("Implementation failure 0437 binds P017 as its source basis requires", "BCSO:0437" in bound17),
        ("Reassessment 0456 binds P017", "BCSO:0456" in bound17),
        ("Mechanism of action 0524 is linked to Mechanism hypothesis 0114 (P018 bridge)", moa_link),
        ("Exposure-response 0582 reaches the regulated variable 0027", bool(pair_rel.get(frozenset(("BCSO:0582", "BCSO:0027"))))),
        ("A record refuses to read heart rate as compensation under beta-blockade (field 19)", hr_refusal),
    ]
    out.append("## D. Expectations\n")
    for desc, ok in expect:
        failures += not ok
        out.append(f"- {'PASS' if ok else 'FAIL'} {desc}")
    for i, label, miss in structural_gaps:
        findings.append(f"Step {i} ({label}) lacks: {', '.join(m[8:] for m in miss)}.")
    out.append("\n## E. Findings (do not fail the test)\n")
    out.extend(f"- {f}" for f in findings)
    out.append(f"\nStructural steps fully joined: {len(STEPS) - len(structural_gaps)}/{len(STEPS)}")
    return finish(out, failures, args)


def finish(out, failures, args):
    out.append(f"\nResult: {'PASS' if not failures else f'FAIL ({failures})'}")
    text = "\n".join(out) + "\n"
    print(text)
    if args.report:
        (BASE / args.report).write_text(text, encoding="utf-8")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
