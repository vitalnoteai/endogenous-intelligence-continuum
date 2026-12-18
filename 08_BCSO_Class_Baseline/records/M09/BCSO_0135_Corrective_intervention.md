---
id: BCSO:0135
label: Corrective intervention
module: M09
parent: Intervention
constraints: A07, A16, A20, A36
predicates: none
links:
  - BCSOR:039 BCSO:0078 | targets: a corrective intervention acts on an identified dysfunction
  - BCSOR:039 BCSO:0116 | targets: or on the mechanism producing it
  - BCSOR:041 BCSO:0124 | requires precondition: the dysfunction or mechanism must be identified before correction is valid
  - BCSOR:040 BCSO:0140 | justified by: the link from identified mechanism to expected correction is explicit
  - BCSOR:046 BCSO:0147 | expected to produce: correction predicts removal or reversal of the deficit, not only a better reading
---
# BCSO:0135 Corrective intervention

## 1. Identity
ID BCSO:0135, label Corrective intervention, module M09 Intervention & Treatment Logic, RC-3.0 parent Intervention (BCSO:0133).
RC-3.0 definition: "An intervention intended to remove or reverse an identified dysfunction or mechanism that is its declared target."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process, an intervention classified by intent: acting on an identified dysfunction or its mechanism. Parent Intervention fits. [authoring judgment]

## 3. Scope and distinctions
An instance acts directly on an identified dysfunction or mechanism: surgical ligation or angiographic embolization of a bleeding vessel (remove the source), fibrinogen concentrate for hypofibrinogenaemia (reverse a deficit), replacement of a fixed measured loss where the deficit itself is the declared target (compensate for).
- Supportive intervention BCSO:0136: preserves function while the mechanism is unresolved. Transfusion during ongoing bleeding is supportive; stopping the bleeding is corrective. The test: does the action change the mechanism, or the consequences?
- Rollback BCSO:0298: a subclass that returns a system to a prior known state.
- Containment BCSO:0296: limits propagation, exposure or consequence while preserving safe function. RC-3.0 C061 removed "contain" from this definition, so a pelvic binder applied to limit bleeding from an open-book pelvic fracture is containment, not correction.
- Compensation BCSO:0065: an internal response that masks a deficit; the RC-3.0 definition still says "compensate for", so an external action that offsets a deficit falls here too (see field 24).
- Palliative intervention BCSO:0138: does not require reversal of the primary mechanism.

## 4. Necessary conditions
- An identified dysfunction or mechanism. Without identification the action is empirical or supportive, not corrective.
- Intent to remove, reverse or compensate for it. Limiting its spread or consequence is Containment BCSO:0296, not a mode of correction.

## 5. Required attributes
- `dysfunction_ref` or `mechanism_ref`, `mode` (remove, reverse, compensate), `identification_evidence_ref`, `reversibility` (A36), `expected_response` with monitoring criterion, plus the Intervention attributes.

## 6. Connections
- is_a BCSO:0133 Intervention (release parent).
- targets (BCSOR:039) BCSO:0078 Dysfunction: the ongoing loss of vascular integrity.
- targets (BCSOR:039) BCSO:0116 Mechanism: the bleeding source, hyperfibrinolysis.
- requires precondition (BCSOR:041) BCSO:0124 Diagnosis: the source of bleeding must be localized (FAST, CT, examination) before targeted control.
- justified by (BCSOR:040) BCSO:0140 Intervention rationale: the identified mechanism and evidence that the action corrects it.
- expected to produce (BCSOR:046) BCSO:0147 Expected response: bleeding stops, transfusion requirement falls, lactate clears.

## 7. Domain profile bindings
Not warranted: corrective intent is a neutral classification, and procedure codes in clinical profiles do not record intent separately.

## 8. Physiological exemplar
In a patient with haemorrhagic shock from a splenic injury, splenectomy or angioembolization removes the bleeding source; guidelines recommend that patients in haemorrhagic shock with an identified source undergo immediate bleeding control [S1, moderate] [S2, high]. Fibrinogen replacement is recommended when plasma fibrinogen is 1.5 g/L or less with significant bleeding, reversing a measured deficit [S1, moderate].

## 9. Failure and pathophysiology
Correction fails when the mechanism was misidentified (bleeding from a second source), incompletely corrected, or recurs. A reasoning failure is to call an action corrective when it only offsets a consequence: a vasopressor raising pressure in uncontrolled bleeding does not correct the bleeding (A07). [authoring judgment]

