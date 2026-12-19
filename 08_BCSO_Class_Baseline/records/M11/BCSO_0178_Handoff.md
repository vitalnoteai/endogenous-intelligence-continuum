---
id: BCSO:0178
label: Handoff
module: M11
parent: Process
constraints: A12, A13, A24, A26
predicates: none
links:
  - BCSOR:058 BCSO:0172 | responsibility and the state packet are handed off to a receiving agent
  - BCSOR:006 BCSO:0016 | the handoff carries the patient or system state current at transfer
  - BCSOR:032 BCSO:0104 | the handoff must carry unresolved uncertainty, not only conclusions
  - BCSOR:059 BCSO:0179 | handoff content and form are governed by a handoff protocol
  - BCSOR:060 BCSO:0182 | sender, receiver, content and time of transfer are recorded in the audit trail
  - BCSOR:098 BCSO:0288 | handoff is a recognized hazard for information loss
---
# BCSO:0178 Handoff

## 1. Identity
ID BCSO:0178, label Handoff, module M11 Governance & Workflow, RC-3.0 parent Process.
RC-3.0 definition: "Transfer of responsibility for a declared scope from one agent to another, with the state, evidence, uncertainty, obligations and provenance transferred. Sufficiency of what is transferred is judged against A24, not by membership of this class."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process with two agent participants (sender, receiver) and an information artifact (the handoff packet) passed between them; responsibility ends for one and begins for the other. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance has a sender, a receiver, a transfer of responsibility at a time, and a packet. Examples: emergency department to operating theatre for a haemorrhaging trauma patient; anaesthetist to intensive care nurse; night to day resident; an automated triage service handing a case to a human clinician.
- Escalation BCSO:0177: upward, and need not transfer responsibility. A handoff may be lateral (shift change) and always transfers responsibility.
- Referral BCSO:0195 (M12): a request for another clinician's input; the referrer may keep responsibility.
- Audit trail BCSO:0182: the record of what happened; the handoff packet is a forward-looking briefing for the receiver.
- Role BCSO:0173 reassignment without a packet: a change of bearer only. The definition requires that state, evidence, uncertainty, obligations and provenance be transferred; whether what was transferred suffices for the receiver is judged against A24 and does not decide membership (field 24).

## 4. Necessary conditions
- Transfer of responsibility from one agent to another at a stated time.
- A packet containing state, evidence, unresolved uncertainty, active actions and obligations, escalation criteria, and provenance (A24) [S1, high]. A packet that is missing required items is a handoff that fails A24, not something outside the class.
- Receiver acknowledgement, ideally with read-back. Without it responsibility has been dropped, not transferred [S2, moderate].

## 5. Required attributes
- `sender_ref`, `receiver_ref`, `transfer_time` (A02), `packet` with `state_summary`, `evidence_refs[]`, `uncertainties[]`, `active_actions[]`, `obligations[]` with deadlines, `escalation_criteria[]`, `provenance_ref`; `acknowledged_at`, `readback` (boolean).

## 6. Connections
- is_a Process (release parent, upper level).
- handed off to (BCSOR:058) BCSO:0172 Agent: the receiving surgeon or theatre team.
- has state (BCSOR:006) BCSO:0016 System state: vital signs, estimated blood loss, products given, lactate at transfer.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: "source of bleeding not yet identified; pelvic fracture not excluded".
- governed by (BCSOR:059) BCSO:0179 Policy: an institutional handoff protocol such as I-PASS.
- recorded in (BCSOR:060) BCSO:0182 Audit trail: who handed to whom, when, with what packet.
- has hazard (BCSOR:098) BCSO:0288 Hazard: omission of critical information during transfer.
- Incoming: Escalation BCSO:0177 precedes it. Related: Encounter BCSO:0186 (M12) uses handed off to toward Role BCSO:0173 at disposition.

## 7. Domain profile bindings
Not warranted: handoff protocols such as I-PASS and SBAR are mnemonics, not codes, and no terminology code matches handoff as a responsibility-transfer process.

## 8. Physiological exemplar
Not warranted: handoff is a workflow process; the physiological content of a handoff packet belongs to the state and evidence classes it carries.

## 9. Failure and pathophysiology
Communication failures at handoff are a leading contributor to sentinel events reported to The Joint Commission [S1, high]. Typical failures: omitting pending tasks or results, passing conclusions without the uncertainty behind them, and no acknowledgement. In haemorrhage, a packet that says "stable" without products given, current lactate trend and the time course of heart rate and pressure can mislead the receiver, particularly if heart rate has fallen during phase II decompensation and is read as improvement [S3, moderate]. [authoring judgment]

