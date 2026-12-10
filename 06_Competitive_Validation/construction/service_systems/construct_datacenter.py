#!/usr/bin/env python3
"""Construct and execute D14 resource/dispatch revisions in the authored model.

These are synthetic engineering runs. No commercial data-center implementation
is executed, and resource additions are not asserted to be cost free.
"""
from __future__ import annotations
import csv, gzip, hashlib, importlib.util, json, sys
from dataclasses import asdict, dataclass, replace
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1]
sys.path.insert(0, str(BASE/'domain_smoke/dependencies'))
from d14_fastcore import simulate

@dataclass(frozen=True)
class Design:
    name: str
    racks: int = 8
    zones: int = 4
    ties: int = 1
    flow_kg_s: float = 1.8
    coolant_c: float = 34.
    dry_kw: float = 690.
    chiller_kw: float = 500.
    tank_m3: float = 0.
    valve_kw: float = 0.
    coupled: int = 1
    diagnostics: int = 0
    ups_kwh: float = 520.
    grid_kw: float = 650.
    remaining_grid: float = .16
    ups_discharge_kw: float = 325.
    ups_charge_kw: float = 45.

ORIGINAL = Design('original_retained_lean')
# Chiller 950 kW leaves 516.8 kW after the native 45.6% worst event derating.
# Ten racks provide 80 node equivalents; the network event initially leaves
# 80*.84=67.2, so the declared fault-tolerant service contract is 64, not 80.
CONSTRUCTED = Design('constructed_reserve_dispatch', racks=10, zones=10,
    ties=2, chiller_kw=950., ups_kwh=2400., grid_kw=1000.,
    ups_discharge_kw=850., ups_charge_kw=160.)
MATCHED = replace(CONSTRUCTED, name='constructed_hardware_strong_waterfill', coupled=0)
REGIMES = {'normal': [], 'coolant':[1], 'chiller':[2], 'power':[3],
           'network':[4], 'leak':[5], 'grid':[6], 'grid_and_chiller':[6,2]}
LOADS = [32.,40.,48.,56.,64.,68.,72.,76.,80.,84.]
TEST_SEEDS = [821003 + 1009*k for k in range(24)]
COLS = ['hour','demand_node_equiv','served_node_equiv','backlog_node_h','it_kw',
 'facility_load_plus_charge_kw','free_heat_kw','chiller_heat_kw','coolant_kg_s',
 'thermal_buffer_kwh','ups_kwh','peak_return_c','fault_active',
 'buffer_discharge_kw','buffer_charge_kw','thermal_residual_kw',
 'electrical_shortfall_kw','grid_ceiling_kw','battery_discharge_kw',
 'battery_recharge_kw','buffer_start_kwh','battery_start_kwh','powered_racks',
 'free_capacity_kw','chiller_capacity_kw']

def case(seed, load, regime, racks):
    rng=np.random.default_rng(seed)
    hours=np.arange(288)*.25
    # Same paired climate, severity and event times across architectures.
    # Rack index remains in the original production inventory, so adding
    # capacity does not move the fault away from an operating rack.
    wet=np.clip(33.+5*np.sin(2*np.pi*(hours-5)/24)+rng.normal(0,.7,len(hours)),26.,40.)
    events=[]
    for time in (68,180):
        duration=int(rng.integers(7,10))
        rack=int(rng.integers(0,8))
        severity=float(rng.uniform(.60,.80))
        for typ in REGIMES[regime]:
            events.append([typ,time,time+duration,rack,severity])
    return np.full(len(hours),load),wet,np.array(events,dtype=float).reshape(-1,5)

