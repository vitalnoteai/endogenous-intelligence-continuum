---
id: BCSO:0439
label: Controlled state
module: M10
parent: BCSO:0016
constraints: A02, A07, A22, A47
predicates: none
links:
  - BCSOR:106 BCSO:0019 | satisfies: the regulated variable lies within its target range while the intervention continues
  - BCSOR:026 BCSO:0133 | mediated by: the in-range value is maintained through the ongoing intervention
  - BCSOR:125 BCSO:0579 | has exposure: the system has continuing exposure to the controlling agent over the declared interval
  - BCSOR:027 BCSO:0400 | moderated by: in self-administered regimens control holds only as far as adherence holds
---
# BCSO:0439 Controlled state

## 1. Identity
ID BCSO:0439, label Controlled state, module M10 Response, Recovery & Prevention, parent BCSO:0016 System state.
Definition: "A system state in which a regulated variable of a persistent condition is held within its target range only while an ongoing intervention continues."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
A system state, time-indexed, conditional on an ongoing intervention. Parent BCSO:0016 System state fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the condition, the regulated variable and target range, the intervention holding it, and the interval. Treated hypertension at target on antihypertensives; type 2 diabetes with HbA1c below 7 percent on glucose-lowering drugs [S1, high]; septic shock with MAP held at 65 mmHg only while noradrenaline runs [S2, high].
- Remission BCSO:0158: the variable stays in range after the intervention stops. Type 2 diabetes remission requires HbA1c below 6.5 percent at least 3 months after stopping glucose-lowering drugs [S3, high]; the same HbA1c on drugs is a controlled state. Test: is the intervention still running?
- Stabilized state BCSO:0156: an acute halt in deterioration; it may or may not depend on ongoing intervention.
- Support dependence BCSO:0440: withdrawal causes decompensation (loss of viability or function); in a controlled state withdrawal returns the variable out of range, which may be harmless in the short term (blood pressure) or dangerous (MAP in shock). A state can be both.
- Recovered state BCSO:0235: requires persistence without the intervention (A22, A47).

## 4. Necessary conditions
- A persistent condition whose regulated variable would leave its target range untreated.
- The variable within target range at the time index.
- An ongoing intervention on which the in-range value depends; remove it and the class no longer applies.

## 5. Required attributes
- `condition_ref`, `variable_ref`, `target_range_ref`, `intervention_ref` with dose, `interval` (A02), `expected_offset_latency` after withdrawal (set by drug half-life or disease time constant), `adherence` where self-administered.

## 6. Connections
- is_a BCSO:0016 System state (parent).
- satisfies (BCSOR:106) BCSO:0019 Target range: the defining in-range condition.
- mediated by (BCSOR:026) BCSO:0133 Intervention: the dependence on ongoing treatment.
- has exposure (BCSOR:125) BCSO:0579 Exposure: for drug control, continuing exposure is what holds the variable.
- moderated by (BCSOR:027) BCSO:0400 Adherence: control lapses when doses are missed.

## 7. Domain profile bindings
Not warranted: terminology codes exist for "controlled" hypertension or diabetes in some profiles, but none distinguishes control on treatment from remission cleanly.

## 8. Physiological exemplar
Septic shock on noradrenaline titrated to MAP 65 mmHg [S2, high]: noradrenaline has a mean half-life of about 2.4 minutes [S4, high], so an interrupted infusion lets MAP fall within minutes; the state is controlled, not resolved. Chronic analogue: type 2 diabetes at HbA1c below 7 percent on metformin is controlled; HbA1c below 6.5 percent three months after stopping is remission [S1, high] [S3, high].

## 9. Failure and pathophysiology
Withdrawal or interruption returns the variable out of range, sometimes with rebound (clonidine, beta-blocker withdrawal) [authoring judgment]. Reasoning failure: reading a controlled value as cure and stopping treatment, or reading a controlled state as "normal" when the underlying condition progresses (A07) [authoring judgment].

## 10. Observables and measurement
The regulated variable against its target range, with the intervention and dose recorded at each observation; drug levels or adherence measures where control lapses [S1, high].

