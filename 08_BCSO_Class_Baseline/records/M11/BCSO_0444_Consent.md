---
id: BCSO:0444
label: Consent
module: M11
parent: BCSO:0174
constraints: A12, A17, A25, A26
predicates: P007, P016
links:
  - BCSOR:053 BCSO:0447 | consent draws its authority from the principal whose interests the action affects
  - BCSOR:041 BCSO:0445 | consent is valid only if the principal has decision-making capacity for this decision at this time
  - BCSOR:115 BCSO:0133 | gates: consent gates the specified intervention; absent or revoked consent blocks it unless a declared exception applies
  - BCSOR:066 BCSO:0213 | consent holds only within its declared scope of actions, data uses and period
  - BCSOR:031 BCSO:0109 | each consent carries provenance: who gave it, when, after what disclosure, witnessed by whom
  - BCSOR:059 BCSO:0179 | the elements and exceptions of valid consent are set by law and institutional policy
  - BCSOR:060 BCSO:0196 | consent and its withdrawal are recorded in the clinical documentation
---
# BCSO:0444 Consent

## 1. Identity
ID BCSO:0444, label Consent, module M11 Governance & Workflow, RC-3.0 parent BCSO:0174 Authority. Tier 1.
Definition (RC-3.0 additions): "An authorization given by a principal with decisional capacity, informed and voluntary, permitting a specified action affecting them; revocable within scope."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A deontic information content entity: a permission whose grantor is the person affected. Parent Authority fits, since consent is one source of the Authority conjunct of ActionAdmissible; it differs from other authority in that it flows from the principal, not from an institution. [authoring judgment]

## 3. Scope and distinctions
An instance names the principal, the specified action or data use, the disclosure given, the capacity determination, and the scope and validity. Example: a conscious patient with a bleeding pelvic fracture consents to angioembolization after the risks are explained; a separate consent covers blood transfusion.
- Authority BCSO:0174 (parent): the institutional permission for a clinician to act at all. Consent is the patient's permission for this act on them; both are needed.
- Authorization BCSO:0201: a payer's decision record about coverage. Test: a payer authorization grants payment, never permission to touch the patient.
- Decision-making capacity BCSO:0445: a precondition of valid consent, not consent.
- Permission gate BCSO:0183: the runtime check; consent is part of what it checks.
- Advance refusal: a capacitous prior refusal is a binding withdrawal of consent for a specified treatment, not an absence of consent [S2, high].

## 4. Necessary conditions
- A principal with decision-making capacity for the decision at that time (or a lawful surrogate).
- Disclosure of material information, including risks a reasonable person in the patient's position would want to know [S3, high].
- Voluntariness: no coercion or undue influence [S1, high].
- A specified action or use. Blanket consent for anything is not consent to a specified action.
- Revocability: the principal can withdraw within scope, and withdrawal takes effect for future actions [S4, high].

## 5. Required attributes
- `principal_ref`, `surrogate_ref` (if any), `capacity_assessment_ref`, `action_scope`, `disclosure_ref`, `given_at`, `valid_to`, `withdrawn_at`, `form` (written, verbal, implied), `witness_ref`, `policy_ref` with version.

## 6. Connections
- is_a BCSO:0174 Authority (RC-3.0 parent).
- authorized by (BCSOR:053) BCSO:0447 Principal: the patient, or for data use the data subject.
- requires precondition (BCSOR:041) BCSO:0445 Decision-making capacity: a confused patient in class III haemorrhage cannot give valid consent.
- gates (BCSOR:115) BCSO:0133 Intervention: the consented procedure or transfusion.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: consent to angioembolization does not cover laparotomy.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: who disclosed what, and when.
- governed by (BCSOR:059) BCSO:0179 Policy: statute, case law and hospital consent policy.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation: the consent form and note.

## 7. Domain profile bindings
FHIR profile: HL7 FHIR R4 Consent resource (status, scope, patient, dateTime, provision with permit or deny, period and actions) is a clean structural match for this class [S6, high].

## 8. Physiological exemplar
Not warranted: consent is a normative permission with no physiological bearer; the physiology that matters, loss of capacity in shock, belongs to Decision-making capacity BCSO:0445.

## 9. Failure and pathophysiology
Failures: consent assumed from silence; consent obtained without material risk disclosure [S3, high]; consent obtained from a patient without capacity (confused from cerebral hypoperfusion); consent stretched beyond its scope; withdrawal not propagated to every system acting on it [S4, high]. In emergencies where the patient lacks capacity and no valid refusal exists, treatment in the person's best interests proceeds without consent under a declared exception [S2, high]; the failure is then to treat the exception as consent and carry it past the emergency.

