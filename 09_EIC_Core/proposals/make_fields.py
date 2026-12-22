"""A proposal, not a change: amounts, durations and conditions of six BCSO records as fields that code can read.

    python proposals/make_fields.py            writes proposals/bcso_fields.csv; the records themselves are only read
    python proposals/make_fields.py --check    says whether every value still stands in the record it came from

Each row holds the words of the record it was read from. A row whose words are not in that field of that record, or whose numbers are not in
those words, is refused. What a record does not say is left blank. Which words belong to which column was decided by the engineer.
"""
import argparse
import csv
import io
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
RECORDS = HERE.parents[1] / "08_BCSO_Class_Baseline" / "records"
COLUMNS = ("class", "label", "row", "sort", "says", "low", "high", "unit", "about", "holds_for", "basis", "field", "words")
# sort:  amount | duration | condition
# says:  for a duration  lasts, starts after, recovers in, repeats every, develops over
#        for an amount   uses per time, acts below, acts above, aims at, changes by
#        for a condition comes first, goes on, ends by itself, reversed by stopping, is compared with, ends in a choice
READ = [
    ("BCSO:0055", "condition", "comes first", "", "", "", "", 4, "A declared resource."),
    ("BCSO:0055", "condition", "goes on", "", "", "", "", 4, "A system activity that uses it, over an interval."),
    ("BCSO:0055", "amount", "uses per time", 200, 300, "mL/min", "resting whole body, oxygen", 16, "resting whole-body oxygen consumption | VO2 | about 200 to 300 | mL/min | [S1, high]"),
    ("BCSO:0055", "amount", "acts below", 1.5, 1.5, "g/L", "fibrinogen, major haemorrhage", 16, "fibrinogen level prompting replacement in major haemorrhage | Fib_trig | about 1.5 | g/L | [S5, moderate]"),
    ("BCSO:0056", "condition", "comes first", "", "", "", "", 4, "A depleted resource or reserve."),
    ("BCSO:0056", "condition", "goes on", "", "", "", "", 4, "A process that adds to it over an interval."),
    ("BCSO:0056", "duration", "recovers in", 1, 3, "d", "plasma volume, after haemorrhage", 16, "plasma volume restoration after haemorrhage | T_pl | about 1 to 3 | days | [S1, high]"),
    ("BCSO:0056", "duration", "recovers in", 3, 6, "wk", "red cell mass", 16, "red cell mass restoration | T_rbc | about 3 to 6 | weeks | [S1, high]"),
    ("BCSO:0056", "amount", "acts below", 7, 7, "g/dL", "haemoglobin, critically ill", 16, "restrictive transfusion threshold, critically ill | Hb_trig | 7 | g/dL | [S4, high]"),
    ("BCSO:0227", "condition", "comes first", "", "", "", "", 4, "An initiating event or action."),
    ("BCSO:0227", "duration", "starts after", 1, 1, "s", "vagal baroreflex, heart rate", 16, "vagal baroreflex heart-rate latency | L_vagal | about 1 | s | [S1, moderate]"),
    ("BCSO:0328", "condition", "goes on", "", "", "", "", 4, "Continued or repeated exposure to the agonist or messenger"),
    ("BCSO:0328", "condition", "reversed by stopping", "", "", "", "", 4, "Usually recovery of response after withdrawal"),
    ("BCSO:0328", "duration", "develops over", 10, 60, "min", "receptor internalization", 16, "time constant of receptor internalization | tau_internal | about 10 to 60 | min | [S2, high]"),
    ("BCSO:0328", "duration", "develops over", "", "", "", "receptor downregulation", 16, "time scale of receptor downregulation | tau_down | hours to days | h | [S2, high]"),
    ("BCSO:0328", "duration", "develops over", "", "", "", "agonist-induced uncoupling", 16, "time constant of agonist-induced uncoupling | tau_uncouple | seconds to minutes | min | [S1, high]"),
    ("BCSO:0328", "amount", "changes by", 50, 50, "%", "beta-1 receptor density, chronic heart failure", 16, "beta-1 receptor density reduction in chronic heart failure | dR_beta1 | about 50 | percent of control | [S3, high]"),
    ("BCSO:0456", "condition", "comes first", "", "", "", "", 4, "A prior assessment fixing a baseline."),
    ("BCSO:0456", "condition", "comes first", "", "", "", "", 4, "An intervention or declared interval since then."),
    ("BCSO:0456", "condition", "is compared with", "", "", "", "", 4, "An expected response or target."),
    ("BCSO:0456", "condition", "ends in a choice", "", "", "", "", 4, "A decision output among continue, modify, escalate, stop."),
    ("BCSO:0456", "duration", "repeats every", 30, 30, "min", "capillary refill, one trial protocol", 16, "capillary refill reassessment interval in ANDROMEDA-SHOCK | Δt_CRT | 30 | minutes | [S4, high]"),
    ("BCSO:0456", "duration", "repeats every", 2, 2, "h", "lactate, one trial protocol", 16, "lactate reassessment interval in ANDROMEDA-SHOCK lactate arm | Δt_lac | 2 | hours | [S4, high]"),
    ("BCSO:0456", "amount", "acts above", 2, 2, "mmol/L", "initial lactate", 16, "initial lactate above which remeasurement is due | L_trig | 2 | mmol/L | [S3, high]"),
    ("BCSO:0456", "amount", "aims at", 65, 65, "mm[Hg]", "mean arterial pressure, septic shock on vasopressors", 16, "mean arterial pressure target in septic shock on vasopressors | MAP_target | 65 | mmHg | [S2, high]"),
    ("BCSO:0508", "condition", "comes first", "", "", "", "", 4, "A preceding excursion in an excitable system"),
    ("BCSO:0508", "condition", "ends by itself", "", "", "", "", 4, "Spontaneous resolution over a time scale set by recovery kinetics, without external resupply."),
    ("BCSO:0508", "condition", "is compared with", "", "", "", "", 4, "A declared stimulus form"),
    ("BCSO:0508", "duration", "lasts", 200, 250, "ms", "ventricle, healthy", 16, "ventricular effective refractory period in healthy myocardium | ERP_v | about 200 to 250 | ms | [S2, high]"),
    ("BCSO:0508", "duration", "lasts", 1, 2, "ms", "neuron, absolute", 16, "neuronal absolute refractory period | ARP_n | about 1 to 2 | ms | [S4, high]"),
    ("BCSO:0508", "duration", "lasts", 50, 50, "ms", "ventricle, relative", 16, "relative refractory period of ventricular muscle | RRP_v | about 50 | ms | [S2, high]"),
]


