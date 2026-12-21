# P11 decision on standalone EIC

**The competitive test is closed. P11 stays open.** The frozen standalone system completed 13 of 14 two-stage projects. Both subscription models and their AI panel completed 14. The independent reviewers agreed on all 196 stage judgments and all 98 project judgments. One refusal cost EIC the unfamiliar-system project on suite A. There were no wins against any digital rival.

[Decision workspace](WORKSPACE.md) · [Original P11 attempt](../RESULTS.md) · [Registered comparison](REGISTRATION.md) · [Written contract](CONTRACT.md) · [All 112 comparisons](results.json)

## What EIC did

EIC read the operative requirements, built a calculation over the variables in each sentence, chose an order, counted feasible assignments and reconstructed an optimal witness. It had to return three exact numbers and an assignment, then solve the problem again when the reviewer added evidence. Any wrong number, invalid assignment or abstention failed the entire project. The second stage was withheld until the first submissions were sealed.

The engineers provided the language, exact calculation machinery and learning procedure. EIC composed and selected its ranking from 57 alternatives, decided how to order each project, and reused unchanged intermediate results. No model draft, area name, reviewer answer, case identifier or grading feedback entered its reasoning. Only the explicitly stated mathematical requirements are binding. This is a new class of controlled written projects. The 2/14 score in the earlier integer induction trial remains on record. The two scores measure different abilities.

| Area | Assignment A | Assignment B | Standalone EIC | Each direct model | AI panel |
| --- | --- | --- | ---: | ---: | ---: |
| Scientific inference | Recover surface elevations | Infer motion from exposures | 2/2 | 2/2 | 2/2 |
| Engineering design | Select fountain flows | Design an acoustic screen | 2/2 | 2/2 | 2/2 |
| Planning | Schedule workshops | Staff a museum | 2/2 | 2/2 | 2/2 |
| Software construction | Place live buffers | Construct a renderer program | 2/2 | 2/2 | 2/2 |
| Quantitative reasoning | Recover missing counts | Recover two rows of digits | 2/2 | 2/2 | 2/2 |
| Learning unfamiliar systems | Infer a color machine | Learn a dial | 1/2 | 2/2 | 2/2 |
| Long-horizon research | Schedule a sky survey | Plan an astronomy archive study | 2/2 | 2/2 | 2/2 |

Each cell describes two assignments. Each suite has only one assignment per area. Planning a long investigation tests a narrow part of sustained research.

## Where the engineering helped

[Training](learn.json) used 96 randomly generated graphs. EIC selected a ranking that combines the domain sizes of neighboring variables with the size of new connections created by eliminating a choice. It froze the expression in `22128f2` before [testing 240 more graphs](validate.json).

| Method | Projected entries | Improvements over minimum fill | Regressions |
| --- | ---: | ---: | ---: |
| Minimum fill | 2,029,851 | 0 | 0 |
| Learned ranking alone | 1,660,464 | 216 | 18 |
| Cheaper of two standard plans | 1,898,851 | 100 | 0 |
| Cheaper of minimum fill and the learned plan | 1,648,147 | 216 | 0 |

EIC retained the last method. It reduced projected entries by 13.2% compared with two standard plans. In the actual trial, following the listed order solved 4 of 14 projects. Minimum fill, the learned planner and the planner with reuse all solved 13. The learned method did not improve the completion rate over minimum fill. Reuse avoided 1,512,768 of 15,712,431 entries on the changed stages, about 9.6%. These counts exclude planning and verification.

## Elapsed seconds per seven-project bundle

| Stage | EIC | GPT-6.3 Astra | GPT-6.2 Astra | AI panel |
| --- | ---: | ---: | ---: | ---: |
| A initial | 0.725 | 89.980 | 84.264 | 177.030 |
| A change | 0.678 | 87.698 | 94.095 | 120.460 |
| B initial | 0.670 | 91.890 | 53.468 | 176.004 |
| B change | 0.693 | 93.072 | 64.061 | 181.684 |

