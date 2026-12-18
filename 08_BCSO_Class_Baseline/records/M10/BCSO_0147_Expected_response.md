---
id: BCSO:0147
label: Expected response
module: M10
parent: Information content entity
constraints: A16, A20, A21, A30
predicates: P017
links:
  - BCSOR:026 BCSO:0116 | mediated by: the predicted change is expected because a hypothesized mechanism carries the intervention's effect
  - BCSOR:007 BCSO:0017 | has state variable: the prediction names the state variable that should change, its direction and size
  - BCSOR:071 BCSO:0227 | has latency: the prediction states when the change should appear after the intervention
  - BCSOR:032 BCSO:0104 | has uncertainty: the predicted size and timing carry an explicit uncertainty
  - BCSOR:066 BCSO:0213 | has boundary condition: the prediction holds only if mechanism and implementation are sufficiently correct
---
# BCSO:0147 Expected response

## 1. Identity
ID BCSO:0147, label Expected response, module M10 Response, Recovery & Prevention, RC-3.0 parent Information content entity.
RC-3.0 definition: "Predicted measurable change that should follow an intervention if the hypothesized mechanism and implementation are sufficiently correct."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a conditional prediction written before the response is observed. It exists whether or not the change happens, which is the point of writing it down. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names an intervention, a measurable variable, a direction and size of change, a time window, and the mechanism on which the prediction rests. "After 1 L of warmed crystalloid or the first units of blood, MAP should rise and heart rate fall within about 15 minutes if the patient's haemorrhage has stopped" is one.
- Observed response BCSO:0148: what was measured. Test: was it written before or after the measurement?
- Response criterion BCSO:0166: the rule for judging whether a response happened. An expected response says what should happen and why; a criterion says what will count. Test: does it rest on a mechanism (expected response) or on a decision rule (criterion)?
- Prognosis BCSO:0128: a forecast of the course, with or without intervention. Test: is it conditional on a specific intervention and mechanism?
- Outcome specification BCSO:0024: a target the system should reach; an expected response is the change an intervention should cause, which may fall short of the target.
- Intervention rationale BCSO:0140: the reason for acting; the expected response is the testable consequence of that reason.

## 4. Necessary conditions
- A named intervention. Without it there is nothing for the change to follow.
- A measurable variable with direction (and ideally size) of change. Without it the prediction cannot be checked.
- A time window. Without it no observation can ever count as nonresponse (A20).
- A stated mechanism hypothesis. Without it a miss cannot be traced to mechanism or implementation.

## 5. Required attributes
- `intervention_ref`, `mechanism_hypothesis_ref`, `variable_ref` with unit, `direction`, `magnitude` with uncertainty, `onset_window` and `assessment_window` (A02), `implementation_assumptions[]` (dose, route, adherence), `harm_watch[]` (expected adverse changes, A21), `authored_at`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- mediated by (BCSOR:026) BCSO:0116 Mechanism: a blood transfusion is expected to raise pressure through restored preload and stroke volume.
- has state variable (BCSOR:007) BCSO:0017 State variable: MAP, heart rate, stroke volume or lactate.
- has latency (BCSOR:071) BCSO:0227 Latency: a pressure rise within minutes, lactate clearance over hours.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: predicted change as a range, not a point.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the prediction assumes bleeding is controlled and the dose was actually given.
- Incoming: Intervention BCSO:0133 is expected to produce it (BCSOR:046); Observed response BCSO:0148 is compared with it.

## 7. Domain profile bindings
Not warranted: an expected response is a per-intervention prediction artifact, and no terminology code denotes a prediction of change; the variables it names carry codes in their own profiles.

## 8. Physiological exemplar
In haemorrhagic shock, ATLS uses the response to initial fluid resuscitation as a diagnostic test: the expected response, if bleeding has stopped, is a sustained return of pressure and heart rate toward normal; transient or minimal response points to ongoing bleeding [S1, high]. For a fluid challenge in general, an expected response is commonly stated as a rise in stroke volume or cardiac output of at least 10 to 15 percent after a bolus or passive leg raise [S2, moderate].

## 9. Failure and pathophysiology
The prediction fails in three ways that the record must keep apart: the mechanism was wrong (the patient is not hypovolaemic but has tamponade), the implementation was inadequate (the bolus never reached the circulation, the dose was too small), or the prediction lacked a window, so no result could count as a miss [S1, high] [authoring judgment]. A fourth failure is predicting only benefit: an expected response that names no harm watch blinds the monitor to dilution, hypothermia or rebleeding from raised pressure [S3, high].

