"""Phase I bindings for the original D19–D27 simulators."""

from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from bindings import shared_digest


def d19(m, seed, probe):
    design = m.generate_designs()[-1]
    result = m.simulate(design, "normal", seed, overhaul_shifts=4 if probe else 3)
    return result, None


def d20(m, seed, probe):
    arch = m.build_seed("perfusion", seed)
    rate = 0.9 * m.LANE_CAP if probe else m.LANE_CAP
    with patch.object(m, "LANE_CAP", rate):
        result = m.run_scenario(arch, "routine", seed, detail=True)
    return result, None


def d21(m, seed, probe):
    design = m.generate_design(*m.design_candidates()[-1])
    result = m.simulate(design, seed, "normal", days=8, flush=4, save_trace=True,
                        demand_scale=1.1 if probe else 1.0)
    return result, None


def d22(m, seed, probe):
    design = m.generate(*m.CONFIGS[-1])
    manifest = m.manifests(seed)[0]
    common = shared_digest(manifest)
    tariff = m.KWH_RATE * 1.25 if probe else m.KWH_RATE
    with patch.object(m, "KWH_RATE", tariff):
        result, _ = m.simulate(design, manifest, disturbance=False, detail=True)
    return result, common


def d23(m, seed, probe):
    design = m.build_config("repair", seed)
    result, _ = m.run(design, "routine", seed, days=18, warmup=5, record=True,
                      overload=1.2 if probe else 1.0)
    return result, None


def d24(m, seed, probe):
    plant = m.generated_candidates(seed, n=3)[-1]
    if probe:
        plant = replace(plant, blower_kw=0.8 * plant.blower_kw)
    series = m.simulate(plant, "nominal", seed, days=2)
    return m.summarize(series, plant), None


def d25(m, seed, probe):
    weather = m.weather(seed, "normal")
    common = shared_digest(weather)
    allocation = (0.75 if probe else 1.0) * m.SEASON_WELL_CAP_M3
    return m.run(m.ARCH[-1], weather, log=True, initial_well=allocation), common


def d26(m, seed, probe):
    design = m.design_catalog()[-1]
    result = m.simulate(design, "normal", seed, days=1, traces=False)
    fields = ("burned_ha", "remaining_ha", "asset_exposure_sites", "restoration_months_80pct",
              "crew_hours_used", "equipment_energy_gj", "operating_and_damage_cost_usd")
    return {key: result[key] for key in fields}, None


def d27(m, seed, probe):
    import search

    if Path(search.__file__).resolve() != Path(m.__file__).resolve().with_name("search.py"):
        raise ValueError("D27 search helper must come from the verified native package")
    design = search.make_all()[-1]
    result, _ = m.run(design, "quiet", seed, return_time=True, reserve_scale=0.75 if probe else 1.0)
    return result, None
