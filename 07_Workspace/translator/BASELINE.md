# EIC translator baseline

[Mathematical derivation](DERIVATION.md) · [All 1,084 entries](ledger/README.md) · [Target equations](PROFILE.md) · [Try a profile](README.md) · [Reproducible measurements](BASELINE.json)

**EIC can now construct a decision from a finite model of requirements, competing demands and uncertain observations.** Given an action set, EIC calculates which actions work together with the constraints, finds a minimum-cost set of observations, emits a decision tree and rechecks every modeled case. It can identify when no action works or when the available measurements cannot distinguish cases that require different actions.

## What was translated

| Layer | Scope | Verified result |
| --- | --- | --- |
| Source | 28 modules, 880 classes, 22,000 numbered sections | All 25 sections present in each record. Headers, parents and ordered links agree with the canonical tables and graph. |
| Class declarations | 7,496 candidate slot expressions and 3,671 numbered obligations | Removing each field prevented full discharge. Four changes per clause tested refutation, conflict, an obsolete revision and missing provenance. Each of 2,863 class-bound mandatory constraints was separately failed. |
| Computation | 880 class questions with 2,162 input positions | 54,040 formal valuations. For every position a pair of inputs changes only that position and flips the answer. See the per-class ledger for the actual pairs. |
| Joint effect | 880 simultaneous calculations and one goal conjunction | All 880 single-class counterexamples reversed acceptance. The isolated ports in this test establish connectivity to the decision. |
| Connections | 126 directed signatures, 880 parent links and 4,401 other links | 2,798 non-parent links cross modules. With artificial roles on the authored graph, withdrawing one BCSO:0456 obligation invalidated exactly the 16 incident links. |
| Norms and predicates | 54 mandatory, 5 advisory, 1 permissive, 18 derived predicates | Together with all 126 relation circuits, 5,016 Boolean valuations matched a separate truth-table evaluator. Separate tests cover unknown, conflicting, stale and missing evidence. |
| Algorithms | Independent bounded enumeration | 1,296 flow networks and 512 observation problems agreed. The latter had 212 realizations, 52 indistinguishable cases and 248 infeasible cases. |

**Two relation types lack examples in the authored graph.** BCSOR:047 (produced observed response) and BCSOR:119 (explained by) have executable checks with test inputs. No new ontology edges were asserted. The 29 external parent labels remain external.

The older [engineering plan check](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/check_plan.py) counts references in that design document. It has a different denominator. Its reported 66 classes, 22 relationships, 48 constraints and 10 predicates are not measurements of earlier runtime capability.

## One shared service across all 28 modules

The [editable profile](service.json) binds 50 equations to 36 classes across the 28 modules. It represents a service under compensation. The active queue consumes one worker and another worker must remain protected. Both candidate routes cost the same amount of capacity. The visible total of one cannot tell the two queues apart. EIC identifies a queue reading costing 2 as sufficient. Inspection costing 7 is unnecessary.

| Intervention in the profile | Observed consequence |
| --- | --- |
| Use both workers and retain the queue reading | First route for reasoning, second route for verification. Both decisions replay successfully. |
| Allow only the total reading | No common decision in the observation cell. |
| Cut each pool from two workers to one | Both worlds lack a feasible action, even with complete information. |
| Restore visible output without longitudinal evidence | Compensation is true, recovery is unknown, apparent recovery is true. |
| Introduce material new evidence | Reassessment becomes necessary and the prior policy no longer qualifies. |

Each module has a separate input change that alters a calculation in that module and removes a feasible choice from the same joined model. The [test record](BASELINE.json) gives all 28 input changes, intermediate effects and failed goals. These are sensitivity tests in one specified model. Some changes affect multiple checks simultaneously. They do not identify unique causal contributions.

## New software experiments

All results below are from the local verifier. It creates new workloads from recorded seeds. A separate scorer derives action feasibility directly from capacity, timing and routing, then enumerates every measurement subset. The solver receives no expected choices. The second set was added after the first set showed many constant policies. Both are retained.

| Profiles | Cases | Policy found | Insufficient readings | No feasible action | Decisions replayed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Variable loads, routes, stocks and deadlines | 96 | 59 | 0 | 37 | 224 |
| Ambiguous queue groups | 96 | 75 | 21 | 0 | 393 |
| **Total** | **192** | **134** | **21** | **37** | **617** |

The compiler agreed with enumeration on **192 of 192** classifications, feasible action sets and, when possible, minimum-cost measurement sets. There were 8,423 world/action pairs. Of 59 policies in the first set, 56 needed no measurement. In the second set, any pair of queues can share a route, while no route serves every queue. Of the 75 realized policies, 18 required one measurement, 44 required two and 13 required three. The 21 failures show why checking only pairs of cases would produce false positives.

These are developer-generated workloads and independent algorithms, with reproducible seeds. They are not blind external trials or evidence that a method improved through practice. The model, permitted equations, costs, measurement candidates, possible worlds and action alternatives were specified by engineers.

## Recalculation on all 30 archived EIC domains

The [P8 receipts](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p8/RESULTS.md) contain 34,560 jobs from three campaigns. The original, parent and child agreed on the native outcome, action setting, forecast and artifact in every job. The translator posed a new question. If the 30 domains shared one credit pool and workloads with the same group number ran together, how many credits would cover the worst of the 128 groups in each campaign?

| Campaign | Original | Parent | Child |
| --- | ---: | ---: | ---: |
| 1 | 2,077.734375 | 2,077.734375 | 1,759.453125 |
| 2 | 2,077.734375 | 1,759.453125 | 1,441.1875 |
| 3 | 2,077.734375 | 1,441.1875 | 1,122.9375 |

For each of the nine budgets, dropping even 1/128 credit failed replay in all 128 groups. The third child uses **45.95% fewer credits** under this hypothetical accounting arrangement. That saving belongs to the previously trained methods. No new P8 training or P11 comparison occurred. Credits measure the registered measurement and setup allowance. They do not measure runtime, money or general intelligence.

## Claim boundary

The class questions implement selected mathematical properties. The ledger keeps each original mathematical clause, proposed realization, limitations and falsifier available for comparison. The property chosen for a given class can be challenged or replaced. A nonconstant test is insufficient to prove that the selected property captures the entire source meaning. The current system still depends on explicit evidence for the natural-language obligations. No additional physical, biological or cognitive mechanism received independent target validation in this run.

The interpreter operates in the existing local workspace and uses its journal. It has no authority to revise the evaluator or promote a successor. It has not demonstrated invention of its own grounding laws, sustained autonomous improvement on unfamiliar environments or broadly superhuman performance. [P11 remains open](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p11/RESULTS.md).

## Reproduce from the repository root

~~~powershell
python -IB 07_Workspace/translator/proof.py
python -IB 07_Workspace/translator/audit.py
python -IB 07_Workspace/verification/plan/check_plan.py
python -B 04_Reproduction/verify_release.py
~~~

The first two commands require only the Python standard library and the checkout. They recompute the ledger and evidence and compare bytes to the committed results. Use the [workspace environment](../CONNECTIONS.md) for the application regressions.

~~~powershell
Set-Location 07_Workspace
python -B -X utf8 -m unittest discover -s tests -v
python -B -X utf8 tests/phases_browser.py
~~~

The browser check drives the workspace at 1,360 and 390 pixels. It inspects a class, runs a policy, checks new readings, reopens the original, removes information, and runs the retrospective calculation.
