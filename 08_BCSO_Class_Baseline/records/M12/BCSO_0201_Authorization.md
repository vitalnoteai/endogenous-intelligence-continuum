---
id: BCSO:0201
label: Authorization
module: M12
parent: Decision record
constraints: A13, A25, A26, A32
predicates: none
links:
  - BCSOR:063 BCSO:0200 | evaluated under: the request is decided against the coverage rule
  - BCSOR:040 BCSO:0197 | justified by: the decision rests on the medical necessity assertion and its evidence
  - BCSOR:053 BCSO:0174 | authorized by: the decision is issued under the payer's or program's authority
  - BCSOR:055 BCSO:0175 | reviewed by: denials are reviewed by a qualified clinician
  - BCSOR:062 BCSO:0199 | supports claim: an approval reference supports the later claim
  - BCSOR:031 BCSO:0204 | has provenance: the decision traces to its request, evidence and rule
---
# BCSO:0201 Authorization

## 1. Identity
ID BCSO:0201, label Authorization, module M12 Healthcare Lifecycle, RC-3.0 parent Decision record.
RC-3.0 definition: "Decision granting or denying permission for a healthcare service under policy and evidence requirements."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A decision record: an information artifact recording a decision, its basis and its scope. Parent Decision record (BCSO:0184) fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a requested service, a deciding authority, a decision (approve, partially approve, deny, pend for information), a basis in policy and evidence, and a validity window. A payer's approval of an elective angioembolization for a stable pelvic bleed, with reference number and 30-day validity, is one.
- Authority BCSO:0174: the right to decide; the authorization is the decision made under it.
- Order BCSO:0194: the clinical directive; authorization concerns payment permission, not clinical permission.
- Permission gate BCSO:0183: a control relation in a system; an authorization record can be one input to such a gate.
- Payment outcome BCSO:0203: the result after a claim; an approval does not guarantee payment.

## 4. Necessary conditions
- A specified service request.
- A decision by an identified authority.
- A stated basis in policy and evidence, and for denial a reason.

## 5. Required attributes
- `request_ref`, `service_codes[]`, `patient_ref`, `requester`, `decider`, `decision` (approved, partial, denied, pended), `reason_codes[]`, `rule_refs[]` with versions, `evidence_refs[]`, `valid_from`, `valid_to`, `units_approved`, `decided_at`, `urgency` (standard, expedited), `reference_number`.

## 6. Connections
- is_a Decision record (release parent, BCSO:0184).
- evaluated under (BCSOR:063) BCSO:0200 Coverage rule.
- justified by (BCSOR:040) BCSO:0197 Medical necessity assertion.
- authorized by (BCSOR:053) BCSO:0174 Authority: the payer's utilization management function.
- reviewed by (BCSOR:055) BCSO:0175 Human review: physician review before an adverse determination.
- supports claim (BCSOR:062) BCSO:0199 Claim: the reference number goes on the claim.
- has provenance (BCSOR:031) BCSO:0204 Clinical-to-administrative trace.

## 7. Domain profile bindings
US HIPAA standard: ASC X12 278 Health Care Services Review; HL7 Da Vinci Prior Authorization Support (PAS) maps FHIR Claim and ClaimResponse to it [S1, high] [S2, moderate]. The CMS Interoperability and Prior Authorization final rule requires impacted payers to decide expedited requests within 72 hours and standard requests within 7 calendar days, beginning in 2026 [S3, moderate].

## 8. Physiological exemplar
Not warranted: authorization is a payer decision record, and in the haemorrhage case emergency care proceeds without it, as field 9 explains.

## 9. Failure and pathophysiology
Authorization fails when it delays time-critical care, when the decision lacks a reviewable basis, or when an approval is read as a guarantee of payment. Emergency screening and stabilization may not be delayed to seek authorization [S4, high]. An inappropriate denial of a covered service is a known failure mode in prior authorization [S5, moderate].

## 10. Observables and measurement
Turnaround time (hours or days), approval, denial and pend rates, overturn rate on appeal [S3, moderate] [S5, moderate].

