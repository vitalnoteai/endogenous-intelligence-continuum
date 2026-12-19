---
id: BCSO:0035
label: Negative feedback
module: M03
parent: Feedback
constraints: A04, A05
predicates: none
links:
  - BCSOR:025 BCSO:0043 | contributes to: negative feedback contributes to stability
  - BCSOR:064 BCSO:0039 | maps to: negative feedback is the usual mechanism of homeostatic regulation
  - BCSOR:018 BCSO:0072 | constrained by: negative feedback fails when effectors saturate
---
# BCSO:0035 Negative feedback

## 1. Identity
ID BCSO:0035, label Negative feedback, module M03 Regulation & Control, RC-3.0 parent Feedback (BCSO:0034).
RC-3.0 definition: "Feedback whose action tends to reduce deviation from a target or constraint region."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A feedback flow with corrective sign. Parent Feedback fits. [authoring judgment]

## 3. Scope and distinctions
- Positive feedback BCSO:0036: amplifies deviation.
- Homeostatic regulation BCSO:0039: the regulatory process; negative feedback is its usual mechanism.
- Feedforward control BCSO:0037: corrects before deviation, not in response to it.

## 4. Necessary conditions
- A feedback flow.
- Its resulting action reduces deviation from target under the modeled conditions.

## 5. Required attributes
- As Feedback, plus `loop_gain` and `operating_range` over which the sign holds.

## 6. Connections
- is_a BCSO:0034 Feedback (release parent).
- contributes to (BCSOR:025) BCSO:0043 Stability: corrective loops keep pressure bounded.
- maps to (BCSOR:064) BCSO:0039 Homeostatic regulation: the baroreflex is the mechanism of short-term pressure homeostasis.
- constrained by (BCSOR:018) BCSO:0072 Saturation: correction stops when effectors are maximal.

## 7. Domain profile bindings
Not warranted: Negative feedback is a neutral control concept with no clinical code.

## 8. Physiological exemplar
The arterial baroreflex in early haemorrhage: falling pressure lowers baroreceptor firing, raising sympathetic output and heart rate and restoring pressure toward its set point [S1, high]. Renal-hormonal volume control (renin-angiotensin-aldosterone, vasopressin) is a slower negative-feedback loop on volume [S1, high].

## 9. Failure and pathophysiology
Negative feedback stops correcting when effectors saturate or when the loop's sign changes: the phase II sympathoinhibition in severe haemorrhage removes the corrective response [S2, high].

## 10. Observables and measurement
Loop gain is estimated as the ratio of corrective response to imposed deviation, for example heart rate change per mmHg (baroreflex sensitivity) [S3, moderate].

## 11. Temporal behaviour
Correction time is set by loop delay and gain; the baroreflex corrects most of a step change within tens of seconds [S4, moderate].

## 12. Clinical reasoning use
A strong negative-feedback loop hides deviation in its regulated variable; the deviation appears instead in the effort and in the effectors. That is why tachycardia precedes hypotension. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: negative feedback is a loop property, and drugs act on loop elements (receptors, effectors) recorded with those classes; no therapy targets the sign of feedback itself.

## 14. Non-biological realization
Governor droop control on generators; identity/reuse. [authoring judgment]

## 15. Mathematical representation
Closed-loop sensitivity S = 1 / (1 + L), with loop gain L > 0 at the frequencies of interest; steady-state error for a proportional loop is e_ss = d / (1 + K) for disturbance d and gain K [S5, high].

## 16. Parameters and ranges
- open-loop gain of the arterial baroreflex in conscious animals, estimated | K_br | roughly 1 to 3 | dimensionless | [S4, low]

## 17. Computational realization
A loop object with sign −1 and gain, from which the runtime computes expected residual error. RT05 marks a loop as non-corrective when effector saturation predicates are true, so its output no longer counts as protection. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Negative feedback; P002 Compensated's CompensationActive term is usually realized by negative-feedback loops but reads compensation classes in M05.

## 19. Executable check
`loop_sign(perturbation, response)` classifies a loop as negative only if the response reduces the deviation. It refuses classification without a declared operating range.

## 20. Falsifier
If perturbing the regulated variable produces a response that increases the deviation within the declared range, the loop is not negative feedback there.

## 21. Competency questions
- Is this loop still correcting, or has it saturated?
- How much deviation will remain at steady state?

## 22. Axiom bindings
- A04 Targeted regulation: negative feedback acts relative to a target.
- A05 Action is not success: corrective action may still leave residual error.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; nervous and renal regulation of arterial pressure (chapter/page not verified); verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S3: La Rovere MT, Pinna GD and Raczak G, 2008, Baroreflex sensitivity: measurement and clinical implications, Annals of Noninvasive Electrocardiology 13(2).
- S4: Kirchheim HR, 1976, Systemic arterial baroreceptor reflexes, Physiological Reviews 56(1).
- S5: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.

## 24. Known gaps and limitations
Open-loop baroreflex gain estimates vary widely with species, method and operating point; field 16 is low confidence.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
