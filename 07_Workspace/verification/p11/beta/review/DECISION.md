# Beta decision on the original P11 comparison

**I veto advancing P11.** Under the observed deadline, EIC with model assistance tied both direct systems and the AI panel on every assignment in both suites. It exceeded none of them. A human expert comparison and a total-cost comparison are missing. The one-lineage cells cannot support the registered statistical decision.

I accept the following narrow engineering evidence for revision `5deba5343adf04d87201cfe639c4f4cbbc91b307`. Signed blind judgments were complete before I inspected the labels, candidate source, training record or unblinded timing. I compared Alpha's signed decisions directly. The two assessments agree on all 196 binary judgments. No task was removed. The number of judgments includes related arms and multiple scores on one task.

## Complete deliveries

The first and second direct systems requested `gpt-6.3-astra` and `gpt-6.2-astra`. The three-session panel combines their existing drafts with a synthesis session. The EIC draft is a different call requesting the first model. The full EIC run uses that draft, local checks and optional model critique. The local arms have no model. A row is seven assignments.

| Suite and track | First | Second | AI panel | EIC draft | Assisted EIC | Local parent | Local learned |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A structured | 7 | 7 | 7 | 7 | 7 | 1 | 1 |
| A written | 7 | 7 | 7 | 7 | 7 | 0 | 0 |
| B structured | 7 | 7 | 7 | 6 | 7 | 1 | 1 |
| B written | 7 | 7 | 7 | 7 | 7 | 0 | 0 |

The following area checks apply separately on both tracks. A slash separates Alpha and Beta. The two local columns refer to structured cases. Both local arms abstained on all written goals. The assisted and comparison columns cover **each** track separately. The draft passed each written task.

| Area | Assisted EIC | Each direct system and panel | Structured draft | Local parent | Local learned |
| --- | --- | --- | --- | --- | --- |
| Scientific inference | 1/1 | 1/1 | 1/1 | 0/0 | 0/0 |
| Engineering design | 1/1 | 1/1 | 1/1 | 0/0 | 0/0 |
| Planning | 1/1 | 1/1 | 1/0 | 0/1 | 0/1 |
| Software construction | 1/1 | 1/1 | 1/1 | 1/0 | 0/0 |
| Quantitative reasoning | 1/1 | 1/1 | 1/1 | 0/0 | 1/0 |
| Learning unfamiliar systems | 1/1 | 1/1 | 1/1 | 0/0 | 0/0 |
| Long-horizon research | 1/1 | 1/1 | 1/1 | 0/0 | 0/0 |

### What changed

- **B03** was the sole change from EIC's draft. Its sixth query was [0,19,3,14,10]. The room closure ends at 24. Finishing a three-tick session requires 27. The draft and model review both returned 22 alongside a program computing 27. Local execution corrected the submitted list. The final program did not change. My independent evaluator reproduced every assisted structured answer by executing the original draft program without the learned ranking or second model. No program edits were needed. Every assisted written answer already appeared in its own initial draft.
- The learner searched over a builder-supplied grammar of rankings. It selected the maximum of exact match fraction and reciprocal tree size. Replaying training gave 12 to 22 successes on 64 development tasks and 39 to 49 on 160 new synthetic tasks. The retention batch had 16 gains and six losses. EIC selected a rule automatically. It did not supply evidence of a new causal diagnosis for all prior failures. The deployed search also used a wider second stage absent from the practice comparison.
- Blind local transfer yielded one recovery on A05 and one regression on A04. Both policies succeeded on B03. The learned policy's B02 solution matched all 32 examples, six of nine public test predictions and 51 of 128 private cases. Its B06 solution matched the training examples and all nine visible queries but only 117 of 128 private probes. B05 had a division-by-zero rejection in the last learned attempt. The registered prediction of more completed structured transfers failed. I veto credit for a net gain or a durable repair in these comparisons.
- I inspected the frozen practice, search, expression evaluator and revision logic after unblinding. They use general expression construction, data validation, evaluation and a fixed revision procedure. I found no exercise dispatch, examiner tables or hardcoded task solution there. The engineer provided the language, feature set, search strategy and consistency correction. I attribute rule selection to the learner and the written work to the requested model sessions. These attribution limits matter even when all submissions pass.

## Resources and independence

All 19 recorded model calls returned within the bundle clocks. The logs contain 610,207 input tokens and 30,693 output tokens across the calls, using the provider counts as recorded. Cached input is a reported subset. The aggregate is not a bill. Both local arms share the recorded end of their joint run. The following elapsed seconds are rounded to two decimals from the common bundle start, with model dependencies included.

| Bundle | First | Second | AI panel | Draft | Assisted | Local pair completed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A structured | 21.77 | 21.59 | 40.71 | 28.09 | 29.73 | 1.88 |
| A written | 75.29 | 65.68 | 97.54 | 58.85 | 121.59 | <0.01 |
| B structured | 27.36 | 27.34 | 46.15 | 24.90 | 50.79 | 2.08 |
| B written | 78.38 | 73.28 | 109.13 | 64.90 | 97.37 | <0.01 |

The same 360-second ceiling applied to each seven-task bundle. Common intake, loading, training and final serialization fall outside the recorded clocks. I verified prompt, timing and response reconstruction using the coordinator's offline replay and independently checked the receipt hashes, raw answer decoding, dependency order, clocks, arms and changes. Tool categories are counts. The records cannot prove file isolation, command contents or the identity of server weights. No human team, fully priced resource regime or exhaustively surveyed system roster is available.

Common local widths and round limits were used. Actual work differs. The parent expanded 782,740 and 779,440 vectors in A and B. The learned arm expanded 727,700 and 779,440. The recorded conditional checks also differ. On B03 the parent and learned logs give 92 and 94. The intended break at 80 in the implementation can be bypassed when an unsuccessful branch search continues before the break. Thus an exact cap of 80 cannot be claimed. The run card specified widths and rounds. No evidence was dropped. These observations preclude treating shared settings as measured cost parity.

The reviewers are separate AI assignments on the same host and provider. Keys, local clock records and directories do not establish external custody. Repeated null patterns make the two local slots recognizable as a class even before unblinding. I inspected only public Alpha prompts while reconstructing its references. I signed that reconstruction before reading its withheld reference material or submissions. Both blinded score files were sealed before comparing decisions or opening identities. No outside communication or separately billed API was used for this review.

The suites were authored separately and sealed before cross-inspection. A02 and B02 nevertheless use the same layout-capacity rule. A04 and B04 share serpentine indexing with different coordinates. The two scheduling, automata and machine-learning assignments numbered 10, 11 and 13 in the written sets use related templates with distinct obligations. I preserve these results and reject an inference of independent lineages from the suite count. The research tasks test retrospective calculations and planning on supplied evidence. They cannot establish sustained execution or original research over time.

The 224 planned comparisons cover seven areas, two suites, two tracks, two resource regimes and four comparator slots. For each of the 84 observed deadline contrasts to actual digital entrants the measured completion difference was zero. The other 140 planned contrasts are unavailable. Each cell has at most one purposively selected lineage, so the simultaneous interval spans the entire [−1,1] range. All lower bounds fail the provisional threshold of 0.10. Domain specialists have yet to validate practical margins. There is no statistical demonstration of superiority or equivalence.

**Signed role** — Beta, independent digital replication examiner. The detached handoff signature covers this decision and every listed evidence file. Any future local follow-up is a new experiment and cannot modify this verdict.
