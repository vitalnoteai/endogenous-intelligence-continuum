---
id: BCSO:0454
label: Duty of care
module: M11
parent: BCSO:0180
constraints: A25, A32, A38, A51
predicates: none
links:
  - BCSOR:103 BCSO:0447 | is about: the duty is owed to a named principal, and its content is set by whose interest is at stake
  - BCSOR:110 BCSO:0173 | role of: the duty attaches to a role, and its standard is the standard expected of that role
  - BCSOR:059 BCSO:0179 | governed by: professional codes, law and organizational policy set what the duty requires in a jurisdiction
  - BCSOR:115 BCSO:0133 | gates: consequence-bearing intervention must satisfy the duty before it is admissible, not after
  - BCSOR:025 BCSO:0443 | contributes to: a breach of the duty is what grounds accountability for an outcome
  - BCSOR:033 BCSO:0492 | conflicts with: incentive structures that reward throughput or revenue can pull against the principal's interest
---
# BCSO:0454 Duty of care

## 1. Identity
ID BCSO:0454, label Duty of care, module M11 Governance & Workflow, release parent BCSO:0180 Requirement, tier 3.
Release definition (RC-3.0 draft): "A requirement that an agent act in the interest of a principal with the loyalty and diligence expected of its role."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact of the requirement kind, held by an agent in a role toward a principal. Parent Requirement BCSO:0180 fits. It is a standing requirement rather than a triggered one, which distinguishes it from Obligation BCSO:0446: the duty exists while the relationship does, and particular obligations arise from it as situations occur. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the role, the principal, the jurisdiction or governing code, and the standard by which diligence is judged. Two strands converge in the definition: loyalty, the fiduciary element, which forbids acting in a competing interest, and diligence, the competence element, which sets a standard of care against which conduct is measured [S2, moderate] [S3, moderate]. In clinical ethics the same ground is covered by beneficence and non-maleficence together with the fiduciary character of the clinician-patient relationship [S4, moderate].
- Requirement BCSO:0180: the parent. This subclass is distinguished by being owed to someone, which an ordinary requirement is not.
- Obligation BCSO:0446: a triggered, dischargeable item with a deadline. Duty of care generates obligations; it is not itself discharged.
- Safety invariant BCSO:0181: a constraint that must never be violated. The duty is a standard of conduct, assessed against what a reasonable practitioner in the role would do, and so is not a binary invariant.
- Accountability BCSO:0443: the answerability that follows. Duty is the standard; accountability is the consequence structure.
- Authority BCSO:0174 and Consent BCSO:0444: what the agent may do and what the principal has permitted. The duty constrains how an authority is exercised and is not satisfied by having one.
- Principal BCSO:0447: the party to whom the duty is owed; where principal and patient differ, as with a guardian or a payer, the duty's beneficiary must be stated explicitly, which is the class's main practical use.
- Ethical principle BCSO:0452: the general value. The duty is the role-specific requirement that follows from it in a governed setting.

## 4. Necessary conditions
- An agent in a declared role.
- A named principal whose interest the agent must advance (remove the principal and this is an ordinary requirement).
- A standard of diligence attached to the role, by which conduct can be judged.
- A loyalty condition: competing interests must be disclosed, declined or managed.
- A governing source, professional, legal or organizational, that supplies the standard.

## 5. Required attributes
- `agent_ref`, `role_ref`, `principal_ref`, `beneficiary_ref` where it differs from the principal, `governing_source[]`, `standard_of_care_ref`, `conflicts_declared[]` with management, `scope` (what the duty covers and what it does not), `start` and `end` of the relationship, `delegation_record` where the duty is partly delegated.

## 6. Connections
- is_a BCSO:0180 Requirement (release parent, M11).
- is about (BCSOR:103) BCSO:0447 Principal: the duty's content is fixed by whose interest it protects.
- role of (BCSOR:110) BCSO:0173 Role: the duty attaches to the role rather than to the individual, which is why it transfers on handoff.
- governed by (BCSOR:059) BCSO:0179 Policy: codes, law and organizational policy supply the standard in a given jurisdiction.
- gates (BCSOR:115) BCSO:0133 Intervention: a consequence-bearing action must meet the duty to be admissible, which is where the class enters the runtime.
- contributes to (BCSOR:025) BCSO:0443 Accountability: a breach is the ground on which an agent answers for an outcome.
- conflicts with (BCSOR:033) BCSO:0492 Incentive structure: incentives can run against the principal's interest, which is the standard conflict-of-interest case.
- Incoming: Obligation BCSO:0446 instances arise from it; Handoff BCSO:0178 transfers it along with state and evidence (A24); Human review BCSO:0175 and Escalation BCSO:0177 are among the acts it requires when capability runs out.

