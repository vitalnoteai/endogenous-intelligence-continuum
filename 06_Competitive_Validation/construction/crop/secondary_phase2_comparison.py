"""Requested secondary arithmetic against the unchanged Phase 2 strongest arm.

No controller reselection, new simulation, new seed or changed threshold occurs.
This contrast was requested after final evaluation and is labeled secondary.
"""
from pathlib import Path
import json,numpy as np,hashlib
ROOT=Path(__file__).resolve().parent
p=json.loads((ROOT/'final_frozen/protocol.json').read_text());rows=[json.loads(x)for x in (ROOT/'final_frozen/rows.jsonl').read_text().splitlines()]
a='localized_mpc_construction';b='phase2_strong_reference';lookup={(r['arm'],r['year'],r['soil']):r for r in rows};out={}
for metric in ['yield_part_t_ha','gross_irrigation_mm']:
 d=np.array([np.mean([lookup[a,y,s][metric]-lookup[b,y,s][metric]for s in p['soils']])for y in p['unused_final_years']])
 rng=np.random.default_rng(p['statistics']['seed']);draws=rng.choice(d,size=(p['statistics']['bootstrap_repetitions'],len(d)),replace=True).mean(axis=1)
 out[metric]={'mean':float(np.mean(d)),'ci95_two_sided':[float(x)for x in np.quantile(draws,[.025,.975])],'lower_one_sided_95':float(np.quantile(draws,.05)),'upper_one_sided_95':float(np.quantile(draws,.95)),'paired_year_means':{str(y):float(v)for y,v in zip(p['unused_final_years'],d)}}
result={'status':'SECONDARY_ADDITIONAL_CONTRAST','disclosure':'Requested after final results against the unchanged Phase 2 strongest configuration. Not one of the five contrasts listed at the final freeze. Uses only the existing frozen rows; no new execution, arm selection, parameter tuning, seed or threshold change.','left':a,'right':b,'statistics':p['statistics'],'original_thresholds':p['qualification'],'contrasts':out,'meets_original_numerical_gate_as_secondary':bool(out['yield_part_t_ha']['lower_one_sided_95']>.1 and out['gross_irrigation_mm']['upper_one_sided_95']<5),'frozen_rows_sha256':hashlib.sha256((ROOT/'final_frozen/rows.jsonl').read_bytes()).hexdigest(),'frozen_protocol_sha256':hashlib.sha256((ROOT/'final_frozen/protocol.json').read_bytes()).hexdigest()}
(ROOT/'SECONDARY_PHASE2_COMPARISON.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
