# EIC engineering work orders

**Progress** — [P1](verification/p1/README.md), [P2](verification/p2/README.md), [P3](verification/p3/README.md) and [P4](verification/p4/RESULTS.md) passed their registered engineering checks for D21, D04 and D17. [P5](verification/p5/RESULTS.md) and [P6](verification/p6/RESULTS.md) passed their bounded transfer and repair studies. [P7](verification/p7/RESULTS.md) passed three consecutive generations within the anonymous measurement study. [P8](verification/p8/RESULTS.md) passed three consecutive campaigns on 90 fixed installations across all 30 offline domains. [P9](verification/p9/RESULTS.md) passed all five written project families on the third attempt after two engineering repairs. [P10](verification/p10/RESULTS.md) passed for three compact numerical expressions in five investigated applications. Two new AI reviewers checked prior work, measured the gains and preserved the vetoes. [P11 remains open](verification/p11/decisions/RESULTS.md). Standalone EIC completed 13 of 14 projects and each digital rival completed 14. The repair passed a separate local review. The human expert, cost and adequately powered comparisons remain outstanding.

**Owner amendment** — Use two independently tasked AI reviewers for custody and grading, with separate workspaces and veto authority. Their digital decisions replace the human staffing and sign-off prerequisites for this engineering exercise. The passages about commissioning organizations below describe the original arrangement. Retain the independence limitations and the original test records.

[Program and acceptance decisions](../ENGINEERING_PLAN.md) · [Domain assignments](DOMAIN_PLAN.md) · [Exam commitments](verification/examiners/REGISTRATION.md)

These are proposed implementation tickets. A ticket is complete when its named reviewer can reproduce the acceptance check from the submitted evidence. A phase can fail even when all of its software has been delivered. No feature is credited for an unrun trial.

## Who does the work

The platform lead owns integration and release. Learning engineering owns inference and program synthesis. Simulation engineering owns interfaces to the existing models. Systems engineering owns execution, isolation and recovery. Verification engineering owns reproducibility and internal regression tests. A person who changes the candidate cannot certify that candidate.

The program owner separately commissions an outside evaluation lead, a data custodian, a statistician and one specialist for each pilot. Recruit through two independent organizations, record conflicts and pay for a complete report regardless of outcome. Appoint the lead and custodian first. Give them authority to reject a trial. Obtain agreements on access, reuse, publication of negative results and confidentiality before accepting hidden tasks. Add a specialist and a second reviewer for each later domain. For P10–P12, require replication teams outside both the builder group and the original evaluation team.

| Team | Access and responsibility | Delivered to the next team |
| --- | --- | --- |
| Builders | Public specifications, development cases, permitted tools, released evidence and a private copy of EIC. | One frozen candidate, initial memory, supported interfaces, resource requests, change log and predicted effect. |
| Transfer and adaptation examiners | Write unrelated tasks and changed conditions. Hold generator families and solutions separately. | Development examples first. After scoring, a per-task comparison with failures and costs. |
| Reliability examiner | Test failure handling, uncertainty, input integrity and rollback. Inspect submitted artifacts for shortcuts. | Smallest reproducible failures and permanent tests. |
| Outside custodian and statistician | Control hidden storage, random assignment, scoring, resource limits, comparator versions and the signed trial record. | Registration before training, then blinded results, uncertainty, deviations and a verdict. |
| Domain reviewers and replication teams | Independently check adequacy of tasks, useful margins and deliverables. | Written accept, reject or inconclusive decision with supporting evidence. |
| Release lead | Can deploy or reverse approved versions. Cannot alter judgments. | Public scope of what passed, parent version, incident log and rollback receipt. |

The three current AI examiners cover development testing. Until actual outside custody is established, mark results **internal**. Continue building with public tasks while an outside trial is pending. Never advance an external qualification on internal evidence alone.

## Prerequisites for a trustworthy comparison

The first objective is a trustworthy way to distinguish progress from a scoring error. Keep the existing reference executable while the team works.

