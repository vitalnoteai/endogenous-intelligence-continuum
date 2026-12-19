---
id: BCSO:0024
label: Outcome specification
module: M02
parent: Information content entity
constraints: A46, A22
predicates: none
links:
  - BCSOR:064 BCSO:0233 | maps to: an outcome specification is instantiated by an outcome realization
  - BCSOR:001 BCSO:0232 | has part: an outcome specification includes its outcome horizon
  - BCSOR:088 BCSO:0266 | has objective: an outcome is specified for an objective
---
# BCSO:0024 Outcome specification

## 1. Identity
ID BCSO:0024, label Outcome specification, module M02 Function & State, RC-3.0 parent Information content entity.
RC-3.0 definition: "A prespecified state, event, measure, distribution, or evaluative endpoint designated for assessment after a process, exposure, or intervention."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: an endpoint written down in advance. Parent fits. [authoring judgment]

## 3. Scope and distinctions
- Outcome realization BCSO:0233: what actually happened.
- Outcome assessment BCSO:0234: the judgment comparing realization with specification.
- Target state BCSO:0018: a region to hold during care; an outcome specification is assessed after.
A46 requires the three outcome classes to stay distinct.

## 4. Necessary conditions
- Prespecified (before the process, exposure or intervention).
- Designated for assessment after it.

## 5. Required attributes
- `measure`, `horizon`, `criterion`, `population_or_system`, `specified_at`, `specified_by`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- maps to (BCSOR:064) BCSO:0233 Outcome realization: the specification is instantiated by what happens.
- has part (BCSOR:001) BCSO:0232 Outcome horizon: 24-hour and 30-day horizons.
- has objective (BCSOR:088) BCSO:0266 Objective: survival.

## 7. Domain profile bindings
Not warranted: outcome specifications are study or care-plan specific; standard outcome sets exist but are bound in domain profiles.

## 8. Physiological exemplar
Not warranted: an outcome specification is a written endpoint rather than a physiological entity; the physiology appears in the measures it names.

## 9. Failure and pathophysiology
Specifying outcomes after seeing results (outcome switching) biases conclusions; prespecification is the defence [S1, high].

## 10. Observables and measurement
Not warranted: the specification is written, not measured; its named measures are measured when the outcome is realized.

## 11. Temporal behaviour
Each specification carries a horizon; trauma trials commonly specify 24-hour and 30-day mortality because exsanguination deaths cluster early [S2, high].

## 12. Clinical reasoning use
Writing the endpoint and horizon before treatment ("haemostasis within 24 hours") makes later success or failure judgeable instead of reinterpreted. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an outcome specification defines how interventions are judged; it is not itself acted on by them.

## 14. Non-biological realization
A service-level objective with a measurement window; identity/reuse. [authoring judgment]

## 15. Mathematical representation
A triple (measure m, horizon H, criterion c) where c is a predicate on m evaluated at H. [authoring judgment]

## 16. Parameters and ranges
- exemplar primary trauma-trial horizons | H | 24 and 720 | h | [S2, high]

## 17. Computational realization
An immutable `OutcomeSpec` stored before the intervention event in RT06; RT05 refuses to evaluate an outcome whose specification was written after the intervention; RT11 schedules assessment at the horizon. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Outcome specification as a source; P009 Recovered uses recovery criteria (M10) rather than this class directly.

## 19. Executable check
`register_outcome(spec)` refuses a specification without measure, horizon or criterion, or timestamped after the intervention it evaluates.

## 20. Falsifier
If assessments using the specification disagree with independent expert judgment about whether the endpoint was met, the criterion is ambiguous.

## 21. Competency questions
- What did we say success would look like, and by when?
- Was this endpoint fixed before treatment started?

## 22. Axiom bindings
- A46 Outcome realization distinction: specification, realization and assessment stay distinct.
- A22 Recovery persistence: recovery outcomes need criteria and a horizon.

## 23. Source register
- S1: Chan AW et al., 2013, SPIRIT 2013 statement: defining standard protocol items for clinical trials, Annals of Internal Medicine 158(3).
- S2: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5).

## 24. Known gaps and limitations
The RC-2.2 core, carried into RC-3.0 numbers this class 0024 but its siblings 0233 and 0234 much later, which suggests they were added in a later revision; the record treats them as one triad.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
