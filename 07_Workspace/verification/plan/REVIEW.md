# EIC engineering plan review

[Program](../../../ENGINEERING_PLAN.md) · [Work orders](../../ENGINEERING_BACKLOG.md) · [Invention design](../../INVENTION.md) · [Independent tests](ACCEPTANCE.md) · [Domain assignments](../../DOMAIN_PLAN.md)

## The 100-point target

The prior assessment was 60/100. These are the same six categories and weights. A **design point** measures whether the plan specifies how to build and challenge a capability. Qualification of EIC requires actual runs. Scientific success, broad superiority and historical priority each need separate evidence.

| Category | Prior assessment | Points available | What closes the design gap |
| --- | --- | --- | --- |
| Capability progression and dependencies | 13 | 15 | A prerequisite graph with handoffs, release consequences and an observable failure path. |
| Independent testing and verification | 16 | 20 | Custody, matched controls, invalid-trial rules, power, full cost and independent replay. |
| Generalization across domains | 10 | 15 | Typed mappings with negative targets, explicit limits and independent reuse comparisons. |
| Autonomous invention of reasoning methods | 8 | 20 | Autonomous question formation, experiment choice, representation construction and executable rule induction. |
| Recursive self-improvement | 6 | 20 | Causal diagnosis, editable learning graph, learning-rule induction and successive reset-controlled tests. |
| Independent confirmation of success | 7 | 10 | Falsifiable replication, expert comparison, clean operation and priority review. |
| Total | 60 | 100 | All 20 questions below have a proposed mechanism and an acceptance check. |

### How to score it independently

Give each question one point for each of five items an implementer can identify from the linked material. Record the supporting section or a missing requirement for each item. Award zero for an unspecified item. No partial points within an item.

1. A named owner and the inputs or prerequisites.
2. The mechanism or sequence of engineering actions.
3. A concrete output another party can inspect.
4. A falsifying comparison or negative case and a decision rule.
5. A disposition for failure, uncertainty or reversal.

Assign two reviewers who did not write the plan. Have them score separately, compare missing evidence and publish both scores plus a reconciled record. Resolve a disagreement through a written technical finding. Until resolved, use the lower item score. A missing independent reviewer leaves the independent score open. A 100 requires every item. A reviewer can withhold credit for an unimplementable or circular test even if its heading exists.