The [run card](RUN.md) used a 360-second limit. The reported EIC times include the preceding three local controls and include the A06 refusals. The model times include session startup and network latency. The panel used both direct drafts and a third subscription session. Setup, training and evaluation labor are outside the clocks. The 12 model sessions used the existing subscription. Neither monetary parity nor independently attested model versions are established.

## The separate capacity repair

In A06 the smallest plan EIC found needed a table with 3.2 million entries, twice its limit. Five additional requirements followed the initial problem. The solver declined both stages. The [new method](../../../bridge/continuum/finite/sparse.py) discards incompatible partial choices and streams large joins through smaller batches. It estimates the size of each possible next join and decides which one to perform. No rule refers to this task, its numbers or its solution. When the original method can answer, its answer stands unchanged.

The team froze the [repair and decision rule](CAPACITY.md) in `9176dd8`. Reviewers generated new inputs after the freeze and independently checked both local methods.

| Two-stage projects | Original | Repaired |
| --- | ---: | ---: |
| Retired competition cases | 13/14 | 14/14 |
| Fresh variants covering seven areas | 13/14 | 14/14 |
| New stress problems | 0/2 | 2/2 |

The repair recovered A06, C06, C08 and D08. On the original color machine the correct feasible count fell from 65,552 to 449 after new observations. All eight additional stage answers passed. No earlier success changed. C08 required 11,626,053 of 12 million permitted key probes on its first stage. Capacity remains a real limitation.

[Alpha](alpha/transfer/decision.md) and [Beta](beta/transfer/DECISION.md) approved the fallback for this language. The [retention record](capacity_result.json) includes every stage. All 14 variants had different initial goals. Six Beta updates repeated the same wording on changed inputs. The follow-up used no competing model or human submissions. Its 16 fresh projects test the repair and cannot supply head-to-head wins.

## Why the phase remains open

The [plan](../../../../ENGINEERING_PLAN.md#p11--test-for-broadly-superhuman-performance) requires a useful advantage in each area and a second independent replication. Of 112 registered comparisons, 42 had digital deadline results with 39 ties, three losses and zero wins. Another 56 lack total costs and 14 lack a human expert deadline result. No human team was recruited and no paid inquiry was made. Both AI reviewers worked separately on shared infrastructure. The panel shared the direct model outputs.

The provisional threshold is a ten-percentage-point advantage. The simultaneous 95% intervals span −1 to 1 at one deliberately authored project per cell. Even if independently sampled, the registered bound would require at least 21 perfect paired wins per cell to clear that threshold. This mathematical minimum is not a study size recommendation. It assumes every project beats its rival. Replicated variants of one problem cannot create new independent evidence.

**Release decision** — Keep the decision tool local. P12 remains blocked pending genuine comparative wins, expert participation, matched time and total costs, domain-approved margins, sufficient independent projects and evidence of sustained research.

## Reproduce this decision

[Alpha's original decision](alpha/review/decision.md) and [Beta's original decision](beta/review/DECISION.md) bind the two signed grade sets to the same sealed answers and times. Each has veto authority. The reviewers are AI assignments under one account. Separate signatures authenticate their records, with no institutional custody or independently trusted clock.

From a full checkout with Python 3.14 and the [research dependencies](../../../requirements-research.txt), run

```powershell
python -IB 07_Workspace/verification/p11/decisions/replay.py
```

The replay checks frozen files, signatures and initial commitments, regenerates the learning results and recomputes decisions, revisions and grade records. Recorded model responses are verified offline. No new inference is requested. Append `--require-pass` to use the result as a release check. Exit 2 means the evidence reproduced but P11 did not qualify. An integrity or reproduction error interrupts the check. The retrospective and current experiments run together under `python -IB 07_Workspace/verification/verify_learning.py --phases 11`.
