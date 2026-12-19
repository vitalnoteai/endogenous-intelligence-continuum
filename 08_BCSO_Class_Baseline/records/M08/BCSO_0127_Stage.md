---
id: BCSO:0127
label: Stage
module: M08
parent: Information content entity
constraints: A02, A34, A35, A56
predicates: none
links:
  - BCSOR:080 BCSO:0243 | has scale: stages form an ordered categorical scale with defined criteria
  - BCSOR:066 BCSO:0213 | has boundary condition: the population and criteria version in which the staging applies
  - BCSOR:038 BCSO:0128 | has prognosis: a stage carries the prognosis associated with that position in the progression
  - BCSOR:059 BCSO:0179 | governed by: staging criteria are set by a named guideline or standard
---
# BCSO:0127 Stage

## 1. Identity
ID BCSO:0127, label Stage, module M08 Diagnostic Reasoning, RC-3.0 parent Information content entity.
RC-3.0 definition: "A categorized position within a declared progression model, assigned by defined criteria rather than by position in a time course."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a category assigned by applying criteria to a modeled progression. It is about a state, not the state itself. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a stage label from a named staging system applied to a subject at a time: KDIGO acute kidney injury stage 2 on day 1 after haemorrhagic shock; "compensated", "decompensated" or "irreversible" shock in a declared shock-progression model; a TNM stage.
- Severity BCSO:0126: magnitude now. Stage is position in a sequence. ATLS haemorrhage classes are severity grades, not stages, because they do not claim a modeled lifecycle; the compensated-to-decompensated sequence of shock is a progression model.
- Phase BCSO:0229: a defined interval or regime within a lifecycle, response or progression, fixed by where the process has got to in time. Test: is the position assigned by applying declared criteria to observations, or by the interval the process is in? Criteria-based assignment is a stage; a time-course interval (the first 24 hours of resuscitation, the flow phase of injury) is a phase, even when the intervals are ordered and named.
- Progression BCSO:0090: the process that moves a condition through stages.
- Prognosis BCSO:0128: the forecast that a stage often informs.

## 4. Necessary conditions
- A declared progression model with ordered positions. Remove it and the label is a category, not a stage.
- Defined, published or declared criteria for each position, applied to observations. A position read off elapsed time or off the interval the process is in is a Phase BCSO:0229, not a stage.
- A subject and time of assignment (A02).

## 5. Required attributes
- `subject_ref`, `staging_system` with version, `stage_value`, `criteria_met[]` with the observations used, `time`, `progression_model_ref`, `population` to which the system applies, `assigned_by`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has scale (BCSOR:080) BCSO:0243 Measurement scale: ordered stage categories.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: population and version.
- has prognosis (BCSOR:038) BCSO:0128 Prognosis.
- governed by (BCSOR:059) BCSO:0179 Policy: the guideline or standard that defines the criteria.
- The progression the stage is a position in is Progression BCSO:0090; no release relation expresses "position in", so it is held as an attribute.

## 7. Domain profile bindings
HL7 FHIR R4 Condition.stage (summary, assessment, type) carries a stage with the staging system and supporting assessments in the clinical profile [S4, high]. Mapping is structural; the staging system itself (KDIGO, AJCC) supplies the codes. [authoring judgment]

## 8. Physiological exemplar
Haemorrhagic shock reduces renal perfusion, and acute kidney injury after resuscitation is staged by KDIGO: stage 1 is a creatinine rise to 1.5 to 1.9 times baseline or by at least 0.3 mg/dL within 48 hours, or urine output below 0.5 mL/kg/h for 6 to 12 hours; stage 2 is 2.0 to 2.9 times baseline or that low output for 12 hours or more; stage 3 is 3.0 times baseline, creatinine at least 4.0 mg/dL, initiation of renal replacement, or output below 0.3 mL/kg/h for 24 hours or anuria for 12 hours [S1, high]. Shock is commonly described as progressing through compensated, decompensated (progressive) and irreversible stages [S2, high].

## 9. Failure and pathophysiology
Staging fails when criteria are applied with missing inputs (no baseline creatinine), when a stage is treated as a severity score, or when progression is assumed to be one-way and reversible along the same path. The "irreversible" stage of shock is defined by failure to respond to resuscitation, which can only be applied in retrospect [S2, high]. [authoring judgment]

## 10. Observables and measurement
Stage is assigned from defined observations: serum creatinine (mg/dL or µmol/L), urine output (mL/kg/h) over defined windows for KDIGO [S1, high]; tumour, node and metastasis findings for TNM [S3, high].

