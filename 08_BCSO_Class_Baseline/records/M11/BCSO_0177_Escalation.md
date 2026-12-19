---
id: BCSO:0177
label: Escalation
module: M11
parent: Process
constraints: A12, A25, A26, A36
predicates: none
links:
  - BCSOR:041 BCSO:0154 | escalation is triggered when a declared escalation criterion is met
  - BCSOR:057 BCSO:0173 | the item escalates to a role with greater authority, capability or urgency
  - BCSOR:054 BCSO:0172 | escalation is initiated by a named agent, human or software
  - BCSOR:071 BCSO:0227 | time from criterion met to receiving role engaged is the escalation latency
  - BCSOR:060 BCSO:0182 | trigger, recipient, time and response are recorded in the audit trail
  - BCSOR:044 BCSO:0178 | precedes: when responsibility moves with the escalation, a handoff follows
---
# BCSO:0177 Escalation

## 1. Identity
ID BCSO:0177, label Escalation, module M11 Governance & Workflow, RC-3.0 parent Process.
RC-3.0 definition: "Transfer of a question, state, decision, or action to a role or process with greater authority, capability, or urgency."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process that moves an item (question, state, decision, action) upward along an ordering of authority, capability or urgency. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance has a trigger, an item, a source role, a receiving role or process that ranks higher on at least one of the three orderings, and a time. Examples: a ward nurse calls the rapid response team for a NEWS2 score of 7; the emergency physician activates the massive transfusion protocol and calls the trauma surgeon; an automated monitor pages a senior clinician when a decision-support output is UNKNOWN for a consequence-bearing action.
- Escalation criterion BCSO:0154: the rule that triggers escalation; this class is the act.
- Handoff BCSO:0178: transfer of responsibility with a state packet, which may be lateral (shift change). Escalation must go up, and need not transfer responsibility (a consult).
- Override BCSO:0176: the decision stays with the same agent.
- Intervention escalation (a higher dose): an intervention change; it is escalation in this sense only when it moves to a role or process of higher capability, such as from ward to intensive care.

## 4. Necessary conditions
- An item to escalate.
- A receiving role or process ranked higher in authority, capability or urgency than the source. A transfer to an equal is a handoff or referral, not escalation.
- A trigger, either a met criterion or a judgment recorded as such.
- Acknowledgement by the receiver. Without it the item has been sent, not escalated; an unacknowledged escalation must itself escalate further.

## 5. Required attributes
- `item_ref`, `trigger` (criterion reference or judgment), `source_role_ref`, `target_role_ref`, `ordering` (authority, capability, urgency), `initiated_at`, `acknowledged_at`, `response`, `deadline` (A02).

## 6. Connections
- is_a Process (release parent, upper level).
- requires precondition (BCSOR:041) BCSO:0154 Escalation criterion: NEWS2 aggregate 7 or more, or an ABC score of 2 or more.
- escalates to (BCSOR:057) BCSO:0173 Role: the trauma surgeon, the rapid response team, the blood bank medical director.
- performed by (BCSOR:054) BCSO:0172 Agent: the nurse who calls, or the monitoring software that pages.
- has latency (BCSOR:071) BCSO:0227 Latency: minutes from criterion met to team at bedside.
- recorded in (BCSOR:060) BCSO:0182 Audit trail: trigger, recipient, acknowledgement.
- precedes (BCSOR:044) BCSO:0178 Handoff: when the surgeon takes over, a handoff follows.
- Incoming: Decompensation BCSO:0074 (M05) escalates to it.

## 7. Domain profile bindings
Not warranted: no clean terminology code covers escalation as a governance process; early-warning scores have codes but those bind to the criterion BCSO:0154, not the act.

## 8. Physiological exemplar
Not warranted: escalation is a workflow process; the physiology that triggers it (falling blood pressure, rising lactate) belongs to the criterion and the state classes.

## 9. Failure and pathophysiology
Failure to escalate (failure to rescue) is the main hazard: deterioration is recorded but no one with greater capability is called, or is called late [S1, high]. Escalation without acknowledgement, escalation to a role that is unfilled, and repeated escalation that no one owns are further failures. A specific reasoning failure from the haemorrhage case: if heart rate is used as the escalation trigger, the fall in heart rate during phase II decompensation at roughly 30 percent loss can cancel an escalation exactly when it is most needed [S2, moderate].

## 10. Observables and measurement
Time from criterion met to escalation initiated, and to acknowledgement (minutes); proportion of criterion breaches followed by escalation; proportion of escalations acknowledged within a deadline [S1, high]. These are taken from audit logs, not from the patient.

## 11. Temporal behaviour
Escalation must fit the decision horizon of the item. For an aggregate NEWS2 score of 7 or more, the guideline response is an emergency assessment by a team with critical care competencies [S1, high]. Escalation is one-way within an episode until the receiving role stands down; de-escalation is a separate, recorded act. [authoring judgment]

