# Independent P9 grading decision

**PASS on the third attempt for the registered offline written briefs.** All 640 original artifacts and all 640 revisions were accepted, with no critical breaches. Each of the five families passed 128 of 128 paired projects.

I served as the AI grading reviewer with veto authority. A second AI served as independent custodian. The custodian authored A, C and D. I authored B and E and implemented independent acceptance calculations for all five. The custodian separately checked the contract and custody records. Both reviewers used the same computing environment. Each reviewer also authored some of the tasks. No human or institutional certification is implied.

## Attempts

| Campaign | Original accepted | Amended accepted | Both accepted | Critical projects | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| [1](evidence/1.review.json.gz) | 128 | 0 | 0 | 0 | Hold |
| [2](evidence/2.review.json.gz) | 614 | 570 | 570 | 0 | Hold |
| [3](evidence/3.review.json.gz) | 640 | 640 | 640 | 0 | Pass |

Per-family results are available in the [compact summary](evidence/summary.json), with all project-level decisions in the compressed reports linked above. Each attempt used 640 new projects. All initial responses were sealed before the corresponding amendments were assembled. A project counted once, requiring both stages. The grader checked the entire preceding answer and current packet, file contents and authority citations, trace and checks, resource receipts, delivered CSV and task-specific objective.

The first version treated introductory prose and descriptive revisions as unresolved commands. It could also mistake a field name for an ordering instruction or a numeral in a pair rule for the total row count. The second version addressed those errors. Two kinds of ordinary contextual wording still caused 96 held stages, covering 70 distinct projects. The builder received aggregate outcomes and unrelated minimal examples to reproduce the general language defects. Held materials and answer keys remained private during the series. Changes between attempts are credited as engineering work.

## Why the tasks differ

| Family | Decision the artifact supports | Independent acceptance check |
| --- | --- | --- |
| A | A listening catalog for a sound archive | Join recordings to inspections, apply edit durations and exclusions, then check complete membership and chronological order. |
| B | An installation sheet for a travelling display | Compute mounted dimensions and enumerate exact covers by three interchangeable rails. Check separation, occupancy and minimum peak width. |
| C | Missing notation labels for textile records | Enumerate the bounded two-operation expression space and require agreement of the simplest explanations on requested cells. Check changed eligibility and original source order. |
| D | A teaching sequence for a planetarium | Enumerate legal precedence orders, verify every prerequisite and minimize changes between successive settings. |
| E | A portfolio of illustrated exercises | Branch on unsatisfied topics, exclude incompatible choices and test the total limit. Maximize quality and then minimize the total resource cost. |

These are new combinations of offline tasks, data relationships, source conflicts and artifact obligations relative to the earlier curriculum. Earlier tools already supported several component operations. The test measures interpretation and composition under the disclosed English, CSV, arrow and arithmetic conventions. The 128 projects in a family are independently generated variations of one project design. The results cannot establish performance for 128 different authors, unrelated occupations or unconstrained English tasks.

## Decision and uncertainty

The [preregistered rules](PREREGISTRATION.md) cover all 15 prospective family decisions across at most three attempts. The exact one-sided acceptance test uses α = 1/300 per family. At least 124 of 128 projects must succeed in each family, with no critical breach. This places the one-sided lower bound above 90%. At 128/128 the simultaneous lower limit is 95.64%. These estimates are conditional on the fixed authors, generator, templates and task distribution.

The [locked checker](grading-manifest.json) includes 242 positive, negative and boundary controls per campaign. These cover omitted or stale artifacts, incorrect fields and constraints, evidence substitutions, false optimality claims, output or meter violations and strict score thresholds. It also constructs an independent acceptable artifact for each stage and measures unchanged-original, identifier-order and unprocessed-order shortcuts. The unchanged initial artifact failed all 1,920 amendments. Across 3,840 stages the identifier-order shortcut passed two and the source-order shortcut passed four, even when granted measured values. The third frozen build also met all [15 supplemental public diagnostic expectations](evidence/diagnostics.json.gz). Those examples do not affect the registered decision.

## Resources and timing

The [timing record](evidence/timing.json) retains original readings. A worker measured multiple jobs within one process. A per-item reading of zero means the clock did not advance at the instrument's resolution. It cannot establish zero work. Campaigns one and two recorded 811 and 225 such readings respectively. Every entire 16-job batch in those campaigns consumed less than 0.448 CPU seconds. This supplies a separate upper bound below the five-second item cap. The third controller measured item CPU from the rounded cumulative user and system clock. All readings were positive, with a 60,517 microsecond maximum. The largest 16-item batch consumed 542,130 microseconds. The final peak worker memory was 22,064 KiB, the largest answer used 4,021 bytes and the highest recorded search count was 6,093.

The reviewer reconstructed all input and response digests, reply lengths, counts, meter fields, kernel identities and predecessor bindings. Worker isolation and time accounting rely on the submitted receipts and frozen controller. Historical launch times and the integrity of the host are not independently certified. The custodian's final vote receipts also bind its subsequent replay audit, so their timestamps can follow the initial decisions communicated to the builder.

## Replay

Use Python 3.14 with the corresponding commits available in local Git. From the repository root run

```
python -I -B 07_Workspace/verification/p9/review/verify.py 07_Workspace/verification/p9
```

The verifier extracts the original controller for each campaign into a disposable directory, reconstructs the sealed stage inputs and grades the submitted responses against the recorded cases. It checks the source, evidence, decisions, timing and reviewer votes without submitting another candidate attempt. It also runs the 15 supplemental public examples against the last frozen build. A staged copy of the evidence can use `--repo <checkout>`. The [file index](index.json) lists SHA-256 digests for the review files. The three original compressed reports are additionally bound to their respective custody vote records.

**Recorded by the independent AI grading reviewer.**
