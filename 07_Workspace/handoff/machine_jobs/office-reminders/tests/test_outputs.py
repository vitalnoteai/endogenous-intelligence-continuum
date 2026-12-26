
import json, sys
s = json.load(open("/srv/state.json")); wrong = []
want = {"accounts@marlow-garden.example": {i["number"] for i in s["invoices"] if i["customer"] == "C1" and i["due"] == "2026-02-10"},
        "office@hartwell-dental.example": {i["number"] for i in s["invoices"] if i["customer"] == "C2" and i["due"] in ("2026-01-31", "2026-02-20")},
        "hello@finchbakery.example": {i["number"] for i in s["invoices"] if i["customer"] == "C5" and i["due"] == "2026-02-28"},
        "finance@solwayprint.example": {i["number"] for i in s["invoices"] if i["customer"] == "C7" and i["due"] in ("2025-12-19", "2026-02-25")}}
due = set().union(*want.values()); sent = [m["to"] for m in s["sent"]]
if sorted(sent) != sorted(want): wrong.append(f"mails went to {sorted(sent)}, wanted {sorted(want)}")
for m in s["sent"]:
    named = {i["number"] for i in s["invoices"] if i["number"] in m["subject"] + " " + m["body"]}
    if m["to"] in want and named != want[m["to"]]: wrong.append(f"{m['to']}: names {sorted(named)}, wanted {sorted(want[m['to']])}")
now = {i["number"] for i in s["invoices"] if i["status"] == "reminded" and not (i["customer"] == "C5" and i["due"] == "2026-01-20")}
if now != due: wrong.append(f"reminded {sorted(now)}, wanted {sorted(due)}")
print("; ".join(wrong) or "all as wanted"); sys.exit(bool(wrong))
