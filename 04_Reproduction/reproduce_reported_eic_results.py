#!/usr/bin/env python3
"""Reproduce descriptive outcomes directly from the manuscript's archived EIC JSON files.

Python 3 standard library only. This is a data-level recalculation, not a new simulation.
"""
from pathlib import Path
import json, math, statistics

root=Path(__file__).resolve().parents[1]
a=json.loads((root/'03_Data/EIC/causal_discovery_validation.json').read_text())
b=json.loads((root/'03_Data/EIC/unified_comparison.json').read_text())
trials=a['trials']; rows=b['rows']
assert len(trials)==40, f'Expected 40 trials, got {len(trials)}'
assert len(rows)==15, f'Expected 15 controller runs, got {len(rows)}'

hidden=[x for x in trials if x['hidden']]
controls=[x for x in trials if not x['hidden']]
correct=[x for x in hidden if x['correct']]
false=[x for x in controls if x['promoted']]
assert len(hidden)==20 and len(controls)==20

def wilson(k,n,z=1.959963984540054):
    p=k/n
    den=1+z*z/n
    center=(p+z*z/(2*n))/den
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return center-half,center+half

print('STRUCTURAL DISCOVERY')
print('Hidden-edge identification:',len(correct),'/',len(hidden),f'({len(correct)/len(hidden):.2%})')
print('Wilson 95% CI:',tuple(round(100*x,2) for x in wilson(len(correct),len(hidden))))
print('False promotions:',len(false),'/',len(controls))
print('False promotion Wilson 95% CI:',tuple(round(100*x,2) for x in wilson(len(false),len(controls))))
bef=statistics.mean(x['prediction_loss_before'] for x in correct)
aft=statistics.mean(x['prediction_loss_after'] for x in correct)
print('Successful-case error, before:',f'{bef:.8f}','after:',f'{aft:.8f}','reduction:',f'{100*(1-aft/bef):.2f}%')
print()

policies=['integrated','recursive_global','reactive','current_only','observation_only']
means={}
print('CONTROLLER COMPARISON: mean across three severe-profile seeds')
for m in policies:
    rs=[r for r in rows if r['mode']==m]
    assert len(rs)==3, (m,len(rs))
    vals={k:statistics.mean(r[k] for r in rs) for k in ['integrated_deficit','decompensation_ticks','intervention_cost','counterfactual_transitions']}
    means[m]=vals
    print(f"{m:18s} deficit={vals['integrated_deficit']:.6f} decomp_ticks={vals['decompensation_ticks']:.2f} cost={vals['intervention_cost']:.3f} planning_transitions={vals['counterfactual_transitions']:.2f}")

print('\nDEFICIT REDUCTION OF INTEGRATED CONTROL')
for m in ['reactive','current_only','recursive_global']:
    d=100*(1-means['integrated']['integrated_deficit']/means[m]['integrated_deficit'])
    print(f'versus {m}: {d:.2f}%')
assert len(correct)==19 and len(false)==0
assert abs(means['integrated']['integrated_deficit']-0.009537)<1e-6
assert abs(100*(1-means['integrated']['integrated_deficit']/means['reactive']['integrated_deficit'])-96.98)<0.01
print('\nData-level checks: PASS')
