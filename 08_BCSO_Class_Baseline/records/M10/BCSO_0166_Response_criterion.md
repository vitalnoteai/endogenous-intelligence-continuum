---
id: BCSO:0166
label: Response criterion
module: M10
parent: Information content entity
constraints: A16, A20, A34, A43
predicates: none
links:
  - BCSOR:007 BCSO:0017 | has state variable: the criterion names the variable whose change is judged
  - BCSOR:066 BCSO:0230 | has boundary condition: the criterion applies only within a declared observation window
  - BCSOR:079 BCSO:0242 | has unit: the threshold carries an explicit unit
  - BCSOR:068 BCSO:0209 | valid in domain profile: the criterion is validated for a specific domain profile
---
# BCSO:0166 Response criterion

## 1. Identity
ID BCSO:0166, label Response criterion, module M10 Response, Recovery & Prevention, RC-3.0 parent Information content entity.
RC-3.0 definition: "Defined measurement or state change used to judge intervention response."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a decision rule applied to observed responses. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names a variable, a required change (absolute or relative), a window and a measurement procedure: "stroke volume rises by at least 10 percent within 1 minute of a passive leg raise, measured by the declared monitor".
- Expected response BCSO:0147: what the mechanism predicts. The criterion is what will count as response, which can be set more conservatively. Test: is it a prediction or a rule?
- Recovery criterion BCSO:0165: judges restoration of function over a recovery horizon.
- Decision threshold BCSO:0130: a threshold for acting; a response criterion is a threshold for judging an effect.
- Target range BCSO:0019: where a variable should be; a response criterion is about change after an intervention.

## 4. Necessary conditions
- A named variable and procedure.
- A required change with direction and size.
- A window relative to the intervention.
- Prespecification: set before the observation.

## 5. Required attributes
- `variable_ref`, `procedure_ref`, `change_type` (absolute, relative, category), `threshold` with unit (A43), `window`, `intervention_class`, `profile_ref`, `version`, `source`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has state variable (BCSOR:007) BCSO:0017 State variable: stroke volume, MAP, heart rate.
- has boundary condition (BCSOR:066) BCSO:0230 Observation window.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile.
- Incoming: Observed response BCSO:0148 meets it (BCSOR:049); Nonresponse BCSO:0150 and Partial response BCSO:0151 are constrained by it.

## 7. Domain profile bindings
In an oncology profile, RECIST 1.1 supplies coded response criteria (complete response, partial response, stable disease, progressive disease) [S1, high]. In haemorrhage, the ATLS response categories serve a similar role but are not formally coded [S2, high]. [authoring judgment]

## 8. Physiological exemplar
ATLS judges response to initial fluid in haemorrhage as rapid, transient or minimal/none, by whether vital signs return toward normal and stay there [S2, high]. Fluid responsiveness is commonly defined as a rise in stroke volume or cardiac output of at least 10 to 15 percent after a fluid challenge or passive leg raise [S3, moderate].

## 9. Failure and pathophysiology
Criteria fail when the threshold is below the measurement method's least significant change, when the window does not match the mechanism, or when the variable is a poor proxy for the function intended [S3, moderate] [authoring judgment]. A specific failure from the hemorrhage case test: a criterion on heart rate alone counts a falling heart rate as response even when it reflects phase II sympathoinhibition near 30 percent blood loss [S4, moderate].

## 10. Observables and measurement
The criterion is not measured; it specifies the observable, unit and procedure, and should state the procedure's precision so the threshold can be checked against it [S3, moderate].

## 11. Temporal behaviour
Fixed before the intervention and versioned. Its window is set by the expected latency of the mechanism: about a minute for passive leg raise, minutes for a fluid bolus, weeks for tumour response [S1, high] [S3, moderate].

## 12. Clinical reasoning use
Question: what will we accept as evidence that this worked? Without a prespecified criterion, response is judged after the fact and nonresponse is never declared (A20) [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: a response criterion is a judging rule rather than something treated; interventions are judged against it in their own records.

## 14. Non-biological realization
A deployment gate: the fix counts as effective if error rate falls below 0.5 percent within 15 minutes on the canary pool, measured by the declared monitoring query [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
RC = (v, π, g, θ, W): variable v, procedure π, change function g (for example g = (v_post − v_pre)/v_pre), threshold θ with unit, window W; Met iff g(v) ≥ θ (or ≤ θ for decreases) at a time in W. A valid criterion has |θ| ≥ LSC(π). [authoring judgment]

## 16. Parameters and ranges
- fluid responsiveness threshold, stroke volume or cardiac output rise | ΔSV | 10 to 15 | percent | [S3, moderate]
- RECIST 1.1 partial response threshold | ΔD_PR | 30 percent decrease in sum of target-lesion diameters | percent | [S1, high]
- RECIST 1.1 progressive disease threshold | ΔD_PD | 20 percent increase and at least 5 mm absolute | percent and mm | [S1, high]

## 17. Computational realization
A versioned `ResponseCriterion` in the domain profile. RT04 (type and unit checker) checks unit compatibility between criterion and observation; RT05 (semantic validator) evaluates observed responses against it, refuses criteria authored after the observation, and refuses heart-rate-only criteria for haemorrhage response [S5, high]. [authoring judgment]

## 18. Predicate roles
No release predicate names Response criterion in its source basis. It is the yardstick for P017 ReassessmentRequired, which fires on nonresponse or out-of-window response, both defined against a criterion [S6, high]. [authoring judgment]

## 19. Executable check
`response_criterion(variable, procedure, threshold, unit, window)` refuses a criterion with no unit, no window, a threshold smaller than the procedure's least significant change, or a creation time later than the first observation it is applied to.

## 20. Falsifier
If patients meeting the criterion do no better on the outcome the intervention aims at than patients not meeting it, the criterion is not a valid marker of response.

## 21. Competency questions
- What change, in which variable, within which window, counts as response?
- Is the threshold larger than measurement noise?
- Was the criterion set before the observation?

## 22. Axiom bindings
- A16 Intervention rationale: an intervention references a monitoring criterion, which this class supplies.
- A20 Nonresponse reassessment: nonresponse is defined against a criterion.
- A34 Semantic determinacy: thresholds, units and windows are explicit.
- A43 Unit compatibility: criterion and observation must share compatible units.

## 23. Source register
- S1: Eisenhauer EA et al., 2009, New response evaluation criteria in solid tumours: revised RECIST guideline (version 1.1), European Journal of Cancer 45(2):228 to 247.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61), Table 3-2 and section on patterns of patient response to initial fluid resuscitation; specific page not verified; verified 2026-12-18.
- S3: Monnet X, Marik PE and Teboul JL, 2016, Prediction of fluid responsiveness: an update, Annals of Intensive Care 6:111.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P017.

## 24. Known gaps and limitations
The definition says "measurement or state change", which admits criteria on absolute state as well as change; profiles should say which. The ATLS categories are qualitative and need operational thresholds before they can be executed. No release relation links a criterion to the expected response it operationalizes.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
