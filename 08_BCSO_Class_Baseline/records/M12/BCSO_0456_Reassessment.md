---
id: BCSO:0456
label: Reassessment
module: M12
parent: BCSO:0187
constraints: A05, A11, A20, A46
predicates: P017
links:
  - BCSOR:044 BCSO:0133 | follows: a reassessment follows an intervention or a declared interval
  - BCSOR:045 BCSO:0187 | a reassessment presupposes a completed earlier assessment that fixed the baseline it compares against
  - BCSOR:074 BCSO:0016 | the reassessment observes the current system state
  - BCSOR:104 BCSO:0148 | assesses: it judges the observed response against baseline and the expected response
  - BCSOR:093 BCSO:0273 | it applies a decision rule that maps the comparison to continue, modify, escalate or stop
  - BCSOR:034 BCSO:0115 | nonresponse or unexpected response found at reassessment updates belief in the maintained differential
  - BCSOR:036 BCSO:0437 | it can identify implementation failure (intervention not delivered as intended) before the mechanism is blamed
  - BCSOR:105 BCSO:0177 | triggers: a reassessment showing nonresponse or deterioration triggers escalation
  - BCSOR:106 BCSO:0446 | a completed reassessment discharges the reassessment obligation that a trigger created
  - BCSOR:059 BCSO:0406 | its timing and variables are set by the monitoring plan
---
# BCSO:0456 Reassessment

## 1. Identity
ID BCSO:0456, label Reassessment, module M12 Healthcare Lifecycle, RC-3.0 parent BCSO:0187 Assessment. Tier 1.
Definition (RC-3.0 additions): "An assessment repeated after an intervention or interval that compares current state with baseline and expected response to decide continue, modify, escalate or stop."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, an assessment distinguished by its position (after an intervention or interval) and its output (a four-way decision). Parent Assessment fits. It is the Evaluate step of the nursing process and the Check and Act steps of a plan-do-check-act cycle. [authoring judgment]

## 3. Scope and distinctions
An instance names the prior assessment (baseline), the intervention or interval since, the expected response, the observed state, and the decision. Example: after a 1 L crystalloid bolus in a hypotensive trauma patient, pressure and heart rate are rechecked and the response classed as rapid, transient or minimal [S1, moderate].
- Assessment BCSO:0187 (parent): may be a first look with no baseline or expected response.
- Observed response BCSO:0148: the data; reassessment is the comparison and decision.
- Monitoring plan BCSO:0406: specifies when and what; reassessment is the act.
- Diagnostic revision BCSO:0132: may follow a reassessment that reopens the differential; it is a change of belief, not a look at the patient.
- Triage BCSO:0380: a sorting assessment at entry, usually without an intervention to evaluate.

## 4. Necessary conditions
- A prior assessment fixing a baseline. Without it there is nothing to compare.
- An intervention or declared interval since then.
- An expected response or target. Without it, change cannot be judged as response or nonresponse.
- A decision output among continue, modify, escalate, stop. An observation with no decision is monitoring, not reassessment.

## 5. Required attributes
- `prior_assessment_ref`, `baseline_ref`, `intervention_ref` or `interval`, `expected_response_ref`, `observations[]` with times, `comparison` (per variable), `response_class` (response, partial, none, adverse, paradoxical, outside window), `decision` (continue, modify, escalate, stop), `implementation_check` (was the intervention delivered), `time` (A02).

## 6. Connections
- is_a BCSO:0187 Assessment (RC-3.0 parent).
- follows (BCSOR:044) BCSO:0133 Intervention: the bolus, transfusion or vasopressor titration being evaluated.
- requires prior completion of (BCSOR:045) BCSO:0187 Assessment: the primary survey that fixed the baseline.
- observes (BCSOR:074) BCSO:0016 System state: perfusion, pressure, lactate, mental status now.
- assesses (BCSOR:104) BCSO:0148 Observed response: the change since baseline, against Expected response BCSO:0147.
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule: for example, a transient response to fluid means ongoing bleeding and a need for haemorrhage control.
- updates belief in (BCSOR:034) BCSO:0115 Differential set: nonresponse in presumed hypovolaemia raises tension pneumothorax, tamponade or neurogenic shock.
- diagnoses (BCSOR:036) BCSO:0437 Implementation failure: the infusion line was tissued, or the noradrenaline pump was not running.
- triggers (BCSOR:105) BCSO:0177 Escalation: to surgery, interventional radiology or intensive care.
- satisfies (BCSOR:106) BCSO:0446 Obligation: closes the reassessment obligation that nonresponse or a monitoring plan created.
- governed by (BCSOR:059) BCSO:0406 Monitoring plan: for example capillary refill every 30 minutes, lactate every 2 hours.

