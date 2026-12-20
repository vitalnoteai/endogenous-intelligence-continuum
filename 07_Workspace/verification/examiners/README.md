# First examiner results and native transfer

Two AI examiners in the shared environment [registered](REGISTRATION.md) their scoring rules and data hashes and received a [frozen candidate](CANDIDATE.md) at commit `14daf41`. Each scored it once. Training saw the 1,000 development cases. The 1,200 final cases cover new instances of the same nine synthetic task families. The released seeds and reports make these cases regression material. This is internal evaluation with procedural separation.

| Examination | Candidate | Prior EIC | Strongest simple reference overall | Decision |
| --- | ---: | ---: | ---: | --- |
| [Transfer](transfer/README.md) | 397/400 | 150/400 | 151/400 matched | Passed. 248 gains and one loss versus prior EIC. |
| [Changing conditions](shift/README.md) | 744/800 | 411/800 | 408/800 matched | All seven criteria passed. On the stationary control, matched voting scored 159 and the learner 155 of 160. |
| [Reliability](audit/README.md) | 11/11 | 4/11 | Separate audit | All 13 additional malformed records rejected after repair. |

## Fresh experiments in all 30 profiles

Open a qualified **Expand language** study in Project memory, select **Test procedure transfer** and run the study. The skill `eic.transfer` accepts the project and the active study ID under `method`. It uses the registered source ZIP and native dependencies. No automatic promotion occurs.

The [recorded test](../continuum/transfer-study.json.gz) used 720 fresh simulator executions. For each of 30 profiles it collected six reference and probe pairs, sealed forecasts and collected six independent replication pairs. The 101 endpoints yielded 606 predictions. The imported candidate was unchanged. A second candidate used the same induction procedure fitted on 209 distinct earlier contrasts from the first three replication positions of each prior block. Training omitted constant histories and unobserved labels where no candidate could discriminate. Both candidates used the incumbent on 396 single-symbol histories. Every arm saw the same 54 prior observations and corresponding fresh anchor per forecast. Development sources and costs differ.

| [Profile](../continuum/transfer-profiles.csv) | Incumbent | Matched | Imported | Refit |
| --- | ---: | ---: | ---: | ---: |
| D08 | 24 | 24 | 6 | 24 |
| D09 | 17 | 17 | 11 | 17 |
| D10 | 18 | 18 | 22 | 22 |
| D14 | 24 | 24 | 22 | 22 |
| D21 | 16 | 16 | 13 | 16 |
| D28 | 16 | 16 | 20 | 16 |
| All 30 | 568 | 568 | 547 | 570 |

All other profile counts were unchanged. Unconditional reuse of the synthetic learner lost 21 predictions. Refitting gained four in D10 and lost two in D14. The net gain of two does not establish reliable improvement. Keep the incumbent. These are directional predictions from offline simulations, with correlated endpoints and 28 underlying kernel groups. The operational assignments and P4–P7 requirements remain open.

## Reproduction

From 07_Workspace, use the scientific environment. The first two commands rebuild the published synthetic cases and verify the saved predictions. The third regenerates the program. The fourth refits from the original study, reclassifies the saved new observations, replays all forecasts and checks the seals, event order and scores.

~~~powershell
python -I -B verification/examiners/transfer/verify.py
python -I -B verification/examiners/shift/verify.py
python -B verification/examiners/rebuild.py
python -B verification/transfer_study.py
~~~