## 7. Domain profile bindings
A profile can bind the governing source documents, such as a regulator's code of practice, and the role codes of the practitioners it applies to; the duty itself is a jurisdiction-specific legal and professional construct with no terminology code, and this record names no code value because the author could not verify specific identifiers in this session [authoring judgment].

## 8. Physiological exemplar
Not warranted: a duty of care is a normative requirement on an agent rather than a physiological entity, and the clinical content of the class sits in fields 9 and 12.

## 9. Failure and pathophysiology
Breach takes three forms. Failure of diligence: conduct below the standard a reasonable practitioner in the role would meet, which in the running exemplar is the trauma team that accepts a normal blood pressure as evidence of stability in a compensating patient and does not act on the mechanism of injury [S6, moderate] [authoring judgment]. Failure of loyalty: acting in a competing interest, including a financial one, without disclosure or management [S3, moderate]. Failure of scope: an agent who assumes a duty it cannot discharge, by taking on a case beyond its competence instead of escalating, or by abandoning one mid-course. A fourth, specific to automated agents, is the diffusion of duty across a deployment in which no role holds it: the system acts, nobody owes, and accountability has no subject, which is the main reason the class is needed in a runtime rather than only in a code of practice [S1, high] [authoring judgment].

## 10. Observables and measurement
Not directly measurable; assessed by comparison of recorded conduct against the standard of the role, which is what documentation, decision records and audit trails exist to make possible (A26). The observable surrogates are completeness of decision records, declared conflicts, timeliness of escalation against declared criteria, and consent documentation [S5, moderate] [authoring judgment].

## 11. Temporal behaviour
The duty begins when the relationship is assumed, which in clinical practice is when care is accepted rather than when a contract is signed, persists through the episode including periods of inattention, and ends on discharge, transfer or a documented end of the relationship. It transfers at handoff, which is why an incomplete handoff is itself a breach rather than an administrative lapse (A24) [authoring judgment].

## 12. Clinical reasoning use
Question: whose interest is this decision supposed to serve, who owes that service, and what standard are they held to? The error from ignoring the class is the unowned decision, in which a recommendation issued by a protocol, a payer rule or an automated system is acted on with nobody answerable for whether it served the patient; the release row's why_needed, that fiduciary obligation grounds liability, conflicts of interest and beneficence, holds [S1, high] [S4, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: a duty of care is a governance requirement with no pharmacological content, and the sources bearing on it are professional and legal rather than clinical trials.

## 14. Non-biological realization
The alignment obligation of an agent toward its user, as the release row's translation note has it. The structure transfers cleanly and usefully: a named principal, a standard of diligence appropriate to what the agent claims to be able to do, a loyalty condition that forbids serving an operator's interest against the user's without disclosure, and a scope that requires escalation rather than best effort when capability runs out. The transfer is a mapping of the requirement's structure, not of any legal consequence, since nothing in professional liability law attaches to a software agent by analogy. Mapping kind: functional; TM0 [S1, high] [authoring judgment].

## 15. Mathematical representation
Not a quantity. The formal object is a deontic predicate over an agent-role-principal triple and an action: Duty(a, r, p) requires that for every admissible action set A in a situation s, the agent select from argmax over the principal's declared interest, subject to the role's competence standard, rather than from an objective containing the agent's or operator's own payoff. Formally, the admissibility condition is that the agent's effective objective J equals the principal's declared objective J_p on the decision's domain, with any divergence declared; a weighting that quietly mixes J_p with an operator objective J_o as λJ_p + (1 − λ)J_o is a breach of the loyalty condition for any λ below 1 that has not been disclosed and accepted (A38, A51, A52) [authoring judgment].

