---
id: BCSO:0073
label: Exhaustion
module: M05
parent: System state
constraints: A06, A08, A12
predicates: P003
links:
  - BCSOR:007 BCSO:0050 | has state variable: exhaustion is characterized by critically low reserve
  - BCSOR:044 BCSO:0055 | follows: exhaustion follows sustained consumption
  - BCSOR:027 BCSO:0056 | moderated by: replenishment rate decides whether consumption ends in exhaustion
  - BCSOR:025 BCSO:0074 | contributes to: exhausted compensation fails
---
# BCSO:0073 Exhaustion

## 1. Identity
ID BCSO:0073, label Exhaustion, module M05 Stress, Adaptation & Compensation, RC-3.0 parent System state.
RC-3.0 definition: "Condition of critically reduced accessible resource or reserve after sustained consumption or stress."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A time-indexed system state: reserve or resource at or below a critical floor, reached by depletion. Parent System state fits. [authoring judgment]

## 3. Scope and distinctions
- Saturation BCSO:0072: at a magnitude limit now. Exhaustion is a depleted stock after sustained use; a saturated effector need not be exhausted, and an exhausted one is often no longer saturated because it can no longer produce maximal output.
- Overload BCSO:0071: demand above capacity; sustained overload leads to exhaustion.
- Decompensation BCSO:0074: the transition that exhaustion often causes.
- Reflex withdrawal (phase II of haemorrhage): an active sympathoinhibitory switch, not depletion. It reverses quickly with volume, so it is not exhaustion and must not be recorded as such. [authoring judgment]

## 4. Necessary conditions
- A declared resource or reserve with a critical floor.
- Accessible amount at or below that floor.
- A history of sustained consumption or stress that produced it.

## 5. Required attributes
- `reserve_ref`, `floor` with unit, `current_value`, `consumption_history`, `time` (A02), `reversibility`.

## 6. Connections
- is_a System state (release parent, in M02 as BCSO:0016).
- has state variable (BCSOR:007) BCSO:0050 Reserve capacity: critically low accessible reserve.
- follows (BCSOR:044) BCSO:0055 Consumption: hours of high catecholamine and vasopressin output.
- moderated by (BCSOR:027) BCSO:0056 Replenishment: with ongoing bleeding and no transfusion, replenishment cannot keep up.
- contributes to (BCSOR:025) BCSO:0074 Decompensation: exhausted compensation fails.
- Incoming: Overload BCSO:0071 precedes it.

## 7. Domain profile bindings
Not warranted: exhaustion here is a reserve-depletion state, and no external code matches it across domains.

## 8. Physiological exemplar
In prolonged haemorrhagic shock, plasma vasopressin, very high early, falls to inappropriately low levels, and vascular responsiveness to catecholamines declines; the late phase becomes vasodilatory and catecholamine-refractory [S1, moderate]. Guyton's account of progressive and irreversible shock describes depletion of high-energy phosphates in tissues and progressive cardiac depression after prolonged shock [S2, high].

## 9. Failure and pathophysiology
Exhaustion removes the support for compensation, so function falls even if the deficit is not growing. In the case test, the heart-rate-only effort proxy fell when compensation failed; that pattern fits both exhaustion and phase II reflex withdrawal, and only context (duration, response to volume, vasopressor responsiveness) separates them. A fall in effort markers is therefore ambiguous and must never be read as relief on its own. [authoring judgment]

## 10. Observables and measurement
Rising vasopressor requirement at fixed pressure target (µg/kg/min), falling pressure despite maximal tone, persistent lactate rise (mmol/L); plasma vasopressin (pg/mL) in research [S1, moderate] [S3, moderate].

## 11. Temporal behaviour
Develops over hours of sustained shock, not minutes; recovery from it is slow and may be incomplete (irreversible shock) [S2, high].

## 12. Clinical reasoning use
Question: has the system used up what was holding the function? Distinguishing exhaustion (hours, refractory) from reflex withdrawal (minutes, volume-responsive) changes what to give. [authoring judgment]

## 13. Intervention and pharmacological evidence
In vasodilatory shock with relative vasopressin deficiency, restoring plasma vasopressin to the levels seen in acute hypotension raises arterial pressure (by about 25 to 50 mmHg in the reports reviewed) and potentiates the vasoconstrictor effect of noradrenaline [Evidence: mechanistic] [S1, moderate]. In haemorrhage, the primary treatment remains control of bleeding and blood replacement [Evidence: guideline] [S4, high].

## 14. Non-biological realization
A battery bank drained during a long grid outage. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Exhausted(t) iff R_accessible(t) ≤ R_floor, with dR/dt = −consumption(t) + replenishment(t) integrated from t0. [authoring judgment]

## 16. Parameters and ranges
- arterial lactate, upper normal | Lac | about 2 | mmol/L | [S3, moderate]

## 17. Computational realization
A state flag per reserve from a stock model. It supplies ReserveBelowFloor to P003 StrainedCompensation [S5, high]. RT04 holds the stock; RT05 raises the flag; when effort markers fall while function falls, RT05 returns UNKNOWN between exhaustion and reflex withdrawal until a discriminating observation (duration, volume response) is available (A12). [authoring judgment]

## 18. Predicate roles
- P003 StrainedCompensation(Z_t, Profile): this class supplies the ReserveBelowFloor disjunct; P003 names BCSO:0073 in its release source [S5, high].
- P004 Decompensated lists "exhausted" among the ways compensation fails, so exhaustion is an input there [S5, high].

## 19. Executable check
`exhausted(reserve)` requires a floor and a current accessible value. It refuses to assert exhaustion from a fall in an effort marker alone, and refuses a floor with no unit or reference.

## 20. Falsifier
If states labelled exhaustion recovered fully within minutes of a fluid bolus, they were reflex withdrawal or hypovolaemia, not depletion.

## 21. Competency questions
- Has the reserve holding this function been used up?
- Is the fall in effort markers exhaustion or reflex withdrawal?

## 22. Axiom bindings
- A06 Reserve contextuality: the floor is defined relative to function and horizon.
- A08 Health beyond output: reserve depletion is material even while output holds.
- A12 Uncertainty explicitness: an ambiguous fall in effort is UNKNOWN, not "improved".

## 23. Source register
- S1: Landry DW and Oliver JA, 2001, The pathogenesis of vasodilatory shock, New England Journal of Medicine 345(8):588 to 595, doi:10.1056/NEJMra002709; verified 2026-12-18.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; circulatory shock, progressive and irreversible shock (chapter/page not verified); verified 2026-12-18.
- S3: Vincent JL and De Backer D, 2013, Circulatory shock, New England Journal of Medicine 369(18).
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P003, P004.

## 24. Known gaps and limitations
Source check 2026-12-18: S1 (Landry and Oliver 2001) reports that restoring vasopressin raises pressure by about 25 to 50 mmHg and potentiates noradrenaline, but does not state that it reduces catecholamine requirement; field 13 corrected.
No bedside measure of accessible reserve exists; exhaustion is inferred. The phase II reflex and true exhaustion produce similar effort signatures, which the release predicates do not separate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
