---
id: BCSO:0197
label: Medical necessity assertion
module: M12
parent: Information content entity
constraints: A10, A12, A13
predicates: P006
links:
  - BCSOR:040 BCSO:0196 | justified by: the assertion rests on the clinical documentation
  - BCSOR:063 BCSO:0200 | evaluated under: the assertion is judged against the applicable coverage rule
  - BCSOR:062 BCSO:0199 | supports claim: the assertion substantiates services on a claim
  - BCSOR:032 BCSO:0104 | has uncertainty: the assertion carries uncertainty about evidence and rule fit
  - BCSOR:055 BCSO:0175 | reviewed by: utilization review examines the assertion
---
# BCSO:0197 Medical necessity assertion

## 1. Identity
ID BCSO:0197, label Medical necessity assertion, module M12 Healthcare Lifecycle, RC-3.0 parent Information content entity.
RC-3.0 definition: "Claim that a service or intervention is reasonable and necessary under the applicable clinical and coverage context."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A proposition with a context: it asserts that a service meets a standard of reasonableness and necessity defined jointly by clinical evidence and a coverage rule. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a service, a patient context, an applicable coverage context, and supporting evidence. "Inpatient admission and massive transfusion for traumatic haemorrhagic shock were reasonable and necessary" is one.
- Intervention rationale BCSO:0140: the clinical reason for acting; a necessity assertion adds the coverage context and its standard.
- Coverage rule BCSO:0200: the rule; the assertion is the claim that the rule's conditions are met.
- Authorization BCSO:0201: the payer's decision; the assertion is an input to it.
- Evidence item BCSO:0100: the support; per A10 the assertion is separate from the evidence used for it.

## 4. Necessary conditions
- A named service or intervention.
- A declared coverage context (payer, program, jurisdiction, effective date).
- Supporting clinical evidence; an assertion with no evidence is a bare statement.

## 5. Required attributes
- `service_ref`, `patient_ref`, `coverage_context` (payer, plan, rule refs, version), `asserted_by`, `evidence_refs[]`, `criteria_met[]`, `criteria_unmet_or_unknown[]`, `time`, `uncertainty`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- justified by (BCSOR:040) BCSO:0196 Clinical documentation: the ED and operative notes.
- evaluated under (BCSOR:063) BCSO:0200 Coverage rule: the payer's inpatient admission and transfusion criteria.
- supports claim (BCSOR:062) BCSO:0199 Claim.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: missing time stamps, ambiguous severity documentation.
- reviewed by (BCSOR:055) BCSO:0175 Human review: payer physician or utilization reviewer.
- Incoming: Clinical documentation BCSO:0196 is evidence for it; Authorization BCSO:0201 is justified by it.

## 7. Domain profile bindings
In US Medicare, the statutory standard is that items and services be "reasonable and necessary for the diagnosis or treatment of illness or injury" [S1, high]. Local and national coverage determinations specify conditions for particular services [S2, high]. No terminology code represents the assertion itself. [authoring judgment]

## 8. Physiological exemplar
For the haemorrhage case, necessity of massive transfusion rests on documented shock (for example shock index 1.45, lactate 6 mmol/L, positive FAST) and ongoing loss; the assertion is strong because physiology and guideline agree [S3, high]. For a borderline case, such as a second day of ICU monitoring after haemostasis, the assertion depends on documented ongoing risk. [authoring judgment]

## 9. Failure and pathophysiology
The assertion fails when documentation does not show the clinical facts (the patient was sick but the note does not say so), when the wrong coverage context is applied, or when criteria are met only by a proxy. A missing element is UNKNOWN, not unmet (A12). Denials for lack of medical necessity are a common category [S4, moderate].

## 10. Observables and measurement
Criteria met, unmet and unknown against a declared rule version; denial and overturn-on-appeal rates are system-level measures of assertion quality [S4, moderate].

## 11. Temporal behaviour
Prospective (before service, for authorization), concurrent (during an admission), or retrospective (after service, at claim or audit). The coverage rule version in force on the date of service applies [S2, high].

## 12. Clinical reasoning use
Question: does the record show that this service was reasonable and necessary under this payer's rules? Ignoring the class treats clinical reasoning and coverage reasoning as the same, and a clinically correct decision is denied for undocumented criteria. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: the assertion concerns whether an intervention is covered, and no drug or procedure acts on the assertion itself.

## 14. Non-biological realization
A change-justification statement in a regulated software release ("this change is necessary to fix a safety defect under standard X"), evaluated by a change board. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
MN(s, ctx) = ⋀_k c_k(E) over criteria c_k of the rule R_ctx, evaluated in three-valued logic {TRUE, FALSE, UNKNOWN}; MN is TRUE only if every required c_k is TRUE, FALSE if any is FALSE, otherwise UNKNOWN.

## 16. Parameters and ranges
Not warranted: necessity criteria are qualitative and payer-specific, with no general numeric range to state.

## 17. Computational realization
An assertion object in RT06 (event-sourced state store) linked to evidence and a pinned rule version resolved by RT03 (ontology and profile resolver); RT05 (semantic validator) evaluates each criterion in three-valued logic and evaluates P006 for the evidence set; RT09 (assurance kernel) prevents the assertion from being generated from text that the documentation does not contain. [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient(E, Use, Profile): the assertion is the Use; its evidence set E must meet freshness, scope, provenance and uncertainty policy before the assertion can be marked supported. The release source basis names Evidence set BCSO:0101, not this class; the binding is by role [authoring judgment].

## 19. Executable check
`necessity_supported(a)` refuses an assertion with no coverage context or rule version, refuses to mark a criterion met without a linked documentation element, and refuses to collapse UNKNOWN criteria to met or unmet.

## 20. Falsifier
If three-valued criterion evaluation with linked evidence did not change denial or appeal-overturn rates relative to free-text necessity letters, the structure proposed here would add nothing operational.

## 21. Competency questions
- Which coverage criteria for inpatient admission are met, unmet or unknown, and by which documentation?
- Which rule version applied on the date of service?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: the assertion is kept separate from the evidence that supports it.
- A12 Uncertainty explicitness: undocumented criteria are UNKNOWN, not FALSE or TRUE.
- A13 Provenance requirement: evidence used for the assertion carries reconstructable provenance.

## 23. Source register
- S1: Social Security Act section 1862(a)(1)(A), 42 U.S.C. 1395y(a)(1)(A).
- S2: Centers for Medicare and Medicaid Services, Medicare Program Integrity Manual (Pub. 100-08), chapter 13, Local Coverage Determinations, Rev. 863, 2019, sections 13.1.1 (LCD definition and statutory authority) and 13.5.4 (reasonable and necessary provisions in LCDs); verified 2026-12-18.
- S3: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S4: US Department of Health and Human Services Office of Inspector General, 2022, Some Medicare Advantage organization denials of prior authorization requests raise concerns about beneficiary access to medically necessary care, OEI-09-18-00260.

## 24. Known gaps and limitations
The release definition binds clinical and coverage context in one assertion; in practice clinicians and payers use different standards, and a profile must say which rule set governs. No release relation expresses "meets criterion" for administrative rules; evaluated under is used. The OIG report is US-specific.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