## 16. Parameters and ranges
- weight on the principal's declared objective in the agent's effective objective | lambda_principal | 1 unless a divergence is declared and accepted | dimensionless | [authoring judgment]
- declared conflicts of interest outstanding without a management plan | n_unmanaged_conflicts | 0 | count | [authoring judgment]
- time from meeting an escalation criterion to escalating | t_escalate | within the interval declared by the governing policy | h | [authoring judgment]

## 17. Computational realization
A `DutyOfCare` requirement object bound to an agent-role-principal triple, with governing source, standard reference, scope and declared conflicts. RT02 (authority and role manager) resolves which role holds the duty for a given decision and refuses a decision whose duty holder is unresolvable; RT09 (assurance kernel) makes satisfaction of the duty a gate on P007 ActionAdmissible rather than a post hoc review item; RT10 (action executor) records the duty holder with every consequence-bearing action; RT11 (obligation manager) raises the obligations the duty generates, among them escalation and handoff completeness; RT12 keeps the record by which a later reviewer can compare conduct with the standard (A26). The runtime's job is narrow and worth stating plainly: it cannot judge diligence, but it can refuse to act when no role holds the duty. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, and it acts through the authority term of P007 ActionAdmissible and through the obligations P008 ObligationsResolved tracks, rather than as a predicate input itself.

## 19. Executable check
`duty_resolved(decision)` refuses a consequence-bearing decision for which no agent-role-principal triple can be resolved, refuses one whose declared beneficiary differs from the principal without an explicit record of why, refuses an action by an agent with an undeclared or unmanaged conflict of interest on that decision, and refuses a handoff that does not transfer the duty to a named receiving role.

## 20. Falsifier
If outcomes in a setting were unchanged whether or not a named role held the duty for each decision, with incident rates, escalation timeliness and handoff completeness equal between the two arrangements, the operational claim this record makes, that the unowned decision is a distinct failure mode, would be unsupported.

## 21. Competency questions
- Who owes this patient a duty of care for this decision, in which role?
- Whose interest does the decision serve, and does any declared incentive pull against it?
- What would a practitioner in that role be expected to have done, and was it done or escalated?

## 22. Axiom bindings
- A25 Authority before mutation: an action is gated by the role that holds the authority, and the duty is what that role owes while exercising it.
- A32 Safety priority: the principal's safety and the legal constraints dominate performance or throughput objectives.
- A38 Goal plurality: where the principal's interest conflicts with another objective, the profile declares the priority rather than blending them silently.
- A51 Decision objective explicitness: a recommendation names the objective and the benefits and harms it was weighed against, which is how diligence becomes reviewable.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0454.
- S2: Supreme Court of the United Kingdom, 2015, Montgomery v Lanarkshire Health Board, UKSC 11, on the standard of disclosure owed to a patient; paragraph to confirm.
- S3: Rodwin MA, 1995, Strains in the fiduciary metaphor: divided physician loyalties and obligations in a changing health care system, American Journal of Law and Medicine 21(2 to 3):241 to 257; page to confirm.
- S4: Beauchamp TL and Childress JF, 2019, Principles of Biomedical Ethics, 8th edition, Oxford University Press; chapters on beneficence and professional obligations, page to confirm.
- S5: General Medical Council, Good Medical Practice, duties of a doctor and the obligation to escalate when beyond competence; current edition and paragraph to confirm.
- S6: American College of Surgeons Committee on Trauma, Advanced Trauma Life Support student course manual, classification of haemorrhage and the physiology of compensation; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the definition is jurisdiction-neutral, which is right for an ontology but means the class carries no standard of its own; every instance must cite a governing source, and a profile that omits one leaves the duty unassessable. Field 4 adds the governing source as a necessary condition. Release finding: the parent Requirement BCSO:0180 does not distinguish standing requirements from triggered ones, so Duty of care and Obligation BCSO:0446 sit side by side with nothing recording that the first generates the second; a relation for "generates obligation" is wanted and none of the 125 fits, so this record states the relationship in field 3 and field 6 only in prose. Release finding: nothing in the release lets a duty be partly delegated while remaining owed, which is the normal arrangement in a clinical team and in a supervised automated deployment; the record carries it as a delegation attribute in field 5. Fields 8, 13 and 15 are marked not warranted or non-quantitative because the class is normative; the deontic sketch in field 15 is authoring judgment, not a formalism taken from a source. All five non-release sources are cited by scope: none was opened in this session, so paragraphs and editions are unconfirmed.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
