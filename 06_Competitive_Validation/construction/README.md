# Further engineering construction and executed results

**Research attribution:** Cody B. Burgamy MSN, M.Sc., RN, NREMT-P
**Evaluation date:** December 10, 2026

This supplement records further executable construction following the earlier
capacity failures. Storage inventory, converter connections, cooling and
service-resource capacities were opened as design variables. Every added
resource is recorded. Complete original simulator code remains in the private
owner archive under the existing source-distribution policy.

## Completed construction

| System or component | Executed change | Recorded result |
|---|---|---|
| Finite construction engine | Batch all 154 permitted designs through the original coupled dynamics | Same design as scalar enumeration in 128/128 fresh problems; 99.3715% lower search CPU; no meaningful held-out utility superiority established |
| AI service operations, D02 | Conservation-constrained source/storage/rate synthesis | Full continuous service at 15.75 and 17.325 native requests/hour for 72 hours in 40/40 fresh seeds per load; added resources counted |
| Electrical microgrid, D03 | Same synthesis using its own native electrical profile | Full continuous service at 29.075 and 31.9825 MW for 72 hours in 40/40 fresh seeds per load; source capacity increased to 61.1233 MW |
| Water distribution, D04 | Same synthesis using its own native water-service profile | Full continuous service at 131.55 and 144.705 m³/hour for 72 hours in 40/40 fresh seeds per load; hypothetical network model |
| Data center, D14 | More reserve nodes, firm power, chiller capacity and UPS energy/rates | 192/192 full-service runs at 64 node-equivalents for 72 hours through the specified disturbances; 1.03134% less input energy than strong water-fill on the same new hardware |
| Battery storage, D15 | Independently converted strings, added cells, explicit PCS voltage limits and three-day charge restoration | 384/384 frozen service cases pass; direct 480 V four-block assembly supplies the modeled 1 MW/four-hour duty, including explicit site losses; public efficiency superiority is not established |
| Agricultural production, D25 | Phenology, pacing, native-model predictive control and localized irrigation construction | 180 final cases; complete construction gains 0.182705 t/ha over the prespecified reference at slightly lower mean water use; same-hardware MPC superiority not established |

These are different model-level experiments and cannot be pooled as one
success rate. The compiler’s 154 candidates are not an equal-query comparison
with its 32- and 64-candidate search controls. The service models use authored
resource equations. The battery results depend on an unmeasured charging map,
cell-model inputs and hardware specifications that still require procurement
and physical verification. FAO crop runs evaluate irrigation components within
an external crop simulator.

## Inspect the actual work

- [Construction engine: cases, timing, parity and limits](compiler/RESULTS.md)
- [D02/D03/D04/D14: executable adapters, source patch and 7,200 raw runs](service_systems/README.md)
- [Battery constructions, measured inverter surfaces and loss accounting](battery/README.md)
- [Agricultural construction and the frozen final comparison](crop/README.md)
- [Earlier crop weather-coverage correction](../results/crop/PHASE2_WEATHER_COVERAGE_ERRATUM.md)

## Recalculate

Using Python 3.12 and NumPy 2.3.5, the public arithmetic runner verifies the reported comparisons directly from
curated raw records without requiring the proprietary simulators:

```bash
python 06_Competitive_Validation/construction/recalculate_construction.py --output /tmp/construction_check.json
```

The service directory also contains its executable resource-synthesis adapter,
data-center source patch, a source-hash preparation utility and an exact
bootstrap recalculation script. The private evidence package contains the
complete runnable modifications, source snapshots and detailed trajectories.

## Commercial comparison status

The additional construction resolves specified failures in the evaluated
models. It does not establish that all thirty systems outperform every current
market leader at peak capacity. No missing commercial result is replaced by a
vendor percentage from a different baseline or by a proposed unexecuted change.
The remaining negative results and unmeasured quantities are retained in each
system's record.