## 11. Temporal behaviour
Prospective (before service), concurrent (during an admission, as continued-stay review) or retrospective. Expedited decisions within 72 hours and standard within 7 calendar days for impacted payers under the CMS rule [S3, moderate]. Approvals carry validity windows and expire. [authoring judgment]

## 12. Clinical reasoning use
Question: does the payer permit this service, on what basis, and for how long? Ignoring the class's separation from clinical authority lets payment permission be confused with clinical permission, either delaying care or assuming payment. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an authorization permits payment for an intervention but is not itself a clinical or pharmacological intervention.

## 14. Non-biological realization
A building-permit decision: approve, conditionally approve or deny under code requirements with documented reasons and validity periods. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Auth = ⟨request q, decision δ ∈ {approve, partial, deny, pend}, basis B = (rules, evidence), authority α, [t_from, t_to), units⟩; valid_for(s, t) = δ ∈ {approve, partial} ∧ s ∈ scope(q) ∧ t ∈ [t_from, t_to) ∧ used_units ≤ units.

## 16. Parameters and ranges
- expedited prior authorization decision limit, impacted payers | T_exp | 72 | h | [S3, moderate]
- standard prior authorization decision limit, impacted payers | T_std | 7 | calendar days | [S3, moderate]

## 17. Computational realization
A decision record in RT06 (event-sourced state store) with basis, rule versions and validity; RT09 (assurance kernel) checks decider authority and never lets a pending authorization block emergency care; RT05 (semantic validator) checks that the record cites its rule and evidence; RT11 (monitor) tracks expiry and decision deadlines. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Authorization; it can feed the Authority conjunct of P007 for payment-gated non-emergency services, but P007 concerns clinical action admissibility, not payment.

## 19. Executable check
`authorization_valid(a, service, t)` refuses a decision with no cited rule version or decider, refuses a denial with no reason code, refuses use outside the validity window or approved units, and refuses any configuration in which a missing authorization blocks emergency screening or stabilization.

## 20. Falsifier
If authorization records that carry rule versions, evidence links and reasons showed no higher appeal-resolution accuracy or speed than records without them, the requirements here would add nothing operational.

## 21. Competency questions
- On which rule and evidence was this authorization denied, and by whom?
- Is the approval still valid for this date and number of units?

## 22. Axiom bindings
- A13 Provenance requirement: the decision's evidence and rule basis are reconstructable.
- A25 Authority before mutation: only an identified authority may issue the decision.
- A26 Audit reconstructability: the decision, reviewer, reasons and times are reconstructable.
- A32 Safety priority: legal duties for emergency care dominate authorization gating.

## 23. Source register
- S1: 45 CFR 162.1302, standards for referral certification and authorization transaction; ASC X12 278 implementation guide 005010X217.
- S2: HL7 International Da Vinci Project, Prior Authorization Support (PAS) implementation guide STU 2 (version 2.2.1, 2026), FHIR R4; verified 2026-12-18.
- S3: Centers for Medicare and Medicaid Services, 2024, Medicare and Medicaid Programs; Patient Protection and Affordable Care Act; Advancing Interoperability and Improving Prior Authorization Processes (CMS-0057-F), Federal Register 89, 8758 to 8988, 8 February 2024, document 2024-00895; verified 2026-12-18.
- S4: Emergency Medical Treatment and Labor Act, 42 U.S.C. 1395dd, and 42 CFR 489.24(d)(4), delay in examination or treatment.
- S5: US Department of Health and Human Services Office of Inspector General, 2022, Some Medicare Advantage organization denials of prior authorization requests raise concerns about beneficiary access to medically necessary care, OEI-09-18-00260.

## 24. Known gaps and limitations
The release definition does not include "pended" or "partial" decisions, which are common; this record includes them as decision values. The release parent Decision record serves both clinical and payer decisions, and nothing in the registry separates payment permission from clinical permission; a profile must. CMS-0057-F applies to specified payer types and dates that must be confirmed.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
