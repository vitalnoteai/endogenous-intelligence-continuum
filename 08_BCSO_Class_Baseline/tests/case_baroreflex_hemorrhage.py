#!/usr/bin/env python3
"""Gate test (step 5): can the M01-M03 classes carry baroreflex compensation in haemorrhage?

Three parts, all computed from the written records and the generated graph, nothing hand-fed:

  A. Structural: each reasoning step names the classes and typed links it needs. The test
     checks every link exists in graph/bcso_graph.json and every class has a record.
  B. Numerical: every threshold used below is read from a record's "Parameters and ranges"
     field. If a record lacks the number, the step fails.
  C. Predicates: a synthetic case timeline (70 kg adult, progressive bleed, then transfusion)
     is run through three-valued (TRUE / FALSE / UNKNOWN) versions of frozen UBSRL predicates
     P001-P004 and P009. Terms owned by modules not yet written stay UNKNOWN in strict mode;
     proxy mode substitutes the nearest M01-M03 quantity and says which.

The case values are synthetic and textbook-consistent (authoring judgment), not patient data.
Run:  python tests/case_baroreflex_hemorrhage.py [--report reports/case_baroreflex_hemorrhage.md]
"""
import argparse
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "tools"))
from bcso_records import PARAMETERS, all_records, load_classes, parse_record  # noqa: E402

GATE = {"M01", "M02", "M03"}

# ---------------------------------------------------------------- A. reasoning chain
STEPS = [
    ("Declare the system: circulation, boundary at endothelium, purpose O2 delivery, 1 h horizon",
     [("BCSO:0001", "BCSOR:018", "BCSO:0004"), ("BCSO:0001", "BCSOR:066", "BCSO:0011"),
      ("BCSO:0004", "BCSOR:066", "BCSO:0005"), ("BCSO:0011", "BCSOR:088", "BCSO:0266")]),
    ("Haemorrhage perturbs the system from outside the boundary",
     [("BCSO:0001", "BCSOR:019", "BCSO:0061"), ("BCSO:0005", "BCSOR:024", "BCSO:0061")]),
    ("MAP is the regulated variable, with a target, a sensor and a controller",
     [("BCSO:0027", "BCSOR:008", "BCSO:0019"), ("BCSO:0027", "BCSOR:010", "BCSO:0029"),
      ("BCSO:0027", "BCSOR:012", "BCSO:0031")]),
    ("Baroreceptors feed the medulla, which acts through heart, arterioles and veins",
     [("BCSO:0029", "BCSOR:014", "BCSO:0031"), ("BCSO:0031", "BCSOR:013", "BCSO:0032"),
      ("BCSO:0031", "BCSOR:024", "BCSO:0033"), ("BCSO:0033", "BCSOR:039", "BCSO:0027")]),
    ("Negative feedback keeps the MAP error small while the deficit grows",
     [("BCSO:0035", "BCSOR:025", "BCSO:0043"), ("BCSO:0041", "BCSOR:014", "BCSO:0031"),
      ("BCSO:0035", "BCSOR:064", "BCSO:0039")]),
    ("The cost shows up as control effort, which depletes reserve and adds burden",
     [("BCSO:0042", "BCSOR:023", "BCSO:0050"), ("BCSO:0042", "BCSOR:022", "BCSO:0069"),
      ("BCSO:0032", "BCSOR:016", "BCSO:0050")]),
    ("Perfusion is reprioritized: brain and heart protected, skin, gut, kidney sacrificed",
     [("BCSO:0040", "BCSOR:039", "BCSO:0028"), ("BCSO:0040", "BCSOR:022", "BCSO:0070")]),
    ("Normal whole-body MAP does not establish tissue perfusion (level separation)",
     [("BCSO:0010", "BCSOR:095", "BCSO:0277"), ("BCSO:0016", "BCSOR:007", "BCSO:0017")]),
    ("Homeostasis under a persisting deficit is compensation; it is not recovery",
     [("BCSO:0039", "BCSOR:064", "BCSO:0065"), ("BCSO:0039", "BCSOR:015", "BCSO:0050")]),
    ("Effectors saturate and the controller switches (phase I to phase II)",
     [("BCSO:0032", "BCSOR:018", "BCSO:0072"), ("BCSO:0031", "BCSOR:018", "BCSO:0048"),
      ("BCSO:0022", "BCSOR:001", "BCSO:0023"), ("BCSO:0023", "BCSOR:064", "BCSO:0287")]),
    ("Leaving the viability envelope is decompensation; positive feedback accelerates it",
     [("BCSO:0020", "BCSOR:024", "BCSO:0074"), ("BCSO:0036", "BCSOR:025", "BCSO:0074"),
      ("BCSO:0016", "BCSOR:018", "BCSO:0020")]),
    ("After transfusion, in-range output is judged against robustness and reserve before recovery",
     [("BCSO:0044", "BCSOR:019", "BCSO:0061"), ("BCSO:0025", "BCSOR:027", "BCSO:0042"),
      ("BCSO:0024", "BCSOR:064", "BCSO:0233"), ("BCSO:0234", "BCSOR:029", "BCSO:0024")]),
]

