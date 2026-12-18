#!/usr/bin/env python3
"""Gate test: can the BCSO classes carry baroreflex compensation in haemorrhage?

First written when only M01-M03 existed. Now that all 300 records (M01-M19) exist, strict mode
evaluates the frozen UBSRL predicates from the records that own each term.

Everything is computed from the written records, the frozen core and the generated graph:

  A. Structural. Each of the 12 reasoning steps names the typed links it needs, first through
     M01-M03 (the original chain) and now also through M04-M19. Every link must be in
     graph/bcso_graph.json. Each step also names the predicates it leans on; for those the
     frozen source_basis is checked against the records (front-matter `predicates:` and field 18).
  B. Numerical. The thresholds the original proxy mode used, read from field 16.
  C. Predicates over a synthetic timeline (70 kg adult, progressive bleed, then haemorrhage control
     and transfusion), three-valued (TRUE / FALSE / UNKNOWN).
       Strict mode: each predicate term is bound to the record(s) that claim it in field 18 or are
       in the predicate's frozen source_basis. Thresholds come from those records' field 16.
       A term whose owning record has no usable parameter, or whose observable is not in the
       case, stays UNKNOWN, and the report names the record and field.
       Strict mode is run twice: with only M01-M03 records visible (what the test could do before)
       and with all records, so the report shows which verdicts moved.
       Proxy mode is the original M01-M03 substitution, kept for comparison.

The case values are synthetic and textbook-consistent (authoring judgment), not patient data.
Run:  python tests/case_baroreflex_hemorrhage.py [--report reports/case_baroreflex_hemorrhage.md]
Exit 0 only if every structural check and every expectation holds.
"""
import argparse
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "tools"))
from bcso_records import (PARAMETERS, PREDICATES, all_records, load_classes,  # noqa: E402
                          load_predicates, parse_record, rc3_active, split_ids)

GATE = {"M01", "M02", "M03"}
ALL_MODULES = {f"M{i:02d}" for i in range(1, 20)}

# ---------------------------------------------------------------- A. reasoning chain
# (label, M01-M03 links (original), M04-M19 links (added once those records existed), predicates)
STEPS = [
    ("Declare the system: circulation, boundary at endothelium, purpose O2 delivery, 1 h horizon",
     [("BCSO:0001", "BCSOR:018", "BCSO:0004"), ("BCSO:0001", "BCSOR:066", "BCSO:0011"),
      ("BCSO:0004", "BCSOR:066", "BCSO:0005"), ("BCSO:0011", "BCSOR:088", "BCSO:0266")],
     [("BCSO:0011", "BCSOR:001", "BCSO:0231"), ("BCSO:0266", "BCSOR:018", "BCSO:0181"),
      ("BCSO:0181", "BCSOR:018", "BCSO:0020")],
     ["P001"]),
    ("Haemorrhage perturbs the system from outside the boundary",
     [("BCSO:0001", "BCSOR:019", "BCSO:0061"), ("BCSO:0005", "BCSOR:024", "BCSO:0061")],
     [("BCSO:0062", "BCSOR:003", "BCSO:0061"), ("BCSO:0062", "BCSOR:025", "BCSO:0052"),
      ("BCSO:0052", "BCSOR:025", "BCSO:0057")],
     []),
    ("MAP is the regulated variable, with a target, a sensor and a controller",
     [("BCSO:0027", "BCSOR:008", "BCSO:0019"), ("BCSO:0027", "BCSOR:010", "BCSO:0029"),
      ("BCSO:0027", "BCSOR:012", "BCSO:0031")],
     [("BCSO:0063", "BCSOR:020", "BCSO:0062"), ("BCSO:0063", "BCSOR:009", "BCSO:0031")],
     []),
    ("Baroreceptors feed the medulla, which acts through heart, arterioles and veins",
     [("BCSO:0029", "BCSOR:014", "BCSO:0031"), ("BCSO:0031", "BCSOR:013", "BCSO:0032"),
      ("BCSO:0031", "BCSOR:024", "BCSO:0033"), ("BCSO:0033", "BCSOR:039", "BCSO:0027")],
     [("BCSO:0066", "BCSOR:013", "BCSO:0032"), ("BCSO:0063", "BCSOR:013", "BCSO:0032")],
     []),
    ("Negative feedback keeps the MAP error small while the deficit grows",
     [("BCSO:0035", "BCSOR:025", "BCSO:0043"), ("BCSO:0041", "BCSOR:014", "BCSO:0031"),
      ("BCSO:0035", "BCSOR:064", "BCSO:0039")],
     [("BCSO:0065", "BCSOR:021", "BCSO:0057"), ("BCSO:0066", "BCSOR:024", "BCSO:0065")],
     ["P002"]),
    ("The cost shows up as control effort, which depletes reserve and adds burden",
     [("BCSO:0042", "BCSOR:023", "BCSO:0050"), ("BCSO:0042", "BCSOR:022", "BCSO:0069"),
      ("BCSO:0032", "BCSOR:016", "BCSO:0050")],
     [("BCSO:0065", "BCSOR:016", "BCSO:0050"), ("BCSO:0065", "BCSOR:022", "BCSO:0069"),
      ("BCSO:0068", "BCSOR:016", "BCSO:0050"), ("BCSO:0072", "BCSOR:007", "BCSO:0042")],
     ["P003", "P005"]),
    ("Perfusion is reprioritized: brain and heart protected, skin, gut, kidney sacrificed",
     [("BCSO:0040", "BCSOR:039", "BCSO:0028"), ("BCSO:0040", "BCSOR:022", "BCSO:0070")],
     [("BCSO:0063", "BCSOR:022", "BCSO:0070"), ("BCSO:0057", "BCSOR:025", "BCSO:0026"),
      ("BCSO:0065", "BCSOR:021", "BCSO:0078")],
     ["P002"]),
    ("Normal whole-body MAP does not establish tissue perfusion (level separation)",
     [("BCSO:0010", "BCSOR:095", "BCSO:0277"), ("BCSO:0016", "BCSOR:007", "BCSO:0017")],
     [("BCSO:0069", "BCSOR:095", "BCSO:0277"), ("BCSO:0277", "BCSOR:064", "BCSO:0280")],
     ["P002", "P010"]),
    ("Homeostasis under a persisting deficit is compensation; it is not recovery",
     [("BCSO:0039", "BCSOR:064", "BCSO:0065"), ("BCSO:0039", "BCSOR:015", "BCSO:0050")],
     [("BCSO:0065", "BCSOR:021", "BCSO:0057"), ("BCSO:0065", "BCSOR:018", "BCSO:0067"),
      ("BCSO:0068", "BCSOR:003", "BCSO:0065")],
     ["P002", "P009"]),
    ("Effectors saturate and the controller switches (phase I to phase II)",
     [("BCSO:0032", "BCSOR:018", "BCSO:0072"), ("BCSO:0031", "BCSOR:018", "BCSO:0048"),
      ("BCSO:0022", "BCSOR:001", "BCSO:0023"), ("BCSO:0023", "BCSOR:064", "BCSO:0287")],
     [("BCSO:0066", "BCSOR:018", "BCSO:0072"), ("BCSO:0072", "BCSOR:018", "BCSO:0048"),
      ("BCSO:0072", "BCSOR:025", "BCSO:0074")],
     ["P003", "P004"]),
    ("Leaving the viability envelope is decompensation; positive feedback accelerates it",
     [("BCSO:0020", "BCSOR:024", "BCSO:0074"), ("BCSO:0036", "BCSOR:025", "BCSO:0074"),
      ("BCSO:0016", "BCSOR:018", "BCSO:0020")],
     [("BCSO:0073", "BCSOR:025", "BCSO:0074"), ("BCSO:0069", "BCSOR:025", "BCSO:0074"),
      ("BCSO:0074", "BCSOR:044", "BCSO:0065"), ("BCSO:0074", "BCSOR:064", "BCSO:0287"),
      ("BCSO:0285", "BCSOR:066", "BCSO:0020")],
     ["P001", "P004"]),
    ("After transfusion, in-range output is judged against robustness and reserve before recovery",
     [("BCSO:0044", "BCSOR:019", "BCSO:0061"), ("BCSO:0025", "BCSOR:027", "BCSO:0042"),
      ("BCSO:0024", "BCSOR:064", "BCSO:0233"), ("BCSO:0234", "BCSOR:029", "BCSO:0024")],
     [("BCSO:0136", "BCSOR:021", "BCSO:0057"), ("BCSO:0157", "BCSOR:044", "BCSO:0235"),
      ("BCSO:0235", "BCSOR:050", "BCSO:0165"), ("BCSO:0235", "BCSOR:018", "BCSO:0050"),
      ("BCSO:0235", "BCSOR:018", "BCSO:0069"), ("BCSO:0235", "BCSOR:018", "BCSO:0161"),
      ("BCSO:0226", "BCSOR:001", "BCSO:0165")],
     ["P005", "P009", "P010"]),
]

