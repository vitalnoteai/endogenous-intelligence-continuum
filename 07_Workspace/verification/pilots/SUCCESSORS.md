# Three successive experiments in learning how to plan

## Counterexample test

The third edit sometimes gives a lower loss to a more expensive procedure on the same workload. **Check learning rules** (`eic.reassess`) reconstructs the original development sets and searches for a pair of feasible plans whose order the proposed learning statistic reverses. Equal penalties are allowed. It excludes every expression with a witnessed reversal and repeats the selection using the original development scores. This new check is an engineering intervention. EIC selects the replacement from its own recorded alternatives.

Freeze the replacement before any follow-up. For each changed selection, run three independent repetitions of 24 support tasks and 72 new service tests. Relearn the pre-edit parent, the unsuccessful proposal and the screened replacement from the same fresh support. Compare the replacement against both other arms. Report failures and unresolved work in every repetition. Recheck all plans by enumeration. No replacement is deployed automatically.

### Outcome of the retest

[Frozen cost-order check](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/a6445d632d315e8398e00e147d870047b69b35bf) · [Replay evidence](../continuum/reassessment-study.json.gz)

The check excluded six of 19 alternatives in each round. Only the third selection changed. One recorded counterexample assigned loss 8 to a plan costing 8 and loss 0 to a plan costing 24. The original expression used the minimum of rank and tie count. A unique result could receive zero loss regardless of its cost. EIC selected the scaled product of rank and relative cost distance from its recorded proposals.

| Fresh comparisons for the replacement | Better | Tied | Worse | Unpaired |
| --- | ---: | ---: | ---: | ---: |
| Against the failed edit | 34 | 164 | 17 | 1 |
| Against the original learner | 6 | 180 | 30 | 0 |

The replacement served all 216 workloads. The failed edit did not resolve one manufacturing workload. The replacement matched the original learner in the first and third repetitions. All six gains and 30 losses against the original occurred in the second repetition. There was no sustained improvement. Keep the original learner. This test used new instances of familiar synthetic problems. The counterexample check was supplied by engineers.

From `07_Workspace`, run `python -B verification/successor_study.py --review` to replay the original service rehearsal, three successive experiments, counterexample selection and all three retests.

## Recorded result

[Frozen protocol and code](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/23d454b72905d33117c825a67d5c055bb3bc7432) · [Complete evidence](../continuum/successor-study.json.gz)

**P7 failed this rehearsal.** Across 216 workloads EIC evaluated 57 learning expressions counting repeats. No successor qualified. There was no deployment.

| Round | Development rank loss, lower is better | Proposed learning statistic | Better / tied / worse versus parent | Unresolved |
| --- | ---: | --- | ---: | ---: |
| 1 | 139 → 139 | Keep rank | 0 / 71 / 0 | 1 |
| 2 | 73 → 73 | Keep rank | 0 / 72 / 0 | 0 |
| 3 | 1,394 → 66 | Minimum of rank and count of tied alternatives | 5 / 36 / 31 | 0 |

The first round left a manufacturing order set unresolved despite 24 feasible schedules. All three learners exhausted the search allowance on it. In the third round the original and immediate parent were still the same. The edit won four rail workloads and lost four. It won one water workload and lost 22. It lost five manufacturing workloads with no wins. Mean costs increased in all three services. The selection loss includes a large penalty for unresolved cases, so the apparent development improvement cannot be interpreted as a percentage reduction in cost.

Each round consumed 176,256 training transition checks and 20,736 evaluation checks including repeated controls. From `07_Workspace` run `python -B verification/successor_study.py` to rebuild the original rehearsal and every attempted edit, plan, replay control and verdict.

[Initial service experiment](README.md) · [Program generator](../../bridge/continuum/pilots/successors.py) · [Full P7 criteria](../plan/ACCEPTANCE.md#p7)

On a completed service rehearsal choose **Evolve learning rules** (`eic.successors`). Each run uses a fresh random key. The rehearsal investigates why a rule that wins during development can perform worse than a simpler rule. It tests a change to how EIC learns a planning procedure. The plan checker, service objective and budget are fixed.

## Protocol

1. Start with the original learner that minimizes rank loss. In each of three rounds, use 24 new tasks to acquire a planning method under each proposed learning rule. For each of the 51 orderings, EIC can measure rank, relative distance from the best cost, failure to match the best cost and tie count. Combine the inherited rule with a statistic using integer mean, minimum, maximum, absolute difference or scaled product. Limit expressions to three levels. Unresolved plans incur a separate penalty.
2. Compare the resulting policies on 24 separate selection tasks using the same fixed rank criterion. In a tie retain the inherited rule if it is among the best. Freeze the choice. Only the new learning expression carries forward, even if a subsequent audit fails. All three comparisons are experimental. There is no release or promotion authority.
3. Discard the acquired policies and task-specific information. Obtain another 24 support tasks. Relearn the original, immediate parent and proposed method on exactly the same observations. Freeze the three procedures.
4. Generate 12 fresh workload pairs per service, each with the original and tightened constraints. This gives 72 tasks per round. Allow 48 transition checks per procedure per task. Commit all submissions before grading. Reuse the same independent exhaustive checker as the first trial. Repeated controls must produce identical plans. Verify any unchanged method gives the same answer.
5. Record better, equal and worse costs against each predecessor on common valid plans. Inspect service totals, missing plans and optimum matches separately. Keep ties, failed edits and regressions. No aggregate victory can erase a service failure. An unchanged expression or unchanged behavior earns zero improvement credit.

The trial uses the same public families throughout. It tests bounded edits to a learner on new instances. Only the small expression tree is editable. The grammar, feature vocabulary, branch builder and supply of candidate actions are engineered. Transition counts include the development searches and repeated worker controls. The study does not meter every cost of invention, compare independent external families or certify P7.
