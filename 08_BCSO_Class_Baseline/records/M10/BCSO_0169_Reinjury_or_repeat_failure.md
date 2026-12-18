---
id: BCSO:0169
label: Reinjury or repeat failure
module: M10
parent: Recurrence
constraints: A11, A12, A22
predicates: P011
links:
  - BCSOR:051 BCSO:0235 | recurs after: the new failure affects a structure or function that had met recovery criteria
  - BCSOR:027 BCSO:0161 | moderated by: a residual deficit can make a recovered structure more liable to fail again
  - BCSOR:027 BCSO:0171 | moderated by: unpaid recovery debt raises vulnerability to repeat failure
  - BCSOR:044 BCSO:0085 | follows: the repeat failure follows a new precipitating event, its usual proximate trigger
---
# BCSO:0169 Reinjury or repeat failure

## 1. Identity
ID BCSO:0169, label Reinjury or repeat failure, module M10 Response, Recovery & Prevention, RC-3.0 parent Recurrence.
RC-3.0 definition: "A new failure event affecting a previously recovered structure or function, without presuming the identical mechanism."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An event, a subclass of Recurrence BCSO:0162 defined by a new failure event rather than return of the old condition. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a new failure event in a structure or function that had met recovery criteria, with mechanism left open: a patient who recovered from traumatic haemorrhage presenting months later with a new bleed from a different source while on anticoagulation; a repaired anterior cruciate ligament graft rupturing on return to sport.
- Relapse BCSO:0168: the same condition persisting or reactivating. Test: is there evidence of the same lesion or mechanism? If yes, relapse; if new event or unknown, this class.
- Complication BCSO:0170: an additional adverse condition arising from the primary condition or intervention, usually during the episode.
- Recurrence BCSO:0162: the parent.

## 4. Necessary conditions
- A prior recovered state of the affected structure or function.
- A new failure event in that structure or function.
- No presumption that the mechanism is the same.

## 5. Required attributes
- All of BCSO:0162, plus `affected_structure_or_function`, `precipitating_event_ref`, `mechanism_hypotheses[]` (kept open, A11), `prior_residual_deficit_ref`, `prior_recovery_debt_ref`.

## 6. Connections
- is_a Recurrence BCSO:0162 (release parent, this module).
- recurs after (BCSOR:051) BCSO:0235 Recovered state.
- moderated by (BCSOR:027) BCSO:0161 Residual deficit: reduced reserve or structural weakness.
- moderated by (BCSOR:027) BCSO:0171 Recovery debt: incomplete reconditioning before return to load.
- follows (BCSOR:044) BCSO:0085 Precipitating event: the new trauma, the new anticoagulant exposure, the pivoting injury. The link is temporal; calling the event the cause needs a declared causal model (A14).

## 7. Domain profile bindings
Not warranted: repeat failure is a neutral event type and its codes come from the specific injury or failure profile, so no single external binding applies.

## 8. Physiological exemplar
The cardiovascular exemplar fits only loosely: after recovery from haemorrhagic shock, a later bleed from a new source is a repeat failure of the circulation's volume integrity, not a relapse of the original injury. Antithrombotic therapy is a recognised risk factor for gastrointestinal bleeding, so a new exposure can precipitate a repeat failure in a previously recovered patient [S1, high]. The clearer example is musculoskeletal: re-rupture of a reconstructed ligament, where early return to sport before restoring strength is associated with higher reinjury [S2, moderate].

## 9. Failure and pathophysiology
Repeat failure arises from a new precipitant acting on a structure whose tolerance may be lower than before (residual deficit) or not yet rebuilt (recovery debt) [S2, moderate] [authoring judgment]. The reasoning failure is assuming the old mechanism, which closes the differential too early (A11).

## 10. Observables and measurement
Those of the new failure, plus the prior recovered-state record (criteria met, residual deficits, reserve) and the precipitating event [S1, high].

## 11. Temporal behaviour
Any time after recovery; often clustered soon after return to full load, when recovery debt is largest [S2, moderate].

## 12. Clinical reasoning use
Question: is this a new failure, and was the earlier recovery adequate for the load it faced? It keeps mechanism open and tests the adequacy of return-to-load criteria [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: the treatment of a repeat failure is the treatment of the new failure, and preventive evidence is recorded in Recurrence-prevention BCSO:0164.

## 14. Non-biological realization
A bridge repaired after a flood that fails again in a later flood at a different pier, or a service restored after one outage failing again from a new dependency fault [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
RepeatFailure(e) = Recurrence(e, S_prior, H) ∧ NewEvent(e) ∧ ¬Presumed(SameMechanism(e, S_prior)); hazard h(t) = h_0(t)·exp(β_1·RD + β_2·Debt + β_3·Exposure(t)), with RD residual deficit and Debt recovery debt. [authoring judgment]

## 16. Parameters and ranges
- hazard contribution of residual deficit and recovery debt | β_1, β_2 | profile-estimated, not universal | dimensionless (log hazard ratio) | [authoring judgment]

## 17. Computational realization
A `RepeatFailure` event, created by RT05 (semantic validator) as a specialization of Recurrence when the failure is new and identity with the prior condition is not presumed. RT05 keeps the differential open; RT11 (monitor) links it to the prior recovered-state record for audit of the return-to-load decision [S3, high]. [authoring judgment]

## 18. Predicate roles
- P011 Recurrence(event, prior_state, H, Profile): this class is a kind of recurrence, so P011 applies; P011 names only the parent BCSO:0162 [S4, high]. A repeat failure after a Recovered verdict is evidence that P009's Robustness term was overstated. [authoring judgment]

## 19. Executable check
`repeat_failure(event, prior_recovered_state)` refuses classification when there was no prior recovered state, and refuses to attach a single mechanism as established without evidence; it records mechanism hypotheses as a list.

## 20. Falsifier
If repeat failures occurred no more often in people with recorded residual deficits or recovery debt than in those without, the moderation claimed in field 6 is wrong.

## 21. Competency questions
- Is this a new failure in a previously recovered structure, and what precipitated it?
- Did residual deficit or recovery debt contribute?
- Were the earlier return-to-load criteria adequate?

## 22. Axiom bindings
- A11 Differential preservation: mechanism hypotheses stay open until excluded.
- A12 Uncertainty explicitness: unknown mechanism is recorded as unknown.
- A22 Recovery persistence: the prior recovered state must have met explicit criteria.

## 23. Source register
- S1: Laine L, Barkun AN, Saltzman JR, Martel M and Leontiadis GI, 2021, ACG Clinical Guideline: Upper Gastrointestinal and Ulcer Bleeding, American Journal of Gastroenterology 116(5):899 to 917.
- S2: Grindem H, Snyder-Mackler L, Moksnes H, Engebretsen L and Risberg MA, 2016, Simple decision rules can reduce reinjury risk by 84% after ACL reconstruction: the Delaware-Oslo ACL cohort study, British Journal of Sports Medicine 50(13):804 to 808.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P009 and P011.

## 24. Known gaps and limitations
The label joins two ideas (reinjury, repeat failure) that a profile may want to separate. The cardiovascular exemplar fits only loosely; the musculoskeletal example comes from one cohort and is graded moderate. The RC-2.2 core, carried into RC-3.0 has no relation reading "triggered by" from an event back to its precipitant; BCSOR:024 causes runs the other way, so this record uses a temporal follows link and leaves causation to the profile's causal model.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