# ---------------------------------------------------------------- B. numbers from records (proxy mode)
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
CONTROLLED = {120}          # samples taken after haemorrhage control and transfusion
OBSERVED = {"loss", "HR", "SBP", "MAP", "Lac", "UO", "SI"}   # what the case carries; DO2, BD, CO, Cr are absent


# ================================================================ helpers
def first_number(text):
    match = re.search(r"-?\d+(?:\.\d+)?", text)
    return float(match.group()) if match else None


def parse_value(text):
    """Read a field-16 value cell into {op, lo, hi}. Returns None when the cell has no number."""
    t = text.strip().lower()
    head = re.split(r"\bfor\b|\(", t)[0]
    nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", head)]
    if not nums:
        return None
    op = "~"
    if re.match(r"^(above|more than|greater than|over)\b", t):
        op = ">"
    elif re.match(r"^(at least|or more)\b", t) or re.search(r"\bor (above|more)\b", t):
        op = ">="
    elif re.match(r"^(below|less than|under)\b", t):
        op = "<"
    elif re.match(r"^(up to|at most)\b", t) or re.search(r"\bor less\b", t):
        op = "<="
    lo, hi = (nums[0], nums[1]) if (" to " in head and len(nums) >= 2) else (nums[0], nums[0])
    if lo > hi:
        lo, hi = hi, lo
    return {"op": op, "lo": lo, "hi": hi}


def tri_and(*values):
    if any(v is False for v in values):
        return False
    if all(v is True for v in values):
        return True
    return None


def tri_or(*values):
    if any(v is True for v in values):
        return True
    if all(v is False for v in values):
        return False
    return None


def tri_not(v):
    return None if v is None else (not v)


def above(x, p):
    """x above a threshold or band: TRUE above hi, FALSE below lo, UNKNOWN inside a band."""
    if x > p["hi"]:
        return True
    if x < p["lo"]:
        return False
    if p["lo"] == p["hi"]:
        return False if p["op"] in (">", "~") else True    # 'above 2' at exactly 2 is not above
    return None


def below(x, p):
    if x < p["lo"]:
        return True
    if x > p["hi"]:
        return False
    if p["lo"] == p["hi"]:
        return False if p["op"] in ("<", "~") else True
    return None


def inside(x, p):
    return p["lo"] <= x <= p["hi"]


def fmt(v):
    return {True: "TRUE", False: "FALSE", None: "UNKNOWN"}[v]


def short(v):
    return {True: "T", False: "F", None: "U"}[v]


# ================================================================ loading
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
    record_links = {(cid, l["relation"], l["target"]) for cid, r in records.items() for l in r["links"]}
    return classes, records, params, edges, record_links


