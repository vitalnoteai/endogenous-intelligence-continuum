---
id: BCSO:0828
label: Learning cycle
module: M27
parent: Process aggregate
constraints: A21, A26, A33, A35, A39
predicates: none
links:
  - BCSOR:001 BCSO:0236 | has part: capture of data from routine practice (observation and measurement acts in care)
  - BCSOR:001 BCSO:0813 | has part: conversion of practice data and evidence into revised knowledge claims
  - BCSOR:001 BCSO:0831 | has part: at model level, the revision of a deployed model in response to drift or new evidence
  - BCSOR:064 BCSO:0038 | maps to: at the level of a health system the cycle is an adaptive control loop that adjusts its own decision rules from observed results
  - BCSOR:002 BCSO:0001 | process of: the health system, organization or deployed AI system in which the cycle runs
  - BCSOR:059 BCSO:0179 | governed by: data-use, privacy and change-governance policies
---
# BCSO:0828 Learning cycle

## 1. Identity
ID BCSO:0828, label Learning cycle, module M27 Knowledge Generation & Learning Systems, release parent Process aggregate (RC-3.0 draft, Tier 2).
Definition: "A process aggregate in which data from practice are converted to knowledge, knowledge is implemented as practice change, and results are fed back as new data."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process aggregate: data capture, analysis, knowledge update, implementation and renewed data capture, closed into a loop. The loop is what distinguishes it from a pipeline. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: a learning health system cycle in which sepsis outcomes are captured from the electronic record, analysed, used to revise the sepsis pathway, and re-measured; a deployed prediction model monitored, recalibrated and redeployed; a data flywheel for an AI product.
- Innovation pipeline (BCSO:0824, Tier 2): directed from invention to adoption; the cycle is closed over practice.
- Knowledge update BCSO:0813 and Knowledge implementation (BCSO:0827, Tier 2): parts (afferent conversion and efferent arm).
- Evidence surveillance (BCSO:0819, Tier 2): the afferent watch on external evidence; part of the cycle.
- Learning BCSO:0672 and Adaptive control BCSO:0038: the same loop structure in one agent or one controller; the cycle is the organizational-scale counterpart (A37 keeps scales distinct).
- Care episode BCSO:0185: a single patient's care; its data feed the cycle.

## 4. Necessary conditions
- Data from practice are captured.
- They are converted to knowledge (analysis, update of claims or models).
- The knowledge is implemented as practice change, and the results of that change are captured as new data. If any arm is missing, the loop is open: research without implementation, or implementation without measurement.

## 5. Required attributes
- `cycle_id`, `system_ref` (organization or AI system), `question` or domain, `data_sources[]`, `analysis_method`, `knowledge_updates[]`, `implementations[]`, `outcome_measures[]`, `cycle_time`, `iteration_number`, `governance_refs[]`, `started_at` (A02), `status`.

## 6. Connections
- is_a Process aggregate (release parent, upper level).
- has part (BCSOR:001) BCSO:0236 Observation act: data capture in practice.
- has part (BCSOR:001) BCSO:0813 Knowledge update: conversion to knowledge.
- has part (BCSOR:001) BCSO:0831 Model updating: the model-level conversion step.
- maps to (BCSOR:064) BCSO:0038 Adaptive control: the same loop at controller scale.
- process of (BCSOR:002) BCSO:0001 System: the system in which it runs.
- governed by (BCSOR:059) BCSO:0179 Policy.
- Incoming: BCSO:0819 Evidence surveillance and BCSO:0827 Knowledge implementation are part of it.

## 7. Domain profile bindings
Not warranted: the learning health system is a concept from policy and informatics literature with no terminology code matching it in a named domain profile.

## 8. Physiological exemplar
A widely implemented proprietary sepsis prediction model was deployed in many hospitals; an external validation in one health system found an area under the receiver operating characteristic curve of 0.63, well below the developer's reported performance [S3, high]. In a closed learning cycle, that measurement (data from practice) becomes knowledge (the model underperforms here), which is implemented (recalibrate, retrain or withdraw the alert), and outcomes after the change are measured again. The learning health system was proposed as exactly this loop at the scale of a health system [S1, high] [S2, high].

## 9. Failure and pathophysiology
The cycle fails by being open (data analysed but never acted on, or changes made but never measured), by slow cycle time, by feedback loops where the model's own outputs shape the data it later learns from [S4, high], by learning from biased practice data, and by unauthorized changes during the loop. [authoring judgment] on the taxonomy beyond S4.

