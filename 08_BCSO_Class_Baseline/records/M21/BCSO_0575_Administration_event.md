---
id: BCSO:0575
label: Administration event
module: M21
parent: BCSO:0133
constraints: A02, A05, A13, A26
predicates: P007
links:
  - BCSOR:054 BCSO:0172 | each administration is performed by an agent (nurse, anaesthetist, infusion pump under supervision)
  - BCSOR:060 BCSO:0196 | each administration is recorded in clinical documentation (medication administration record, pump log)
  - BCSOR:059 BCSO:0402 | each administration is governed by the dosing regimen it realizes
  - BCSOR:044 BCSO:0194 | follows: administration follows the order that authorizes it
  - BCSOR:044 BCSO:0576 | precedes: administration precedes and starts the agent disposition process
  - BCSOR:025 BCSO:0579 | administration contributes to exposure, alongside endogenous production and prior doses
---
# BCSO:0575 Administration event

## 1. Identity
ID BCSO:0575, label Administration event, module M21 Pharmacokinetics & Exposure, parent BCSO:0133 Intervention (RC-3.0 Tier 1 addition).
Definition: "Realized act of delivering a specified amount of an agent to a system via a declared route at a recorded time."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A process (an occurrent), specifically a realized act: it happened, at a time, by someone. Parent Intervention (BCSO:0133) fits; an administration event is the atomic delivery step of a pharmacological intervention. [authoring judgment]

## 3. Scope and distinctions
An instance is one delivery with an amount, route and time: a 0.5 mg/kg esmolol bolus over 1 minute at 14:02; the start, rate change or stop of a noradrenaline infusion; one unit of red cells transfused. A continuous infusion is represented as a sequence of rate segments, each an administration event with a start, stop and rate.
- Dosing regimen BCSO:0402 and Order BCSO:0194: what is planned or authorized. Test: did it happen? A regimen exists before any drug is given.
- Dose or intensity BCSO:0141: the specified magnitude; the event records the delivered amount, which may differ.
- Exposure BCSO:0579: what the system's site experiences after disposition; the event is the input.
- Intervention BCSO:0133: the broader process, which may contain many administration events plus monitoring.

## 4. Necessary conditions
- A delivered amount (or rate and duration). Without it there is no kinetic input.
- A declared route. Without it bioavailability and onset are undefined.
- A recorded time (A02). Without it the event cannot drive a kinetic model.
- A realized act. A planned or ordered dose that was not given is not an instance.

## 5. Required attributes
- `agent_ref`, `amount` with quantity kind and unit (or `rate`, `start`, `stop`), `route`, `site` (central or peripheral line), `time`, `performer_ref`, `order_ref`, `regimen_ref`, `device_ref` (pump), `status` (completed, interrupted, infiltrated).

## 6. Connections
- is_a BCSO:0133 Intervention (parent).
- performed by (BCSOR:054) BCSO:0172 Agent: the nurse or anaesthetist who starts the pump.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation: the medication administration record and pump log.
- governed by (BCSOR:059) BCSO:0402 Dosing regimen: the regimen (agent, amount, route, schedule) that the event realizes.
- follows (BCSOR:044) BCSO:0194 Order: no administration without an order, except under a declared emergency policy.
- precedes (BCSOR:044) BCSO:0576 Agent disposition process: delivery starts distribution and elimination.
- contributes to (BCSOR:025) BCSO:0579 Exposure: plasma noradrenaline is the sum of infused and endogenous noradrenaline.
- Incoming: BCSO:0574 Administered agent participates in it.
- Wanted: administered by route (BCSOR:123) BCSO:0587 Administration route, Tier 2.

## 7. Domain profile bindings
HL7 FHIR MedicationAdministration is a clean match in an HL7 FHIR R4 profile: it records a medication actually consumed or administered, with dosage, route, performer and effective time [S3, high]. Route codes in that profile come from SNOMED CT; intravenous route is 47625008 [S4, moderate].

## 8. Physiological exemplar
Noradrenaline for acute hypotension: the label gives an initial infusion of 8 to 12 micrograms per minute, titrated, with a typical maintenance of 2 to 4 micrograms per minute, from a 4 mg in 1000 mL dilution (4 micrograms per mL) [S1, high]. In a 70 kg adult that is about 0.11 to 0.17 then 0.03 to 0.06 microgram/kg/min. [authoring judgment] Each rate change during titration to a MAP of 65 mmHg [S2, high] is a separate administration event.

## 9. Failure and pathophysiology
Delivered and prescribed amounts diverge: infiltration of a peripheral line, an occluded line, a bolus from a flushed carrier line containing vasopressor, a syringe changeover gap, or a programming error. For a short half-life agent like noradrenaline a few minutes of interruption drops exposure to near baseline [S1, high]. The reasoning failure is inferring nonresponse from a prescription when the drug was not delivered (implementation failure, BCSO:0437). [authoring judgment]

