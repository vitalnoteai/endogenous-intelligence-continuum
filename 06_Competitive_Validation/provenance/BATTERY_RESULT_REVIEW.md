# Battery results: arithmetic and model-boundary cross-review

Reviewed on 10 December 2026. This review was performed by a collaborator who did not implement the battery revision. It independently checks saved arithmetic, file identity, experiment counts and interpretation. It does not constitute independent laboratory replication, component qualification or a rerun of the battery simulations.

## Verification outcome

The twelve corresponding public source/result files match the completed execution archive byte for byte. The protocol hash and all five sealed source-file hashes match. All 1,440 public matched rows agree with the execution records; their energy-accounted efficiency equations, delivered-plus-unserved energy, aggregate means and paired bootstrap intervals reproduce. The public data, original results and reproduction input manifest were left unchanged.

The matched experiment contains **480 design comparisons with three arms each**, using **16 seed IDs** across three efficiency assumptions, five disturbances and two duties. Each reported paired interval resamples the 16 seeds within its stated condition, using 10,000 draws and seed 18274. These are modeled variations, not 1,440 independent hardware trials. The 1,440 peak-search probes use the **first eight of the same 16 seeds** and produce 144 design/condition/seed brackets. Adding 144 resistance-sensitivity runs gives 3,024 new-model executions. Six original-source reproductions are separate.

## Reproduced findings and preserved failures

| Measurement | Recomputed result |
|---|---:|
| Normal, original conversion assumptions: retained RTE | 88.2454635% |
| Same condition: revised RTE | 91.5615420% |
| Paired improvement | 3.3160785 percentage points |
| Seed-bootstrap 95% interval | 3.3144956–3.3177067 points |
| Revised CEC-proxy RTE | 94.0322882% |
| Revised CEC-proxy normal-duty shortfall | 2.6487850 kWh of 800 kWh requested |
| Revised CEC-proxy RTE at upper resistance bound | 93.1378862% |
| Same sensitivity case: shortfall | 5.3772351 kWh |
| Maximum recorded matched-case step energy residual | 2.49805 × 10⁻⁹ kWh |

All matched 250 kW four-hour cases fail complete service. The published normal, single-fault, multiple-fault and heat/fault service outcomes agree with the saved summaries. Electrical and thermal proxy guard passes do not imply service completion. The revised CEC-proxy efficiency is also below the four-rack reference's 94.1003830% in that same model condition. Neither the favorable efficiency comparison with the retained design nor the conditional result above Tesla's public number establishes commercial superiority.

All 18 peak-summary rows reproduce from their eight saved seed brackets. Every lower bracket has an accepted feasible case and every upper bracket has a recorded infeasible probe. The bracket width is 0.146484375 kW. Under the original conversion assumptions, normal revised capacity averages 219.4580 kW versus 216.0706 kW retained. Under one fault, revised capacity falls to 210.4858 kW versus 212.6465 kW retained. Under the CEC proxy, revised normal capacity is 194.6289 kW versus 219.2017 kW retained.

**Interpretation clarification:** the revised normal legacy result exceeds the four-rack reference's 219.3665 kW by only 0.0916 kW, less than the bisection bracket. Those two capacity estimates do not establish a resolved ordering. The peak seeds are a subset of the main study, not an additional independent cohort. No numerical correction was required.

## Energy limit and proposed sizing

The common inventory gives 1,146.88 kWh nominal energy and **917.504 kWh** within its 10–90% SOC window. Integrating the source OCV relation, 3.11 + 0.2 × SOC volts, gives **920.3712 kWh** at nominal cell capacity. Even applying the model's maximum +0.8% capacity allowance gives only 927.7342 kWh before losses. A 250 kW four-hour duty requires **1,000 kWh**. The unchanged inventory cannot meet that duty under these assumptions through conversion-efficiency improvements alone.

The public `proposed_sizing.py` runs standalone using only Python's standard library and reproduces every stored sizing row. Its quadratic power balance gives branch current from 65.1919 to 80.5254 A for zero through three isolated modules, below the proposed parallel 100 A limit; each converter's calculated share is 32.1764 kW. These are necessary discharge-side steady-state conditions. They assume the stated efficiencies, equal sharing and source component parameters. They do not establish charging behavior, complete four-hour service, thermal admission, transient protection, reliability or budget compliance.

The script, construction requirements and public summary all explicitly identify V2 as **proposed and unexecuted**. Doubling support converters can address an algebraic current limit; it does not by itself resolve the energy deficit or prove the remaining requirements. That distinction is correctly preserved.

Reviewed public inputs: `results/battery/comparison_rows.csv`, `comparison_summary.json`, `results.csv`, `peak_envelope_summary.csv`, `resistance_sensitivity.json`, `protocol.json`, `seal.json`, `component_evidence.json`, `construction_requirements.json`, `proposed_sizing.py`, `original_source_hashes.json` and the accompanying results summaries.
