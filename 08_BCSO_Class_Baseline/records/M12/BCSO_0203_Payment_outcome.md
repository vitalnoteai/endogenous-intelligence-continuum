---
id: BCSO:0203
label: Payment outcome
module: M12
parent: BCSO:0233
constraints: A12, A26, A46
predicates: none
links:
  - BCSOR:031 BCSO:0204 | has provenance: the outcome traces back through adjudication to the claim and evidence
  - BCSOR:090 BCSO:0268 | has loss: a denial or reduction carries a declared financial loss
  - BCSOR:057 BCSO:0173 | escalates to: a disputed outcome escalates to an appeal or reconsideration role
  - BCSOR:060 BCSO:0182 | recorded in: the outcome and adjustments are recorded for audit
---
# BCSO:0203 Payment outcome

## 1. Identity
ID BCSO:0203, label Payment outcome, module M12 Healthcare Lifecycle, RC-3.0 parent Outcome realization (BCSO:0233).
RC-3.0 definition: "Financial disposition resulting from adjudication, such as paid, partially paid, denied, or pended."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A realized outcome of a decision process, represented as a disposition with amounts and reasons. The RC-3.0 parent Outcome realization BCSO:0233 fits: the disposition is a realized state that instantiates the outcome specification adjudication was run against, and it is distinct from Outcome assessment BCSO:0234. [authoring judgment]

## 3. Scope and distinctions
An instance needs an adjudicated claim or line, a disposition (paid, partially paid, denied, pended), amounts, and adjustment reasons. "Line 3 denied, group CO, reason 197 (precertification or authorization absent)" is one.
- Adjudication BCSO:0202: the process; the payment outcome is its result.
- Outcome realization BCSO:0233 (parent): the general class of realized outcomes; this is the financial disposition of a claim, not a patient outcome.
- Outcome assessment BCSO:0234: an evaluation against criteria; a payment outcome says nothing about whether care succeeded (A46).
- Authorization BCSO:0201: a prior permission; a payment outcome can be a denial even with approval.

## 4. Necessary conditions
- A preceding adjudication of a claim.
- A disposition value from a declared set.
- For anything other than full payment, a reason.

## 5. Required attributes
- `claim_ref`, `line_ref`, `disposition`, `billed_amount`, `allowed_amount`, `paid_amount`, `patient_responsibility`, `adjustments[]` (group code, reason code, amount), `remark_codes[]`, `payment_date`, `remittance_ref`, `appeal_deadline`.

## 6. Connections
- is_a Outcome realization (release parent, BCSO:0233): the financial disposition is a realized outcome of adjudication.
- has provenance (BCSOR:031) BCSO:0204 Clinical-to-administrative trace.
- has loss (BCSOR:090) BCSO:0268 Loss: unrecovered cost to the provider or cost shifted to the patient.
- escalates to (BCSOR:057) BCSO:0173 Role: the appeal or reconsideration reviewer.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.
- Incoming: Adjudication BCSO:0202 precedes it.

## 7. Domain profile bindings
ASC X12 835 claim status and adjustment segments, with group codes (CO contractual obligation, PR patient responsibility, OA other adjustment, PI payer-initiated) and Claim Adjustment Reason Codes such as 16 (lacks information), 29 (filing time limit expired), 50 (not deemed medically necessary) and 197 (precertification or authorization absent) [S1, high]. HL7 FHIR R4 ClaimResponse.outcome and adjudication elements [S2, high].

## 8. Physiological exemplar
Not warranted: a payment outcome is a financial disposition, and it says nothing about the patient's physiological state or recovery.

## 9. Failure and pathophysiology
Reasoning fails when a payment outcome is read as a clinical outcome (a paid claim does not mean good care, A46), when a pend is treated as a denial or as payment (A12), and when denial reasons are not traced back to the documentation gap that caused them. [authoring judgment]

## 10. Observables and measurement
Paid, allowed and patient-responsibility amounts (currency), adjustment reason codes, days from submission to payment and denial rate [S1, high] [S3, moderate]; appeal overturn rate is also tracked. [authoring judgment]

## 11. Temporal behaviour
Produced days to weeks after submission; pends resolve later; appeals can reverse a denial months afterwards, producing a new outcome version. Appeal deadlines run from the notice date. [authoring judgment]

## 12. Clinical reasoning use
Question: how was this service financially disposed of, and why? Ignoring the class's reason codes leaves recurrent documentation gaps unfixed. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a payment outcome is a financial result and involves no clinical or pharmacological intervention.

## 14. Non-biological realization
The settlement outcome of a property insurance claim: paid, partially paid, denied, or pending inspection, with stated reasons. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
PO = ⟨line, δ ∈ {paid, partial, denied, pended}, billed B, allowed A, paid P, patient R, adjustments {(g, r, x)}⟩ with balance B = P + Σx over all adjustments, patient responsibility R = Σx over group PR, and A = P + R; δ = denied iff P = 0 with a denial reason; pended carries no final amounts.

## 16. Parameters and ranges
Not warranted: payment amounts depend on contracts and fee schedules, with no general range that would hold across payers.

## 17. Computational realization
An outcome record in RT06 (event-sourced state store) produced by adjudication and versioned on appeal; RT05 (semantic validator) checks the balancing identity and that every non-paid disposition carries a reason; RT11 (monitor) tracks pends and appeal deadlines; the outcome is kept apart from clinical outcome assessments. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Payment outcome, and payment outcomes must not be used as inputs to clinical predicates such as P009.

## 19. Executable check
`payment_outcome_valid(po)` refuses an outcome whose amounts do not balance, refuses a denial or partial payment with no adjustment reason, refuses to treat a pended line as final, and refuses any use of the outcome as evidence of clinical recovery.

## 20. Falsifier
If tracing denial reason codes back to their documentation gaps did not reduce repeat denials for the same reason, the provenance link required here would add nothing operational.

## 21. Competency questions
- Why was this line denied, and which documentation gap does the reason code point to?
- Is this line pended or finally adjudicated?

## 22. Axiom bindings
- A12 Uncertainty explicitness: a pended outcome is not collapsed into paid or denied.
- A26 Audit reconstructability: dispositions, adjustments and appeal changes are reconstructable.
- A46 Outcome realization distinction: a financial outcome is not a clinical outcome assessment and implies no recovery.

## 23. Source register
- S1: ASC X12, 835 Health Care Claim Payment/Advice implementation guide 005010X221A1; X12 Claim Adjustment Reason Code list (16, 29, 50 and 197 confirmed) and Claim Adjustment Group Codes (CO, OA, PI, PR confirmed), as published on x12.org (accessed 2026-12-18); verified 2026-12-18.
- S2: HL7 International, FHIR Release 4 (4.0.1), 2019, ClaimResponse resource definition.
- S3: Healthcare Financial Management Association, 2023, MAP Keys: Indicators of Revenue Cycle Excellence, 2023 edition (including Clean Claim Rate CL-1, Days in Final Billed Not Submitted to Payer PB-2, Remittance Denial Rate AR-5 and Net Days in Accounts Receivable FM-1; page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C026 made Outcome realization BCSO:0233 the parent, so is_a resolves inside the registry and the maps to link that stood in for it has been dropped; BCSO:0233 is still defined for outcomes in general, so the fit to a financial disposition rests on reading the adjudication's outcome specification as the one instantiated. The release definition includes "pended", which is not a final disposition; the record treats pended as provisional. No release relation expresses "results from" a process; the inverse is given in Adjudication as precedes.
S3 corrected 2026-12-18: HFMA MAP Keys removed as support for the reasoning-failure and appeal-overturn statements, which it does not contain; those remain authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
