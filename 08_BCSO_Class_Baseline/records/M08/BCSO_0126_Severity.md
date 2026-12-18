---
id: BCSO:0126
label: Severity
module: M08
parent: Quality
constraints: A08, A34, A43, A53
predicates: none
links:
  - BCSOR:080 BCSO:0243 | has scale: severity is only meaningful on a declared scale
  - BCSOR:094 BCSO:0276 | valid at scale: the organizational scale the severity grade refers to
  - BCSOR:072 BCSO:0223 | has trend: severity changes over time and its direction matters
  - BCSOR:077 BCSO:0240 | has quantity kind: the kind of quantity the severity measure expresses
---
# BCSO:0126 Severity

## 1. Identity
ID BCSO:0126, label Severity, module M08 Diagnostic Reasoning, frozen parent Quality.
Frozen definition: "Magnitude or extent of dysfunction, burden, risk, or functional impairment under a declared scale."
Development record. RC-2.2 frozen definition controls.

## 2. Ontological category
A quality of a condition, dysfunction or burden: how much of it there is, on a declared scale. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a magnitude of a named dysfunction on a named scale at a time: ATLS haemorrhage class III; shock index 1.2; base deficit 8 mmol/L; SOFA score 6.
- Stage BCSO:0127: position in a modeled progression. Severity is magnitude now; stage is where along a sequence. A cancer can be early stage and severe in symptoms; haemorrhage class is a severity grade, not a lifecycle stage.
- Risk BCSO:0129 and Prognosis BCSO:0128: future-directed. The frozen definition lets severity include "risk", which overlaps; this record treats a risk-based severity scale as severity only when the scale itself is declared as a severity scale.
- Functional loss BCSO:0026: the loss itself; severity is its graded magnitude.
- Dysfunction BCSO:0078: the bearer.

## 4. Necessary conditions
- A bearer: a dysfunction, burden, risk or impairment.
- A declared scale with ordered levels or a quantity. Remove the scale and "severe" is undefined.
- A time of assessment.

## 5. Required attributes
- `bearer_ref`, `value`, `scale_ref` with version, `quantity_kind`, `unit` or ordinal levels, `time`, `inputs[]` (the observations used), `scale_population` and validity domain, `organizational_scale` (A53).

## 6. Connections
- is_a Quality (frozen parent, upper level).
- has scale (BCSOR:080) BCSO:0243 Measurement scale: ATLS class, shock index, base deficit bands, SOFA.
- valid at scale (BCSOR:094) BCSO:0276 Scale: patient-level shock severity, not organ-level.
- has trend (BCSOR:072) BCSO:0223 Trend.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: ordinal score, ratio, concentration.
- Incoming: Diagnosis BCSO:0124 has severity; records in M04, M05 and M06 link dysfunction, deficit and burden to it.

## 7. Domain profile bindings
HL7 FHIR R4 Condition.severity (with example codes for mild, moderate, severe) and Observation for scored scales carry severity in the clinical profile [S6, high]. Mapping is structural: FHIR severity codes are not tied to a declared scale unless the profile binds one. [authoring judgment]

## 8. Physiological exemplar
Haemorrhage severity in the emergency department is graded by ATLS class (I: up to 15 percent blood volume loss; II: 15 to 30; III: 30 to 40; IV: more than 40) [S1, high], by shock index (heart rate divided by systolic pressure), with registry-derived groups below 0.6, 0.6 to under 1.0, 1.0 to under 1.4 and 1.4 or more tracking transfusion need [S2, moderate], and by base deficit bands [S3, moderate]. Heart rate alone is not a valid severity measure: it is often blunted in the elderly or beta-blocked and can fall at around 30 percent loss as phase II sympathoinhibition sets in [S4, moderate].

## 9. Failure and pathophysiology
Severity is misjudged when the scale's inputs are unreliable (a single heart rate, an early haemoglobin), when a scale is used outside its validated population (adult shock index cut-offs in children), or when a composite score hides which component drives it [S1, high]. Preserved blood pressure in compensated haemorrhage leads to underestimated severity if output alone is read (A08). [authoring judgment]

## 10. Observables and measurement
Each scale declares inputs and units: blood loss as percent of estimated volume, shock index (dimensionless), base deficit (mmol/L), lactate (mmol/L), SOFA points (0 to 24) [S1, high] [S5, high]. Inputs are measured; severity is derived by the scale's rule.

## 11. Temporal behaviour
Severity changes over minutes in active bleeding. Its trend matters as much as its level: a rising shock index or base deficit despite treatment signals ongoing loss [S2, moderate].

