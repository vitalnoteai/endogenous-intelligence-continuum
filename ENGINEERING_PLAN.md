# EIC engineering plan from P0 to success

**Purpose** — Build a platform that can take an unfamiliar problem, decide what it needs to learn, invent and test a method, and leave the next generation better able to solve other problems. The long-term ambition is independently verified, broadly superhuman research and engineering performance.

**Starting build** — [`d70e8e1`](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/d70e8e14ab050c483cdae46daaf9c58056285e39). P0 is the reference system. Its historical results have been replayed. P1 has early examiner findings. No later phase has qualified. The acceptance thresholds are engineering proposals. Review them for practical significance and freeze them before each trial. They do not define superintelligence.

**Progress rule** — EIC advances when it demonstrates a new ability under independent testing. Passing a test on a familiar example is insufficient. The examiner must be able to reproduce the improvement on fresh work, explain which change caused it and identify what remains unproven.

**Current position** — EIC learns procedures and predicts the direction of changes. The first useful product is a researcher that can take a goal, find a missing fact, test an explanation, deliver a checked plan and reuse what it learned. At P7, EIC must repeatedly improve how it learns. The program continues through broad application, original discoveries, expert comparisons and independent operation.

| Decision | Evidence required | Where to start |
| --- | --- | --- |
| Can we trust a reported win? | P0–P1. Independent scoring, equal budgets, reproducible results and rejection of deliberately bad comparisons. | [First work orders](07_Workspace/ENGINEERING_BACKLOG.md#prerequisites-for-a-trustworthy-comparison) and [registered exams](07_Workspace/verification/examiners/REGISTRATION.md) |
| Can EIC do research? | P2–P4. A checked solution that depended on an experiment and a method EIC devised. | [Integrated build](07_Workspace/ENGINEERING_BACKLOG.md#one-system-from-goal-to-evidence) |
| Does it get better at learning? | P5–P7. Transfer, diagnosis and three successive improvements designed by EIC itself. | [Responsibilities and dependencies](07_Workspace/ENGINEERING_BACKLOG.md#work-orders-through-release) |
| Does that work broadly? | P8–P9. Repeated gains in all 30 domains and accepted work in five unfamiliar families. | [Thirty domain assignments](07_Workspace/DOMAIN_PLAN.md) |
| Has it earned the larger claim? | P10–P12. Original work, superiority to experts and leading systems, and independent operation. | [Final decisions](#success) |

**Working rule** — Program the means to investigate, test, remember and revise. EIC has to supply the explanation, experiment choice, reasoning procedure and solution. The examiner controls the answer key, budgets and acceptance test. An engineer-written improvement counts as platform engineering. Only a change proposed, built and tested by EIC with a traceable history can count toward self-improvement.

## What the finished platform must do

A person supplies a goal, limits, available resources and the evidence that would count as success. EIC produces a working solution or an evidence-backed explanation of why it cannot solve the problem. Every run also produces a reproducible experiment log, a cost account and a list of proposed reusable discoveries. An independent evaluator decides which changes earn promotion. A new deployment can be stopped or rolled back.

For example, give EIC an unfamiliar fictional freight network, a delivery target and a budget. Let it identify the unknowns, request observations, model delays, invent a scheduling method, simulate disruptions and return a feasible plan. Then give it a new manufacturing problem with different terminology and constraints. Measure whether its own discoveries help it solve the second problem faster or better. Repeat with problems created by people outside the project.

## P0 · Establish the starting line

**Owner** — Verification engineering. **Status** — Baseline reproduced from saved observations.

The [workspace](07_Workspace/README.md) already runs 30 original profiles across 28 kernel groups. It has persistent evidence, numerical and relational inference, stream procedures, 12 learned operations, operator composition, withdrawal and an independent interpreter. Keep these as executable controls.

| Recorded evaluation | Result | What matters for engineering |
| --- | --- | --- |
| [First study](07_Workspace/verification/continuum/language-profiles.csv) | 3,407 of 3,636 correct versus 3,265 for prior EIC | The new system had more history. Matched voting reached 3,414. |
| [Equal-history follow-up](07_Workspace/verification/continuum/frozen-profiles.csv) | 1,708 of 1,818 versus 1,696 for the first program | All 12 additional correct answers came from D15, battery storage. Matched voting scored 1,707. |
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

### P4 · Let EIC invent methods and representations

**Build** — Language engineering extends the [current interpreter](07_Workspace/bridge/continuum/language/runtime.py) with typed collections, relations, conditional procedures, bounded iteration and composition. EIC proposes new representations and executable procedures from recurring failures. It must state the assumptions, estimated cost and a test that could disprove each proposal. Check generated methods in isolated, disposable workers with independent execution and resource limits.

**Pass** — A learned operation improves an actual task outcome on at least three unrelated non-battery families. Removing that operation removes the gain. Compare with the [original eligible reference](07_Workspace/DOMAIN_PLAN.md#counting-progress), equal-history search without reusable definitions, matched voting where applicable and the strongest task-specific solver. Reject aliases, answer tables and improvements explained by extra compute.

## P5–P8 · Make learning cumulative

### P5 · Prove transfer

**Build** — Learning engineering stores each verified method with its prerequisites, units, dependencies, failure cases and cost. EIC decides when to reuse, adapt or reject it. Train on source families and freeze a library before revealing target families. Hold out entire mechanisms and source lineages. D02–D04 share a kernel and count together.

**Pass** — Run three independently authored target sets, each with at least four unrelated non-D15 families. In each, show gains on at least three such families after removing the largest contributor. Compare against reset memory, retrieval disabled, promotion disabled and a fresh solver with the same evidence. Require gains to survive the [transfer controls](06_Competitive_Validation/phase_i/protocols/transfer/README.md). Failures to transfer must change the recorded conditions of use.

### P6 · Make EIC diagnose its own mistakes

**Build** — Reliability engineering records decisions and alternative paths. EIC replays failures, changes one assumption or component at a time, predicts what a repair should fix and checks the repair on fresh cases. Distinguish errors in observations, models, search, memory and execution.

**Pass** — On 100 blinded, deliberately introduced faults spanning those five sources, localize at least 80, repair at least 60 and introduce zero new critical violations. Include clean cases to detect unnecessary repairs. A separate evaluator must confirm the repairs also help on naturally occurring failures.

### P7 · Improve the learning process itself

**Build** — Systems engineering gives EIC a research copy of its own search, representation, memory and experiment-selection components. It proposes a change, predicts the effect, builds a candidate and trains parent and candidate from matched starting conditions. Keep the evaluator, budgets, credentials, authority and release mechanism outside the candidate's control.

**Pass** — Three successive EIC-authored generations each beat their immediate parent and the original eligible reference on independently refreshed tasks at equal lifetime cost. Each generation must also reach a fixed quality target with fewer observations or less compute than its parent. Disable the changed component and repeat to attribute the gain. Any failed generation stays recorded. Roll back and restart the consecutive-success count.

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

The first [registered diagnostic trials](07_Workspace/verification/examiners/REGISTRATION.md) cover transfer and adaptation. Original EIC answered 162 of 400 and 283 of 600 development questions correctly. Exact-setting voting scored 164 and 300 respectively. The 400 and 800 reserved cases remain unscored. These are synthetic prediction tasks. Even a pass on both leaves the three operational pilots and subsequent phases open.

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

**Next accomplishment** — A separate examiner can reproduce a genuine win, reject a fabricated win and explain the difference from the evidence. EIC must then build a model and use an experiment it selected to improve a checked operational plan. The larger program remains open until the full set of capabilities is demonstrated together.

## Success

**Engineering success** means independent users can run EIC from a goal through verified delivery and repeated, reversible self-improvement. **Scientific success** means outside groups repeatedly confirm broad superiority over expert teams and leading systems, generalization to unfamiliar work and useful original discoveries. Publish the complete evidence, scope, unsuccessful comparisons and limitations. Passing a finite battery of tests supports a bounded claim about the tested capabilities.

**Historical priority** is a separate question. Preserve dated releases, registrations and independent witness records. Commission an external review of earlier comparable systems under the same published definition. Claim priority only to the extent that the evidence supports it. If the record is incomplete, publish the demonstrated capability and leave priority unresolved.
