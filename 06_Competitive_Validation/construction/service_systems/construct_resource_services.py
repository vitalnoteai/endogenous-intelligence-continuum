#!/usr/bin/env python3
"""Construct D02/D03/D04 capacities with HiGHS MILP; execute native state equations.

The native profiles are hypothetical, with abstract capacity units. The result
is an executable resource-sizing/control extension, not a fabricated run of a
commercial compute cluster or municipal hydraulic network.
"""
from __future__ import annotations
import csv, hashlib, importlib.util, json, sys
from dataclasses import asdict, replace
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

ROOT=Path(__file__).resolve().parent
BASE=ROOT.parents[1]
SOURCE=BASE/'domain_smoke/extracted/shared_D02_D04/BCSO_UBSRL_Systems_Experiment_v3/systems_experiment.py'
spec=importlib.util.spec_from_file_location('service_native',SOURCE)
native=importlib.util.module_from_spec(spec);sys.modules[spec.name]=native;spec.loader.exec_module(native)

def domain_id(profile):
    names={'AI service operations':'D02',
           'Islanded electrical microgrid':'D03',
           'Water distribution network':'D04'}
    return names[profile.name]

def design_capacity(profile):
    """Minimize declared resource points over a repeated worst-case day.

    Variables are source rate, reserve capacity, mobilization rate, recharge
    rate, and per-hour reserve/burden/dispatch. A binary forbids simultaneous
    charge and discharge. Periodic stocks prevent borrowing unreplaced reserve
    or exporting compensatory burden beyond the design horizon.
    """
    p=profile;T=24
    nr=4;nb=nr+T+1;nm=nb+T+1;ng=nm+T;nu=ng+T;N=nu+T
    lb=np.zeros(N);ub=np.full(N,np.inf)
    lb[:4]=[p.capacity,p.reserve_cap,p.mobilize_cap,p.recharge_cap]
    ub[:4]=np.array(lb[:4])*[5.,10.,10.,10.]
    ub[nu:]=1.
    c=np.zeros(N)
    c[:4]=[20/p.capacity,4/p.reserve_cap,2/p.mobilize_cap,2/p.recharge_cap]
    c[nm:nm+T]=1e-5/p.capacity
    integrality=np.zeros(N);integrality[nu:]=1
    rows=[];low=[];high=[]
    def constraint(values,lo=-np.inf,hi=np.inf):
        rows.append(values);low.append(lo);high.append(hi)
    demand=p.base_critical*p.overload+p.base_routine
    factors=np.full(T,.76);factors[8:14]=p.source_loss*.76
    for t in range(T+1):
        constraint({nr+t:1,1:-1},hi=0)
        constraint({nb+t:p.capacity_loss,0:-.4},hi=0)
    for t in range(T):
        # All demand is served every interval; surplus can recharge or idle.
        constraint({0:factors[t],nb+t:-p.capacity_loss,nm+t:1,ng+t:-1},lo=demand)
        constraint({0:factors[t],nb+t:-p.capacity_loss},lo=0)
        constraint({nr+t+1:1,nr+t:-1,nm+t:1,ng+t:-p.charge_eff},0,0)
        constraint({nb+t+1:1,nb+t:-p.decay,nm+t:-p.burden_per_m},0,0)
        constraint({nm+t:1,nr+t:-1},hi=0)
        constraint({nm+t:1,2:-1},hi=0)
        constraint({ng+t:1,3:-1},hi=0)
        constraint({nm+t:1,nu+t:-ub[2]},hi=0)
        constraint({ng+t:1,nu+t:ub[3]},hi=ub[3])
    constraint({nr:1,1:-.95},0,0)
    constraint({nr+T:1,nr:-1},0,0)
    constraint({nb+T:1,nb:-1},0,0)
    A=lil_matrix((len(rows),N))
    for i,row in enumerate(rows):
        for j,value in row.items():A[i,j]=value
    opt=milp(c,integrality=integrality,bounds=Bounds(lb,ub),
       constraints=LinearConstraint(A.tocsr(),np.array(low),np.array(high)),
       options={'time_limit':60.,'mip_rel_gap':1e-7})
    if opt.x is None:raise RuntimeError(f'Capacity synthesis failed: {opt.message}')
    # A predeclared 5% source and storage margin covers dispatch discretization
    # and sequencing changes; test seeds are not used in resource selection.
    k,r,m,g=opt.x[:4]
    constructed=replace(p,name=p.name+' synthesized full-service configuration',
        capacity=float(k*1.05),reserve_cap=float(r*1.05),
        mobilize_cap=float(m*1.05),recharge_cap=float(g*1.05))
    residual=A@opt.x
    feas=max(float(np.max(np.maximum(np.array(low)-residual,0))),
             float(np.max(np.maximum(residual-np.array(high),0))))
    assert feas<1e-5
    return constructed,dict(solver='SciPy HiGHS MILP',status=int(opt.status),
      message=opt.message,mip_gap=float(opt.mip_gap),objective_resource_points=float(opt.fun),
      solution_capacities=dict(zip(['source','reserve','mobilization','recharge'],map(float,opt.x[:4]))),
      source_floor_normal=.76,source_floor_during_outage=p.source_loss*.76,
      sustained_peak_service=demand,outage_hours_per_day=6,
      maximum_constraint_residual=feas,initial_periodic_burden=float(opt.x[nb]),
      reserve_start_end=float(opt.x[nr]),burden_start_end=float(opt.x[nb]),
      hourly_design_dispatch=[{'t':t,'source_factor':float(factors[t]),
       'reserve':float(opt.x[nr+t]),'burden':float(opt.x[nb+t]),
       'mobilize':float(opt.x[nm+t]),'recharge':float(opt.x[ng+t])} for t in range(T)])