def run(design,seed,load,regime):
    assert design.racks % design.zones == 0
    demand,wet,events=case(seed,load,regime,design.racks)
    res,tr=simulate(demand,wet,events,design.zones,design.ties,design.flow_kg_s,
       design.coolant_c,design.dry_kw,design.chiller_kw,design.tank_m3,
       design.valve_kw,design.coupled,design.diagnostics,design.ups_kwh,1,
       design.grid_kw,design.remaining_grid,design.racks,
       design.ups_discharge_kw,design.ups_charge_kw)
    # Report physical site input separately from original load-plus-charging
    # accounting. Terminal battery restoration prevents initial stored energy
    # from providing a free efficiency advantage.
    grid_import=tr[:,5]-tr[:,18]
    battery_balance=tr[:,10]-(tr[:,21]-.25*tr[:,18]+.25*.91*tr[:,19])
    heat_balance=.88*tr[:,4]+tr[:,14]-tr[:,6]-tr[:,7]-tr[:,13]
    input_kwh=float(grid_import.sum()*.25)
    deficit=float(np.maximum(demand-tr[:,2],0).sum()*.25)
    no_queue=bool(np.max(tr[:,3])<1e-7)
    reserves=bool(tr[-1,10] >= design.ups_kwh-1e-6)
    conservation=bool(np.max(np.abs(battery_balance))<1e-7
        and np.max(np.abs(heat_balance))<1e-7
        and np.max(tr[:,16])<1e-7 and np.max(tr[:,15])<1e-7)
    full=bool(deficit<1e-7 and no_queue and reserves and conservation
              and tr[:,11].max()<=43.+1e-7)
    row=dict(design=design.name,seed=seed,regime=regime,load_node_equiv=load,
       hours=72,arrived_node_h=float(res[4]),completed_node_h=float(res[5]),
       final_unmet_node_h=float(res[6]),immediate_unserved_node_h=deficit,
       delivered_pct=float(res[7]),peak_queue_node_h=float(res[9]),
       peak_return_c=float(res[10]),peak_facility_load_kw=float(res[11]),
       original_facility_load_plus_charge_kwh=float(res[1]),
       metered_grid_input_kwh=input_kwh,
       metered_input_pue=input_kwh/max(1e-12,float(res[2])),
       metered_input_kwh_per_completed_node_h=input_kwh/max(1e-12,float(res[5])),
       initial_ups_kwh=design.ups_kwh,final_ups_kwh=float(tr[-1,10]),
       minimum_ups_kwh=float(tr[:,10].min()),
       maximum_heat_balance_residual_kw=float(np.max(np.abs(heat_balance))),
       maximum_battery_balance_residual_kwh=float(np.max(np.abs(battery_balance))),
       maximum_electrical_shortfall_kw=float(tr[:,16].max()),
       full_service_every_interval=full)
    return row,tr