## 10. Observables and measurement
Correction is shown by the mechanism-level observable, not only the headline output: cessation of bleeding on imaging or in drain output, falling transfusion need, clearing lactate (mmol/L), normalizing fibrinogen (g/L) [S1, moderate] [S2, high].

## 11. Temporal behaviour
Correction can be immediate (vessel ligation) or gradual (factor replacement). After correction, compensation should unwind and burden fall over minutes to hours; persistent compensation after "correction" suggests the mechanism is not fixed. [authoring judgment]

## 12. Clinical reasoning use
Question: is this action changing the mechanism, or only its consequences? The error from ignoring the class is to treat a supported patient as a corrected one, and stop looking for the source. [authoring judgment]

## 13. Intervention and pharmacological evidence
Immediate bleeding control in haemorrhagic shock with an identified source is recommended [Evidence: guideline] [S1, moderate]. Fibrinogen concentrate or cryoprecipitate when fibrinogen is 1.5 g/L or less is recommended [Evidence: guideline] [S1, moderate].

## 14. Non-biological realization
A code fix that removes the root cause of a production incident, as opposed to restarting the failing service. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
If the deficit is a parameter or state δ(t) driving dysfunction, a corrective action a has E[δ(t_end) | a] < δ(t_start) and acts on δ itself, not only on the output y. Formally, ∂δ/∂u ≠ 0 for corrective u, whereas for purely supportive u, ∂δ/∂u = 0 and ∂y/∂u ≠ 0. [authoring judgment]

## 16. Parameters and ranges
- fibrinogen threshold for replacement in bleeding trauma | Fib_trigger | 1.5 or less | g/L | [S1, moderate]

## 17. Computational realization
A `CorrectiveIntervention` linked to a mechanism or dysfunction node and to the evidence that identified it. RT09 (assurance kernel) refuses a corrective label without an identified mechanism; RT11 (monitor) tracks the mechanism-level observable and raises a reassessment obligation if the deficit persists after adequate exposure (A20, P017). [authoring judgment]

## 18. Predicate roles
No release predicate names Corrective intervention. It is the action argument of P018 MechanismMatched, which needs the target to match a maintained mechanism hypothesis, and of P007 ActionAdmissible [S3, high]. Nonresponse after it feeds P017 ReassessmentRequired [S3, high].

## 19. Executable check
`validate_corrective(a)` refuses an instance with no identified dysfunction or mechanism; refuses a success claim based only on the headline output when the mechanism observable is absent; and refuses to close the deficit obligation while the deficit persists.

## 20. Falsifier
If the mechanism-level observable (bleeding, factor level) did not change after an adequately delivered corrective intervention while the headline output did, the action was supportive, not corrective.

## 21. Competency questions
- Which identified dysfunction or mechanism does this act on, and how was it identified?
- How will we know the mechanism, not only the output, has changed?
- If the deficit persists after adequate exposure, which assumption is reassessed?

## 22. Axiom bindings
- A07 Compensation distinction: offsetting a deficit is not removing it; the record keeps the two distinct even though the definition includes "compensate for".
- A16 Intervention rationale: corrective actions are mechanism-targeted and need target, rationale, expected response and monitoring criterion.
- A20 Nonresponse reassessment: adequate correction without response reopens the mechanism.
- A36 Reversibility awareness: many corrective acts (splenectomy) are irreversible and need higher thresholds.

## 23. Source register
- S1: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61) and chapter 5 Abdominal and Pelvic Trauma (pp. 82 to 101); specific page not verified; verified 2026-12-18.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007, P017, P018.

## 24. Known gaps and limitations
Finding, still open at RC-3.0: "compensate for" in the definition overlaps with Supportive intervention BCSO:0136 and blurs A07; an external action that offsets a deficit without changing the mechanism (a transfusion replacing ongoing loss) could be classed either way. RC-3.0 C060 fixed this by dropping "compensate for" and confining the class to the dysfunction or mechanism "that is its declared target", but C061, applied after it to the same field, restored "compensate for" and dropped the declared-target clause, so the defect is back in the canonical text. This record therefore keeps its own rule: offsetting is corrective only when the deficit is the declared target (replacing a fixed loss), and supportive when the mechanism continues. A profile must state the rule. RC-3.0 C061 did settle the other boundary: "contain" is gone from the definition, so limiting spread or consequence is Containment BCSO:0296.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