def full_service_dispatch(p,s,d):
    """Observation-only dispatch with no future test-seed information."""
    base=max(0.,p.capacity*d.source_factor-p.capacity_loss*s.burden)
    critical=d.critical+(s.q_critical if p.mode=='queued' else 0.)
    routine=d.routine+(s.q_routine if p.mode=='queued' else 0.)
    m=min(p.mobilize_cap,s.reserve,max(0.,critical+routine-base))
    g=0.
    if m<=1e-10:
        g=min(p.recharge_cap,max(0.,base-critical-routine),
              max(0.,(p.reserve_cap-s.reserve)/p.charge_eff))
    return native.Action(m,g)

def scenario(original,seed,scale):
    rng=np.random.default_rng(seed);N=72
    factors=rng.uniform(.76,1.,N)
    for day in range(3):
        start=day*24+int(rng.integers(6,13));duration=int(rng.integers(3,7))
        factors[start:start+duration]=rng.uniform(original.source_loss*.76,original.source_loss,duration)
    critical=original.base_critical*original.overload*scale
    routine=original.base_routine*scale
    return [native.Demand(critical,routine,float(f)) for f in factors]

def execute(p,original,seed,scale,arm):
    demands=scenario(original,seed,scale)
    s=native.State(reserve=.95*p.reserve_cap)
    initial_reserve=s.reserve
    rows=[];arrivals=0.;service=0.;maxres=0.;shortage=0.;peakqueue=0.
    for t,d in enumerate(demands):
        action=full_service_dispatch(p,s,d)
        o=native.transition(p,s,d,action)
        demand=d.critical+d.routine;served=o.served_critical+o.served_routine
        arrivals+=demand;service+=served
        shortage+=max(0.,demand-served)
        peakqueue=max(peakqueue,o.state.q_critical+o.state.q_routine)
        maxres=max(maxres,abs(o.conservation_residual))
        rows.append(dict(t=t,critical_demand=d.critical,routine_demand=d.routine,
          source_factor=d.source_factor,source_available=o.capacity,
          critical_served=o.served_critical,routine_served=o.served_routine,
          reserve_before=s.reserve,reserve_after=o.state.reserve,
          burden_before=s.burden,burden_after=o.state.burden,
          mobilize=o.action.mobilize,recharge=o.action.recharge,
          critical_queue=o.state.q_critical,routine_queue=o.state.q_routine,
          conservation_residual=o.conservation_residual))
        s=o.state
    # A perfect-information, zero-burden optimistic original-capacity bound.
    # Even that cannot serve more than source inflow plus initial inventory.
    oracle_upper=min(arrivals,original.capacity*sum(d.source_factor for d in demands)+.95*original.reserve_cap)
    row=dict(domain=domain_id(original),arm=arm,
      seed=seed,load_scale=scale,sustained_service_rate=demands[0].critical+demands[0].routine,
      requested_native_units=arrivals,served_native_units=service,
      delivery_fraction=service/arrivals,immediate_service_deficit=shortage,
      peak_queue=peakqueue,initial_reserve=initial_reserve,final_reserve=s.reserve,
      final_burden=s.burden,maximum_conservation_residual=maxres,
      original_perfect_information_source_bound=oracle_upper,
      full_service_every_interval=bool(shortage<1e-7 and peakqueue<1e-7
         and s.reserve>=initial_reserve-1e-7 and maxres<1e-7))
    return row,rows

