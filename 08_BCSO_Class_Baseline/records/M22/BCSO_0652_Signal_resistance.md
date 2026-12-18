---
id: BCSO:0652
label: Signal resistance
module: M22
parent: BCSO:0016
constraints: A02, A03, A20, A56
predicates: none
links:
  - BCSOR:028 BCSO:0150 | signal resistance manifests as nonresponse despite adequate messenger concentration
  - BCSOR:111 BCSO:0653 | inhibits: resistance is a reduction of the receiver's sensitivity to the messenger
  - BCSOR:105 BCSO:0655 | triggers: resistance at the target tier drives compensatory elevation of upstream messengers in the axis
  - BCSOR:102 BCSO:0382 | indicator of: paired high messenger with low effect localises the fault to the target tier
  - BCSOR:019 BCSO:0328 | perturbed by: desensitization during sustained exposure is one route into a resistant state
---
# BCSO:0652 Signal resistance

## 1. Identity
ID BCSO:0652, label Signal resistance, module M22 Signalling & Neuromodulation, parent BCSO:0016 System state (RC-3.0 draft addition, Tier 2).
Definition: "State in which receivers respond less than expected to a messenger at adequate or raised concentration, usually with compensatory messenger elevation."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A system state, time-indexed, defined by the pairing of adequate messenger level with reduced response. Parent System state BCSO:0016 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the messenger, the receivers, the expected response and the measured level: insulin resistance (raised insulin with impaired glucose disposal); glucocorticoid resistance; leptin resistance.
- Desensitization BCSO:0328: a rapid, reversible loss of responsiveness during or after exposure; resistance is the persisting state, often reached through it.
- Intervention resistance BCSO:0329: a heritable or persistent change in a target population reducing intervention effect (as in antimicrobial resistance), not a receiver-sensitivity state.
- Permissive effect BCSO:0648: absence of a required background signal mimics resistance and is treated differently.
- Tolerance BCSO:0076: reduced effect of a repeated intervention; resistance here is stated for endogenous messengers as well.

## 4. Necessary conditions
- The messenger concentration is adequate or raised, measured and time-indexed.
- The response is below the expected value for that concentration, against a declared expectation.
- The reduction is at the receiver, not from messenger deficiency.

## 5. Required attributes
- `messenger_ref`, `receiver_ref`, `measured concentration` with unit, `expected response` and `observed response`, `duration`, `compensatory elevation` present or absent, `time` (A02).

## 6. Connections
- is_a BCSO:0016 System state (parent).
- manifests as (BCSOR:028) BCSO:0150 Nonresponse: the clinical presentation is a response absent at adequate exposure.
- inhibits (BCSOR:111) BCSO:0653 Signal sensitivity: resistance is reduced response per unit messenger.
- triggers (BCSOR:105) BCSO:0655 Signalling axis: target-tier resistance raises upstream messenger output through feedback.
- indicator of (BCSOR:102) BCSO:0382 Axis-level localisation: the paired high-messenger, low-effect pattern localises the lesion to the target tier.
- perturbed by (BCSOR:019) BCSO:0328 Desensitization: sustained exposure moves receivers towards the resistant state.

## 7. Domain profile bindings
A clinical profile binds specific resistance states to existing codes, for example SNOMED CT concepts for insulin resistance, and the supporting measurements (insulin, glucose) to LOINC; the profile selects the exact codes [S4, moderate].

## 8. Physiological exemplar
In insulin resistance, fasting and post-load insulin concentrations are raised while glucose disposal is impaired, and the compensatory hyperinsulinaemia maintains normal glucose until beta-cell output fails [S1, high]. In prolonged shock with high catecholamine exposure, vascular responsiveness to adrenergic agonists falls, so noradrenaline requirement rises without a matching pressure response, a receiver-level state distinct from inadequate dose [S2, moderate].

## 9. Failure and pathophysiology
Mechanisms include receptor downregulation, uncoupling, post-receptor signalling defects and, in vasoplegia, nitric oxide and potassium channel changes [S2, moderate] [S3, moderate]. Reasoning fails when escalating the messenger is treated as the only response; the escalation itself may deepen desensitization and add off-target harm [S2, moderate].

## 10. Observables and measurement
The paired observation is essential: messenger concentration plus a response measure (for example insulin with glucose; vasopressor dose in microgram per kg per minute with mean arterial pressure) [S1, high]. A response measure alone cannot distinguish resistance from messenger deficiency (A03) [authoring judgment].

