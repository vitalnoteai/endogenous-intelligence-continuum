# Constructed service systems and executed evidence

## What was built

This package implements a data-center inventory and dispatch revision for D14 and a conservation-constrained resource synthesis path for D02, D03 and D04. It contains executable source changes, fixed design protocols, raw held-out results, conservation checks, source hashes and a portable adapter bundle.

The work completed **7,200 held-out runs**: 5,760 data-center runs and 1,440 resource-service runs. It closes specific service-capacity failures in the supplied computational models. The models do not execute a commercial compute service, a municipal hydraulic network, an independent power-system implementation or an operating data center, so these results do not establish superiority over named market products.

## D14: sustained full service through modeled faults

The retained eight-rack design has fixed UPS charge/discharge power and insufficient simultaneous electrical, cooling and reserve capacity for the specified 64-node workload under the hot-weather and fault conditions used here.

`d14_engine.patch` changes the existing engine to support an explicit physical rack inventory and explicit UPS discharge and charging ratings. The model still uses eight nodes per rack and the original rack-power, cooling, hydraulic, fault, thermal-balance and electrical-balance equations. The unchanged eight-rack case was checked against the original Python implementation on normal, network-fault, and combined grid/chiller cases. Maximum trace disagreement was below the specified 1e-7 tolerance; the receipt is in `results/datacenter_original_parity.json`.

The constructed design adds the assets below. They are real changes to the simulated inventory and are included in the inputs, rather than improvements assigned to a score after execution.

| Resource | Retained design | Constructed design |
|---|---:|---:|
| Racks | 8 | 10 |
| Compute nodes | 64 | 80 |
| Modeled GPU count | 512 | 640 |
| Isolatable cooling zones | 4 | 10 |
| Cross-tie setting | 1 | 2 |
| Chiller heat-removal capacity | 500 kW | 950 kW |
| Firm grid capacity | 650 kW | 1,000 kW |
| Usable UPS energy | 520 kWh | 2,400 kWh |
| UPS discharge rating | 325 kW | 850 kW |
| UPS charging rating | 45 kW | 160 kW |
| Full commanded coolant flow | 14.4 kg/s | 18.0 kg/s |

The operating contract is **64 node-equivalents continuously for 72 hours**, with 15-minute state updates. The installed 80-node inventory includes reserve capacity. Eight environmental regimes cover normal operation, each of the six native fault types, and combined grid/chiller faults. Every fault regime includes two events lasting seven to nine intervals, with paired severities, temperatures and event locations across designs. Twenty-four independent seeds produce 192 runs at each load. The workload sweep extends from 32 to 84 node-equivalents.

A run passes only when every interval meets demand, the queue remains zero, return temperature stays within the model's 43 °C limit, thermal and electrical residuals are within tolerance, and the UPS returns to its initial charge. Finishing with a depleted store does not count as sustainable full service.

| 64-node result | Retained design | Constructed design |
|---|---:|---:|
| Runs passing every-interval service and reserve restoration | 0 / 192 | 192 / 192 |
| Worst total delivered fraction | 91.7569% | 100% |
| Largest immediate service deficit in a run | 379.8430 node-hours | 0 |
| Lowest terminal UPS fraction | 0% | 100% |

The added hardware also passes all 192 runs with the original strong water-fill dispatcher. This establishes that the capacity and resilience closure comes from the construction. It prevents attributing an inventory increase to a controller improvement.

On exactly the same constructed hardware, the coupled dispatcher uses **1.03134% less metered input energy** than strong water-fill at the 64-node contract. The 95% interval from a bootstrap over the 24 seed clusters is **1.03116% to 1.03152%**. Energy was lower in every one of the 192 paired seed/regime comparisons. The smallest paired reduction was 503.522 kWh over 72 hours. This is a narrow model result, with limited spread because the same sustained workload is used across cases.

Input energy is computed from facility load plus charging minus battery discharge. The original facility-load-plus-charging measurement is retained as a separate column. Terminal UPS restoration prevents initial stored energy from creating an artificial efficiency advantage.

### Limits exposed by the sweep

The constructed design passed every run through the tested 64-node load. At its installed 80-node inventory, it passed 54 of 192 runs; the worst delivered fraction was 99.5442%. Fault-tolerant service at 80 nodes is therefore **not established**. The architecture must be described as 80 installed nodes with a demonstrated 64-node firm service contract under these modeled faults. It cannot be described as serving its whole installed inventory without impairment under every fault.

The additional 16 nodes cost $5.6 million using the original source's $350,000-per-node placeholder. That figure is a source-model budgeting assumption, not a vendor quote. Added cooling, electrical, UPS and isolation assets require separate pricing. A total-cost or capital-efficiency advantage has not been established. The constructed system also does not establish lower energy per unit of delivered work than the impaired original design across every comparison.

## D02, D03 and D04: resource synthesis with native conservation

`construct_resource_services.py` adds a HiGHS mixed-integer optimization stage to the original models. It chooses source rate, reserve capacity, discharge rate and recharge rate for a sustained peak workload. The model retains native compensatory-burden growth, clearance, source derating and storage efficiency.

The sizing problem contains a full 24-hour cycle with six hours at the declared worst source factor. Periodic reserve and burden conditions prevent an apparently feasible design from exporting unpaid reserve consumption or progressive burden beyond the planning horizon. A binary variable forbids simultaneous charging and discharge. The optimization minimizes declared normalized resource costs; a 5% resource margin was specified before held-out evaluation.