def writecsv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    out=ROOT/'results';out.mkdir(exist_ok=True)
    frozen=[]
    for original in native.PROFILES:
        constructed,optimization=design_capacity(original)
        domain=domain_id(original)
        print(domain,asdict(constructed),flush=True)
        record=dict(domain=domain,original=asdict(original),constructed=asdict(constructed),
          optimization=optimization,cost_definition='Abstract normalized resource points, not dollars',
          additional_resource_points=20*(constructed.capacity/original.capacity-1)
            +4*(constructed.reserve_cap/original.reserve_cap-1)
            +2*(constructed.mobilize_cap/original.mobilize_cap-1)
            +2*(constructed.recharge_cap/original.recharge_cap-1))
        frozen.append((original,constructed,record))
    protocol=dict(evidence_class='authored_abstract_simulation',
       source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
       design_method='Periodic conservation-constrained HiGHS MILP plus predeclared 5% resource margin',
       test_seeds=[941009+1031*k for k in range(40)],
       test_scales=[.5,.75,1.,1.1,1.25,1.5],hours=72,
       operational_policy='Current observation only, minimum reserve discharge for full service followed by surplus recharge',
       designs=[x[2] for x in frozen],
       limitations=['No external product executed','Abstract model rates are not validated tokens/second or hydraulic network outputs',
        'Resource-point prices are declared optimization weights; they are not capital quotes',
        'The executed synthetic source factors and conservation equations do not validate physical infrastructure'])
    encoded=json.dumps(protocol,indent=2,sort_keys=True)
    (out/'resource_service_protocol.json').write_text(encoded)
    (out/'resource_service_protocol.sha256').write_text(hashlib.sha256(encoded.encode()).hexdigest()+'\n')
    rows=[]
    for original,constructed,record in frozen:
        for seed in protocol['test_seeds']:
            for scale in protocol['test_scales']:
                for p,arm in [(original,'original_resources'),(constructed,'constructed_resources')]:
                    row,trace=execute(p,original,seed,scale,arm);rows.append(row)
                    if seed==protocol['test_seeds'][0] and scale in (1.,1.5):
                        writecsv(out/f'trace_{record["domain"]}_{arm}_{scale}.csv',trace)
        print(record['domain'],'executed all heldout loads',flush=True)
    writecsv(out/'resource_service_raw_runs.csv',rows)
    summary=[]
    for domain in ('D02','D03','D04'):
        for arm in ('original_resources','constructed_resources'):
            for scale in protocol['test_scales']:
                subset=[r for r in rows if r['domain']==domain and r['arm']==arm and r['load_scale']==scale]
                summary.append(dict(domain=domain,arm=arm,load_scale=scale,
                  peak_service_rate=subset[0]['sustained_service_rate'],runs=len(subset),
                  passes=sum(r['full_service_every_interval'] for r in subset),
                  worst_delivery_fraction=min(r['delivery_fraction'] for r in subset),
                  largest_immediate_service_deficit=max(r['immediate_service_deficit'] for r in subset),
                  worst_terminal_reserve_fraction=min(r['final_reserve']/r['initial_reserve'] for r in subset),
                  max_conservation_residual=max(r['maximum_conservation_residual'] for r in subset)))
    writecsv(out/'resource_service_capacity_sweep.csv',summary)
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
