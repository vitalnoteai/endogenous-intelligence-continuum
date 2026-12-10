#!/usr/bin/env python3
"""Build explicit proposed peak contracts without inventing product evidence."""
from __future__ import annotations
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[1]  # Public repository root, independent of checkout name.
ATLAS = WORKSPACE / '03_Data/Thirty_Domain_Atlas.csv'
REGISTER = HERE / 'named_target_mapping.csv'
PUBLIC = HERE.parent / 'public_comparison_register.csv'

# Durations below are proposed test requirements, not claimed industry standards.
# Units describe completed, quality-qualified service; none is merely offered load.
# id, quantity unit, rate unit, rate period seconds, duration days, workload,
# resources, mandatory quality constraints, follow-up requirements
SPECS = [
 ('D01','verified engineering tasks','verified engineering tasks/hour',3600,1,
  'Frozen unseen repository engineering tasks, dependency complexity and hidden tests; independent projects.',
  'Same model/tool access, CPU/GPU, token, wall-time and inherited-development budgets.',
  'Functional and security tests; novelty/duplicate rule; no hidden-test access.', 'All hidden tests and regression suites after task completion.'),
 ('D02','successful requests','successful requests/second',1,1,
  'Frozen request-size/mix and sustained saturated arrivals with registered burst envelope.',
  'Same host fleet, CPU/GPU/RAM, region, replicas and network; include autoscaling delay.',
  'Tail latency, error fraction, availability and energy/cost ceilings.', 'Recovery after burst and scale-down must be observed.'),
 ('D03','delivered MWh','MW sustained',3600,3,
  'Matched islanded load shape, source availability and disturbance cases, with demand above delivered capacity.',
  'Same generation, line limits, batteries, initial SOC, forecasts and external energy.',
  'Frequency/voltage and protection limits where physical; zero energy duplication and registered ENS ceiling.', 'At least 72 hours and complete registered SOC cycles.'),
 ('D04','compliant delivered cubic metres','compliant cubic metres/day',86400,7,
  'Matched customer-demand pattern, topology, leak/failure cases and water quality transport.',
  'Same pumps, pipes, reservoir starting stock, source water and electricity limits.',
  'Minimum pressure, potability, leakage and terminal reservoir stock.', 'Full storage turnover and water-quality transport horizon.'),
 ('D05','recoverable compliant cubic metres','recoverable cubic metres/day',86400,365,
  'Complete frozen hydrological year including drought, rainfall and evaporation regimes.',
  'Same catchment, water rights, area, construction budget, pumps and initial storage.',
  'Water quality, ecological releases, flood limits and no net reserve extraction.', 'Annual water balance and next-season reserve.'),
 ('D06','qualified cubic metres of material','qualified cubic metres/day',86400,7,
  'Frozen mix families and feedstock batches at line saturation; blind material testing.',
  'Same plant, batch time, feedstock, curing resources, energy and capital.',
  'Strength, durability, workability, rejected material, embodied emissions and cost.', 'Registered curing and durability follow-up, including 90-day tests where applicable.'),
 ('D07','completed quality-qualified patient episodes','patient episodes/day',86400,28,
  'Matched acuity-adjusted arrivals and downstream beds/lab/transport workload.',
  'Same staffed beds, personnel, diagnostic capacity, equipment and clinical information.',
  'Clinical safety, acuity-specific delay, mortality/readmission and no deferred care.', 'Complete episodes plus registered post-discharge safety horizon.'),
 ('D08','completed qualifying emergency responses','qualifying emergency responses/hour',3600,7,
  'Frozen incident locations, priority/severity mix, traffic and hospital handover delays.',
  'Same staffed ambulances, bases, shift rules, supplies, dispatch information and travel model.',
  'Priority-specific response time, clinical protocol, safe driving and crew fatigue.', 'Full shifts, handovers and return-to-readiness cycle.'),
 ('D09','surveillance records resolved within detection requirements','qualified surveillance records/second',1,28,
  'Matched labelled event streams, outbreaks, missingness and adversarial false signals.',
  'Same data latency/access, reporting sites, compute, epidemiologist time and training cutoff.',
  'Detection sensitivity, specificity, alert delay and public-health false-alarm burden.', 'Outbreak labels and registered confirmation window.'),
 ('D10','correct medication orders fulfilled within target','qualified medication orders/day',86400,90,
  'Matched prescription case mix, substitutions, shortage and replenishment schedules.',
  'Same stock, suppliers, procurement budget, pharmacists, robots and storage.',
  'Wrong/late medication, cold chain, expiry, stockouts and patient harm.', 'Replenishment and expiry horizon; preserved terminal inventory and outstanding orders.'),
 ('D11','completed guideline-concordant patient care episodes','qualified care episodes/day',86400,365,
  'Matched longitudinal cohorts, disease severity, contact needs and missed-visit process.',
  'Same staffing, visits, digital access, patient time, medicines and information.',
  'Clinical outcomes, timely follow-up, adherence, adverse events and patient burden.', 'Full longitudinal outcome horizon; no transfer of workload beyond observation.'),
 ('D12','completed clinically eligible transplants','eligible transplants/year',31536000,365,
  'Frozen compatible donor-recipient arrivals, sensitization, priorities and logistics.',
  'Same donor pool, allocation constraints, operating slots, transport and viability windows.',
  'Compatibility, equity, discard, graft/patient survival and waiting-list harm.', 'At least one-year cohort follow-up or prospectively justified clinical endpoint.'),
 ('D13','delivered GWh','GW sustained',3600,3,
  'Matched demand geography and N-1/registered contingencies at full load, with chronological dispatch.',
  'Same generation/fuel, AC/HVDC network, storage, initial SOC, reserves and forecasts.',
  'Thermal, voltage, frequency, ramp, contingency and energy-balance limits; ENS ceiling.', 'At least 72 chronological hours and complete storage recovery.'),
 ('D14','completed SLA-qualified compute work units','qualified work units/hour',3600,7,
  'Frozen heterogeneous jobs, deadlines, arrivals and resource contention at saturation.',
  'Same hosts, accelerators, RAM, network, power cap and job information.',
  'Tail completion time, errors, deadlines, thermal limits, energy and no lost jobs.', 'Backlog clearance and steady service across daily cycles.'),
 ('D15','delivered discharge kWh','usable discharge kW sustained',3600,30,
  'Frozen charge/discharge duty cycle, ambient temperature and grid-service requests.',
  'Same cells, usable energy, inverter, cooling, grid input and initial normalized SOC.',
  'Temperature, voltage, safety, efficiency, degradation and equal cycle-end SOC.', 'Repeated complete SOC cycles plus registered ageing horizon.'),
 ('D16','good wafers','good wafers/day',86400,90,
  'Frozen process routes, recipe/product mix, rework and failures; full fab cycle.',
  'Same tools, maintenance windows, operators, energy and work in process.',
  'Yield, defect density, cycle time, contamination and no hidden WIP buildup.', 'Full wafer completion through final electrical yield.'),
 ('D17','qualified finished products','qualified finished products/hour',3600,7,
  'Frozen product mix, routing, changeovers, failures and order deadlines.',
  'Same machines, staffing, materials, maintenance, energy and starting WIP.',
  'Defects, safety, tardiness, scrap and terminal WIP.', 'Full production and maintenance cycle.'),
 ('D18','crew-equivalent days of complete life support','crew-equivalents sustained',86400,180,
  'Frozen crew metabolic loads, water/waste profiles and fault/recovery scenarios.',
  'Same launch mass, volume, energy, oxygen/water reserves and resupply allowance.',
  'Water/air chemistry, CO2/O2 limits, microbial safety, reliability and no consumable depletion.', 'Closed material balance and registered consumables replacement cycle.'),
 ('D19','safe completed scheduled flights','qualified flights/day',86400,28,
  'Matched fleet rotations, routes, weather, maintenance and airport constraints.',
  'Same aircraft, crews, spare parts, slots, reserves and operating budget.',
  'Airworthiness, duty limits, completion, arrival delay and maintenance debt.', 'Full rotation and deferred-maintenance closure.'),
 ('D20','completed qualified passenger trips','qualified passenger trips/hour',3600,7,
  'Frozen origin-destination demand, modal mix, incidents and priority traffic.',
  'Same roads, transit fleet, signal control, parking, crews and energy.',
  'Safety, emergency access, tail travel time, emissions and no boundary congestion export.', 'Network inflow/outflow balance across daily cycles.'),
 ('D21','qualified train movements','qualified train movements/hour',3600,7,
  'Frozen timetable, freight/passenger mix, incidents and station dwell.',
  'Same tracks, signalling, rolling stock, crews, traction power and possession windows.',
  'Headways, safety, punctuality, missed connections and terminal queue.', 'Complete rolling-stock and crew circulation.'),
 ('D22','completed qualified TEU movements','qualified TEU/hour',3600,28,
  'Matched vessel arrivals, vessel/container mix and landside demand.',
  'Same berths, cranes, yards, workforce, vehicles and gate/rail capacity.',
  'Safety, damage, vessel turnaround, yard dwell and terminal inventory.', 'Complete yard turnover and vessel/gate cycle.'),
 ('D23','on-time correctly fulfilled order lines','qualified order lines/day',86400,90,
  'Matched demand, suppliers, lead times, disruptions and product perishability.',
  'Same factories, stock, warehouses, carriers, cash and procurement/energy budget.',
  'Fill rate, lateness, damage, emissions, expiry and no stock/backorder depletion shift.', 'Full replenishment cycle and terminal stock/backlog accounting.'),
 ('D24','permit-compliant treated cubic metres','compliant cubic metres/day',86400,90,
  'Frozen influent flow, contaminant composition, temperature and upset events.',
  'Same tanks, biomass, aeration, pumps, reagents, power and sludge route.',
  'All effluent permit limits, sludge constraints, energy and biological stability.', 'Hydraulic/solids retention and biomass recovery.'),
 ('D25','quality-qualified harvested tonnes','qualified tonnes/hectare-year',31536000,365,
  'Frozen crop/cultivar, soil, weather, pest pressure and complete crop seasons.',
  'Same cultivated hectares, water allocation, fertility, equipment, capital and labour.',
  'Yield quality, runoff/leaching, soil health, annual cost and terminal water/soil reserve.', 'Complete harvest and next-season soil/water state; rate normalized by fixed hectares.'),
 ('D26','wildfire incident-hours meeting forecast/response requirements','concurrent qualified wildfire incidents',3600,7,
  'Independent held-out fires with frozen weather, terrain, fuels and observation latency.',
  'Same compute, sensors, forecast information and response resources; distinguish prediction from suppression.',
  'Forecast accuracy/lead time or suppression outcome, safety and false alarms by exact task.', 'Full incident progression and registered forecast lead times.'),
 ('D27','completed priority disaster-service missions','qualified disaster missions/day',86400,30,
  'Frozen incident severity, infrastructure damage, displaced demand and restoration dependencies.',
  'Same crews, supplies, transport, shelters, communications and budget.',
  'Life safety, access, unmet essential demand, mission timeliness and no stock exhaustion.', 'Restoration and replenishment horizon, not report-generation latency.'),
 ('D28','successfully delivered payload bits','qualified payload bits/second',1,7,
  'Frozen traffic mix, topology, failures, packet sizes and load geography.',
  'Same links, spectrum, routers, power, queues, telemetry and protection configuration.',
  'Loss, tail latency, jitter, SLA, convergence and no queue growth.', 'Sustained load and failure/recovery episodes.'),
 ('D29','correctly resolved security events','qualified security events/second',1,7,
  'Frozen labelled benign/malicious mix, attack stages, event arrivals and evasions.',
  'Same telemetry, tools, threat-intelligence cutoff, analyst effort, compute and authority.',
  'Detection/response accuracy, time to containment, false actions and essential-service availability.', 'Complete incident resolution and restoration; count false positives/negatives.'),
 ('D30','correctly finalized payment transactions','qualified finalized transactions/second',1,7,
  'Frozen transaction sizes, settlement deadlines, liquidity shocks and labelled fraud.',
  'Same liquidity, rails, hardware, rules, priorities, fraud information and training cutoff.',
  'Finality, reconciliation, loss, false decline, tail latency and no settlement backlog.', 'Settlement finality plus registered fraud-loss realization window.'),
]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build():
    atlas = {r['domain_id']: r for r in csv.DictReader(ATLAS.open())}
    candidates = {r['domain_id']: r for r in csv.DictReader(REGISTER.open())}
    public = list(csv.DictReader(PUBLIC.open())) if PUBLIC.exists() else []
    domains = []
    for did, quantity, unit, period, days, workload, resources, quality, followup in SPECS:
        r = candidates[did]
        names = [n.strip() for n in r['candidate_name'].split(';')]
        owners = [n.strip() for n in r['vendor_or_owner'].split(';')]
        comparators = [{
            'comparator_id': f'{did}_C{i+1:02d}', 'product_name': name,
            'vendor': owners[min(i, len(owners)-1)],
            'required_version': None, 'required_build': None,
            'version_status': 'EXECUTED_BUILD_NOT_VERIFIED',
            'documentation_version_observed': r['version_observed'],
            'leadership_status': r['leadership_status'],
            'leadership_evidence': None, 'current_as_of': '2026-12-10',
            'whole_product_task_match': 'NOT_ESTABLISHED',
            'official_source_url': r['official_source_url'],
            'additional_official_source': r['additional_official_source'],
            'execution_status': r['status'],
            'task_scope_note': r['scope_limit'],
        } for i, name in enumerate(names)]
        domains.append({
            'domain_id': did, 'domain': atlas[did]['domain'],
            'contract_status': 'PROPOSED_UNEXECUTED_REQUIRES_FREEZE',
            'claim_scope': 'whole_product_peak_superiority',
            'service_quantity_unit': quantity, 'capacity_unit': unit,
            'capacity_period_seconds': period, 'minimum_duration_seconds': days*86400,
            'duration_status': 'PROPOSED_TEST_REQUIREMENT_NOT_INDUSTRY_STANDARD',
            'minimum_intervals': 3, 'full_load_min_fraction': .98,
            'minimum_qualified_service_fraction': 1.0,
            'warmup_policy': 'Exclude registered warmup; retain complete post-warmup observations.',
            'workload': workload, 'resource_constraints': resources,
            'quality_constraints_description': quality,
            'quality_constraints': [{'metric_id': 'domain_quality_limits',
                'direction': 'registered', 'limit': None,
                'status': 'NUMERIC_LIMITS_AND_MEASUREMENT_NOT_YET_FROZEN'}],
            'followup_requirements': followup,
            'reserve_policy': 'preserve_terminal',
            'soc_cycle_exception': 'Only declared normalized SOC cycles; every cycle closes without net depletion.',
            'minimum_independent_clusters': 8,
            'cluster_unit': 'Independent workload/site/event/seed units frozen before outcomes; repeated cycles are not independent.',
            'peak_requirement': 'Observed sustained pass and actual higher-load saturation/failure bracket for each system, or independently checked analytical upper bound.',
            'strict_performance_vector': [
                {'metric_id': 'capacity', 'direction': 'higher', 'margin': 0.0, 'unit': unit},
                {'metric_id': 'quality_fraction', 'direction': 'higher', 'margin': 0.0, 'unit': 'fraction', 'upper_bound': 1.0},
                {'metric_id': 'cost_per_qualified', 'direction': 'lower', 'margin': 0.0, 'unit': 'matched currency per completed qualified unit', 'lower_bound': 0.0},
            ],
            'vector_status': 'CONSERVATIVE_ALL_COMPONENTS_STRICT_GOAL; no weighted aggregate and no silent relaxation to noninferiority.',
            'required_user_version': None, 'required_user_build': None,
            'cost_unit': None,
            'capacity_monotonicity': {'status':'NOT_YET_JUSTIFIED','evidence_artifact':None},
            'frozen_metadata': None, 'seal': None,
            'comparators': comparators,
            'public_reference_context': [{
                'reference_id':f'R{i+1:03d}', 'public_product':x['public_product'],
                'public_measurement':x['public_measurement'],'source_url':x['source_url'],
                'evidence_type':x['evidence_type'],'conditions':x['conditions'],
                'comparison_status':x['comparison_status'],
                'mapping_status':'REFERENCE_CONTEXT_NOT_AN_EXECUTED_TARGET_OR_AUTOMATIC_PRODUCT_EQUIVALENCE',
            } for i,x in enumerate(public) if x['domain_id']==did],
            'archived_user_metric': {k: atlas[did][k] for k in [
                'primary_modeled_result_from_table_5', 'secondary_result_or_comparator_from_table_5',
                'manuscript_table', 'data_type']},
        })
    return {
        'schema_version': 'peak-contracts/1.0',
        'expected_domains': [f'D{i:02d}' for i in range(1,31)],
        'claim': 'All 30 domains, every named required comparator, strict registered vector at sustainable peak.',
        'status': 'CONTRACT_REGISTER_NOT_EXPERIMENTAL_EVIDENCE',
        'source_repository_reference_commit':'9c0fbe073ce3776a873c9656208eeb924b6a8042',
        'public_reference_row_count':len(public),
        'expected_named_comparators': [{'domain_id':d['domain_id'],'comparator_id':c['comparator_id'],
            'product_name':c['product_name']} for d in domains for c in d['comparators']],
        'coverage_note':'31 named target implementations and 38 public reference rows are distinct counts. Multiple reports, studies and products can concern one domain; a reference row is not an executed comparator.',
        'selection_limit': 'Candidates from the existing register are named targets. Current leadership and exact whole-product task match remain unverified.',
        'statistics': {'family_alpha': .05, 'multiplicity': 'Bonferroni over every registered domain/comparator/vector cell',
                       'bootstrap_replicates': 20000, 'bootstrap_seed': 9167301,
                       'method': 'existing harness equal-weight independent-cluster percentile bootstrap; approximate inference'},
        'sources': [{'path': str(p.relative_to(WORKSPACE)), 'sha256': sha(p)} for p in (ATLAS, REGISTER, PUBLIC) if p.exists()],
        'domains': domains,
    }


def main():
    register = build()
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE/'domain_contracts.json').write_text(json.dumps(register,indent=2)+'\n')
    fields = ['domain_id','domain','capacity_unit','minimum_duration_days','workload','resource_constraints',
              'quality_constraints','followup','named_candidates','version_status','leadership_status','contract_status']
    with (HERE/'domain_contracts.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=fields);out.writeheader()
        for d in register['domains']:
            out.writerow({'domain_id':d['domain_id'],'domain':d['domain'],'capacity_unit':d['capacity_unit'],
                'minimum_duration_days':d['minimum_duration_seconds']/86400,'workload':d['workload'],
                'resource_constraints':d['resource_constraints'],'quality_constraints':d['quality_constraints_description'],
                'followup':d['followup_requirements'],'named_candidates':'; '.join(c['product_name'] for c in d['comparators']),
                'version_status':'EXECUTED_BUILD_NOT_VERIFIED','leadership_status':'CANDIDATE_NOT_RANKED','contract_status':d['contract_status']})
    print(json.dumps({'domains':len(register['domains']), 'named_comparators':sum(len(d['comparators']) for d in register['domains']),
                      'status':register['status']}))

if __name__ == '__main__':
    main()