## 11. Temporal behaviour
Desensitization develops within minutes to hours; established resistance states persist over days to years and resolve slowly, if at all, after the cause is removed [S2, high] [S1, moderate].

## 12. Clinical reasoning use
Question: is the missing response due to too little messenger, to a resistant receiver, or to a missing permissive signal? The error from ignoring it is dose escalation into a resistant receiver instead of switching pathway, for example adding vasopressin at a different receptor rather than raising noradrenaline further [S5, high].

## 13. Intervention and pharmacological evidence
In septic shock with rising noradrenaline requirement, adding vasopressin, which acts at V1a rather than adrenoceptors, is suggested and reduces catecholamine requirement [Evidence: guideline] [S5, high]. Intravenous corticosteroids are suggested with ongoing vasopressor requirement [Evidence: guideline] [S5, high]. In insulin resistance, weight reduction and metformin improve the state rather than increasing the messenger [Evidence: guideline] [S6, high].

## 14. Non-biological realization
A module that ignores a global control signal, so the controller escalates it and other modules that still respond are driven into overshoot [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Resistance is a change of the concentration-response relation: E = E_max·c^n/(c^n + EC50^n) with EC50 raised (rightward shift, surmountable) or E_max lowered (non-surmountable), diagnosed by the pair (c measured, E observed) lying below the reference curve; the resistance index is the ratio of observed to expected E at the measured c. [authoring judgment]

## 16. Parameters and ranges
- resistance index, observed over expected response at the measured concentration | R_sig | below 1 | dimensionless | [authoring judgment]
- noradrenaline infusion rate above which vasopressor requirement is commonly described as high in shock | q_NE_high | about 0.5 | microgram per kg per minute | [S7, low]

## 17. Computational realization
A state record `{messenger, receiver, c_measured, E_expected, E_observed, R_sig, compensatory_elevation}`. RT05 refuses a resistance claim without a measured messenger concentration and refuses attributing nonresponse to dose when R_sig is below the declared threshold; RT07 proposes a pathway switch rather than escalation; RT11 tracks cumulative exposure that produced the state. [authoring judgment]

## 18. Predicate roles
No predicate names Signal resistance in its source basis. A resistant state at adequate exposure makes P017 ReassessmentRequired true and blocks P018 MechanismMatched for further escalation of the same messenger [S8, high]. [authoring judgment]

## 19. Executable check
`validate_resistance(s)` refuses an instance with no measured messenger concentration, refuses one where the concentration is below the adequacy criterion (that is messenger deficiency), and refuses a dose escalation recommendation while a resistant state and an unchecked permissive signal are both declared.

## 20. Falsifier
If raising the messenger concentration within the declared adequate range restored the full expected response, the receivers were not resistant and the state was mis-assigned.

## 21. Competency questions
- Is the messenger adequate and the receiver unresponsive, or is the messenger deficient?
- Should the next step escalate the same messenger or switch pathway?

## 22. Axiom bindings
- A02 State-time binding: the paired level and response are time indexed.
- A03 Observation-state separation: resistance is inferred from the pair, never read off a response alone.
- A20 Nonresponse reassessment: nonresponse at adequate exposure obliges reassessment rather than escalation.
- A56 Regime awareness: the dose-response relation differs in the resistant regime.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; insulin, glucagon and diabetes mellitus chapter; edition and page to confirm.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and adrenergic agonists chapters; edition and page to confirm.
- S3: Lambden S, Creagh-Brown BC, Hunt J, Summers C, Forni LG, 2018, Definitions and pathophysiology of vasoplegic shock, Critical Care 22(1):174.
- S4: SNOMED CT international release, https://www.snomed.org, and LOINC, https://loinc.org; specific codes to confirm per profile.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S6: American Diabetes Association, 2024, Standards of Care in Diabetes, Diabetes Care 47(Supplement 1); pharmacologic approaches to glycemic treatment; section numbers to confirm.
- S7: Russell JA, 2019, Vasopressor therapy in critically ill patients with shock, Intensive Care Medicine 45(11):1503 to 1517.
- S8: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P017 and P018.

## 24. Known gaps and limitations
"Adequate or raised concentration" is not quantified, and adequacy is messenger-specific, so the record relies on a declared adequacy criterion. The definition says "usually with compensatory messenger elevation", which makes the compensatory finding supportive rather than necessary; in vasopressor resistance the elevation is iatrogenic rather than compensatory, which the wording does not cover. The 0.5 microgram per kg per minute figure is a commonly used descriptive threshold, not a guideline cut-off, and is graded low.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
