---
id: BCSO:0154
label: Escalation criterion
module: M09
parent: Information content entity
constraints: A12, A25
predicates: none
links:
  - BCSOR:057 BCSO:0177 | escalates to: meeting the criterion triggers an escalation process
  - BCSOR:059 BCSO:0179 | governed by: escalation criteria come from protocol or policy
  - BCSOR:032 BCSO:0104 | has uncertainty: inputs to the criterion may be missing or uncertain
  - BCSOR:060 BCSO:0184 | recorded in: each firing and the response are recorded in a decision record
---
# BCSO:0154 Escalation criterion

## 1. Identity
ID BCSO:0154, label Escalation criterion, module M09 Intervention & Treatment Logic, RC-3.0 parent Information content entity.
RC-3.0 definition: "Criterion requiring transfer to a higher-intensity action, authority, resource level, or diagnostic process."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared criterion over state, response or time, with a required escalation target. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a criterion that, when met, requires moving up: an ABC score of 2 or more activating the massive transfusion protocol (resource level); transient or no response to an initial bolus prompting blood and surgical or angiographic control (higher-intensity action); a NEWS2 score of 7 or more prompting an emergency response team (authority); suspected ongoing bleeding prompting CT or exploration (diagnostic process).
- Escalation BCSO:0177: the process of escalating. The criterion is the rule that triggers it.
- Stopping rule BCSO:0153: ends, pauses or changes the current intervention. An escalation criterion moves to more intensity or authority, and the current intervention may continue.
- Decision threshold BCSO:0130: any threshold for action. The escalation criterion is a threshold whose action is transfer upward.
- Deterioration BCSO:0155: the state change that often satisfies the criterion.

## 4. Necessary conditions
- A criterion evaluable from observables, response or time.
- A declared escalation target: higher-intensity action, authority, resource level or diagnostic process.
- A required response time.

## 5. Required attributes
- `criterion` (expression), `inputs[]` with missing-data handling, `escalation_target` (action, authority, resource, diagnostic), `target_ref`, `response_time`, `source` with version, `scope` (population, setting).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- escalates to (BCSOR:057) BCSO:0177 Escalation: activation of the massive transfusion protocol and call to the trauma surgeon.
- governed by (BCSOR:059) BCSO:0179 Policy: the hospital's major haemorrhage and deteriorating-patient policies.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: FAST may not be done yet; heart rate may be blunted.
- recorded in (BCSOR:060) BCSO:0184 Decision record: time met, time escalated, by whom.
- Incoming: Intervention sequence BCSO:0143 has it as a branch point.

## 7. Domain profile bindings
Not warranted: escalation criteria are local or guideline scores and rules, and the neutral class has no single terminology code.

## 8. Physiological exemplar
The ABC score gives one point each for penetrating mechanism, positive FAST, arrival systolic pressure of 90 mmHg or less and arrival heart rate of 120 beats/min or more; a score of 2 or more predicts the need for massive transfusion [S1, moderate]. ATLS classifies response to an initial fluid bolus as rapid, transient or minimal or none; transient and no response indicate ongoing bleeding and the need for blood products and surgical or angiographic control [S2, high]. A shock index of 1 or more marks a group with higher transfusion requirement [S3, moderate].

## 9. Failure and pathophysiology
Escalation criteria fail by missing patients whose signals are blunted (beta-blockade, elderly, phase II bradycardia), by firing late because inputs are missing, or by firing so often that responders stop reacting [S2, high] [authoring judgment]. A falling heart rate must not de-escalate: at roughly 30 percent loss heart rate can fall during phase II decompensation while pressure collapses [S4, moderate]. Missing inputs must not be scored as normal (A12).

## 10. Observables and measurement
Inputs are declared observables: systolic pressure (mmHg), heart rate (beats/min), FAST result, mechanism, response category, lactate (mmol/L), or the aggregate NEWS2 score [S1, moderate] [S2, high] [S5, high].

## 11. Temporal behaviour
Evaluated at arrival and repeatedly; a criterion met at any time triggers escalation within the declared response time. Persistent or worsening scores after an intervention escalate further. [authoring judgment]