## 7. Domain profile bindings
Not warranted: terminologies code the specific observations and procedures, and "reassessment" as a coded event varies between local systems with no clean shared concept for this class.

## 8. Physiological exemplar
Haemorrhage: after the initial crystalloid bolus, a rapid response suggests limited loss that has stopped; a transient response suggests ongoing bleeding; minimal or no response calls for immediate haemorrhage control [S1, moderate]. Septic shock: noradrenaline is titrated to a mean arterial pressure of 65 mmHg and the effect is reassessed against that target [S2, high]; lactate is remeasured when the initial value is above 2 mmol/L [S3, high]. A patient on chronic metoprolol may not raise heart rate in compensation, so falling heart rate cannot be read as response; reassessment must use several channels [authoring judgment].

## 9. Failure and pathophysiology
Reassessment fails by not happening (open obligation lost), by comparing with the wrong baseline, by reading a proxy (a pressure held by vasopressor) as recovery, by blaming the mechanism when the intervention was never delivered, and by closing the differential too early (A11). The heart rate lesson applies: a falling heart rate at about 30 percent blood loss is phase II decompensation, not recovery. [authoring judgment]

## 10. Observables and measurement
Mean arterial pressure (mmHg), heart rate (beats/min), shock index (dimensionless), capillary refill time (seconds), lactate (mmol/L), urine output (mL/kg/h), mental status, cardiac output change on passive leg raise (percent) [S2, high] [S4, high] [S5, moderate]. Each is compared with its baseline and with the expected response and window.

## 11. Temporal behaviour
Timed to the intervention's expected latency: minutes after a fluid bolus or vasopressor change, about every 30 minutes for capillary refill and every 2 hours for lactate in one resuscitation protocol [S4, high]; daily for antimicrobial de-escalation [S2, high]. A response outside the expected window is itself a trigger for P017.

## 12. Clinical reasoning use
Question: did it work, as expected and in time, and what now? Ignoring the class leaves treatment open-loop: fluid continues in a non-responder, or noradrenaline is escalated to hold pressure while bleeding continues. [authoring judgment]

## 13. Intervention and pharmacological evidence
In septic shock, resuscitation targeting capillary refill time (reassessed every 30 minutes) compared with lactate (every 2 hours) did not significantly reduce 28-day mortality (34.9 versus 43.4 percent) [Evidence: RCT] [S4, high]. Lactate-guided resuscitation with measurement every 2 hours for 8 hours reduced hospital mortality after adjustment in one trial [Evidence: RCT] [S6, moderate]. Passive leg raising predicts fluid responsiveness with high accuracy when read as a change in cardiac output [Evidence: observational] [S5, moderate].

## 14. Non-biological realization
The check step of an agent's plan-act-check loop: after an action, the agent compares the environment state with its baseline and the predicted effect, then continues, revises, escalates to a human, or stops. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Given baseline x_0, observed x_t, expected trajectory x̂(t) with tolerance band ε and window [t_min, t_max]: response class r = f(x_t − x_0, x_t − x̂(t), t). Decision d = g(r, delivered) ∈ {continue, modify, escalate, stop}, where delivered ∈ {TRUE, FALSE, UNKNOWN} gates whether nonresponse may be attributed to the mechanism.

