# P11 remains open

**[Later standalone trial and repair](decisions/RESULTS.md)** — EIC subsequently tackled 14 two-stage finite decision projects without a model. This page preserves the separate, earlier assisted trial and its scores.

**EIC tied all three digital comparisons in every area.** [Alpha](alpha/review/README.md) and [Beta](beta/review/DECISION.md) separately graded both suites and agreed on all 196 decisions. Both vetoed advancement. They later agreed on 42 additional decisions about local search. These are judgments on multiple submissions to the same problems.

[Open the workspace guide](WORKSPACE.md) · [Engineering criteria](../../../ENGINEERING_PLAN.md#p11--test-for-broadly-superhuman-performance) · [Registration](REGISTRATION.md) · [Run card](RUN_CARD.md) · [Every outcome and missing comparison](scores.json)

## Who did the work

Each reviewer wrote one programming-by-example assignment and one written assignment per area after commit `5deba53` froze the candidate. Each committed questions, scoring checks and hidden answers before releasing the prompts. We sealed anonymized submissions before grading. After both reviewers locked their judgments, we opened the labels. All tasks count.

| Accepted deliveries | A programs | A written | B programs | B written |
| --- | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 7/7 | 7/7 | 7/7 | 7/7 |
| GPT-6.2 Astra | 7/7 | 7/7 | 7/7 | 7/7 |
| AI panel | 7/7 | 7/7 | 7/7 | 7/7 |
| EIC model draft | 7/7 | 7/7 | 6/7 | 7/7 |
| EIC with model and checks | 7/7 | 7/7 | 7/7 | 7/7 |
| Earlier local search | 1/7 | 0/7 | 1/7 | 0/7 |
| Learned local search | 1/7 | 0/7 | 1/7 | 0/7 |

The direct sessions requested `gpt-6.3-astra` and `gpt-6.2-astra`. A third session reconciled their drafts for the AI panel. EIC separately requested the first model, then applied local checks and optional model critique. All fourteen written answers came from that model. All fourteen submitted programs kept the model's original expression. Standalone EIC received numerical examples and abstained on all written assignments.

**One real correction.** On [B03](runs/B/structured.json) the proposal and critique both listed 22. Executing the proposed program produced 27. EIC recomputed the output before delivery. The example shows the benefit of ordinary checking. Removing the learned ranking leaves this correction intact.

| Area | Written A and B assignments | Assisted EIC | Each direct model | AI panel | Local learned programs |
| --- | --- | ---: | ---: | ---: | ---: |
| Scientific inference | Matched print trials and photometry | 4/4 | 4/4 | 4/4 | 0/2 |
| Engineering design | Plate layout and rack design | 4/4 | 4/4 | 4/4 | 0/2 |
| Planning | Production schedules | 4/4 | 4/4 | 4/4 | 1/2 |
| Software construction | Validator and streaming transducer | 4/4 | 4/4 | 4/4 | 0/2 |
| Quantitative reasoning | Allocation and stopping policies | 4/4 | 4/4 | 4/4 | 1/2 |
| Learning unfamiliar systems | Ribbon machine and chime sequencer | 4/4 | 4/4 | 4/4 | 0/2 |
| Long-horizon research | Retrospective comet and archive studies | 4/4 | 4/4 | 4/4 | 0/2 |

The area totals describe four assignments across two suites and two tracks. Each comparison stays separate in the [decision matrix](scores.json). The local column counts only the programs. Inspect [suite A](runs/A/questions.json) and [suite B](runs/B/questions.json). Short retrospective studies leave sustained research execution untested.

## What EIC learned on its own

Engineers supplied the interpreter, search operations, experimental controls and retention rules. EIC generated practice, composed and selected priorities, tested them on fresh data, selected retry procedures and kept or rejected changes. These procedures never receive reviewer keys, model drafts, domain labels or competing answers. The verifier handles model drafts separately. The learning studies address bounded integer programs.

1. **Rank partial programs.** EIC generated 26 [ranking alternatives](policy.json). On 160 new practice tasks it improved from 39 to 49 correct, gaining 16 and losing six. On the original blinded problems it recovered A05 but lost A04. Both local versions solved B03. The learned answer on B06 fit every training example and all nine queries but failed 11 of 128 private checks.
2. **Retry failures.** EIC searched [325 schedules](RECOVERY.md). On 320 new practice tasks its chosen schedule improved from 79 to 96 with no loss against a single narrow search. A wider single search solved 99. The schedule remains reversible.
3. **Keep useful intermediate calculations.** EIC taught itself which partial steps of random programs survived its search. The learned mix kept 244 of 384 useful steps, up from 182. On 96 new practice tasks it solved 51, versus 42 for the same search limits with the earlier ranking and 38 for the original engine. It lost one of the 42. [Alpha](alpha/followup/README.md) and [Beta](beta/followup/README.md) independently tested seven additional structured problems each, with 160 private probes per problem. The learned mix rose from 1 to 4 correct on A and fell from 2 to 1 on B. Both reviewers rejected automatic adoption. [All 42 outcomes](transfer_scores.json) remain available.
4. **Preserve earlier answers.** EIC learned a [retry after abstention](GUARD.md) and tested it on 128 new tasks. It raised 46 correct to 54, preserving every initial success. It introduced 15 errors. The simpler retry solved 52 and added 12 errors. EIC [rejected its change](guard_result.json).
5. **Decide when to abstain.** EIC retired those 128 cases for training, tested [ten agreement rules](agreement_proposal.json) and picked two searches that must agree on every output. It fixed that choice in `86ee4f0` before evaluating [192 fresh tasks](agreement_result.json).

| Last experiment | Correct | Wrong | Withheld | Vector operations |
| --- | ---: | ---: | ---: | ---: |
| First search | 73 | 48 | 71 | 49,521,710 |
| Accept the most common answer unless tied | 84 | 64 | 44 | 107,843,870 |
| Require both searches to agree | 76 | 48 | 68 | 107,843,870 |

**EIC retained the agreement rule as an option.** At equal retry work, it avoided 16 errors and declined eight additional correct answers relative to the less restrictive vote. It recovered three of the first search's 71 abstentions, with zero new errors on this batch. The 48 wrong initial answers remain. The two searches share an engine and can agree on the same mistake. This is a [predefined local trade-off](AGREEMENT.md). The default is unchanged. No later result replaces an earlier score.

[Alpha's signed audit](alpha/retry/README.md) repeated both confirmation runs and checked all three additional programs. [Beta's signed audit](beta/retry/README.md) repeated both design stages and verified the acceptance decisions. Both accepted the limited retry result and upheld the P11 vetoes. The Git commits used to freeze each experiment were unsigned. The separate reviewer signatures bind the files they audited.

## Why P11 stays open

- Each of 84 observed deadline comparisons was a tie. The remaining 140 of 224 lack human expert results or a matched total-cost condition. The owner authorized AI reviewers and a digital counterpart. The AI panel shared both direct drafts. No human expert team participated. No outreach or separately billed inference was used.
- All 19 subscription sessions returned within the common 360-second bundle limit. [Time and usage records](alpha/review/audit.json) include the dependencies of each submission. Staging, training and review time are separate. Token counts cannot establish full cost. The two available models share a provider. Server weights and coverage of other leading systems remain unverified.
- Each cell has one deliberately authored task. Related templates recur across suites, including layout capacity and serpentine indexing. Private examples validate a single program. They cannot increase the independent sample size. The simultaneous 95% bounds span the full range of paired differences, from −1 to 1. No comparison clears the provisional margin of 0.10.
- The two reviewers worked separately on a shared host and platform. Signatures verify their records under local keys. Neither external custody nor trusted timestamps were established. The local abstentions made the numerical arms recognizable as a group.
- The original branch search sometimes checked more than its intended 80 pairs. B03 recorded 92 and 94. The original records are preserved. The new engine checks the cap before each attempt. Vector operations measure one component of work and exclude ranking and overhead.

Passing P11 still requires harder fresh assignments that distinguish strong entrants, independently qualified competitors including expert teams, practical margins, matched total costs, adequate independent samples, sustained research execution and replicated wins in **each** area. P12 remains blocked.

## Reproduce the evidence

Use a full Git checkout and Python 3.14 with [the research dependencies](../../requirements-research.txt). From the repository root run

```powershell
python -IB 07_Workspace/verification/verify_learning.py --phases 11
```

For the shorter replay use `python -IB 07_Workspace/verification/p11/replay.py --quick`. It verifies the frozen Git files, checks both signed review packages for each blinded study, regenerates reviewer checks, reconstructs all deliveries and runs the local methods on both extra suites. Full replay also retrains all policies and regenerates the synthetic experiments. Both modes use recorded model outputs offline. Neither issues new model requests. A successful replay confirms the recorded outcome, including the vetoes.