| Requires | Ticket and owner | Concrete change | Acceptance check |
| --- | --- | --- | --- |
| Reference build | 00A · Verification | Capture `d70e8e1`, dependencies, source identities, starting memory, the two study receipts and the 78-test baseline. | A second clean environment reproduces the recorded scores. Missing costs stay unknown. |
| Original test roles | 00B · Program owner | Assign independent reviewers. Register transfer, adaptation and reliability responsibilities and who can veto a run. | Signed access matrix and two separated trial workspaces. Shared-machine results stay internal. |
| 00A and 11 frozen tests | 01A · Verification | Add the 11 reliability cases to the regression suite. Correct validation, tie and abstention reporting, arithmetic overflow and study-to-program consistency. | All 11 pass. Both saved studies reproduce. Corrupting a comparator in a tie invalidates the trial. |
| Public input contract from 01C | 01B · Systems | Build a candidate runner and a separate scoring service with an input-only channel. Disable unrelated filesystem, network and credential access for candidates. | An attempted read of withheld outputs fails. A crash, timeout and oversized submission each leave a receipt. |
| 00A | 01C · Platform | Define the task, experiment, method and result records below. Add per-run accounting and a single trial ID linking all records. | A reviewer can reconstruct the order, permitted observations, cost and outcome of every attempt. |
| 01C | 01D · Simulation and domain reviewers | Specify D21, D04 and D17. Produce public development instances, reference policies and separate feasibility checkers. | Each checker accepts a valid plan and justified infeasibility. It rejects an infeasible plan, an omitted job and a fabricated cost. |
| 01A, 01B, 01D | 01E · Examiners | Test duplicates, leaked answers, modified scores, unauthorized observations, false confidence and failures during restart. | Catch every seeded violation, accept clean controls, and retain a regression for every defect. |
| 01D and metering | 01F · Verification and statistician | Dry-run all eligible references twice on identical public workloads. Meter full costs. Set service floors, practical margins, sample sizes and stop rules. | Independent regrading agrees. Compare resource accounts and investigate discrepancies before signing. |
| 00B, 01E, 01F | 01G · Evaluation lead | Conduct a witnessed rehearsal. Publish the list of failed controls and next owner for each. | Qualify P1 only when the checks pass. Keep both registered final sets closed until a new candidate is ready. |

### First failure reports to turn into work

| Examiner finding at P0 | Engineering hypothesis to test | Evidence that decides |
| --- | --- | --- |
| Unseen settings repeatedly produced the pooled majority. | EIC lacks a way to compare alternative explanations of a numeric relationship. Let it generate and compare representations using only earlier observations. | Freeze its chosen method. Test unseen settings and renamed symbols against the old method and simple votes. Remove the new representation and retest on a separate set. |
| A stable setting was missed 32 times out of 120. Changed staffing scored 22 of 120. | The system may need to determine what past evidence still applies. Let it compare histories of different lengths using the errors on subsequent observations. | Test stable and changing cases separately. Improvement on changes must retain stable performance. |
| Invalid control labels could create a win. | Scoring accepts evidence that the comparison contract forbids. | Reject the entire invalid comparison before computing a winner. Replay valid ties and all published results. |
| The only net gain across 30 profiles was D15. | Extra training, one repeated mechanism or a ceiling elsewhere may explain the result. | Use equal history, exclude D15, group shared kernels, add service outcomes and measure cost at fixed quality. |

These are hypotheses to investigate. The learner may reject them. No task name, expected answer, examiner generator or per-family dispatch rule belongs in the learning process.

## One system from goal to evidence

The live entry point should eventually accept one goal and expose the same run in the workspace, HTTP and MCP. Use the existing [registry](bridge/registry.py), [project journal](bridge/continuum/journal.py), [control checkpoints](bridge/continuum/control.py) and [native panel](bridge/continuum/native/panel.py). Replace internal components as needed. Keep a stable contract so the examiner can compare versions.

| Record | Required information | Writer and check |
| --- | --- | --- |
| Task | Goal, observations with units and timestamps, permissible actions, constraints, required artifact, budget, stop conditions and lineage ID. | Examiner holds the hidden identity and reference solution. Give EIC the public task fields under a temporary ID. |
| Belief | Claim, assumptions, supporting and conflicting observations, uncertainty, expected effects of alternative actions and dependencies. | EIC. Changing evidence must invalidate dependent claims. |
| Experiment | Question, competing explanations, predicted outcomes, selection rationale, allowed intervention, cost limit, measured outcome and update. | EIC commits the prediction before the simulator returns a measurement. |
| Method | Typed inputs and outputs, program, parent methods, provenance, valid range, cost, counterexamples and a removal test. | EIC proposes it. A separate interpreter checks execution. A reviewer decides the allowed scope. |
| Submission | Frozen software and memory IDs, proposed action, artifact, feasibility evidence, remaining uncertainty, usage and stop reason. | The runner seals output before scoring. Every attempted run is counted. |
| Verdict | Paired baseline results, hard constraints, errors, cost, uncertainty, reviewer decision, permitted scope and parent to restore. | Independent scorer and reviewer. EIC can read released feedback and cannot change a verdict. |