## 16. Parameters and ranges
- mean arterial pressure target in septic shock on vasopressors | MAP_target | 65 | mmHg | [S2, high]
- initial lactate above which remeasurement is due | L_trig | 2 | mmol/L | [S3, high]
- capillary refill reassessment interval in ANDROMEDA-SHOCK | Δt_CRT | 30 | minutes | [S4, high]
- capillary refill target in ANDROMEDA-SHOCK | CRT_target | 3 or less | seconds | [S4, high]
- lactate reassessment interval in ANDROMEDA-SHOCK lactate arm | Δt_lac | 2 | hours | [S4, high]
- cardiac output rise on passive leg raise indicating fluid responsiveness | ΔCO_PLR | about 10 | percent | [S5, moderate]
- initial crystalloid bolus for an adult in haemorrhagic shock | V_bolus | 1 | L | [S1, moderate]

## 17. Computational realization
A `Reassessment` event linked to its prior assessment, intervention, expected response and decision. RT11 (monitor) schedules it from the monitoring plan and opens an obligation when it is due; RT07 (reasoning engine) evaluates P017 on the result and reopens the differential; RT05 (semantic validator) refuses a reassessment with no baseline or expected response; RT08 (planner) acts on the decision. Delivery of the intervention is checked before nonresponse is attributed to the mechanism. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): reassessment is both the input and the output. The reassessment produces the response class and timing that P017 reads (nonresponse, adverse, paradoxical, outside window, implementation failure), and when P017 fires it requires a further reassessment and reopens the differential. P017 names Nonresponse BCSO:0150, Mechanism hypothesis BCSO:0114 and Implementation failure BCSO:0437 in its source basis, not this class [S7, high].
- P008 ObligationsResolved: a completed reassessment discharges a reassessment obligation [S7, high].

## 19. Executable check
`reassess(prior, intervention, observed, expected)` refuses to run without a baseline or expected response, refuses to classify nonresponse as mechanism failure when delivery is FALSE or UNKNOWN (it returns implementation failure or UNKNOWN instead), refuses a falling heart rate alone as evidence of response, and refuses a decision outside continue, modify, escalate, stop.

## 20. Falsifier
If patients whose treatment was reassessed on this schedule and decision rule had no earlier detection of nonresponse or ongoing bleeding than patients managed without structured reassessment, the class would not be adding a working feedback step.

## 21. Competency questions
- Compared with baseline and the expected response, did the intervention work in the expected window?
- Was the intervention actually delivered before nonresponse is blamed on the mechanism?
- What is the decision now: continue, modify, escalate or stop?

## 22. Axiom bindings
- A05 Action is not success: giving the intervention does not show it worked; reassessment checks.
- A11 Differential preservation: unexpected response reopens competing hypotheses.
- A20 Nonresponse reassessment: adequate exposure followed by nonresponse creates the obligation this class discharges.
- A46 Outcome realization distinction: expected response, observed response and the reassessment's judgment are distinct objects.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, chapter 3 Shock, initial fluid therapy and patterns of response (page to confirm).
- S2: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Levy MM, Evans LE and Rhodes A, 2018, The Surviving Sepsis Campaign Bundle: 2018 update, Critical Care Medicine 46(6):997 to 1000.
- S4: Hernández G et al., 2019, Effect of a resuscitation strategy targeting peripheral perfusion status vs serum lactate levels on 28-day mortality among patients with septic shock: the ANDROMEDA-SHOCK randomized clinical trial, JAMA 321(7):654 to 664.
- S5: Monnet X, Marik P and Teboul JL, 2016, Passive leg raising for predicting fluid responsiveness: a systematic review and meta-analysis, Intensive Care Medicine 42(12):1935 to 1947.
- S6: Jansen TC et al., 2010, Early lactate-guided therapy in intensive care unit patients: a multicenter, open-label, randomized controlled trial, American Journal of Respiratory and Critical Care Medicine 182(6):752 to 761.
- S7: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P008, P017.

## 24. Known gaps and limitations
P017 ReassessmentRequired does not name this class in its source basis although it is the class P017 calls for; adding BCSO:0456 to P017's source basis would make the binding checkable. The definition lists only four decisions; "reopen the differential" (P017) is an outcome of the comparison that the definition does not mention. No relation states "compared against baseline"; the link to Baseline state BCSO:0462 is held as an attribute. Wished relation: "compared against / comparator for" (reassessment to baseline state). ATLS response categories are qualitative and their thresholds vary.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0: coherent specification only.