## 11. Temporal behaviour
The state persists as long as the intervention does. Offset latency after withdrawal follows the intervention's half-life (minutes for noradrenaline [S4, high]) or the disease's own time constant (weeks to months for HbA1c) [authoring judgment].

## 12. Clinical reasoning use
Question: would the variable stay in range without the treatment? Ignoring the class confuses control with remission, leading to unplanned withdrawal or to calling a patient recovered while still dependent on therapy (A22) [S3, high].

## 13. Intervention and pharmacological evidence
The Surviving Sepsis Campaign recommends an initial MAP target of 65 mmHg for patients on vasopressors [Evidence: guideline] [S2, high]. ADA standards recommend an HbA1c goal below 7 percent for many non-pregnant adults [Evidence: guideline] [S1, high].

## 14. Non-biological realization
A service held within its latency objective only while a rate limiter or hotfix is in place; removing the mitigation re-exposes the fault. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Controlled(x, W) ⟺ ∀t ∈ W: x(t) ∈ R_target ∧ u(t) ≠ 0 ∧ x_counterfactual(t | u = 0) ∉ R_target, where u is the ongoing intervention; the counterfactual is estimated from withdrawal history or disease model, not observed [authoring judgment].

## 16. Parameters and ranges
- MAP target held by vasopressor in septic shock | MAP_target | 65 | mmHg | [S2, high]
- noradrenaline mean half-life | t_half_NE | about 2.4 | min | [S4, high]
- HbA1c goal for many non-pregnant adults with diabetes | HbA1c_goal | below 7 | percent | [S1, high]
- HbA1c threshold for type 2 diabetes remission, at least 3 months off drugs | HbA1c_remission | below 6.5 | percent | [S3, high]

## 17. Computational realization
A `ControlledState` assertion: variable, target, intervention, interval, expected offset latency. RT05 asserts it only when an active intervention is recorded; RT11 refuses to transition to Remission or Recovered while the intervention runs and raises an alert when the intervention stops unplanned. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It sets P009 Recovered FALSE and may make P010 ApparentRecovery TRUE when the in-range variable is the headline function. P002 Compensated does not apply by default, since external support is not compensation unless the profile says so. [authoring judgment]

## 19. Executable check
`controlled_state(variable, window)` returns TRUE only with an active intervention record over the window. It refuses a Controlled assertion without an intervention, refuses a Remission or Recovered assertion while one runs, and refuses a target comparison with incompatible units.

## 20. Falsifier
If, after stopping the intervention, the variable stayed in range over the condition's expected offset time in most patients so classified, the dependence claim was wrong and the state was remission.

## 21. Competency questions
- Would this variable stay in range if treatment stopped?
- Is this patient controlled or in remission?
- How fast will the variable leave range if the intervention is interrupted?

## 22. Axiom bindings
- A02 State-time binding: control holds over the interval the intervention runs.
- A07 Compensation distinction: an in-range value does not show the condition is gone.
- A22 Recovery persistence: recovery needs persistence without the intervention.
- A47 Recovery process/state distinction: a controlled state is neither recovery nor recovered state.

## 23. Source register
- S1: American Diabetes Association Professional Practice Committee, 2024, 6. Glycemic goals and hypoglycemia: Standards of Care in Diabetes 2024, Diabetes Care 47(Suppl 1):S111 to S125; pages to confirm.
- S2: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143, doi:10.1097/CCM.0000000000005337.
- S3: Riddle MC et al., 2021, Consensus report: definition and interpretation of remission in type 2 diabetes, Diabetes Care 44(10):2438 to 2444, doi:10.2337/dci21-0034; abstract read in this session (PMID 34462270).
- S4: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3 (as cited in BCSO:0578).

## 24. Known gaps and limitations
Release finding: "persistent condition" excludes acute states such as septic shock held on vasopressor, yet the record's acute case fits every other clause; a profile should decide whether septic shock on noradrenaline is a controlled state or only support dependence (BCSO:0440). The counterfactual in the definition ("only while") is not observable at the time; it rests on withdrawal history or a disease model. Relation wished for: "maintained by" from a state to the intervention holding it, more specific than mediated by.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
