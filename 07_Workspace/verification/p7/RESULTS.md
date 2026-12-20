# P7 · Three successive improvements in how EIC learns

**Passed within the registered study.** The [task custodian](custody/WITNESS.md) and [independent grader](review/README.md) each approved all three children. The first three submissions closed the sequence. Each child used its own development observations to propose the next change. Nobody selected a winning edit, altered the learner or supplied a solution during the scored sequence.

[Registered design](README.md) · [Frozen code](https://github.com/vitalnoteai/endogenous-intelligence-continuum/tree/9e545aff820a5fb1c5e4d57e56b0a8a156f896de/07_Workspace/verification/p7) · [Service equations](author/PROTOCOL.md) · [Try a learning rule](WORKSPACE.md)

## What changed

The original learner needed all twelve fields to match before reusing a measurement. It encountered the same underlying request in different forms and kept paying to learn the same answer. EIC tried dropping or restoring fields and testing different orders for its questions. It could keep the parent if no change worked. The accepted path gradually allowed it to answer more cases from a single observation.

The measured edits below use one-based column numbers, as shown in the workspace. Their saved JSON counts from zero. Each change was derived from fresh data, sealed and tested before the next step.

| Child | EIC's change to the parent | Alternatives tested | Development work | Cumulative charge per task |
| --- | --- | ---: | ---: | ---: |
| [1](results/1/seal.json) | Ignore column 7. Ask first about the largest groups of similar rows. | 12 | 3,549 | 10 |
| [2](results/2/seal.json) | Also ignore column 12. Keep the query order rule. | 10 | 3,375 | 19 |
| [3](results/3/seal.json) | Also ignore column 1. Keep the query order rule. | 12 | 3,549 | 28 |

After closure, the custodian's code confirmed that all three fields could change without changing the underlying request. Each task still required the learner to observe which option was cheaper. The evaluation covered 384 new tasks per generation, each with 3,072 rows. Rows within a task are dependent. The independent evidence is 1,152 tasks.

## Learning cost and outcome

The target was a 10% reduction in the starting excess cost at two consecutive checkpoints. Every parent, original and child reached it in all three families. The table gives median **paired** credit savings against the immediate parent. Credits charge training, failed alternatives and new measurements. They do not measure elapsed time.

| Generation | Computing energy | Port turnaround | Procurement |
| --- | ---: | ---: | ---: |
| [1](review/evidence/1.review.json) | 45.14% | 44.59% | 45.79% |
| [2](review/evidence/2.review.json) | 41.03% | 39.02% | 40.48% |
| [3](review/evidence/3.review.json) | 29.17% | 25.93% | 22.90% |
| Third generation's simultaneous lower bound | 23.81% | 20.00% | 16.67% |

The required lower bound was greater than 10%. Seven third-generation tasks reached the target later than the parent and eleven tied. One second-generation task tied. Every child had lower final excess cost than its parent on every task at the common 512-credit limit.

### Last generation on the same new cases

| Service | Median credits, original → last | Paired median saving | Mean excess cost per decision, original → parent → last |
| --- | ---: | ---: | ---: |
| Computing energy | 318 → 76 | 75.93% | 14.255 → 7.332 → 0.701 watt-minutes |
| Port turnaround | 320 → 76 | 76.63% | 10.395 → 5.373 → 0.516 minutes |
| Procurement | 316 → 80 | 74.86% | 15.042 → 7.714 → 0.718 cents |

Savings are calculated within each paired task and summarized by the median. Dividing the two column medians can give a different number. Lower excess cost means the chosen service came closer to the cheapest feasible option.

## Evidence and limits

* All 360 statistical comparisons passed. Each learner started with the same initial behavior. Clearing task memory, resetting the prior and exchanging prior counts preserved the advantage. Disabling updates kept the initial predictions, removing the edit recovered the parent's schedule and restoring it reproduced the child. The prior counts happened to balance. An unbalanced check demonstrated that the prior can affect behavior.
* The expanded-search control had the same schedule as the parent on every task. The ancestor started with unique rows, and later parents already used the expanded ordering. Only the first generation showed an additional effect of changing the ordering. The repeated benefit here came from sharing evidence across more rows.
* The independent grader checked 3,172 permitted transitions and inverses, 317 boundary cases and the earlier P1–P6 capabilities on three new regression panels. The protected interfaces retained their behavior. The 45 candidate workers recorded 34.69 CPU seconds in total and a maximum resident set of 70,972 KiB. The external examiners and host work are outside those CPU figures.
* The [second custody record](custody/2/RETIRED.json) flagged a source discrepancy. The outer logger reused a variable and compared source files to the previous results. The [custody reconciliation](custody/2/RECONCILIATION.json) and [independent check](review/evidence/reconciliation.json) matched the original source commitments, prior decisions, outputs and worker receipts. The custodian corrected the external logging guard before the third run. The trial and learner remained frozen. No attempt was repeated.
* The three service laws differ, but all share the same distinction between meaningful customer traits and presentation changes. The engineer supplied an editable grouping language, alternative query priorities, comparison criteria and resource prices. Earlier practice failures informed those choices. The learner discovered useful edits within that language. This study leaves arbitrary new reasoning languages, changing field meanings, sustained improvement across all thirty domains and real-world performance unproven. Both reviewers were AI agents on shared infrastructure.

## Reproduce

From the repository root, use the documented [workspace environment](../../CONNECTIONS.md), Python 3.14.3 and local Git history including the frozen commits. Run `python -IB 07_Workspace/verification/verify_learning.py --phases 7` to reproduce the proposals, all 129 checkpoints under 14 conditions, the independent custody record and the grader's votes. Omit the phase selector to include P5 and P6. Use `python -IB 07_Workspace/verification/verify_milestones.py` for P1 through P4.

The [first](results/1/records.json.gz), [second](results/2/records.json.gz) and [third](results/3/records.json.gz) compressed records contain the complete curves. The released seeds are retired. Replaying them does not qualify as a new trial.
