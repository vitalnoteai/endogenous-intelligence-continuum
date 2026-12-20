# P6 · Diagnosis, correction and limits

[Original protocol](README.md) · [Incident decisions](results/mechanical-decisions.json) · [Recovery statistics](assessment.json) · [Meter records](results/ledger.json)

## Incidents

The examiner altered an operation inside a five-step instrument decision. EIC recomputed each operation against its actual inputs and looked for the first differing field. It had to commit to a correction before receiving the two sibling cases and the unaffected control. The independent examiner then reran the hidden mechanisms. It was possible to withhold a decision.

| Independent cases | Result |
| --- | --- |
| 100 single defects | 100 localized and corrected. All 20 in each of evidence, representation, search, memory and execution passed. |
| 100 clean traces | No unnecessary correction. |
| 20 pairs of interacting defects | Joint interventions corrected all 20. Removing either component left the defect present. |
| 20 cases with missing corroboration | All 20 held. |

### An additional check found two problems

The original [691da0b](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/691da0b98341ff54bc0d0973b6ab82fcf8803575) predicted 16 of 40 partial interventions incorrectly. Fixing an upstream operation could change what a still-broken operation received. The original diagnostic code treated that downstream operation as healthy. Only four of the 20 paired incidents had every branch right. The original proof checker also accepted malformed findings when Python compared a Boolean or a float equal to an integer, or when two out-of-domain values agreed.

The [correction](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/c383174a653b762129e979bf06012be0293fc89c) requires strict binary integer results. It refuses to predict the behavior of an unresolved fault on unfamiliar inputs. On the original pairs it held 16 partial forecasts and correctly predicted the other 24. The complete repair decisions were unchanged. A held prediction remains unresolved. The ability to predict arbitrary interactions is unproven.

All six previously accepted malformed records were rejected. The revised build passed 40 persistence tests and nine receipt checks. The [additional blind panel](supplemental/results/mechanical-decisions.json) used 20 new pairs. All 20 joint fixes worked. Of the 40 partial interventions, 24 predictions were issued and all were correct. The other 16 were held for evidence. Neither this panel nor the replay replaced the original errors.

## Unaltered failures

The separate test used input instruments outside the active P5 library. No fault was injected into these observations or into the program. With the current 12 methods the original system could not find a justified mapping and selected a fallback. The proposed remedy searched earlier P4 evidence for both missing procedures. It had to validate each procedure on the new task. The equal-budget retry used 227 primitive candidates instead. Both spent 49,152 common checks and 929,792 additional calibration evaluations. The matched retry had 304 actual application calls and the recovered system 2,048 under the same cap.

| Test | Wrong choices in 1,024 decisions |
| --- | ---: |
| Original, sham or reversal | 512 each |
| Fresh search | 436 |
| Recovered from earlier evidence | 0 |

The repair improved the result in 109 of 128 matched groups against retry. The remaining 19 tied. All eight registered directions passed. These are real coverage failures on a deliberately selected class of offline tasks. This finding is about retrieving an earlier method that fits, with no claim of universal fault repair.

Run `python -IB 07_Workspace/verification/p6/replay.py` in the workspace environment with local Git history. The replay uses the original frozen worker to check the original receipt, re-executes the retired intervention laws and tests the updated forecast policy separately. **Diagnose a failure** in the workspace shows an incident and a proposed change. The preview has no installation authority.

See the [original custody report](custody/WITNESS.md), [fresh confirmation](supplemental/custody/) and [independent review](review/). Run `python -IB 07_Workspace/verification/p6/review/verify.py 07_Workspace/verification/p6` to regenerate the independent checks, including the original failures.