| ID | Design question worth five points | Evidence to examine | Reason to withhold credit |
| --- | --- | --- | --- |
| D1 | Is the starting capability actually measured? | [P0 and baseline evidence](../../../ENGINEERING_PLAN.md#p0--establish-the-starting-line), 00A | Missing source identity or a claimed gain inferred from the aggregate alone |
| D2 | Can each work order be implemented from a known predecessor? | [Work orders](../../ENGINEERING_BACKLOG.md#work-orders-through-release), [bindings](bindings.csv) | Missing input, undefined output, circular prerequisite or unsupported ontology ID |
| D3 | Can a bad version lose authority without corrupting prior results? | [Capability decisions](../../../ENGINEERING_PLAN.md#how-a-capability-is-earned), T62 and T73 | A stale worker can restore a withdrawn claim |
| V1 | Can independent reviewers own the decisive test? | [Outside team](ACCEPTANCE.md#what-the-outside-team-controls), 00B and 01B | Builders share answer keys, grading authority or candidate selection after scoring |
| V2 | Can the scorer detect a fabricated win? | [Entry checks](ACCEPTANCE.md#before-any-score-counts), 01A and 01E | Invalid rivals become ordinary losses or a planted defect escapes detection |
| V3 | Is evidence strong enough for the declared advantage? | [Statistical decision](ACCEPTANCE.md#statistical-decision), 01F | No practical margin, independent unit, sample calculation, retry allowance or correction |
| V4 | Can a reviewer attribute the gain to one change? | [Removal rule](ACCEPTANCE.md#statistical-decision), T44, T52 and T72 | Unmatched compute, unknown prior exposure or a disabled component still doing work |
| G1 | Does translation preserve meaning and reject a deceptive match? | [Target testing](ACCEPTANCE.md#p5), T51 | Similar labels authorize use after a dependency changes |
| G2 | Can observed transfer be separated from history and retrieval? | [P5 arms](ACCEPTANCE.md#p5), T52 | Random splits leak a mechanism or the no-retrieval arm has a smaller budget |
| G3 | Does every domain have an outcome, reference and failure rule? | [All 30 assignments](../../DOMAIN_PLAN.md#counting-progress), P8 | One profile hides a loss elsewhere or an ineligible baseline scores zero |
| I1 | Can EIC discover which question to ask? | [P4.1](../../INVENTION.md#p41--find-the-question), T41 | An engineer supplies the missing variable or a noise-only world earns discovery credit |
| I2 | Can EIC decide when evidence is worth acquiring? | [P4.2](../../INVENTION.md#p42--decide-what-to-learn), T42 | Probe prices, no-action controls and denied observations have no effect on behavior |
| I3 | Can EIC construct a new representation and justify the claim? | [P4.3](../../INVENTION.md#p43--construct-a-distinction-the-old-representation-loses), T43 | One failed search is the only evidence of an expressive limitation |
| I4 | Can a discovered method create new methods? | [P4.4](../../INVENTION.md#p44--invent-and-verify-a-procedure), T44 | A renamed expression, answer table or unused grammar rule qualifies |
| L1 | Can EIC isolate and correct a cause? | [P6 tests](ACCEPTANCE.md#p6), T61 and T62 | A sham edit succeeds or repair breaks clean controls |
| L2 | Can EIC alter how it learns without changing its exam? | [P7.1](../../INVENTION.md#p71--make-a-learning-process-an-editable-object), T71 | The candidate can relax constraints or adjust the scoring function |
| L3 | Can EIC derive an update from competing learning trajectories? | [P7.2](../../INVENTION.md#p72--learn-a-better-learning-rule), T72 | Access to future values, inherited answers or engineer-written edits explains the benefit |
| L4 | Can an improved learner produce an improved successor? | [P7 tests](ACCEPTANCE.md#p7), T73 | Memory reset, full cost, restoration or later generations erase the advantage |
| C1 | Can independent groups confirm unfamiliar work and discoveries? | [P9–P10](../../../ENGINEERING_PLAN.md#p9--solve-unfamiliar-work-from-a-goal), [work orders](../../ENGINEERING_BACKLOG.md#work-orders-through-release) | Reusing public tasks or rediscovering an existing method earns originality credit |
| C2 | Can independent groups verify superiority, operation and any priority claim? | [P11–P12](../../../ENGINEERING_PLAN.md#p11--test-for-broadly-superhuman-performance), [success](../../../ENGINEERING_PLAN.md#success) | Missing expert teams, unsupported priority, failed independent installation or concealed negative results |

## Verify the design references

The profile uses 66 BCSO classes, 22 BCSOR relations, 48 constraints and 10 predicates. Of 31 directed connections, 17 are also present in the [development graph](../../../08_BCSO_Class_Baseline/graph/bcso_graph.json). The remaining 14 are [proposed profile connections](proposed_edges.csv) with positive and negative checks. Presence in the graph establishes a recorded association. Runtime enforcement and target applicability require additional tests.

From the repository root, run `python -B 07_Workspace/verification/plan/check_plan.py`. It checks the canonical manifest, ID resolution, directed edges against the declared local profile, work order dependencies, architecture and operation references, test links, rubric weights, document links and domain coverage. It does not run the learner, validate causal claims, assign quality points or certify the independence of any examiner.

Each row in [bindings.csv](bindings.csv) is a proposed implementation obligation. `requires` lists prerequisite work. `requirements` refers to [the 112-page architecture register](../continuum/traceability.csv). `operations` refers to the [60 operations](../../bridge/kit/operations.csv). `classes`, `directed_edges`, `constraints` and `predicates` use the [canonical RC-3.0 tables](../../../08_BCSO_Class_Baseline/release/RC-3.0/RELEASE_NOTES.md). Each edge has the form `subject>relation>object` with the first reading of the relation. The local profile permits only listed directions. The remaining fields identify the handoff, independent test and disposition. These are design mappings. A machine-resolvable ID cannot establish that a runtime enforces it.
