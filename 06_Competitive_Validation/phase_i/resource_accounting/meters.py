"""Terminal resource meters on the registered native entry points.

Each token names an original scope/path and its unit for this operating case.
The source snapshot is read without modifying the native value.
"""

METERS = {}


def register(domains, function, fields):
    for domain in domains.split():
        METERS[domain] = (function, dict(item.rsplit("=", 1) for item in fields.split()))


register("D01", "Agent.ask", "trace.state_projection.action_budget_initial=actions trace.state_projection.remaining_action_budget=actions len:trace.actions=actions")
register("D02", "simulate", "p.reserve_cap=requests p.capacity=requests/step p.mobilize_cap=requests/step p.charge_eff=fraction len:demands=steps")
register("D03", "simulate", "p.reserve_cap=MWh p.capacity=MWh/step p.mobilize_cap=MWh/step p.charge_eff=fraction len:demands=steps")
register("D04", "simulate", "p.reserve_cap=m3 p.capacity=m3/step p.mobilize_cap=m3/step p.charge_eff=fraction len:demands=steps")
register("D05", "simulate", "design.storage_plus=native_water_units design.cost=native_budget_units global.K0=native_water_units sum:flows=native_water_units len:flows=years")
register("D06", "recommend", "out.ingredient_inputs_kg_m3.cement_kg_m3=kg/m3 out.ingredient_inputs_kg_m3.water_kg_m3=kg/m3 out.ingredient_inputs_kg_m3.slag_kg_m3=kg/m3 out.ingredient_inputs_kg_m3.flyash_kg_m3=kg/m3 out.ingredient_inputs_kg_m3.superplasticizer_kg_m3=kg/m3 out.ingredient_inputs_kg_m3.coarse_kg_m3=kg/m3 out.ingredient_inputs_kg_m3.fine_kg_m3=kg/m3")
register("D07", "simulate", "out.recognized_revenue_usd=USD out.billed_revenue_usd=USD out.operating_expenses_usd=USD out.irrecoverable_denial_usd=USD out.other_collection_loss_usd=USD out.unrealized_supported_documentation_usd=USD out.overtime_hours=h")
register("D08", "simulate", "annual=USD/year payroll=USD/year capital=USD/year maint=USD/year motor=USD/year cost.base_dispatch_usd=USD/year cost.integrated_control_plane_usd=USD/year spent_km=km hours=h")
register("D09", "sim", "personnel=USD/day d.it_daily_cost=USD/day tests_processed=tests T=days out.human_approvals=reviews cost=USD/day")
register("D10", "eval_run", "labor=USD ordered_cost=USD carrying=USD expired_cost=USD cost_courier_variable=USD regional_facility=USD bridge_annual=USD courier_minutes=min period_operating=USD")
register("D11", "simulate", "annual_labor=USD/year annual_fixed=USD/year annual_acute=USD/year annual_patient=USD/year annual_total=USD/year perf.patient_minutes=min RESOURCE.patient_minute_cost=USD/min")
register("D12", "simulate", "stats.prep_staff_h=h stats.coord_staff_h=h stats.proc_occupied_h=h stats.OR_occupied_h=h stats.perfuse_machine_h=h cost_mult=multiplier")
register("D13", "dispatch", "out.demand_GW=GW out.served_GW=GW out.unserved_GW=GW out.generation_GW=GW out.AC_resistive_loss_GW=GW out.HVDC_converter_loss_GW=GW out.total_loss_GW=GW")
register("D14", "evaluate", "out.facility_kWh=kWh out.it_kWh=kWh out.cooling_aux_kWh=kWh out.completed_node_h=node*h out.work_requested_node_h=node*h")
register("D15", "simulate", "energy_in=kWh ac_charge=kWh ac_discharge=kWh aux=kWh cool_kwh=kWh electronics_kwh=kWh duration_h=h dt_h=h")
register("D16", "simulate_fast", "capex=USD days=days score_start=days out.energy_mwh_day=MWh/day out.good_wpd=wafers/day out.operational_cost_musd_day=million_USD/day")
register("D17", "Plant.run", "capex=USD material_cost=USD total_kwh=kWh global.LABOR_USD_PER_SHIFT=USD/shift global.ELECTRIC_USD_PER_KWH=USD/kWh global.DAY_COST_CAPEX_FRACTION=1/shift day_cost=USD/shift")
register("D18", "run", "s.power_kwh=kWh n=h initial_total=kg s.vented=kg out.water_recovered_kg=kg out.waste_brine_kg=kg")
register("D19", "simulate", "fixed_labor=USD parts_cost=USD transport_cost=USD count.mobile_relocations=relocations count.flight_missed=flights operating=USD")
register("D20", "run_scenario", "annualized_civil=USD/day operations=USD/day infrastructure=USD/day passenger_minutes=passenger*min/h pending=vehicles/h CO2=kg/h cost_hour=USD/h")
register("D21", "simulate", "capital=USD amortized=USD cost_fuel=USD cost_labor=USD cost_maintenance=USD cost_backlog=USD operating=USD")
register("D22", "simulate", "elec_kwh=kWh terminal_labor_h=h discharged=boxes global.LABOR_RATE=USD/h global.KWH_RATE=USD/kWh opex=USD road_annual=USD/year shared_annual_capital=USD/year annual_all_in=USD")
register("D23", "run", "out.energy_kwh=kWh/day out.cash_cost=native_currency/day out.generalized_cost=native_currency/day out.served=native_items/day len:daily=days")
register("D24", "summarize", "v=m3 inp=m3 sum:df.energy_kwh=kWh sum:df.net_energy_kwh=kWh sum:df.chp_kwh=kWh sum:df.operating_cost_usd=USD")
register("D25", "run", "annualized=USD fixed=USD water_fee=USD fert_cost=USD energy_cost=USD labor_cost=USD soil_cost=USD other=USD price=USD/t total_cost=USD")
register("D26", "simulate", "equipment_fuel_gal=gal equipment_energy_gj=GJ crew_cost=USD road_cost=USD ecosystem_damage=USD recovery_cost=USD total_cost=USD")
register("D27", "run", "global.STEPS=steps global.DT_H=h/step energy=MWh cost=USD out.crew_use_person_h=person*h")
register("D28", "evaluate", "energy_kwh=kWh global.ELECTRICITY_RATE=USD/kWh fuel_used=L cash=USD econ=USD service_loss=Gbit/s")
register("D29", "simulate", "energy=kWh labor_hours=h hours=h capex=USD operating=USD life_cost=USD false_alert=alerts")
register("D30", "simulate", "cfg.central_cost=USD operating_fees=cents global.CENT=cents/USD out.total_money_conserved=boolean out.duplicate_finality=boolean out.negative_balances=boolean")
