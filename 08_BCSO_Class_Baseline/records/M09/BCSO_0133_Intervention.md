---
id: BCSO:0133
label: Intervention
module: M09
parent: Process
constraints: A05, A16, A17, A18, A21, A25, A32, A36
predicates: P007, P018
links:
  - BCSOR:039 BCSO:0139 | targets: an intervention is aimed at a declared intervention target
  - BCSOR:040 BCSO:0140 | justified by: an intervention carries an explicit rationale
  - BCSOR:041 BCSO:0144 | requires precondition: an intervention is executable only when its mandatory preconditions hold
  - BCSOR:042 BCSO:0145 | contraindicated by: an active contraindication blocks or raises the threshold for the intervention
  - BCSOR:046 BCSO:0147 | expected to produce: an intervention has a predicted measurable response
  - BCSOR:053 BCSO:0174 | authorized by: a consequence-bearing intervention needs a declared authority
  - BCSOR:098 BCSO:0288 | has hazard: every intervention carries recognized hazards that must be monitored
  - BCSOR:018 BCSO:0153 | constrained by: a stopping rule bounds how long and under what response the intervention continues
---
# BCSO:0133 Intervention

## 1. Identity
ID BCSO:0133, label Intervention, module M09 Intervention & Treatment Logic, RC-3.0 parent Process.
RC-3.0 definition: "A deliberate action intended to change system state, mechanism, risk, function, or future trajectory."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: a deliberate, intended action carried out by an agent, distinguished from other processes by its intent and by the governance it needs. Parent Process fits. The intent is carried by information (target, rationale, expected response) attached to the action, not by the action itself. [authoring judgment]

## 3. Scope and distinctions
An instance is one deliberate action with a declared target and intent: giving 1 g of tranexamic acid, transfusing a unit of red cells, laparotomy for haemorrhage control, a passive leg raise as a probe.
- Control action BCSO:0033: any action selected by a controller, including internal reflexes. An intervention is deliberate and is chosen by an agent outside the regulated loop; baroreflex vasoconstriction is a control action, not an intervention.
- Perturbation BCSO:0061: any disturbance. A transfusion perturbs the state, but the intervention record carries its intent, target and expected response; a perturbation needs none.
- Care plan BCSO:0193 and Order BCSO:0194: information that specifies or requests an intervention. The intervention is the action carried out.
- Subclasses by intent: Preventive BCSO:0134, Corrective BCSO:0135, Supportive BCSO:0136, Diagnostic BCSO:0137, Palliative BCSO:0138. One action can carry more than one intent; the record declares the primary one.

## 4. Necessary conditions
- Deliberate: chosen by an agent. Remove the choice and the action is a reflex or an accident.
- Intended change: a declared target among state, mechanism, risk, function or trajectory. Remove the intent and it is a perturbation.
- An action actually carried out, or scheduled to be, at a time. A plan never acted on is a specification, not an instance.

## 5. Required attributes
- `id`, `primary_intent` (preventive, corrective, supportive, diagnostic, palliative), `target_ref` (BCSO:0139), `rationale_ref` (BCSO:0140), `dose_or_intensity` (BCSO:0141), `duration` (BCSO:0142), `preconditions[]`, `contraindications_checked[]`, `expected_response_ref` with monitoring criterion (A16), `harm_monitoring[]` (A21), `stopping_rules[]`, `authority_ref`, `performed_by`, `start_time`, `end_time` (A02), `reversibility` (A36).

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- targets (BCSOR:039) BCSO:0139 Intervention target: transfusion targets the circulating volume and oxygen-carrying deficit; surgical control targets the bleeding vessel.
- justified by (BCSOR:040) BCSO:0140 Intervention rationale: the mechanism and evidence that link the action to its target.
- requires precondition (BCSOR:041) BCSO:0144 Precondition: tranexamic acid requires time from injury within 3 hours.
- contraindicated by (BCSOR:042) BCSO:0145 Contraindication: permissive hypotension is contraindicated in severe traumatic brain injury.
- expected to produce (BCSOR:046) BCSO:0147 Expected response: a rise in pressure and fall in shock index after a blood bolus.
- authorized by (BCSOR:053) BCSO:0174 Authority: massive transfusion protocol activation by the trauma team leader.
- has hazard (BCSOR:098) BCSO:0288 Hazard: transfusion reactions, dilutional coagulopathy, hypocalcaemia from citrate.
- constrained by (BCSOR:018) BCSO:0153 Stopping rule: stop for a suspected acute transfusion reaction.
- Incoming: Tolerance BCSO:0076 responds to it; Intervention sequence BCSO:0143 has it as a part.

