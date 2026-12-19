---
id: BCSO:0202
label: Adjudication
module: M12
parent: Process
constraints: A12, A26, A33, A35
predicates: none
links:
  - BCSOR:063 BCSO:0200 | evaluated under: adjudication applies coverage rules to the claim
  - BCSOR:093 BCSO:0273 | uses decision rule: edits and pricing logic determine line outcomes
  - BCSOR:018 BCSO:0201 | constrained by: authorization status limits what can be paid
  - BCSOR:054 BCSO:0172 | performed by: the payer or its claims administrator performs adjudication
  - BCSOR:044 BCSO:0203 | precedes: adjudication precedes and determines the payment outcome
  - BCSOR:055 BCSO:0175 | reviewed by: manual review and appeals re-examine automated decisions
  - BCSOR:060 BCSO:0182 | recorded in: each edit applied and its result go to the audit trail
---
# BCSO:0202 Adjudication

## 1. Identity
ID BCSO:0202, label Adjudication, module M12 Healthcare Lifecycle, RC-3.0 parent Process.
RC-3.0 definition: "Evaluation of a claim against coverage, coding, contractual, and other rules to determine payment responsibility."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A decision process with a claim as input and a payment outcome as output. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a claim, a rule set (coverage, coding edits, contract pricing, coordination of benefits), a performer, and a determination of payment responsibility. The payer's processing of the trauma admission claim through eligibility, edits, DRG pricing and patient cost-sharing is one.
- Claim BCSO:0199: the input artifact.
- Payment outcome BCSO:0203: the output disposition.
- Authorization BCSO:0201: an earlier decision; adjudication checks it but is not it.
- Human review BCSO:0175: manual review is one stage that adjudication can route to.

## 4. Necessary conditions
- A submitted claim.
- A declared rule set with versions.
- A determination of payment responsibility (payer, patient, other payer, or none) for each line, or a pend.

## 5. Required attributes
- `claim_ref`, `payer`, `rule_set_versions` (coverage, edits, fee schedule, contract), `line_results[]` (allowed, paid, patient responsibility, adjustment group and reason codes), `stage_trace[]`, `manual_review_flags`, `started_at`, `completed_at`.

## 6. Connections
- is_a Process (release parent, upper level).
- evaluated under (BCSOR:063) BCSO:0200 Coverage rule.
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule: code edits (for example procedure-to-procedure edits), pricing formulas.
- constrained by (BCSOR:018) BCSO:0201 Authorization: lines requiring authorization are denied or pended without it.
- performed by (BCSOR:054) BCSO:0172 Agent: the payer or third-party administrator, automated and manual.
- precedes (BCSOR:044) BCSO:0203 Payment outcome.
- reviewed by (BCSOR:055) BCSO:0175 Human review: manual review, reconsideration and appeal.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.
- Incoming: Claim BCSO:0199 participates in it.

## 7. Domain profile bindings
Results are reported in the ASC X12 835 Health Care Claim Payment/Advice (005010X221A1) with Claim Adjustment Reason Codes and Remittance Advice Remark Codes; HL7 FHIR R4 ClaimResponse and ExplanationOfBenefit carry them in FHIR exchange [S1, high] [S2, high]. Medicare uses National Correct Coding Initiative edits [S3, high].

## 8. Physiological exemplar
Not warranted: adjudication is an administrative decision process, and its honest example is the claim-processing sequence in fields 3 and 6.

## 9. Failure and pathophysiology
Adjudication fails by applying the wrong rule version, by automated denials without adequate review, by collapsing missing documentation into denial rather than a request for information (A12), and by opaque logic that cannot be reconstructed on appeal (A26). Automated tools that change decisions without required review breach A33. [authoring judgment] [S4, moderate]

## 10. Observables and measurement
Denial rate by reason code, pend rate, auto-adjudication rate, turnaround days, and appeal overturn rate [S4, moderate]. Medicare contractors must pay at least 95 percent of clean claims within 30 calendar days of receipt, with interest due on late clean claims [S5, high].