# ---------------------------------------------------------------- B. numbers from records
NEEDED_PARAMS = {
    "si_flag": ("BCSO:0042", "SI", "shock index flag for strain"),
    "lac_normal": ("BCSO:0017", "Lac", "arterial lactate, normal"),
    "uo_target": ("BCSO:0025", "UO", "urine output target"),
    "map_ref": ("BCSO:0027", "MAP_ref", "MAP set point region"),
    "loss_switch": ("BCSO:0031", "L_switch", "loss at phase II switch"),
    "loss_crit": ("BCSO:0020", "L_crit", "loss at failure of compensation"),
    "sbp_target": ("BCSO:0018", "SBP_T", "pre-haemostasis systolic target"),
}

# ---------------------------------------------------------------- C. synthetic case
AGE = 30
CASE = [  # time_min, loss_pct, HR, SBP, MAP, lactate, urine mL/kg/h, phase note
    (0, 0, 75, 120, 90, 1.0, 1.0, "baseline"),
    (10, 10, 90, 118, 88, 1.4, 0.8, "early loss"),
    (20, 20, 112, 110, 84, 2.6, 0.45, "class II pattern"),
    (30, 30, 128, 92, 70, 4.0, 0.25, "class III pattern"),
    (35, 35, 88, 70, 52, 5.5, 0.1, "phase II: vagal slowing, collapse"),
    (120, 35, 98, 108, 80, 2.4, 0.5, "after haemorrhage control and transfusion"),
]


def first_number(text):
    match = re.search(r"-?\d+(?:\.\d+)?", text)
    return float(match.group()) if match else None


def load():
    classes = load_classes()
    records, params = {}, {}
    for path in all_records():
        rec = parse_record(path)
        cid = rec["fields"].get("id")
        records[cid] = rec
        body = rec["sections"].get(PARAMETERS, ("", ""))[1]
        for line in body.splitlines():
            if line.strip().startswith("-") and line.count("|") == 4:
                name, symbol, value, unit, basis = [c.strip() for c in line.lstrip(" -").split("|")]
                params.setdefault((cid, symbol), []).append({"name": name, "value": value, "unit": unit, "basis": basis})
    graph = json.loads((BASE / "graph" / "bcso_graph.json").read_text(encoding="utf-8"))
    edges = {(e["source"], e["relation"], e["target"]) for e in graph["edges"]}
    return classes, records, params, edges


def tri_and(*values):
    if any(v is False for v in values):
        return False
    if all(v is True for v in values):
        return True
    return None


