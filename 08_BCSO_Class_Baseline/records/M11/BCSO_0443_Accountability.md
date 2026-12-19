---
id: BCSO:0443
label: Accountability
module: M11
parent: Relational entity
constraints: A24, A25, A26
predicates: none
links:
  - BCSOR:001 BCSO:0446 | has part: the duties to justify, report and remedy are obligations carried inside the accountability
  - BCSOR:018 BCSO:0174 | accountability should not exceed the authority granted to the accountable agent (authority and answerability parity)
  - BCSOR:058 BCSO:0172 | accountability passes to a named receiving agent at handoff and is never left unassigned
  - BCSOR:059 BCSO:0179 | who is accountable for which actions is assigned by a governing policy
  - BCSOR:060 BCSO:0182 | assignments and transfers of accountability are recorded in the audit trail
  - BCSOR:060 BCSO:0184 | each governed decision record names the agent accountable for it
---
# BCSO:0443 Accountability

## 1. Identity
ID BCSO:0443, label Accountability, module M11 Governance & Workflow, RC-3.0 parent Relational entity (upper level). Tier 1.
Definition (RC-3.0 additions): "An assignment to an agent of answerability for an action, decision or outcome, including obligation to justify and bear consequences."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A relation between an agent and an action, decision or outcome, with a forum it answers to. It exists only while both relata exist and is created by assignment, so Relational entity fits. It is not itself an information artifact; the record of it (Decision record, Audit trail) is. [authoring judgment]

## 3. Scope and distinctions
An instance names an accountable agent, the action, decision or outcome it answers for, the forum it answers to, and the period. Example: the trauma team leader is accountable for the decision to activate the massive transfusion protocol in a patient in haemorrhagic shock, and answers to the department's governance review.
- Authority BCSO:0174: permission to act. Test: an agent can hold authority it never uses and still be accountable for the outcome of a delegated act; a junior can act under someone else's authority without being the accountable party.
- Role BCSO:0173: the position that usually carries accountability. Test: remove the assignment and the role still exists.
- Obligation BCSO:0446: a single triggered duty with a deadline. Accountability is the standing answerability that obligations (to justify, to report, to remedy) are part of.
- Audit trail BCSO:0182: the evidence that lets accountability be exercised; it is not the assignment.
- Performed by (BCSOR:054): who did it. Test: accountability can sit with a supervisor, organization or deployer who did not perform the act.

## 4. Necessary conditions
- A named agent (human, team or organization). Accountability assigned to no one is a gap, not an instance.
- An object of answerability: an action, decision or outcome. Without it there is nothing to answer for.
- A forum or account-holder to whom answers are owed. Without it no justification can be demanded.
- A defined period or episode, with a rule for transfer at handoff.

## 5. Required attributes
- `agent_ref`, `object_ref` (action, decision or outcome), `forum_ref`, `basis` (policy clause, contract, statute), `authority_ref`, `valid_from`, `valid_to`, `transferred_to`, `transfer_time`, `time` (A02).

## 6. Connections
- is_a Relational entity (RC-3.0 parent, upper level).
- has part (BCSOR:001) BCSO:0446 Obligation: the duty to explain a decision at morbidity review, to report an incident, to make good a harm.
- constrained by (BCSOR:018) BCSO:0174 Authority: an agent should not be held answerable for decisions it had no authority to take; a mismatch is flagged.
- handed off to (BCSOR:058) BCSO:0172 Agent: at the handover from the emergency team to the operating surgeon, accountability for haemorrhage control moves to a named receiver.
- governed by (BCSOR:059) BCSO:0179 Policy: a trust policy, a deployer's governance policy, or a statute assigns it.
- recorded in (BCSOR:060) BCSO:0182 Audit trail: assignment, transfer and the actions answered for.
- recorded in (BCSOR:060) BCSO:0184 Decision record: each governed decision names its accountable agent.
- Incoming: Handoff BCSO:0178 transfers it; Override BCSO:0176 and Human review BCSO:0175 create answerability for the overriding or reviewing agent.

## 7. Domain profile bindings
Not warranted: no clinical terminology codes an answerability relation; governance frameworks describe it in prose or in RACI-style matrices, which are structures rather than codes.

## 8. Physiological exemplar
Not warranted: accountability is a social and normative relation with no physiological bearer; the clinical haemorrhage example is carried in fields 3, 6 and 12.

## 9. Failure and pathophysiology
Failure modes: diffusion (everyone involved, no one accountable); gaps at handoff (the receiving clinician assumes the sender still owns a pending test); mismatch (accountable without authority, or authority without accountability); and the responsibility gap of learning systems, where neither the developer nor the operator can foresee or control a behaviour well enough to be fairly answerable for it [S2, high] [S3, moderate]. Health care has several overlapping accountability domains and parties (professional, economic, political), so a single "accountable party" is often a simplification [S1, moderate].

