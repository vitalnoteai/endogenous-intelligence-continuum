# Public benchmarks, engineering revisions and peak capacity

**Research attribution:** Cody B. Burgamy MSN, M.Sc., RN, NREMT-P
**Evaluation date:** December 10, 2026
**Baseline repository commit:** `9c0fbe073ce3776a873c9656208eeb924b6a8042`

This addition connects the thirty-domain research atlas to named public comparison sources and newly executed engineering evaluations. It preserves the original manuscript, tables and archived numerical records. New experimental results are dated separately and do not replace the methods or outcomes of the earlier studies.

## Read the evidence

| Resource | Contents |
|---|---|
| [Public comparison](PUBLIC_BENCHMARK_COMPARISON.md) | All thirty atlas entries alongside quantitative public references, with source links and qualifications |
| [Structured register](public_comparison_register.json) | 38 reference records, original metrics, baselines, conditions and evidence types |
| [Comparison spreadsheet data](public_comparison_register.csv) | Searchable source and metric mapping |
| [Further engineering construction](construction/README.md) | New battery, resource-service, data-center, irrigation and exhaustive-construction revisions |
| [Weather-coverage correction](results/crop/PHASE2_WEATHER_COVERAGE_ERRATUM.md) | Preserved original records, complete-coverage crop reanalysis and new coverage guard |
| [Integrated execution report](EXECUTION_REPORT.md) | Completed engineering changes, matched outcomes, peak requirements and unresolved conclusions |
| [Peak-capacity evidence tools](peak_validation/README.md) | Thirty-domain contracts, 31 named targets, chronological evidence checks and actual-source reanalysis |
| [Grid revision](results/grid/RESULTS.md) | Native-matrix reuse, fresh paired dispatches, rejected predecessors and static high-demand results |
| [Microgrid revision](results/microgrid/RESULTS.md) | Exact-controller optimization, fresh stochastic cases, sustained-capacity tests and overload tradeoffs |
| [Microgrid mathematical method](results/microgrid/METHOD.md) | Conditions for the optimal-action certificate and the capacity contract |
| [Agricultural transfer](results/crop/RESULTS.md) | Official FAO AquaCrop execution, controller correction and tuned-reference comparisons |
| [Battery revision](results/battery/RESULTS.md) | Conditional conversion topology, fresh fault tests, four-hour capacity limits and component constraints |
| [Recursive search evaluation](results/recursive/RESULTS.md) | Fresh fixed-budget retention, ablation and optimizer comparisons |
| [Bounded construction mechanism](results/intelligence/README.md) | Selection/evaluation separation, control arms and corrected execution accounting |
| [Compiler acceleration](results/compiler/ACCELERATION_RESULTS.md) | Identical scientific outputs with lower computation in 192 paired searches |
| [Public arithmetic reproduction](reproduction/README.md) | Portable recalculation from recorded outputs, integrity checks and a deliberately altered-input rejection |
| [Evidence cross-review](provenance/PUBLIC_EVIDENCE_REVIEW.md) | Independent local arithmetic checks and explicit limits of review independence |

The new work establishes specific implementation and simulation results. Public vendor figures provide documented targets. They have not been turned into head-to-head victories by comparing percentages from different systems, starting points or operating conditions.

## Peak capacity

Peak capacity means the highest sustained useful output that satisfies the declared service-quality, physical and resource constraints. Offered load, temporary reserve expenditure and average customer improvements do not establish that quantity. The evaluation must include the competitor's applicable build and strongest relevant configuration, a common workload, matched resource accounting and the operating duration.

The microgrid panel tests 72-hour constant demand. All three methods fully serve 24 MW and finish with their original 28 MWh reserve, reaching the common source's sustained energy limit. The revision reduces decision computation at that capacity. The grid panel tests static dispatch at five load factors; it does not measure continuous grid operation.

![Observed microgrid capacity and decision CPU](figures/Peak_Capacity_Results.png)

At extreme overload, the revised microgrid controller retains the exact optimizer's service outcomes but can use more computation. That observation remains in the results. There is no market-wide or all-metric superiority result in this addition.

The battery evaluation separately tests sustained output over four hours. Its original cell inventory cannot meet a 250 kW × four-hour AC demand within the declared SOC limits even before electrical losses. Normal efficiency improvements therefore remain separate from complete peak-duty qualification and fault-service performance.

## Recalculate the public evidence

The original repository checks continue to use the standard library alone. The additional arithmetic script uses the pinned NumPy requirement in [reproduction/requirements.txt](reproduction/requirements.txt). From the repository root:

```sh
python 06_Competitive_Validation/reproduction/recalculate_competitive_results.py --output /tmp/eic_arithmetic_check.json
python -m unittest discover -s 06_Competitive_Validation/peak_validation -p 'test_*.py'
```

The first command checks the original atlas mapping, input hashes, clustered intervals and recorded outcomes. The second tests evidence-admission behavior with synthetic fixtures. Neither command substitutes for execution of a commercial product. The peak-tools guide supplies the actual-source reanalysis command and its restricted conclusions.

## Reproducibility and rights

The public tables and summaries support arithmetic and evidence checks. The full private execution bundle retains source snapshots, adapters, inputs, decisions, logs and frozen protocols. Existing proprietary source restrictions remain in effect: this addition does not redistribute Physenic or the complete domain simulators. Official FAO source and example data are retrieved from the pinned upstream distribution, rather than included in a redistributed archive.

Genuine Gurobi execution was obtained under its included evaluation license. That license prohibits publishing benchmark results for the product, so its internal numerical results are excluded. The separately reported HiGHS comparisons use the actual public upstream solver.

The work was executed locally with automated assistance. Peer checking within this workflow is not independent institutional replication, field validation or a product certification. See the existing [rights and access declaration](../05_Deposit_Metadata/Rights_and_Access.md).
