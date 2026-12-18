---
id: BCSO:0514
label: Incident analysis
module: M19
parent: BCSO:0014
constraints: A11, A14, A26, A30
predicates: none
links:
  - BCSOR:020 BCSO:0297 | responds to: the analysis is started by an incident
  - BCSOR:034 BCSO:0114 | updates belief in: the analysis revises hypotheses about the contributing mechanisms
  - BCSOR:112 BCSO:0300 | tests: the analysis tests the safety case's claims against what actually happened
  - BCSOR:105 BCSO:0449 | triggers: findings trigger system changes under change control
  - BCSOR:060 BCSO:0182 | recorded in: the analysis, its evidence, findings and actions are recorded in the audit trail
---
# BCSO:0514 Incident analysis

## 1. Identity
ID BCSO:0514, label Incident analysis, module M19 Safety, Security & Adversarial Systems, parent BCSO:0014 Process.
Definition: "A structured investigation of an incident to identify contributing factors, failed controls and system changes, without presuming individual blame."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
A planned process with inputs (the incident, records, interviews) and outputs (contributing factors, failed controls, recommended changes). Parent BCSO:0014 Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the incident, the method (root cause analysis, London Protocol systems analysis, FRAM), the team, the evidence used, the contributing factors and failed controls found, and the actions. Methods share a systems view: errors arise from latent conditions in the organization as well as from active failures at the sharp end [S1, high] [S2, high].
- Incident BCSO:0297: the event; the analysis is the investigation of it.
- Failure attribution BCSO:0436: diagnoses why one intervention failed in one patient; incident analysis investigates a safety event across people, equipment, tasks and organization.
- Diagnostic revision BCSO:0132: revises a patient diagnosis; incident analysis revises beliefs about a system.
- Human review BCSO:0175: may be part of it; review alone does not identify contributing factors.

## 4. Necessary conditions
- An incident (harm, near miss or unsafe condition).
- A structured method with defined evidence gathering.
- Outputs naming contributing factors and failed or missing controls, not only an individual's act.

## 5. Required attributes
- `incident_ref`, `method`, `team` (independent of the event), `evidence` (records, logs, interviews), `timeline`, `contributing_factors` by category (patient, task, individual, team, environment, organization), `failed_controls`, `actions` with owners and strength, `follow_up` date.

## 6. Connections
- is_a BCSO:0014 Process (parent).
- responds to (BCSOR:020) BCSO:0297 Incident.
- updates belief in (BCSOR:034) BCSO:0114 Mechanism hypothesis: candidate causal chains are revised as evidence comes in (A11).
- tests (BCSOR:112) BCSO:0300 Safety case: an incident is evidence that a safety argument's claims failed somewhere.
- triggers (BCSOR:105) BCSO:0449 Change control plan: recommended system changes.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.

## 7. Domain profile bindings
Not warranted: incident classification schemes exist in patient-safety profiles, but the analysis process itself has no code.

## 8. Physiological exemplar
A patient in septic shock receives a tenth of the intended noradrenaline for 40 minutes because the pump was programmed in microgram/min instead of microgram/kg/min (the implementation failure in BCSO:0437). A London Protocol analysis would look past the nurse's keystroke to contributing factors: a pump library without weight-based limits, mixed dosing units across wards, a handoff without a dose check, and staffing at the time [S2, high] [authoring judgment].

## 9. Failure and pathophysiology
Analyses fail by stopping at the individual ("human error"), by producing weak actions (retraining, reminders) instead of strong ones (forcing functions, standardization), by lacking independence, and by not following up implementation [S3, high] [S4, high].

## 10. Observables and measurement
Time from incident to analysis, independence of the team, proportion of actions classed as strong by the action hierarchy, implementation of actions, and recurrence of similar incidents [S4, high].

## 11. Temporal behaviour
An analysis runs from days to weeks after the incident; its actions take effect over months, and recurrence is checked over a declared horizon [S4, high].

## 12. Clinical reasoning use
Question: what in the system allowed this to happen, and what change would stop it recurring? Blaming individuals without analysis leaves the latent conditions in place for the next person [S1, high].

## 13. Intervention and pharmacological evidence
Guidance recommends ranking actions by strength, preferring forcing functions and standardization (for example dose-error reduction software with hard limits) over education and policy reminders [Evidence: expert consensus] [S4, high]. Evidence that root cause analysis reduces recurrence is limited [Evidence: observational] [S3, high].

## 14. Non-biological realization
A blameless post-mortem of an outage or an agent failure that identifies contributing factors and failed safeguards and feeds policy, guardrail or monitoring changes. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A directed graph G = (V, E) of events and conditions with E the contributory links, from latent conditions through error-producing conditions to the incident; failed controls are barrier nodes on paths to the incident; actions are proposed edits to G [S1, high] [authoring judgment].

## 16. Parameters and ranges
Not warranted: incident analysis has no stable numeric parameters; timeliness and action-strength targets are set by local policy.

## 17. Computational realization
An `IncidentAnalysis` process object: incident reference, method, evidence, timeline, contributing-factor graph, failed controls, actions. RT12 reconstructs the event timeline from the audit trail (P013 ReplayValid); RT11 tracks action implementation as obligations (P008); a change control plan receives proposed changes. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. P013 ReplayValid is what makes the timeline reconstructable; actions become obligations under P008 ObligationsResolved. [authoring judgment]

## 19. Executable check
`incident_analysis(incident)` refuses to close an analysis that names only an individual's act without system factors, refuses closure with actions lacking owners or follow-up, and refuses a timeline that cannot be reconstructed from the audit trail.

## 20. Falsifier
If incidents analysed by this structured method recurred as often as those not analysed, after implementation of strong actions, the claim that analysis produces effective system changes would be wrong for that setting.

## 21. Competency questions
- Which contributing factors and failed controls led to this incident?
- Are the proposed actions strong enough to prevent recurrence?
- Which safety case claims did the incident show to be false?

## 22. Axiom bindings
- A11 Differential preservation: competing causal accounts remain open until evidence excludes them.
- A14 Causal-claim burden: each contributing factor names the causal model used.
- A26 Audit reconstructability: the analysis depends on reconstructing evidence, actions and actors.
- A30 Counterexample obligation: an incident is a counterexample to the safety case.

## 23. Source register
- S1: Reason J, 2000, Human error: models and management, BMJ 320(7237):768 to 770, doi:10.1136/bmj.320.7237.768.
- S2: Vincent C, Taylor-Adams S and Stanhope N, 1998, Framework for analysing risk and safety in clinical medicine, BMJ 316(7138):1154 to 1157, doi:10.1136/bmj.316.7138.1154.
- S3: Peerally MF, Carr S, Waring J and Dixon-Woods M, 2017, The problem with root cause analysis, BMJ Quality and Safety 26(5):417 to 422, doi:10.1136/bmjqs-2016-005511.
- S4: National Patient Safety Foundation, 2015, RCA2: Improving Root Cause Analyses and Actions to Prevent Harm, NPSF, Boston; page to confirm.

## 24. Known gaps and limitations
Release finding: the definition's "without presuming individual blame" is a norm of method; a profile should allow accountability findings (BCSO:0443 Accountability) where reckless conduct is found, kept separate from system learning. The why_needed names RCA, the London Protocol and FRAM; FRAM analyses everyday performance variability rather than causes, and fits less well. Relation wished for: "investigates" from an analysis to the incident, more specific than responds to.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