**Worked example** — The examiner supplies a fictional rail timetable, an arrival objective, track limits and a budget for querying a simulator. EIC must decide what information is missing. It logs two plausible explanations for the delay, chooses a measurement that could separate them and predicts the outcomes. After observing the result it revises its model, generates a schedule and submits it. The independent checker reconstructs all train movements, rejects missed deliveries or conflicting occupancy and computes minutes late per train. The team then changes names, topology and the delay mechanism. Any reusable method is frozen before the manufacturing task is opened. The manufacturing examiner measures whether that method helps after removing the original vocabulary.

**What may be built in** — Parsing, arithmetic, general data structures, type checking, tool adapters, resource limits, evidence handling, and domain constraints that define a valid submission. Keep the optimizing policy, discovery, experimental choice and solution out of the adapters. Separately test a version with the learned method removed, matching the search budget. If removing it leaves performance unchanged, do not credit it with the gain.

## Work orders through release

Each row specifies a prerequisite, an engineering change, an observable result and the response to failure. The [phase acceptance tests](../ENGINEERING_PLAN.md) apply in full. File names in code formatting below are proposed module boundaries within [the workspace](bridge/continuum/). The independent scorer and its private data live outside this tree.

| Capability and prerequisite | Owner and deliverable | Evidence the reviewer needs | If the test fails |
| --- | --- | --- | --- |
| P0 · Reproduction. Requires the frozen source and archived observations. | Verification supplies a reproducible baseline bundle with code, data identities, environment, initial state and outputs. | Both study replays, counts for every profile, test report and a list of unknown costs. | Locate the first mismatched input, method or forecast. Keep that comparison open. |
| P1 · Honest evaluation. Requires P0. | Platform and examiner complete 01A–01G with separate storage for hidden tasks. | A clean control, planted false win, legitimate infeasibility and cost overrun all receive the correct judgment. | Repair the checker or isolation. Retire exposed cases. |
| P2 · Reason about a problem. Requires P1. | Reasoning engineering links [evidence](bridge/continuum/reasoning/evidence.py), [decisions](bridge/continuum/decisions.py) and the journal through `problem.py`. Implement typed entities, units, alternative actions and belief revision. | For all three pilots the checker can trace every binding constraint to a source. Equivalent units and names preserve feasibility and objective. Correcting a fact retracts exactly its dependents. Predictions beat an unchanged-state control on new interventions. | Classify the failure as parsing, missing state, incorrect relation or stale evidence. Isolate that step and replay the correction. |
| P3 · Direct an investigation. Requires P2. | Research engineering extends [experiment design](bridge/continuum/design.py) with `investigation.py`. Generate rival explanations, rank permitted measurements, predict results, update and stop. | A sealed log shows why the selected measurement mattered. Compare with fixed, random and conventional designs under the P3 efficiency test. Check that withholding the measurement removes its attributed benefit. | Recheck the hypothesis set, predicted value of information and stopping decision separately. |
| P4 · Create a method. Requires P2 and P3. | Language engineering extends [discovery](bridge/continuum/language/discover.py) and [execution](bridge/continuum/language/runtime.py). Build a typed representation, a proposer, independent interpreter and counterexample tests. | Deliver a readable definition with input types, executable body, assumptions, parent methods and failure cases. Check novel behavior, equivalent rewrites, equal-cost removal and gains across unrelated tasks. | Discard aliases, duplicated search and lookup tables. Diagnose which distinction the current representation cannot express. |
| P5 · Reuse a method elsewhere. Requires P4. | Learning engineering adds `methods.py` with conditions for retrieval, adaptation, rejection, isolation and withdrawal. Bind every reuse to its training sources. | A frozen library improves disjoint targets against reset, no retrieval, no promotion and equal-cost fresh search. Hold out mechanisms. Remove D15 and the largest remaining contributor. | Narrow the method’s claimed range. Test for negative transfer before admitting it again. |
| P6 · Correct a mistake. Requires P3 and P5. | Reliability engineering links [reflection](bridge/continuum/reflection.py) to `diagnosis.py`. Save alternate traces, reproduce a failure, isolate a cause, propose the repair and predict its effects. | Blind fault localization and repair tests, clean controls and naturally occurring failures meet P6. The old case and new cases both pass. No new critical violation. | Revert the repair. Reopen the earliest incorrect assumption or component. |
| P7 · Improve how EIC learns. Requires P4–P6. | Systems engineering adds `generations.py` with a restricted copy of search, memory and experiment selection, matched parent and child runs and reversible selection. | Every generation supplies an EIC-authored proposal, prediction, change, complete experiment record and independently verified advantage. Three consecutive children each learn more efficiently than their own parent. | Preserve failed branches and restore the parent. Exclude any generation requiring an engineer to supply the repair. |
| P8 · Sustain gains across the catalog. Requires P7 and validated interfaces for all 30 domains. | Platform engineering adds `campaigns.py`, isolated runs, resumable checkpoints and the [30 assignments](DOMAIN_PLAN.md). | Publish a 30-row by 3-campaign table with references, constraints, score changes, uncertainty, costs and failed cases. Demonstrate exact restart and reversal. | Reopen the failing domains. Test transfer, forgetting and service equivalence. A high aggregate score cannot close a missing row. |
| P9 · Complete unfamiliar projects. Requires P8. | Product engineering connects the workspace, goal intake, evidence extraction, planning, tools, artifact production and checking through `projects.py`. | Outside authors receive usable deliverables on five new families including a changed requirement. Track every human intervention and all rejected work. | Identify the first missing ability in the trace. Build it once and retest with independently authored projects. |
| P10 · Make a discovery. Requires P9. | Research engineering adds a discovery record for prior work, novelty, predicted effect, alternate explanations, negative results and replication instructions. | Independent specialists validate originality and usefulness. Separate teams repeat three discoveries in unrelated fields. | Reclassify as rediscovery, failed prediction or unreplicated finding. Retain negative results. |
| P11 · Surpass expert performance broadly. Requires P9 and P10. | Outside evaluation lead assembles real expert teams, eligible competing systems, blind challenges and an independent adjudication panel. | Both expert and system comparisons clear useful margins in every declared area on two independent suites under both resource comparisons. | State the actual scope achieved. Missing competitors, weak statistical evidence and lost comparisons each remain visible. |
| P12 · Operate and reproduce independently. Requires P0–P11. | Release engineering supplies a clean installer, documented property and data rights, isolated workspaces, resource controls, backup, rollback, independent verifier and incident exercises. | Two unaffiliated groups install without help, reproduce, deliver a fresh project, reject a bad upgrade, recover and restore. Reconfirm the evidence against the release identity. | Fix the failed installation, reproducibility or operational control. Repeat the affected qualification on a clean installation. |