## 12. Clinical reasoning use
Question: how bad is it now, on which scale, and is it getting worse? The error from ignoring the class is under-resuscitating a class III haemorrhage because blood pressure is still near normal, or reading a falling heart rate as improvement [S1, high] [S4, moderate].

## 13. Intervention and pharmacological evidence
Severity grades guide intensity of treatment: ATLS recommends early blood products and haemorrhage control for class III and IV haemorrhage, while class I usually needs little volume replacement [Evidence: guideline] [S1, high]. In a randomized trial of severely injured bleeding patients, a 1:1:1 plasma, platelet and red cell ratio did not significantly reduce 24-hour or 30-day mortality compared with 1:1:2, but more patients achieved haemostasis and fewer died of exsanguination by 24 hours [Evidence: RCT] [S7, high].

## 14. Non-biological realization
Incident severity levels in IT operations (SEV1 to SEV4), defined by declared criteria on user impact and data loss. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
sev: X_t → L, a map from the observed state to an ordered set L (ordinal scale) or to ℝ≥0 (quantity), defined by the scale's rule; for example SI = HR / SBP, or class = f(percent loss) [S1, high]. Ordinal severity supports order comparisons only, not arithmetic. [authoring judgment]

## 16. Parameters and ranges
- ATLS class I blood loss | L_I | up to 15 | percent of blood volume | [S1, high]
- ATLS class II blood loss | L_II | 15 to 30 | percent of blood volume | [S1, high]
- ATLS class III blood loss | L_III | 30 to 40 | percent of blood volume | [S1, high]
- ATLS class IV blood loss | L_IV | more than 40 | percent of blood volume | [S1, high]
- shock index registry groups | SI_groups | below 0.6, 0.6 to under 1.0, 1.0 to under 1.4, 1.4 or more | dimensionless | [S2, moderate]
- SOFA score range | SOFA | 0 to 24 | points | [S5, high]

## 17. Computational realization
A `Severity` value computed by a versioned scale function from declared inputs. RT05 (semantic validator) applies the scale only within its validated population and refuses arithmetic on ordinal grades; RT07 inference adapters and RT04 (type and unit checker) supply checked inputs; RT11 tracks trend-based obligations (for example, rising severity triggers escalation). [authoring judgment]

## 18. Predicate roles
Not warranted: no frozen UBSRL predicate names BCSO:0126 in its source basis; severity feeds profile thresholds used by P001 and P003 only through profile rules.

## 19. Executable check
`validate_severity(s)` requires a bearer, a declared scale with version, inputs and a time. It refuses a severity with no declared scale, refuses averaging or subtracting ordinal grades, and refuses a haemorrhage severity derived from heart rate alone.

## 20. Falsifier
If a declared severity scale showed no ordered relation to outcomes it is meant to track (for example, higher ATLS class or shock index group not associated with greater transfusion need or mortality in the validated population), it would not be measuring severity in this sense.

## 21. Competency questions
- How severe is this dysfunction now, on which scale, from which inputs?
- Is severity rising or falling, and on which channels?
- Is the scale valid for this patient's population?

## 22. Axiom bindings
- A08 Health beyond output: severity must account for compensation and burden, not only current output.
- A34 Semantic determinacy: the scale, levels and value domain are declared.
- A43 Unit compatibility: thresholds are applied only to compatible quantities.
- A53 Scale binding: the organizational scale of the severity claim is declared.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, shock chapter, classes of haemorrhage (chapter numbers and pages not verified); verified 2026-12-18.
- S2: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S3: Mutschler M et al., 2013, Renaissance of base deficit for the initial assessment of trauma patients: a base deficit-based classification for hypovolemic shock developed on data from 16,305 patients derived from the TraumaRegister DGU, Critical Care 17(2):R42.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S5: Vincent JL et al., 1996, The SOFA (Sepsis-related Organ Failure Assessment) score to describe organ dysfunction/failure, Intensive Care Medicine 22(7):707 to 710.
- S6: HL7 International, FHIR Release 4 (4.0.1), 2019, Condition resource, severity element.
- S7: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5):471 to 482.

## 24. Known gaps and limitations
The frozen definition includes "risk" in what severity can measure, which overlaps with Risk BCSO:0129; a profile must say whether a risk score (for example, predicted mortality) is a severity scale or a risk estimate. "Scale" is used both for measurement scale (BCSO:0243) and organizational scale (BCSO:0276); this record links both, with distinct meanings.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
