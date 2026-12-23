# Language expansion and prospective evaluation

> **Kept as history.** EIC no longer follows this document. [What the system is now](README.md). Links into the old `verification` folder open the last version that held it.

This protocol fixes the comparison before gathering its first fresh results. The task is to predict the direction of a **new** reference–probe difference at each of 101 registered endpoints. Forecasts use earlier observations and the intended contrast. The [native adapters](NATIVE.md) determine which interventions exist. No new control is selected by looking at a replication outcome.

## Primary test

A run starts from a fresh project or the project's last qualified library. The first evaluation uses a new project. It takes 18 development pairs per profile, then **three consecutive blocks**. Each block supplies 12 additional observations per profile as anchors and 12 independent replications of those settings. That makes 2,700 pairs, 5,400 model executions and 3,636 scored predictions across 30 profiles in 28 kernel groups.

- The 18 adjustable profiles use balanced, shuffled strengths of 0.5, 1 and 1.5. The twelve fixed contrasts keep their registered intervention. Draw a different seed for each pair.
- Learn only from the development pairs and earlier blocks' anchors. Within a block, each prediction may additionally see its own anchor. No other anchor from that block enters that prediction. Record the learned operators, programs and every forecast before drawing any replication seeds for the block. Replication outcomes never become training rows, including in later blocks.
- Run the previous EIC [stream search](bridge/continuum/native/methods.py) on the last three development observations plus the anchor, with the preceding four as the previous episode. Keep shared kernels together in its four validation folds. Also predict the anchor's direction unchanged. These are the two primary controls.
- The learned method must strictly exceed **both** controls in **each** block on total correct predictions and mean per-profile accuracy. Abstentions count as misses. A missing result, partial block, tie on a primary measure or failed integrity check prevents qualification. Report all blocks in order. No best-window selection or retry of a finished test.
- Also report average accuracy across 28 kernel groups, pooled plurality, plurality at the requested setting, the same induction procedure starting from its base language and the initial learned program held fixed. Break plurality ties by the most recent matching observation. Report each profile separately, including losses and ties.

A pass establishes a repeated advantage under this particular protocol. It does not imply improvement on each individual domain, superiority to all controls, a rising score at every step or transfer to field conditions. Several profiles have deterministic endpoints. Endpoints and trials sharing inputs are correlated. The comparison with a fresh base language tests how much the retained vocabulary contributed beyond the additional history available to both methods.

## Decision and audit

Direct use of a learned program abstains when only one symbol was observed or several symbols share the largest weight. The recorded weights express relative support over the observed alphabet. Numeric operation calls reject out-of-range intermediate values. Historical forecast competitions retain their predeclared tie rule.

The evaluator now rejects malformed controls before comparing scores. Only the prior EIC interface may explicitly abstain in the original study. Its abstentions count as misses. The replay checks fold assignments, program lineage and the final decision. The earlier scope and the stricter input-validation scope are compatible for these archived comparisons. New studies use a separate scope. [Reliability evidence](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/examiners/audit/README.md)

Only a fully qualified run may publish a library in project memory. On later runs the saved program must also be beaten in aggregate before replacement. The saved library carries definitions and a program. It carries no measured response table. Withdrawal invalidates dependent uses. Project history retains the original records, measurements, controls, seed assignments and evidence of forecast order.

## Run the study

