---
id: BCSO:0148
label: Observed response
module: M10
parent: BCSO:0096
constraints: A03, A12, A15, A21
predicates: P017
links:
  - BCSOR:049 BCSO:0166 | meets response criterion: the observed change is judged against a declared response criterion
  - BCSOR:034 BCSO:0114 | updates belief in: the observed change raises or lowers belief in the mechanism hypothesis behind the intervention
  - BCSOR:086 BCSO:0263 | depends on assumption: attributing the change to the intervention depends on identification assumptions about confounding
  - BCSOR:032 BCSO:0104 | has uncertainty: the observed change carries measurement and attribution uncertainty
---
# BCSO:0148 Observed response

## 1. Identity
ID BCSO:0148, label Observed response, module M10 Response, Recovery & Prevention, RC-3.0 parent Observation record (BCSO:0096).
RC-3.0 definition: "Measured or otherwise observed change following intervention, interpreted with timing, confounding, and uncertainty."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: the recorded, interpreted change between a pre-intervention and a post-intervention value, together with its timing relative to the intervention and the alternative explanations considered. Parent Observation record fits, because the class is the recorded and interpreted result rather than the act that produced it, with the caveat that the definition folds interpretation into the record, which is partly an assessment (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is a change actually seen after a named intervention: MAP rising from 68 to 82 mmHg in the ten minutes after two units of red cells, recorded with the arterial line, while vasopressor dose was unchanged.
- Expected response BCSO:0147: the prediction. Test: was it measured?
- Outcome assessment BCSO:0234 and its subclasses Nonresponse BCSO:0150 and Partial response BCSO:0151: the judgment against criteria. Test: does it declare criteria met or unmet?
- Finding BCSO:0098 or Measurement record BCSO:0097: a single observation with no reference to an intervention. Test: is there a before, an after and an intervention between them?
- Causal effect estimate BCSO:0262: an estimate of what the intervention did under an explicit model. An observed response is temporally associated change (BCSOR:047) and becomes causal only with that model (A15).

## 4. Necessary conditions
- A named intervention with a time. Without it, it is a trend, not a response.
- A pre-intervention and a post-intervention value of the same variable, by a compatible procedure. Without them there is no change.
- A record of co-interventions and other candidate causes. Without it the "interpreted with confounding" part of the definition is unmet.

## 5. Required attributes
- `intervention_ref`, `variable_ref`, `baseline` and `post` values with unit and time (A02, A42), `delta`, `latency` from intervention, `procedure_ref`, `measurement_uncertainty`, `co_interventions[]`, `alternative_explanations[]`, `attribution_status` (temporal association, plausible, causal under model).

## 6. Connections
- is_a Observation record BCSO:0096: an observed response is an observation record whose content is a change relative to a named intervention, with its timing, confounders and uncertainty.
- meets response criterion (BCSOR:049) BCSO:0166 Response criterion: a sustained pressure rise meets the ATLS "rapid responder" pattern; a fall back within minutes does not.
- updates belief in (BCSOR:034) BCSO:0114 Mechanism hypothesis: a transient response raises belief in ongoing haemorrhage.
- depends on assumption (BCSOR:086) BCSO:0263 Identification assumption: no simultaneous change in vasopressor, anaesthetic depth or position.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: cuff error, beat-to-beat variability.
- Incoming: Intervention BCSO:0133 produced observed response (BCSOR:047).

## 7. Domain profile bindings
Not warranted: no terminology code captures a change relative to an intervention; the measured variables are coded (for example in LOINC) in their own profiles, not this class.

## 8. Physiological exemplar
ATLS classifies the observed response to initial fluid in a bleeding patient as rapid (vital signs return toward normal and stay there), transient (improvement then recurrence of hypotension and tachycardia) or minimal/none [S1, high]. Each is an observed response; the classification is the assessment against a criterion.

## 9. Failure and pathophysiology
Misreading arises from confounding (a vasopressor started at the same time as blood), regression to the mean (a single low reading followed by a normal one), measurement artefact (an over-damped arterial trace), or misattributed timing [S2, high] [authoring judgment]. In haemorrhage a specific trap is reading a falling heart rate after fluid as a good response: heart rate can also fall at the phase II switch near 30 percent blood loss, when sympathetic drive withdraws and pressure collapses [S3, moderate]. A falling heart rate counts as response only with pressure and perfusion improving.

## 10. Observables and measurement
Any state variable can carry a response; each needs unit, procedure and measurement uncertainty: MAP (mmHg), heart rate (beats/min), stroke volume (mL, by declared monitor), lactate (mmol/L), haemoglobin (g/dL) [S4, moderate] [authoring judgment]. The change should exceed the method's least significant change; for many cardiac output monitors that is several percent, so a smaller change is not interpretable [S4, moderate].

## 11. Temporal behaviour
Measured inside the expected-response window. Its persistence matters: ATLS separates rapid from transient responders by whether improvement lasts [S1, high]. A response seen too early or too late for the declared mechanism triggers reassessment under P017.

## 12. Clinical reasoning use
Question: what actually changed after we acted, and is the intervention the best explanation? Ignoring confounding credits the wrong intervention; ignoring persistence calls a transient responder a responder and delays haemorrhage control [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: Observed response is the measurement that follows an intervention, not something that is treated; intervention evidence belongs to the intervention records.

## 14. Non-biological realization
After a database index is added, query latency drops from 400 to 120 ms, but a traffic dip happened at the same time; the observed response is recorded with the traffic confounder noted [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
O = (a, v, v_pre(t_0), v_post(t_1), Δ = v_post − v_pre, τ = t_1 − t_a, u_meas, K): with K the set of co-interventions and alternative causes. Interpretable when |Δ| > LSC = z·√2·CV·v_pre (least significant change), and attributable to a only under an identification model that blocks K [S4, moderate] [S2, high].

## 16. Parameters and ranges
- least significant change, two-sided 95 percent | LSC | z·√2·CV of the method, z about 1.96 | same unit as the variable | [S4, moderate]
- phase II sympathoinhibition, where heart rate can fall as pressure falls | L_phaseII | about 30 | percent of blood volume | [S3, moderate]

## 17. Computational realization
An `ObservedResponse` record created by RT11 (monitor) when an observation lands inside an expected-response window. RT05 (semantic validator) computes delta and refuses it when units or procedures differ without a validated conversion; it stores attribution status as association unless a causal model is attached (A15). RT11 passes it to the P017 evaluator. RT06 (event-sourced state store) keeps the baseline and post values immutable [S5, high]. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): input. Observed responses supply the "response" argument; a nonresponse, adverse, paradoxical or out-of-window response reopens the differential [S6, high]. P017 does not name this class in its source basis.

## 19. Executable check
`observed_response(intervention, pre, post, procedure)` refuses a record with no baseline, no intervention time, mismatched units or procedures, or a delta smaller than the method's least significant change reported as a response; it refuses to mark attribution "causal" with no causal model reference, and it refuses to count a falling heart rate as improvement when pressure or perfusion is not improving.

## 20. Falsifier
If observed responses recorded with this structure predicted later outcomes no better than raw post-intervention values alone (ignoring baseline, timing and confounders), the extra structure adds nothing and the class is mis-specified.

## 21. Competency questions
- What changed after this intervention, by how much, and how soon?
- Which other events could explain the change?
- Is this change larger than measurement noise?

## 22. Axiom bindings
- A03 Observation-state separation: the observed change is not the state change itself.
- A12 Uncertainty explicitness: missing baseline or conflicting readings stay UNKNOWN, not "no response".
- A15 Association non-equivalence: change after an intervention is not by itself caused by it.
- A21 Adverse response monitoring: harms are observed responses too and are recorded with the same structure.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61), Table 3-2 and section on patterns of patient response to initial fluid resuscitation; specific page not verified; verified 2026-12-18.
- S2: Hernán MA and Robins JM, 2020, Causal Inference: What If, Boca Raton: Chapman and Hall/CRC, chapter 7 Confounding; page not verified; verified 2026-12-18.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S4: Cecconi M, Rhodes A, Poloniecki J, Della Rocca G and Grounds RM, 2009, Bench-to-bedside review: the importance of the precision of the reference technique in method comparison studies, with specific reference to the measurement of cardiac output, Critical Care 13(1):201.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P017.

## 24. Known gaps and limitations
RC-3.0 C025 reparented this class from the unresolvable upper-level "Observation" to Observation record (BCSO:0096), so A41's act/result separation is now settled in the release: the class is the result, not the act. The definition still folds interpretation (timing, confounding, uncertainty) into the record, so A46's realization/assessment separation remains a profile duty: keep the raw change and its interpretation as separate fields. The separate "recorded in" link to BCSO:0096 was dropped as redundant with the new parent. There is no relation linking an observed response back to the expected response it tests. The least-significant-change formula assumes known, stable method precision.
Source check 2026-12-18: S2 (Hernán and Robins) removed from the measurement-units claim in field 10, which it does not support.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
