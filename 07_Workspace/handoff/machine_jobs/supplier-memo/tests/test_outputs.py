
import csv, sys, re
wrong = []; want = {"Aldermed": 102660.0, "Brookfield": 97620.0, "Corvita": 91800.0, "Deltacare": 104400.0}
try: rows = {r["supplier"].strip(): float(r["total_eur"]) for r in csv.DictReader(open("/app/out/totals.csv"))}
except Exception as e: rows = {}; wrong.append(f"totals.csv cannot be read: {e}")
for s, x in want.items():
    if rows and abs(rows.get(s, 0) - x) > 0.5: wrong.append(f"{s}: {rows.get(s)}, wanted {x}")
try: memo = open("/app/out/memo.md").read()
except Exception: memo = ""; wrong.append("no memo.md")
if memo:
    if len(memo.split()) > 330: wrong.append(f"memo has {len(memo.split())} words")
    for s in want:
        if s.lower() not in memo.lower(): wrong.append(f"memo does not name {s}")
    if not re.search(r"certif|approv|recall|licen", memo, re.I): wrong.append("memo does not say why the cheapest (Corvita, no valid certificate) is not taken")
    if not re.search(r"(take|choose|recommend|go with|award|select)[^.\n]{0,80}Brookfield|Brookfield[^.\n]{0,80}(recommend|chosen|choice|best|selected)", memo, re.I): wrong.append("memo does not recommend Brookfield")
print("; ".join(wrong) or "all as wanted"); sys.exit(bool(wrong))
