#!/usr/bin/env python3
"""Recalculate published service summaries from raw CSVs, without simulators."""
import csv,hashlib,json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'
def read(name):
    with (OUT/name).open() as f:return list(csv.DictReader(f))

def main():
    d=read('datacenter_raw_runs.csv')
    r=read('resource_service_raw_runs.csv')
    s=read('datacenter_capacity_sweep.csv')
    p=read('datacenter_same_hardware_paired.csv')
    seeds=sorted({int(x['seed']) for x in p})
    assert len(p)==192 and len(seeds)==24
    assert all(sum(int(x['seed'])==seed for x in p)==8 for seed in seeds)
    candidate=np.array([sum(float(x['constructed_input_kwh']) for x in p if int(x['seed'])==seed) for seed in seeds])
    reference=np.array([sum(float(x['matched_input_kwh']) for x in p if int(x['seed'])==seed) for seed in seeds])
    rng=np.random.default_rng(831003)
    indices=rng.integers(0,len(seeds),size=(20000,len(seeds)))
    draws=1-candidate[indices].sum(axis=1)/reference[indices].sum(axis=1)
    summary={'domains_constructed':['D02','D03','D04','D14'],
      'd14_runs':len(d),'resource_service_runs':len(r),
      'd14_64_same_hardware_input_energy_reduction_pct':float(100*(1-candidate.sum()/reference.sum())),
      'd14_64_same_hardware_energy_reduction_seed_cluster_ci95_pct':(100*np.quantile(draws,[.025,.975])).tolist(),
      'd14_64_same_hardware_energy_bootstrap':{
        'rng':'numpy.random.default_rng PCG64','rng_seed':831003,'replicates':20000,
        'resample_units':'24 seed clusters; each contains all eight matched environmental regimes',
        'clusters_per_resample':24,'sampling':'with replacement, paired candidate/reference cluster indices',
        'statistic':'100 * (1 - sum(candidate metered grid-input kWh) / sum(matched-reference metered grid-input kWh))',
        'not_used':'mean of per-case percentage reductions',
        'interval':'percentile bootstrap; NumPy quantile at0.025 and0.975, default linear interpolation',
        'seed_order':seeds,'candidate_energy_kwh_by_seed':candidate.tolist(),
        'reference_energy_kwh_by_seed':reference.tolist(),
        'input_file':'datacenter_same_hardware_paired.csv',
        'input_sha256':hashlib.sha256((OUT/'datacenter_same_hardware_paired.csv').read_bytes()).hexdigest(),
        'numpy_version':np.__version__},
      'd14_64_energy_reduction_every_seed_regime':all(float(x['difference_kwh'])<0 for x in p),
      'd14_max_battery_residual_kwh':max(float(x['maximum_battery_balance_residual_kwh']) for x in d),
      'd14_max_heat_residual_kw':max(float(x['maximum_heat_balance_residual_kw']) for x in d),
      'd14_max_electrical_shortfall_kw':max(float(x['maximum_electrical_shortfall_kw']) for x in d),
      'resource_max_conservation_residual':max(float(x['maximum_conservation_residual']) for x in r),
      'd14_all_run_full_service_tested_loads':{name:[float(x['load_node_equiv']) for x in s if x['design']==name and x['all_runs_full_service']=='True'] for name in sorted({x['design'] for x in s})},
      'resource_original_peak_optimistic_service_bound':{},
      'named_market_systems_executed':[],'universal_market_superiority_established':False}
    for domain in ('D02','D03','D04'):
        subset=[x for x in r if x['domain']==domain and x['arm']=='original_resources' and x['load_scale']=='1.0']
        bounds=[float(x['original_perfect_information_source_bound'])/float(x['requested_native_units']) for x in subset]
        summary['resource_original_peak_optimistic_service_bound'][domain]={'minimum_fraction':min(bounds),'maximum_fraction':max(bounds),'assumptions':'Zero burden, complete initial-reserve consumption, perfect information; source-inflow plus initial stock is an optimistic conservation upper bound.'}
    (OUT/'construction_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({'energy_reduction_pct':summary['d14_64_same_hardware_input_energy_reduction_pct'],'ci95':summary['d14_64_same_hardware_energy_reduction_seed_cluster_ci95_pct'],'total_runs':len(d)+len(r)},indent=2))

if __name__=='__main__':main()
