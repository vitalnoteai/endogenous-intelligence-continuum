"""Software fixtures only. These tests are never empirical product evidence."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import peak_assessor as p


def contract():
    return {'domain_id':'D03','minimum_intervals':3,'minimum_duration_seconds':10800,
            'capacity_period_seconds':3600,'capacity_unit':'qualified units/hour',
            'full_load_min_fraction':.98,'minimum_qualified_service_fraction':1.,
            'reserve_policy':'preserve_terminal',
            'quality_constraints':[{'metric_id':'error','direction':'upper','limit':.1}],
            'required_user_version':'fixture-v1','required_user_build':'fixture-build',
            'frozen_metadata':{k:'a'*64 for k in p.MATCH_KEYS},
            'cost_unit':'fixture-currency'}


def trace():
    return {'initial_backlog':0,'initial_reserves':{'stock':10},'target_offered_capacity':10,
        'cost_unit':'fixture-currency','intervals':[
         {'start_s':i*3600,'end_s':(i+1)*3600,'offered':10,'served':10,'qualified':10,
          'backlog':0,'reserves':{'stock':10},'cost':2,'quality':{'error':.01}} for i in range(3)]}


def report(data,runid='fixture'):
    return {'run_id':runid,'cluster_id':'FIXTURE_ONLY','system_role':'user',
            'evidence_errors':['FIXTURE_NOT_EMPIRICAL'],'trace':p.trace_summary(data,contract())}


class PeakTraceTests(unittest.TestCase):
    def test_closed_sustained_trace_passes_physical_software_gate(self):
        r=p.trace_summary(trace(),contract())
        self.assertTrue(r['sustained_pass']);self.assertEqual(r['metrics']['capacity'],10)
    def test_offered_load_cannot_be_claimed_as_served_capacity(self):
        d=trace();d['claimed_capacity']=10
        for row in d['intervals']:row['served']=row['qualified']=8
        r=p.trace_summary(d,contract())
        self.assertIn('CLAIMED_CAPACITY_NOT_COMPLETED_SERVICE',r['errors'])
        self.assertIn('UNSERVED_LOAD',r['errors']);self.assertEqual(r['metrics']['capacity'],8)
    def test_drained_reserve_is_rejected(self):
        d=trace();d['intervals'][-1]['reserves']['stock']=9
        self.assertIn('RESERVE_DEPLETION',p.trace_summary(d,contract())['errors'])
    def test_queue_growth_is_rejected(self):
        d=trace()
        for i,row in enumerate(d['intervals']):row['backlog']=i+1
        r=p.trace_summary(d,contract())
        self.assertIn('QUEUE_GROWTH',r['errors']);self.assertIn('QUEUE_TREND_GROWTH',r['errors'])
    def test_snapshot_is_not_sustained(self):
        d=trace();d['intervals']=[]
        self.assertIn('NO_CHRONOLOGICAL_TRACE',p.trace_summary(d,contract())['errors'])
    def test_duration_parameter_cannot_replace_observations(self):
        d=trace();d['declared_duration_seconds']=1000000;d['intervals']=d['intervals'][:1]
        self.assertIn('INSUFFICIENT_DURATION',p.trace_summary(d,contract())['errors'])
    def test_nan_rejected(self):
        d=trace();d['intervals'][1]['served']=float('nan')
        r=p.trace_summary(d,contract());self.assertFalse(r['sustained_pass'])
        self.assertTrue(any(x.startswith('MALFORMED_OR_NONFINITE_TRACE') for x in r['errors']))
    def test_underload_is_rejected(self):
        d=trace();d['target_offered_capacity']=20
        self.assertIn('NOT_FULL_LOAD',p.trace_summary(d,contract())['errors'])
    def test_gapped_trace_rejected(self):
        d=trace();d['intervals'][1]['start_s']=4000
        self.assertIn('NONCONTIGUOUS_TRACE',p.trace_summary(d,contract())['errors'])
    def test_qualified_output_cannot_exceed_output(self):
        d=trace();d['intervals'][0]['qualified']=11
        self.assertIn('QUALIFIED_EXCEEDS_SERVED',p.trace_summary(d,contract())['errors'])
    def test_quality_violation_rejected(self):
        d=trace();d['intervals'][1]['quality']['error']=.2
        self.assertIn('QUALITY_LIMIT_FAILED',p.trace_summary(d,contract())['errors'])
    def test_missing_quality_constraint_rejected(self):
        c=contract();c['quality_constraints'][0]['limit']=None
        self.assertIn('QUALITY_CONTRACT_UNSET',p.trace_summary(trace(),c)['errors'])
    def test_invalid_service_fractions_rejected(self):
        for key,value in [('minimum_qualified_service_fraction',-0.1),('minimum_qualified_service_fraction',1.1),
                          ('full_load_min_fraction',0),('full_load_min_fraction',1.1)]:
            c=contract();c[key]=value
            self.assertIn('INVALID_SERVICE_OR_FULL_LOAD_FRACTION',p.trace_summary(trace(),c)['errors'])
    def test_closed_normalized_soc_cycles_permitted(self):
        d=trace();c=contract();c['reserve_policy']='normalized_soc_cycles'
        d['initial_reserves']={'stock':.8};d['reserve_kinds']={'stock':'normalized_state_of_charge'}
        for row in d['intervals']:row['reserves']={'stock':.8}
        d['soc_cycles']=[{'start_interval':i,'end_interval_exclusive':i+1} for i in range(3)]
        self.assertTrue(p.trace_summary(d,c)['sustained_pass'])
    def test_soc_cycles_cannot_hide_depletion(self):
        d=trace();c=contract();c['reserve_policy']='normalized_soc_cycles'
        d['initial_reserves']={'stock':.8};d['reserve_kinds']={'stock':'normalized_state_of_charge'}
        for row,v in zip(d['intervals'],[.7,.8,.8]):row['reserves']={'stock':v}
        d['soc_cycles']=[{'start_interval':i,'end_interval_exclusive':i+1} for i in range(3)]
        self.assertIn('SOC_CYCLE_DEPLETION',p.trace_summary(d,c)['errors'])
    def test_energy_stock_cannot_masquerade_as_normalized_soc(self):
        d=trace();c=contract();c['reserve_policy']='normalized_soc_cycles'
        d['soc_cycles']=[{'start_interval':i,'end_interval_exclusive':i+1} for i in range(3)]
        self.assertIn('SOC_EXCEPTION_FOR_NON_SOC_RESERVE',p.trace_summary(d,c)['errors'])
    def test_higher_load_not_executed_is_not_a_peak(self):
        r=p.assess_peak_search([report(trace())])
        self.assertIn('UNTESTED_HIGHER_LOAD_OR_NO_VALID_SATURATION_BRACKET',r['errors'])
    def test_actual_failed_higher_load_forms_only_a_bracket(self):
        d=trace();d['target_offered_capacity']=12
        for row in d['intervals']:row['offered']=12
        r=p.assess_peak_search([report(trace(),'pass'),report(d,'higher')])
        self.assertEqual(r['lower_tested_capacity'],10);self.assertEqual(r['upper_failed_load'],12)
        self.assertIn('BRACKET_NOT_WHOLE_PRODUCT_EVIDENCE',r['errors'])
    def test_short_failed_probe_cannot_certify_upper_bracket(self):
        d=trace();d['target_offered_capacity']=12
        for row in d['intervals']:row['offered']=12
        d['intervals']=d['intervals'][:1]
        r=p.assess_peak_search([report(trace(),'pass'),report(d,'higher')])
        self.assertEqual(r['status'],'HIGHEST_TESTED_PASS_ONLY')


class ReceiptAndCoverageTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name)
        self.path=self.base/'fixture_trace.json';self.path.write_text(json.dumps(trace()))
        self.comp={'comparator_id':'D03_C01','product_name':'EXPLICIT SOFTWARE FIXTURE',
                   'required_version':'fixture-v1','required_build':'fixture-build'}
        self.r={'schema_version':'peak-receipt/1.0','run_id':'FIXTURE_NOT_AN_EXPERIMENT',
            'domain_id':'D03','comparator_id':'D03_C01','system_role':'comparator',
            'execution_origin':'fixture','system_kind':'fixture','measurement_scope':'fixture',
            'identity':{'product_name':'EXPLICIT SOFTWARE FIXTURE','version':'fixture-v1','build':'fixture-build'},
            'contract_sha256':p.contract_hash(contract()),'cluster_id':'fixture-unit',
            'matched':{k:'b'*64 for k in p.MATCH_KEYS},'native_artifacts':[],
            'trace_artifact':{'path':self.path.name,'sha256':p.sha_file(self.path)}}
    def tearDown(self):self.tmp.cleanup()
    def test_altered_raw_trace_hash_rejected(self):
        self.path.write_text(self.path.read_text()+' ')
        r=p.assess_run(self.r,contract(),self.comp,self.base)
        self.assertIn('ARTIFACT_HASH_MISMATCH:trace',r['evidence_errors'])
    def test_altered_original_native_artifact_hash_rejected(self):
        raw=self.base/'native_fixture.json';raw.write_text('{"fixture":1}')
        self.r['native_artifacts']=[{'path':raw.name,'sha256':p.sha_file(raw),'role':'run_output'}]
        raw.write_text('{"fixture":2}')
        r=p.assess_run(self.r,contract(),self.comp,self.base)
        self.assertIn('ARTIFACT_HASH_MISMATCH:native_fixture.json',r['evidence_errors'])
    def test_marketing_is_not_product_execution(self):
        self.r['execution_origin']='marketing_summary'
        r=p.assess_run(self.r,contract(),self.comp,self.base)
        self.assertIn('NOT_AN_ACTUAL_PRODUCT_RUN',r['evidence_errors'])
    def test_source_simulation_is_not_product_execution(self):
        self.r['execution_origin']='actual_source_simulation';self.r['measurement_scope']='model_component'
        r=p.assess_run(self.r,contract(),self.comp,self.base)
        self.assertIn('NOT_AN_ACTUAL_PRODUCT_RUN',r['evidence_errors'])
        self.assertIn('COMPONENT_OR_MODEL_ONLY',r['evidence_errors'])
    def test_fixtures_never_empirical_pass(self):
        r=p.assess_run(self.r,contract(),self.comp,self.base)
        self.assertFalse(r['eligible_for_whole_product_evidence'])
    def test_actual_whole_user_prototype_is_permitted_by_type_gate(self):
        self.r.update(system_role='user',system_kind='research_prototype',measurement_scope='whole_system',execution_origin='actual_system_run')
        r=p.assess_run(self.r,contract(),self.comp,self.base)
        for error in ['UNQUALIFIED_PRODUCT_KIND','COMPONENT_OR_MODEL_ONLY','NOT_AN_ACTUAL_PRODUCT_RUN']:
            self.assertNotIn(error,r['evidence_errors'])
        # Fixture still has absent identity/native/manifests and cannot be evidence.
        self.assertFalse(r['eligible_for_whole_product_evidence'])
    def test_comparator_cannot_substitute_a_prototype(self):
        self.r.update(system_kind='research_prototype',measurement_scope='whole_system',execution_origin='actual_system_run')
        r=p.assess_run(self.r,contract(),self.comp,self.base)
        self.assertIn('UNQUALIFIED_PRODUCT_KIND',r['evidence_errors'])
    def test_unmatched_information_and_resources_rejected(self):
        r=p.assess_run(self.r,contract(),self.comp,self.base)
        self.assertIn('UNMATCHED_RESOURCES_SHA256',r['evidence_errors'])
        self.assertIn('UNMATCHED_INFORMATION_SHA256',r['evidence_errors'])
    def test_wrong_product_build_rejected(self):
        self.r['identity']['build']='other-build'
        r=p.assess_run(self.r,contract(),self.comp,self.base)
        self.assertIn('EXECUTED_VERSION_OR_BUILD_MISMATCH',r['evidence_errors'])
    def test_missing_domains_and_comparators_rejected(self):
        register=json.loads((p.HERE/'domain_contracts.json').read_text())
        register['domains']=register['domains'][:1]
        r=p.assess_all(register,[],self.base)
        self.assertIn('MISSING_OR_DUPLICATE_DOMAIN_CONTRACTS',r['errors'])
        self.assertIn('MISSING_NAMED_COMPARATOR_RUNS',r['errors'])
        self.assertFalse(r['all_30_all_named_competitors_pass'])
    def test_register_has_all_30_and_31_targets_and_38_context_rows(self):
        register=json.loads((p.HERE/'domain_contracts.json').read_text())
        self.assertEqual({d['domain_id'] for d in register['domains']},p.EXPECTED)
        self.assertEqual(sum(len(d['comparators']) for d in register['domains']),31)
        self.assertEqual(sum(len(d['public_reference_context']) for d in register['domains']),38)
    def test_omitted_second_named_target_is_rejected(self):
        register=json.loads((p.HERE/'domain_contracts.json').read_text())
        register['domains'][-1]['comparators']=register['domains'][-1]['comparators'][:1]
        r=p.assess_all(register,[],self.base)
        self.assertIn('NAMED_TARGET_COVERAGE_CHANGED',r['errors'])
    def test_same_native_run_cannot_be_independent_replicates(self):
        register=json.loads((p.HERE/'domain_contracts.json').read_text())
        a=copy.deepcopy(self.r);b=copy.deepcopy(self.r)
        a['run_id']='fixture-a';b['run_id']='fixture-b';a['cluster_id']='a';b['cluster_id']='b'
        for r in [a,b]:r['native_artifacts']=[{'path':self.path.name,'sha256':p.sha_file(self.path),'role':'run_output'}]
        r=p.assess_all(register,[a,b],self.base)
        self.assertIn('SAME_NATIVE_RUN_REUSED_AS_INDEPENDENT_CLUSTER',r['errors'])


class StatisticsTests(unittest.TestCase):
    def test_empty_vector_cannot_pass(self):
        r=p.strict_vector({},[],{'family_alpha':.05,'bootstrap_replicates':1000,'bootstrap_seed':1},8,1)
        self.assertFalse(r['passed']);self.assertIn('EMPTY_STRICT_PERFORMANCE_VECTOR',r['errors'])
    def test_duplicate_metric_ids_cannot_pass(self):
        v={'metric_id':'capacity','direction':'higher','margin':0}
        r=p.strict_vector({},[v,v],{'family_alpha':.05,'bootstrap_replicates':1000,'bootstrap_seed':1},8,1)
        self.assertIn('DUPLICATE_PERFORMANCE_METRIC_ID',r['errors'])
    def test_invalid_cluster_minimum_cannot_pass(self):
        for n in [0,-1,1,True,2.5]:
            r=p.strict_vector({},[{'metric_id':'capacity','direction':'higher','margin':0}],
                {'family_alpha':.05,'bootstrap_replicates':1000,'bootstrap_seed':1},n,1)
            self.assertIn('INVALID_MINIMUM_INDEPENDENT_CLUSTER_COUNT',r['errors'])
    def test_repeated_cases_do_not_create_independent_clusters(self):
        data={'capacity':[{'cluster_id':'one','outcome_user':2,'outcome_comparator':1} for _ in range(100)]}
        r=p.strict_vector(data,[{'metric_id':'capacity','direction':'higher','margin':0}],
          {'family_alpha':.05,'bootstrap_replicates':1000,'bootstrap_seed':1},8,1)
        self.assertFalse(r['passed']);self.assertIn('INSUFFICIENT_INDEPENDENT_CLUSTERS:capacity',r['errors'])
    def test_strict_100_percent_ceiling_is_impossible(self):
        data={'quality_fraction':[{'cluster_id':str(i),'outcome_user':1.,'outcome_comparator':1.} for i in range(8)]}
        r=p.strict_vector(data,[{'metric_id':'quality_fraction','direction':'higher','margin':0,'upper_bound':1.}],
          {'family_alpha':.05,'bootstrap_replicates':1000,'bootstrap_seed':1},8,1)
        self.assertIn('STRICT_SUPERIORITY_IMPOSSIBLE_AT_COMPARATOR_CEILING:quality_fraction',r['errors'])
    def test_clear_fixture_cluster_advantage_passes_statistical_function_only(self):
        data={'capacity':[{'cluster_id':str(i),'outcome_user':20+i,'outcome_comparator':10+i} for i in range(8)]}
        r=p.strict_vector(data,[{'metric_id':'capacity','direction':'higher','margin':0}],
          {'family_alpha':.05,'bootstrap_replicates':1000,'bootstrap_seed':1},8,1)
        self.assertTrue(r['passed']);self.assertEqual(r['metrics']['capacity']['independent_clusters'],8)
    def test_negative_vector_component_rejects_overall_advantage(self):
        data={'capacity':[{'cluster_id':str(i),'outcome_user':20,'outcome_comparator':10} for i in range(8)],
              'cost':[{'cluster_id':str(i),'outcome_user':2,'outcome_comparator':1} for i in range(8)]}
        r=p.strict_vector(data,[{'metric_id':'capacity','direction':'higher','margin':0},
          {'metric_id':'cost','direction':'lower','margin':0}],
          {'family_alpha':.05,'bootstrap_replicates':1000,'bootstrap_seed':1},8,2)
        self.assertFalse(r['passed']);self.assertIn('STRICT_ADVANTAGE_NOT_ESTABLISHED:cost',r['errors'])

if __name__=='__main__':unittest.main(verbosity=2)
