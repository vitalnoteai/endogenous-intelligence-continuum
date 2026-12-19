---
id: BCSO:0200
label: Coverage rule
module: M12
parent: Policy
constraints: A31, A32, A35
predicates: none
links:
  - BCSOR:053 BCSO:0174 | authorized by: a coverage rule is issued by a payer or program authority
  - BCSOR:040 BCSO:0101 | justified by: coverage determinations rest on a reviewed evidence set
  - BCSOR:041 BCSO:0144 | requires precondition: coverage depends on conditions that must hold before the service
  - BCSOR:066 BCSO:0213 | has boundary condition: a rule applies only within its jurisdiction, plan and effective dates
---
# BCSO:0200 Coverage rule

## 1. Identity
ID BCSO:0200, label Coverage rule, module M12 Healthcare Lifecycle, RC-3.0 parent Policy.
RC-3.0 definition: "Rule defining coverage conditions, exclusions, evidence, authorization, or documentation requirements for a payer or program."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A normative information artifact issued by a payer or program. Parent Policy (BCSO:0179) fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs an issuing payer or program, a service scope, conditions or exclusions, and effective dates. A Medicare national coverage determination, a local coverage determination, and a commercial plan's prior-authorization list are instances.
- Policy BCSO:0179: the general class; a coverage rule is a policy about payment eligibility, not about clinical practice.
- Requirement BCSO:0180: a statement that must hold; a coverage rule is a set of requirements with an issuing authority and scope.
- Medical necessity assertion BCSO:0197: the claim that a rule's conditions are met.
- Clinical guideline: guides practice; a coverage rule may cite a guideline but determines payment, not care. [authoring judgment]

## 4. Necessary conditions
- An issuing payer or program with authority.
- A service scope (codes or service descriptions).
- At least one condition, exclusion, evidence, authorization or documentation requirement; and effective dates.

## 5. Required attributes
- `rule_id`, `issuer`, `program` or `plan`, `jurisdiction`, `service_scope` (codes), `conditions[]`, `exclusions[]`, `documentation_requirements[]`, `authorization_required`, `evidence_basis_refs[]`, `effective_from`, `effective_to`, `version`.

## 6. Connections
- is_a Policy (release parent, BCSO:0179).
- authorized by (BCSOR:053) BCSO:0174 Authority: CMS for national determinations, a Medicare Administrative Contractor for local ones, a health plan for its policies.
- justified by (BCSOR:040) BCSO:0101 Evidence set: the evidence review behind a determination.
- requires precondition (BCSOR:041) BCSO:0144 Precondition: covered diagnosis, prior authorization, documented failure of conservative therapy.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: jurisdiction, plan, and effective dates.
- Incoming: Claim BCSO:0199, Medical necessity assertion BCSO:0197, Authorization BCSO:0201, Referral BCSO:0195 and Adjudication BCSO:0202 are evaluated under it.

## 7. Domain profile bindings
US Medicare: national coverage determinations under Social Security Act section 1869(f)(1)(B) and local coverage determinations by contractors [S1, high]. HL7 Da Vinci Coverage Requirements Discovery and Documentation Templates and Rules guides make rules computable at the point of ordering [S2, moderate].

## 8. Physiological exemplar
Not warranted: a coverage rule is a payment policy, and its honest exemplar is administrative, such as the emergency-care protections described in field 9.

## 9. Failure and pathophysiology
Rules fail when ambiguous (criteria not computable), stale (evidence moved on), or applied outside their scope (wrong plan or date). For emergencies, EMTALA requires screening and stabilization regardless of ability to pay, and a hospital may not delay them to seek prior authorization, so coverage rules must not gate emergency care [S3, high]. Legal constraints dominate payment optimization (A32). [authoring judgment]

## 10. Observables and measurement
Rule version and effective dates, number of computable versus free-text criteria, denial rates attributed to each rule [S2, moderate].

## 11. Temporal behaviour
Rules are versioned and dated; the version in force on the date of service applies. National determinations are reconsidered on request or new evidence. [authoring judgment] [S1, high]

## 12. Clinical reasoning use
Question: under what conditions will this payer pay for this service, and what must be documented? Ignoring the class's scope leads to applying one plan's rule to another or a superseded rule to current claims. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a coverage rule governs payment for interventions and is not itself acted upon by drugs or procedures.

## 14. Non-biological realization
A warranty policy defining which repairs are covered, required evidence (receipts, inspection reports), exclusions and claim deadlines. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Rule R = ⟨scope S, conditions C, exclusions X, docs D, auth a, [t_from, t_to)⟩; covered(s, ctx, t) = s ∈ S ∧ t ∈ [t_from, t_to) ∧ ⋀_{c∈C} c(ctx) ∧ ¬⋁_{x∈X} x(ctx) ∧ (a ⇒ authorized(s)), evaluated in three-valued logic.

## 16. Parameters and ranges
Not warranted: coverage conditions are categorical and plan-specific, with no general numeric range to state.

## 17. Computational realization
A versioned, machine-readable rule set resolved by RT03 (ontology and profile resolver) for a given payer, plan and date; RT05 (semantic validator) evaluates its conditions against claims and assertions; RT09 (assurance kernel) enforces that emergency screening and stabilization are never blocked by a coverage evaluation. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Coverage rule; it is a policy input to adjudication, which the release predicate set does not model.

## 19. Executable check
`rule_applicable(r, claim)` refuses to apply a rule outside its jurisdiction, plan or effective dates, refuses evaluation when a criterion is free text with no computable form (returns UNKNOWN for that criterion), and refuses any rule configuration that would gate emergency screening on authorization.

## 20. Falsifier
If computable, versioned coverage rules evaluated at ordering time did not reduce authorization-related denials compared with rules held as documents, the computational representation proposed here would add nothing.

## 21. Competency questions
- Which coverage rule version applied to this service on the date of service?
- Which of its conditions are met, unmet or unknown for this claim?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the rule declares jurisdiction, plan and effective dates.
- A32 Safety priority: legal emergency-care duties dominate coverage gating.
- A35 Version provenance: the rule version used in adjudication is identifiable later.

## 23. Source register
- S1: Social Security Act section 1869(f)(1)(B), definition of national coverage determination, and section 1869(f)(2)(B), definition of local coverage determination (42 U.S.C. 1395ff); Centers for Medicare and Medicaid Services, Medicare Program Integrity Manual (Pub. 100-08), chapter 13, Local Coverage Determinations, Rev. 863, 2019, sections 13.1.1 (LCD definition and statutory authority) and 13.5.4 (reasonable and necessary provisions in LCDs); verified 2026-12-18.
- S2: HL7 International Da Vinci Project, Coverage Requirements Discovery (CRD) implementation guide STU 2.2 (version 2.2.1, 2026) and Documentation Templates and Rules (DTR) implementation guide STU 2.2 (version 2.2.0, 2026), FHIR R4; verified 2026-12-18.
- S3: Emergency Medical Treatment and Labor Act, 42 U.S.C. 1395dd, and 42 CFR 489.24(d)(4), delay in examination or treatment.

## 24. Known gaps and limitations
The release definition lists evidence and documentation requirements but not effective dates or jurisdiction, which are essential for any evaluation; this record adds them. No release relation expresses "excludes". Non-US systems use benefit catalogues and health technology assessment decisions that fit the class but are not illustrated here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