## 10. Observables and measurement
Observed from the pump log (rate, volume infused, time stamps, occlusion alarms) and the administration record. Barcode scanning at the bedside links agent, patient and time. Units: micrograms/min or microgram/kg/min, mL/h; the pump records mL/h, and the conversion uses concentration and weight. [authoring judgment]

## 11. Temporal behaviour
Bolus events are effectively instantaneous; infusion events are piecewise-constant segments. Time resolution matters for short half-life agents: with t1/2 of about 2.4 min, a 5-minute timing error is two half-lives [S1, high].

## 12. Clinical reasoning use
Question: what was actually given, when, and by which route? Ignoring the class means kinetic and response reasoning runs on the order rather than the delivery, and nonresponse is blamed on the patient when the line was infiltrated. [authoring judgment]

## 13. Intervention and pharmacological evidence
Central venous administration is conventional for vasopressors, but SSC 2021 suggests starting vasopressors peripherally rather than delaying until central access is secured [Evidence: guideline] [S2, high]. The label directs infusion into a large vein to reduce extravasation risk [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
A timestamped write of a configuration change or an injected input into a running service, logged with actor, payload size and channel. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A bolus event is (D, t_0, route, F) contributing input F·D·δ(t − t_0); an infusion segment is (R, t_start, t_stop) contributing R·1[t_start ≤ t < t_stop]. The total input to the disposition model is u(t) = Σ_i F_i D_i δ(t − t_i) + Σ_j R_j 1_j(t).

## 16. Parameters and ranges
- noradrenaline initial infusion rate | R0_NE | 8 to 12 | microgram/min | [S1, high]
- noradrenaline typical maintenance rate | Rm_NE | 2 to 4 | microgram/min | [S1, high]
- noradrenaline label dilution concentration | C_bag_NE | 4 | microgram/mL | [S1, high]
- IV bioavailability | F_iv | 1 | dimensionless | [S5, high]

## 17. Computational realization
An `AdministrationEvent` in the event store, `{id, agent_ref, amount|rate, unit, route, site, start, stop, performer_ref, order_ref, regimen_ref, device_ref, status}`. RT06 (event-sourced state store) appends it immutably; RT04 (type and unit checker) refuses mixed or missing units and base/salt ambiguity; RT09 (assurance kernel) evaluates P007 ActionAdmissible before the event is executed; RT11 (monitor) uses the delivered record, not the order, to drive exposure estimates and nonresponse checks. [authoring judgment]

## 18. Predicate roles
- P007 ActionAdmissible(a, Z_t): its source basis names BCSO:0133 Intervention, the parent; an administration event is the concrete action a whose Safety, Authority, Preconditions, Resources and HardContraindication terms are checked before delivery. It is bound here because every executed administration passes through P007.
- P017 ReassessmentRequired reads administration events to separate implementation failure (drug not delivered) from nonresponse. [authoring judgment]

## 19. Executable check
`record_administration(event)` refuses an event without route, time or unit, refuses an event with no order or declared emergency exception, refuses future-dated events, and refuses a rate segment whose stop precedes its start.

## 20. Falsifier
If kinetic models driven by the recorded administration events predicted exposure no better than models driven by the prescribed regimen, recording realized delivery would add nothing and the distinction from BCSO:0402 would be idle.

## 21. Competency questions
- What amount of noradrenaline was delivered between two times, and by which route?
- Was the drug actually delivered when nonresponse was declared?
- Which order and regimen does each administration realize, and who performed it?

## 22. Axiom bindings
- A02 State-time binding: every administration carries a time or interval.
- A05 Action is not success: a recorded administration does not entail exposure or response.
- A13 Provenance requirement: performer, device and order are recorded for each delivery.
- A26 Audit reconstructability: the sequence of deliveries can be reconstructed for any decision.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, sections 2 and 12.3.
- S2: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Intensive Care Medicine 47(11):1181 to 1247, doi:10.1007/s00134-021-06506-y.
- S3: HL7 International, FHIR Release 4 (4.0.1), MedicationAdministration resource, hl7.org/fhir/R4/medicationadministration.html.
- S4: SNOMED International, SNOMED CT, concept 47625008 Intravenous route (release to confirm).
- S5: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
Continuous infusions do not fit "a specified amount ... at a recorded time"; this record treats them as rate segments, which the definition should say. Binding P007 here rests on the parent BCSO:0133; P007's source basis does not name this class. Wanted link: BCSOR:123 BCSO:0587 Administration route, Tier 2. A relation "realizes plan" (event realizes regimen) would be more exact than BCSOR:059 governed by.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
