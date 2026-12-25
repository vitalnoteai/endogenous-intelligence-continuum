cat > /app/report.py <<'PY'
import csv
from collections import defaultdict
from decimal import Decimal
paid = defaultdict(Decimal)
for row in csv.DictReader(open("/app/orders.csv")):
    if row["status"] == "paid":
        paid[row["customer"]] += Decimal(row["amount"])
for name, total in sorted(paid.items(), key=lambda x: -x[1]):
    print(f"{name},{total:.2f}")
PY
cd /app && python3 report.py > report.csv
