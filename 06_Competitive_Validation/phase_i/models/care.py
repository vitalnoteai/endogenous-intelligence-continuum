"""Bounded administrative, service and cost fixtures for the archived care models."""

from dataclasses import replace
import json

from bindings import shared_digest


def select(result, names):
    return {name: result[name] for name in names}


def d08(native_module, seed, probe_bool):
    m = native_module
    selected = json.loads((m.RESULTS / "FINAL_SELECTED_TOPOLOGY.json").read_bytes())
    if not selected["hospital_state"]:
        raise ValueError("Selected EMS topology lacks the reference hospital-state input")
    config = m.Config(**selected)
    if probe_bool:
        config = replace(config, hospital_state=0)
    workload = shared_digest(m.e.sample_calls(seed, 6, "normal"))
    result = m.simulate(config, seed, mode="normal", hours=6)
    return select(result, ("cases", "mean_response_min", "p90_response_min", "hospital_offload_mean_min",
                           "ed_wait_mean_min", "crew_transport_util_pct", "five_year_cost_musd")), workload


def d09(native_module, seed, probe_bool):
    m = native_module
    # This invented workload consists exclusively of administrative counts. Its
    # 84 days cover the native reporting interruption and subsequent recovery.
    day = m.np.arange(84)[:, None]
    region = m.np.arange(m.REGIONS)[None, :]
    counts = 12 + (day % 7) + (region % 4)
    workload = shared_digest(counts)
    result, _ = m.sim(m.BASE, counts, seed, scenario="administrative", report_loss=probe_bool)
    return select(result, ("mean_lab_backlog", "max_lab_backlog", "lab_recovery_backlog_end",
                           "investigator_backlog_day_mean", "mobile_response_backlog_mean",
                           "measured_operating_cost_usd_day", "clinical_reporting_observed_days")), workload


def d10(native_module, seed, probe_bool):
    m = native_module
    design = m.synthesize_architectures(m.compile_ontology())[-1]
    design = replace(design, capacity_sharing=probe_bool)
    orders = m.generate_demand("normal", seed)
    workload = shared_digest(orders)
    result = m.eval_run(design, "normal", seed, orders)
    return select(result, ("requests", "filled", "availability_pct", "p95_ready_min", "on_time_pct",
                           "tech_hours", "pharmacist_hours", "period_operating_cost_usd")), workload


def d11(native_module, seed, probe_bool):
    m = native_module
    n, weeks = 120, 6
    # Recreate the same two exogenous fixtures the native simulator initializes.
    workload = shared_digest({"population": m.patient_population(n, 111000 + seed),
                              "random_panel": m.random_panel(seed, n, weeks)})
    result = m.simulate(m.BASELINES[-1], seed, n=n, weeks=weeks, scenario="normal",
                        effect_scale=0.75 if probe_bool else 1.0)
    return select(result, ("n", "weeks", "end_reserve_index", "rn_utilization_pct",
                           "clinician_utilization_pct", "patient_burden_minutes_per_patient_week",
                           "annual_cost_per_patient", "assumed_treatment_effect_scale")), workload


def d12(native_module, seed, probe_bool):
    m = native_module
    design = list(m.generated_designs())[-1]
    organs = m.generate_organs(seed, n=40, days=6)
    workload = shared_digest(organs)
    result, _ = m.simulate(design, organs, scenario="normal", cost_mult=1.1 if probe_bool else 1.0)
    return select(result, ("organs_observed", "authorized_accepted", "transplanted", "mean_transit_h",
                           "staff_hours", "courier_km", "total_cost_usd", "cost_per_transplanted_usd")), workload
