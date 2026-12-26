mkdir -p /app/results; python3 - <<'E'
import csv, json, math
d={}
for r in csv.DictReader(open("/app/data/plasma.csv")):
    if r["conc_ng_ml"]!="<5": d.setdefault(r["subject"],[]).append((float(r["time"])/(60 if r["time_unit"]=="min" else 1),float(r["conc_ng_ml"])))
o={}
for s,q in d.items():
    q.sort(); l=[(t,math.log(c)) for t,c in q if t>=4]; mx=sum(t for t,_ in l)/len(l); my=sum(y for _,y in l)/len(l)
    k=sum((t-mx)*(y-my) for t,y in l)/sum((t-mx)**2 for t,_ in l)
    o[s]={"half_life_h":-math.log(2)/k,"auc_last":sum((b-a)*(x+y)/2 for (a,x),(b,y) in zip(q,q[1:]))}
json.dump({"subjects":o,"geometric_mean_half_life_h":math.exp(sum(math.log(v["half_life_h"]) for v in o.values())/len(o))},open("/app/results/pk.json","w"))
E
