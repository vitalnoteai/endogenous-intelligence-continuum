# Engineering upgrade: fresh evaluation

Frozen protocol SHA-256: `7f88796e449197c24aff8bd8fb7751d02ccfdaf9f6abb919db0dcda5e62c51d1`.

The completed first experiment informed development of a reusable DE proposal engine. This second experiment used new development lineages and evaluation seeds, leaving the original outcomes intact. Every method received 25 objective evaluations and the same 75 selection simulator calls per arm.

The upgrade integrates SciPy differential evolution, retains evaluated state for later invocation, and repairs static capital-budget violations before consuming simulator calls. It does not claim to invent or outperform the underlying DE algorithm. Reuse of population state across separate invocations was not exercised in this comparison.

## Fresh comparisons

| Model | Initial design | Comparator | Mean utility difference | Descriptive 95% interval | Lineages favoring upgrade |
|---|---|---|---:|---|---:|
| original | reference | upgrade_minus_ocrir_retention | +0.9176 | [+0.6419, +1.2966] | 4/4 |
| original | reference | upgrade_minus_scipy_differential_evolution | +0.0000 | [+0.0000, +0.0000] | 0/4 |
| original | retained | upgrade_minus_ocrir_retention | -0.3882 | [-0.5479, -0.2407] | 0/4 |
| original | retained | upgrade_minus_scipy_differential_evolution | +0.0000 | [+0.0000, +0.0000] | 0/4 |
| alternative_detection | reference | upgrade_minus_ocrir_retention | -0.5461 | [-1.3829, +0.3539] | 1/4 |
| alternative_detection | reference | upgrade_minus_scipy_differential_evolution | +0.0000 | [+0.0000, +0.0000] | 0/4 |
| alternative_detection | retained | upgrade_minus_ocrir_retention | -0.4842 | [-0.6117, -0.3055] | 0/4 |
| alternative_detection | retained | upgrade_minus_scipy_differential_evolution | +0.0000 | [+0.0000, +0.0000] | 0/4 |

Intervals resample paired development lineages and environmental seeds. Four lineages make this small-sample descriptive evidence; no commercial or market-wide superiority claim is established.

## Raw outcome summary

| Model | Start | Method | Mean utility | Holdout breaches |
|---|---|---|---:|---:|
| original | reference | ocrir_retention | +0.6979 | 0/240 |
| original | reference | scipy_differential_evolution | +1.6155 | 0/240 |
| original | reference | constraint_aware_recursive_de | +1.6155 | 0/240 |
| original | retained | ocrir_retention | +1.3689 | 0/240 |
| original | retained | scipy_differential_evolution | +0.9807 | 0/240 |
| original | retained | constraint_aware_recursive_de | +0.9807 | 0/240 |
| alternative_detection | reference | ocrir_retention | +0.4589 | 0/240 |
| alternative_detection | reference | scipy_differential_evolution | -0.0871 | 0/240 |
| alternative_detection | reference | constraint_aware_recursive_de | -0.0871 | 0/240 |
| alternative_detection | retained | ocrir_retention | +0.7292 | 0/240 |
| alternative_detection | retained | scipy_differential_evolution | +0.2450 | 0/240 |
| alternative_detection | retained | constraint_aware_recursive_de | +0.2450 | 0/240 |

## Execution accounting

- candidate_selection_simulations: 1800
- candidate_holdout_simulations: 2880
- common_reference_baseline_simulations: 492
- total_simulator_executions: 5172
- arms: 24
- queries_per_arm: 25
- selection_simulations_per_arm: 75
- development_constraint_breach_case_rows: 0
- holdout_constraint_breach_case_rows: 0
- commercial_products_executed: 0

## Limitations

- Small fixed-budget algorithm pilot; sample size chosen for execution resources, not formal power.
- Author-built synthetic simulator with hypothetical capital-price coefficients.
- Search-box wrapper and full three-scenario evaluation are new harness controls, not exact rerun of prior early-rejection search.
- Conditional simulator generalization, not new physical sites or independently authored real-world tasks.
- Historical cost of retained starting configuration excluded: marginal next-search performance.
- Four development lineages provide small-sample descriptive confirmation.
- Integration uses SciPy DE rather than claiming a novel superior DE algorithm.
- Reuse of exported population across invocations is not tested in this benchmark.
- DE remains a single unchanged preset, not a tuned industrial/commercial comparator.
