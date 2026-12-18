---
id: BCSO:0388
label: Diagnostic error
module: M08
parent: BCSO:0234
constraints: A26, A46, A12, A39
predicates: none
links:
  - BCSOR:104 BCSO:0187 | assesses: the diagnostic process (assessment, reasoning and communication) for a case
  - BCSOR:103 BCSO:0513 | is about: the errors in the process, where any exist; no-fault errors have none
  - BCSOR:101 BCSO:0514 | derived from: an incident analysis or structured case review
  - BCSOR:101 BCSO:0391 | derived from: an independent reassessment that reached a discrepant conclusion
  - BCSOR:025 BCSO:0270 | contributes to: patient harm, when the missed, wrong or delayed diagnosis changes care
---
# BCSO:0388 Diagnostic error

## 1. Identity
ID BCSO:0388, label Diagnostic error, module M08 Diagnostic Reasoning, release parent BCSO:0234 Outcome assessment (RC-3.0 draft, Tier 2).
Definition: "An outcome assessment that a diagnostic process failed to establish an accurate and timely explanation of a condition or to communicate it, as missed, wrong or delayed diagnosis."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: an evaluative assertion, made after the fact, about a diagnostic process for a case. It is not the error-producing act (BCSO:0513 Error) and not the harm. Parent Outcome assessment fits (A46). [authoring judgment]

## 3. Scope and distinctions
Instances: a missed splenic injury in an intoxicated assault victim discharged from the ED; a wrong diagnosis of gastroenteritis in early sepsis; a delayed diagnosis of colorectal cancer after an abnormal test result was not followed up; a correct diagnosis never communicated to the patient.
- Error BCSO:0513: an action or omission that fails through faulty execution or plan; a diagnostic error can occur with no identifiable error (no-fault: atypical presentation, a test with limited sensitivity).
- Overdiagnosis BCSO:0392: the label was correct by criteria but unhelpful; not a diagnostic error.
- Diagnostic revision BCSO:0132: normal updating; revision after new evidence is not error unless the original diagnosis was unjustified or untimely given what was available.
- Failure attribution (BCSO:0436, Tier 1): assigns an unmet treatment response to causes; diagnostic error is about the explanation, not the response.
- Incident BCSO:0297: a realized safety event; a diagnostic error may be found without an incident and an incident may have no diagnostic error.

## 4. Necessary conditions
- A diagnostic process for a case.
- A later reference (final diagnosis, autopsy, expert review) against which accuracy and timeliness are judged.
- A judgement that the explanation was missed, wrong, delayed or not communicated, given what was knowable at the time. Without the reference there is nothing to assess against.

## 5. Required attributes
- `case_ref`, `process_window` (A02), `error_type` (missed, wrong, delayed, not communicated), `reference_basis`, `opportunity_identified` (what could have been done), `contributing_factors` (cognitive, system, patient), `harm_level`, `assessor`, `assessor_blinded_to_outcome`, `method` (for example Safer Dx), `assessed_at`.

## 6. Connections
- is_a BCSO:0234 Outcome assessment (release parent).
- assesses (BCSOR:104) BCSO:0187 Assessment: the diagnostic process.
- is about (BCSOR:103) BCSO:0513 Error.
- derived from (BCSOR:101) BCSO:0514 Incident analysis.
- derived from (BCSOR:101) BCSO:0391 Independent reassessment.
- contributes to (BCSOR:025) BCSO:0270 Harm.
- Incoming: Cognitive bias BCSO:0385 contributes to it.

## 7. Domain profile bindings
Not warranted: diagnostic errors are classified in safety-reporting taxonomies (for example Safer Dx categories), not by clinical terminology codes; no clean SNOMED CT or LOINC match exists.

## 8. Physiological exemplar
A 30-year-old assault victim, intoxicated, heart rate 124 beats/min and systolic pressure 112 mmHg, is observed for "intoxication" and becomes hypotensive two hours later with a splenic laceration. Review finds a delayed diagnosis: tachycardia with a mechanism for abdominal injury was a missed opportunity, and the contributing factors were cognitive (anchoring on intoxication) and system (no repeat vital-sign trigger) [authoring judgment]. The NASEM report defines diagnostic error as the failure to establish an accurate and timely explanation of the patient's health problem or to communicate it to the patient [S1, high].

## 9. Failure and pathophysiology
Contributors are usually multiple: in internal-medicine errors, system factors in 65 percent and cognitive factors in 74 percent, often together [S2, moderate]. Roughly 5 percent of US adults in outpatient care were estimated to experience a diagnostic error each year [S3, moderate]. A 2024 national estimate put serious harms from diagnostic error in the US at about 795,000 per year, with wide uncertainty and disputed methods [S4, low]. Assessment itself fails through hindsight bias and outcome knowledge. [authoring judgment]

## 10. Observables and measurement
Measured by structured record review (the Safer Dx instrument), trigger tools (for example an unplanned return visit or admission within a set window after a primary-care or ED visit), autopsy discrepancy, malpractice claims and patient reports [S5, moderate]. Each method samples different errors; rates are not comparable across methods. [authoring judgment]

