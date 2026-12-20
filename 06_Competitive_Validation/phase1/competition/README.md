# Competitor evidence at the Phase 1 checkpoint

The 30 domain reviews identify the concrete workload, actuator or measurement that is missing from each proposed product comparison. Join on `domain_id` with the historical contracts for candidate names, source citations, units, constraints and public quantitative claims. The historical register covers 31 candidates and 38 public context rows. Zero contracts have all their numerical quality limits or a prospective seal. [Domain reviews](match_review.json) · [Historical contracts](../../peak_validation/domain_contracts.json) · [Audit receipt](audit_receipt.json)

## Public executions and measurements

| Domain | Result | Extent of comparison |
|---|---|---|
| D02 AI service | The best single-node available Server submission for GPT-OSS-120B in MLPerf Inference 6.1 achieved 113,685 tokens/s on an eight-accelerator HPE system. The raw LoadGen log reports 91.58 completed samples/s. | The extraction checks 119 eligible submissions across five model groups, verifies each selected log's VALID status and records the hardware. D02's simulated requests have no matched model, input token counts or physical inference fleet. |
| D04 water distribution | EPANET 2.3.5 on the unchanged Net3 network delivered 59,675.650 m³ in 24 simulated hours with the distributed pump rules. Pumping consumed 3,003.033 kWh. Minimum pressure at positive-demand junctions was 38.711 psi. Tank stock rose by 1,757.108 m³. | Single external hydraulic run with imposed demand. The unchanged tariff is zero. Costs, pressure-dependent service, treatment quality, a sustained load bracket and paired BCSO controls require separate observations. |

The D02 extraction keeps models and units separate and uses the archived summary and individual run logs. D04 uses checksum-pinned downloads, temporary files and the published EPANET toolkit. Each replay produced the same numerical output on this host. [MLCommons results](https://github.com/mlcommons/inference_results_v6.1/tree/6623c6c8bac460c46a8768ac261bc0889c9c7f13) · [D02 extract](d02_mlperf_frontier.json) · [EPANET release](https://github.com/OpenWaterAnalytics/EPANET/releases/tag/v2.3.5) · [D04 hydraulic intervals](d04_epanet_net3.json)

## Acceptance criterion at the quality ceiling

All thirty proposed contracts require qualified work to reach 100% of offered work at a passing load. With positive offered work, zero initial backlog and exact service conservation, qualified ≤ served ≤ offered. A passing run must have all three quantities equal, giving both systems a qualified-to-served ratio of 1. The existing assessor rejects strict superiority at that ceiling. The audit passes this mathematical witness through the original assessor for every domain. The fixture contributes zero empirical observations. A distinct continuous quality measurement would require a newly justified, prospectively registered protocol. The existing criterion and failures are preserved. [Historical assessor](../../peak_validation/peak_assessor.py) · [Executable audit](check_comparisons.py)

## Reproduce

Run the following commands from the repository root. The first checks the stored evidence offline. The second queries the pinned MLCommons commit. The third runs the pinned EPANET reference on x86-64 Windows or Linux. All three print JSON to standard output.

```shell
python 06_Competitive_Validation/phase1/competition/check_comparisons.py
python 06_Competitive_Validation/phase1/competition/extract_mlperf_frontier.py
python 06_Competitive_Validation/phase1/competition/run_epanet_reference.py
```
