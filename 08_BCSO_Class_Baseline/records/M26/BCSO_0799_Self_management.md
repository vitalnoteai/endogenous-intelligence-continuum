---
id: BCSO:0799
label: Self-management
module: M26
parent: BCSO:0133
constraints: A16, A21, A25, A33
predicates: none
links:
  - BCSOR:054 BCSO:0172 | performed by the managed system itself, as agent of its own care
  - BCSOR:059 BCSO:0193 | governed by a care plan shared with clinicians that sets targets, adjustment rules and limits
  - BCSOR:002 BCSO:0237 | has process: self-monitoring measurements (capillary glucose, INR, peak flow, weight)
  - BCSOR:002 BCSO:0401 | has process: regimen adjustment within the agreed rules
  - BCSOR:039 BCSO:0188 | targets the chronic condition being managed
  - BCSOR:117 BCSO:0400 | has quality: adherence to the agreed regimen and plan
  - BCSOR:057 BCSO:0177 | escalates to clinical review when values fall outside plan limits
---
# BCSO:0799 Self-management

## 1. Identity
ID BCSO:0799, label Self-management, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0133 Intervention. Tier 2.
Definition (RC-3.0 additions): "A process in which a system monitors its own state and adjusts its behavior or regimen to manage a condition, within a plan shared with other agents."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process: a closed control loop in which the managed system is sensor, estimator and controller for part of its own care. Parent Intervention fits for the adjustments; the monitoring part is an observation process, and the performer is the patient rather than a clinician. [authoring judgment]

## 3. Scope and distinctions
An instance names the condition, the self-monitored variables, the adjustment rules and limits, the shared plan, and the escalation criteria. Examples: a person with type 1 diabetes adjusting insulin to carbohydrate intake and glucose readings; self-testing and dose adjustment of warfarin by INR; an asthma action plan with step-up of inhaled steroid.
- Adherence BCSO:0400: following a regimen as given; self-management changes the regimen within rules.
- Homeostatic regulation BCSO:0039: automatic physiological control; self-management is deliberate and plan-governed.
- Behavioral intervention BCSO:0412: an intervention delivered to change behaviour; self-management education is one, self-management itself is what the person then does.
- Dose adjustment BCSO:0401: a clinician-led regimen change; within self-management the same act is performed by the patient under delegated rules.

## 4. Necessary conditions
- The managed system observes its own state.
- It adjusts behaviour or regimen in response.
- A plan shared with other agents sets the targets and limits. Without the shared plan it is unsupervised self-treatment.

## 5. Required attributes
- `condition_ref`, `monitored_variables[]` with targets, `adjustment_rules[]` and limits, `care_plan_ref`, `escalation_criteria`, `supervising_agent_ref`, `training_status`, `review_interval`, `time` (A02).

## 6. Connections
- is_a BCSO:0133 Intervention (RC-3.0 parent).
- performed by (BCSOR:054) BCSO:0172 Agent: the person with the condition.
- governed by (BCSOR:059) BCSO:0193 Care plan: INR target range and dosing table agreed with the anticoagulation clinic.
- has process (BCSOR:002) BCSO:0237 Measurement act: a point-of-care INR test at home.
- has process (BCSOR:002) BCSO:0401 Dose adjustment: increasing or decreasing the weekly warfarin dose by the table.
- targets (BCSOR:039) BCSO:0188 Clinical condition: atrial fibrillation needing anticoagulation, or type 1 diabetes.
- has quality (BCSOR:117) BCSO:0400 Adherence: to testing schedule and plan.
- escalates to (BCSOR:057) BCSO:0177 Escalation: INR above the plan's limit or bleeding prompts contact with the clinic.

## 7. Domain profile bindings
Not warranted: self-management is a care arrangement rather than a coded procedure, and terminologies code its components (education, self-monitoring device use) separately.

## 8. Physiological exemplar
Anticoagulation with warfarin sits on the haemorrhage exemplar's edge: too little allows thrombosis, too much causes bleeding. Most indications target an INR of 2.5 (range 2.0 to 3.0) [S5, high]. Patients who self-monitor INR, or self-monitor and self-adjust dose, had fewer thromboembolic events and lower mortality than with usual care, without more major bleeding, in a meta-analysis of trials [S2, moderate].

## 9. Failure and pathophysiology
Failures: measurement error (device, technique), wrong adjustment (rules misapplied, intercurrent illness or interacting drugs not accounted for), missed escalation, and burnout or treatment burden that erodes adherence over time [S1, moderate]. Reasoning failure: treating the patient's numbers as clinic-quality measurements without device and technique checks. [authoring judgment]

## 10. Observables and measurement
Time in therapeutic range for INR, HbA1c and hypoglycaemia frequency for diabetes, adherence to monitoring schedule, self-efficacy scores, escalation calls and outcome events [S1, moderate] [S2, moderate].