## 10. Observables and measurement
Not warranted: consent is established by record and lookup (given, withdrawn, scope), not measured; disclosure quality can be audited, but that is a property of the process, not of the permission.

## 11. Temporal behaviour
Consent starts when given, holds until its stated end, the action is completed, or it is withdrawn; withdrawal acts forward and does not undo actions already lawfully done [S4, high]. A consent given before a change in condition or plan may lapse when the material risks change. [authoring judgment]

## 12. Clinical reasoning use
Question: may this be done to this person now, and on whose authority? Ignoring the class lets a system treat a payer authorization or an order as if it were the patient's permission, or carry an emergency exception into elective care [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Disclosure must cover material risks, judged by what a reasonable person in the patient's position would find significant, not by what a body of doctors would disclose [Evidence: guideline] [S3, high]. A valid, applicable advance decision to refuse life-sustaining treatment must be in writing, signed and witnessed, and state that it applies even if life is at risk [Evidence: guideline] [S2, high].

## 14. Non-biological realization
A user's scoped, revocable permission for an agent to read their records or act on their accounts; for personal data, consent must be freely given, specific, informed and unambiguous, and as easy to withdraw as to give [S4, high]. Mapping kind: functional; TM0.

## 15. Mathematical representation
c = (principal p, scope S ⊆ Actions, given t_g, end t_e, withdrawn t_w). Valid(c, a, t) = Capable(p, a, t_g) ∧ Informed(c) ∧ Voluntary(c) ∧ a ∈ S ∧ t_g ≤ t < min(t_e, t_w). Three-valued: any unknown conjunct gives UNKNOWN, which does not permit the action.

## 16. Parameters and ranges
Not warranted: consent has no numeric parameters; validity is a set of times and a scope, held as attributes.

## 17. Computational realization
A `Consent` object with principal, scope and validity, resolved by RT03 and checked by RT09 (assurance kernel) inside the Authority conjunct of P007 for every consequence-bearing action on the principal. RT06 (event-sourced state store) records grant and withdrawal events; withdrawal propagates to all pending actions within scope. An emergency exception is a distinct, time-limited object, never stored as consent. [authoring judgment]

## 18. Predicate roles
- P007 ActionAdmissible: consent is one input to the Authority(a, G_t) conjunct for actions on a principal; P007 names the parent Authority BCSO:0174 in its source basis [S5, high].
- P016 SafeAbstentionRequired: UNKNOWN consent, with no declared emergency exception, requires abstention or escalation [S5, high].

## 19. Executable check
`consent_valid(c, action, t)` refuses an action outside the consent's scope, refuses consent from a principal whose capacity is unassessed or absent (unless a lawful surrogate is recorded), refuses any action after withdrawal, and returns UNKNOWN, never TRUE, when the consent record is missing (A12).

## 20. Falsifier
If principals who gave consent recorded as valid under this model commonly could not state what they had agreed to, the informed condition as checked would not be tracking real informed consent.

## 21. Competency questions
- Has this principal consented to this action, within scope and still in force?
- Was the principal capable at the time consent was given, and who assessed it?
- Is the action proceeding under consent or under a declared emergency exception?

## 22. Axiom bindings
- A12 Uncertainty explicitness: unknown consent is not collapsed into consent.
- A17 Precondition enforcement: an intervention whose consent precondition is unmet is not executable.
- A25 Authority before mutation: consent is part of the authority that gates action on the principal.
- A26 Audit reconstructability: consent, disclosure and withdrawal must be reconstructable.

## 23. Source register
- S1: Beauchamp TL and Childress JF, 2019, Principles of Biomedical Ethics, 8th edition, Oxford University Press; chapter on respect for autonomy and informed consent (page to confirm).
- S2: Mental Capacity Act 2005 (England and Wales), sections 1 to 6 (principles, capacity, best interests) and 24 to 26 (advance decisions).
- S3: Montgomery v Lanarkshire Health Board [2015] UKSC 11.
- S4: Regulation (EU) 2016/679 (General Data Protection Regulation), Article 4(11) definition of consent and Article 7 conditions for consent, including 7(3) withdrawal.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P016.
- S6: HL7 International, FHIR Release 4, Consent resource, hl7.org/fhir/R4/consent.html.

## 24. Known gaps and limitations
The definition requires a principal "with decisional capacity", so surrogate consent and emergency exceptions fall outside the class; a profile must model them as separate authorities. Legal standards differ by jurisdiction (the sources are UK and EU); a US profile would cite the Common Rule and state law. Wanted link: BCSOR:018 BCSO:0448 Advance directive, Tier 2 (constrained by: a valid advance refusal limits what consent or best-interests treatment can cover). No predicate names Consent; it enters only through the Authority conjunct of P007.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0: coherent specification only.