def fields(id):
    """The numbered fields of one record, as text."""
    (path,) = RECORDS.glob(f"M*/{id.replace(':', '_')}_*.md")
    parts = re.split(r"(?m)^#+ (?=\d+\b)", path.read_text(encoding="utf-8"))
    return path.stem.split("_", 2)[2].replace("_", " "), {int(re.match(r"\d+", p)[0]): p for p in parts[1:]}


def rows():
    out, counts = [], {}
    for id, sort, says, low, high, unit, holds, field, words in READ:
        label, there = fields(id)
        if words not in there.get(field, ""):
            raise ValueError(f"{id}, field {field}: these words are not in the record: {words}")
        cells = [c.strip() for c in words.split("|")]
        value = cells[2] if len(cells) > 2 else ""
        numbers = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", value)]
        given = [float(x) for x in (low, high) if x != ""]
        if given and set(given) != set(numbers) or not given and numbers:
            raise ValueError(f"{id}: {given} does not match the record's {value!r}")
        counts[id] = counts.get(id, 0) + 1
        out.append(dict(zip(COLUMNS, (id, label, counts[id], sort, says, low, high, unit, ("yes" if "about" in value else "no") if given else "", holds, re.sub(r"[\[\]]", "", cells[-1]) if len(cells) > 2 else "", field, words))))
    return out


def text():
    f = io.StringIO()
    w = csv.DictWriter(f, COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows())
    return f.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--check", action="store_true")
    a, path = p.parse_args(), HERE / "bcso_fields.csv"
    if a.check:
        same = path.read_text(encoding="utf-8") == text()
        print("every value stands in its record" if same else "the file and the records differ")
        sys.exit(not same)
    path.write_text(text(), encoding="utf-8")
    print(f"{len(READ)} rows")
