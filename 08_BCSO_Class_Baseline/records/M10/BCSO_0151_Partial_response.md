---
id: BCSO:0151
label: Partial response
module: M10
parent: Outcome assessment
constraints: A09, A12, A46
predicates: P017
links:
  - BCSOR:018 BCSO:0166 | constrained by: partial response is judged against a set of prespecified response criteria
  - BCSOR:066 BCSO:0230 | has boundary condition: the assessment holds only within the declared observation window
  - BCSOR:034 BCSO:0115 | updates belief in: a split response reweights the differential, often toward a second mechanism
  - BCSOR:057 BCSO:0177 | escalates to: a partial or transient response in haemorrhage escalates to definitive control
---
# BCSO:0151 Partial response

## 1. Identity
ID BCSO:0151, label Partial response, module M10 Response, Recovery & Prevention, RC-3.0 parent Outcome assessment.
RC-3.0 definition: "An assessment that some but not all prespecified response criteria were met within the relevant interval."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a judgment over a set of criteria, recording which were met and which were not. Parent Outcome assessment fits. [authoring judgment]

## 3. Scope and distinctions
An instance requires at least two prespecified criteria, at least one met and at least one unmet, in the same window: after blood products, MAP rose to 75 mmHg (met) but lactate stayed at 5 mmol/L and urine output remained under 0.5 mL/kg/h (unmet).
- Nonresponse BCSO:0150: no criterion met. Test: count of met criteria is zero.
- Full response (not a separate class; the assessment that all criteria were met).
- Transient response (ATLS term): criteria met then lost. That is a temporal pattern; whether it is partial depends on whether persistence is one of the criteria [S1, high].
- Partial response as a category of a single graded scale, such as RECIST "partial response" (at least a 30 percent decrease in tumour diameters), is a different usage: one criterion met at an intermediate grade [S2, high]. Profiles must say which usage they mean (field 24).

## 4. Necessary conditions
- Two or more prespecified criteria. With one criterion the class cannot apply under this definition.
- An observation for each criterion within the window; any criterion without one is UNKNOWN, and partial response is asserted only on criteria actually assessed (A12).
- At least one criterion met and at least one not met.

## 5. Required attributes
- `intervention_ref`, `criteria[]` each with status met, unmet or unknown, `window`, `exposure_adequacy`, `assessed_at` (A02), `pattern` (which domains responded).

## 6. Connections
- is_a Outcome assessment BCSO:0234 (release parent, M02).
- constrained by (BCSOR:018) BCSO:0166 Response criterion: the set of criteria (pressure, heart rate, lactate, urine output).
- has boundary condition (BCSOR:066) BCSO:0230 Observation window.
- updates belief in (BCSOR:034) BCSO:0115 Differential set: pressure up but lactate not clearing suggests ongoing occult hypoperfusion or a second process (A09).
- escalates to (BCSOR:057) BCSO:0177 Escalation.

## 7. Domain profile bindings
In an oncology profile, RECIST 1.1 defines "partial response" as a coded category [S2, high]; that is a graded single-criterion usage and binds only in that profile. [authoring judgment]

## 8. Physiological exemplar
A pressure response with persistent hyperlactataemia after haemorrhage: macro-haemodynamics have improved while tissue perfusion has not, a pattern the European trauma guideline addresses by recommending serial lactate or base deficit to monitor bleeding and shock rather than pressure alone [S3, high].

## 9. Failure and pathophysiology
Partial response arises when the intervention corrects one mechanism of several (A09), when one variable responds faster than another (pressure in minutes, lactate in hours), or when compensation holds one output while the deficit persists [S3, high] [authoring judgment]. The reasoning failure is to report the met criterion as "response" and drop the unmet ones.

## 10. Observables and measurement
Those of each criterion, read together: MAP (mmHg), heart rate (beats/min), lactate (mmol/L), base deficit (mmol/L), urine output (mL/kg/h) [S3, high].

## 11. Temporal behaviour
Criteria with different time constants make partial response common early and less common late; a profile should set per-criterion windows rather than one window for all [authoring judgment]. A partial response that becomes full within the window is a timing artefact, not a partial response.

## 12. Clinical reasoning use
Question: which parts of the problem has the treatment fixed, and which not? Ignoring the class collapses a split result into "responder" and misses the residual mechanism [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: Partial response is an assessment of an intervention's effect rather than a target of treatment; the next intervention is chosen by the unmet criteria and recorded there.

## 14. Non-biological realization
A performance fix that brings mean latency under target but leaves p99 latency and error rate above target in the same window [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
For criteria C = {c_1, …, c_n}, n ≥ 2, with status s_i ∈ {met, unmet, unknown}: PR = (|{i: s_i = met}| ≥ 1) ∧ (|{i: s_i = unmet}| ≥ 1). Response fraction r = |met| / |{i: s_i ≠ unknown}|, reported with the unknown count. [authoring judgment]

## 16. Parameters and ranges
- RECIST 1.1 partial response threshold (graded single-criterion usage) | ΔD_PR | at least 30 percent decrease in sum of target-lesion diameters | percent | [S2, high]
- lactate level above which hypoperfusion concern persists | Lac | above 2 | mmol/L | [S4, high]

## 17. Computational realization
A `PartialResponse` assessment produced by RT05 (semantic validator) from per-criterion statuses reported by RT11 (monitor). It keeps unmet criteria as open items: RT11 opens a reassessment obligation for each, and RT08 (planner) is asked to target the unmet criterion specifically [S5, high]. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): input. P017 lists nonresponse among its triggers and does not name partial response; this record treats each unmet criterion as a nonresponse on that criterion, so a profile may make P017 TRUE on a partial response [S6, high]. [authoring judgment]

## 19. Executable check
`partial_response(criteria_status, window)` refuses to assert partial response with fewer than two prespecified criteria, refuses to count an unknown criterion as met or unmet, and refuses to return "response" when any criterion is unmet.

## 20. Falsifier
If patients classed as partial responders had the same subsequent course as full responders (for example, the same rate of later deterioration or escalation), the unmet criteria were not meaningful and the distinction is not doing work.

## 21. Competency questions
- Which criteria were met and which were not?
- Does the pattern point to a second mechanism or a slower time constant?
- Is the partial response stable, improving or being lost?

## 22. Axiom bindings
- A09 Many-to-many manifestation: a split response often means more than one mechanism is involved.
- A12 Uncertainty explicitness: unassessed criteria remain unknown.
- A46 Outcome realization distinction: meeting one criterion does not imply global recovery.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61), Table 3-2 and section on patterns of patient response to initial fluid resuscitation; specific page not verified; verified 2026-12-18.
- S2: Eisenhauer EA et al., 2009, New response evaluation criteria in solid tumours: revised RECIST guideline (version 1.1), European Journal of Cancer 45(2):228 to 247.
- S3: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23:98.
- S4: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8).
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P017.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the definition ("some but not all criteria") excludes the common graded usage where partial response is an intermediate level of one criterion (RECIST, many drug-response scales). Profiles using graded scales must map their category onto this class explicitly. P017 does not list partial response as a trigger. The lactate threshold is borrowed from Sepsis-3 as a flag only.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
