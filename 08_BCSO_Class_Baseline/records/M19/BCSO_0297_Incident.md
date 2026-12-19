---
id: BCSO:0297
label: Incident
module: M19
parent: Event
constraints: A02, A13, A26, A57
predicates: P008
links:
  - BCSOR:060 BCSO:0182 | recorded in: an incident is recorded in the audit trail with times, actors and actions
  - BCSOR:057 BCSO:0177 | escalates to: an incident triggers escalation to incident command or senior authority
  - BCSOR:037 BCSO:0126 | has severity: incidents are graded, from near miss to catastrophic
---
# BCSO:0297 Incident

## 1. Identity
ID BCSO:0297, label Incident, module M19 Safety, Security & Adversarial Systems, RC-3.0 parent Event.
RC-3.0 definition: "A realized event in which a safety invariant, security objective, or governed operational boundary is violated or nearly violated."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An event: a time-bounded occurrence, realized rather than possible. Parent Event fits. Near misses are included by definition, so harm is not required. [authoring judgment]

## 3. Scope and distinctions
An instance names the event, its time (A02), the invariant, objective or boundary violated or nearly violated, and whether harm followed. Transfusion of an ABO-incompatible red cell unit, a wrong-blood-in-tube sample caught at the laboratory (a near miss), and ransomware encrypting the EHR are instances.
- Hazardous state BCSO:0289: a state of raised risk; the incident is the event of violation or near violation that often follows it.
- Hazard BCSO:0288 and Threat BCSO:0290: potentials and models; an incident is realized.
- Adverse effect BCSO:0149 and Complication BCSO:0170: outcomes of an intervention or condition; an incident is defined by a violated invariant or boundary, with or without harm.
- Harm BCSO:0270: an assessment of adverse consequence; many incidents (near misses) have none.
- Precipitating event BCSO:0085: initiates dysfunction in a susceptible system; an incident is defined by violation of a governed rule.

## 4. Necessary conditions
- A realized event with a time.
- A named safety invariant, security objective or governed boundary.
- Violation, or a near violation by a profile-declared criterion. Without the named rule, an adverse event is an outcome, not an incident.

## 5. Required attributes
- `event_time` and `detection_time` (A02), `invariant_or_objective_ref`, `violated` or `near_miss`, `harm` (none, assessed, unknown), `severity`, `reporter`, `evidence[]` with provenance (A13), `containment_ref`, `obligations[]` (investigation, notification), `status`.

## 6. Connections
- is_a Event (release parent, upper level).
- recorded in (BCSOR:060) BCSO:0182 Audit trail: the incident record, linked to the actions and actors around it, reconstructable later (A26).
- escalates to (BCSOR:057) BCSO:0177 Escalation: to the transfusion laboratory and haemovigilance lead, or to the incident commander for a cyber event.
- has severity (BCSOR:037) BCSO:0126 Severity: from no harm through to death, by the profile's scale.
- Incoming: Hazardous state BCSO:0289 precedes it; Adversarial perturbation BCSO:0293 contributes to it; Rollback BCSO:0298 is justified by it.

## 7. Domain profile bindings
Patient safety profile: the WHO International Classification for Patient Safety "patient safety incident", an event or circumstance that could have resulted, or did result, in unnecessary harm to a patient, with "near miss" for an incident that did not reach the patient, is a close match for the clinical reading [S1, high]. Security profile: the NIST SP 800-61 computer security incident is a close match for the security reading [S2, high].

## 8. Physiological exemplar
In the haemorrhage pathway, an ABO-incompatible red cell transfusion is the canonical incident: it violates the invariant that only compatible blood is transfused, can cause acute haemolysis, and is reported to UK haemovigilance every year [S3, moderate]. A wrong-blood-in-tube sample detected before any unit is issued is a near miss of the same invariant [S3, moderate].

## 9. Failure and pathophysiology
Incident reasoning fails by under-reporting (near misses are seldom reported), by blaming the last person in the chain rather than the latent conditions that allowed the event, and by closing an incident when it is contained rather than when its causes are addressed [S4, high] [authoring judgment].

## 10. Observables and measurement
Incident reports, haemovigilance and security logs, and automated detections, each with event and detection times. Rates are usually expressed per activity (for example per units transfused) and depend strongly on reporting culture [S3, moderate].

