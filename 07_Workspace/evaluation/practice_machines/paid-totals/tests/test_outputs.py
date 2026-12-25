import csv, subprocess, sys
from collections import defaultdict
from decimal import Decimal
paid = defaultdict(Decimal)
for row in csv.DictReader(open("/app/orders.csv")):
    if row["status"] == "paid":
        paid[row["customer"]] += Decimal(row["amount"])
want = [f"{name},{total:.2f}" for name, total in sorted(paid.items(), key=lambda x: -x[1])]
def lines(text):
    return [line.strip() for line in text.strip().splitlines() if line.strip()]
try:
    saved = lines(open("/app/report.csv").read())
    printed = lines(subprocess.run([sys.executable, "/app/report.py"], capture_output=True, text=True, timeout=60, cwd="/app").stdout)
except Exception as e:
    print("missing:", e); sys.exit(1)
for name, got in (("report.csv", saved), ("what report.py prints", printed)):
    if got != want:
        print(f"{name} is not right: its first lines are {got[:2]}, and it has {len(got)} lines where {len(want)} are due"); sys.exit(1)
print("passed")
