---
id: BCSO:0076
label: Tolerance
module: M05
parent: System quality
constraints: A14, A15, A20
predicates: none
links:
  - BCSOR:020 BCSO:0133 | responds to: tolerance is a reduced response to a repeated intervention
  - BCSOR:026 BCSO:0116 | mediated by: the class applies only when a mechanism is established
  - BCSOR:072 BCSO:0223 | has trend: response declines across repeated exposures
  - BCSOR:027 BCSO:0141 | moderated by: dose and dosing interval change how fast tolerance develops
  - BCSOR:025 BCSO:0150 | contributes to: tolerance can produce apparent nonresponse
---
# BCSO:0076 Tolerance

## 1. Identity
ID BCSO:0076, label Tolerance, module M05 Stress, Adaptation & Compensation, RC-3.0 parent System quality.
RC-3.0 definition: "Reduced response to a repeated input or intervention requiring increased intensity for comparable effect, when mechanistically established."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A system quality: a change in the dose-response relation after repeated exposure. Parent System quality fits. [authoring judgment]

## 3. Scope and distinctions
- Saturation BCSO:0072: no further response because a limit has been reached now; tolerance is a shift in the dose-response curve after repeated exposure.
- Nonresponse BCSO:0150: an outcome assessment; tolerance is one possible mechanism of it.
- Adaptation BCSO:0064: tolerance is often produced by an adaptive change (receptor down-regulation); the class names the reduced response, the adaptation is the process.
- Resilience BCSO:0077: unrelated despite the everyday sense of "tolerating" a stress.
- Without an established mechanism, a declining response is a trend (BCSO:0223), not tolerance.

## 4. Necessary conditions
- A repeated input or intervention.
- A reduced response at the same intensity, or a higher intensity needed for the same effect.
- An established mechanism (release condition).

## 5. Required attributes
- `input_ref`, `exposure_history`, `dose_response_before`, `dose_response_after`, `mechanism_ref`, `time`.

## 6. Connections
- is_a System quality (release parent, upper level).
- responds to (BCSOR:020) BCSO:0133 Intervention: continuous nitrate therapy, prolonged catecholamine infusion.
- mediated by (BCSOR:026) BCSO:0116 Mechanism: for nitrates, impaired bioactivation and oxidative stress; for catecholamines, receptor desensitization.
- has trend (BCSOR:072) BCSO:0223 Trend: falling response at fixed dose, or rising dose at fixed response.
- moderated by (BCSOR:027) BCSO:0141 Dose or intensity: continuous high-dose exposure produces tolerance faster.
- contributes to (BCSOR:025) BCSO:0150 Nonresponse: a tolerant patient may look like a nonresponder.
- Baroreceptor resetting is treated as adaptation (BCSO:0064), not tolerance; the Sensor record BCSO:0029 now links resetting to Trend BCSO:0223 instead (field 24).

## 7. Domain profile bindings
Not warranted: drug tolerance is coded per agent in clinical terminologies, so no single code matches this cross-domain class.

## 8. Physiological exemplar
Nitrate tolerance: continuous exposure to organic nitrates reduces their haemodynamic and anti-anginal effect within about a day, through impaired bioactivation and oxidative stress [S1, moderate]. In prolonged shock, vascular responsiveness to catecholamines declines, so higher doses are needed for the same pressure [S2, moderate].

## 9. Failure and pathophysiology
Tolerance turns a working treatment into an ineffective one and invites dose escalation with rising adverse effects. Reasoning fails when tolerance is assumed without mechanism, missing a new cause of nonresponse (A20). [authoring judgment]

## 10. Observables and measurement
Dose-response shift: dose needed for a fixed effect (µg/kg/min for vasopressors), or effect at fixed dose (mmHg, exercise time) over repeated exposures [S1, moderate] [S2, moderate].

## 11. Temporal behaviour
Hours to days for nitrates and catecholamines; partially reversible after a drug-free interval [S1, moderate].

## 12. Clinical reasoning use
Question: is the falling response tolerance, or something new (worsening disease, wrong diagnosis)? The class guards against assuming tolerance by default. [authoring judgment]

## 13. Intervention and pharmacological evidence
A daily nitrate-free interval limits nitrate tolerance [Evidence: expert consensus] [S1, moderate]. In catecholamine-refractory vasodilatory shock, vasopressin, acting through its own vascular smooth-muscle receptor rather than adrenergic receptors, raises arterial pressure and potentiates the vasoconstrictor effect of noradrenaline [Evidence: mechanistic] [S2, moderate].

## 14. Non-biological realization
Alarm fatigue in an operations team, where repeated alerts draw weaker responses. Mapping kind: heuristic; TM0. [authoring judgment]

## 15. Mathematical representation
A rightward shift of the dose-response curve: E(d) = E_max d^n / (EC50^n + d^n) with EC50 increasing over cumulative exposure. [S3, high]

## 16. Parameters and ranges
- nitrate-free interval used to limit tolerance | t_free | about 10 to 12 | h per day | [S1, moderate]

## 17. Computational realization
A dose-response record per intervention, updated with each exposure; RT05 flags tolerance only when a mechanism reference is present and otherwise opens a reassessment obligation via RT11 (A20). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names tolerance; P017 ReassessmentRequired is what a declining response triggers until tolerance is established.

## 19. Executable check
`tolerance(intervention, history)` requires repeated exposures, a dose-response shift and a mechanism reference. It refuses to label a declining response tolerance without a mechanism (release condition, A14), and returns a reassessment flag instead.

## 20. Falsifier
If the response did not recover after a drug-free interval and the dose-response curve had not shifted, the declining effect was not tolerance.

## 21. Competency questions
- Is the falling response tolerance, by which mechanism?
- What else could explain nonresponse here?

## 22. Axiom bindings
- A14 Causal-claim burden: tolerance requires an established mechanism.
- A15 Association non-equivalence: a decline over repeated doses is not by itself tolerance.
- A20 Nonresponse reassessment: nonresponse opens reassessment rather than defaulting to tolerance.

## 23. Source register
- S1: Münzel T, Daiber A and Mülsch A, 2005, Explaining the phenomenon of nitrate tolerance, Circulation Research 97(7).
- S2: Landry DW and Oliver JA, 2001, The pathogenesis of vasodilatory shock, New England Journal of Medicine 345(8):588 to 595, doi:10.1056/NEJMra002709; verified 2026-12-18.
- S3: Rang HP, Dale MM, Ritter JM and Flower RJ, 2007, Rang and Dale's Pharmacology, 6th edition, Churchill Livingstone (Elsevier), Edinburgh; chapter How drugs act: general principles, drug-receptor interactions and tolerance (page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
Source check 2026-12-18: S2 (Landry and Oliver 2001) supports a pressor effect and noradrenaline potentiation by vasopressin, not restoration of a pressure response as such; field 13 reworded.
The M03 Sensor record originally linked baroreceptor resetting to this class (now corrected to Trend BCSO:0223); resetting is better described as adaptation (BCSO:0064), since it shifts the operating point rather than requiring higher intensity for the same effect. The release parent System quality fits poorly for drug-specific tolerance, which is a property of an input-system pair.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
