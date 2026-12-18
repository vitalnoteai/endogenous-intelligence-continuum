#!/usr/bin/env python3
"""Fail-closed evidence checks for sustainable peak product comparisons.

This is a software checker of declared, file-backed receipts. It is neither a
vendor authenticator nor an experiment. Fixtures and simulations cannot pass a
whole-product claim. Statistics reuse the existing evidence harness.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/'shared'))
from benchmark_evidence import canonical, cluster_summary, instant, sha_file, valid_hash

EPS = 1e-8
EXPECTED = {f'D{i:02d}' for i in range(1,31)}
MATCH_KEYS = ('workload_family_sha256','resources_sha256','information_sha256',
              'measurement_sha256','budget_sha256')
PERFORMANCE_FAILURES = {'UNSERVED_LOAD','QUEUE_GROWTH','QUEUE_TREND_GROWTH',
                        'RESERVE_DEPLETION','SOC_CYCLE_DEPLETION','QUALITY_LIMIT_FAILED'}


def num(value):
    if isinstance(value, bool):
        raise ValueError('boolean is not a numerical observation')
    result = float(value)
    if not math.isfinite(result):
        raise ValueError('nonfinite observation')
    return result


def walk_finite(obj):
    if isinstance(obj, float) and not math.isfinite(obj):
        raise ValueError('nonfinite observation')
    if isinstance(obj, dict):
        for v in obj.values(): walk_finite(v)
    elif isinstance(obj, list):
        for v in obj: walk_finite(v)


def contract_hash(contract):
    return hashlib.sha256(canonical({k:v for k,v in contract.items() if k!='seal'})).hexdigest()


def unique(items):
    return list(dict.fromkeys(items))


def artifact_path(base, spec):
    p = Path(spec['path'])
    return p if p.is_absolute() else Path(base)/p


def check_artifact(base, spec):
    if not isinstance(spec, dict) or not valid_hash(spec.get('sha256')):
        return 'INVALID_ARTIFACT_DESCRIPTOR'
    try:
        if sha_file(artifact_path(base,spec)) != spec['sha256']:
            return 'ARTIFACT_HASH_MISMATCH'
    except (KeyError,OSError,TypeError):
        return 'ARTIFACT_UNAVAILABLE'
    return None


def trace_summary(data, contract):
    """Recompute service from qualified completions, not a claimed load label.

    Trace times are seconds. Flow fields are quantities in the registered
    service unit during the interval; capacity is quantity/time*period_seconds.
    A scalar snapshot never establishes a sustained interval.
    """
    errors, quality_errors = [], []
    metrics = {}
    result = {'valid_telemetry':False,'sustained_pass':False,'errors':errors,'metrics':metrics}
    try:
        fraction=num(contract['minimum_qualified_service_fraction'])
        full_load=num(contract['full_load_min_fraction'])
        if not 0<=fraction<=1 or not 0<full_load<=1:
            errors.append('INVALID_SERVICE_OR_FULL_LOAD_FRACTION');return result
        walk_finite(data)
        rows = data['intervals']
        if not rows:
            errors.append('NO_CHRONOLOGICAL_TRACE');return result
        if len(rows) < int(contract['minimum_intervals']): errors.append('INSUFFICIENT_INTERVALS')
        initial_queue = num(data['initial_backlog'])
        initial_reserves = {k:num(v) for k,v in data['initial_reserves'].items()}
        if initial_queue < -EPS or any(v < -EPS for v in initial_reserves.values()):
            errors.append('NEGATIVE_INITIAL_STATE')
        target = num(data['target_offered_capacity'])
        period = num(contract['capacity_period_seconds'])
        if target <= 0 or period <= 0: errors.append('INVALID_LOAD_OR_TIME_UNIT')
        starts, ends, queues, offered, served, qualified, costs, reserve_states = [],[],[],[],[],[],[],[]
        for row in rows:
            start,end = num(row['start_s']),num(row['end_s'])
            if end<=start: errors.append('NONPOSITIVE_INTERVAL')
            if ends and abs(start-ends[-1]) > EPS: errors.append('NONCONTIGUOUS_TRACE')
            o,s,q,b = (num(row[k]) for k in ('offered','served','qualified','backlog'))
            if min(o,s,q,b)<-EPS: errors.append('NEGATIVE_FLOW_OR_BACKLOG')
            if q>s+EPS: errors.append('QUALIFIED_EXCEEDS_SERVED')
            reserves = {k:num(v) for k,v in row['reserves'].items()}
            if set(reserves)!=set(initial_reserves): errors.append('RESERVE_TELEMETRY_MISSING')
            if any(v < -EPS for v in reserves.values()): errors.append('NEGATIVE_RESERVE')
            if end>start and o/(end-start)*period + EPS < target*num(contract['full_load_min_fraction']):
                errors.append('NOT_FULL_LOAD')
            if row.get('cost') is not None:
                cost=num(row['cost'])
                if cost < -EPS: errors.append('NEGATIVE_COST')
                costs.append(cost)
            for rule in contract.get('quality_constraints',[]):
                mid=rule.get('metric_id')
                if rule.get('limit') is None or rule.get('direction') not in {'upper','lower'}:
                    quality_errors.append('QUALITY_CONTRACT_UNSET');continue
                if mid not in row.get('quality',{}):
                    quality_errors.append('QUALITY_TELEMETRY_MISSING');continue
                value,limit=num(row['quality'][mid]),num(rule['limit'])
                if ((rule['direction']=='upper' and value>limit+EPS) or
                    (rule['direction']=='lower' and value<limit-EPS)):
                    quality_errors.append('QUALITY_LIMIT_FAILED')
            starts.append(start);ends.append(end);queues.append(b)
            offered.append(o);served.append(s);qualified.append(q);reserve_states.append(reserves)
        duration=ends[-1]-starts[0]
        if duration<=0: errors.append('NO_POSITIVE_DURATION');return result
        if duration+EPS < num(contract['minimum_duration_seconds']): errors.append('INSUFFICIENT_DURATION')
        if sum(served)>sum(offered)+initial_queue+EPS*max(1,sum(offered)):
            errors.append('SERVED_EXCEEDS_AVAILABLE_WORK')
        if sum(qualified)+EPS*max(1,sum(offered)) < sum(offered)*num(contract['minimum_qualified_service_fraction']):
            errors.append('UNSERVED_LOAD')
        if queues[-1]>initial_queue+EPS: errors.append('QUEUE_GROWTH')
        xs=[starts[0]]+ends;ys=[initial_queue]+queues
        xmean,ymean=statistics.mean(xs),statistics.mean(ys)
        denominator=sum((x-xmean)**2 for x in xs)
        slope=sum((x-xmean)*(y-ymean) for x,y in zip(xs,ys))/denominator if denominator else 0.
        if slope>EPS/max(1,duration): errors.append('QUEUE_TREND_GROWTH')
        for key,start in initial_reserves.items():
            if reserve_states[-1].get(key,-math.inf) < start-EPS:
                errors.append('RESERVE_DEPLETION')
        if contract.get('reserve_policy')=='normalized_soc_cycles':
            cycles=data.get('soc_cycles',[])
            if len(cycles)<3: errors.append('INSUFFICIENT_SOC_CYCLES')
            boundary=0
            for cycle in cycles:
                a,b=cycle['start_interval'],cycle['end_interval_exclusive']
                if not isinstance(a,int) or not isinstance(b,int) or a!=boundary or b<=a or b>len(rows):
                    errors.append('INVALID_SOC_CYCLE_PARTITION');continue
                for key in initial_reserves:
                    if data.get('reserve_kinds',{}).get(key)!='normalized_state_of_charge':
                        errors.append('SOC_EXCEPTION_FOR_NON_SOC_RESERVE')
                    start=initial_reserves[key] if a==0 else reserve_states[a-1][key]
                    if reserve_states[b-1][key]<start-EPS: errors.append('SOC_CYCLE_DEPLETION')
                    if any(r[key]<-EPS or r[key]>1+EPS for r in reserve_states[a:b]):
                        errors.append('SOC_OUTSIDE_NORMALIZED_RANGE')
                boundary=b
            if boundary!=len(rows): errors.append('SOC_CYCLES_DO_NOT_COVER_TRACE')
        capacity=sum(qualified)/duration*period
        claimed=data.get('claimed_capacity')
        if claimed is not None and abs(num(claimed)-capacity)>EPS*max(1,abs(capacity)):
            errors.append('CLAIMED_CAPACITY_NOT_COMPLETED_SERVICE')
        errors.extend(quality_errors)
        metrics.update({'capacity':capacity,'capacity_unit':contract['capacity_unit'],
            'target_offered_capacity':target,'duration_seconds':duration,
            'total_offered':sum(offered),'total_served':sum(served),'total_qualified':sum(qualified),
            'quality_fraction':sum(qualified)/sum(served) if sum(served)>0 else None,
            'cost_per_qualified':sum(costs)/sum(qualified) if len(costs)==len(rows) and sum(qualified)>0 else None,
            'initial_backlog':initial_queue,'final_backlog':queues[-1],
            'backlog_slope_per_second':slope,'initial_reserves':initial_reserves,
            'final_reserves':reserve_states[-1]})
        structural={'NO_CHRONOLOGICAL_TRACE','INSUFFICIENT_INTERVALS','NONPOSITIVE_INTERVAL',
          'NONCONTIGUOUS_TRACE','NEGATIVE_FLOW_OR_BACKLOG','NEGATIVE_INITIAL_STATE',
          'QUALIFIED_EXCEEDS_SERVED','NEGATIVE_RESERVE','RESERVE_TELEMETRY_MISSING',
          'INVALID_LOAD_OR_TIME_UNIT','INSUFFICIENT_DURATION','NO_POSITIVE_DURATION',
          'SERVED_EXCEEDS_AVAILABLE_WORK','QUALITY_CONTRACT_UNSET','QUALITY_TELEMETRY_MISSING',
          'NOT_FULL_LOAD','NEGATIVE_COST','INVALID_SOC_CYCLE_PARTITION',
          'SOC_EXCEPTION_FOR_NON_SOC_RESERVE','SOC_OUTSIDE_NORMALIZED_RANGE',
          'SOC_CYCLES_DO_NOT_COVER_TRACE','INSUFFICIENT_SOC_CYCLES'}
        result['valid_telemetry']=not bool(set(errors)&structural)
        result['sustained_pass']=not errors
    except (ValueError,KeyError,TypeError,ZeroDivisionError,OverflowError) as exc:
        errors.append('MALFORMED_OR_NONFINITE_TRACE:'+str(exc))
    result['errors']=unique(errors)
    return result


def contract_errors(contract, comparator):
    errors=[]
    vector=contract.get('strict_performance_vector',[])
    if not vector: errors.append('EMPTY_STRICT_PERFORMANCE_VECTOR')
    mids=[x.get('metric_id') for x in vector]
    if len(mids)!=len(set(mids)): errors.append('DUPLICATE_PERFORMANCE_METRIC_ID')
    try:
        clusters=contract['minimum_independent_clusters']
        if isinstance(clusters,bool) or not isinstance(clusters,int) or clusters<2:
            errors.append('INVALID_MINIMUM_INDEPENDENT_CLUSTER_COUNT')
        if not 0<=num(contract['minimum_qualified_service_fraction'])<=1 or not 0<num(contract['full_load_min_fraction'])<=1:
            errors.append('INVALID_SERVICE_OR_FULL_LOAD_FRACTION')
    except (KeyError,ValueError,TypeError): errors.append('INVALID_CLUSTER_OR_SERVICE_CONTRACT')
    if contract.get('contract_status')!='FROZEN_FOR_EXECUTION': errors.append('CONTRACT_NOT_FROZEN')
    seal=contract.get('seal') or {}
    if seal.get('sha256')!=contract_hash(contract): errors.append('CONTRACT_SEAL_MISSING_OR_CHANGED')
    if comparator.get('leadership_status')!='CURRENT_TASK_LEADERSHIP_DOCUMENTED':
        errors.append('CURRENT_TASK_LEADERSHIP_NOT_DOCUMENTED')
    if comparator.get('whole_product_task_match')!='ESTABLISHED': errors.append('WHOLE_PRODUCT_TASK_MATCH_UNRESOLVED')
    for value in (contract.get('required_user_version'),contract.get('required_user_build'),
                  comparator.get('required_version'),comparator.get('required_build')):
        if not value or str(value).lower() in {'not_verified','unknown','latest'}:
            errors.append('EXACT_EXECUTED_VERSION_OR_BUILD_UNFROZEN')
    if any(q.get('limit') is None for q in contract.get('quality_constraints',[])):
        errors.append('NUMERIC_QUALITY_CONTRACT_UNSET')
    if not contract.get('quality_constraints'): errors.append('QUALITY_CONSTRAINTS_MISSING')
    frozen=contract.get('frozen_metadata') or {}
    if not all(valid_hash(frozen.get(k)) for k in MATCH_KEYS): errors.append('MATCHED_INPUT_RESOURCE_BUDGET_MANIFESTS_UNFROZEN')
    if (contract.get('capacity_monotonicity') or {}).get('status')!='JUSTIFIED_FOR_FROZEN_WORKLOAD_FAMILY':
        errors.append('PEAK_BRACKET_MONOTONICITY_UNJUSTIFIED')
    if not contract.get('cost_unit'): errors.append('COST_UNIT_UNFROZEN')
    return unique(errors)


def assess_run(receipt,contract,comparator,base):
    errors=[]
    out={'run_id':receipt.get('run_id'),'cluster_id':receipt.get('cluster_id'),
         'system_role':receipt.get('system_role'),'evidence_errors':errors,
         'trace':{'valid_telemetry':False,'sustained_pass':False,'errors':['NO_VERIFIED_TRACE'],'metrics':{}}}
    try:
        walk_finite(receipt)
        role=receipt.get('system_role')
        if receipt.get('schema_version')!='peak-receipt/1.0': errors.append('RECEIPT_SCHEMA_MISMATCH')
        allowed_origins={'actual_product_run','actual_system_run'} if role=='user' else {'actual_product_run'}
        allowed_scopes={'whole_product','whole_system'} if role=='user' else {'whole_product'}
        allowed_kinds={'commercial_product','deployed_public_product','research_prototype'} if role=='user' else {'commercial_product','deployed_public_product'}
        if receipt.get('execution_origin') not in allowed_origins: errors.append('NOT_AN_ACTUAL_PRODUCT_RUN')
        if receipt.get('measurement_scope') not in allowed_scopes: errors.append('COMPONENT_OR_MODEL_ONLY')
        if receipt.get('system_kind') not in allowed_kinds:
            errors.append('UNQUALIFIED_PRODUCT_KIND')
        if receipt.get('domain_id')!=contract['domain_id'] or receipt.get('comparator_id')!=comparator['comparator_id']:
            errors.append('DOMAIN_OR_COMPARATOR_MISMATCH')
        if receipt.get('contract_sha256')!=contract_hash(contract): errors.append('RECEIPT_CONTRACT_MISMATCH')
        if role not in {'user','comparator'}: errors.append('INVALID_SYSTEM_ROLE')
        identity=receipt.get('identity',{})
        expected_version=contract.get('required_user_version') if role=='user' else comparator.get('required_version')
        expected_build=contract.get('required_user_build') if role=='user' else comparator.get('required_build')
        if not expected_version or not expected_build or identity.get('version')!=expected_version or identity.get('build')!=expected_build:
            errors.append('EXECUTED_VERSION_OR_BUILD_MISMATCH')
        if role=='comparator' and identity.get('product_name')!=comparator.get('product_name'):
            errors.append('EXECUTED_PRODUCT_IDENTITY_MISMATCH')
        if not receipt.get('identity_artifacts'): errors.append('NO_EXECUTED_PRODUCT_IDENTITY_ARTIFACT')
        for k in MATCH_KEYS:
            value=receipt.get('matched',{}).get(k)
            if not valid_hash(value) or value!=(contract.get('frozen_metadata') or {}).get(k):
                errors.append('UNMATCHED_'+k.upper())
            spec=receipt.get('matched_artifacts',{}).get(k)
            if not isinstance(spec,dict) or spec.get('sha256')!=value or check_artifact(base,spec):
                errors.append('MATCHING_MANIFEST_UNVERIFIED:'+k)
        try:
            start,end=instant(receipt['run_started_at']),instant(receipt['run_finished_at'])
            if start>=end: errors.append('INVALID_EXECUTION_INTERVAL')
            if instant((contract.get('seal') or {})['sealed_at'])>=start: errors.append('CONTRACT_NOT_FROZEN_BEFORE_EXECUTION')
        except (ValueError,KeyError,TypeError): errors.append('EXECUTION_TIME_OR_PRESEAL_UNVERIFIED')
        independence=receipt.get('independence',{})
        if not receipt.get('cluster_id') or independence.get('status')!='DOCUMENTED_INDEPENDENT_UNIT':
            errors.append('INDEPENDENT_CLUSTER_UNVERIFIED')
        if independence.get('unit_id')!=receipt.get('cluster_id'): errors.append('INDEPENDENCE_UNIT_ID_MISMATCH')
        if not independence.get('evidence_artifact'): errors.append('INDEPENDENCE_ARTIFACT_MISSING')
        if not receipt.get('native_artifacts'): errors.append('NATIVE_RUN_ARTIFACT_MISSING')
        artifacts=list(receipt.get('native_artifacts',[]))+list(receipt.get('identity_artifacts',[]))
        if independence.get('evidence_artifact'): artifacts.append(independence['evidence_artifact'])
        for spec in artifacts:
            error=check_artifact(base,spec)
            if error: errors.append(error+':'+str(spec.get('path')))
        spec=receipt.get('trace_artifact')
        error=check_artifact(base,spec)
        if error: errors.append(error+':trace')
        else:
            data=json.loads(artifact_path(base,spec).read_text())
            out['trace']=trace_summary(data,contract)
            if not contract.get('cost_unit') or data.get('cost_unit')!=contract.get('cost_unit'):
                errors.append('COST_UNIT_UNMATCHED')
    except (ValueError,KeyError,TypeError,OSError) as exc:
        errors.append('MALFORMED_RECEIPT:'+str(exc))
    out['evidence_errors']=unique(errors)
    out['eligible_for_whole_product_evidence']=not errors
    return out


def assess_peak_search(run_reports):
    """Capacity is bracketed by an observed sustained pass and higher failed load.

    The higher failed load is an upper bracket, not an observed throughput. A
    finite load grid alone never identifies an exact continuous maximum.
    """
    successful=[r for r in run_reports if r['trace']['sustained_pass']]
    if not successful:
        return {'status':'NO_SUSTAINED_CAPACITY_PASS','errors':['NO_SUSTAINED_CAPACITY_PASS']}
    best=max(successful,key=lambda r:r['trace']['metrics']['capacity'])
    lower=best['trace']['metrics']['capacity']
    upper_runs=[r for r in run_reports if r['trace']['valid_telemetry']
        and r['trace']['metrics'].get('target_offered_capacity',0)>lower+EPS
        and set(r['trace']['errors'])&PERFORMANCE_FAILURES
        and not r['trace']['sustained_pass']]
    if not upper_runs:
        return {'status':'HIGHEST_TESTED_PASS_ONLY','errors':['UNTESTED_HIGHER_LOAD_OR_NO_VALID_SATURATION_BRACKET'],
                'lower_tested_capacity':lower,'best_run_id':best['run_id'],'metrics':best['trace']['metrics']}
    upper=min(upper_runs,key=lambda r:r['trace']['metrics']['target_offered_capacity'])
    errors=[]
    if best['evidence_errors'] or upper['evidence_errors']: errors.append('BRACKET_NOT_WHOLE_PRODUCT_EVIDENCE')
    return {'status':'OBSERVED_SUSTAINABLE_CAPACITY_BRACKET','errors':errors,
        'lower_tested_capacity':lower,'upper_failed_load':upper['trace']['metrics']['target_offered_capacity'],
        'best_run_id':best['run_id'],'upper_run_id':upper['run_id'],'metrics':best['trace']['metrics'],
        'capacity_interpretation':'Lower is completed qualified service; upper is observed unsuccessful offered load. Exact peak is not identified.'}


def strict_vector(paired,vector,plan,min_clusters,family_cells):
    errors=[];summaries={}
    if not vector: errors.append('EMPTY_STRICT_PERFORMANCE_VECTOR')
    mids=[m.get('metric_id') for m in vector]
    if len(mids)!=len(set(mids)): errors.append('DUPLICATE_PERFORMANCE_METRIC_ID')
    if isinstance(min_clusters,bool) or not isinstance(min_clusters,int) or min_clusters<2:
        errors.append('INVALID_MINIMUM_INDEPENDENT_CLUSTER_COUNT')
    if errors:return {'passed':False,'errors':errors,'metrics':{}}
    alpha=num(plan['family_alpha'])/family_cells
    if not 0<alpha<.5: return {'passed':False,'errors':['INVALID_FAMILY_ALPHA'],'metrics':{}}
    draws=int(plan['bootstrap_replicates'])
    if draws*alpha<10: errors.append('BOOTSTRAP_TAIL_RESOLUTION_INSUFFICIENT')
    for index,metric in enumerate(vector):
        mid=metric['metric_id'];rows=paired.get(mid,[])
        if len({r['cluster_id'] for r in rows})<min_clusters:
            errors.append('INSUFFICIENT_INDEPENDENT_CLUSTERS:'+mid);continue
        try:
            vals=[num(r['outcome_comparator']) for r in rows]
            user=[num(r['outcome_user']) for r in rows]
            ceiling=metric.get('upper_bound') if metric['direction']=='higher' else metric.get('lower_bound')
            if ceiling is not None:
                bound=num(ceiling)
                if (metric['direction']=='higher' and any(v>bound+EPS for v in vals+user)) or (
                    metric['direction']=='lower' and any(v<bound-EPS for v in vals+user)):
                    errors.append('METRIC_OUTSIDE_HARD_BOUND:'+mid);continue
                if all(abs(v-bound)<=EPS for v in vals):
                    errors.append('STRICT_SUPERIORITY_IMPOSSIBLE_AT_COMPARATOR_CEILING:'+mid);continue
            result=cluster_summary(rows,metric['direction'],1-alpha,draws,int(plan['bootstrap_seed'])+index)
            result['multiplicity']='Bonferroni across all registered domain/comparator/vector cells; approximate bootstrap bounds'
            summaries[mid]=result
            if result['lower_one_sided_bound']<=num(metric['margin']):
                errors.append('STRICT_ADVANTAGE_NOT_ESTABLISHED:'+mid)
        except (ValueError,KeyError,TypeError) as exc:
            errors.append('INVALID_PAIRED_METRIC:'+mid+':'+str(exc))
    return {'passed':not errors,'errors':errors,'metrics':summaries}


def assess_all(register,receipts,base):
    errors=[];comparisons=[]
    domains=register.get('domains',[]);ids=[d.get('domain_id') for d in domains]
    if set(ids)!=EXPECTED or len(ids)!=30 or set(register.get('expected_domains',[]))!=EXPECTED:
        errors.append('MISSING_OR_DUPLICATE_DOMAIN_CONTRACTS')
    required={(d['domain_id'],c['comparator_id']) for d in domains for c in d.get('comparators',[])}
    expected_named={(x['domain_id'],x['comparator_id'],x['product_name']) for x in register.get('expected_named_comparators',[])}
    actual_named={(d['domain_id'],c['comparator_id'],c['product_name']) for d in domains for c in d.get('comparators',[])}
    if not expected_named or actual_named!=expected_named: errors.append('NAMED_TARGET_COVERAGE_CHANGED')
    if len(required)!=sum(len(d.get('comparators',[])) for d in domains): errors.append('DUPLICATE_NAMED_COMPARATOR_ID')
    if any(not d.get('comparators') for d in domains): errors.append('DOMAIN_WITHOUT_NAMED_COMPARATOR')
    seen={(r.get('domain_id'),r.get('comparator_id')) for r in receipts}
    if required-seen: errors.append('MISSING_NAMED_COMPARATOR_RUNS')
    if seen-required: errors.append('UNREGISTERED_DOMAIN_OR_COMPARATOR_RUNS')
    runids=[r.get('run_id') for r in receipts]
    if len(runids)!=len(set(runids)): errors.append('DUPLICATE_RUN_ID')
    hashes={}
    for r in receipts:
        for a in r.get('native_artifacts',[]):
            if a.get('role')=='run_output':
                key=(r.get('domain_id'),r.get('system_role'),a.get('sha256'))
                if key in hashes and hashes[key]!=r.get('cluster_id'):
                    errors.append('SAME_NATIVE_RUN_REUSED_AS_INDEPENDENT_CLUSTER')
                hashes[key]=r.get('cluster_id')
    family_cells=sum(len(d.get('strict_performance_vector',[]))*len(d.get('comparators',[])) for d in domains)
    for domain in domains:
        for comp in domain.get('comparators',[]):
            errs=contract_errors(domain,comp)
            for spec in (comp.get('leadership_evidence'),):
                if not spec: errs.append('LEADERSHIP_EVIDENCE_ARTIFACT_MISSING')
                elif check_artifact(base,spec): errs.append('LEADERSHIP_EVIDENCE_ARTIFACT_UNVERIFIED')
            monotone=(domain.get('capacity_monotonicity') or {}).get('evidence_artifact')
            if not monotone or check_artifact(base,monotone): errs.append('PEAK_BRACKET_MONOTONICITY_ARTIFACT_UNVERIFIED')
            selected=[r for r in receipts if (r.get('domain_id'),r.get('comparator_id'))==(domain['domain_id'],comp['comparator_id'])]
            reports=[assess_run(r,domain,comp,base) for r in selected]
            if not reports: errs.append('NOT_RUN')
            clusters=sorted({str(r.get('cluster_id')) for r in reports})
            paired={m['metric_id']:[] for m in domain['strict_performance_vector']}
            peaksets=[]
            for cluster in clusters:
                arms={role:[r for r in reports if str(r['cluster_id'])==cluster and r['system_role']==role] for role in ('user','comparator')}
                if not all(arms.values()): errs.append('UNMATCHED_PAIRED_CLUSTER:'+cluster);continue
                peaks={role:assess_peak_search(rs) for role,rs in arms.items()}
                peaksets.append({'cluster_id':cluster,'arms':peaks})
                if any(p.get('errors') for p in peaks.values()): errs.append('PEAK_EVIDENCE_INCOMPLETE:'+cluster);continue
                for metric in domain['strict_performance_vector']:
                    mid=metric['metric_id']
                    # Conservative capacity comparison: observed user service
                    # must beat comparator's first actually failed higher load.
                    u=peaks['user']['lower_tested_capacity'] if mid=='capacity' else peaks['user']['metrics'].get(mid)
                    c=peaks['comparator']['upper_failed_load'] if mid=='capacity' else peaks['comparator']['metrics'].get(mid)
                    if u is None or c is None: errs.append('METRIC_NOT_MEASURED:'+mid);continue
                    paired[mid].append({'cluster_id':cluster,'outcome_user':u,'outcome_comparator':c})
            if any(r['evidence_errors'] for r in reports): errs.append('RUN_EVIDENCE_GATES_FAILED')
            stats=strict_vector(paired,domain['strict_performance_vector'],register['statistics'],
                                domain['minimum_independent_clusters'],max(1,family_cells))
            errs.extend(stats['errors'])
            comparisons.append({'domain_id':domain['domain_id'],'comparator_id':comp['comparator_id'],
                'product_name':comp['product_name'],'passed':not errs,
                'status':'ELIGIBLE_UNDER_DECLARED_CONTRACT' if not errs else 'NOT_ESTABLISHED',
                'errors':unique(errs),'runs':reports,'peak_brackets':peaksets,'statistics':stats})
    passed=not errors and len(comparisons)==len(required) and all(c['passed'] for c in comparisons)
    return {'schema_version':'peak-assessment/1.0','all_30_all_named_competitors_pass':passed,
        'status':'ELIGIBLE_UNDER_DECLARED_CONTRACT' if passed else 'ALL_DOMAIN_PEAK_SUPERIORITY_NOT_ESTABLISHED',
        'limitations':'File hashes establish integrity after capture. Identity, task leadership, true independence and external measurement accuracy still require credible primary records and review.',
        'expected_domain_count':30,'registered_domain_count':len(domains),'required_named_comparators':len(required),
        'public_reference_rows':register.get('public_reference_row_count',0),
        'reference_rows_are_not_product_executions':True,
        'passed_named_comparators':sum(c['passed'] for c in comparisons),'errors':errors,'comparisons':comparisons}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contracts',type=Path,default=HERE/'domain_contracts.json')
    parser.add_argument('--receipts',type=Path,required=True)
    parser.add_argument('--base',type=Path,default=HERE)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    register=json.loads(args.contracts.read_text());receipts=json.loads(args.receipts.read_text())
    if isinstance(receipts,dict): receipts=receipts['receipts']
    result=assess_all(register,receipts,args.base)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='comparisons'}))

if __name__=='__main__':main()
