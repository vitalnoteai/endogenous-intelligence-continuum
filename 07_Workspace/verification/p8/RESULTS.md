# P8 · Three consecutive campaigns passed

EIC learned how to measure a new installation in each of 30 service models, kept what it learned and used fewer measurements on fresh work. Every version delivered the best feasible plan on all 34,560 scored jobs. The final version used **45.93–45.96% fewer credits** than the original planner, including the cost of learning.

[All 30 services](MATRIX.md) · [90 decisions and raw record locations](decisions.csv) · [Registered test](README.md#registration) · [Try a case](WORKSPACE.md)

## What changed

Each domain had three installations with different hidden controls. For example, a freight installation offered 64 settings. EIC had to find which controls affected each of six service components, predict the result of every setting, then choose the lowest cost legal plan on a new job. Its initial general strategy took 22 measurements. Its learned strategy took eight on every calibrated installation.

The [learner](../../bridge/continuum/campaigns.py) compared observations that differed by one control, constructed a representation of the relevant differences and searched for a set of measurements that could recover all six components together. At each new site it received two histories to learn from, two to validate its proposal and two for a separate audit. It retained the dependencies and measurement schedule. The answer to each new job came from that job's paid observations. Neither the domain name nor the simulator's hidden layout entered the learner.

The examiner chose the order of the sites, limited each component to at most three controls and set the rules for choosing a legal plan. The engineers supplied the investigation and search procedures. EIC inferred the particular dependencies and generated the schedules. Each successor added 30 programs and preserved the preceding ones. The experiment demonstrates cumulative learning across stable installations. It leaves open whether EIC can keep improving an already calibrated site, handle a changed layout without recalibration or invent an unrestricted reasoning language.

## Results

Each row covers 30 services × 128 new workload groups × three installations, or 11,520 jobs. All four methods reached the same exact feasible optimum on every job. There were no service violations, missing submissions, unscored cases or replacement campaigns. All **90** domain decisions passed, with **0** failed and **0** inconclusive.

| Campaign | Calibrated installations | Credits per three-site workload | Minimum saved vs parent | Minimum saved vs original | Minimum saved vs independent single-batch solver |
| --- | ---: | ---: | ---: | ---: | ---: |
| [First](results/1/) | 30 of 90 | 58.6484 | 15.32% | 15.32% | 11.14% |
| [Second](results/2/) | 60 of 90 | 48.0391–48.0469 | 18.08% | 30.63% | 27.20% |
| [Third](results/3/) | 90 of 90 | 37.4297–37.4453 | 22.05% | 45.93% | 43.26% |

Each percentage is the smallest gain among 30 domains, rounded to two decimals. The original eligible EIC planner cost 69.2578125 credits, and the independent 21-measurement solver cost 66. The earlier P0 direction predictor could not produce service plans and received no comparative score. Its [separate regression](../frozen_study.py) passed all three checks. D02 through D04 share underlying conditions, so the 30 verdicts represent 28 groups of mechanisms.

### How to interpret the cost

The [pilot](planning/pilot.json) found every method already attained the service ceiling, so the [registered endpoint](README.md#comparisons-and-resources) was lower cost at exactly equal quality. One credit buys one simulator reading of all six components. Each job also costs one setup credit. The comparison includes the initial 33 credits for designing the general strategy, all earlier training, the 384 readings for each new installation and the cost of proposing and checking schedules. The preparation cost for each domain is spread over the 128 groups actually tested in that campaign. Credits measure the specified work allowance. They do not measure money, runtime or energy.

- At **16 groups**, every successor cost more than its parent. At 64 and 256, holding the schedules fixed, all 90 comparisons still cleared the 10% margin. Only the 128-group setting was the scored experiment.
- A separate solver allowed extra rounds of queries used 39–46 credits and beat EIC in the first two campaigns. EIC used fewer in the third. With the correct controls given for free, the reference cost fell to 27.
- The exact paired tests required a lower limit strictly above 10% against the original and parent, and above −5% against the independent solver. All 270 comparisons had 128 strict wins. The [grader](review/README.md) used ranks 42 and 87 and a family allowance of 512 tests. Prices were fixed within each installation, so the interval endpoints coincide. The 128 jobs test whether the plans continue to work there. They provide no estimate of variation on new installations.

### Scope of the service tests

All services are bounded offline assignments with a shared format. The [contract sheets and amendments](README.md#contracts-and-eligibility) define the actual outcomes and hard constraints. For example, D01 chooses among bounded executable patch configurations and D26 forecasts synthetic map changes. Separate hidden tests check those artifacts, with stable candidate rankings by construction. These outcomes establish neither field performance nor unrestricted software development or forecasting ability.

## Independent checks and recovery

The [task author and custodian](custody/WITNESS.md) and [independent grading reviewer](review/README.md) approved each version separately before its successor started. Both were AI reviewers on shared infrastructure. They independently reconstructed the retired evidence. This exercise carries no outside institutional certification.

The custodian found 37,080 distinct jobs across the pilot, its development histories, the three campaigns and their calibration histories after removing superficial labels. The grader independently reconstructed all service laws, actions, prices and native outcomes, ran [395 grading controls](review/evidence/controls.json) and checked [38 lifecycle cases](review/evidence/lifecycle.json). The [review summary](review/evidence/summary.json) includes the alternative budgets and solvers. See [the complete first](review/evidence/1.review.json.gz), [second](review/evidence/2.review.json.gz) and [third](review/evidence/3.review.json.gz) paired records.

Each campaign stopped after batch two. A separate process recovered 10, 9 and 9 completed receipts respectively with no repeated execution or charge. The [release journal exercise](versions.json) reopened, withdrew and restored each version, rejected stale changes and preserved the evidence for all 90 learned programs.

| Original worker records | Calls | CPU seconds | Sum of host durations in seconds | Peak KiB | Bytes sent | Bytes received |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [First](results/1/meters.json) | 22 | 12.851 | 22.487 | 54,828 | 37,727,723 | 6,515,122 |
| [Second](results/2/meters.json) | 21 | 11.305 | 20.413 | 54,792 | 32,566,632 | 6,504,387 |
| [Third](results/3/meters.json) | 21 | 11.001 | 19.905 | 55,088 | 27,454,405 | 6,497,759 |

These measurements cover the 64 isolated worker calls across all EIC arms. They exclude the examiner and independent reproduction. Both reviewers checked the recorded meters using the same host records.

## Reproduce the decision

From the repository root with [the workspace Python environment](../../CONNECTIONS.md) and Git history including [the registered build](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/d61d7fab4bb8a182a7fa454cec0005d7be93545e), run

```
python -IB 07_Workspace/verification/verify_learning.py --phases 8
```

The [verification command](../verify_learning.py) checks P0, repeats the pilot, reconstructs the campaign receipts, runs both reviewers' verifiers, tests the release lifecycle and compares the published tables byte for byte. It replays retired cases. New local experiments stay separate from the scored series.
