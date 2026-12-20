"""Public metadata selections. Every published native identifier must exist in the pinned kernel."""

# A dash means the source spelling does not specify a unit. Units are never
# inferred from numeric magnitude. The three shared profiles are handled separately.
PROFILES = {}


def profile(ids, scope, functions, state, resources, observables, gap):
    for index in ids.split():
        PROFILES["D" + index] = {
            "scope": scope,
            "functions": functions.split(),
            "fields": {
                role: dict(token.split("=", 1) for token in fields.split())
                for role, fields in (("input_or_state", state), ("resource", resources),
                                     ("observable", observables))
            },
            "evidence_gap": gap,
        }


profile("01", "Offline agent request, memory interface and finite action budget",
        "Agent.__init__ Agent.ask Agent._offline", "user=- memory=- trace=-",
        "action_budget_initial=- remaining_action_budget=-", "trace=-",
        "This kernel alone does not demonstrate improvement on unseen engineering problems.")
profile("02 03 04", "Shared profile-based transition, reserve and demand model",
        "signal transition available_actions stage_score decide predictive_search simulate sample_demands upgrade paired_mean_ci",
        "State.q_critical=profile_unit State.q_routine=profile_unit State.reserve=profile_unit State.burden=- Demand.critical=profile_unit Demand.routine=profile_unit",
        "Profile.capacity=profile_unit Profile.reserve_cap=profile_unit Profile.recharge_cap=profile_unit",
        "final_reserve=profile_unit cost=-", "Profile calibration and equivalence to real physical or service networks require independent evidence.")
profile("05", "Aggregate freshwater storage, recovery, allocation and energy",
        "inflows allocate step quality_series simulate dominates",
        "State.reservoir=- State.reclaimed=- State.flex_backlog=- State.burden=-",
        "Design.reuse_cap=- Design.storage_plus=- raw_budget=-", "energy_gwh=GWh discharge_1e8_m3=1e8_m3 ending_backlog=-",
        "These reservoir endpoints do not establish a matched operational reservoir controller comparison.")
profile("06", "Historical material selection and grouped prediction",
        "dataset metrics physical_gates exact_recipe_key split_groups fit_strength_models select_from_pool comparative_trial measured_dominance run recommend",
        "candidate_indices=- pred=- margin=- test_idx=-", "binder_kg_m3=kg/m3 cement_kg_m3=kg/m3 water_kg_m3=kg/m3",
        "historic_strength_mpa=MPa cost_proxy_usd_m3=USD/m3 gwp_proxy_kgco2e_m3=kgCO2e/m3",
        "Measured historical strength and proxy economic or environmental endpoints have distinct evidentiary status. The selector has no physical trajectory.")
profile("07", "Aggregate hospital operations, queues, resources and finances",
        "environmental_sequence _draw_ordered _clamp simulate score enumerate_designs",
        "State.ward=- State.icu=- State.ed_queue=- State.lab_queue=- State.auth_queue=- State.doc_queue=- Weather.arrivals=-",
        "State.supplies=- State.reserve=- State.staff_burden=- Totals.overtime_hours=h",
        "net_contribution_usd=USD operating_expenses_usd=USD facilities_disruption_shifts=shifts",
        "Hospital-specific calibration, observed staffing trajectories and independent operational validation remain distinct from the model.")
profile("08", "Ambulance demand, service resources and response times", "simulate execute",
        "seed=- load=-", "reserve=- ambulance_capital_usd=USD loaded_annual_fte_usd=USD/year",
        "mean_response_min=min p90_response_min=min hospital_offload_mean_min=min",
        "Real incident-level response, deployment feasibility and validated site-specific costs require independent inputs.")
profile("09", "Public-health service staffing, ordinary workflow queues and operating cost only", "sim",
        "seed=- daily_backlog=-", "baseline_mean_annual_FTE_cost_usd=USD/year network_fixed_daily_usd=USD/day",
        "investigator_backlog_day_mean=- measured_operating_cost_usd_day=USD/day",
        "The service-resource inventory does not establish real operating costs or site-calibrated queue performance.")
