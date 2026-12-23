# Learning from failures

> **Kept as history.** EIC no longer follows this document. [What the system is now](README.md). Links into the old `verification` folder open the last version that held it.

[Open the workspace](http://127.0.0.1:8714/) · [Examiner evidence](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/examiners/README.md) · [Acceptance tests](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/ACCEPTANCE.md)

EIC now generates conditional prediction procedures, proposes a change to its own search rule and checks the effect after resetting task memory. It can also learn where to use competing procedures on simulated histories. **The incumbent remains in place.** No phase beyond the baseline is certified.

## Try the learner

1. Search for **Learn how to search** (`eic.invent`). Leave examples empty to replay the public development exercise. Alternatively upload a JSON object with a `rows` array of 160–1,200 unique cases. Each row looks like `{"case":{"query":2,"events":[["a",1,3],["b",2,2],["a",1,5],["b",2,4]]},"target":"b"}`. Each observation gives a symbol, a setting and a size. Each case needs 4–128 events, two or more symbols and an observed target. Do not upload sensitive information. Custom examples stay in project memory.
2. Inspect the question, proposed rule, requested observations, alternatives and recorded forecasts. **Try a history** (`eic.try_method`) takes just the inner case. Each vote shows how the observations routed it through the learned method. A blank method ID selects the frozen examiner candidate.
3. From an active **Expand language** run, choose **Test procedure transfer**. The registered source archive and scientific environment are required. Select **Learn from errors and retest** on the resulting original test to register a repair and collect another 720 executions. Each run creates a separate evidence record. Withdrawal invalidates dependent records.

## What EIC learned in the development exercise

[Study receipt](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/invention-study.json) · [Implementation](bridge/continuum/invention/lab.py) · [Search rules](bridge/continuum/invention/policy.py)

The learner sorted 1,000 public cases by a digest of normalized inputs. It rejected duplicates including renamed symbols. The split separated cases within one run. Related examples may occur in different partitions. This is public development evidence, including the final 200 cases.

* **Find a gap.** In 300 cases EIC found two histories with the same symbol counts of 12 and 20 but different outcomes. It considered 296 compositions and 119 observable features, learned conditional branches and built seven alternative predictors. Engineers supplied the operators and the frequency test.
* **Buy observations.** For each permitted question in a pool of 100, estimate how observing the answer would change majority error on the other cases under equally weighted predictors. Commit the predicted outcomes first. The learner chose four questions above the price of 0.01. On the final comparison the active, fixed-order and no-probe committees each scored 177/200. No benefit from buying these answers was demonstrated.
* **Change search.** Generate 28 arithmetic rules, yielding 18 distinct orderings on the first episode. Select on 100 development cases. The selected rule multiplied the count of newly solved examples by the number of disagreements with the current set of solved examples. It scored 87/100 against 62/100 for ranking by correct answers alone.
* **Reset.** Carry only the rule into the next acquisition, then use 300 other cases to learn each procedure from scratch. Both learners had eight slots and the same tree builder. Freeze the models and forecasts before scoring. Check all predictions against a separately written interpreter. Remove and restore the rule and verify that both forecasts reproduce.
* **Measure.** On 200 audit cases the new rule scored **145**, the parent **135**, and the first selected expression alone **125**. The larger committee scored **177**. Both small learners still measured the entire library. No reduction in total search cost or advantage over the best available method was established.

An earlier development run scored 159 with a rule mathematically equivalent in ranking to another rule. Floating-point rounding had changed tied selections. That run was withdrawn. The current implementation uses integer counts and tests equivalent orderings. The audit was revisited during development, so it cannot serve as a private exam.

[Ontology checks](bridge/continuum/invention/meaning.py) pin the relevant RC-3.0 records and enforce four directed relations. They distinguish a research question, hypothesis, prediction, falsification and authority to act. The predicates apply only to this local comparison. Transfer entitlement remains unknown. Promotion is disabled.

## A prospective repair across 30 profiles

[First trial](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/transfer-profiles.csv) · [Second trial](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/repair-profiles.csv) · [Repair learner](bridge/continuum/invention/repair.py)

The imported examiner candidate lost 21 correct answers overall on the first trial. EIC learned from all 55 disagreements among the incumbent, imported method and local refit. A split had to earn over two extra hits with at least four examples in each branch. EIC chose one contrast between ordering and grouping of recent setting changes. It received no domain, endpoint or correct-answer field at prediction time.

Before collecting the next anchors, EIC recorded the fitted rule, 28 alternatives each excluding the target kernel's repair examples, and the earlier forecast seal. It committed all predictions before obtaining replication outcomes. The shifted control assigns the same procedure counts to different disagreements. Only repair fitting excludes the target kernel in that comparison. The underlying learners retain their earlier histories.

| Correct out of 606 | First trial | New trial |
| --- | ---: | ---: |
| Matched voting | 568 | 576 |
| Incumbent | 568 | 575 |
| Imported without changes | 547 | 528 |
| Locally refitted | 570 | 571 |
| Learned repair | — | 569 |
| Shifted choices | — | 563 |
| Target kernel excluded during repair fitting | — | 548 |

On the new trial the rule routed eight disagreements to the imported procedure and 53 to the refit. It recovered D08 to 24/24 from 4/24, yet lost two answers each on D10, D14 and D28 compared with the incumbent. No profile improved over the incumbent. Withholding the target kernel's repair data reduced D08 to 5/24. This result argues against transferring the repair to unfamiliar mechanisms. These correlated direction forecasts cover 28 simulator kernels. They are separate from the operational service tests and from the public learning-rule experiment.

## Reproduce

From `07_Workspace` with the [scientific environment](CONNECTIONS.md), run the following. The first command regenerates the development study. The second refits both transfer trials from the saved histories, checks the schedule and seed separation, reclassifies the recorded simulator pairs and compares all forecasts, seals and profile scores. It uses recorded measurements and consumes no new simulator trials.

~~~powershell
python -B verification/invention_study.py
python -B verification/transfer_study.py --repair
~~~
