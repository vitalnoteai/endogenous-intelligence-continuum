from pathlib import Path
import json,numpy as np,hashlib
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'final_frozen'
p=json.loads((OUT/'protocol.json').read_text());rows=[json.loads(x)for x in (OUT/'rows.jsonl').read_text().splitlines()]
if len(rows)!=p['case_count']or any(r['exit_code']for r in rows):raise RuntimeError('Final analysis requires every specified case; failures cannot be dropped')
lookup={(r['arm'],r['year'],r['soil']):r for r in rows}
if len(lookup)!=p['case_count']:raise RuntimeError('Duplicate final cases')
means={}
for arm in p['arms']:
 a=[r for r in rows if r['arm']==arm]
 means[arm]={k:float(np.mean([r[k]for r in a]))for k in ['yield_part_t_ha','gross_irrigation_mm','irrigation_mm','elapsed_seconds','planning_replans','planning_rollouts']}
 means[arm]['minimum_case_yield_t_ha']=min(r['yield_part_t_ha']for r in a)
 means[arm]['all_guards_pass']=all(all(r['guardrails'].values())for r in a)
comparisons=[]
for c in p['comparisons']:
 contrasts={}
 for metric in ['yield_part_t_ha','gross_irrigation_mm']:
  values=np.array([np.mean([lookup[c['left'],y,s][metric]-lookup[c['right'],y,s][metric]for s in p['soils']])for y in p['unused_final_years']])
  rng=np.random.default_rng(p['statistics']['seed']);draws=rng.choice(values,size=(p['statistics']['bootstrap_repetitions'],len(values)),replace=True).mean(axis=1)
  contrasts[metric]={'mean':float(np.mean(values)),'ci95_two_sided':[float(x)for x in np.quantile(draws,[.025,.975])],'lower_one_sided_95':float(np.quantile(draws,.05)),'upper_one_sided_95':float(np.quantile(draws,.95)),'paired_year_means':{str(y):float(v)for y,v in zip(p['unused_final_years'],values)}}
 differences=[{'year':y,'soil':s,'yield_difference_t_ha':lookup[c['left'],y,s]['yield_part_t_ha']-lookup[c['right'],y,s]['yield_part_t_ha']}for y in p['unused_final_years']for s in p['soils']]
 qualify=contrasts['yield_part_t_ha']['lower_one_sided_95']>.1 and contrasts['gross_irrigation_mm']['upper_one_sided_95']<5 and means[c['left']]['all_guards_pass']and means[c['right']]['all_guards_pass']
 comparisons.append({**c,'contrasts':contrasts,'qualified_original_margin':bool(qualify),'individual_cases_won':sum(x['yield_difference_t_ha']>1e-9 for x in differences),'individual_cases_lost':sum(x['yield_difference_t_ha']< -1e-9 for x in differences),'worst_case':min(differences,key=lambda x:x['yield_difference_t_ha']),'case_differences':differences})
result={'protocol_sha256':hashlib.sha256((OUT/'protocol.json').read_bytes()).hexdigest(),'rows_sha256':hashlib.sha256((OUT/'rows.jsonl').read_bytes()).hexdigest(),'final_cases':len(rows),'weather_year_clusters':len(p['unused_final_years']),'all_final_guards_pass':all(all(r['guardrails'].values())for r in rows),'means':means,'comparisons':comparisons,'commercial_comparator_executed':False}
(OUT/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'means':means,'contrasts':[{'name':c['name'],'mean':c['contrasts']['yield_part_t_ha']['mean'],'ci95':c['contrasts']['yield_part_t_ha']['ci95_two_sided'],'lower95':c['contrasts']['yield_part_t_ha']['lower_one_sided_95'],'qualified':c['qualified_original_margin']}for c in comparisons]},indent=2))