profile("10", "Pharmacy inventory and staff/logistics capacity", "inventory_snapshot dispatch_graph eval_run",
        "Request.time=- Request.ward=- Request.priority=- stock=-", "courier_hours_allocated=h pharmacist_hours=h staff_cost_usd=USD",
        "availability_pct=% p95_ready_min=min recovery_hours_after_supply_restored=h",
        "Site demand, realized labor, courier conditions and observed recovery need independent validation.")
profile("11", "Care delivery scheduling and nursing workload", "source_trace random_panel simulate objective",
        "seed=- initial_reserve=-", "effective_rn_hours=h productive_hours_weekly_per_fte=h/week/FTE",
        "unused_rn_capacity_hours=h patient_burden_minutes_per_patient_week=min/patient/week",
        "A modeled care workload and its resource index do not supply independent patient-outcome validation.")
profile("12", "Clinical service logistics, staffing and transportation", "transport_time simulate save_rows",
        "seed=- days=day", "staff_hours=h transport_hours=h postoperative_nursing_hours=h",
        "total_cost_usd=USD excess_backlog_persistence_hours=h",
        "Actual transplant-network operating conditions, resource use and observed recovery require independent evidence.")
profile("13", "Electrical supply, power flow and energy adequacy", "build_grid directed_incidence operating_point dispatch ac_check evaluate eligible_ac",
        "Grid.nodes=- Grid.lines=- load=-", "capacity_GW=GW storage_GWh=GWh fuel_cost_USD_MWh=USD/MWh",
        "EENS_GWh=GWh AC_min_V_pu=pu", "Network mapping, dispatch constraints and matched operational/AC feasibility need case-specific verification.")
profile("14", "Compute infrastructure power, cooling, backlog and recovery", "capex fast_evaluate evaluate recovery_episodes aggregate score",
        "Scenario.demand=- Scenario.ambient=- backlog_node_h=node*h", "Architecture.flow_kg_s=kg/s Architecture.reservoir_m3=m3 UPS_kWh=kWh",
        "p95_recovery_minutes=min facility_kWh=kWh five_year_total_cost_USD=USD",
        "Equivalent useful workload, cooling environment and a calibrated hardware energy trace require independent measurement.")
profile("15", "Battery energy, electrical load and lifecycle cost", "simulate fault_recovery score lifecycle_financials sensitivity_checks",
        "demand_kw=kW reserve_frac=-", "nominal_kwh=kWh capex_usd=USD electricity_price_usd_kwh=USD/kWh",
        "delivered_kwh=kWh repair_hours=h lcos_usd_mwh=USD/MWh", "Cycle aging, lifecycle economics and duty-cycle matching require external measurements.")
profile("16", "Wafer flow, equipment budget and energy", "design scenarios simulate_fast simulate aggregate objective",
        "days=day backlog_wafers=wafers", "stage_budget=- per_tool_power_kw=kW", "cost_usd_per_good_wafer=USD/good_wafer energy_mwh_day=MWh/day",
        "Matched line recipes, machine availability and factory observations are needed for physical throughput and cost validation.")
profile("17", "Civil manufacturing throughput, labor, machine energy and lead time", "construct workload run_bench",
        "seed=- machine_availability=-", "labor_hours=h maintenance_staffed_hours=h installed_capex_usd=USD",
        "p90_lead_time_min=min cost_per_good_usd=USD/good total_kwh=kWh", "Factory-calibrated task times, hardware reliability and realized output costs remain external evidence.")
profile("18", "Habitat electrical power, thermal comfort, water and reserve accounting", "architecture_mass initial_state total_mass run validate_rules",
        "seed=- days=day", "potable_reserve=- electricity_kWh=kWh max_power_kW=kW",
        "comfort_outside_hours=h recovery_after_fault_hours=h", "Human-rated validation, physical hardware parity and measured mission-level reserves remain external.")
profile("19", "Civil fleet maintenance scheduling, repair and availability", "generate_designs random_inputs simulate",
        "seed=- reserve=-", "technician_hours_used=h courier_cost_usd=USD", "mean_repair_cycle_hours=h fleet_availability_pct=%",
        "Real shop queues, fleet mix and maintenance records are needed for operational validation.")
profile("20", "Civil urban traffic, lane capacity and travel time", "lane_km make_arch run_scenario objective flow_lanes",
        "seed=- demand=-", "budget_lane_km=lane*km total_lane_capacity=-",
        "average_completed_trip_min=min throughput_pct=% annualized_civic_cost_usd_per_day=USD/day",
        "Consistent network demand, mode mix, queue initialization and measured congestion are required for an independent comparison.")