def fmt(v):
    return {True: "TRUE", False: "FALSE", None: "UNKNOWN"}[v]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--report", help="write a markdown report to this path")
    args = parser.parse_args()
    classes, records, params, edges = load()
    out, failures = [], 0

    out.append("# Gate test: baroreflex compensation in haemorrhage (M01 to M03)\n")
    out.append("Generated by `tests/case_baroreflex_hemorrhage.py` from the records and graph. Case values are synthetic.\n")

    # A
    out.append("## A. Can the classes and links carry each reasoning step?\n")
    out.append("| # | Step | Links needed | Present | Classes outside M01-M03 used as targets |")
    out.append("|---|---|---|---|---|")
    for i, (label, needed) in enumerate(STEPS, start=1):
        present = [n for n in needed if n in edges]
        outside = sorted({t for _, _, t in needed if classes[t]["module"] not in GATE})
        missing_src = [s for s, _, _ in needed if s not in records]
        ok = len(present) == len(needed) and not missing_src
        failures += not ok
        out.append(f"| {i} | {label} | {len(needed)} | {len(present)}{'' if ok else ' FAIL'} | "
                   f"{', '.join(f'{t} {classes[t]['label']}' for t in outside) or 'none'} |")
        for n in needed:
            if n not in edges:
                out.append(f"|  | missing: {n[0]} {n[1]} {n[2]} | | | |")

    # B
    out.append("\n## B. Are the numbers the reasoning needs present in the records?\n")
    vals = {}
    for key, (cid, symbol, desc) in NEEDED_PARAMS.items():
        rows = params.get((cid, symbol))
        if not rows:
            failures += 1
            out.append(f"- FAIL {key}: {desc} not found as {symbol} in {cid}")
            continue
        row = rows[-1] if key == "si_flag" else rows[0]
        vals[key] = first_number(row["value"])
        out.append(f"- {key} = {vals[key]} {row['unit']} from {cid} {classes[cid]['label']} ({row['name']}; basis {row['basis']})")
    if failures:
        print("\n".join(out))
        sys.exit(1)
    hr_max = 220 - AGE  # rule recorded in BCSO:0032 field 16 (low confidence)
    hr0 = CASE[0][2]

    # C
    out.append("\n## C. Predicates over the case timeline\n")
    out.append("Three-valued logic. Strict mode leaves terms owned by unwritten modules UNKNOWN. "
               "Proxy mode replaces them with the nearest M01-M03 quantity, named in the notes.\n")
    out.append("| t (min) | Loss % | HR | SBP | MAP | Lac | UO | SI | Effort (HR above baseline, % of max range) | "
               "Envelope proxy | P001 strict | P002 strict | P002 proxy | P003 proxy | P004 proxy | P009 proxy | Note |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    prev = None
    verdicts = []
    for t, loss, hr, sbp, mapp, lac, uo, note in CASE:
        si = hr / sbp
        effort_frac = max(0.0, (hr - hr0) / (hr_max - hr0))
        effort_above = hr - hr0 > 10
        inside_env = lac < vals["lac_normal"] and uo >= vals["uo_target"]
        map_ok = mapp >= vals["sbp_target"] * 0.6  # MAP floor proxy from SBP target (authoring judgment)
        function_within_target = mapp >= vals["map_ref"] - 15
        envelope = True if inside_env else (False if not map_ok or lac >= 4 else None)
        p001 = tri_and(envelope, None, None, None)  # HardInvariants (M11), resources (M04), failure (M06/M19)
        p002_strict = tri_and(function_within_target, None, None)  # DeficitPersists (M04/M05), CompensationActive (M05)
        deficit = loss > 0  # proxy: known blood loss stands in for M04 Resource deficit
        comp_active = effort_above  # proxy: M03 control effort stands in for M05 Compensation
        p002 = tri_and(function_within_target, deficit, comp_active)
        strained_extra = si >= vals["si_flag"] or lac >= vals["lac_normal"]  # proxy for reserve/burden terms
        p003 = tri_and(p002, effort_above, strained_extra)
        p004 = None if prev is None else (True if (prev["viable_or_comp"] and not function_within_target) else False)
        p009 = tri_and(envelope is True, lac < vals["lac_normal"], None) if t == CASE[-1][0] else None
        viable_or_comp = bool(p002) or envelope is True
        prev = {"viable_or_comp": viable_or_comp}
        verdicts.append((t, p002, p003, p004, p009))
        out.append(f"| {t} | {loss} | {hr} | {sbp} | {mapp} | {lac} | {uo} | {si:.2f} | {effort_frac:.0%} | {fmt(envelope)} | "
                   f"{fmt(p001)} | {fmt(p002_strict)} | {fmt(p002)} | {fmt(p003)} | {fmt(p004)} | {fmt(p009)} | {note} |")

    # expectations written from the records' own claims, checked against the run
    expect = {
        20: ("P002 proxy TRUE at class II (normal-ish MAP, deficit, effort)", lambda v: v[1] is True),
        30: ("P003 proxy TRUE at class III (strained compensation)", lambda v: v[2] is True),
        35: ("P004 proxy TRUE at phase II (decompensation), at a loss inside or past the recorded switch and failure ranges",
             lambda v: v[3] is True and 35 >= vals["loss_switch"] and 35 >= vals["loss_crit"]),
        120: ("P009 proxy not TRUE after transfusion (lactate still raised: apparent, not proven, recovery)", lambda v: v[4] is not True),
    }
    out.append("\n### Expectations\n")
    for t, (desc, test) in expect.items():
        v = next(x for x in verdicts if x[0] == t)
        ok = test(v)
        failures += not ok
        out.append(f"- {'PASS' if ok else 'FAIL'} t={t}: {desc}")
    out.append(f"\nResult: {'PASS' if not failures else f'FAIL ({failures})'}")
    text = "\n".join(out) + "\n"
    print(text)
    if args.report:
        path = BASE / args.report
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
