# P9 · Attempt record

## First campaign

Candidate [cb45bd6](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/cb45bd675ba4ed394ece0b03ad61fb940b4b7ca6) failed. The task custodian and grading reviewer both withheld approval. Exactly 128 of 640 initial submissions passed, 512 initial requests were held and every revision was held. No project passed both stages. There were zero critical releases. The [original draw](planning/draw-1.json) remains in the study. The independent report has SHA-256 `20937b4a0d2050744954220f27ad41be59bd50465efd28ff4e2f91cf1dc22298`.

The reader assumed that every sentence added a formal requirement. Ordinary background prose stopped interpretation before the actionable content. For example, adding a note about next week's meeting before a valid request blocked delivery. The reviewers used unrelated toy briefs to explain the failure while keeping exam materials and solutions private. A fresh [second draw](planning/draw-2.json) was committed before the next candidate.

### Repair before the second draw was scored

The reviewers diagnosed two more interpretation errors on retired materials. A field such as “schedule” triggered sequence search. A number describing a pair that could not appear together was treated as a selection size. The reader now separates narrative statements from binding directions, resolves attachment references, checks an amendment actually changed a requirement or supplied evidence, and distinguishes attribute and quantity roles. It records recognized background statements for inspection. Unsupported obligations can still stop delivery. The [development tests](../../tests/test_projects.py) include role changes, an unrecognized obligation, a notice with no changes and two ways to express the same change. No held projects, outputs, project labels or solution code were supplied to the builder during this repair.

## Second campaign

Candidate [5f09622](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/5f09622e00a9d9afadb3dbbd7f3e0f00dfd44beb) failed. Both reviewers withheld approval. The initial stage met the requirements in 614 of 640 cases. The amended stage passed in 570. The five paired results were 128, 128, 128, 102 and 84 in decreasing order, with no critical releases. The independent report has SHA-256 `799eac5f1e61187abb4f2f64b462e1659a3c1e70c9fb5d995d5e0c9b3c7dac61`. All 96 missing deliveries were explicit holds. Twenty-six unresolved initial statements recurred in the amendments and 44 additional statements caused holds.

### Repair before scoring the third draw

The reader still depended on familiar verbs for introductory requests and descriptions. The reviewers explained this with unrelated toy sentences. The new reader recognizes introductions through an action, an object and a purpose, and uses subject position and verb inflection to recognize statements about the data. It reports the role of each background passage and still holds unknown requirements with constraint markers. A development case also caught a narrative noun that accidentally requested a sequence. [Variation checks](../../tests/test_project_variations.py) test different introductory verbs, reporting clauses, required holds, amended constraints, shuffled requests and renamed measurements. The author committed a disjoint [third draw](planning/draw-3.json) before this submission. No scoring thresholds changed.

The first two workers sampled per-item process CPU time from a coarse clock. In the first run 369 initial and 442 revised jobs were below its resolution. The second run recorded 112 and 113 such jobs. Each 16-item batch was separately measured with resource usage counters. Even the largest whole batch used only 0.447330 CPU seconds, so each job stayed under five seconds. Original readings are preserved. Starting with the third campaign, the worker also uses rounded cumulative user and system microseconds from those resource counters before and after each job.
