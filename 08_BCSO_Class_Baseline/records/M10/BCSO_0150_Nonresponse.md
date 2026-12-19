---
id: BCSO:0150
label: Nonresponse
module: M10
parent: Outcome assessment
constraints: A12, A20, A46
predicates: P017
links:
  - BCSOR:018 BCSO:0166 | constrained by: nonresponse is only declared against a prespecified response criterion
  - BCSOR:066 BCSO:0141 | has boundary condition: the assessment is valid only if the dose or intensity given was adequate
  - BCSOR:066 BCSO:0142 | has boundary condition: the assessment is valid only if the intervention lasted long enough
  - BCSOR:034 BCSO:0115 | updates belief in: nonresponse reopens and reweights the differential set
  - BCSOR:030 BCSO:0114 | evidence against: nonresponse weakens the mechanism hypothesis that justified the intervention
  - BCSOR:057 BCSO:0177 | escalates to: nonresponse in a high-consequence setting escalates to a higher capability
---
# BCSO:0150 Nonresponse

## 1. Identity
ID BCSO:0150, label Nonresponse, module M10 Response, Recovery & Prevention, RC-3.0 parent Outcome assessment.
RC-3.0 definition: "An assessment that a prespecified meaningful response criterion was not met within the relevant interval after adequate intervention exposure."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a judgment over an observed response, a criterion and an exposure record. Parent Outcome assessment fits. [authoring judgment]

## 3. Scope and distinctions
An instance declares, for one intervention and one criterion, that adequate exposure was given and the criterion was not met within its window: after 1 L of crystalloid and two units of red cells, the patient remains hypotensive and tachycardic with no improvement (an ATLS minimal or no responder).
- Partial response BCSO:0151: some criteria met. Test: were any of the prespecified criteria met?
- Implementation failure (no BCSO class): the exposure was not adequate. Test: was the boundary condition on dose and duration satisfied? If not, this class does not apply.
- Absence of data: no observation in the window gives UNKNOWN, not nonresponse (A12).
- Deterioration BCSO:0155: things got worse. Nonresponse can coexist with deterioration but only says the criterion was not met.

## 4. Necessary conditions
- A prespecified response criterion. A criterion chosen after seeing the data is not prespecified.
- Adequate exposure, checked against dose, route and duration. Without it, the miss is implementation, not nonresponse.
- An observation inside the criterion's interval. Without it, the status is UNKNOWN.
- The criterion not met.

## 5. Required attributes
- `intervention_ref`, `criterion_ref`, `exposure_record` (dose, route, duration, adherence), `adequacy_judgment` with basis, `observed_response_refs[]`, `window`, `assessed_at` (A02), `assessor`.

## 6. Connections
- is_a Outcome assessment BCSO:0234 (release parent, M02).
- constrained by (BCSOR:018) BCSO:0166 Response criterion: the ATLS response categories.
- has boundary condition (BCSOR:066) BCSO:0141 Dose or intensity: was the bolus or transfusion actually given at the planned volume?
- has boundary condition (BCSOR:066) BCSO:0142 Intervention duration: was the window long enough for the mechanism?
- updates belief in (BCSOR:034) BCSO:0115 Differential set: nonresponse to volume raises ongoing bleeding, tension pneumothorax, tamponade or non-haemorrhagic shock.
- evidence against (BCSOR:030) BCSO:0114 Mechanism hypothesis: "controlled hypovolaemia".
- escalates to (BCSOR:057) BCSO:0177 Escalation: surgical or interventional radiology haemorrhage control.

## 7. Domain profile bindings
Not warranted: nonresponse is a judgment relative to a profile's own criterion, and no external code expresses it independently of the criterion it is judged against.

## 8. Physiological exemplar
In ATLS, a minimal or no response to initial fluid in a bleeding patient indicates ongoing haemorrhage or a non-haemorrhagic cause of shock and calls for immediate definitive haemorrhage control and blood products [S1, high]. The underlying physiology: if bleeding continues at a rate equal to or above the infusion, preload, stroke volume and pressure do not recover [S2, high].

## 9. Failure and pathophysiology
Nonresponse is a signal, not a disease. Its causes are a wrong mechanism (shock is obstructive, not hypovolaemic), a right mechanism with ongoing loss, inadequate exposure (infusion line tissued), or a criterion too strict for the window [S1, high] [authoring judgment]. The reasoning failure is to repeat the same intervention without reassessment, which A20 forbids.