## 10. Observables and measurement
Cycle time (data to implemented change to re-measurement), number of completed iterations, outcome trend across iterations, and the fraction of analyses that led to a practice change. Model-level observables include performance before and after each update [S3, high]. [authoring judgment] on cycle metrics.

## 11. Temporal behaviour
Iterative; cycle time from weeks (software) to years (guideline-driven practice). Each iteration should move outcomes toward target; oscillation or drift signals a problem with the loop. [authoring judgment]

## 12. Clinical reasoning use
Question: is this pathway or model being measured in our own practice and revised when it underperforms? The error from ignoring the class is running a deployed model or pathway open-loop, as with a sepsis model whose local performance is never measured [S3, high].

## 13. Intervention and pharmacological evidence
Not warranted: the cycle organizes knowledge change; evidence about specific interventions belongs to the claims and implementations it contains.

## 14. Non-biological realization
A data flywheel: deploy a model, log outcomes, retrain or recalibrate, redeploy under change control. Hidden feedback loops in such systems are a known source of failure [S4, high]. Mapping kind: control; TM2. [authoring judgment]

## 15. Mathematical representation
Iteration k: D_k = observe(practice_k); K_{k+1} = update(K_k, D_k); practice_{k+1} = implement(practice_k, K_{k+1}); outcome y_k = f(practice_k). The cycle is a discrete-time adaptive control loop; convergence requires that update and implementation move y_k toward target without destabilizing the data process. [authoring judgment]

## 16. Parameters and ranges
- external-validation AUROC of a deployed proprietary sepsis model, motivating a cycle iteration | AUROC_ESM_Wong | 0.63 | dimensionless | [S3, high]
- target cycle time from data capture to re-measurement | T_cycle | profile-defined | months | [authoring judgment]

## 17. Computational realization
A `LearningCycle` record linking iterations, each with data snapshot, knowledge updates, implementations and outcome measures, in RT06 (event-sourced state store). RT11 (monitor) captures outcomes; RT09 (assurance kernel) enforces that implementations follow change control (A33); RT12 replays any iteration from pinned data and versions; RT05 (semantic validator) flags open loops. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0828 in its source basis; its parts reach P006, P014 and P017 through updates, versions and new evidence.

## 19. Executable check
`validate_cycle(c)` requires system, data sources, at least one knowledge update and one implementation per completed iteration, and outcome measures. It refuses an iteration marked complete with no post-change measurement (open loop), refuses an implementation in the cycle without change control reference, and flags a model whose own outputs feed its training data without a declared mitigation.

## 20. Falsifier
If organizations running closed learning cycles showed no faster improvement in measured outcomes, or no faster detection of underperforming models, than organizations without them, the class would not be doing the work claimed.

## 21. Competency questions
- Which iterations has this cycle completed, and what changed in each?
- Is the loop closed: was each change measured?
- Do model outputs feed the model's own training data?

## 22. Axiom bindings
- A21 Adverse response monitoring: each iteration watches harms as well as benefits.
- A26 Audit reconstructability: each iteration's data, updates and changes are reconstructable.
- A33 No hidden semantic mutation: automated learning proposes changes; authoritative changes need governance.
- A35 Version provenance: each iteration names the knowledge and model versions it used and produced.
- A39 Model-error allowance: the cycle exists because models and pathways can be wrong in deployment.

## 23. Source register
- S1: Olsen LA, Aisner D and McGinnis JM (eds), Institute of Medicine, 2007, The Learning Healthcare System: Workshop Summary, National Academies Press, Washington DC.
- S2: Friedman CP, Wong AK and Blumenthal D, 2010, Achieving a nationwide learning health system, Science Translational Medicine 2(57):57cm29.
- S3: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.
- S4: Sculley D et al., 2015, Hidden technical debt in machine learning systems, Advances in Neural Information Processing Systems 28; pages to confirm.

## 24. Known gaps and limitations
Release finding: the definition says "data from practice", which excludes cycles driven by external evidence; evidence surveillance is linked as a part, which slightly widens the definition. The mapping to Adaptive control BCSO:0038 uses BCSOR:064, a translation relation, because no cross-scale "same structure" relation exists; A37 applies.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
