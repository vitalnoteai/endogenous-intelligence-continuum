---
id: BCSO:0153
label: Stopping rule
module: M09
parent: Information content entity
constraints: A20, A21, A32
predicates: none
links:
  - BCSOR:059 BCSO:0179 | governed by: stopping rules come from protocol, policy or a trial charter
  - BCSOR:066 BCSO:0213 | has boundary condition: a rule holds only for the population and setting it was built for
  - BCSOR:060 BCSO:0184 | recorded in: each firing and the action taken are recorded in a decision record
  - BCSOR:031 BCSO:0109 | has provenance: the rule's source and version are traceable
---
# BCSO:0153 Stopping rule

## 1. Identity
ID BCSO:0153, label Stopping rule, module M09 Intervention & Treatment Logic, RC-3.0 parent Information content entity.
RC-3.0 definition: "Criterion requiring termination or pause of an intervention because of response, harm, futility, or boundary condition."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared criterion over state, response or time, with a required action (terminate or pause). Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a criterion attached to an intervention: stop the transfusion when an acute transfusion reaction is suspected (harm); stop the massive transfusion protocol when bleeding is controlled (response); stop further fluid boluses when the patient is no longer fluid responsive (futility); stop a trial early when a monitoring boundary is crossed.
- Escalation criterion BCSO:0154: requires moving to a higher-intensity action, authority, resource level or diagnostic process. RC-3.0 C080 removed "or change" from this definition, so a stopping rule ends or pauses the current intervention and nothing else; moving up is the escalation criterion's work, and the two no longer have to be separated by authoring judgment.
- Contraindication BCSO:0145: blocks starting. A stopping rule acts during or after.
- Decision threshold BCSO:0130: any threshold for acting. A stopping rule is a threshold specifically for ending or pausing an ongoing intervention.
- Nonresponse BCSO:0150: an assessment that may trigger a stopping rule for futility.

## 4. Necessary conditions
- Attached to an intervention that is ongoing or repeated.
- A criterion evaluable from observables, response or time.
- A required action: terminate or pause.
- A declared basis: response, harm, futility or boundary condition.

## 5. Required attributes
- `intervention_ref`, `basis` (response, harm, futility, boundary), `criterion` (expression over observables and time), `required_action` (terminate, pause), `evaluation_frequency`, `source` with version, `override_rule`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- governed by (BCSOR:059) BCSO:0179 Policy: the hospital transfusion policy and major haemorrhage protocol.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: a fluid-responsiveness rule validated in ventilated adults may not hold in spontaneously breathing children.
- recorded in (BCSOR:060) BCSO:0184 Decision record: when the rule fired, what was observed, what was done.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: guideline or charter version.
- Incoming: Intervention BCSO:0133 and Intervention duration BCSO:0142 are constrained by it.

## 7. Domain profile bindings
Not warranted: stopping rules are protocol-specific criteria, and clinical terminologies do not code them as a single concept.

## 8. Physiological exemplar
When an acute transfusion reaction is suspected (fever, rigors, hypotension, dyspnoea), guidelines direct stopping the transfusion, keeping venous access and assessing the patient [S1, high]. The massive transfusion protocol is stood down when bleeding is controlled [S2, moderate]. A stopping rule must not use a falling heart rate alone as evidence of response: at roughly 30 percent blood loss heart rate can fall during phase II decompensation while pressure collapses [S3, moderate].

## 9. Failure and pathophysiology
Stopping rules fail when absent (an intervention runs on by default), when built on a misleading signal (stopping resuscitation because heart rate fell), when evaluated too rarely, or when applied outside their boundary conditions [S3, moderate] [authoring judgment]. In trials, repeated unadjusted looks at data inflate false-positive stopping; group sequential boundaries control this [S4, high].

## 10. Observables and measurement
Each rule names its observables: temperature (degrees Celsius), blood pressure (mmHg), respiratory signs for transfusion reactions; drain output, transfusion requirement, lactate (mmol/L) for bleeding control; a multi-channel response for resuscitation, never heart rate alone [S1, high] [S3, moderate].

## 11. Temporal behaviour
Evaluated continuously or at declared intervals while the intervention runs; harm rules act immediately, futility rules after adequate exposure (A20). [authoring judgment]

## 12. Clinical reasoning use
Question: what would make us stop or pause this, and are we watching for it? The error from ignoring the class is continuing an intervention past benefit or into harm, or stopping too early on a misleading signal. [authoring judgment]

## 13. Intervention and pharmacological evidence
Stopping the transfusion is the first step when an acute transfusion reaction is suspected [Evidence: guideline] [S1, high]. Group sequential stopping boundaries preserve the overall type I error in trials with interim analyses [Evidence: mechanistic] [S4, high].

## 14. Non-biological realization
An automated rollback trigger that halts a deployment when error rate or latency crosses a threshold; a circuit breaker that stops calls to a failing service. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A rule σ = (a, C, action, basis) where C is a predicate over the observed trajectory y(0..t) and t. The stopping time is τ = inf{t : C(y(0..t), t) = TRUE}; at τ the required action fires. Futility rules require exposure(a, t) ≥ adequate before C is evaluated.

## 16. Parameters and ranges
Not warranted: thresholds belong to each protocol and intervention, so the neutral class has no general numeric range.

## 17. Computational realization
A `StoppingRule` attached to an intervention. RT11 (monitor) evaluates it at the declared frequency and raises a stop or pause obligation when it fires; RT09 (assurance kernel) blocks continuation after a harm rule fires unless an authorized override is recorded (A32); RT05 (semantic validator) refuses a response-based rule that rests on heart rate as its only channel. [authoring judgment]

## 18. Predicate roles
No release predicate names Stopping rule. A futility firing is one route into P017 ReassessmentRequired, and a harm firing makes continuing the intervention fail the Safety term of P007 ActionAdmissible [S5, high].

## 19. Executable check
`evaluate_stop(rule, trajectory, t)` refuses a rule with no required action or no basis; refuses a futility rule evaluated before adequate exposure; refuses a response rule whose only signal is heart rate; and refuses continuation after a harm rule fires without an authorized override.

## 20. Falsifier
If interventions with declared stopping rules were stopped no sooner after harm, futility or adequate response than interventions without them, the rules would not be doing their job.

## 21. Competency questions
- What would require stopping or pausing this intervention?
- Has adequate exposure been reached before futility is judged?
- Is the response signal robust, or could it fall for the wrong reason?

## 22. Axiom bindings
- A20 Nonresponse reassessment: a futility stop after adequate exposure opens reassessment.
- A21 Adverse response monitoring: harm-based stopping requires harm to be monitored alongside benefit.
- A32 Safety priority: harm-based stopping dominates the goal of continuing treatment.

## 23. Source register
- S1: Tinegate H et al., 2012, Guideline on the investigation and management of acute transfusion reactions, British Journal of Haematology 159(2):143 to 153.
- S2: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S4: O'Brien PC and Fleming TR, 1979, A multiple testing procedure for clinical trials, Biometrics 35(3):549 to 556.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007 and P017.

## 24. Known gaps and limitations
RC-3.0 C080 removed "change of an intervention" from the definition, so the overlap with Escalation criterion BCSO:0154 is settled in the release rather than by this record's test of whether the current intervention ends. Finding for the RC-2.2 core, carried into RC-3.0: no BCSOR relation links a stopping rule to the intervention it governs from the rule's side, or to Nonresponse BCSO:0150 as its trigger; "triggered by" would help. The hemorrhage case test showed that a heart-rate-only response signal reads phase II decompensation as improvement, so this record forbids heart rate as a sole stopping signal.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