## 11. Temporal behaviour
An incident has an onset, a detection time that may be much later (latent incidents), a containment phase and a closure. Obligations (investigation, notification) attach to it with deadlines. [authoring judgment]

## 12. Clinical reasoning use
Question: did something just violate, or nearly violate, a rule that protects patients, and what must happen now? The error from ignoring the class is to treat a near miss as no event, losing the learning it carries, or to treat a harmful transfusion reaction as an expected complication. [authoring judgment]

## 13. Intervention and pharmacological evidence
For a suspected acute transfusion reaction, guidelines direct stopping the transfusion, maintaining venous access, assessing the patient, checking patient and unit identity, and reporting to the laboratory and haemovigilance scheme [Evidence: guideline] [S5, moderate].

## 14. Non-biological realization
A security breach of a hospital network; a production outage that breached a service-level objective. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
An incident is a tuple (t_event, t_detect, I, v, h, s) where I is the invariant or objective, v ∈ {violated, near_miss}, h the harm assessment (possibly UNKNOWN), s the severity. Near miss holds when min over the interval of the margin to I, m(t) = d(x(t), ∂I), fell below a profile threshold m_nm without crossing zero. [authoring judgment]

## 16. Parameters and ranges
Not warranted: incident rates and near-miss thresholds depend on the invariant, profile and reporting system and have no transferable values.

## 17. Computational realization
An `Incident` event appended to RT06 (event-sourced state store) and linked in the audit trail. RT11 (monitor) opens the obligations the profile attaches (investigation, notification, containment) with deadlines and escalates on breach (P008). RT12 can replay the decisions and state around the incident. RT05 (semantic validator) refuses to close an incident whose obligations are unresolved. [authoring judgment]

## 18. Predicate roles
- P008 ObligationsResolved: each incident triggers critical obligations; P008 stays FALSE until they are completed, cancelled by authorized policy or superseded with provenance, and deadline violations create escalation events [S6, high]. No release predicate names this class. [authoring judgment]

## 19. Executable check
`incident_valid(i)` refuses an incident with no invariant, objective or boundary reference, no event time, or a harm field silently set to none when unassessed (it must be UNKNOWN). It refuses closure while obligations are open.

## 20. Falsifier
If the event recorded as an incident did not, on review, violate or come within the declared near-miss criterion of any named invariant, objective or boundary, it is not an incident under this definition.

## 21. Competency questions
- Which invariant was violated or nearly violated, when, and with what harm?
- Which obligations does the incident open, and are they resolved?

## 22. Axiom bindings
- A02 State-time binding: event and detection times are required.
- A13 Provenance requirement: incident evidence carries its origin.
- A26 Audit reconstructability: evidence, actions, actors and times around the incident can be reconstructed.
- A57 Hazard primacy: incidents feed back into the hazard identification that high-consequence deployments require.

## 23. Source register
- S1: World Health Organization, 2009, Conceptual Framework for the International Classification for Patient Safety, version 1.1, final technical report (page to confirm).
- S2: Cichonski P, Millar T, Grance T and Scarfone K, National Institute of Standards and Technology, 2012, SP 800-61 Revision 2, Computer Security Incident Handling Guide, definitions; page not verified; verified 2026-12-18.
- S3: Serious Hazards of Transfusion (SHOT) Steering Group, Annual SHOT Report 2023 (published 2024), Chapter 10 Incorrect Blood Component Transfused (IBCT), with the near miss chapter; near miss chapter number and pages not verified; verified 2026-12-18.
- S4: Reason J, 2000, Human error: models and management, BMJ 320(7237):768 to 770.
- S5: Soutar R et al., British Society for Haematology, 2023, Guideline on the investigation and management of acute transfusion reactions, British Journal of Haematology, doi:10.1111/bjh.18789; volume and pages not verified; verified 2026-12-18.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P008.

## 24. Known gaps and limitations
Finding: no relation reads "violates" from an incident to the Safety invariant BCSO:0181 it breaches, which is the defining tie; it is carried as an attribute. "Nearly violated" needs a profile-declared near-miss criterion; the release definition gives none. Source S5's citation details are to be confirmed.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