def write_csv(path,rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def main():
    out=ROOT/'results';out.mkdir(exist_ok=True)
    protocol=dict(evidence_class='authored_simulation',hours=72,step_minutes=15,
      constant_load_sweep=LOADS,heldout_seeds=TEST_SEEDS,regimes=REGIMES,
      declared_firm_service_node_equiv=64,installed_nameplate_node_equiv=80,
      design_selection='Physical upper bounds fixed before heldout execution',
      pass_rule='Every interval meets demand; zero queue, heat and electrical residuals; coolant<=43 C; terminal UPS restored',
      original=asdict(ORIGINAL),constructed=asdict(CONSTRUCTED),matched_reference=asdict(MATCHED),
      cost_status='Added inventory explicit; no vendor quotes, capex/TCO superiority unclaimed',
      limitations=['Fault timing/duration and thermal equations remain authored assumptions',
       'This is not a run of Google, NVIDIA, IBM or another commercial implementation',
       'The 80-node installed peak is separate from the 64-node fault-tolerant commitment'])
    encoded=json.dumps(protocol,sort_keys=True,indent=2)
    (out/'datacenter_protocol.json').write_text(encoded)
    (out/'datacenter_protocol.sha256').write_text(hashlib.sha256(encoded.encode()).hexdigest()+'\n')
    # Exact baseline parity confirms the inventory generalization preserves
    # the original engine when all new parameters retain their old values.
    oldspec=importlib.util.spec_from_file_location('original_fastcore',ROOT/'source_snapshot/d14_fastcore_original.py')
    old=importlib.util.module_from_spec(oldspec);sys.modules[oldspec.name]=old;oldspec.loader.exec_module(old)
    parity=[]
    for regime in ('normal','grid_and_chiller','network'):
        d,w,e=case(710003,64,regime,8)
        a=ORIGINAL
        expected,tr=old.simulate.py_func(d,w,e,a.zones,a.ties,a.flow_kg_s,a.coolant_c,
           a.dry_kw,a.chiller_kw,a.tank_m3,a.valve_kw,a.coupled,a.diagnostics,a.ups_kwh,1,a.grid_kw,a.remaining_grid)
        actual,trace=simulate(d,w,e,a.zones,a.ties,a.flow_kg_s,a.coolant_c,
           a.dry_kw,a.chiller_kw,a.tank_m3,a.valve_kw,a.coupled,a.diagnostics,a.ups_kwh,1,a.grid_kw,a.remaining_grid,8,325.,45.)
        diff=float(np.max(np.abs(trace-tr)));assert diff<1e-7,(regime,diff)
        parity.append(dict(regime=regime,max_trace_difference=diff))
    (out/'datacenter_original_parity.json').write_text(json.dumps(parity,indent=2))
    rows=[]
    for seed in TEST_SEEDS:
        for regime in REGIMES:
            for load in LOADS:
                for design in (ORIGINAL,MATCHED,CONSTRUCTED):
                    row,tr=run(design,seed,load,regime);rows.append(row)
                    if seed==TEST_SEEDS[0] and load in (64.,80.):
                        with gzip.open(out/f'trace_D14_{design.name}_{regime}_{int(load)}.csv.gz','wt',newline='') as f:
                            writer=csv.writer(f);writer.writerow(COLS);writer.writerows(tr)
        print(f'D14 completed heldout seed {seed}',flush=True)
    write_csv(out/'datacenter_raw_runs.csv',rows)
    summary=[]
    for design in (ORIGINAL,MATCHED,CONSTRUCTED):
        for load in LOADS:
            subset=[r for r in rows if r['design']==design.name and r['load_node_equiv']==load]
            summary.append(dict(design=design.name,load_node_equiv=load,
               runs=len(subset),passes=sum(r['full_service_every_interval'] for r in subset),
               all_runs_full_service=all(r['full_service_every_interval'] for r in subset),
               worst_delivered_pct=min(r['delivered_pct'] for r in subset),
               maximum_immediate_deficit_node_h=max(r['immediate_unserved_node_h'] for r in subset),
               worst_terminal_ups_fraction=min(r['final_ups_kwh']/r['initial_ups_kwh'] for r in subset),
               mean_metered_energy_per_work=float(np.mean([r['metered_input_kwh_per_completed_node_h'] for r in subset]))))
    write_csv(out/'datacenter_capacity_sweep.csv',summary)
    paired=[]
    for seed in TEST_SEEDS:
        for regime in REGIMES:
            select={r['design']:r for r in rows if r['seed']==seed and r['regime']==regime and r['load_node_equiv']==64.}
            a,b=select[CONSTRUCTED.name],select[MATCHED.name]
            paired.append(dict(seed=seed,regime=regime,matched_input_kwh=b['metered_grid_input_kwh'],
               constructed_input_kwh=a['metered_grid_input_kwh'],
               difference_kwh=a['metered_grid_input_kwh']-b['metered_grid_input_kwh'],
               both_full=a['full_service_every_interval'] and b['full_service_every_interval']))
    write_csv(out/'datacenter_same_hardware_paired.csv',paired)
    inventory={
      'racks':[8,10],'compute_nodes':[64,80],'modeled_gpu_count':[512,640],
      'zones':[4,10],'cross_ties_per_design':[1,2],
      'chiller_thermal_kw':[500,950],'firm_grid_kw':[650,1000],
      'usable_ups_kwh':[520,2400],'ups_discharge_kw':[325,850],
      'ups_charge_kw':[45,160],'full_flow_kg_s':[14.4,18.0]}
    (out/'datacenter_added_inventory.json').write_text(json.dumps({
        'original_constructed':inventory,
        'server_only_increment_at_original_placeholder_usd_per_node':16*350000,
        'placeholder_is_not_a_quote':True,
        'other_added_infrastructure_costs':'Not priced; require engineering quantity takeoff and vendor quotations'},indent=2))
    print(json.dumps({'capacity_sweep':summary,
        'same_hardware_64_all_pairs_energy_reduced':all(r['difference_kwh']<0 for r in paired),
        'same_hardware_64_worst_difference_kwh':max(r['difference_kwh'] for r in paired)},indent=2))

if __name__=='__main__':main()