## 12. Clinical reasoning use
Question: does this item now need someone with more authority, capability or urgency, and has that person engaged? In haemorrhage, a transient or non-responder to initial fluids, or a positive FAST in an unstable patient, calls for escalation to surgical haemorrhage control and to the massive transfusion protocol [S3, high] [S4, moderate]. Ignoring the class leads to continued resuscitation at a level of care that cannot stop the bleeding.

## 13. Intervention and pharmacological evidence
Rapid response systems formalize escalation on vital-sign criteria. The cluster-randomized MERIT trial found no significant reduction in its composite of cardiac arrest, unplanned intensive care admission and unexpected death with medical emergency team introduction [Evidence: RCT] [S5, high]. Guideline bodies nonetheless recommend structured early-warning scoring with defined escalation [Evidence: guideline] [S1, high].

## 14. Non-biological realization
An incident in site reliability engineering paging from on-call engineer to incident commander when a service-level objective is breached, with an acknowledgement deadline that re-pages if missed. Mapping kind: functional; TM2. [authoring judgment]

## 15. Mathematical representation
Let roles be partially ordered on authority ≤_A, capability ≤_C and urgency ≤_U. An escalation is a transition e = (item, r_s, r_t, t0, t_ack) with r_s <_X r_t for at least one X ∈ {A, C, U}. A deadline D defines a timeout: if t_ack − t0 > D or t_ack is undefined, a further escalation e′ with r_t <_X r_t′ is required.

## 16. Parameters and ranges
- NEWS2 aggregate score prompting urgent response | NEWS_urgent | 5 to 6, or a single parameter scoring 3 | score points | [S1, high]
- NEWS2 aggregate score prompting emergency response | NEWS_emergency | 7 or more | score points | [S1, high]
- ABC score predicting massive transfusion | ABC | 2 or more of 4 criteria | score points | [S4, moderate]

## 17. Computational realization
An `Escalation` event created by RT11 (monitor) when a criterion fires, or by an agent; RT11 also creates escalation events on deadline violations of critical obligations, as P008 requires. RT09 (assurance kernel) produces escalation when P016 requires abstention for a consequence-bearing action. RT10 routes the event to the target role's current bearer, and RT11 re-escalates on missed acknowledgement. [S6, high] Escalation triggers must use multi-channel criteria, not heart rate alone. [authoring judgment]

## 18. Predicate roles
No release predicate names Escalation in its source basis. It is an output of P016 SafeAbstentionRequired (abstain or escalate) and of P008 ObligationsResolved, whose deadline violations create explicit escalation events [S6, high].

## 19. Executable check
`escalate(item, target_role)` refuses a target role that does not rank above the source on any declared ordering, refuses a target role with no current bearer (and escalates further instead), refuses to close an escalation without acknowledgement, and refuses to cancel an escalation on a falling heart rate alone when blood pressure, lactate or shock index are worsening.

## 20. Falsifier
If, in audited deterioration events, escalations meeting this record's conditions (higher-ranked receiver, acknowledgement, deadline) were no faster to effective intervention than informal calls, the structure added here would not be doing the work claimed.

## 21. Competency questions
- Which criterion breaches were not followed by escalation within the deadline?
- Who acknowledged the escalation and when?
- Did escalation reach a role with the capability needed, such as surgical haemorrhage control?

## 22. Axiom bindings
- A12 Uncertainty explicitness: UNKNOWN status of a consequence-bearing decision escalates rather than defaulting to normal.
- A25 Authority before mutation: the receiving role must hold authority the source lacks when authority is the reason for escalation.
- A26 Audit reconstructability: trigger, actors and times are reconstructable.
- A36 Reversibility awareness: irreversible actions route to higher authority before execution.

## 23. Source register
- S1: Royal College of Physicians, 2017, National Early Warning Score (NEWS) 2: Standardising the assessment of acute-illness severity in the NHS, report of a working party, London.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), chapter 3 Shock, response to initial resuscitation; page not verified; verified 2026-12-18.
- S4: Nunez TC et al., 2009, Early prediction of massive transfusion in trauma: simple as ABC (assessment of blood consumption)?, Journal of Trauma 66(2):346 to 352.
- S5: Hillman K et al. (MERIT study investigators), 2005, Introduction of the medical emergency team (MET) system: a cluster-randomised controlled trial, Lancet 365(9477):2091 to 2097.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P008, P016, including runtime_crossref.

## 24. Known gaps and limitations
Finding for the RC-2.2 core, carried into RC-3.0: "urgency" is listed as an ordering on the receiver, but urgency is a property of the item rather than of a role; a transfer to a faster process is better read as greater capability. The definition does not require acknowledgement, which this record adds. BCSOR:057 escalates to is used here toward a Role; Decompensation BCSO:0074 (M05) uses it toward this process, which is outside the relation's stated range (agent, role, policy or authority).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
