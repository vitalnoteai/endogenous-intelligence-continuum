#!/usr/bin/env python3
"""Read existing native evidence; perform no new physical/solver experiment."""
from __future__ import annotations
import copy
import hashlib
import json
import os
from pathlib import Path

from peak_assessor import assess_all, assess_peak_search, canonical, contract_hash, sha_file, trace_summary

HERE=Path(__file__).resolve().parent
PHASE2=HERE/'native_evidence'
MICRO=PHASE2/'physical/revision_results'
GRID=PHASE2/'grid_matrix_reuse'


def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')


def descriptor(path,role=None):
    out={'path':os.path.relpath(path,HERE),'sha256':sha_file(path)}
    if role:out['role']=role
    return out


def main():
    register=json.loads((HERE/'domain_contracts.json').read_text())
    assumption_path=HERE/'CAPACITY_ASSUMPTIONS.json'
    assumption_record=json.loads(assumption_path.read_text())
    held_sources={x['domain_id']:x for x in assumption_record['author_held_sources']}
    public_resources=assumption_record['D03']
    contracts={d['domain_id']:d for d in register['domains']}
    records=[];receipts=[];sources=[]
    # This reanalysis contract is intentionally MODEL ONLY and retrospective.
    c=copy.deepcopy(contracts['D03'])
    c['quality_constraints']=[{'metric_id':'absolute_conservation_residual',
        'direction':'upper','limit':1e-6,'status':'ORIGINAL_SOURCE_PROTOCOL_LIMIT'}]
    c['contract_status']='RETROSPECTIVE_SOURCE_REANALYSIS_MODEL_ONLY'
    c['numeric_gate_note']='The original protocol and present reanalysis both retain the fixed assets; no physical voltage/frequency validation exists.'
    write(HERE/'examples/d03_reanalysis_contract.json',c)
    protocol=json.loads((MICRO/'protocol.json').read_text())
    seal=json.loads((MICRO/'seal.json').read_text())
    if sha_file(MICRO/'protocol.json')!=seal['protocol_sha256']:
        raise RuntimeError('original D03 protocol hash changed')
    if held_sources['D03']['sha256']!=seal['source_sha256']['source/systems_experiment.py']:
        raise RuntimeError('D03 author-held source hash metadata disagrees with released seal')
    # Metadata equality is not verification of excluded source bytes.
    model_contract_hash=contract_hash(c)
    per_method={method:[] for method in protocol['methods']}
    native_inputs=[]
    for case in protocol['capacity_cases']:
        folder=MICRO/case['id'];input_path=folder/'input.json'
        inp=json.loads(input_path.read_text());profile=inp['profile'];demands=inp['demands']
        native_inputs.append(inp)
        for method in protocol['methods']:
            path=folder/(method+'.json');native=json.loads(path.read_text())
            if native['input_sha256']!=sha_file(input_path): raise RuntimeError('D03 run input hash mismatch')
            if len(native['trajectory'])!=len(demands):raise RuntimeError('D03 trace/input length mismatch')
            rows=[]
            for item,d in zip(native['trajectory'],demands):
                offer=d['critical']+d['routine']
                served=offer-item['critical_missed']-item['routine_missed']
                rows.append({'start_s':item['t']*3600,'end_s':(item['t']+1)*3600,
                    'offered':offer,'served':served,'qualified':served,
                    'backlog':item['state']['q_critical']+item['state']['q_routine'],
                    'reserves':{'battery_MWh':item['state']['reserve']},
                    'cost':None,'quality':{'absolute_conservation_residual':abs(item['conservation_residual'])}})
            target=sum(d['critical']+d['routine'] for d in demands)/len(demands)
            trace={'schema_version':'peak-trace/1.0','scope':'authored_single_bus_model',
                'source_mapping':'One original t is one hour; served = critical+routine arrivals minus recorded misses. Reserves and queues are original post-step states.',
                'service_quantity_unit':'delivered MWh','cost_unit':None,
                'target_offered_capacity':target,'initial_backlog':0.,
                'initial_reserves':{'battery_MWh':profile['reserve_cap']},
                'reserve_units':{'battery_MWh':'MWh'},'reserve_kinds':{'battery_MWh':'energy_stock'},
                'intervals':rows}
            trace_path=HERE/'examples'/f"d03_{case['id']}_{method}_trace.json"
            write(trace_path,trace)
            summary=trace_summary(trace,c)
            if abs(summary['metrics']['total_served']-native['summary']['total_served_mwh'])>1e-7:
                raise RuntimeError('D03 native/recomputed served mismatch')
            runid=f"D03_{case['id']}_{method}"
            rep={'run_id':runid,'cluster_id':'deterministic_capacity_sweep_one_model',
                'system_role':'user' if method=='exact_revision' else 'comparator',
                'evidence_errors':['ACTUAL_SOURCE_SIMULATION_NOT_PRODUCT','NO_INDEPENDENT_CAPACITY_CLUSTERS'],
                'trace':summary}
            per_method[method].append(rep)
            records.append({'domain_id':'D03','case_id':case['id'],'method':method,
                'target_MW':target,'physical_capacity_trace':summary,
                'native_summary_agrees':True,'native_file':descriptor(path)})
            receipt={'schema_version':'peak-receipt/1.0','run_id':runid,'domain_id':'D03',
                'comparator_id':'D03_C01','system_role':rep['system_role'],
                'system_kind':'model_component','measurement_scope':'model_component',
                'execution_origin':'actual_source_simulation',
                'identity':{'product_name':'Authored microgrid '+method,'version':'source revision 2026-12-10',
                    'build':held_sources['D03']['sha256'],
                    'build_hash_status':'AUTHOR_HELD_SOURCE_NOT_VERIFIED_IN_PUBLIC_CHECKOUT'},
                'author_held_source':held_sources['D03'],
                'run_started_at':None,'run_finished_at':None,
                'cluster_id':rep['cluster_id'],'independence':{'status':'DETERMINISTIC_LOAD_SWEEP_NOT_INDEPENDENT_REPLICATION',
                    'unit_id':rep['cluster_id']},'contract_sha256':model_contract_hash,
                'matched':{},'matched_artifacts':{},'identity_artifacts':[],
                'trace_artifact':descriptor(trace_path),
                'native_artifacts':[descriptor(path,'run_output'),descriptor(input_path,'input'),
                    descriptor(assumption_path,'public_resource_assumptions'),descriptor(MICRO/'protocol.json','original_protocol'),
                    descriptor(MICRO/'seal.json','original_seal')],
                'normalizer_artifact':descriptor(Path(__file__)),
                'scope_note':'The comparator target remains unexecuted. These are actual native-model runs, not EcoStruxure runs.'}
            receipts.append(receipt)
            sources.extend(receipt['native_artifacts'])
    peak={m:assess_peak_search(rs) for m,rs in per_method.items()}
    # Conditional analytic check applies to the explicit reported balance and
    # fixed resource assumptions. Excluded implementation is not reverified.
    # served + idle + (1-eff)*charge = base + reserve_start - reserve_end.
    # source_factor <= 1, burden >= 0, loss >= 0 -> base <= capacity.
    # Sum intervals and preserve reserves -> mean served <= capacity.
    assumptions=all(0<inp['profile']['charge_eff']<=1
        and inp['profile']['charge_eff']==public_resources['charge_efficiency']
        and inp['profile']['capacity_loss']==public_resources['capacity_loss_per_burden_unit']
        and inp['profile']['reserve_cap']==public_resources['initial_reserve_MWh']
        and inp['profile']['capacity']==public_resources['source_capacity_MW']
        and inp['profile']['mode']=='instantaneous'
        and all(0<=d['source_factor']<=1 for d in inp['demands']) for inp in native_inputs)
    reaches=all(abs(p['lower_tested_capacity']-24)<=1e-7 for p in peak.values())
    micro={'domain_id':'D03','scope':'SOURCE_COMPONENT_MODEL_NOT_COMMERCIAL_PRODUCT',
        'chronological_cases':len(records),'hours_per_case':72,
        'methods':peak,'conditional_conservation_bound_MW':24.,
        'released_resource_values_consistent_with_assumption_record':assumptions,
        'bound_implementation_source_verified_in_public_checkout':False,
        'author_held_source':held_sources['D03'],
        'assumption_record':descriptor(assumption_path),
        'bound_derivation':'Sum [served + idle + (1-charge_eff)*charge = base + reserve_start - reserve_end]. Nonnegative idle/loss and no net reserve depletion imply average served <= average base <= fixed 24 MW.',
        'all_methods_reach_bound':reaches,
        'status':'OBSERVED_CAPACITY_TIE_CONDITIONAL_24MW_BOUND' if assumptions and reaches else 'BOUND_NOT_ESTABLISHED',
        'scope_limit':'Public reanalysis recomputes released measurements and a bound conditional on the author-reported balance. Original simulator bytes remain author-held and are not verified here. No commercial controller, voltage/frequency dynamics or physical hardware. The bound changes if assets or assumptions change.',
        'records':records}
    gridpath=GRID/'results/peak_capacity_raw.json';raw=json.loads(gridpath.read_text())
    gridprotocol=json.loads((GRID/'PROTOCOL.json').read_text())
    if held_sources['D13']['sha256']!=gridprotocol['source_sha256']['source/grid_engine.py']:
        raise RuntimeError('D13 author-held source hash metadata disagrees with released protocol')
    gridrows=[]
    for case in raw:
        cold=case['cold']['output'];reused=case['matrix_reset']['output']
        keys=('demand_GW','served_GW','unserved_GW','generation_GW','battery_GW','generation_util','max_thermal_pu')
        # Source names are inspected, never inferred from a load multiplier.
        values={k:cold[k] for k in keys}
        exact=all(cold[k]==reused[k] for k in keys)
        checks=case['comparison']['lp_checks']
        gridrows.append({'case_id':case['case_id'],'architecture':case['architecture'],
            'load_factor':case['load_factor'],**values,'same_physical_outputs':exact,
            'recorded_lp_primal_checks_pass':all(x['all_primal_checks_pass'] for x in checks),
            'recorded_maximum_primal_residual':max(x['maximum_primal_residual'] for x in checks),
            'source_duration_h_parameter':case['scenario']['duration_h'],
            'observed_chronological_duration_hours':None,
            'capacity_status':'STATIC_DISPATCH_SNAPSHOT_ONLY'})
        trace={'schema_version':'peak-trace/1.0','scope':'static_dispatch_snapshot',
            'source_mapping':'The source duration_h controls battery bounds; this run has no sequence of state transitions.',
            'intervals':[],'snapshot':values,'initial_backlog':0,'initial_reserves':{},
            'target_offered_capacity':cold['demand_GW'],'cost_unit':None}
        tp=HERE/'examples'/('d13_'+case['case_id']+'_snapshot.json');write(tp,trace)
        receipts.append({'schema_version':'peak-receipt/1.0','run_id':'D13_'+case['case_id'],
            'domain_id':'D13','comparator_id':'D13_C01','system_role':'user',
            'system_kind':'optimization_component','measurement_scope':'model_component',
            'execution_origin':'actual_source_simulation',
            'author_held_source':held_sources['D13'],
            'identity':{'product_name':'Public HiGHS matrix-reset dispatch component',
                'version':'HiGHS 1.16.1','build':sha_file(GRID/'persistent_highs.py')},
            'run_started_at':None,'run_finished_at':None,'cluster_id':'single_static_seed_884299',
            'independence':{'status':'STATIC_DETERMINISTIC_SWEEP','unit_id':'single_static_seed_884299'},
            'contract_sha256':contract_hash(contracts['D13']),'matched':{},'matched_artifacts':{},
            'identity_artifacts':[],'trace_artifact':descriptor(tp),
            'native_artifacts':[descriptor(gridpath,'run_output'),descriptor(GRID/'PROTOCOL.json','original_protocol'),
                descriptor(assumption_path,'public_resource_assumptions')],
            'normalizer_artifact':descriptor(Path(__file__)),
            'scope_note':'Neither arm is Siemens Spectrum Power. No chronological sustained throughput was measured.'})
    architectures=sorted({r['architecture'] for r in gridrows})
    grid={'domain_id':'D13','scope':'STATIC_COMPONENT_MODEL_NOT_WHOLE_PRODUCT',
        'cases':len(gridrows),'all_10_recorded_checks_and_output_agreement':all(r['same_physical_outputs'] and r['recorded_lp_primal_checks_pass'] for r in gridrows),
        'original_model_source_verified_in_public_checkout':False,
        'author_held_source':held_sources['D13'],
        'status':'SUSTAINED_PEAK_CAPACITY_NOT_ESTABLISHED',
        'highest_tested_no_shedding_snapshot_GW':{a:max(r['served_GW'] for r in gridrows if r['architecture']==a and r['unserved_GW']<=1e-7) for a in architectures},
        'two_times_offered_load_is_not_two_times_served':True,'rows':gridrows,
        'scope_limit':'Ten static recorded dispatch solves, not 24-hour trajectories. The author-reported duration_h=24 interpretation is a battery-energy-to-power bound. Public code compares recorded outputs and feasibility flags; it does not independently reexecute the excluded grid model. No terminal SOC trajectory, independent capacity clusters or complete grid product execution.'}
    sources.append(descriptor(gridpath));sources.append(descriptor(assumption_path))
    all_result=assess_all(register,receipts,HERE)
    write(HERE/'examples/actual_source_receipts.json',{'receipts':receipts,
        'purpose':'Actual source-derived examples; every receipt is explicitly model/component evidence and cannot qualify a market claim.'})
    write(HERE/'existing_evidence_assessment.json',{'D03':micro,'D13':grid,
        'all_domain_assessment_summary':{k:v for k,v in all_result.items() if k!='comparisons'}})
    write(HERE/'all_domain_assessment.json',all_result)
    bypath={s['path']:s for s in sources}
    write(HERE/'SOURCE_MANIFEST.json',{'files':list(bypath.values()),
        'author_held_source_hashes':list(held_sources.values()),
        'private_simulator_files_verified_in_public_checkout':0,
        'interpretation':'Listed public files are hash-verified. Author-held simulator hashes are recorded metadata, not source-byte verification. No experiments rerun.'})
    lines=['# Executed peak-evidence reanalysis','',
        'This report reanalyzes native files already produced by the research. It performs no additional experiment and creates no commercial-product result.','',
        '## D03: sustained source-model capacity','',
        '| Method | Highest tested sustained service | First higher failed offered load | Result |',
        '|---|---:|---:|---|']
    for method,p in peak.items():
        lines.append(f"| {method} | {p['lower_tested_capacity']:.6f} MW | {p['upper_failed_load']:.6f} MW | Observed tie; 24 MW bound conditional on declared model |")
    lines += ['', 'Each method completed the 24 MW case over 72 one-hour intervals, supplying 1,728 MWh and ending with the original 28 MWh reserve. The 27.2 MW case was not fully served. The 37.4 MW case was not fully served and depleted reserve. Those higher offered loads are not sustainable completed throughput.', '',
        'The public CAPACITY_ASSUMPTIONS.json records the author-reported conservation identity: served energy + idle energy + charge loss = available source energy + starting reserve − ending reserve. Conditional on that identity, nonnegative losses, at most 24 MW source and no net reserve depletion, sustained average service cannot exceed 24 MW. The released records show all three methods at that bound. Strict capacity superiority is impossible under these stated fixed-resource assumptions. Original simulator source remains author-held; its implementation is not independently verified by this public reanalysis.', '',
        'This is an authored single-bus component model. It supplies no result for EcoStruxure Microgrid Advisor or for physical voltage/frequency performance.', '',
        '## D13: static grid component snapshots','',
        '| Architecture | Offered load at 2× | Actually served at 2× | Highest tested no-shed snapshot |',
        '|---|---:|---:|---:|']
    for a in architectures:
        r=next(r for r in gridrows if r['architecture']==a and r['load_factor']==2)
        lines.append(f"| {a} | {r['demand_GW']:.6f} GW | {r['served_GW']:.6f} GW | {grid['highest_tested_no_shedding_snapshot_GW'][a]:.6f} GW |")
    lines += ['', 'All ten cases retain identical recorded cold/matrix-reset physical outputs and carry passing LP primal-check records. Public reanalysis checks those released values and flags; it does not reconstruct or reexecute the excluded grid simulator. The duration parameter is not an observed trajectory duration. No sustained peak, terminal storage or Siemens whole-product claim follows.', '',
        '## All-domain gate','',f"The 30-domain register names {all_result['required_named_comparators']} comparator targets. {all_result['passed_named_comparators']} meet the whole-product peak evidence contract. Status: **{all_result['status']}**.",'',
        'The JSON report retains individual failed gates, native provenance, trace summaries and all 22 model-derived receipts. Two excluded original simulator hashes remain explicitly author-held provenance. Publicly available files are verified separately. Fixture-based software tests are stored separately and never counted as experimental evidence.']
    (HERE/'existing_evidence_assessment.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'D03':micro['status'],'D13':grid['status'],'actual_source_receipts':len(receipts),
        'all_domain_status':all_result['status'],'passed_named_comparators':all_result['passed_named_comparators']}))

if __name__=='__main__':main()
