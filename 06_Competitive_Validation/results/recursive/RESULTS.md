# Fresh OCRIR retention and optimizer benchmark

Protocol SHA-256: `eeac4370db188eebee2154a603ae1128ebb1264f09cd7fa4457698a1d63ba31f`.

Eight development lineages; two starting configurations; retained-candidate search, frozen-parent ablation, and SciPy differential evolution; 25 objective queries and 75 candidate selection simulations in every arm. Final configurations were sealed before scoring on 20 fresh seeds, three scenarios, and two model variants.

**This is an executed simulator/search comparison. No commercial market-leading product was executed.**

## Primary contrasts

| Model | Contrast | Mean utility difference | Descriptive 95% interval | Lineages favoring left |
|---|---|---:|---|---:|
| original | retention_minus_frozen_parent__reference | +0.2373 | [+0.0930, +0.4561] | 7/8 |
| original | retention_minus_scipy_DE__reference | -0.5462 | [-1.5646, +0.3326] | 4/8 |
| original | retention_minus_frozen_parent__retained | +0.1953 | [+0.0438, +0.3495] | 6/8 |
| original | retention_minus_scipy_DE__retained | -0.7375 | [-1.3093, -0.1708] | 1/8 |
| original | retained_minus_reference__ocrir_retention | +0.7074 | [+0.4145, +0.9905] | 8/8 |
| original | retained_minus_reference__ocrir_frozen_parent | +0.7494 | [+0.5574, +0.9967] | 8/8 |
| original | retained_minus_reference__scipy_differential_evolution | +0.8986 | [+0.3533, +1.4472] | 7/8 |
| alternative_detection | retention_minus_frozen_parent__reference | -0.0248 | [-0.1344, +0.0667] | 4/8 |
| alternative_detection | retention_minus_scipy_DE__reference | +0.1371 | [-0.3638, +0.5493] | 7/8 |
| alternative_detection | retention_minus_frozen_parent__retained | +0.0973 | [-0.0256, +0.2453] | 6/8 |
| alternative_detection | retention_minus_scipy_DE__retained | +0.0966 | [-0.3557, +0.5564] | 4/8 |
| alternative_detection | retained_minus_reference__ocrir_retention | +0.3093 | [+0.0759, +0.5669] | 6/8 |
| alternative_detection | retained_minus_reference__ocrir_frozen_parent | +0.1872 | [-0.0520, +0.4863] | 6/8 |
| alternative_detection | retained_minus_reference__scipy_differential_evolution | +0.3498 | [+0.0336, +0.6854] | 6/8 |

Intervals resample paired development lineages and environmental seeds, preserving three scenarios within each seed. No multiplicity-adjusted confirmatory market claim is made.

## Outcomes and constraint breaches

| Model | Start | Method | Mean utility | Violating held-out cases |
|---|---|---|---:|---:|
| original | reference | ocrir_retention | +0.7135 | 0/480 |
| original | reference | ocrir_frozen_parent | +0.4762 | 0/480 |
| original | reference | scipy_differential_evolution | +1.2598 | 0/480 |
| original | retained | ocrir_retention | +1.4209 | 0/480 |
| original | retained | ocrir_frozen_parent | +1.2256 | 0/480 |
| original | retained | scipy_differential_evolution | +2.1584 | 0/480 |
| alternative_detection | reference | ocrir_retention | +0.4299 | 0/480 |
| alternative_detection | reference | ocrir_frozen_parent | +0.4547 | 0/480 |
| alternative_detection | reference | scipy_differential_evolution | +0.2928 | 0/480 |
| alternative_detection | retained | ocrir_retention | +0.7392 | 0/480 |
| alternative_detection | retained | ocrir_frozen_parent | +0.6419 | 0/480 |
| alternative_detection | retained | scipy_differential_evolution | +0.6426 | 0/480 |

## Execution accounting

- candidate_selection_simulations: 3600
- candidate_holdout_simulations: 5760
- common_evaluator_baseline_simulations: 984
- total_executed_agricultural_simulations: 10344
- development_lineages: 8
- heldout_environment_seeds: 20
- scenarios_per_seed: 3
- model_variants: 2
- arms_per_lineage: 6
- candidate_objective_queries_per_arm: 25
- candidate_selection_simulations_per_arm: 75

## Boundaries

- Small fixed-budget algorithm pilot; sample size chosen for execution resources, not formal power.
- Author-built synthetic simulator with hypothetical capital-price coefficients.
- Search-box wrapper and full three-scenario evaluation are new harness controls, not exact rerun of prior early-rejection search.
- Conditional simulator generalization, not new physical sites or independently authored real-world tasks.
- Historical cost of retained starting configuration excluded: marginal next-search performance.
