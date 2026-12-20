"""Offline experimental controls. This module never chooses or grades a learned rule."""
import dataclasses
import json
import math
import random
import re
from numbers import Real
from unittest.mock import patch


# Reference interventions from Phase I, with bounded dose control where supported.
# Names and objective directions stay in the controller, outside the learner.
FACTORS = {
    "D01": "Offline arithmetic request operand",
    "D02": "Service reserve mobilization limit",
    "D03": "Grid reserve mobilization limit",
    "D04": "Water reserve mobilization limit",
    "D05": "Evaporation multiplier",
    "D06": "Historical strength threshold in MPa",
    "D07": "Documentation support enabled",
    "D08": "Hospital status input enabled",
    "D09": "Administrative reporting interruption",
    "D10": "Capacity sharing",
    "D11": "Synthetic follow-up effect multiplier",
    "D12": "Logistics cost multiplier",
    "D13": "Routine demand multiplier",
    "D14": "Wet bulb offset in degrees C",
    "D15": "Reserve fraction",
    "D16": "Installed EUV tools removed",
    "D17": "Mobile carriers removed",
    "D18": "Initial water in kg",
    "D19": "Overhaul shifts",
    "D20": "Lane capacity multiplier",
    "D21": "Offered train load multiplier",
    "D22": "Electricity tariff multiplier",
    "D23": "Late demand multiplier after warm-up",
    "D24": "Blower rating multiplier",
    "D25": "Seasonal allocation multiplier",
    "D26": "Synthetic ambient wind multiplier",
    "D27": "Reserve multiplier",
    "D28": "Local cache disabled",
    "D29": "Ordinary service demand multiplier",
    "D30": "Reserve transfer delay in intervals",
}

SWITCHES = {"D07", "D08", "D09", "D10", "D11", "D12", "D16", "D17", "D19", "D28", "D29", "D30"}