class Source:
    """Field-16 reader restricted to a set of visible modules. Logs every read and every gap."""

    def __init__(self, classes, records, params, modules):
        self.classes, self.records, self.params, self.modules = classes, records, params, modules
        self.gaps = {}       # (term, record, field, kind) -> issue text
        self.reads = {}      # term -> set of "cid symbol = value"

    def visible(self, cid):
        return cid in self.records and self.classes[cid]["module"] in self.modules

    def label(self, cid):
        return f"{cid} {self.classes[cid]['label']}"

    def gap(self, term, cid, field, kind, issue):
        issues = self.gaps.setdefault((term, cid, field, kind), [])
        if issue not in issues:
            issues.append(issue)

    def field_text(self, cid, number):
        return self.records[cid]["sections"].get(number, ("", ""))[1] if cid in self.records else ""

    def param(self, term, cid, symbol, name_has=None, observable=None):
        """Parsed field-16 row, or None (gap logged). observable not in the case -> None (case gap)."""
        if not self.visible(cid):
            self.gap(term, cid, "record", "not written" if cid not in self.records else "module not visible",
                     f"owner {self.label(cid)} is outside the visible modules")
            return None
        rows = self.params.get((cid, symbol), [])
        if name_has:
            rows = [r for r in rows if name_has in r["name"].lower()]
        if not rows:
            body = self.field_text(cid, PARAMETERS)
            extra = " (field 16 is 'Not warranted')" if body.lower().startswith("not warranted") else ""
            self.gap(term, cid, "16", "record gap", f"no `{symbol}` row{f' matching {name_has!r}' if name_has else ''}{extra}")
            return None
        row = rows[0]
        parsed = parse_value(row["value"])
        if parsed is None:
            self.gap(term, cid, "16", "record gap", f"`{symbol}` value '{row['value']}' has no number")
            return None
        self.reads.setdefault(term, set()).add(f"{cid} {symbol} = {row['value']} {row['unit']} {row['basis']}")
        if observable and observable not in OBSERVED:
            self.gap(term, cid, "16", "case gap", f"`{symbol}` needs {observable}, which the synthetic case does not carry")
            return None
        return dict(parsed, text=row["value"], unit=row["unit"], basis=row["basis"])

    def owner_written(self, term, owners):
        ok = any(self.visible(c) for c in owners)
        if not ok:
            self.gap(term, "/".join(owners), "record", "module not visible",
                     "no owning record is in the visible modules")
        return ok

    def not_warranted(self, term, cid, number, kind="record gap", why=""):
        text = self.field_text(cid, number)
        if text.lower().startswith("not warranted"):
            self.gap(term, cid, str(number), kind, f"field {number} is 'Not warranted'{why}")
            return True
        return False


