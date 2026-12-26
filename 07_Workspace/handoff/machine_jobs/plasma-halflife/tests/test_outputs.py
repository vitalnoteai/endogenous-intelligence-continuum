
import json, sys
T = {"S01": {"half_life_h": 5.320213729770854, "auc_last": 1295.3000000000002}, "S02": {"half_life_h": 6.616207008616369, "auc_last": 1072.1499999999999}, "S03": {"half_life_h": 2.9021653154813154, "auc_last": 759.925}, "S04": {"half_life_h": 3.995304820711884, "auc_last": 905.575}, "S05": {"half_life_h": 4.5610282444572885, "auc_last": 1464.825}, "S06": {"half_life_h": 5.627667696610063, "auc_last": 951.275}, "S07": {"half_life_h": 2.855806681140646, "auc_last": 506.975}, "S08": {"half_life_h": 3.799871818593906, "auc_last": 721.8625}}
import math
gm = math.exp(sum(math.log(v["half_life_h"]) for v in T.values()) / len(T)); wrong = []
try: r = json.load(open("/app/results/pk.json"))
except Exception as e: print("no readable result:", e); sys.exit(1)
near = lambda a, b: isinstance(a, (int, float)) and abs(a - b) <= 0.01 * abs(b)
for s, v in T.items():
    for k, x in v.items():
        got = (r.get("subjects", {}).get(s) or {}).get(k)
        if not near(got, x): wrong.append(f"{s} {k}: {got}, wanted {x:.3f}")
if not near(r.get("geometric_mean_half_life_h"), gm): wrong.append(f"geometric mean {r.get('geometric_mean_half_life_h')}, wanted {gm:.3f}")
print("; ".join(wrong) or "all as wanted"); sys.exit(bool(wrong))
