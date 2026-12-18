---
id: BCSO:0188
label: Clinical condition
module: M12
parent: BCSO:0016
constraints: A01, A02, A09, A27
predicates: none
links:
  - BCSOR:028 BCSO:0189 | manifests as: the condition shows itself in examiner- or instrument-identified signs
  - BCSOR:028 BCSO:0190 | manifests as: the condition shows itself in patient-experienced symptoms
  - BCSOR:037 BCSO:0126 | has severity: the condition is graded on a declared severity scale
  - BCSOR:038 BCSO:0128 | has prognosis: the condition carries a future-outcome prediction
  - BCSOR:064 BCSO:0080 | maps to: a pathological clinical condition is represented as a pathological state
---
# BCSO:0188 Clinical condition

## 1. Identity
ID BCSO:0188, label Clinical condition, module M12 Healthcare Lifecycle, RC-3.0 parent System state (BCSO:0016).
RC-3.0 definition: "A clinically meaningful patient state or condition represented within a declared healthcare context for assessment, diagnosis, treatment, monitoring, or prognosis."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A patient state, as represented within a healthcare context. The RC-3.0 parent System state BCSO:0016, a time-indexed configuration of relevant variables for a declared analysis, covers both the disease states and the non-disease states such as pregnancy or post-operative status that this class includes. [authoring judgment]

## 3. Scope and distinctions
An instance needs a patient, a state that matters clinically, and a declared healthcare context in which it is represented. "Haemorrhagic shock, ATLS class III, from splenic injury" in an ED context is one; "pregnancy, 32 weeks" is also one though not pathological.
- Pathological state BCSO:0080: the system-level state; a clinical condition is its representation in a healthcare context, and can also be a non-pathological health state.
- Diagnosis BCSO:0124: the information artifact asserting a condition; the condition can exist undiagnosed.
- Dysfunction BCSO:0078: a functional deviation; a condition may bundle several dysfunctions.
- Sign BCSO:0189 and Symptom BCSO:0190: manifestations, not the condition.

## 4. Necessary conditions
- A patient bearer.
- A state with clinical relevance for at least one of assessment, diagnosis, treatment, monitoring or prognosis.
- A declared healthcare context (A01); outside a context the same state has no clinical role assigned.

## 5. Required attributes
- `patient_ref`, `code` (with terminology and version), `clinical_status`, `verification_status` (confirmed, provisional, differential, refuted), `severity`, `onset`, `abatement`, `context` (A01), `time` (A02), `evidence_refs[]`.

## 6. Connections
- is_a System state (release parent, BCSO:0016): a clinical condition is a patient state held for a declared healthcare analysis.
- manifests as (BCSOR:028) BCSO:0189 Sign: tachycardia, hypotension, narrowed pulse pressure, delayed capillary refill.
- manifests as (BCSOR:028) BCSO:0190 Symptom: thirst, light-headedness, anxiety.
- has severity (BCSOR:037) BCSO:0126 Severity: ATLS haemorrhage class I to IV.
- has prognosis (BCSOR:038) BCSO:0128 Prognosis: mortality risk rising with class and time to haemorrhage control.
- maps to (BCSOR:064) BCSO:0080 Pathological state: when pathological, the condition is the healthcare-context representation of that state.
- Incoming: Care episode BCSO:0185 targets it; Assessment BCSO:0187 diagnoses it.

## 7. Domain profile bindings
SNOMED CT clinical finding and disorder concepts, and ICD-10-CM for classification, for example R57.1 Hypovolemic shock and T79.4XXA Traumatic shock, initial encounter; HL7 FHIR R4 Condition carries clinicalStatus and verificationStatus [S1, high] [S2, moderate]. Per A27, BCSO references these rather than duplicating them.

## 8. Physiological exemplar
Haemorrhagic shock: loss of circulating volume reduces venous return and cardiac output, baroreflex and sympathetic activation raise heart rate and systemic vascular resistance, and tissue oxygen delivery falls below demand, giving rising lactate [S3, high]. ATLS grades it by estimated loss: class I under 15 percent, II 15 to 30, III 31 to 40, IV over 40 percent [S4, high].

## 9. Failure and pathophysiology
The condition itself fails the patient through progression to decompensation and irreversible shock [S3, high]. Reasoning fails when one manifestation is equated with the condition (A09: hypotension has many causes; haemorrhage has many manifestations), or when a provisional condition is treated as confirmed. [authoring judgment]

