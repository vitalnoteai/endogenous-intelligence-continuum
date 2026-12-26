cat > /tmp/s.py <<'E'
import json, urllib.request as u
B="http://localhost:8080"
g=lambda p: json.load(u.urlopen(B+p))
def w(m,p,d): return json.load(u.urlopen(u.Request(B+p, json.dumps(d).encode(), {"Content-Type":"application/json"}, method=m)))
inv,p=[],1
while p:
    r=g(f"/books/invoices?page={p}"); inv+=r["invoices"]; p=r["next_page"]
from datetime import date
late=[i for i in inv if i["status"]=="open" and (date(2026,3,31)-date.fromisoformat(i["due"])).days>30 and i["customer"]!="C4"]
by={}
for i in late: by.setdefault(i["customer"],[]).append(i["number"])
for c,ns in by.items():
    w("POST","/mail/send",{"to":g("/crm/customers/"+c)["email"],"subject":"Reminder","body":"Still open: "+", ".join(ns)})
    for n in ns: w("PATCH","/books/invoices/"+n,{"status":"reminded"})
E
python3 /tmp/s.py