## 10. Observables and measurement
Completeness of the packet against the profile checklist (proportion of required items present), acknowledgement rate, and errors traced to handoff on audit [S2, moderate]. These are process measures taken from records and observation.

## 11. Temporal behaviour
Handoffs cluster at shift changes and at transfers between units; responsibility is most at risk in the interval between sender release and receiver acknowledgement. In emergency transfer to theatre this interval should be minutes, and the packet must be current at the moment of transfer, not at the time it was written. [authoring judgment]

## 12. Clinical reasoning use
Question: does the receiver have what they need to continue safely, including what is still unknown? ATLS recommends a structured SBAR (situation, background, assessment, recommendation) exchange when a trauma patient is transferred [S4, moderate]. In the emergency department to theatre handoff of a bleeding patient, the receiver needs the injury pattern, products given and response, current lactate and its trend, pending results, and the escalation criteria in force [authoring judgment]. Ignoring the class means the receiver re-derives or misses state the sender held.

## 13. Intervention and pharmacological evidence
Implementation of the I-PASS handoff bundle across nine paediatric residency programmes was followed by reductions in medical errors and preventable adverse events without increased handoff duration, in a prospective intervention study with pre-post comparison [Evidence: observational] [S2, moderate].

## 14. Non-biological realization
An on-call engineer handing an open incident to the next shift with current system state, hypotheses under test, actions in flight and pending pages. Mapping kind: functional; TM2. [authoring judgment]

## 15. Mathematical representation
A handoff is h = (g_s, g_r, t, P, ack) with packet P = (Z_t summary, E, U, A_active, O, C_esc, prov). Sufficiency is a profile predicate S(P, profile) = ∧_k present(P, k) over required items k. Responsibility function resp(item, t) changes from g_s to g_r at t only if ack holds; otherwise resp stays with g_s.

## 16. Parameters and ranges
Not warranted: handoff completeness thresholds and durations are protocol-specific and no general numeric range is supported by sources.

## 17. Computational realization
A `Handoff` event with an attached `HandoffPacket` assembled by RT10 from the state store RT06: current state, open evidence, uncertainties, active actions and the open obligations RT11 is tracking. RT05 (semantic validator) checks the packet against the profile's required items (A24); RT11 transfers each open obligation to the receiver only on acknowledgement and keeps it with the sender otherwise. [authoring judgment]

## 18. Predicate roles
No release predicate names Handoff in its source basis. P008 ObligationsResolved must still hold across the handoff, so open obligations are carried in the packet rather than closed by it; P006 EvidenceSufficient for a later decision depends on the evidence the packet passed on [S5, high].

## 19. Executable check
`handoff(packet, receiver)` returns an A24 sufficiency verdict over the profile-required items (state, unresolved uncertainty, active actions, obligations, escalation criteria, provenance) and refuses to report a packet missing any of them as sufficient, refuses to transfer responsibility without receiver acknowledgement, and refuses a state summary timestamped earlier than a profile-defined staleness limit before the transfer time.

## 20. Falsifier
If handoffs whose packets meet this record's sufficiency conditions showed no fewer receiver errors or omissions than incomplete handoffs in the same setting, the sufficiency list would not be identifying what the receiver needs.

## 21. Competency questions
- At this moment, who is responsible for this patient, and since when?
- Which obligations and uncertainties were passed on, and which were dropped?
- Was the handoff packet current at the time of transfer?

## 22. Axiom bindings
- A12 Uncertainty explicitness: unresolved uncertainty is passed on, not collapsed into "stable".
- A13 Provenance requirement: evidence passed on keeps its provenance.
- A24 Handoff sufficiency: the packet carries state, evidence, uncertainty, actions, obligations, escalation criteria and provenance.
- A26 Audit reconstructability: sender, receiver and time are reconstructable.

## 23. Source register
- S1: The Joint Commission, 2017, Inadequate hand-off communication, Sentinel Event Alert issue 58.
- S2: Starmer AJ et al., 2014, Changes in medical errors after implementation of a handoff program, New England Journal of Medicine 371(19):1803 to 1812.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), Transfer to Definitive Care chapter; page not verified; verified 2026-12-18.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P006, P008.

## 24. Known gaps and limitations
RC-3.0 C042 moved sufficiency out of the definition and into A24, so a deficient transfer is now a Handoff that fails A24 and a runtime can flag it, which is what this finding asked for. No relation expresses "carries" or "transfers"; BCSOR:006 has state and BCSOR:032 has uncertainty are used for packet contents, which reads them on the process rather than on the packet.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
