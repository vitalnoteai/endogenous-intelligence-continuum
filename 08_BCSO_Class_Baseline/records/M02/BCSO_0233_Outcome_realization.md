---
id: BCSO:0233
label: Outcome realization
module: M02
parent: Entity or process
constraints: A46, A47
predicates: none
links:
  - BCSOR:064 BCSO:0024 | maps to: a realization instantiates or is evaluated against a specification
  - BCSOR:060 BCSO:0096 | recorded in: the realization is documented in an observation record
  - BCSOR:044 BCSO:0234 | precedes / follows: the realization precedes its assessment
---
# BCSO:0233 Outcome realization

## 1. Identity
ID BCSO:0233, label Outcome realization, module M02 Function & State, frozen parent Entity or process.
Frozen definition: "A realized state, event, quality, or process that instantiates or is evaluated against an outcome specification."
Development record. RC-2.2 frozen definition controls.

## 2. Ontological category
Whatever actually happened: a state, event, quality or process, which is why the frozen parent is the broad "Entity or process". [authoring judgment]

## 3. Scope and distinctions
- Outcome specification BCSO:0024: what was prespecified.
- Outcome assessment BCSO:0234: the judgment comparing the two.
- Observed response BCSO:0148: a response to an intervention; an outcome realization is the endpoint, whether or not attributable.

## 4. Necessary conditions
- Something actually realized (not predicted).
- Linked to an outcome specification it instantiates or is evaluated against.

## 5. Required attributes
- `spec_ref`, `what` (state, event, quality or process), `when`, `observed_by`, `record_ref`.

## 6. Connections
- is_a Entity or process (frozen parent, upper level).
- maps to (BCSOR:064) BCSO:0024 Outcome specification: survival at 30 days instantiates the 30-day survival endpoint.
- recorded in (BCSOR:060) BCSO:0096 Observation record: the discharge or death record.
- precedes / follows (BCSOR:044) BCSO:0234 Outcome assessment: realization comes before the assessment of it.

## 7. Domain profile bindings
Not warranted: realizations are case specific; codes for the realized event (for example death, discharge) live in domain profiles.

## 8. Physiological exemplar
Haemostasis achieved at 3 hours after arrival, with no further transfusion need, realizing a "haemostasis within 24 hours" specification [S1, moderate].

## 9. Failure and pathophysiology
Not warranted: an outcome realization is a fact that happened, not a mechanism that can fail; failures are recorded as the specific realized events.

## 10. Observables and measurement
Realizations are captured through documented observations (time of haemostasis, vital status at a date); misclassification of the realized event is the main measurement risk. [authoring judgment]

## 11. Temporal behaviour
Each realization has a time stamp relative to the specification's horizon. [authoring judgment]

## 12. Clinical reasoning use
Recording what actually happened separately from whether it "counted" protects against redefining success after the fact. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a realization is what happened after interventions, not something interventions act on.

## 14. Non-biological realization
Actual uptime in a service window; identity/reuse. [authoring judgment]

## 15. Mathematical representation
An observed value m_obs of the specified measure at time t_obs, with its record reference. [authoring judgment]

## 16. Parameters and ranges
Not warranted: a realization is a single observed value of a measure already parameterized in its specification, so it has no ranges of its own.

## 17. Computational realization
An immutable `OutcomeRealization` event in RT06 linked to its spec; RT05 refuses to create an assessment without a realization; RT12 replays the realization-to-assessment path. [authoring judgment]

## 18. Predicate roles
Not warranted: no frozen predicate names Outcome realization; P009 Recovered and P010 ApparentRecovery read recovered-state classes in M10 instead.

## 19. Executable check
`record_realization(spec, value, time)` refuses a realization with no specification or with a time before the intervention.

## 20. Falsifier
If independent observers record different realizations for the same case, the realization definition is ambiguous.

## 21. Competency questions
- What actually happened at the endpoint?
- Is this realization linked to the right specification?

## 22. Axiom bindings
- A46 Outcome realization distinction: realization stays distinct from specification and assessment.
- A47 Recovery process/state distinction: a realized recovered state is not the recovery process.

## 23. Source register
- S1: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5).

## 24. Known gaps and limitations
The broad parent "Entity or process" is not one of the 300 and admits almost anything; the spec link is what keeps the class bounded.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
