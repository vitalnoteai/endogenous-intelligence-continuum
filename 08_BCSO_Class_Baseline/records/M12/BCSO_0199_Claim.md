---
id: BCSO:0199
label: Claim
module: M12
parent: Information content entity
constraints: A13, A26, A35
predicates: none
links:
  - BCSOR:063 BCSO:0200 | evaluated under: the claim is judged against coverage rules
  - BCSOR:003 BCSO:0202 | participates in: the claim is the input to adjudication
  - BCSOR:031 BCSO:0204 | has provenance: claim lines trace back through codes to clinical evidence
  - BCSOR:054 BCSO:0172 | performed by: a billing provider or its agent submits the claim
  - BCSOR:060 BCSO:0182 | recorded in: submission, correction and status events go to the audit trail
---
# BCSO:0199 Claim

## 1. Identity
ID BCSO:0199, label Claim, module M12 Healthcare Lifecycle, RC-3.0 parent Information content entity.
RC-3.0 definition: "Request for payment or adjudication containing coded and supporting information about covered healthcare services."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A request artifact addressed to a payer, composed of a header and service lines. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a submitter, a payer, a patient and member, and service lines with codes, dates and charges. The hospital's institutional claim for the trauma admission and the surgeon's professional claim for the splenectomy are two claims for one episode.
- Coding assertion BCSO:0198: the codes; the claim carries them with charges and units.
- Adjudication BCSO:0202: the payer's evaluation process; the claim is its input.
- Payment outcome BCSO:0203: the result; a claim may end paid, partially paid, denied or pended.
- Medical necessity assertion BCSO:0197: supporting proposition; the claim implies necessity but does not prove it.

## 4. Necessary conditions
- A submitter (billing provider) and a payer.
- A patient with coverage identifiers.
- At least one service line with a code, date of service and charge or quantity.

## 5. Required attributes
- `claim_id`, `type` (institutional, professional, pharmacy), `billing_provider`, `payer`, `patient_ref`, `coverage_ref`, `diagnoses[]` with sequence, `lines[]` (code, modifiers, date, units, charge, diagnosis pointers), `authorization_ref`, `submitted_at`, `frequency` (original, replacement, void), `supporting_docs[]`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- evaluated under (BCSOR:063) BCSO:0200 Coverage rule: benefit, policy and documentation rules.
- participates in (BCSOR:003) BCSO:0202 Adjudication.
- has provenance (BCSOR:031) BCSO:0204 Clinical-to-administrative trace.
- performed by (BCSOR:054) BCSO:0172 Agent: the hospital billing office or clearinghouse.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.
- Incoming: Clinical documentation BCSO:0196, Coding assertion BCSO:0198, Medical necessity assertion BCSO:0197 and Authorization BCSO:0201 support it.

## 7. Domain profile bindings
US HIPAA standard transactions: ASC X12 837 Institutional (005010X223) and Professional (005010X222); paper equivalents UB-04 and CMS-1500; HL7 FHIR R4 Claim for non-HIPAA exchange [S1, high] [S2, high].

## 8. Physiological exemplar
Not warranted: a claim is a payment request, and its exemplar is the administrative bundle for the haemorrhage admission described in field 3 rather than a physiological instance.

## 9. Failure and pathophysiology
Claims fail by missing or invalid data (rejected before adjudication), by codes unsupported by documentation, by missing authorization, by late filing, and by duplicate submission. Medicare claims must be filed within 12 months of the date of service [S3, high]. [authoring judgment]

## 10. Observables and measurement
Clean claim rate, days from final bill to submission, net days in accounts receivable and remittance denial rate [S4, moderate]; rejection and denial reasons are tracked alongside them. [authoring judgment]

## 11. Temporal behaviour
Submitted days to weeks after service; Medicare timely filing limit 12 months from date of service [S3, high]. Replacement and void claims create a version chain that must remain reconstructable (A35). [authoring judgment]

## 12. Clinical reasoning use
Question: what services is the provider asking to be paid for, and on what coded and documented basis? Ignoring the class's link to evidence lets billing drift from the clinical record. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a claim records billed services for payment and is not a target of clinical intervention.

## 14. Non-biological realization
An insurance claim for property damage with itemized losses, supporting photographs and adjuster review. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Claim = ⟨header H, lines L = {l_j}⟩ with l_j = ⟨code, mods, date, units, charge, dx_ptrs⟩; total charge = Σ_j charge_j; versioned by frequency code with void(c) and replace(c, c').

## 16. Parameters and ranges
- Medicare timely filing limit | T_file | 12 | months from date of service | [S3, high]

## 17. Computational realization
A claim object in RT06 (event-sourced state store), assembled from coding assertions with provenance links; RT05 (semantic validator) applies front-end edits (required fields, code validity, diagnosis pointers) and refuses lines with no trace to documentation; version chains for replacement and void are kept for RT12 replay. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Claim; claims are inputs to adjudication, which the release predicate set does not model.

## 19. Executable check
`claim_valid(c)` refuses a claim with a line whose code has no trace to documentation, refuses a line with no diagnosis pointer, refuses submission after the timely filing limit unless an exception is declared, and refuses an in-place edit of a submitted claim (a replacement claim is required).

## 20. Falsifier
If claims assembled with line-level provenance to documentation showed no lower post-payment audit findings than claims assembled without it, the provenance requirement here would be unsupported.

## 21. Competency questions
- Which documentation supports each line of this claim?
- Is this claim an original, a replacement or a void, and of which prior claim?

## 22. Axiom bindings
- A13 Provenance requirement: each claim line traces to coding and documentation.
- A26 Audit reconstructability: submissions, corrections and status changes are reconstructable.
- A35 Version provenance: replacement and void claims keep the prior versions identifiable.

## 23. Source register
- S1: 45 CFR 162.1102, standards for health care claims or equivalent encounter information transaction; ASC X12 837 implementation guides 005010X222A1 and 005010X223A2.
- S2: HL7 International, FHIR Release 4 (4.0.1), 2019, Claim resource definition.
- S3: 42 CFR 424.44, Time limits for filing claims.
- S4: Healthcare Financial Management Association, 2023, MAP Keys: Indicators of Revenue Cycle Excellence, 2023 edition (including Clean Claim Rate CL-1, Days in Final Billed Not Submitted to Payer PB-2, Remittance Denial Rate AR-5 and Net Days in Accounts Receivable FM-1; page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
The release definition says "covered healthcare services", but claims are also submitted for services the provider expects to be denied (for example to obtain a denial for secondary payers); this record treats coverage as asserted, not established. Non-US systems (for example DRG-based case submissions) use different structures.
S4 corrected 2026-12-18: field 10 metrics aligned with the HFMA MAP Keys 2023 edition; reason tracking marked as authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