## 10. Observables and measurement
An expected response is not measured; the variable it names is. It must name the variable's unit and procedure so that the observed response is comparable: MAP in mmHg by arterial line or cuff, stroke volume in mL by a declared monitor, lactate in mmol/L [S2, moderate] [authoring judgment].

## 11. Temporal behaviour
Authored before or at the intervention and fixed thereafter; editing it after the observation is a provenance event, not a correction. Its windows vary with the mechanism: seconds to minutes for preload-dependent stroke volume, hours for lactate clearance, days for haemoglobin after transfusion stops [S2, moderate] [S4, high].

## 12. Clinical reasoning use
Question: what should happen next, by when, if I am right? Writing it down turns treatment into a test. The error from omitting it is "treat and hope": the team keeps giving fluid with no point at which nonresponse is declared, and ongoing bleeding is recognised late [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: Expected response is the prediction that accompanies an intervention, not something an intervention acts on; evidence for specific predicted effects belongs to the intervention records.

## 14. Non-biological realization
A canary release: before rolling out a configuration change, the operator states that p99 latency should fall by 20 percent within 30 minutes on the canary hosts, because the change removes a lock [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
E = (a, v, Δ̂, [t_on, t_off], m, σ, C): intervention a, variable v, predicted change Δ̂ = E[v(t_a + τ) − v(t_a) | a, m, C] for τ in the window, mechanism m, uncertainty σ, and conditions C (implementation assumptions). The observed change is then scored as z = (Δ_obs − Δ̂)/σ. [authoring judgment]

## 16. Parameters and ranges
- fluid-responsiveness threshold, stroke volume rise | ΔSV | 10 to 15 | percent | [S2, moderate]
- initial adult crystalloid bolus in ATLS 10th edition | V_bolus | 1 | L | [S1, high]

## 17. Computational realization
An `ExpectedResponse` record attached to each planned action. RT08 (planner) writes it when it proposes an intervention; RT09 (assurance kernel) refuses an action whose expected response, monitoring variable or window is missing (A16); RT11 (monitor) watches for it and raises an obligation when the window closes without the predicted change; RT06 (event-sourced state store) freezes it so later edits are visible [S5, high]. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): input. "Response outside the expected temporal window" and nonresponse are judged against this record, which supplies the window and predicted change; P017 does not name BCSO:0147 in its source basis, but cannot be evaluated without it [S6, high].
- P018 MechanismMatched reads the mechanism link indirectly through the intervention rationale. [authoring judgment]

## 19. Executable check
`expected_response(intervention, variable, delta, window, mechanism)` refuses a record with no window, no variable unit, no mechanism reference, or no harm-watch list, and refuses any edit after the first observation inside the window unless it is logged as a new version.

## 20. Falsifier
If, across a set of interventions, observed changes fall inside the predicted range no more often than they would for a prediction made with the mechanism deleted (for example, using population mean change), the expected-response records are carrying no mechanism information and the class is not doing its job.

## 21. Competency questions
- What change, of what size, by when, does this intervention predict, and on which mechanism?
- Has the window closed without the predicted change, so that reassessment is due?
- Which harms were predicted alongside the benefit?

## 22. Axiom bindings
- A16 Intervention rationale: a mechanism-targeted intervention must reference an expected response and monitoring criterion.
- A20 Nonresponse reassessment: nonresponse is only defined against an expected response with a window.
- A21 Adverse response monitoring: the expected response includes the harms to watch for.
- A30 Counterexample obligation: the prediction states what observation would count against the mechanism.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61), Table 3-2 and section on patterns of patient response to initial fluid resuscitation; specific page not verified; verified 2026-12-18.
- S2: Monnet X, Marik PE and Teboul JL, 2016, Prediction of fluid responsiveness: an update, Annals of Intensive Care 6:111.
- S3: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23:98.
- S4: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Philadelphia: Elsevier; chapter/page not verified; verified 2026-12-18.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P017 and P018.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): P017 depends on an expected temporal window, but its source basis names only BCSO:0150 and BCSO:0114, not this class. The relation BCSOR:046 runs from intervention to expected response; there is no relation from an expected response to the observed response it is compared with, so the comparison is carried by BCSO:0166 and BCSOR:049. The 10 to 15 percent fluid threshold depends on monitor precision and is not a universal rule.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
