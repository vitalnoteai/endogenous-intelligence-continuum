# P1 evaluation evidence

The owner authorized two AI reviewers outside the builder's checkout to carry out the engineering review. The custody reviewer committed the private cases and held the only exam attempt. The grading reviewer independently implemented feasibility and exhaustive scoring. Each could veto. Both used the same host as the builder. These records support a digital engineering decision only. Historical receipts keep the original human qualification flag false.

## What changed

* [01A and 01E](after.json) cover 76 frozen service checks. The initial run passed [44](baseline.json). All 32 defects were fixed and the same unmodified probes passed. A cost change that had converted a tie into a win now stops the comparison. The [11 earlier reliability checks](../examiners/audit/README.md) remain regression tests.
* [01B](sandbox.py) runs fixed Python programs in separate containers. A positive control reads the custodian's marker from a fixture mount. Candidate containers receive no mount, network, inherited credential marker, grader or answer file. [Containment tests](containment.json) cover isolation, process failure, deadline and output caps. The ordinary local practice command remains for public development. Only the isolated procedure qualifies evidence here.
* [01C](trial.py) binds the input commitment, policies, requests, answers, scores, timing, transition counts and resource use to one append-only trial log. An interrupted attempt cannot be reopened in its registered directory. The custodian controls alternate output directories. The recorded host and container meters do not establish unobserved activity elsewhere.
* [01D and 01F](P1_PROTOCOL.md) cover rail, water and manufacturing. Each method received 48 attempted transitions per plan. The learned arms each used 58,752 training transitions, the original used none. Each used 5,184 evaluation transitions per run. Each of the two draws includes two clean public runs with identical deterministic evidence. An [independent grader](regrade.py) rechecked each delivery and enumerated all 161,520 possible schedules per run.
* **01G** requires the two separate AI decisions, unaltered receipts and exact replay. Keep all historical evidence. The renewed approval process is recorded separately from the historical review flags.

## Findings

On the [first exam](receipts/summary.json) the original ordering failed to finish six feasible schedules. The reviewer rejected the performance comparison. The [common feasibility check](../../bridge/continuum/pilots/feasible.py) now rejects partial schedules when even the minimum remaining time or resources exceed the limits. It does not choose an order. All three methods paid for rejected steps.

On the [new exam](confirmation/summary.json), every method delivered 108 plans, requested 36 missing readings and proved 36 impossible workloads. The learned methods each found 60 optimal plans, compared with 22 for original order. The conditional method improved mean cost against original order by 2.37 late minutes per train, 6.02 kWh per 1,000 m³ served and 3.26 late minutes per part. The single rule had lower cost than the conditional method on rail and manufacturing. This comparison applies to five-step workloads only.

Run `python -IB 07_Workspace/verification/p1/approval.py` from the repository root for the combined decision. It replays 3,240 submissions including both retired exams without starting another private trial. The phase-specific AI decision supersedes the old human review requirement for this project. No institutional approval is represented.