## 10. Observables and measurement
The condition is not directly observed; it is inferred from signs, symptoms, biomarkers and imaging with a verification status. For haemorrhagic shock: heart rate, blood pressure, shock index, lactate (mmol/L), base deficit (mmol/L), haemoglobin trend, FAST or CT [S4, high] [S5, moderate].

## 11. Temporal behaviour
Onset, course and abatement vary by condition: minutes for haemorrhagic shock, years for heart failure. Clinical status (active, recurrence, remission, resolved) changes over time and must be time-indexed [S1, high].

## 12. Clinical reasoning use
Question: what state is the patient in, how sure are we, and how bad is it? Ignoring the class leads to treating manifestations (a vasopressor for the blood pressure) rather than the condition (haemorrhage needing control). [authoring judgment]

## 13. Intervention and pharmacological evidence
For haemorrhagic shock, early haemorrhage control, balanced blood-product resuscitation and tranexamic acid within 3 hours of injury are guideline-supported [Evidence: guideline] [S5, high]. Tranexamic acid within 3 hours reduced death due to bleeding in the CRASH-2 trial [Evidence: RCT] [S6, high].

## 14. Non-biological realization
A declared fault condition in an industrial asset ("bearing degradation, stage 2") represented in a maintenance context for diagnosis and scheduling. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Cond = ⟨patient, c, ctx, status, v, sev, [t_on, t_off)⟩ with c a code in a terminology, v ∈ {confirmed, provisional, differential, refuted}; inference from evidence E is P(c | E, ctx), kept separate from the record of c.

## 16. Parameters and ranges
- class I blood loss | L_I | under 15 | percent of blood volume | [S4, high]
- class II blood loss | L_II | 15 to 30 | percent of blood volume | [S4, high]
- class III blood loss | L_III | 31 to 40 | percent of blood volume | [S4, high]
- class IV blood loss | L_IV | over 40 | percent of blood volume | [S4, high]
- tranexamic acid treatment window from injury | t_TXA | within 3 | h | [S6, high]

## 17. Computational realization
A condition assertion in RT06 (event-sourced state store) with code, verification status and time; RT03 (ontology and profile resolver) resolves the terminology version; RT05 (semantic validator) refuses to treat a provisional or differential status as confirmed for downstream actions that require confirmation. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Clinical condition; it is the subject that predicates such as P002 and P004 describe but not a predicate argument in the frozen signatures.

## 19. Executable check
`condition_valid(c)` refuses a condition with no context, no verification status, or a code without terminology and version; it refuses to promote a provisional condition to confirmed without a linked evidence change.

## 20. Falsifier
If representing conditions with explicit verification status and context produced no fewer actions based on unconfirmed conditions than a flat problem list, the distinctions required by this record would be unsupported.

## 21. Competency questions
- What condition is the patient in, with what verification status and severity?
- Which signs and biomarkers support that condition, and which other conditions remain possible?

## 22. Axiom bindings
- A01 Contextualized identity: a condition is represented within a declared healthcare context.
- A02 State-time binding: onset, status and abatement are time-indexed.
- A09 Many-to-many manifestation: a condition has many manifestations, and a manifestation many conditions.
- A27 External reuse: SNOMED CT and ICD-10-CM concepts are referenced, not duplicated.

## 23. Source register
- S1: HL7 International, FHIR Release 4 (4.0.1), 2019, Condition resource definition; SNOMED International, SNOMED CT clinical finding hierarchy.
- S2: Centers for Medicare and Medicaid Services and National Center for Health Statistics, ICD-10-CM FY2027 code release (effective 1 October 2026): R57.1 Hypovolemic shock and T79.4XXA Traumatic shock, initial encounter; verified 2026-12-18.
- S3: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia, ISBN 978-0-323-59712-8; chapter 24, Circulatory Shock and Its Treatment (page not verified); verified 2026-12-18.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; chapter 3, Shock, Table 3.1 classes of haemorrhage (page not verified); verified 2026-12-18.
- S5: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S6: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2), Lancet 376(9734):23 to 32; and 2011, timing analysis, Lancet 377(9771):1096 to 1101.

## 24. Known gaps and limitations
RC-3.0 C027 replaced the disjunctive parent with System state BCSO:0016, which resolves inside the registry and covers pathological and non-pathological states alike, so is_a can now be followed and the maps to link to Pathological state BCSO:0080 states the pathological case rather than standing in for a missing parent. No release relation expresses verification status. ATLS class boundaries are approximate and the 10th edition table should be checked against the edition used.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