## 11. Temporal behaviour
Assessed retrospectively, days to years after the process. "Timely" depends on the condition: minutes for haemorrhage, months for some cancers. Trigger windows (for example return within 10 or 14 days) define what can be detected. [authoring judgment]

## 12. Clinical reasoning use
Question: did this diagnostic process fail, how, and what would have prevented it? It feeds learning (feedback to clinicians, system change), not blame. The error from ignoring the class is to learn only from adverse treatment events and leave the diagnostic process unmeasured, which NASEM described as a blind spot [S1, high].

## 13. Intervention and pharmacological evidence
Interventions to reduce diagnostic error include closed-loop test-result follow-up, decision support, second opinions and feedback; evidence of effect on error rates is limited and mostly observational [Evidence: observational] [S6, moderate]. Medication can contribute: beta-blockade masking tachycardia is a known path to delayed recognition of bleeding [Evidence: mechanistic] [authoring judgment].

## 14. Non-biological realization
A post-incident finding that a root cause was misattributed, a fault was missed or detection was late, recorded in a blameless postmortem. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
DxError(case, process) ⇔ ∃ reference diagnosis D* and decision time t such that D_t ≠ D* (wrong or missed) or t − t_avail > Δ_c (delayed, with t_avail the time the information sufficient for D* was available and Δ_c the condition-specific timeliness bound) or D_t not communicated. Error rate = errors / cases reviewed, conditional on the detection method. [authoring judgment]

## 16. Parameters and ranges
- annual outpatient diagnostic error rate, US adults | r_DxErr_op | about 0.05 | proportion of adults per year | [S3, moderate]
- cognitive contributor share in internal-medicine errors | p_cog | about 0.74 | proportion of reviewed errors | [S2, moderate]
- system contributor share in internal-medicine errors | p_sys | about 0.65 | proportion of reviewed errors | [S2, moderate]

## 17. Computational realization
A `DiagnosticErrorAssessment` record in RT06 (event-sourced state store), linked to the reasoning trace and evidence available at each decision time. RT12 (provenance and replay) reconstructs what was known when; RT11 (monitor) runs trigger rules (unplanned return, discordant result) to surface candidate cases for review; RT05 (semantic validator) refuses an assessment with no reference basis. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0388 in its source basis; diagnostic error is an after-the-fact assessment, not an input to the live predicates.

## 19. Executable check
`validate_dx_error(a)` requires type, reference basis, the process window and the evidence available at the decision time. It refuses an assessment of "delayed" without the time sufficient information became available, refuses one whose reference is the same agent's later opinion alone, and flags assessments made without outcome blinding.

## 20. Falsifier
If structured reviews of cases with and without later serious outcomes found missed opportunities at the same rate, the assessments would be reflecting reviewer hindsight rather than process failure, and the class as operationalized would not track diagnostic error.

## 21. Competency questions
- Was this a missed, wrong, delayed or uncommunicated diagnosis, against which reference?
- What was knowable at the decision time, and what opportunity was missed?
- Which cognitive and system factors contributed?

## 22. Axiom bindings
- A12 Uncertainty explicitness: a review that cannot decide records "indeterminate".
- A26 Audit reconstructability: the assessment needs what was known when.
- A39 Model-error allowance: the diagnostic process is assumed fallible and measured.
- A46 Outcome realization distinction: the assessment is distinct from the harm and the process.

## 23. Source register
- S1: National Academies of Sciences, Engineering, and Medicine, 2015, Improving Diagnosis in Health Care, National Academies Press, Washington DC, doi:10.17226/21794.
- S2: Graber ML, Franklin N and Gordon R, 2005, Diagnostic error in internal medicine, Archives of Internal Medicine 165(13):1493 to 1499.
- S3: Singh H, Meyer AND and Thomas EJ, 2014, The frequency of diagnostic errors in outpatient care: estimations from three large observational studies involving US adult populations, BMJ Quality and Safety 23(9):727 to 731.
- S4: Newman-Toker DE et al., 2024, Burden of serious harms from diagnostic error in the USA, BMJ Quality and Safety 33(2):109 to 120; estimate to confirm.
- S5: Singh H and Sittig DF, 2015, Advancing the science of measurement of diagnostic errors in healthcare: the Safer Dx framework, BMJ Quality and Safety 24(2):103 to 110.
- S6: Graber ML et al., 2012, Cognitive interventions to reduce diagnostic error: a narrative review, BMJ Quality and Safety 21(7):535 to 557.

## 24. Known gaps and limitations
Release finding: the definition includes failure to communicate, which is a communication failure rather than an inferential one; the record keeps it because NASEM does. Assesses BCSOR:104 to Assessment BCSO:0187 is approximate: the diagnostic process spans several assessments and the reasoning between them, and no "Diagnostic process" class exists. The no-fault case makes "is about Error BCSO:0513" conditional. Relation wished: "detected by", to state that independent reassessment and trigger tools detect diagnostic errors without forcing derived from.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