profile("21", "Civil railway freight service, delivery costs and reserves", "generate_demands build_graph simulate",
        "seed=- backlog=- queue=-", "accessible_reserve=- labor_cost_usd=USD fuel_cost_usd=USD",
        "cost_per_delivered_train_usd=USD/train end_backlog=-", "Field capacity, train paths and measured demand must be matched to independent railway operations.")
profile("22", "Commercial maritime port handling, staff and equipment", "generate manifests simulate",
        "seed=- vessel_backlog=- yard_machine_hours=h", "crane_hours=h labor_hours=h reserve_state=-",
        "opex_usd_per_box=USD/box stable_recovery_hours=h throughput_million_teu_annual=million_TEU/year",
        "A real terminal's vessel schedule, yard capacity and realized operating expenditure remain independent evidence.")
profile("23", "Commercial supply-chain availability, backlog and energy", "build_config run",
        "seed=- backlog=- backlog_essential=-", "reserve_days=day energy_kwh=kWh",
        "availability=- estimated_backlog_days=day", "Physical logistics traces, freight contracts and independent fulfillment baselines require verification.")
profile("24", "Municipal hydraulics, power, overflow and treatment-plant costs", "capex hydraulic_graph fixed_point_boundary simulate summarize score",
        "Plant.lanes=- Plant.eq_hours=h inflow_m3_d=m3/day overflow_m3=m3", "Plant.blower_kw=kW Plant.membrane_area_m2=m2 accessible_hydraulic_reserve_m3=m3",
        "net_energy_kwh_m3=kWh/m3 throughput_m3_d=m3/day annualized_full_cost_usd_m3=USD/m3",
        "Actual field calibration and matched influent, actuator constraints and cost definitions are independent of source identity.")
profile("25", "Agricultural water storage, irrigation delivery, yield and finance", "weather annuity run physical_blueprint",
        "pond_inventory_m3=m3 well_remaining_m3=m3 water_request_m3=m3", "Architecture.pump_m3_d=m3/day Architecture.feeder_m3_d=m3/day Architecture.pipe_head_m=m",
        "source_withdrawal_m3=m3 water_delivered_m3=m3 yield_t_ha=t/ha",
        "A matched external crop model requires the same weather, soil, calendar, water budget and yield accounting.")
profile("26", "Civil emergency-service staffing, observation and response times", "simulate",
        "seed=- days=day", "available_reserve=- crew_hours_used=h", "mean_detection_min=min first_response_min=min operating_and_damage_cost_usd=USD",
        "Measured dispatch, staffing and incident outcomes are external to the service-resource accounting.")
profile("27", "Regional civil infrastructure availability, service continuity and repair resources", "configuration run",
        "seed=- backlog=-", "Design.budget_musd=million_USD hospital_capacity=- energy_mwh=MWh",
        "availability_pct=% service_outage_hours=h response_min=min", "Measured cross-service demand, interdependency and restoration times remain external calibration.")
profile("28", "Civil telecom capacity allocation, energy, wear and service delivery", "normalize_design generate max_minflow evaluate fold_boundary evolve_state",
        "wear=- alpha_per_h=1/h beta_per_h=1/h", "capex_usd=USD energy_kwh=kWh gen_fuel_liters=L",
        "delivered_gbps=Gbit/s delivery_pct=% latency_ms=ms", "Physical link/service calibration, topology parity and independent field performance require verification.")
profile("29", "Passive availability, ordinary demand, hardware capacity, queues, operating cost and energy only", "simulate",
        "load=- backlog=- queue=- hour=h", "capacity=- energy_kwh=kWh", "service_availability=- operating_cost_usd=USD",
        "This view covers ordinary service availability. Real hardware availability and service traces require independent evidence.")
profile("30", "Ordinary financial settlement workload, queuing, balances and reserves", "make_workload make_network simulate",
        "Tx.tick=- Tx.cents=cent terminal_backlog=- queue=-", "total_locked_usd=USD total_reserve_usd=USD",
        "latency_p95_min=min estimated_total_cost_usd=USD total_money_conserved=-", "Settlement timing, economic assumptions and ledger conservation still require matched external validation.")