The operational controller receives the current native state and current demand/source observation. It discharges only what is necessary to meet current service and recharges from service surplus. It never receives future held-out source factors, event times or seeds. Both retained and constructed inventories use this same controller during the service comparison.

The source shortfall is independently bounded by conservation. Even a controller with perfect knowledge, zero compensatory burden and permission to consume its entire initial reserve could serve no more than total source inflow plus initial reserve. At the sustained peak, that optimistic bound reaches only 54.8306% of requested D02 service, 58.6208% for D03 and 59.3463% for D04 in the most favorable of the 40 evaluated seeds. Thus, the original inventories cannot meet this new continuous-peak contract through controller changes alone. The raw tables retain the bound for every run. This comparison is intentionally stronger than relying only on the observed dispatcher failures.

| Model resource | D02 retained | D02 constructed | D04 retained | D04 constructed |
|---|---:|---:|---:|---:|
| Source rate | 10 | 30.636458 | 90 | 254.388426 |
| Reserve stock | 18 | 23.1 | 205 | 235.491892 |
| Mobilization rate | 4 | 5.505748 | 35 | 48.681689 |
| Recharge rate | 2.2 | 2.31 | 22 | 26.535494 |

D03 uses its own registered islanded-electrical-microgrid profile and preserves its 90% charging efficiency, 0.89 burden retention, 0.18 burden per unit mobilized and 1.1 capacity-loss coefficient. Its constructed inventory is:

| D03 resource | Retained | Constructed |
|---|---:|---:|
| Source rate | 20 | 61.123335 |
| Reserve stock | 28 | 44.763158 |
| Mobilization rate | 7 | 10.240870 |
| Recharge rate | 4.5 | 4.725 |

D02 uses the native model's abstract requests/hour and request inventory. D03 uses MWh per one-hour model step, corresponding to MW for source and dispatch rates and MWh for reserve stock. D04 uses the native model's m³/hour and m³ inventory. The original profiles explicitly describe themselves as hypothetical. The D02 rate is not a validated token-throughput measurement, D03 does not replace an independently calibrated electrical network, and D04 does not contain a calibrated pipe-network hydraulic model.

Forty fresh seeds per load drive 72 hours of continuous service, with varying outage start, duration and source intensity. There are six load levels, two inventories and three domains, for 1,440 runs. D03 was added as a separately identified native profile after the initial D02/D04 execution; its design and evaluation were generated from its own source coefficients, without changing the other two profiles.

| Sustained workload | Retained passes | Constructed passes | Constructed worst delivery |
|---|---:|---:|---:|
| D02 native peak: 15.75 requests/hour | 0 / 40 | 40 / 40 | 100% |
| D02 peak +10%: 17.325 requests/hour | 0 / 40 | 40 / 40 | 100% |
| D03 native peak: 29.075 MW | 0 / 40 | 40 / 40 | 100% |
| D03 peak +10%: 31.9825 MW | 0 / 40 | 40 / 40 | 100% |
| D04 native peak: 131.55 m³/hour | 0 / 40 | 40 / 40 | 100% |
| D04 peak +10%: 144.705 m³/hour | 0 / 40 | 40 / 40 | 100% |

Each constructed run in those six rows served every interval, accumulated no queue and restored reserve above its initial 95% level. The largest native flow-conservation residual across all 1,440 runs was 5.68434e-14. The full sweep records failures at higher loads rather than suppressing them. In D03, no run passed the full-service-and-restoration criterion at +25% load; its worst delivered fraction there was 98.6132%.

The resource increase is substantial. D02 adds 43.2591 normalized resource points, D03 adds 44.5440, and D04 adds 38.3199. These are the disclosed optimization weights applied to source, storage and rate additions. They are not dollars, vendor costs or a claim of better economics. The work establishes that explicitly constructed capacity resolves these modeled service gaps. It does not establish that a threefold source increase is the best physical infrastructure design.

## Reproduce and inspect

The portable bundle contains newly authored adapters, a source patch, this report, source hashes, protocols, compact summaries and raw-run tables. It excludes complete underlying source files. Supply the matching original files separately using:

```bash
python prepare_sources.py \
  --datacenter-source /path/to/original/D14/fastcore.py \
  --service-source /path/to/original/systems_experiment.py
python construct_datacenter.py
python construct_resource_services.py
```

Dependencies are Python, NumPy, SciPy, Numba and the standard `patch` utility. The original sources are hash checked before adaptation. The package layout must retain `competitive_validation/phase3/service_systems` because the adapters use the same relative domain-source layout as the workspace.

Primary evidence files:

- `results/datacenter_protocol.json` and its SHA-256 receipt contain the fixed D14 configuration, seeds, workload and pass rule.
- `results/datacenter_raw_runs.csv` contains all 5,760 D14 measurements, including energy inputs and conservation residuals.
- `results/datacenter_capacity_sweep.csv` reports every load's successes and failures.
- `results/datacenter_same_hardware_paired.csv` isolates dispatch differences at the 64-node contract.
- `results/resource_service_protocol.json` contains all three resource optimizations, including hourly design decisions and the exact cost weights.
- `results/resource_service_raw_runs.csv` contains all 1,440 native service runs.
- `results/resource_service_capacity_sweep.csv` reports every tested service load.
- `results/construction_summary.json` records headline measurements and explicitly records that no named market system was executed.

All original source files and complete representative interval traces remain available in the private working package. The portable artifact inventory identifies what was included for review and what was retained privately.
