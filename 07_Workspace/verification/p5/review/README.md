# Independent P5 grading decision

**PASS for the corrected offline release `362aabb0eda6a0c43d9cc77b6d6f6450f3071a12`.** This decision covers the bounded two-stage instrument and 12 registered service models. The initial release `530d74d576a3181dbbeaaa6957083b2b0dfd8307` passed the service comparisons but failed an input check. The correction passed all mapping and persistence checks. Its application to retired observations is a replay. Only the initial submission used unseen assessment data.

An AI examiner wrote set B and independently implemented scoring and the competent control. The examiner and other AI reviewers shared computing infrastructure. A separate custodian held the assessment draws. This decision provides engineering evidence within the registered design. It supplies no human certification, field validation, or evidence of fully general transfer.

## Outcomes

There were 1,152 independent lineages and 50,688 distinct graph inputs after normalizing intentional pair reversals. Each policy made 9,216 decisions. The full, restored and independent conventional methods each incurred zero excess cost. Their tie supports competence. It gives no evidence of a quality advantage over the conventional solver.

| Variant | Wrong decisions |
| --- | ---: |
| Full, restored, independent conventional | 0 each |
| Direct reuse without polarity adaptation | 3,484 |
| Tentative fresh empirical search | 4,537 |
| Reset, no retrieval, no promotion, substitute, no selector, no reader, prior | 4,608 each |

All 156 directional checks passed across the entire registered roster. The simultaneous intervals used ranks 29 and 68 of 96 lineage means and M = 512. For strict gains over 0.10 native cost units per decision, the weakest comparison was 91 of 96 against fresh search in D18. Removal and restoration passed both the registered comparisons and the practical tolerances. No lineage had negative transfer by the full system. Complete costs in [scores.json](evidence/assessment/scores.json) are in each family's own units. The oracle cost cancels from every paired difference. Each set's costs file gives the oracle needed to reconstruct excess costs.

| Set | Excluded largest normalized median gain over reset | Other families passing |
| --- | --- | --- |
| A | D22 | D05, D14, D29 |
| B | D06 | D18, D20, D28 |
| C | D13 | D09, D23, D25 |

## Discrepancies and controls

1. The original strict checker stopped at A/D05/14/fresh because the two tentative body choices were identical. The frozen plan explicitly allowed a tentative empirical guess for fresh search. The exception in [registered.py](registered.py) admits only such guesses when marked untrusted, TM1 and unknown. It preserves every issued action and the [original checker](p5_grade.py). Independent replay verified 228 repeated tentative choices, with 72 in A, 76 in B, and 80 in C. None was trusted. [Sensitivity tests](evidence/assessment/sensitivity.json) also pass after replacing all flagged choices with the prior or giving the rival perfect outcomes there. Even the latter leaves 71 or more strict wins in every family. Fresh ranking used fit errors first and total errors including validation to break ties.
2. The first build passed 219/220 [mapping checks](evidence/diagnostic.json) and 19/19 restart, revocation, stale-write and restoration checks. It accepted a duplicate **unused** library body. It passed 320/512 [supplemental tests](evidence/original-duplicates.json), failing when an unused body was duplicated in the global pool or either stage pool. The corrected build passed [220/220 and 19/19](evidence/amended.json) and [512/512](evidence/amended-duplicates.json). Both versions rejected duplicated matching bodies. All official pools contained distinct proposals. This malformed-input defect is separate from choosing a candidate twice in the tentative control.
3. The [resource audit](evidence/audit.json) reconstructed the 12 P4 bodies, source lineage and evidence hashes, 3,981,312 calibration executions, every reported fit check and proposal selection, and the worker request and response seals for all 66 workers. Reported CPU, resident memory, input, output and execution counts were within limits. These are receipt checks, with no independent hardware monitor. The original preparation clock measured elapsed time only. Original preparation CPU remains unknown. A later replay measurement cannot recover that historical quantity.
4. The full method used 442,368 calibration calls and 18,432 test executions over all three sets. The independently implemented [conventional solver](conventional.py) needed at most 106 of 384 calibration calls per group and 16 of 16 test executions. It receives only the public library and assessment inputs. It first eliminates inconsistent hypotheses on 12 fit examples and validates survivors on four held-back examples. The separate examiner replays both banks outside the learner budget. No claim of efficiency superiority follows.

## Reproduce

Use the workspace Python 3.14 environment with the two named commits available in local Git. From the checkout root, replace the script location in this command with the published grader location if necessary.

```
python -I -B 07_Workspace/verification/p5/review/verify.py 07_Workspace/verification/p5
```

The verifier uses temporary archives, rebuilds the public B pilot, runs the three author validators, checks the initial strict refusal, replays scoring, executes the challenges in separate processes, and verifies the 16 evidence files byte for byte. It needs no live service. The code and receipt hashes are in [sha256.json](sha256.json). The original checker, statistics, P4 interpreter and conventional solver were locked before viewing retired decisions. The registration reconciliation, supplemental duplicate probes and receipt audit are separately identified post-submission work.

For scoring alone, use `python -I -B registered.py PATH_TO_P5 EMPTY_OUTPUT_DIRECTORY` from the grader directory. Its required inputs are the three released author and result subdirectories. For a freestanding reference run, use `python -I -B conventional.py INPUT_JSON OUTPUT_JSON COUNTERS_JSON`.
