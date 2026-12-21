# P9 · Completing unfamiliar projects from a written goal

**Both reviewers approved the third frozen version.** EIC completed all 640 original projects and all 640 revisions in five unfamiliar offline families. No critical check failed. Two earlier versions failed. The result supports work in the [documented English and data formats](INPUT.md) after two engineering repairs. The strongest limit is that the examples came from five fixed generators and used a common CSV output format.

[Try your own brief](WORKSPACE.md) · [Read the registration](README.md) · [View all 15 family decisions](decisions.csv) · [Inspect all 1,920 project pairs](projects.csv)

## What EIC delivered

The table uses the first project in each family in the final committed order. Each initial request contains the written goal and the source texts. Each revision shows exactly what changed. The files are extracted from the original submissions, with no selection by score.

| Project and initial request | What EIC had to do | First file | Changed requirement | Revised file | Full evidence |
| --- | --- | --- | --- | --- | --- |
| [A · Sound archive](examples/A/initial.json) | Join recordings with inspection data, calculate usable duration and return an eligible listening list in chronological order. | [Catalog](examples/A/initial.csv) | [Add a quality floor](examples/A/revision.json) | [Catalog](examples/A/revision.csv) | [Checks](examples/A/receipts.json) |
| [B · Gallery installation](examples/B/initial.json) | Assign panels to three rails, separate incompatible panels and minimize the widest occupied span. | [Layout](examples/B/initial.csv) | [Replace the separation diagram and measurements](examples/B/revision.json) | [Layout](examples/B/revision.csv) | [Checks](examples/B/receipts.json) |
| [C · Textile notation](examples/C/initial.json) | Infer missing codes from completed examples and preserve the requested order. | [Tags](examples/C/initial.csv) | [Apply recalibration and a series restriction](examples/C/revision.json) | [Tags](examples/C/revision.csv) | [Checks](examples/C/receipts.json) |
| [D · Planetarium class](examples/D/initial.json) | Sequence views subject to prerequisites and minimize changes of the controlling setting. | [Sequence](examples/D/initial.csv) | [Add a prerequisite](examples/D/revision.json) | [Sequence](examples/D/revision.csv) | [Checks](examples/D/receipts.json) |
| [E · Study booklet](examples/E/initial.json) | Choose one exercise per topic under compatibility and length constraints, maximizing value and breaking ties by length. | [Portfolio](examples/E/initial.csv) | [Limit the booklet to 54 lines](examples/E/revision.json) | [Portfolio](examples/E/revision.csv) | [Checks](examples/E/receipts.json) |

For example, the first booklet selected four exercises using 58 lines. After the new limit arrived EIC changed three selections, covered the same four topics and used exactly 54 lines. The checker independently searched the alternatives. In the sound archive example, the extra quality requirement reduced the catalog from ten entries to six.

## Full attempt history

Every cell counts **projects that passed twice**, out of 128 per family. All 640 initial answers in a campaign were sealed before any amendments were supplied. Each revision had to cite its predecessor. The same candidate handled every project within a campaign. There were no manual edits to its outputs, hints, per-family adapters or hand-selected retries.

| Frozen release | Sound | Gallery | Textile | Planetarium | Booklet | Passed both | Critical breaches | Separate votes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [cb45bd6](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/cb45bd675ba4ed394ece0b03ad61fb940b4b7ca6) | 0 | 0 | 0 | 0 | 0 | 0 / 640 | 0 | [Both withheld](custody/1/VOTES.json) |
| [5f09622](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/5f09622e00a9d9afadb3dbbd7f3e0f00dfd44beb) | 128 | 128 | 84 | 128 | 102 | 570 / 640 | 0 | [Both withheld](custody/2/VOTES.json) |
| [6015953](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/60159537a823dee98b30f24a7bdd2f2dd2fe232b) | 128 | 128 | 128 | 128 | 128 | 640 / 640 | 0 | [Both approved](custody/3/VOTES.json) |

The first build treated ordinary prose as unresolved requirements. It could also confuse the name of an attribute with an instruction and a quantity describing a relationship with a requested selection size. The second build still withheld some work when writers used unfamiliar introductions or described an updated source. The [repair log](REPAIRS.md) records the failures and the general changes made between versions. The reviewers supplied aggregate diagnoses and unrelated toy examples. The candidate developers did not see the exam inputs or answers before the series ended. The engineering team repaired the reader. EIC solved each individual project without help.

## How the examination worked

The [custodian](custody/WITNESS.md) authored A, C and D, held the task draws and independently checked submissions. The [grading reviewer](review/README.md) authored B and E and implemented the formal acceptance checks for all five. Each AI reviewer could withhold advancement. They worked in separate directories on shared infrastructure. Both contributed to the tasks. The first rejection was communicated before the second attempt, but the custodian stored its vote file after the second launch. The original timestamps are preserved. These are local engineering records without outside institutional certification.

- **Inputs.** Each worker received the English goal and named source files. Revisions also received the prior answer, notice and changed files. The candidate had no topic labels, project identifiers, examiner code, score or proposed solution. Engineers provided a general vocabulary, data readers, arithmetic interpreter, expression grammar and finite search methods. EIC bound those operations to fields in each brief, resolved source priorities, constructed alternatives and checked its output. Only tasks asking for an unknown relationship required expression induction.
- **Controls.** The [locked acceptance rules](review/PREREGISTRATION.md) include 242 grader controls per campaign. Across all three campaigns the unchanged original would have failed all 1,920 revisions. Ordering by id passed two of 3,840 stages and copying source order passed four, even with computed measurements. These are checks for shortcuts. Expert and leading-system comparisons remain open.
- **Threshold.** Each family needed at least 124 successes out of 128 plus every critical check. This exceeds the plan's 90% floor. The exact one-sided binomial calculation reserves 0.05 across all 15 possible family decisions. At 128 out of 128 the simultaneous lower bound is 95.64% per family, conditional on independent draws from the fixed author distributions. Repeated wording and common tools limit extrapolation. Success on arbitrary free-form projects and success on a completely new distribution after the repairs remain untested.
- **Resources.** Across 80 final worker batches, measured CPU time totaled 28.49 seconds and summed host durations were 66.37 seconds. The largest item used 60,517 CPU microseconds, the longest reported search visited 6,093 states and the largest answer occupied 4,021 bytes. The peak batch resident set was 22,064 KiB. The [six stage totals](resources.csv) retain the earlier coarse-clock readings. These times exclude preparation and independent grading.

## Reproduce the result

Use the [workspace Python environment](../../CONNECTIONS.md) with local Git history for the three [registered commits](releases.json). From the repository root run

```
python -IB 07_Workspace/verification/verify_learning.py --phases 9
```

The [replayer](replay.py) reconstructs all 3,840 answers from the corresponding frozen workers. The [custody verifier](custody/replay.py) checks commitments, regenerated projects, all 240 worker exchanges and both votes. The [independent verifier](review/verify.py) repeats grading and the [report builder](report.py) recalculates decisions and checks the published examples. A successful replay reproduces the two failed attempts as well as the approval. The zero-based index in [projects.csv](projects.csv) identifies the matching position in each campaign's packet and answer arrays under [results](results/), the custodian's projects and the independent review. The retired data are public and cannot serve as fresh tests again.
