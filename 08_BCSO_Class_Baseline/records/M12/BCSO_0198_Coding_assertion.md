---
id: BCSO:0198
label: Coding assertion
module: M12
parent: Information content entity
constraints: A13, A27, A28, A35
predicates: none
links:
  - BCSOR:064 BCSO:0188 | maps to: the assertion maps a documented condition to a standardized code
  - BCSOR:065 BCSO:0206 | has mapping type: each code assignment declares exact, broader or unspecified fit
  - BCSOR:059 BCSO:0179 | governed by: assignment follows official coding guidelines and conventions
  - BCSOR:062 BCSO:0199 | supports claim: coded diagnoses and procedures populate the claim
  - BCSOR:031 BCSO:0204 | has provenance: the code traces back to its source documentation
  - BCSOR:055 BCSO:0175 | reviewed by: coding audit or clinical documentation review checks the assignment
---
# BCSO:0198 Coding assertion

## 1. Identity
ID BCSO:0198, label Coding assertion, module M12 Healthcare Lifecycle, RC-3.0 parent Information content entity.
RC-3.0 definition: "Assignment of a standardized code to represent a documented diagnosis, service, procedure, condition, or other codable concept."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An assertion relating a documented concept to a code in a code system, with a coder, a rule set and a time. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a documented concept, a code from a named code system and version, a coder (human or software), and the governing guideline. Assigning ICD-10-CM R57.1 Hypovolemic shock to the documented "haemorrhagic shock" for the ED encounter is one.
- Clinical condition BCSO:0188: the state; the code represents its documentation, and must not encode more than is documented.
- Diagnosis BCSO:0124: the clinical conclusion; coding is a downstream representation for classification, billing or statistics.
- Translation mapping BCSO:0205: a mapping between constructs or vocabularies; a coding assertion is one instance-level assignment.
- Claim BCSO:0199: carries codes; the coding assertion is the assignment, not the payment request.

## 4. Necessary conditions
- A documented concept in the source record (A13); a code with no documentary source is not a valid coding assertion.
- A code from a named code system and version.
- An identified coder and governing guideline set.

## 5. Required attributes
- `code`, `code_system`, `code_system_version`, `source_doc_refs[]`, `source_text_span`, `concept_type` (diagnosis, procedure, service), `sequence` (principal, secondary), `present_on_admission` where applicable, `coder`, `guideline_ref`, `mapping_type`, `time`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- maps to (BCSOR:064) BCSO:0188 Clinical condition: documented haemorrhagic shock to R57.1; traumatic shock may instead map to T79.4XXA depending on documentation and guideline.
- has mapping type (BCSOR:065) BCSO:0206 Mapping type: exact, broader ("unspecified" codes), or combination.
- governed by (BCSOR:059) BCSO:0179 Policy: ICD-10-CM Official Guidelines for Coding and Reporting.
- supports claim (BCSOR:062) BCSO:0199 Claim.
- has provenance (BCSOR:031) BCSO:0204 Clinical-to-administrative trace.
- reviewed by (BCSOR:055) BCSO:0175 Human review: coding audit.
- Incoming: Clinical documentation BCSO:0196 supports code.

## 7. Domain profile bindings
US HIPAA-adopted code sets: ICD-10-CM for diagnoses, ICD-10-PCS for inpatient procedures, CPT and HCPCS for professional services and supplies [S1, high]. For the case: R57.1 Hypovolemic shock or T79.4XXA Traumatic shock, D62 Acute posthemorrhagic anemia, ICD-10-PCS 30233N1 for transfusion of nonautologous red cells into a peripheral vein, and CPT 36430 for transfusion [S2, moderate]. Codes and their applicability must be confirmed against the current release.

## 8. Physiological exemplar
Not warranted: coding is an administrative representation, and its exemplar is the administrative case given in field 7 rather than a physiological instance.

## 9. Failure and pathophysiology
Coding fails by under-coding (missing documented complications), over-coding or upcoding (codes not supported by documentation), wrong sequencing, and outpatient coding of uncertain diagnoses. ICD-10-CM guidelines differ by setting: in inpatient settings an uncertain diagnosis documented at discharge as "probable" or "suspected" is coded as if it existed, while in outpatient settings it is not, and signs or symptoms are coded instead [S3, high].

