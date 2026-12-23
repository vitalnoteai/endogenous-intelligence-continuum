# EIC engineering plan from P0 to success

> **Kept as history.** EIC no longer follows this document. [What the system is now](07_Workspace/README.md). Links into the old `verification` folder open the last version that held it.

**Current engineering decision** — P1 through P10 passed the scoped offline engineering tests below. Two new AI reviewers outside the P9 panel independently checked the P10 numerical discoveries. Each could veto. They worked separately on the same host and platform. This is a digital engineering review with no human or institutional endorsement.

| Milestone | Evidence and scope |
| --- | --- |
| [P1 · trustworthy tests](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p1/README.md) | Fixed a failed reference planner and reproduced 3,240 submissions, including the failed run. All 76 reliability tests passed. |
| [P2 · revise a decision](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p2/README.md) | Correctly predicted all 36 material changes. Seventeen made the old plan infeasible. |
| [P3 · choose a measurement](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p3/README.md) | Matched the exact three-question optimum in 96 groups. Beat six practical alternatives in each service on mean decision cost. |
| [P4 · construct a method](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p4/RESULTS.md) | In 576 fresh groups EIC used three previous programs to construct a different one for a later task. It made 0 wrong choices in 13,824 paired decisions. Disabling the learned construction rule produced 6,058 errors. |
| [P5 · use earlier methods together](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p5/RESULTS.md) | EIC combined two learned programs on 12 service models. It made no errors in 9,216 decisions. An independent program with the same library tied using less work. The corrected release also rejects duplicate sources. |
| [P6 · find and repair errors](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p6/RESULTS.md) | EIC repaired 100 single faults and left 100 clean cases unchanged. After a correction, it repaired all 20 fresh fault pairs. When asked about partial repairs, it answered 24 correctly and withheld 16. |
| [P7 · improve how EIC learns](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p7/RESULTS.md) | Three consecutive generations each improved on their parent on fresh port, procurement and computing tasks. The last generation reached the same learning target with 74.86–76.63% fewer credits than the original, by service median. All three services used recurring contexts and a shared measurement format. |
| [P8 · sustain improvements across 30 domains](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p8/RESULTS.md) | [All 90 decisions](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p8/MATRIX.md) passed. EIC learned measurement schedules for one more installation in each domain per campaign. At equal optimal service the final planner used 45.93–45.96% fewer credits than the original, including preparation spread over 128 workloads. At 16 workloads all gains reversed. |
| [P9 · deliver work from a written goal](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p9/RESULTS.md) | After [two failed attempts and reader repairs](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p9/REPAIRS.md), EIC completed 128 of 128 fresh projects in each of five unfamiliar families. Every project required a CSV and a revision after the original submission. The same offline solver handled all five families. |
| [P10 · original numerical results](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p10/RESULTS.md) | The reviewers accepted three compact binary64 approximations in five investigated applications. EIC reduced peak error for galaxy photometry, GELU inference and linear water waves. All three exploit repeated squaring. The [two vetoes and feasibility stop](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p10/RESULTS.md#what-failed) remain visible. |
| [P11 · comparison across seven areas](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p11/decisions/RESULTS.md) | **Open.** The [first attempt](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p11/RESULTS.md) tied with model assistance. On new two-stage decision projects standalone EIC scored 13/14 against 14/14 for each digital rival. The subsequent capacity repair passed 16/16 separate fresh local projects. Both reviewers withheld advancement. |

**Next open question** — [P11](#p11--test-for-broadly-superhuman-performance) still requires useful wins against expert teams and leading systems at matched time and cost. The trials lack a human team, total costs, sufficient independent tasks and an observed advantage. [Replay P1–P4](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/verify_milestones.py), [replay P5–P11](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/verify_learning.py) or [open the workspace](07_Workspace/README.md).

**Earlier operating tests** — [Three service pilots](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/pilots/README.md) produced checked plans and explicit missing-data and impossibility results. [Three rounds of learning-rule experiments](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/pilots/SUCCESSORS.md) failed to demonstrate sustained improvement. These earlier results remain part of the record.

**Execution update** — [All eleven reliability checks](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/examiners/audit/README.md) now pass on the revised scorer. The [internal exams](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/examiners/README.md) and [two prospective transfer trials](07_Workspace/RESEARCH_LOOP.md) are recorded. The repair failed to beat the incumbent. The sections below retain the historical starting point and qualification criteria.

**Purpose** — Build a platform that can take an unfamiliar problem, decide what it needs to learn, invent and test a method, and leave the next generation better able to solve other problems. The long-term ambition is independently verified, broadly superhuman research and engineering performance.

**Starting build** — [`d70e8e1`](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/d70e8e14ab050c483cdae46daaf9c58056285e39). P0 is the reference system. Its historical results have been replayed. Review the acceptance thresholds for practical significance and freeze them before each trial. They do not define superintelligence.

**Progress rule** — EIC advances when it demonstrates a new ability under independent testing. Passing a test on a familiar example is insufficient. The examiner must be able to reproduce the improvement on fresh work, explain which change caused it and identify what remains unproven.

**Current position** — EIC can learn procedures, reuse them on fresh jobs and [solve written projects](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p9/WORKSPACE.md) within the tested formats. P9 used five fixed generators, short English requests, structured evidence and CSV deliverables. Arbitrary free-form tasks, original discoveries, expert comparisons and independent operation remain open.

| Decision | Evidence required | Where to start |
| --- | --- | --- |
| Can we trust a reported win? | P0–P1. Independent scoring, equal budgets, reproducible results and rejection of deliberately bad comparisons. | [First work orders](07_Workspace/ENGINEERING_BACKLOG.md#prerequisites-for-a-trustworthy-comparison) and [registered exams](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/examiners/REGISTRATION.md) |
| Can EIC do research? | P2–P4. A checked solution that depended on an experiment and a method EIC devised. | [Integrated build](07_Workspace/ENGINEERING_BACKLOG.md#one-system-from-goal-to-evidence) |
| Does it get better at learning? | P5–P7. Transfer, diagnosis and three successive improvements designed by EIC itself. | [How the learner changes](07_Workspace/INVENTION.md) and [independent tests](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/ACCEPTANCE.md) |
| Does that work broadly? | P8–P9. Repeated gains in all 30 domains and accepted work in five unfamiliar families. | [Thirty domain assignments](07_Workspace/DOMAIN_PLAN.md) |
| Has it earned the larger claim? | P10–P12. Original work, superiority to experts and leading systems, and independent operation. | [Final decisions](#success) |

**Working rule** — Program the means to investigate, test, remember and revise. EIC has to supply the explanation, experiment choice, reasoning procedure and solution. The examiner controls the answer key, budgets and acceptance test. An engineer-written improvement counts as platform engineering. Only a change proposed, built and tested by EIC with a traceable history can count toward self-improvement.

**How to audit the plan** — The [100-point review](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/REVIEW.md) ties each design criterion to evidence an examiner could demand. The [work orders](07_Workspace/ENGINEERING_BACKLOG.md#implementation-sequence-for-p4-through-p7) connect the ontology, proposed modules and tests. The engineering plan can be reviewed before any capabilities are certified.

## What the finished platform must do

A person supplies a goal, limits, available resources and the evidence that would count as success. EIC produces a working solution or an evidence-backed explanation of why it cannot solve the problem. Every run also produces a reproducible experiment log, a cost account and a list of proposed reusable discoveries. An independent evaluator decides which changes earn promotion. A new deployment can be stopped or rolled back.

For example, give EIC an unfamiliar fictional freight network, a delivery target and a budget. Let it identify the unknowns, request observations, model delays, invent a scheduling method, simulate disruptions and return a feasible plan. Then give it a new manufacturing problem with different terminology and constraints. Measure whether its own discoveries help it solve the second problem faster or better. Repeat with problems created by people outside the project.

## P0 · Establish the starting line

**Owner** — Verification engineering. **Status** — Baseline reproduced from saved observations.

The [workspace](07_Workspace/README.md) already runs 30 original profiles across 28 kernel groups. It has persistent evidence, numerical and relational inference, stream procedures, 12 learned operations, operator composition, withdrawal and an independent interpreter. Keep these as executable controls.

| Recorded evaluation | Result | What matters for engineering |
| --- | --- | --- |
| [First study](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/language-profiles.csv) | 3,407 of 3,636 correct versus 3,265 for prior EIC | The new system had more history. Matched voting reached 3,414. |
| [Equal-history follow-up](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/frozen-profiles.csv) | 1,708 of 1,818 versus 1,696 for the first program | All 12 additional correct answers came from D15, battery storage. Matched voting scored 1,707. |
| Follow-up excluding D15 | 1,654 of 1,764 for both programs | The other 29 profiles showed no net gain individually from the expanded language. |

The selected operation gave observations from the requested setting double weight. The platform still relies on engineers to choose the questions, experiment types, basic language and promotion rules. Its current score measures change-direction predictions. A correct prediction alone cannot show that EIC can design a better system.

**Exit check** — Reproduce the [two studies](07_Workspace/EVOLUTION.md), verify the release inventory and run the workspace tests. Archive the exact source, environment, initial state and resource records available for comparison. Record any missing cost measurements as unknown. Treat every published case as development evidence from here forward.

**Open defects at P0** — The reliability examiner passed 4 of 11 checks on the reference build. A malformed comparator could manufacture a win. A single observed symbol could receive weight 1.0, tied leaders were hidden, arithmetic could saturate silently, and the exported qualification could disagree with the sealed study. Require these checks in P1 before relying on any new score. The saved studies still replay. A replay shows that a result can be reproduced, while a defective scoring path can still fail on a new input.

## P1–P4 · Build an autonomous research system

### P1 · Give EIC real problems and an independent examiner

**Build** — Evaluation engineering owns a versioned task interface with observations, permissible actions, resource limits, a primary outcome in native units and hard constraints. A separate process holds hidden cases and scoring. Measure time, compute, memory, experiments, tool calls, prior training and human help. Give every competing method the same applicable limits.

**First tasks** — Use offline rail freight scheduling (D21), water distribution (D04) and manufacturing queues (D17). Measure late minutes per delivered train, pumping energy per 1,000 compliant cubic meters and late minutes per accepted part. Require complete service so withholding work cannot improve a score. Each pilot includes a changed constraint, an infeasible case and a case where more information is needed. Write an independent checker for feasibility and total cost.

**Pass** — The evaluator can replay every score. It detects seeded answer leakage, duplicated task families, altered outcomes, budget overruns and invalid plans. Include a legitimate infeasibility result. Hold the release if the learner can read final cases or change the scoring process.

### P2 · Build one working model of the problem

**Build** — Reasoning engineering connects the [existing methods](07_Workspace/LEARNING.md) through one versioned state. Represent entities, relationships, units, time, uncertainty, resource balances, assumptions and conflicting evidence. Every claim links to its observations and dependent decisions. Predict what would happen under competing actions, including doing nothing.

**Pass** — On the three pilots, preserve decisions under equivalent unit and name changes. Detect inconsistent units, impossible resource balances and missing facts. When an observation is corrected, invalidate every affected conclusion, retain unrelated evidence and recompute the plan. Compare predicted and observed consequences on held-out interventions.

### P3 · Let EIC choose what to investigate

**Build** — Research engineering adds a question generator and experiment planner. EIC lists competing explanations, predicts where they disagree, chooses a permissible experiment, measures the result and revises its beliefs. It stops when the expected benefit of another experiment falls below its cost or the budget is exhausted.

**Pass** — Against random experiments, a fixed schedule and the strongest available conventional experimental design, reach the same solution quality with at least 20% fewer simulator calls on each pilot, or achieve a preregistered improvement at equal cost. Choose which test applies before each campaign. Keep unproductive questions and failed experiments in the record.

### P4 · Invent a reasoning method

**Capability** — EIC discovers a distinction its current reasoning misses, constructs a way to represent it and uses that representation to derive a better decision. [Engineering specification](07_Workspace/INVENTION.md) · [P4 tests](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/ACCEPTANCE.md#p4)

**Build** — Use [BCSO–UBSRL RC-3.0](08_BCSO_Class_Baseline/release/RC-3.0/RELEASE_NOTES.md) to distinguish the unmet need, hypothesis, testable prediction, experiment, algorithm and evidence of usefulness. Supply a checked language for building and testing methods. EIC supplies the method.

1. **P4.1** — Find two cases the current representation treats alike where verified consequences differ. Check data quality and ordinary search first. Generate the question that could change the decision.
2. **P4.2** — Build rival explanations including measurement error and no effect. Predict where they disagree. Select a permitted probe by its expected reduction in decision loss after cost. Seal the prediction before observing the result. Stop if further information cannot justify its cost.
3. **P4.3** — Compare the histories. Generate typed distinctions, state updates and relations. Find a compact representation that separates genuine differences while ignoring irrelevant changes. Identify which information was unavailable to the old language.
4. **P4.4** — Construct a procedure by filling typed gaps from the desired output back to the evidence. Test counterexamples, generalize repeated derivations into rules for producing later programs and verify them with an independent interpreter.

**Pass** — Demonstrate a limitation of the old interface or a certified finite search bound. Show a new executable procedure improves a meaningful outcome on at least three unrelated non-D15 families. Require equal-information controls, removal and restoration tests, and later reuse of the construction rule. Report extra information, faster search, shorter expressions and increased expressiveness separately. Preserve an unsolved problem when no admissible observation can separate the alternatives.

## P5–P8 · Make learning cumulative

### P5 · Transfer a method and discover its limits

**Capability** — EIC determines what can be carried into a different problem and when reuse would be wrong. [P5 tests](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/ACCEPTANCE.md#p5)

**Build** — P5.1 matches typed roles, directed dependencies, units, order and boundary conditions. It proposes a BCSO:0205 translation mapping and searches for cases that would disprove it. UBSRL P012 checks whether the target evidence entitles the requested use. P5.2 compares direct reuse and metered adaptation, composes two independently learned methods, tests each contribution and withdraws failed mappings.

**Pass** — Freeze the library before revealing targets. Use three independently authored sets of at least four unrelated non-D15 families each. After removing the strongest contributor from each set, at least three remaining families must still show useful gains over reset, retrieval disabled, promotion disabled and equal-cost fresh search. A deceptive structural match must trigger a test or refusal. Keep D02–D04 together. Preserve negative transfer in the report.

### P6 · Find the cause of a failure and repair it

**Capability** — EIC identifies a cause, predicts what changing it will fix, performs the repair in isolation and checks for damage elsewhere. [P6 tests](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/ACCEPTANCE.md#p6)

**Build** — P6.1 traces a failed outcome back through evidence, representation, search, memory and execution. Compare divergent steps under controlled replay. P6.2 changes the suspected cause, compares a sham change, reverses the edit and tests fresh cases. On conflicting evidence, reopen competing explanations under P017. If the cause remains unknown, contain the failure and preserve the uncertainty.

**Pass** — Localize at least 80 of 100 hidden faults and verify at least 60 repairs with minimums in all five categories. Permit at most five unnecessary changes on 100 clean cases and zero new critical violations. Require gains on independent natural failures. Demonstrate that withdrawal invalidates affected descendants, leaves unrelated work intact and prevents a stale worker from restoring revoked evidence.

### P7 · Improve the process that learns

**Capability** — EIC independently changes how it acquires a method, then its improved descendant repeats that accomplishment. [P7 tests](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/ACCEPTANCE.md#p7)

**Build** — P7.1 represents the learner’s decisions as an editable graph in an isolated copy. P7.2 forks earlier development decisions at equal cost, measures which alternatives lead to better subsequent learning and uses P4 to synthesize a new selection rule or graph structure. P7.3 tests the frozen successor against its parent and original eligible ancestor. Cross the old and new learning rules with old and new memory, then repeat with task memory empty.

**Pass** — Three consecutive EIC-authored generations must each deliver better verified outcomes at equal lifetime cost and reach the same quality with a lower confidence limit above 10% cost savings against both references. Require fresh unrelated task families, preserved earlier abilities, removal and restoration evidence and the benefit after resetting task-specific memory. Charge all failed proposals. A human-supplied repair starts a new engineering baseline.

**Limits** — EIC may propose representations and changes to its learning rules. The examiner controls the objective, benchmark, acceptance thresholds, costs, permissions and release. A child that needs an operation outside the checked kernel must produce a falsifiable capability request. That is a documented limit on autonomous progress.

### P8 · Sustain improvement across all 30 domains

**Build** — Platform engineering adds long-running research queues, checkpoint recovery, memory consolidation, cost accounting, regression checks and reversible releases. Extend the three pilot interfaces to the full [30-domain catalog](06_Competitive_Validation/phase_i/protocols/domains.json). Define one meaningful service outcome and protected limits per domain before scoring it.

**Pass** — Complete three fresh campaigns across all 30 domains. Test a frozen successor against its parent and the original eligible reference in each campaign. Every domain must meet all service constraints and improve on its declared quality or efficiency endpoint in all three campaigns. Use the [domain comparison rules](07_Workspace/DOMAIN_PLAN.md#counting-progress) when P0 cannot perform a task. Choose an efficiency endpoint before testing for ceiling cases. Report any unresolved domain separately. Rehearse interruption, recovery and rollback without losing evidence or duplicating actions.

## P9–P12 · Establish what the platform can do outside the original research setting

### P9 · Solve unfamiliar work from a goal

**Build** — Product and reasoning engineering combine problem intake, model building, tool use, simulation, experiment design and solution verification in a single project. Accept conflicting documents, data tables, diagrams and executable specifications. Return a checked artifact, an explanation of its limits and the evidence behind it. Separate any external action from the proposed solution.

**Pass** — Outside authors supply five new families absent from the curriculum, including a project whose requirements change after work begins. Deliver a usable artifact in each family, pass all critical checks and meet the agreed quality and resource limits in at least 90% of independent projects per family. Run from a written goal without engineer-written task adapters, solution hints or manual selection of the best run.

### P10 · Produce original discoveries

**Build** — Research engineering gives EIC a way to record a falsifiable hypothesis, search for counterexamples, compare prior work, propose an experiment and issue a reproducible result with uncertainty and failure conditions. Keep unsuccessful attempts in the denominator.

**Pass** — Independent specialists confirm at least three useful discoveries in unrelated fields. Each needs a documented prior-art search, a test specified before new observations, a material improvement over the strongest known method for that task and replication by a group that did not develop the discovery. A renamed method, new syntax for an old rule or recovery of a known solution does not count as an original discovery.

### P11 · Test for broadly superhuman performance

**Build** — Independent evaluation leads commission confidential challenges across scientific inference, engineering design, planning, software construction, quantitative reasoning, learning unfamiliar systems and long-horizon research. Include tasks created after the candidate is frozen. Recruit expert teams and obtain actual competing systems. Let experts use their normal authorized tools, including AI assistance. Document the strongest available alternatives and every access gap.

**Pass** — In each area, exceed the strongest expert team and eligible system by a prespecified useful margin under both matched elapsed time and matched total cost. Require the statistical rule below, all critical checks, and independent reproduction on a second newly authored suite. An area without adequate competitors or sample size stays open. A combined average cannot cover a failed area.

### P12 · Deliver a platform other people can operate

**Build** — Release engineering packages the runtime, source and asset requirements, isolated execution, project separation, resource accounting, backups, restoration, authorization, audit exports and a reproducible evaluator. Separate model, operator and software versions. Provide an offline installation test and an incident procedure.

**Pass** — Two unaffiliated teams independently install from clean machines, reproduce a prior study, run a new project from a goal, test a proposed upgrade, reject an intentionally bad candidate, recover after interruption and restore the prior version without assistance from the authors. Require independent review of data handling and operational controls before any deployment outside the evaluation environment.

## Who tests EIC and who can change it

| Role | Responsibility | What the builders receive |
| --- | --- | --- |
| Transfer examiner | Create tasks with unfamiliar relationships and score generalization. | Development failures first, locked results after candidate freeze. |
| Adaptation examiner | Change timing, regimes and assumptions. Include stationary controls. | Per-family comparisons, regressions and resource use. |
| Reliability examiner | Try malformed evidence, unit changes, false confidence, missing controls and failed rollback. | Reproductions and executable regression tests. |
| Engineering team | Fix the underlying mechanism, document tradeoffs and freeze one candidate. | Development cases and published evidence only before final scoring. |
| Independent custodian and external specialists | Hold final tasks, adjudicate science and compare humans and systems for P9–P12. | Commitments before testing and an independent signed report after testing. |

Three AI examiners have started the first three roles in a shared environment. They provide adversarial engineering feedback. Institutional independence requires separate people, infrastructure, custody and authority. The [external replication kit](08_External_Replication/README.md) is a useful model for registrations, deviation logs and witnessed runs. Its existing results cover different questions. The [staffing plan](07_Workspace/ENGINEERING_BACKLOG.md#who-does-the-work) assigns responsibility for putting that outside team in place.

The first [registered diagnostic trials](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/examiners/REGISTRATION.md) cover transfer and adaptation. Original EIC answered 162 of 400 and 283 of 600 development questions correctly. Exact-setting voting scored 164 and 300 respectively. The [frozen learner passed both internal exams](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/examiners/README.md). In fresh native experiments the imported method then lost 21 of 606 forecasts relative to the incumbent. These are synthetic prediction tasks. Even a pass on both leaves the three operational pilots and subsequent phases open.

### One improvement cycle

1. **Examiner** — Commit to task lineages, hidden cases, scoring code, simple baselines, resource caps and pass criteria. Supply separate development cases. Never put final answers or evaluation code in the learning process.
2. **Builder** — Reproduce the failure. Add the smallest general capability that addresses it. Record earlier and new results, including losses. Exclude task names, case IDs, expected answers and domain-specific decision rules from the learner.
3. **Release engineer** — Freeze code, learned state and environment. Submit a single candidate. Timeouts, abstentions and missing runs stay visible. A broken comparison invalidates a claim of superiority.
4. **Examiner** — Score the untouched cases once. Return paired raw results, costs and regressions. Move revealed cases into the regression suite. A later candidate requires new hidden cases.
5. **Approver** — Promote only the capability supported by evidence. Preserve the prior build and dependency graph. On failure, retain the evidence, isolate the cause and return to the relevant phase. Never change a threshold after seeing the score.

For confirmatory transfer and superiority claims, independent task lineages are the units. Repeated seeds on one underlying problem do not multiply the evidence. Freeze the primary metric, practical margin, non-regression limits, sample size, comparison roster and failure rules before each trial. Use the repository's [paired transfer design](06_Competitive_Validation/phase_i/protocols/transfer/README.md) where appropriate, with simultaneous 95% intervals and correction across planned comparisons. Require the lower confidence limit to clear the practical margin. Set margins in real units with domain specialists. The [30 domain contracts](06_Competitive_Validation/phase_i/protocols/README.md) still require individual qualification.

## How a capability is earned

Advance only on a demonstrated accomplishment. A phase number identifies a capability. A prototype, a merged change or an experiment count cannot close a phase. Builders may develop components in parallel. A reviewer can certify a capability only after the [listed prerequisites](07_Workspace/ENGINEERING_BACKLOG.md#work-orders-through-release) hold for the tested version.

| Decision | What must happen |
| --- | --- |
| Demonstrated | Attach the frozen candidate, parent, task commitments, raw attempts, costs, comparisons, removal tests and independent verdict. Identify exactly which claim is supported. |
| Failed | Save a minimal failure, assign the missing capability, repair its general mechanism and return with new hidden cases. Retain the previous qualified version. |
| Inconclusive | Record the missing evidence or uncertainty. Improve the measurement or secure an eligible comparator. The capability stays open. |
| Regressed | Withdraw the affected claim and suspend dependent claims. Restore the last qualified version. Recheck the dependency chain before reinstatement. |

**Next accomplishment** — P11 requires independent comparisons to actual expert teams and competing systems. The P10 evidence covers compact numerical formulas within registered budgets. Broad superiority and independent platform operation remain open.

## Success

**Engineering success** means independent users can run EIC from a goal through verified delivery and repeated, reversible self-improvement. **Scientific success** means outside groups repeatedly confirm broad superiority over expert teams and leading systems, generalization to unfamiliar work and useful original discoveries. Publish the complete evidence, scope, unsuccessful comparisons and limitations. Passing a finite battery of tests supports a bounded claim about the tested capabilities.

**Historical priority** is a separate question. Preserve dated releases, registrations and independent witness records. Commission an external review of earlier comparable systems under the same published definition. Claim priority only to the extent that the evidence supports it. If the record is incomplete, publish the demonstrated capability and leave priority unresolved.
