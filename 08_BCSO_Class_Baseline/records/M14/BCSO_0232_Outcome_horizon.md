---
id: BCSO:0232
label: Outcome horizon
module: M14
parent: Temporal specification
constraints: A22, A46, A49
predicates: none
links:
  - BCSOR:001 BCSO:0024 | part of: an outcome specification includes its outcome horizon
  - BCSOR:001 BCSO:0262 | part of: a causal effect estimate declares the horizon of its outcome
  - BCSOR:001 BCSO:0234 | part of: an outcome assessment is made at a stated horizon
---
# BCSO:0232 Outcome horizon

## 1. Identity
ID BCSO:0232, label Outcome horizon, module M14 Temporal Semantics, RC-3.0 parent Temporal specification.
RC-3.0 definition: "Time point or interval at which an outcome is evaluated."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A temporal specification attached to an outcome specification or assessment. Parent Temporal specification fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the outcome, its anchor (injury, randomisation, admission) and the time point or interval of evaluation. "All-cause mortality at 30 days from randomisation" and "death from exsanguination within 24 hours" are instances.
- Decision horizon BCSO:0231: the period considered when deciding; outcome horizon is when the result is judged.
- Recovery horizon BCSO:0167: interval over which recovery must persist; an outcome horizon can be a single time point.
- Duration BCSO:0222: how long something lasted; outcome horizon is when to look.
- Outcome realization BCSO:0233 and Outcome assessment BCSO:0234: the realized outcome and the judgment of it (A46); the horizon fixes when the judgment is made.

## 4. Necessary conditions
- An outcome to evaluate.
- An anchor time.
- A time point or interval after the anchor.

## 5. Required attributes
- `outcome_ref`, `anchor`, `point` or `interval`, `unit`, `competing_events_rule`, `censoring_rule`.

## 6. Connections
- is_a Temporal specification (release parent, upper level).
- part of (BCSOR:001) BCSO:0024 Outcome specification: reverse reading of the specification's has part link; 24-hour and 30-day horizons.
- part of (BCSOR:001) BCSO:0262 Causal effect estimate: A49 requires the horizon in every estimand.
- part of (BCSOR:001) BCSO:0234 Outcome assessment: an assessment states the time at which it was made.

## 7. Domain profile bindings
Not warranted: horizons such as 28-day or 30-day mortality are trial-specific choices rather than concepts with a clean neutral external code.

## 8. Physiological exemplar
In the PROPPR trial of plasma, platelet and red cell ratios in severe trauma, neither 24-hour nor 30-day all-cause mortality differed significantly between the 1:1:1 and 1:1:2 groups, but fewer patients in the 1:1:1 group died of exsanguination within 24 hours [S1, moderate]. The CRASH-2 trial used death in hospital within four weeks of injury as its primary outcome [S2, high]. The same intervention looks different at different horizons.

## 9. Failure and pathophysiology
Reasoning fails when an effect at one horizon is reported as an effect at another, when early horizons are dominated by exsanguination and late ones by multi-organ failure and sepsis, and when survivor bias at early horizons is ignored (patients must survive long enough to receive a high ratio) [S1, moderate] [authoring judgment].

## 10. Observables and measurement
The outcome is observed at the horizon; loss to follow-up before the horizon is censoring and must be handled, not dropped. [authoring judgment]

## 11. Temporal behaviour
Fixed in advance for a trial or a profile; multiple horizons can coexist for one outcome. [authoring judgment]

## 12. Clinical reasoning use
Question: when is success or failure judged? It prevents reading early haemodynamic stability as survival, and prevents a 24-hour effect being cited as a 30-day effect [S1, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: the horizon is a property of how outcomes are judged, and the intervention evidence belongs to the intervention records that cite it.

## 14. Non-biological realization
Evaluation horizons in software reliability (failure rate at 30 days after release) or forecasting skill at a stated lead time. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
For outcome Y and anchor t₀, Y_H = Y(t₀ + H) for a point horizon, or Y_[t₀, t₀+H] = 1[event in (t₀, t₀+H]] for an interval; estimands are indexed by H, for example P(death by H | treatment) − P(death by H | control). [authoring judgment]

## 16. Parameters and ranges
- PROPPR early co-primary horizon | H_24 | 24 | h | [S1, moderate]
- PROPPR late co-primary horizon | H_30 | 30 | days | [S1, moderate]
- CRASH-2 primary outcome horizon | H_crash2 | 4 | weeks | [S2, high]

## 17. Computational realization
An `OutcomeHorizon` {outcome_ref, anchor, point or interval, unit, censoring_rule}. RT05 evaluates outcome assessments only at or after the horizon; RT12 records the horizon in every estimand for replay; claims at one horizon are not projected to another. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Outcome horizon in its release source basis; recovery horizons used by P009 are a separate class, Recovery horizon BCSO:0167.

## 19. Executable check
`validate_outcome_horizon(h)` requires an outcome, an anchor and a time with unit. It refuses an outcome assessment dated before its horizon, refuses an effect estimate with no horizon (A49), and refuses to reuse an effect stated at one horizon as evidence at a different horizon.

## 20. Falsifier
If treatment effects in haemorrhage trials were stable across 24-hour and 30-day horizons in general, the record's insistence that horizon is part of every estimand would be overcautious for this domain, though still required by A49.

## 21. Competency questions
- At what time, from what anchor, is this outcome judged?
- Does the cited effect apply at the horizon now in question?
- How are deaths or losses before the horizon handled?

## 22. Axiom bindings
- A22 Recovery persistence: recovery claims need a horizon; this class supplies the evaluation time for outcomes generally.
- A46 Outcome realization distinction: specification, realization and assessment are distinct, and the horizon fixes when assessment happens.
- A49 Estimand declaration: causal estimates must state the horizon.

## 23. Source register
- S1: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5), 471 to 482.
- S2: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734), 23 to 32.

## 24. Known gaps and limitations
Overlap with Recovery horizon BCSO:0167 is semantic: the RC-2.2 core, carried into RC-3.0 places both under Temporal specification, not one under the other. A competing-risks treatment is left to profiles.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