## 10. Observables and measurement
Coding accuracy against an independent recoding audit, inter-coder agreement, and claim-level coding edit failure rates [S4, moderate].

## 11. Temporal behaviour
Codes are assigned after documentation, often within days of discharge. Code sets are updated annually (ICD-10-CM on 1 October in the US), so the code-system version on the date of service governs [S1, high] [S3, high].

## 12. Clinical reasoning use
Question: which standardized code represents what was documented, under which rules? Ignoring the class lets a code be treated as clinical truth, when it is a rule-bound representation of documentation that may lose detail. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a coding assertion represents interventions administratively and is not itself a clinical intervention target.

## 14. Non-biological realization
Assigning standard failure codes (for example from a reliability taxonomy) to maintenance reports, governed by a coding manual and audited. Mapping kind: identity/reuse at the code system level; structural for the analogy as a whole; TM0. [authoring judgment]

## 15. Mathematical representation
CA = ⟨d, c, V, rules, coder, t, μ⟩ with d a documented concept, c ∈ V a code from versioned system V, μ ∈ {exact, broader, narrower, combination} the mapping type; valid iff supported(d, doc) ∧ c ∈ V_date_of_service ∧ rules(d, c, setting) = TRUE.

## 16. Parameters and ranges
Not warranted: coding has no physical parameters, and code-set versions are identifiers rather than numerical ranges.

## 17. Computational realization
A coding assertion in RT06 (event-sourced state store) linked to a text span of the source document; RT03 (ontology and profile resolver) resolves code-system version; RT05 (semantic validator) checks setting-specific rules; computer-assisted coding through RT07 adapters proposes codes but cannot finalize them without human review (A33 applies through the coding policy). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Coding assertion; it is a translation-like assignment but P012 and P015 apply to mappings and compilers, not instance codes.

## 19. Executable check
`code_valid(ca)` refuses a code with no linked source documentation, refuses a code not valid in the code-system version for the date of service, and refuses an outpatient diagnosis code for a condition documented only as "probable" or "suspected".

## 20. Falsifier
If requiring a linked source span for every code did not reduce unsupported codes in independent audit, the provenance requirement in this record would be unsupported.

## 21. Competency questions
- Which documentation supports R57.1 for this encounter, and was it inpatient or outpatient?
- Which code-system version applied on the date of service?

## 22. Axiom bindings
- A13 Provenance requirement: each code traces to the documentation and coder that produced it.
- A27 External reuse: BCSO reuses ICD-10-CM, ICD-10-PCS, CPT and HCPCS rather than minting codes.
- A28 Typed mapping: the fit between documented concept and code is declared (exact, broader, combination).
- A35 Version provenance: code-system and guideline versions used are identifiable later.

## 23. Source register
- S1: 45 CFR 162.1002, Medical data code sets adopted under HIPAA Administrative Simplification.
- S2: Centers for Medicare and Medicaid Services and National Center for Health Statistics, ICD-10-CM FY2027 code release (R57.1, T79.4XXA and D62 confirmed); Centers for Medicare and Medicaid Services, ICD-10-PCS FY2026 order file (30233N1 Transfusion of Nonautologous Red Blood Cells into Peripheral Vein, Percutaneous Approach, confirmed); American Medical Association, CPT 2026 Professional Edition, 36430 transfusion, blood or blood components (page not verified); verified 2026-12-18.
- S3: Centers for Medicare and Medicaid Services and National Center for Health Statistics, ICD-10-CM Official Guidelines for Coding and Reporting FY2027 (effective 1 October 2026), section II.H Uncertain Diagnosis (inpatient) and section IV.H Uncertain diagnosis (outpatient); verified 2026-12-18.
- S4: O'Malley KJ et al., 2005, Measuring diagnoses: ICD code accuracy, Health Services Research 40(5 Pt 2):1620 to 1639.

## 24. Known gaps and limitations
The choice between R57.1 and T79.4XXA for traumatic haemorrhagic shock depends on documentation and guideline notes and must be confirmed by a certified coder. No release relation expresses "supported by text span"; has provenance is used. The release relation BCSOR:061 supports code points into this class from evidence, but there is no inverse for the assertion to name its support.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
