"""Export observed results and claim gates without source archives or raw traces."""
from pathlib import Path
import json,hashlib
p=Path(__file__).parent
s=json.loads((p/'results/summary.json').read_text())
a=json.loads((p/'results/assembly_runs.json').read_text())
obj={'system':'D15 battery construction revision','evidence_type':'executed computational model',
 'physical_product_validation':False,'universal_competitor_superiority':False,
 'service_cases':s['service_case_count'],'service_passes':s['service_cases_passed'],
 'peak_brackets':s['peak_case_count'],'peak_simulations':s['peak_simulation_count'],
 'module_service':'250kW net for4h/day;72h;dailySOCrestored',
 'assembly':{'AC_V':480,'net_kW':1000,'net_kWh_per_day':4000,'cases':len(a),'passed':sum(x['all_block_guards_pass'] for x in a),
 'cells':6300,'PCS_channels':20,'cooling_loops':8,
 'reference_net_RTE_range':[min(x['net_RTE'] for x in a if x['envelope']=='reference'),max(x['net_RTE'] for x in a if x['envelope']=='reference')]},
 'manufacturer_targets':{'Tesla_Megapack_4h':{'published_AC_kW':979,'published_energy_kWh':3916,'published_RTE':.937,
 'power_energy_exceeded_in_model':True,'RTE_exceeded_in_model':False,'physical_comparison_complete':False}},
 'scope':'Preserved original experiments; new held-out seeds; full auxiliary accounting. Component-rating, charging-curve, thermal calibration, cost and hardware validation remain requirements.',
 'frozen_protocol_sha256':hashlib.sha256((p/'frozen_protocol.json').read_bytes()).hexdigest()}
(p/'public_summary.json').write_text(json.dumps(obj,indent=2)+'\n')