# ================================================================ strict evaluation
def strict_eval(src):
    """Evaluate P001-P005, P009, P010 over CASE from the visible records. Returns per-time dicts."""
    rows, prev = [], None
    # thresholds, read once (gaps logged once)
    P = {}
    if src.owner_written("WithinViabilityEnvelope", ["BCSO:0020"]):
        P["env_do2"] = src.param("WithinViabilityEnvelope", "BCSO:0020", "DO2_crit", observable="DO2")
        P["env_loss"] = src.param("WithinViabilityEnvelope", "BCSO:0020", "L_crit", observable="loss")
    if src.owner_written("HardInvariantsSatisfied", ["BCSO:0181"]):
        src.not_warranted("HardInvariantsSatisfied", "BCSO:0181", PARAMETERS,
                          why=": the invariants for a haemorrhage profile are listed nowhere (0209 Domain profile field 16 has none)")
    if src.owner_written("CriticalResourcesAboveFloor", ["BCSO:0046", "BCSO:0047", "BCSO:0057"]):
        for cid in ("BCSO:0046", "BCSO:0047", "BCSO:0057"):
            floors = [r for (c, s), rs in src.params.items() if c == cid for r in rs
                      if re.search(r"floor|critical|minimum", r["name"], re.I)]
            if not floors:
                src.gap("CriticalResourcesAboveFloor", cid, "16", "record gap",
                        "claims the term in field 18 but field 16 gives no floor (resting amounts or deficit classes only)")
    if src.owner_written("UncontainedCriticalFailure", ["BCSO:0079", "BCSO:0296"]):
        src.gap("UncontainedCriticalFailure", "BCSO:0079/BCSO:0296", "16", "record gap",
                "no criterion classes an active bleed as a critical failure (FMEA scales and time limits only); "
                "before haemorrhage control the term is UNKNOWN, after control 0296 field 18 makes NOT Uncontained TRUE")
    if src.owner_written("FunctionWithinTarget", ["BCSO:0018", "BCSO:0025"]):
        P["sbp_t"] = src.param("FunctionWithinTarget", "BCSO:0018", "SBP_T", observable="SBP")
        P["uo_t"] = src.param("FunctionWithinTarget", "BCSO:0025", "UO", observable="UO")
        src.gap("FunctionWithinTarget", "BCSO:0018", "16", "record gap",
                "only a pre-haemostasis (and a brain-injury) pressure target; no target after haemorrhage control, "
                "so the pressure function is UNKNOWN at t=120")
    if src.owner_written("DeficitPersists", ["BCSO:0057"]):
        P["l_ii"] = src.param("DeficitPersists", "BCSO:0057", "L_II", observable="loss")
        P["def_lac"] = src.param("DeficitPersists", "BCSO:0057", "Lac", observable="Lac")
        src.gap("DeficitPersists", "BCSO:0057", "16", "record gap",
                "deficit ladder starts at ATLS class II (15%); a 10% loss is neither in nor out, so UNKNOWN")
    if src.owner_written("CompensationActive", ["BCSO:0065"]):
        src.gap("CompensationActive", "BCSO:0065", "16", "record gap",
                "gives loss ranges where compensation usually holds, not an observable test that a response is active; "
                "strict mode reads Control effort 0042 SI resting band instead (cross-record)")
        P["si_rest"] = src.param("CompensationActive", "BCSO:0042", "SI", name_has="rest", observable="SI")
    P["si_rest_eff"] = src.param("ControlEffortAboveBaseline", "BCSO:0042", "SI", name_has="rest", observable="SI")
    if src.owner_written("ReserveBelowFloor", ["BCSO:0050", "BCSO:0073"]):
        for sym in ("CR", "O2ER", "CRM"):
            src.param("ReserveBelowFloor", "BCSO:0050", sym, observable={"CR": "cardiac reserve", "O2ER": "O2 extraction",
                                                                         "CRM": "compensatory reserve measurement"}[sym])
        P["rbf_lac"] = src.param("ReserveBelowFloor", "BCSO:0073", "Lac", observable="Lac")
    if src.owner_written("BurdenAboveCeiling", ["BCSO:0069"]):
        P["bur_lac"] = src.param("BurdenAboveCeiling", "BCSO:0069", "Lac", observable="Lac")
        src.param("BurdenAboveCeiling", "BCSO:0069", "BD", observable="BD")
    if src.owner_written("AdverseSustainabilityTrend", ["BCSO:0223", "BCSO:0060", "BCSO:0072"]):
        if not src.not_warranted("AdverseSustainabilityTrend", "BCSO:0223", PREDICATES,
                                 why=" (Trend declines the binding); 0060 and 0072 mention the term but give no trend threshold"):
            src.gap("AdverseSustainabilityTrend", "BCSO:0223", "18", "record gap", "no trend threshold bound to P003")
    if src.owner_written("CompensationInsufficient", ["BCSO:0072", "BCSO:0073"]):
        P["hr_max"] = None
        rows72 = src.params.get(("BCSO:0072", "HR_max"), []) if src.visible("BCSO:0072") else []
        m = re.search(r"(\d+)\s*minus age", rows72[0]["value"]) if rows72 else None
        if m:
            P["hr_max"] = float(m.group(1)) - AGE
            src.reads.setdefault("CompensationInsufficient", set()).add(
                f"BCSO:0072 HR_max = {rows72[0]['value']} {rows72[0]['basis']}")
        else:
            src.gap("CompensationInsufficient", "BCSO:0072", "16", "record gap", "no HR_max rule")
        P["exh_lac"] = src.param("CompensationInsufficient", "BCSO:0073", "Lac", observable="Lac")
    if src.owner_written("ReserveAdequate", ["BCSO:0050", "BCSO:0051", "BCSO:0068", "BCSO:0283"]):
        P["rr_lac"] = src.param("ReserveAdequate", "BCSO:0051", "Lac", observable="Lac")
        src.param("ReserveAdequate", "BCSO:0068", "τ_veno")
        src.param("ReserveAdequate", "BCSO:0068", "τ_refill")
        src.gap("ReserveAdequate", "BCSO:0051/BCSO:0283", "16", "record gap",
                "replenishment times (days, weeks) and network shares are given, but no profile states which must be met "
                "within H; magnitude (0050 CR, O2ER, CRM) is not observed in the case")
    if src.owner_written("RecoveryCriteriaMet", ["BCSO:0165"]):
        P["rc_lac"] = src.param("RecoveryCriteriaMet", "BCSO:0165", "Lac", observable="Lac")
        P["rc_uo"] = src.param("RecoveryCriteriaMet", "BCSO:0165", "UO", observable="UO")
        P["rc_h"] = src.param("RecoveryCriteriaMet", "BCSO:0165", "H")
    if src.owner_written("ViableThroughoutH", ["BCSO:0226", "BCSO:0165"]):
        src.not_warranted("ViableThroughoutH", "BCSO:0226", PARAMETERS,
                          why="; H comes from 0165 (24 h, authoring judgment) and the case ends at 120 min")
    if src.owner_written("CompensationWithinSustainableBand", ["BCSO:0235"]):
        src.gap("CompensationWithinSustainableBand", "BCSO:0235", "16", "record gap",
                "term appears in field 15 only; no sustainable-band parameter in field 16 of any record")
    if src.owner_written("BurdenAcceptable", ["BCSO:0069"]):
        P["ba_lac"] = src.param("BurdenAcceptable", "BCSO:0069", "Lac", observable="Lac")
    if src.owner_written("ResidualDeficitAcceptable", ["BCSO:0094", "BCSO:0161"]):
        src.param("ResidualDeficitAcceptable", "BCSO:0161", "eGFR_CKD", observable="eGFR")
    if src.owner_written("ObligationsResolved", ["BCSO:0211"]):
        src.gap("ObligationsResolved", "BCSO:0211", "16", "case gap",
                "P008 needs the critical obligations of the episode; the case declares none (0211 field 16 is about model validation)")
    if src.owner_written("Robustness", ["BCSO:0044"]):
        src.param("Robustness", "BCSO:0044", "L_tol", observable="a second challenge")
    if src.owner_written("HeadlineNormalized", ["BCSO:0017"]):
        P["n_map"] = src.param("HeadlineNormalized", "BCSO:0017", "MAP", observable="MAP")
        P["n_hr"] = src.param("HeadlineNormalized", "BCSO:0017", "HR", observable="HR")

    g = P.get
    for t, loss, hr, sbp, mapp, lac, uo, note in CASE:
        post = t in CONTROLLED
        si = hr / sbp
        T = {}
        # ---- P001 Viable
        env_axes = []
        if "env_do2" in P:
            env_axes.append(None)   # DO2 not in case (param() returned None and logged the gap)
            loss_axis = None
            if g("env_loss") and not post:
                loss_axis = below(loss, g("env_loss"))   # below L_crit band: inside on this axis
            env_axes.append(loss_axis)
            T["WithinViabilityEnvelope"] = tri_and(*env_axes)
        else:
            T["WithinViabilityEnvelope"] = None
        T["HardInvariantsSatisfied"] = None
        T["CriticalResourcesAboveFloor"] = None
        T["NOT UncontainedCriticalFailure"] = True if (post and src.visible("BCSO:0296")) else None
        T["P001"] = tri_and(T["WithinViabilityEnvelope"], T["HardInvariantsSatisfied"],
                            T["CriticalResourcesAboveFloor"], T["NOT UncontainedCriticalFailure"])
        # ---- P002 Compensated, per function
        fp = None
        if g("sbp_t") and not post:
            fp = sbp >= g("sbp_t")["lo"]           # lower bound of the target band used as the floor
        fr = (uo >= g("uo_t")["lo"]) if g("uo_t") else None
        T["FunctionWithinTarget (pressure)"] = fp
        T["FunctionWithinTarget (renal)"] = fr
        dp = None
        if "l_ii" in P or "def_lac" in P:
            loss_axis = None
            if g("l_ii") and not post:
                loss_axis = True if loss >= g("l_ii")["lo"] else (False if loss == 0 else None)
            lac_axis = True if (g("def_lac") and above(lac, g("def_lac"))) else None
            dp = loss_axis if loss_axis is not None else lac_axis
        T["DeficitPersists"] = dp
        ca = None
        if g("si_rest") is not None and src.visible("BCSO:0065"):
            ca = si > g("si_rest")["hi"]
        T["CompensationActive"] = ca
        T["P002"] = tri_and(fp, dp, ca)
        T["P002 (renal function)"] = tri_and(fr, dp, ca)
        # ---- P003
        eff = (si > g("si_rest_eff")["hi"]) if g("si_rest_eff") else None
        T["ControlEffortAboveBaseline"] = eff
        rbf = True if (g("rbf_lac") and above(lac, g("rbf_lac"))) else None
        bac = True if (g("bur_lac") and above(lac, g("bur_lac"))) else None
        T["ReserveBelowFloor"], T["BurdenAboveCeiling"], T["AdverseSustainabilityTrend"] = rbf, bac, None
        T["P003"] = tri_and(T["P002"], eff, tri_or(rbf, bac, None))
        # ---- P004 Decompensated(t-1, t)
        exh = True if (g("exh_lac") and above(lac, g("exh_lac"))) else None
        sat = (hr >= g("hr_max")) if g("hr_max") else None
        T["CompensationInsufficient"] = tri_or(exh, sat) if ("exh_lac" in P or "hr_max" in P) else None
        if prev is None or not src.visible("BCSO:0074"):
            T["P004"] = None
        else:
            was_ok = tri_or(prev["P001"], prev["P002"])
            lost = tri_or(tri_not(T["P001"]), tri_not(fp))
            T["P004"] = tri_and(was_ok, lost, T["CompensationInsufficient"])
        # ---- P005 ReserveAdequate
        magnitude = False if rbf is True else None
        recovery_axis = None
        if post and g("rr_lac"):
            recovery_axis = False if above(lac, g("rr_lac")) else None
        any_p005_owner = any(src.visible(c) for c in ("BCSO:0050", "BCSO:0051", "BCSO:0068", "BCSO:0283"))
        T["P005"] = tri_and(magnitude, recovery_axis, None, None) if any_p005_owner else None
        # ---- P009 Recovered (evaluated in the recovery window only)
        if post:
            rcm = None
            if g("rc_lac"):
                rcm = tri_and(False if above(lac, g("rc_lac")) else True, None)   # UO criterion needs 6 h of data
            T["RecoveryCriteriaMet"] = rcm
            ba = (False if above(lac, g("ba_lac")) else None) if g("ba_lac") else None
            T["BurdenAcceptable"] = ba
            conj = [None,  # viable throughout H: P001 UNKNOWN and the window (120 min) is shorter than H
                    rcm, T["P005"], None, ba, None, None, None, None]
            T["P009"] = tri_and(*conj) if src.visible("BCSO:0235") else None
        else:
            T["RecoveryCriteriaMet"] = T["BurdenAcceptable"] = None
            T["P009"] = None
        # ---- P010 ApparentRecovery
        hn = (inside(mapp, g("n_map")) and inside(hr, g("n_hr"))) if (g("n_map") and g("n_hr")) else None
        T["HeadlineNormalized"] = hn
        p010_text = tri_and(hn, T["P009"] is not True) if src.visible("BCSO:0235") else None
        T["P010 (frozen text alone)"] = p010_text
        T["P010"] = p010_text if post else None    # 0157 field 18: only while a recovery process is under way
        rows.append(dict(t=t, loss=loss, hr=hr, sbp=sbp, mapp=mapp, lac=lac, uo=uo, si=si, note=note, T=T))
        prev = T
    return rows, P