## 7. Domain profile bindings
Not warranted: Intervention is the neutral parent of every action kind, and clinical profiles code specific procedures and drugs, not the generic class.

## 8. Physiological exemplar
In a patient with class III haemorrhage (31 to 40 percent loss, hypotension, tachycardia) [S1, high], the trauma team gives blood products, tranexamic acid and arranges surgical haemorrhage control. Each is a separate intervention with its own target: tranexamic acid targets fibrinolysis, blood products target the volume and coagulation-factor deficit, surgery targets the bleeding source [S1, high] [S2, moderate].

## 9. Failure and pathophysiology
Interventions fail by wrong target (treating the pressure number rather than the bleeding), wrong intensity (large crystalloid volumes diluting clotting factors), wrong time (tranexamic acid after 3 hours) or unmonitored harm [S2, moderate] [S3, moderate]. A reasoning failure is to read an action as success (A05): a transfusion given is not a circulation restored. A second is to read a falling heart rate after treatment as recovery; at roughly 30 percent loss heart rate can fall during phase II decompensation while pressure collapses [S4, moderate].

## 10. Observables and measurement
The action itself is documented (drug, dose, route, time, performer); its effect is read through its expected-response observables, such as blood pressure (mmHg), shock index (dimensionless), lactate (mmol/L) and urine output (mL/kg/h), never through the fact of administration [S1, high] [S5, moderate].

## 11. Temporal behaviour
Each intervention has a start, a duration and a latency to effect: seconds for vasopressors, minutes for a blood bolus, hours for tranexamic acid's effect on bleeding death [S3, moderate] [authoring judgment]. Effects may outlast the action (a closed vessel) or end with it (a pressor infusion).

## 12. Clinical reasoning use
Question: what is this action meant to change, why, how will we know it worked, and what would make us stop? The error from ignoring the class is action without a declared target or expected response, which cannot be judged as working or failing (A16). [authoring judgment]

## 13. Intervention and pharmacological evidence
In bleeding trauma patients, tranexamic acid given within 8 hours reduced all-cause mortality (14.5 versus 16.0 percent) without an increase in vascular occlusive events [Evidence: RCT] [S3, high]. Delayed fluid resuscitation until operative control improved survival in hypotensive penetrating torso injury [Evidence: RCT] [S6, moderate]. These are cited here as instances of the class; the specific claims belong to the subclass and target records.

## 14. Non-biological realization
A change deployed to a production system to fix an incident (patch, configuration rollback, traffic shift), with a change ticket that states target, rationale, expected effect and rollback condition. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
An intervention is a tuple a = (target, intent, u(t), t_start, t_end, rationale, E[Δy], C_stop), where u(t) is the dose or intensity profile, E[Δy] the expected change in monitored variables, and C_stop the stopping conditions. Its effect is modelled as an input to the system dynamics x(t+1) = f(x(t), u(t), d(t)). Executability is the predicate ActionAdmissible(a, Z_t) [S7, high].

## 16. Parameters and ranges
- tranexamic acid loading dose, adult trauma | D_TXA_load | 1 | g over 10 min | [S2, moderate]
- tranexamic acid maintenance dose, adult trauma | D_TXA_maint | 1 | g over 8 h | [S2, moderate]
- time window for tranexamic acid in trauma | t_TXA_max | 3 | h from injury | [S2, moderate]