## 11. Temporal behaviour
Stage is assigned at a time and can change as the condition progresses or regresses; KDIGO uses windows of 48 hours and 7 days for creatinine and 6, 12 and 24 hours for urine output [S1, high]. Some staging systems record the stage at diagnosis as fixed for prognosis, separate from later restaging [S3, high].

## 12. Clinical reasoning use
Question: where along the modeled progression is this condition, and what does that imply for next steps? The error from ignoring the class is reading a stage as current severity, or missing that a patient has moved stage, for example rising creatinine after a haemorrhage that was "successfully" resuscitated [S1, high].

## 13. Intervention and pharmacological evidence
Stage-based management is guideline practice in acute kidney injury: avoiding nephrotoxins and optimizing volume and perfusion across stages, with renal replacement considered at higher stages or with life-threatening complications [Evidence: guideline] [S1, high].

## 14. Non-biological realization
Software release stages (alpha, beta, release candidate, general availability) assigned by declared criteria in a declared progression model, not by time since the first build, or degradation stages of a battery cell under a declared ageing model. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A staging system is an ordered set S = (s_1 < s_2 < ... < s_n) with criteria functions c_i: observations → {true, false}; stage(x, t) = max{s_i : c_i(x_t) = true} under the system's tie rules [S1, high]. Order supports comparison but not arithmetic. [authoring judgment]

## 16. Parameters and ranges
- KDIGO stage 1 creatinine ratio to baseline | Cr_ratio_1 | 1.5 to 1.9 | ratio | [S1, high]
- KDIGO stage 2 creatinine ratio to baseline | Cr_ratio_2 | 2.0 to 2.9 | ratio | [S1, high]
- KDIGO stage 3 creatinine ratio to baseline | Cr_ratio_3 | 3.0 or more | ratio | [S1, high]
- KDIGO urine output threshold for stages 1 and 2 | UO_12 | below 0.5 | mL/kg/h | [S1, high]
- KDIGO urine output threshold for stage 3 | UO_3 | below 0.3 for 24 h, or anuria for 12 h | mL/kg/h | [S1, high]

## 17. Computational realization
A `Stage` assignment produced by a versioned staging function from declared observations and windows. RT05 (semantic validator) applies the criteria and returns UNKNOWN when a required input (for example, baseline creatinine) is missing; RT03 keeps the staging system version (A35); RT11 opens obligations tied to stage transitions. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names BCSO:0127 in its source basis, and no predicate takes a stage as an argument.

## 19. Executable check
`validate_stage(st)` requires a staging system with version, the observations used, a time and a subject. It refuses a stage with no named staging system, refuses a stage assigned when a required criterion input is missing (returns UNKNOWN instead), refuses an assignment whose only input is elapsed time or the interval the process is in (that position is a Phase BCSO:0229), and refuses arithmetic on stage values.

## 20. Falsifier
If patients assigned to higher stages of a declared staging system showed no ordered difference in the outcomes the progression model predicts (for example, KDIGO stage not associated with mortality or renal replacement in the validated population), the staging would not represent positions in a real progression.

## 21. Competency questions
- Which stage is this condition in, under which system and version, and since when?
- Which criteria placed it there, and which inputs were missing?
- Has the stage changed since the last assessment?

## 22. Axiom bindings
- A02 State-time binding: a stage is assigned at a time.
- A34 Semantic determinacy: criteria, windows and value domains are declared for deterministic assignment.
- A35 Version provenance: the staging system version is identifiable after revisions.
- A56 Regime awareness: stage models of shock include an irreversible stage, and reverse movement is not assumed to follow the forward path.

## 23. Source register
- S1: Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group, 2012, KDIGO Clinical Practice Guideline for Acute Kidney Injury, Kidney International Supplements 2(1):1 to 138.
- S2: Hall JE and Hall ME, 2021 (published June 2020), Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, chapter 24 (Circulatory Shock and Its Treatment) (pages not verified); verified 2026-12-18.
- S3: Amin MB et al. (editors), 2017, AJCC Cancer Staging Manual, 8th edition, Springer, ISBN 978-3-319-40617-6 (chapter/page not verified); verified 2026-12-18.
- S4: HL7 International, FHIR Release 4 (4.0.1), 2019, Condition resource, stage element.

## 24. Known gaps and limitations
No BCSOR relation expresses "position in" between a stage and the Progression BCSO:0090 or lifecycle it belongs to. BCSOR:038 has prognosis is defined from a state or condition; using it from a stage (an information entity) is an approximation. RC-3.0 C076 made a declared progression model and criteria-based assignment necessary, which draws in the release both the line against Phase BCSO:0229 (time-course intervals) and the line against severity grades such as ATLS haemorrhage classes, which claim no progression model. What the change does not supply is a definition of "progression model", so whether a loose clinical sequence such as compensated-to-decompensated shock counts as one is still a profile judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
