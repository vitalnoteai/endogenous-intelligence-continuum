"""Dimensional checks for terminal snapshots. An equation applies only to the stated fixture."""
import math


def check(label, unit, observed, reconstructed, absolute_tolerance=1e-8):
    if not all(math.isfinite(x) for x in (observed, reconstructed)):
        raise ValueError(label + ": nonfinite ledger")
    # Inputs printed to a fixed native precision have explicit reporting allowances.
    # Full-precision sums allow a small relative roundoff component.
    residual = observed - reconstructed
    bound = absolute_tolerance + 1e-12 * max(abs(observed), abs(reconstructed))
    return dict(quantity=label, unit=unit, reported=observed, reconstructed=reconstructed,
                residual=residual, allowed_absolute_residual=bound, consistent=abs(residual) <= bound)


def equations(domain, m, r):
    def total(*keys):
        return math.fsum(r[k] for k in keys)

    if domain == "D01":
        yield check("remaining action budget", "actions", r["trace.state_projection.remaining_action_budget"],
                    max(0, r["trace.state_projection.action_budget_initial"] - r["len:trace.actions"]), 0)
    elif domain in ("D02", "D03", "D04"):
        unit = {"D02": "requests", "D03": "MWh", "D04": "m3"}[domain]
        yield check("terminal reserve", unit, m["final_reserve"], r["p.reserve_cap"] + m["recharged"] - m["mobilized"])
    elif domain == "D05":
        yield check("fresh-water stock and flow", "100 million m3",
                    .75 * (r["global.K0"] + r["design.storage_plus"]) + r["sum:flows"],
                    sum(m[k] for k in ("ending_storage", "gross_fresh_draw", "evaporation", "spill")))
        yield check("unmet critical water", "100 million m3", m["critical_deficit"], m["human_deficit"] + m["eco_deficit"])
    elif domain == "D06":
        names = ("cement", "slag", "flyash", "water", "superplasticizer", "coarse", "fine")
        kg = [r["out.ingredient_inputs_kg_m3." + k + "_kg_m3"] for k in names]
        for field, unit, coefficients in (
                ("estimated_cost_proxy_usd_m3", "proxy USD/m3", (.14, .095, .055, .002, 2.50, .018, .016)),
                ("estimated_gwp_proxy_kgco2e_m3", "proxy kg CO2e/m3", (.920, .075, .020, .0003, 1.50, .004, .005))):
            yield check(field, unit, m[field], math.sumprod(kg, coefficients), .005)
    elif domain == "D07":
        yield check("net contribution", "USD", m["net_contribution_usd"], r["out.recognized_revenue_usd"] - r["out.operating_expenses_usd"], .015)
        yield check("supported revenue shortfall", "USD", m["revenue_leakage_usd"], m["true_supported_contract_value_usd"] - r["out.recognized_revenue_usd"], .015)
    elif domain == "D08":
        yield check("selected architecture annualized transport cost", "USD/year", r["annual"],
                    total("payroll", "capital", "maint", "motor", "cost.base_dispatch_usd", "cost.integrated_control_plane_usd"))
        yield check("five years at the modeled annual cost", "million USD", m["five_year_cost_musd"], 5 * r["annual"] / 1e6)
    elif domain == "D09":
        yield check("administrative daily cost", "USD/day", m["measured_operating_cost_usd_day"],
                    total("personnel", "d.it_daily_cost") + (78 * r["tests_processed"] + 520 * r["out.human_approvals"]) / r["T"])
    elif domain == "D10":
        yield check("period operating cost", "USD", m["period_operating_cost_usd"],
                    total("labor", "ordered_cost", "carrying", "expired_cost", "cost_courier_variable", "regional_facility", "bridge_annual"), .005)
    elif domain == "D11":
        yield check("annual total", "USD/year", r["annual_total"], total("annual_fixed", "annual_acute", "annual_patient"))
        yield check("patient time valuation", "USD/year", r["annual_patient"], r["perf.patient_minutes"] * r["RESOURCE.patient_minute_cost"] * 52 / m["weeks"])
        yield check("per-patient annual cost", "USD/patient/year", m["annual_cost_per_patient"], r["annual_total"] / m["n"])
    elif domain == "D12":
        yield check("labor and occupied-room accounting", "native occupied h", m["staff_hours"],
                    total("stats.prep_staff_h", "stats.coord_staff_h", "stats.proc_occupied_h", "stats.OR_occupied_h"), .0005)
        yield check("cost per completed transplant", "USD/transplant", m["cost_per_transplanted_usd"], m["total_cost_usd"] / max(1, m["transplanted"]))
    elif domain == "D13":
        yield check("loss components", "GW", m["total_loss_GW"], total("out.AC_resistive_loss_GW", "out.HVDC_converter_loss_GW"))
        yield check("demand disposition", "GW", m["demand_GW"], total("out.served_GW", "out.unserved_GW"))
    elif domain == "D14":
        yield check("power usage effectiveness", "ratio", m["pue"], r["out.facility_kWh"] / r["out.it_kWh"])
        yield check("energy per completed service", "kWh/node*h", m["energy_per_completed_node_h"], r["out.facility_kWh"] / r["out.completed_node_h"])
    elif domain == "D15":
        yield check("purchased energy including auxiliaries", "kWh", r["energy_in"], total("ac_charge", "cool_kwh", "electronics_kwh"))
        yield check("reported round-trip ratio", "ratio", m["roundtrip_efficiency"], r["ac_discharge"] / r["energy_in"])
    elif domain == "D16":
        yield check("energy per good wafer", "kWh/wafer", m["kwh_per_good_wafer"], r["out.energy_mwh_day"] * 1000 / r["out.good_wpd"])
        yield check("cost per good wafer", "USD/wafer", m["cost_usd_per_good_wafer"], r["out.operational_cost_musd_day"] * 1e6 / r["out.good_wpd"])
    elif domain == "D17":
        yield check("shift cost", "USD/shift", r["day_cost"], total("material_cost", "global.LABOR_USD_PER_SHIFT") +
                    r["global.ELECTRIC_USD_PER_KWH"] * r["total_kwh"] + r["capex"] * r["global.DAY_COST_CAPEX_FRACTION"])
    elif domain == "D18":
        yield check("mean electrical power", "kW", m["average_kW"], r["s.power_kwh"] / r["n"], .0005)
        yield check("terminal global mass residual", "kg", m["final_global_mass_balance_error_kg"], 0, 1e-8)
    elif domain == "D19":
        yield check("operating and delay cost", "USD", m["total_operating_and_delay_cost_usd"],
                    total("fixed_labor", "parts_cost", "transport_cost") + 380 * r["count.mobile_relocations"] + 6800 * r["count.flight_missed"], .005)
    elif domain == "D20":
        yield check("infrastructure and user cost", "USD/h", m["operating_and_user_cost_usd_per_h"], r["infrastructure"] / 16 +
                    r["passenger_minutes"] * 20 / 60 + r["pending"] * 75 * 20 / 60 + r["CO2"] * .15)
    elif domain == "D21":
        yield check("period rail expenses", "USD", m["total_cost_usd"], total("amortized", "cost_fuel", "cost_labor", "cost_maintenance", "cost_backlog"))
        yield check("offered train disposition", "trains", m["created"], m["delivered"] + m["end_backlog"] + m["pending_in_transit"], 0)
    elif domain == "D22":
        yield check("terminal operating cost", "USD", r["opex"], r["terminal_labor_h"] * r["global.LABOR_RATE"] +
                    r["elec_kwh"] * r["global.KWH_RATE"] + 4.25 * r["discharged"])
        yield check("reported all-in basis", "native USD", r["annual_all_in"], total("opex", "road_annual", "shared_annual_capital"))
    elif domain == "D23":
        yield check("mean cash per served item", "native currency/item", m["cash_per_served"], r["out.cash_cost"] / max(1, r["out.served"]))
        yield check("mean energy per served item", "kWh/item", m["energy_per_served"], r["out.energy_kwh"] / max(1, r["out.served"]))
    elif domain == "D24":
        yield check("net energy", "kWh", r["sum:df.net_energy_kwh"], r["sum:df.energy_kwh"] - r["sum:df.chp_kwh"])
        yield check("effluent volume share", "%", m["treated_pct"], 100 * r["v"] / r["inp"])
    elif domain == "D25":
        yield check("annual field cost", "USD", r["total_cost"], total("annualized", "fixed", "water_fee", "fert_cost", "energy_cost", "labor_cost", "soil_cost", "other"))
        yield check("water closure", "m3", m["initial_soil_m3"] + m["rainfall_total_m3"] + m["water_m3"],
                    sum(m[k] for k in ("final_soil_m3", "pond_remaining_m3", "transpiration_m3", "evaporated_m3",
                                        "drainage_m3", "runoff_m3", "irrigation_loss_m3")) - m["runoff_captured_m3"])
    elif domain == "D26":
        yield check("equipment energy from metered model fuel", "GJ", r["equipment_energy_gj"], r["equipment_fuel_gal"] * .1357)
    elif domain == "D27":
        hours = r["global.STEPS"] * r["global.DT_H"]
        yield check("service outage over observation window", "service h", m["service_outage_hours"], (1 - m["availability_pct"]/100) * hours)
        yield check("allocated crew time", "person*h", m["crew_use_person_h"], 112 * hours)
    elif domain == "D28":
        yield check("snapshot expense", "USD", r["cash"], r["energy_kwh"] * r["global.ELECTRICITY_RATE"] +
                    4 * (1250 + 300) + min(12, max(0, r["fuel_used"])) * 1.3)
        yield check("cash plus unmet service charge", "USD", r["econ"], r["cash"] + r["service_loss"] * 3600 * 4 * .0025)
    elif domain == "D29":
        yield check("three-year priced projection", "USD", r["life_cost"], r["capex"] + r["operating"] * 3 * 365 * 24 / r["hours"])
    elif domain == "D30":
        yield check("total modeled cost", "USD", m["estimated_total_cost_usd"],
                    r["cfg.central_cost"] + r["operating_fees"] / r["global.CENT"] + m["fraud_loss_usd"])
    else:
        raise ValueError("Unknown domain")