## 17. Computational realization
An `Intervention` event in RT06 (event-sourced state store), linked to target, rationale, expected response and stopping rules. RT08 (planner) proposes interventions; RT09 (assurance kernel) evaluates P007 ActionAdmissible and P018 MechanismMatched before anything consequence-bearing proceeds; RT10 executes or recommends; RT11 (monitor) watches benefit and harm observables concurrently and raises a reassessment obligation on nonresponse (P017). An intervention without a target, rationale, expected response and monitoring criterion is stored as a proposal only. [authoring judgment]

## 18. Predicate roles
- P007 ActionAdmissible(a, Z_t): the intervention is the action argument a; the predicate's release source names BCSO:0133. Safety, Authority, Preconditions, Resources and NOT HardContraindication are evaluated on it, and UNKNOWN does not authorize action [S7, high].
- P018 MechanismMatched(intervention, hypothesis, Profile): the intervention is the first argument; its target and rationale must link to a maintained mechanism hypothesis. The predicate's release source names BCSO:0133 [S7, high].
- P017 ReassessmentRequired takes the intervention's observed response as input [S7, high].

## 19. Executable check
`admissible(intervention, state)` returns TRUE, FALSE or UNKNOWN. It refuses an intervention with no target or no expected response and monitoring criterion (A16); refuses execution when a mandatory precondition is unsatisfied or unknown (A17); refuses when a hard contraindication is active without an authorized exception (A18); refuses a consequence-bearing action with no authority (A25); and refuses to mark an intervention successful because it was administered (A05).

## 20. Falsifier
If interventions recorded with target, rationale, expected response and stopping rule were judged working or failing no more accurately, or no sooner, than interventions recorded as bare actions, the required structure would not be doing its job.

## 21. Competency questions
- What is this intervention meant to change, and what response is expected by when?
- Is it admissible now: preconditions met, no active hard contraindication, authority present?
- What harm is being monitored alongside benefit, and what would stop it?

## 22. Axiom bindings
- A05 Action is not success: giving an intervention does not entail that it worked.
- A16 Intervention rationale: a mechanism-targeted intervention references target, rationale, expected response and monitoring criterion.
- A17 Precondition enforcement: not executable while a mandatory precondition is unsatisfied.
- A18 Contraindication precedence: an active hard contraindication blocks it unless an authorized exception applies.
- A21 Adverse response monitoring: benefit and harm are monitored together.
- A25 Authority before mutation: consequence-bearing interventions are gated by authority.
- A32 Safety priority: safety and prohibitions dominate performance goals in choosing interventions.
- A36 Reversibility awareness: irreversible interventions (surgery, amputation) need higher evidence and authority thresholds.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61); specific page not verified; verified 2026-12-18.
- S2: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S3: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S5: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S6: Bickell WH et al., 1994, Immediate versus delayed fluid resuscitation for hypotensive patients with penetrating torso injuries, New England Journal of Medicine 331(17):1105 to 1109.
- S7: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007, P017, P018.

## 24. Known gaps and limitations
The release definition requires deliberateness but does not say whose: it does not separate an intervention by an external agent from a deliberate action by the system on itself (a patient choosing to lie down). This record treats the agent as outside the regulated loop, which is authoring judgment. The intent-based subclasses overlap; one action can be corrective and supportive, and the RC-2.2 core, carried into RC-3.0 gives no rule for multiple intent, so the record requires a declared primary intent. Finding for the RC-2.2 core, carried into RC-3.0: P007's source basis names this class, but its Preconditions and HardContraindication terms rest on BCSO:0144 and BCSO:0145, which P007 does not name.
Source check 2026-12-18: class III haemorrhage corrected from 30 to 40 percent to 31 to 40 percent blood volume loss, per ATLS 10th edition (S1); the latency claim no longer cites ATLS, which does not state it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