## 10. Observables and measurement
The observables are those of the criterion: MAP or systolic pressure (mmHg), heart rate (beats/min), shock index (dimensionless), lactate (mmol/L), plus the exposure record (volume in mL, time) [S1, high] [S3, moderate].

## 11. Temporal behaviour
Declared only when the criterion's window closes. In haemorrhage the window is minutes; in drug therapy it may be weeks. Declaring before the window closes is premature; declaring long after it delays escalation [authoring judgment].

## 12. Clinical reasoning use
Question: has the treatment had a fair chance, and has it failed? A correct nonresponse finding triggers reassessment of mechanism, diagnosis, implementation and boundary assumptions (A20). The error from ignoring it is persistence with ineffective fluid while bleeding continues [S1, high].

## 13. Intervention and pharmacological evidence
Nonresponse to initial fluid in haemorrhage indicates the need for definitive haemorrhage control and blood products rather than more crystalloid [Evidence: guideline] [S1, high] [S4, high].

## 14. Non-biological realization
A rollback-triggering canary: the fix was fully deployed to the canary pool for the full 30-minute window and error rate did not fall below the target, so the deployment is declared ineffective and the incident reopened [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
NR(a, c) = Adequate(a) ∧ Observed(c, W) ∧ ¬Met(c, W), with Adequate(a) = dose ≥ d_min ∧ duration ≥ T_min ∧ delivered, W the criterion window. If Observed is false, NR is UNKNOWN; if Adequate is false or unknown, NR is not asserted. [authoring judgment]

## 16. Parameters and ranges
- initial adult crystalloid bolus before judging response, ATLS 10th edition | V_bolus | 1 | L | [S1, high]
- shock index above which transfusion need rises in trauma | SI | above about 1.0 | dimensionless | [S3, moderate]

## 17. Computational realization
A `Nonresponse` assessment produced by RT05 (semantic validator) when RT11 (monitor) reports a closed window with an unmet criterion and the exposure record shows adequacy. It sets P017 TRUE; RT11 then opens a reassessment obligation, and the planner RT08 may not re-propose the same intervention without a new rationale [S5, high] [S6, high]. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): nonresponse is the first trigger listed and P017 names BCSO:0150 in its release source [S6, high]. This class is the main input that makes P017 TRUE.
- P018 MechanismMatched is re-evaluated after nonresponse because the evidence for the mechanism has weakened. [authoring judgment]

## 19. Executable check
`nonresponse(criterion, exposure, observations, window)` refuses to assert nonresponse when the criterion was set after the observation, when exposure adequacy is missing or failed, or when no observation falls in the window; in those cases it returns UNKNOWN or "implementation failure", never nonresponse.

## 20. Falsifier
If cases labelled nonresponse under this record's rules were no more likely, on reassessment, to reveal a wrong mechanism, ongoing loss or an implementation problem than cases labelled responders, the class is not capturing a meaningful failure of response.

## 21. Competency questions
- Was the exposure adequate, and was the criterion prespecified?
- Has the window closed without the criterion being met?
- Which mechanism, diagnosis or implementation assumption must now be reconsidered?

## 22. Axiom bindings
- A12 Uncertainty explicitness: no observation in the window gives UNKNOWN, not nonresponse.
- A20 Nonresponse reassessment: nonresponse after adequate exposure creates a reassessment obligation.
- A46 Outcome realization distinction: nonresponse is an assessment, separate from the observed response and from the criterion.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61), Table 3-2 and section on patterns of patient response to initial fluid resuscitation; specific page not verified; verified 2026-12-18.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Philadelphia: Elsevier; chapter/page not verified; verified 2026-12-18.
- S3: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S4: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23:98.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P017 and P018.

## 24. Known gaps and limitations
There is no frozen class for implementation failure, which the definition excludes by requiring adequate exposure; profiles need somewhere to put it. "Meaningful" in the definition is not operationalized; it must come from the response criterion. ATLS 10th edition gives the usual initial warmed isotonic bolus as 1 liter for adults and 20 mL/kg for children under 40 kg (chapter 3); other editions or local protocols may differ.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