def observe(d, m, seed, dose):
    """Run a single arm in the staged kernel. Return scalar observations and input provenance."""
    import bindings
    shared = bindings.shared_digest
    rng = random.Random(seed)
    stamp = None
    if d == "D01":
        from bcso_agent.memory import Memory
        a, b = rng.randrange(11, 1000), rng.randrange(11, 1000) + round(2 * dose)
        agent = m.Agent(memory=Memory(f"case-{seed}-{dose}.sqlite"), llm=None)
        reply = agent.ask(f"calculate {a}*{b}")["answer"]
        tokens = re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w.])", str(reply))
        # The arithmetic oracle is only an instrument for the archived agent.
        values = dict(answer_contains_expected_value=a * b in map(float, tokens))
        setting = [a, b]
    elif d in ("D02", "D03", "D04"):
        profile = m.PROFILES[int(d[1:]) - 2]
        demand = m.sample_demands(profile, seed)
        stamp = shared(demand)
        setting = profile.mobilize_cap * (1 - 0.5 * dose)
        adjusted = dataclasses.replace(profile, mobilize_cap=setting)
        values = m.simulate(adjusted, demand, "ontology_mpc", record=True)
    elif d == "D05":
        _, series = m.inflows()
        offset = rng.randrange(len(series) - 7)
        flows, quality = series[offset:offset + 8], m.quality_series(8, seed)
        stamp = shared([flows, quality])
        setting = 1 - 0.2 * dose
        values, _ = m.simulate(flows, m.Design(evap_factor=setting), quality=quality, rows=True)
    elif d == "D06":
        setting = rng.uniform(28, 40) + 5 * dose
        values = m.recommend(setting)
    elif d == "D08":
        # Use the native 48-hour default. Six-hour windows can have empty
        # counties for fresh seeds and leave county means undefined.
        design = m.Config(**json.loads((m.RESULTS / "FINAL_SELECTED_TOPOLOGY.json").read_bytes()))
        setting = not bool(dose)
        stamp = shared(m.e.sample_calls(seed, 48, "normal"))
        values = m.simulate(dataclasses.replace(design, hospital_state=int(setting)), seed, mode="normal", hours=48)
    elif d in {"D07", "D09", "D10", "D11", "D12", "D19", "D29"}:
        settings = {"D07": (False, True), "D09": (False, True),
                    "D10": (False, True), "D11": (1, .75), "D12": (1, 1.1),
                    "D19": (3, 4), "D29": (1, 1.1)}
        setting = settings[d][int(bool(dose))]
        # Includes a passive, ordinary-demand-only D29 workload and its zero-incident checks.
        values, stamp, _ = bindings.evaluate(d, m, seed, bool(dose))
    elif d == "D13":
        setting = 1 + 0.05 * dose
        grid = m.build_grid(m.node_data(), "homeostatic", seed=seed)
        values = m.dispatch(grid, dict(type="routine", load_multiplier=setting), time_h=0, seed=seed)
    elif d == "D14":
        setting = 2.0 * dose
        case = m.scenario(seed, steps=24, faults=False)
        stamp = shared(case)
        shifted = dataclasses.replace(case, wet=case.wet + setting)
        values = m.evaluate(m.Architecture("native_default_reference"), shifted, collect=True)
    elif d == "D15":
        setting = .1 * dose
        values = m.simulate(dataclasses.replace(m.BASE, reserve_frac=setting),
                            scenario="normal", seed=seed, duration_h=24, dt_h=.25)
    elif d == "D16":
        setting = int(bool(dose))
        original = m.TOOLS["EUV"]
        with patch.dict(m.TOOLS, EUV=(original[0] - setting, *original[1:])):
            design = m.design("fixed_genes", {k: .5 for k in m.SOURCE_OPERATORS})
            values = m.simulate(design, seed, days=120, score_start=45, normal_only=True)
    elif d == "D17":
        setting = int(bool(dose))
        design = m.designs()[0]
        with patch.object(m, "AMR_COUNT", m.AMR_COUNT - setting):
            values = m.Plant(design, seed, "normal").run()
    elif d == "D18":
        setting = 350 - 35 * dose
        values = m.run(m.ARCHITECTURES[-1], "NOMINAL", days=2, seed=seed,
                       save_trace=True, initial_water_kg=setting)
    elif d == "D20":
        setting = 1 - 0.1 * dose
        arch = m.build_seed("perfusion", seed)
        with patch.object(m, "LANE_CAP", m.LANE_CAP * setting):
            values = m.run_scenario(arch, "routine", seed, detail=True)
    elif d == "D21":
        setting = 1 + .1 * dose
        design = m.generate_design(*m.design_candidates()[-1])
        values = m.simulate(design, seed, "normal", days=8, flush=4, save_trace=True, demand_scale=setting)
    elif d == "D22":
        setting = 1 + .25 * dose
        design, manifest = m.generate(*m.CONFIGS[-1]), m.manifests(seed)[0]
        stamp = shared(manifest)
        with patch.object(m, "KWH_RATE", m.KWH_RATE * setting):
            values, _ = m.simulate(design, manifest, disturbance=False, detail=True)
    elif d == "D23":
        setting = 1 + .2 * dose
        # The old 18-day case ended before the model enabled the overload parameter.
        values, _ = m.run(m.build_config("repair", seed), "routine", seed, days=64, warmup=5,
                          record=True, overload=setting)
    elif d == "D24":
        setting = 1 - .2 * dose
        plant = m.generated_candidates(seed, n=3)[-1]
        adjusted = dataclasses.replace(plant, blower_kw=setting * plant.blower_kw)
        values = m.summarize(m.simulate(adjusted, "nominal", seed, days=2), adjusted)
    elif d == "D25":
        setting = 1 - .25 * dose
        weather = m.weather(seed, "normal")
        stamp = shared(weather)
        values = m.run(m.ARCH[-1], weather, log=True, initial_well=m.SEASON_WELL_CAP_M3 * setting)
    elif d == "D26":
        setting = 1 - .15 * dose
        values = m.simulate(m.design_catalog()[-1], "normal", seed, days=1, traces=False, wind_scale=setting)
    elif d == "D27":
        import search
        setting = 1 - .25 * dose
        values = m.run(search.make_all()[-1], "quiet", seed, return_time=True, reserve_scale=setting)
    elif d == "D28":
        import final_redesign
        setting = bool(dose)
        design = final_redesign.build_candidate("bcso", 41)
        values = m.evaluate(design, "normal", seed, t=0, force_nolocal=setting)
    elif d == "D30":
        setting = int(bool(dose))
        name = "G3_recovery_mesh"
        with patch.dict(m.DESIGNS[name], reserve_delay=setting):
            values = m.simulate(name, "normal", seed, retain_events=True)
        if (not values["total_money_conserved"] or values["duplicate_finality"] or values["negative_balances"]
                or len(values["balance_audit"]) != 64):
            raise ValueError("Settlement invariant failed.")
        values["legitimate_finalized"] = values["settled"] - values["fraud_settled"]
    else:
        raise ValueError("Unregistered instrument.")
    if isinstance(values, tuple):
        values = values[0]
    scalars = {}
    for name, value in values.items():
        if hasattr(value, "item") and getattr(value, "ndim", 1) == 0:
            value = value.item()
        if isinstance(value, Real) and math.isfinite(value):
            scalars[name] = value
    return dict(setting=setting, workload_hash=stamp, values=scalars)