Use the [native installation](NATIVE.md) and select **Expand language** in the [workspace](http://127.0.0.1:8714/). On a narrow screen use search for `eic.evolve`. Choose a project name and click **Run skill**. This can take several minutes. Up to four worker processes execute batches in parallel. Stop is cooperative and outstanding processes may finish. A partial study cannot publish a method. Open **Project memory** to inspect comparisons, new definitions, the selected program, individual profiles and event order.

From `07_Workspace`, a Python client can use the same registry.

~~~python
from bridge.registry import execute

result = execute("eic.evolve", {"project": "operator-study"})
print(result["result"]["summary"])
study = result["result"]["data"]
print(study["run"], study["state"])
~~~

### What grows

The [search worker](bridge/continuum/language/discover.py) receives arrays of numeric observations and the existing vocabulary. At each step it sees the earlier response as a one-hot indicator for each possible next symbol, the earlier setting, the requested setting, the magnitude of the earlier change and a unit constant. It receives no profile name, endpoint key, original source code, seed or answer for a future test. Expressions can add, subtract, multiply, compare for equality, take the smaller or larger value or compute an absolute gap.

The learner constructs register updates and pointwise expressions. A scan starts at zero and iterates its inferred update over the available history. Register values are clipped to ±1,000,000. The interpreter turns a nonnegative final score for each class plus 0.25 into relative weights. Ties favor the most recent tied symbol. These weights do not establish calibrated probabilities.

The [controller](bridge/continuum/language/induction.py) reserves the last six development steps from expression generation. It compares a shortlist on those steps, using equal weight for the earlier and reserved periods. The loss in each period is the misclassification rate plus multiclass Brier loss. Simpler syntax breaks ties. A separate [scalar interpreter](bridge/continuum/language/runtime.py) checks the vector search's scores. Expressions that improve on the raw response indicator in the reserved period can enter a trial library. EIC turns repeated input names into shared parameters and checks that expanding the new call recreates the selected expression.

Each generation can add four definitions. Later searches can substitute new argument expressions and place a previous operation inside another register update. Definitions are immutable, content-addressed and restricted to earlier dependencies. The library holds at most 24 operations and the search considers the last six as new building blocks. These operations extend the available vocabulary within an arithmetic and register interpreter. The software does not modify its own Python runtime or invent unrestricted instructions.

### Use a qualified method

**Predict a symbol** accepts a query setting and events in the form `[symbol, setting, size]`. For example, `{"query":1,"events":[["a",1,0.3],["b",0.5,0.1],["a",1,0.2]]}`. Predictions use the observed alphabet. Open an individual definition and choose **Use operation** to apply it directly to numeric sequences. Supply one equal-length array per numbered argument. The `eic.operator` skill takes `project`, `method` (the study run ID) and `case` (a JSON string). A new use creates a dependent record. The full library is retained as a research artifact when its selected program qualifies. Other entries have development checks only.

### Tests

From `07_Workspace`, run `python -B -m unittest discover -s tests -p test_language.py`. With Playwright and Chromium installed, `python -B tests/language_browser.py` checks the interface against an isolated synthetic project. The live study uses the original ZIP and local project storage. The [verification tool](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/language_study.py) can export the first completed study in a project with `--project NAME --export RUN --file PATH`, and replay it with `--file PATH` in temporary memory. Add `--native` to re-execute the original kernels.

## First prospective study

The [protocol](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/24ead2a1a46ace5d8b4f8475feae55f9e4faa5dd) preceded the measurements. On 20 December 2026, the new program passed all three primary comparisons. Each block tested 1,212 predictions. Each percentage in the first three columns is the unweighted mean of 30 profile accuracies.

| Block | Evolved | Prior EIC | Repeat anchor | Base language | Matched vote |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 1,127 · 92.78% | 1,112 · 91.55% | 1,099 · 90.69% | 1,127 | 1,136 |
| 2 | 1,135 · 93.43% | 1,051 · 86.78% | 1,093 · 89.93% | 1,135 | 1,138 |
| 3 | 1,145 · 94.49% | 1,102 · 90.72% | 1,112 · 91.83% | 1,137 | 1,140 |
| Total · profile mean | 3,407 · 93.56% | 3,265 · 89.68% | 3,304 · 90.82% | 3,399 | 3,414 |

The 28-kernel mean accuracies were 93.55% for the evolved method, 89.85% for prior EIC and 90.80% for repeating the anchor. Prior EIC abstained 27 times. The evolved method made a prediction on every case. It improved on prior EIC in 19 profiles, tied in 10 and lost one correct prediction in D15, battery energy storage. Prior EIC already had perfect scores in nine profiles. See [all 30 profile counts](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/language-profiles.csv).

**What changed**. EIC introduced four definitions in each generation. The first selected program counted each matching response twice. The second called that operation on a doubled input. This affected the relative weights but left every winning class unchanged. The third program used a previously discovered two-argument operation and a comparison of the earlier and requested settings. Its effective rule gave a matching setting twice the weight of a different setting. The definitions and their dependencies appear in the [study record](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/language-study.json.gz).

**Limits of attribution**. A pooled vote, the first frozen program and a fresh search without a library all scored 3,399. The evolved program changed eight predictions relative to the base search, all correct, all in D15 in block three. Matched voting beat EIC by seven predictions overall. The primary gain over prior EIC includes the benefit of additional history. Only the comparison using equal history isolates the incremental change from operator reuse.

Running `python -B verification/language_study.py` against the saved measurements reproduced the operator definitions, forecasts, scores and decisions. Running the same command with `--reverse-sample` re-executed the first pair per profile from each of the seven stages, reversing stage order and arm order. All 1,414 selected scalar values matched with relative and absolute tolerance 1e−9. The remaining native pairs were checked through recorded inputs. The archive remains local.

## Follow-up protocol for the frozen program

This separate follow-up was specified after the first study and before drawing follow-up observations. Freeze the final program, first program and final base-language comparator. Give all three the same 54 eligible observations per profile from the first study, excluding its replications. Use three consecutive blocks of six new anchors and six new replications per profile, balanced within each block. Each forecast also sees its own anchor. Seal the entire follow-up forecast before drawing any replication seed. Do not update the library or train on this follow-up.

Require strictly more correct predictions and a higher mean profile accuracy than both equal-history program controls in every block. Also report repeating the anchor, pooled and matched voting. Report all 30 profiles regardless of the outcome. This check measures whether the selected rule's advantage repeats when the available history is held equal. Its outcome cannot change the first study's verdict.

## Frozen follow-up results

The [follow-up protocol](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/d612e00bb4fb016a08be1770a41d4dc892af6fa1) was recorded before the follow-up measurements. The additional 2,160 executions used 1,080 new seeds. The original study and follow-up together used 3,780 distinct seeds. Each method predicted 606 endpoint directions in each block.

| Block | Final program | First program | Base language | Pooled vote | Matched vote | Repeat anchor |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 578 | 574 | 574 | 574 | 576 | 553 |
| 2 | 571 | 567 | 567 | 567 | 572 | 558 |
| 3 | 559 | 555 | 555 | 555 | 559 | 540 |
| Total | 1,708 | 1,696 | 1,696 | 1,696 | 1,707 | 1,651 |
| Mean profile accuracy | 93.70% | 92.96% | 92.96% | 92.96% | 93.64% | 90.43% |

The final program exceeded the first and base-language programs by four predictions and 0.74 percentage points in mean profile accuracy in each block. It changed exactly four predictions per block. All twelve changes were correct, and **all were in D15, battery energy storage**. There, the final program scored 54 of 54, compared with 42 for both program controls. Both repeating the anchor and voting only at the requested setting also scored 54. The other 29 profiles tied the program controls. The one additional correct prediction over matched voting overall came from D03. The blocks share the same history and include deterministic measurements, so the repeated difference should not be interpreted as twelve independent discoveries.

Select **Test frozen program** on a qualified language study or call `eic.challenge` with its project and method ID to run this follow-up on new pairs. Open the [profile report](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/frozen-profiles.csv) or [follow-up record](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/frozen-study.json.gz) to inspect the saved evaluation. From `07_Workspace`, run `python -B verification/frozen_study.py` to verify the commitments, reclassify the recorded pairs and reproduce the comparisons using the original library.