## 10. Observables and measurement
Not warranted: accountability is established by lookup of assignments and transfers, not by measurement; its exercise is observed through audit and decision records under BCSO:0182 and BCSO:0184.

## 11. Temporal behaviour
Accountability starts at assignment, persists through the episode, and transfers only by an explicit handoff with a named receiver; answerability for past decisions persists after the episode ends (the agent still answers at review months later). [authoring judgment]

## 12. Clinical reasoning use
Question: who answers for this decision, and to whom? Ignoring the class leaves pending obligations ownerless after shift change, and in human and AI teams lets a recommendation be acted on with no one answerable for accepting it [S3, moderate]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Structured handoff that explicitly transfers responsibility (I-PASS) was followed by a 23 percent fall in medical errors and a 30 percent fall in preventable adverse events across nine paediatric centres [Evidence: observational] [S4, high]. The study tested a handoff bundle, not accountability assignment alone, so the effect cannot be attributed to the accountability component [authoring judgment].

## 14. Non-biological realization
In an AI deployment, the deployer organization is accountable for use of a model output, the developer for its documented behaviour, and the clinician for accepting it; EU regulation requires human oversight measures for high-risk AI systems so that a natural person can intervene [S5, moderate]. Mapping kind: identity/reuse (the governance concept is domain-neutral); TM0.

## 15. Mathematical representation
A partial function acc: O × T → A ∪ {⊥} from objects of answerability and times to agents, with forum f(o). Constraints: acc(o, t) ≠ ⊥ for every critical o during its episode; acc changes only at handoff events h with receiver r(h) = acc(o, t_h+); and for every o with acc(o,t) = a, decision authority for o is held by a or delegated by a.

## 16. Parameters and ranges
Not warranted: an accountability assignment has no numeric parameter; its only quantities are times of assignment and transfer, held as attributes.

## 17. Computational realization
An `Accountability` assignment object linking agent, object, forum and authority. RT06 (event-sourced state store) holds assignments and transfers as events; RT11 (monitor) raises an obligation when a critical open object has no accountable agent, or when a handoff transfers obligations without a named receiver (A24); RT09 (assurance kernel) refuses a consequence-bearing action whose decision record has no accountable agent. RT12 replays who was accountable at any decision time. [authoring judgment]

## 18. Predicate roles
No predicate names Accountability in its source basis. It supports P008 ObligationsResolved by giving every critical obligation an owner whose missed deadline can be escalated, and P007 ActionAdmissible indirectly through the authority it must match [S6, high]. [authoring judgment]

## 19. Executable check
`validate_accountability(a)` refuses an assignment with no agent, no object, or no forum; refuses a handoff that leaves a critical open object without a receiver; flags an assignment whose agent holds no authority for the object; and returns UNKNOWN, not "unassigned", when the assignment record is missing (A12).

## 20. Falsifier
If, in audited incidents, the agent named accountable by the record was routinely not the one called to justify the decision at review, the assignment as modelled would not be tracking real answerability.

## 21. Competency questions
- Who is accountable for this decision or pending result now, and since when?
- Did accountability transfer at the last handoff, and to whom?
- Does the accountable agent hold authority for what it answers for?

## 22. Axiom bindings
- A24 Handoff sufficiency: obligations and responsibility must transfer at handoff, which requires a named accountable receiver.
- A25 Authority before mutation: accountability is checked against the authority that gates the action.
- A26 Audit reconstructability: actors and their accountability for decisions must be reconstructable.

## 23. Source register
- S1: Emanuel EJ and Emanuel LL, 1996, What is accountability in health care?, Annals of Internal Medicine 124(2):229 to 239.
- S2: Matthias A, 2004, The responsibility gap: ascribing responsibility for the actions of learning automata, Ethics and Information Technology 6(3):175 to 183.
- S3: Santoni de Sio F and Mecacci G, 2021, Four responsibility gaps with artificial intelligence: why they matter and how to address them, Philosophy and Technology 34:1057 to 1084.
- S4: Starmer AJ et al., 2014, Changes in medical errors after implementation of a handoff program, New England Journal of Medicine 371(19):1803 to 1812.
- S5: Regulation (EU) 2024/1689 (Artificial Intelligence Act), Article 14 Human oversight; article text to confirm against the Official Journal version.
- S6: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P008.

## 24. Known gaps and limitations
No relation in the release expresses "accountable for" (agent to action or outcome) or "answerable to" (agent to forum); the record holds both as attributes. Wished relations: "accountable for" and "answerable to". The definition says "an agent", but health care accountability is often held by teams or organizations; this record reads Agent BCSO:0172 broadly to include collective agents. The has part link to Obligation treats the answerability duties as parts of the relation, which is a modelling choice rather than settled mereology.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0: coherent specification only.