## 12. Clinical reasoning use
Question: has this patient crossed a line that requires more resource, more authority or a more definitive action? The error from ignoring the class is staying at the current level of care while the patient deteriorates, the classic failure-to-rescue pattern. [authoring judgment]

## 13. Intervention and pharmacological evidence
The ABC score predicts massive transfusion with a threshold of 2 or more [Evidence: observational] [S1, moderate]. NEWS2 recommends an urgent response at an aggregate score of 5 or more and an emergency response at 7 or more [Evidence: guideline] [S5, high].

## 14. Non-biological realization
An incident severity rule that pages the on-call engineer and then the incident commander when error rate or duration crosses a threshold. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A rule ε = (C, target, Δt) with C a predicate over inputs; escalation required at τ = inf{t : C(x(t)) = TRUE}, completed by τ + Δt. For score-based rules C = [Σ_i w_i·1(x_i in band_i) ≥ k], with missing x_i handled by a declared rule, not by scoring zero.

## 16. Parameters and ranges
- ABC score threshold for massive transfusion | ABC_k | 2 or more | points out of 4 | [S1, moderate]
- ABC systolic pressure item | SBP_ABC | 90 or less | mmHg | [S1, moderate]
- ABC heart rate item | HR_ABC | 120 or more | beats/min | [S1, moderate]
- NEWS2 aggregate for emergency response | NEWS2_em | 7 or more | points | [S5, high]
- shock index marking higher transfusion requirement | SI | 1 or more | dimensionless | [S3, moderate]

## 17. Computational realization
An `EscalationCriterion` evaluated by RT11 (monitor), which raises an escalation obligation with a deadline; RT10 handoff packets carry the triggering state to the receiver (A24); RT09 (assurance kernel) checks that the receiving authority is declared (A25). RT05 (semantic validator) refuses to score a missing input as normal, and refuses to de-escalate on a falling heart rate alone. [authoring judgment]

## 18. Predicate roles
No release predicate names Escalation criterion. P008 ObligationsResolved treats deadline violations as explicit escalation events, and P016 SafeAbstentionRequired requires escalation when evidence or authority is insufficient [S6, high].

## 19. Executable check
`evaluate_escalation(rule, inputs, t)` returns TRUE, FALSE or UNKNOWN. It refuses to score a missing input as normal (returns UNKNOWN and an obligation to obtain it), refuses a rule with no escalation target or response time, and refuses to cancel an escalation because heart rate alone has fallen.

## 20. Falsifier
If patients meeting the declared criterion needed the escalated resource or action no more often than patients not meeting it, the criterion would not be discriminating.

## 21. Competency questions
- Has this patient met any escalation criterion, and to what level must care move?
- Are any inputs missing, and is the criterion therefore UNKNOWN rather than FALSE?
- Who is the receiving authority, and by when must escalation happen?

## 22. Axiom bindings
- A12 Uncertainty explicitness: missing inputs are not scored as normal.
- A25 Authority before mutation: escalation transfers to a declared higher authority or capability.

## 23. Source register
- S1: Nunez TC et al., 2009, Early prediction of massive transfusion in trauma: simple as ABC (assessment of blood consumption)?, Journal of Trauma 66(2):346 to 352.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61); specific page not verified; verified 2026-12-18.
- S3: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S5: Royal College of Physicians, December 2017, National Early Warning Score (NEWS) 2: standardising the assessment of acute-illness severity in the NHS, London: Royal College of Physicians, report of a working party; page not verified; verified 2026-12-18.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P008 and P016.

## 24. Known gaps and limitations
RC-3.0 C086 corrected the typographic artefact "higher- intensity" carried over from RC-2.2 transcription, so the definition quoted here is the repaired text. The definition still merges four escalation targets (action, authority, resource, diagnostic) whose receivers differ; a profile must declare one. The ABC score was derived in a single-centre setting and its threshold should be graded moderate. The hemorrhage case test showed heart rate falls in phase II decompensation, so heart-rate items can stop scoring as the patient worsens; this record forbids de-escalation on heart rate alone.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