## 11. Temporal behaviour
Continuous between encounters, with daily or weekly cycles; skills are learned over weeks (structured education) and may decay without reinforcement [S3, moderate]. [authoring judgment]

## 12. Clinical reasoning use
Question: what has this person observed and changed since the last encounter, and was it within the plan? Ignoring the class treats the clinic visit as the only control step, missing that most adjustment happens between encounters [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Self-monitoring and self-management of oral anticoagulation reduced thromboembolic events and mortality compared with usual care [Evidence: RCT] [S2, moderate]. Structured education in flexible intensive insulin management (DAFNE) improved glycaemic control and quality of life in type 1 diabetes [Evidence: RCT] [S3, moderate]. Self-management programmes act partly by increasing self-efficacy [Evidence: expert consensus] [S1, moderate] [S4, moderate].

## 14. Non-biological realization
Autonomous self-monitoring and self-adjustment by an agent under an operator-agreed plan: an autoscaling service adjusts capacity within limits set by its operators and pages them when limits are hit; an agent adjusts its own retrieval budget within a policy. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A delegated control loop: y_k = measured state at step k; u_k = π(y_k, plan) with π the agreed adjustment rule and u_k bounded by [u_min, u_max]; escalate when y_k ∉ [y_low, y_high] or |u_k| would exceed bounds. Performance: time in range TIR = fraction of time y ∈ target range.

## 16. Parameters and ranges
- warfarin INR target for most indications | INR_target_warfarin | 2.5 (range 2.0 to 3.0) | ratio (INR) | [S5, high]
- time in therapeutic range | TIR | fraction of time with y in target range | proportion | [S5, moderate]

## 17. Computational realization
A `SelfManagementLoop` with monitored variables, delegated rules, bounds and escalation criteria. RT09 (assurance kernel) enforces bounds on self-adjustment and escalation; RT05 (semantic validator) refuses an adjustment outside the plan's rules; RT06 (event-sourced state store) records each self-made change and the delegated authority it used, in-plan changes only (A25); RT11 (monitor) watches for out-of-range values. [authoring judgment]

## 18. Predicate roles
No predicate names Self-management. Each self-adjustment is an action that P007 ActionAdmissible checks against delegated authority and plan limits, and a value outside the expected range triggers P017 ReassessmentRequired [S6, high]. [authoring judgment]

## 19. Executable check
`validate_self_management(x)` refuses an instance with no shared plan or escalation criteria, refuses an adjustment outside the plan's bounds as an in-plan action, and refuses self-measured values without device or method provenance in a high-consequence decision.

## 20. Falsifier
If patients with trained self-management had no better or worse control and outcomes than matched patients receiving only clinic-based management, the class's claimed effect would be absent for that condition.

## 21. Competency questions
- What did this person measure and change since the last encounter, and was it within the plan?
- Which values or events should have triggered escalation?
- Does this person hold delegated authority for this adjustment?

## 22. Axiom bindings
- A16 Intervention rationale: each self-adjustment references the target and rule it follows.
- A21 Adverse response monitoring: self-monitoring watches harm (bleeding, hypoglycaemia) as well as benefit.
- A25 Authority before mutation: the patient's authority to change a regimen is delegated and bounded by the plan.
- A33 No hidden semantic mutation: self-made changes are recorded so clinicians see them.

## 23. Source register
- S1: Lorig KR and Holman HR, 2003, Self-management education: history, definition, outcomes, and mechanisms, Annals of Behavioral Medicine 26(1):1 to 7.
- S2: Heneghan C et al., 2006, Self-monitoring of oral anticoagulation: a systematic review and meta-analysis, Lancet 367(9508):404 to 411.
- S3: DAFNE Study Group, 2002, Training in flexible, intensive insulin management to enable dietary freedom in people with type 1 diabetes: dose adjustment for normal eating (DAFNE) randomised controlled trial, BMJ 325(7367):746.
- S4: Barlow J, Wright C, Sheasby J, Turner A and Hainsworth J, 2002, Self-management approaches for people with chronic conditions: a review, Patient Education and Counseling 48(2):177 to 187.
- S5: Keeling D, Baglin T, Tait C et al., 2011, Guidelines on oral anticoagulation with warfarin, fourth edition, British Journal of Haematology 154(3):311 to 324.
- S6: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P017.

## 24. Known gaps and limitations
Release finding: the parent Intervention treats self-management as something done to a system; the definition describes a process done by the system on itself, with monitoring as a large part. A parent "Control process" or a dual typing would be closer. No relation expresses delegated authority (authorized by BCSOR:053 points at the authorizing agent, not at the delegation scope); wished relation: "delegated by / delegates to". Time in therapeutic range in field 16 is cited to the warfarin guideline, which uses it as a control measure; the exact formula (Rosendaal method) is not reproduced here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