# ================================================================ source_basis checks
def source_basis_checks(predicates, records):
    out = {}
    for pid, row in predicates.items():
        basis = split_ids(row["source_basis"].replace(";", ","))
        items = []
        for cid in basis:
            rec = records.get(cid)
            fm = split_ids(rec["fields"].get("predicates", "")) if rec else []
            f18 = rec["sections"].get(PREDICATES, ("", ""))[1] if rec else ""
            items.append((cid, rec is not None, pid in fm, pid in f18))
        extra = sorted(cid for cid, rec in records.items()
                       if pid in split_ids(rec["fields"].get("predicates", "")) and cid not in basis)
        out[pid] = {"basis": basis, "items": items, "outside": extra}
    return out


# ================================================================ main
def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--report", help="write a markdown report to this path")
    args = parser.parse_args()
    classes, records, params, edges, record_links = load()
    predicates = load_predicates()
    out, failures = [], 0

    out.append("# Gate test: baroreflex compensation in haemorrhage (M01 to M19)\n")
    out.append("Generated by `tests/case_baroreflex_hemorrhage.py` from the records, the frozen core and "
               "`graph/bcso_graph.json`. Case values are synthetic. "
               f"Records read: {len(records)} of {len(classes)}.\n")

    # ------------------------------------------------------------ A
    out.append("## A. Can the classes and links carry each reasoning step?\n")
    out.append("Each step needs its original M01-M03 links and, now, links whose source is an M04-M19 class. "
               "All must be in the graph. The last column checks the frozen source_basis of the predicates "
               "the step leans on (see A2).\n")
    out.append("| # | Step | M01-M03 links | M04-M19 links | Predicates |")
    out.append("|---|---|---|---|---|")
    sb = source_basis_checks(predicates, records)
    stale = []
    for i, (label, needed, extended, preds) in enumerate(STEPS, start=1):
        cells = []
        for group in (needed, extended):
            present = [n for n in group if n in edges]
            missing_src = [s for s, _, _ in group if s not in records]
            ok = len(present) == len(group) and not missing_src
            failures += not ok
            cells.append(f"{len(present)}/{len(group)}{'' if ok else ' FAIL'}")
            stale += [n for n in group if n in edges and n not in record_links]
        mods = sorted({classes[s]["module"] for s, _, _ in extended})
        pcell = ", ".join(f"{p} {'ok' if all(x[1] and x[2] for x in sb[p]['items']) else 'gap'}" for p in preds) or "none"
        out.append(f"| {i} | {label} | {cells[0]} | {cells[1]} ({', '.join(mods)}) | {pcell} |")
        for n in needed + extended:
            if n not in edges:
                out.append(f"|  | missing: {n[0]} {n[1]} {n[2]} | | | |")
    out.append("")
    if stale:
        out.append("Warning: these graph edges are no longer in the records' front matter (graph may be stale): "
                   + "; ".join(" ".join(n) for n in stale) + "\n")
    else:
        out.append("Every link above is also present in the records' front matter (graph and records agree).\n")

    out.append("### A2. Predicate source_basis against the records\n")
    out.append("For each predicate used: does every source_basis class have a record that lists the predicate "
               "in front matter `predicates:` and mentions it in field 18? Which records bind it without being "
               "in source_basis?\n")
    out.append("| Predicate | source_basis | Record / front matter / field 18 | Bound outside source_basis |")
    out.append("|---|---|---|---|")
    used = sorted({p for *_, ps in STEPS for p in ps})
    for pid in used:
        d = sb[pid]
        cells = "; ".join(f"{c[5:]} {'R' if r else '-'}{'F' if f else '-'}{'18' if e else '--'}" for c, r, f, e in d["items"])
        out.append(f"| {pid} | {', '.join(d['basis'])} | {cells} | {', '.join(d['outside']) or 'none'} |")
    out.append("\nR = record exists, F = predicate in front matter, 18 = predicate named in field 18.\n")

    # ------------------------------------------------------------ B
    out.append("## B. Numbers the proxy mode needs\n")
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
    if len(vals) < len(NEEDED_PARAMS):
        text = "\n".join(out) + "\n\nResult: FAIL (proxy parameters missing)\n"
        print(text)
        if args.report:
            (BASE / args.report).write_text(text, encoding="utf-8")
        sys.exit(1)

    # ------------------------------------------------------------ C strict
    gate_src = Source(classes, records, params, GATE)
    full_src = Source(classes, records, params, ALL_MODULES)
    gate_rows, _ = strict_eval(gate_src)
    full_rows, FP = strict_eval(full_src)

    out.append("\n## C. Predicates over the case timeline\n")
    out.append("Three-valued. Strict mode binds each predicate term to its owning record(s) and reads thresholds "
               "from field 16. Cells read `gate -> all`: the verdict with only M01-M03 records visible, then with "
               "all 300 records. A bold cell moved from UNKNOWN to TRUE or FALSE.\n")
    shown = ["P001", "P002", "P002 (renal function)", "P003", "P004", "P005", "P009", "P010"]
    out.append("| t (min) | Loss % | HR | SBP | MAP | Lac | UO | SI | " + " | ".join(shown) + " | Note |")
    out.append("|" + "---|" * (9 + len(shown)))
    moved = {}
    for gr, fr in zip(gate_rows, full_rows):
        cells = []
        for p in shown:
            a, b = gr["T"][p], fr["T"][p]
            cell = f"{short(a)} -> {short(b)}"
            if a is None and b is not None:
                cell = f"**{cell}**"
                moved.setdefault(p, []).append((fr["t"], fmt(b)))
            cells.append(cell)
        out.append(f"| {fr['t']} | {fr['loss']} | {fr['hr']} | {fr['sbp']} | {fr['mapp']} | {fr['lac']} | {fr['uo']} | "
                   f"{fr['si']:.2f} | " + " | ".join(cells) + f" | {fr['note']} |")
    out.append("\nP002 is evaluated for the function compensation is declared to preserve (arterial pressure, per "
               "0065 field 3); `P002 (renal function)` evaluates the same predicate for the sacrificed renal function. "
               "P009 is evaluated only in the recovery window (t=120). P010 is evaluated only while a recovery process "
               "is under way (0157 field 18); see the frozen-text finding below.\n")

    out.append("### C1. Strict terms (all records visible)\n")
    terms = ["WithinViabilityEnvelope", "HardInvariantsSatisfied", "CriticalResourcesAboveFloor",
             "NOT UncontainedCriticalFailure", "FunctionWithinTarget (pressure)", "FunctionWithinTarget (renal)",
             "DeficitPersists", "CompensationActive", "ControlEffortAboveBaseline", "ReserveBelowFloor",
             "BurdenAboveCeiling", "AdverseSustainabilityTrend", "CompensationInsufficient", "RecoveryCriteriaMet",
             "BurdenAcceptable", "HeadlineNormalized", "P010 (frozen text alone)"]
    out.append("| Term | " + " | ".join(f"t={r['t']}" for r in full_rows) + " |")
    out.append("|---|" + "---|" * len(full_rows))
    for term in terms:
        out.append(f"| {term} | " + " | ".join(fmt(r["T"][term]) for r in full_rows) + " |")

    out.append("\n### C2. Where each strict threshold came from\n")
    out.append("Rows read from field 16 (a row whose observable the case lacks is listed here and in C3).\n")
    for term in sorted(full_src.reads):
        out.append(f"- {term}: " + "; ".join(sorted(full_src.reads[term])))

    out.append("\n### C3. Terms still UNKNOWN, and why (record and field)\n")
    out.append("| Term | Record | Field | Kind | Issue |")
    out.append("|---|---|---|---|---|")
    for (term, cid, field, kind), issue in sorted(full_src.gaps.items()):
        out.append(f"| {term} | {cid} | {field} | {kind} | {'; '.join(issue)} |")
    out.append("\n`record gap`: the owning record lacks a usable parameter. `case gap`: the record has the parameter "
               "but the synthetic case does not carry the observable.\n")

    # data checks across records
    out.append("### C4. Cross-record data checks\n")
    data_notes = []
    d20 = params.get(("BCSO:0020", "DO2_crit"), [{}])[0].get("value", "")
    d60 = params.get(("BCSO:0060", "DO2_crit"), [{}])[0].get("value", "")
    m20 = re.search(r"(\d+(?:\.\d+)?)\s*per kg", d20)
    n60 = first_number(d60) if d60 else None
    if m20 and n60 and abs(float(m20.group(1)) - n60) / float(m20.group(1)) > 0.25:
        data_notes.append(f"Two critical-DO2 floors disagree by about 2x: BCSO:0020 field 16 DO2_crit '{d20}' "
                          f"(anaesthetised adults) vs BCSO:0060 Safety margin field 16 DO2_crit '{d60}' mL/kg/min "
                          "(critically ill). They may describe different populations, but no profile says which floor "
                          "applies, so CriticalResourcesAboveFloor could not be decided even with DO2 in the case.")
    lacs = sorted({(cid, r["value"]) for (cid, sym), rs in params.items() if sym == "Lac" for r in rs})
    data_notes.append("One observable, many terms: arterial lactate (threshold about 2 mmol/L) is read by "
                      + ", ".join(sorted({c for c, _ in lacs})) + ". DeficitPersists (t=120), ReserveBelowFloor, "
                      "BurdenAboveCeiling, CompensationInsufficient, ReserveAdequate, RecoveryCriteriaMet and "
                      "BurdenAcceptable all turn on it, so their verdicts are not independent evidence.")
    weak = [r["t"] for r in full_rows if r["T"]["CompensationInsufficient"] is True
            and r["T"]["FunctionWithinTarget (pressure)"] is True]
    if weak:
        data_notes.append("Weak discriminator: 0073 Exhaustion's only field-16 parameter is upper-normal lactate, so "
                          "CompensationInsufficient (and ReserveBelowFloor, hence P005 FALSE) is already TRUE at "
                          f"t={', '.join(map(str, weak))}, where pressure is still on target and P004 is not TRUE. "
                          "Exhaustion and ordinary strain are not separated by the records' numbers.")
    f18_92 = records.get("BCSO:0092", {}).get("sections", {}).get(PREDICATES, ("", ""))[1]
    if "BCSO:0092" in sb["P002"]["basis"] and "transcription error" in f18_92:
        data_notes.append("P002 source_basis lists BCSO:0092 Common-cause failure; 0092 field 18 accepts the binding "
                          "only as a caution on CompensationActive and calls the listing a likely transcription error. "
                          "Strict mode reads nothing from 0092.")
    for n in data_notes:
        out.append(f"- {n}")

    out.append("\n### C5. Circular or redundant readings (marked, not counted as support)\n")
    circ = [
        "CompensationActive (P002) and ControlEffortAboveBaseline (P003) both read the 0042 SI resting band, because "
        "0065 field 16 has no observable of its own. Inside P003 the effort conjunct is therefore implied by P002 "
        "and adds nothing.",
        "0065 field 16 L_comp ('class II, usually compensated') is not used: reading compensation from loss class "
        "would make the t=20 expectation true by construction.",
        "P004's 'compensation insufficient' is read from exhaustion (0073 lactate) or saturation (0072 HR_max), not "
        "from 'function was lost while the deficit persisted', which would be true by definition whenever function is lost.",
        "0050 CRM is defined as 0 at decompensation; using it for P005 at t=35 would derive ReserveAdequate from P004. "
        "Not used. P005 FALSE comes only from ReserveBelowFloor (0073 lactate) or the 0051 recovery-reserve lactate flag.",
        "The SI flag in 0020 field 16 is treated as a flag, not an envelope boundary (0289 field 18: a hazardous state "
        "can still be viable). Using it as a boundary would make P001 FALSE at class II.",
    ]
    for c in circ:
        out.append(f"- {c}")

    # ------------------------------------------------------------ C proxy (original)
    out.append("\n### C6. Proxy mode (original M01-M03 substitution, unchanged)\n")
    hr_max_proxy = FP.get("hr_max") or (220 - AGE)
    hr0 = CASE[0][2]
    out.append("| t (min) | Effort, HR above baseline (% of 0072 HR_max range) | SI | Envelope proxy | P002 proxy | "
               "P003 proxy | P004 proxy | P009 proxy |")
    out.append("|---|---|---|---|---|---|---|---|")
    prev = None
    verdicts, effort = [], {}
    for t, loss, hr, sbp, mapp, lac, uo, note in CASE:
        si = hr / sbp
        effort_frac = max(0.0, (hr - hr0) / (hr_max_proxy - hr0))
        effort[t] = effort_frac
        effort_above = hr - hr0 > 10
        inside_env = lac < vals["lac_normal"] and uo >= vals["uo_target"]
        map_ok = mapp >= vals["sbp_target"] * 0.6
        function_within_target = mapp >= vals["map_ref"] - 15
        envelope = True if inside_env else (False if not map_ok or lac >= 4 else None)
        deficit = loss > 0
        p002 = tri_and(function_within_target, deficit, effort_above)
        strained_extra = si >= vals["si_flag"] or lac >= vals["lac_normal"]
        p003 = tri_and(p002, effort_above, strained_extra)
        p004 = None if prev is None else (True if (prev["viable_or_comp"] and not function_within_target) else False)
        p009 = tri_and(envelope is True, lac < vals["lac_normal"], None) if t == CASE[-1][0] else None
        prev = {"viable_or_comp": bool(p002) or envelope is True}
        verdicts.append((t, p002, p003, p004, p009))
        out.append(f"| {t} | {effort_frac:.0%} | {si:.2f} | {fmt(envelope)} | {fmt(p002)} | {fmt(p003)} | {fmt(p004)} | {fmt(p009)} |")
    out.append("\nProxy mode hard-codes MAP_ref - 15 and 0.6 x SBP target (authoring judgment); strict mode does not.\n")

    # ------------------------------------------------------------ expectations
    S = {r["t"]: r["T"] for r in full_rows}
    R = {r["t"]: r for r in full_rows}
    sbp_hypo = full_src.param("expectation", "BCSO:0074", "SBP_hypo")
    l_ph2 = full_src.param("expectation", "BCSO:0074", "L_phaseII")
    si_flag = full_src.param("expectation", "BCSO:0042", "SI", name_has="flag")
    basis_p003 = sb["P003"]["basis"]
    f18_42 = records.get("BCSO:0042", {}).get("sections", {}).get(PREDICATES, ("", ""))[1]
    expect = [
        ("strict", "P002 TRUE at t=20 and t=30: SBP >= 0018 SBP_T floor, loss >= 0057 L_II, SI above 0042 resting band",
         lambda: S[20]["P002"] is True and S[30]["P002"] is True),
        ("strict", "P002 for the renal function FALSE at t=20 (UO below 0025 target): pressure is compensated while "
                   "renal function is not (level separation, step 8)",
         lambda: S[20]["P002 (renal function)"] is False),
        ("strict", "P003 TRUE at t=30 (lactate above the 0069 and 0073 ceilings; not independent, see C4)",
         lambda: S[30]["P003"] is True),
        ("strict", "P004 TRUE at t=35 and not TRUE at any earlier sample",
         lambda: S[35]["P004"] is True and all(S[t]["P004"] is not True for t in (0, 10, 20, 30))),
        ("strict", "At the P004 sample the 0074 record's own thresholds agree: SBP below SBP_hypo and loss at or past L_phaseII",
         lambda: sbp_hypo is not None and l_ph2 is not None
         and R[35]["sbp"] < sbp_hypo["lo"] and R[35]["loss"] >= l_ph2["lo"]
         and R[30]["sbp"] >= sbp_hypo["lo"]),
        ("strict", "P001 not TRUE at t=35 (collapse)", lambda: S[35]["P001"] is not True),
        ("strict", "P005 not TRUE wherever P004 is TRUE",
         lambda: all(S[t]["P005"] is not True for t in S if S[t]["P004"] is True)),
        ("strict", "P009 FALSE at t=120: 0165 recovery criterion unmet (lactate above flag)",
         lambda: S[120]["P009"] is False),
        ("strict", "P010 TRUE at t=120: MAP and HR inside 0017 resting ranges while Recovered is not TRUE",
         lambda: S[120]["P010"] is True),
        ("finding", "HR-only effort inverts at phase II: HR effort falls from t=30 to t=35 while SI stays above the "
                    "0042 strain flag (effort does not fall; HR is not an effort measure past the switch)",
         lambda: effort[35] < effort[30] and si_flag is not None and R[35]["si"] >= si_flag["lo"]),
        (("fixed", "RC-3.0: P003 source_basis includes Control effort BCSO:0042 and 0042 field 18 gives its P003 role",
          lambda: "BCSO:0042" in basis_p003 and "P003" in f18_42) if rc3_active() else
         ("finding", "P003 source_basis omits Control effort BCSO:0042, although 0042 field 18 reads P003 as using it",
          lambda: "BCSO:0042" not in basis_p003 and "P003" in f18_42)),
        ("finding", "Frozen P010 text has no precondition of a prior deficit: by its text alone it is TRUE at baseline",
         lambda: S[0]["P010 (frozen text alone)"] is True),
        ("proxy", "P002 proxy TRUE at class II (t=20)", lambda: verdicts[2][1] is True),
        ("proxy", "P003 proxy TRUE at class III (t=30)", lambda: verdicts[3][2] is True),
        ("proxy", "P004 proxy TRUE at t=35, at a loss inside or past the recorded switch and failure ranges",
         lambda: verdicts[4][3] is True and 35 >= vals["loss_switch"] and 35 >= vals["loss_crit"]),
        ("proxy", "P009 proxy not TRUE after transfusion", lambda: verdicts[5][4] is not True),
    ]
    out.append("### Expectations\n")
    out.append("Each is implied by the frozen predicate definition plus the named record parameters; `finding` rows "
               "confirm known frozen-core or modelling findings still hold.\n")
    for kind, desc, test in expect:
        try:
            ok = bool(test())
        except Exception as exc:  # a missing record or parameter is a failure, reported
            ok, desc = False, f"{desc} (error: {exc!r})"
        failures += not ok
        out.append(f"- {'PASS' if ok else 'FAIL'} [{kind}] {desc}")

    out.append("\n### Summary: strict verdicts that moved from UNKNOWN (gate only) to a value (all records)\n")
    for p in shown:
        if p in moved:
            out.append(f"- {p}: " + ", ".join(f"t={t} {v}" for t, v in moved[p]))
    still = [p for p in shown if all(r["T"][p] is None for r in full_rows)]
    out.append(f"- Still UNKNOWN at every sample: {', '.join(still) or 'none'}")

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