## 11. Temporal behaviour
Automated adjudication runs in seconds to minutes; pended claims take days to weeks. Rules in force on the date of service govern coverage; contract terms on the date of service govern pricing. [authoring judgment]

## 12. Clinical reasoning use
Question: under which rules, and by which steps, was payment responsibility determined? Ignoring the class's stage trace makes denials unexplainable and appeals guesswork. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: adjudication is a financial evaluation of billed services and involves no clinical or pharmacological intervention.

## 14. Non-biological realization
Automated tax return processing: validation edits, rule application, computation of liability or refund, and routing to manual audit. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Adj: (claim, R_v) → {line_result_j}; each line passes an ordered pipeline f_k (eligibility, edits, coverage, authorization, pricing, cost-sharing), with line_result = f_n ∘ … ∘ f_1(line); any f_k may return PEND on UNKNOWN input instead of DENY.

## 16. Parameters and ranges
- Medicare clean claim payment window (95 percent of clean claims) | T_clean | 30 | calendar days from receipt | [S5, high]

## 17. Computational realization
A deterministic rule pipeline whose rule versions are resolved by RT03 (ontology and profile resolver); each stage writes its input, rule and output to RT06 (event-sourced state store) so that RT12 can replay the decision; RT05 (semantic validator) maps UNKNOWN inputs to pend or request-for-information, not denial; RT09 (assurance kernel) requires human review before automated adverse determinations where policy demands it. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Adjudication; its replay would use P013 and P014 over its trace, but those take the trace and decision context, not this process, as arguments.

## 19. Executable check
`adjudication_valid(run)` refuses a run with no pinned rule versions, refuses a denial whose stage trace does not name the rule and reason code, and refuses to deny a line for missing information without first pending it or requesting the information where the profile requires that.

## 20. Falsifier
If replaying adjudication runs from their recorded stage traces and pinned rule versions failed to reproduce the original line results, the reconstructability claimed for this record's design would be false.

## 21. Competency questions
- Which rule and reason code produced the denial of this line?
- Would the same claim be paid under the rule version in force on the date of service?

## 22. Axiom bindings
- A12 Uncertainty explicitness: missing information is pended or queried, not silently denied.
- A26 Audit reconstructability: each stage, rule, actor and time is reconstructable.
- A33 No hidden semantic mutation: automated stages may not silently change determinations that require review.
- A35 Version provenance: rule, edit and fee-schedule versions are identifiable later.

## 23. Source register
- S1: ASC X12, 835 Health Care Claim Payment/Advice implementation guide 005010X221A1; X12 Claim Adjustment Reason Code and Remittance Advice Remark Code external code lists, maintained by X12 and updated periodically (lists as published on x12.org, accessed 2026-12-18); verified 2026-12-18.
- S2: HL7 International, FHIR Release 4 (4.0.1), 2019, ClaimResponse and ExplanationOfBenefit resource definitions.
- S3: Centers for Medicare and Medicaid Services, National Correct Coding Initiative Policy Manual for Medicare Services, 2026 revision (effective 1 January 2026); verified 2026-12-18.
- S4: US Department of Health and Human Services Office of Inspector General, 2022, Some Medicare Advantage organization denials of prior authorization requests raise concerns about beneficiary access to medically necessary care, OEI-09-18-00260.
- S5: Social Security Act sections 1816(c)(2) and 1842(c)(2) (42 U.S.C. 1395h(c)(2) and 1395u(c)(2)): contractors must pay at least 95 percent of clean claims within 30 calendar days of receipt (claims received from 1 October 1993 on), with interest on late clean claims under 1816(c)(2)(C); verified 2026-12-18.

## 24. Known gaps and limitations
The release definition lists coverage, coding and contractual rules but no notion of pend or request for information, although these are standard outcomes; the record treats them as required alternatives to denial. No release relation expresses "produces" for a process and its output; precedes is used. The OIG report concerns prior authorization and payment denials in Medicare Advantage and may not generalize.
S5 corrected 2026-12-18: the statute requires payment of at least 95 percent of clean claims within 30 calendar days, with interest on late clean claims, not all clean claims.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