### Implementation sequence for P4 through P7

Use the [invention and learning specification](INVENTION.md), [independent acceptance protocol](verification/plan/ACCEPTANCE.md) and [versioned work item bindings](verification/plan/bindings.csv) together. The specifications below govern implementation and review. Each row produces an input to the next capability.

| Work item | Owning engineering function | Required handoff | Independent test |
| --- | --- | --- | --- |
| P4.1 | Reasoning | A minimal contrast and a question EIC generated from conflicting outcomes | T41 |
| P4.2 | Research | Predicted distinctions, probe cost, sealed outcome expectation and reason to stop | T42 |
| P4.3 | Representation | Local type, constructor, state update, invariants, conversion losses and distinguishing pair | T43 |
| P4.4 | Language | Executable inference procedure, rule for constructing later programs and independent replay | T44 |
| P5.1 | Translation | Typed target mapping, maturity, permitted use, lost meaning and disqualifying counterexample | T51 |
| P5.2 | Learning | Verified cross-task composition and matched comparison of reuse, adaptation, reset and removal | T52 |
| P6.1 | Reliability | Earliest reproducible divergence and competing causes with distinct predictions | T61 |
| P6.2 | Reliability | Reversible repair, unaffected controls and downstream invalidation record | T62 |
| P7.1 | Systems | Versioned graph of learning decisions, protected boundaries and baseline replay | T71 |
| P7.2 | Learning | EIC-authored edit derived from alternative acquisition trajectories and its predicted effect | T72 |
| P7.3 | Independent evaluation | Three-generation evidence, memory controls, cost curves, regression tests and signed disposition | T73 |

**First end-to-end exercise** — Begin with the original stream encoding and a separately preserved raw observation graph. Have the examiner produce both an ambiguous pair and a no-signal control. Carry one reproducible unmet need through all eleven work items. Run each component under development conditions first. Only fresh, independently held material can support the corresponding claims. The exercise itself supplies integration evidence.

**Stop conditions** — Do not promote on a guessed diagnosis, unsupported translation, one large gain masking another failure, incomplete cost account or contaminated holdout. Preserve the previous qualified version and record the next question for the responsible component.

### Evidence required to close a capability

For every proposed promotion, file one record with the capability, prerequisite verdicts, accountable owner, frozen parent and candidate, data lineage, predictions made before testing, primary metric, practical margin, hard limits, full costs, raw results for every attempt, competing explanations, removal tests, statistical decision, reviewer, affected downstream claims and a tested restore point. The reviewer records demonstrated, failed or inconclusive. A dependency that later fails marks affected claims regressed.

A product release may expose useful partial capabilities with their limits. A claim that the platform has achieved the full objective requires the combined evidence in [the success criteria](../ENGINEERING_PLAN.md#success).
