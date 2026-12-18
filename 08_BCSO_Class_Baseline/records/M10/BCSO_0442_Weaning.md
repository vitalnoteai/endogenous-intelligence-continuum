---
id: BCSO:0442
label: Weaning
module: M10
parent: Process
constraints: A16, A19, A21, A22
predicates: none
links:
  - BCSOR:039 BCSO:0440 | targets: weaning is aimed at ending support dependence
  - BCSOR:041 BCSO:0156 | requires precondition: the condition that required support is stabilized or resolving
  - BCSOR:093 BCSO:0409 | uses decision rule: down-titration follows a titration rule tied to the response target
  - BCSOR:018 BCSO:0153 | constrained by: failure criteria stop or reverse a weaning step
  - BCSOR:044 BCSO:0403 | follows: weaning follows a period of function substitution or support
  - BCSOR:109 BCSO:0157 | phase of: weaning is a phase of the recovery process
---
# BCSO:0442 Weaning

## 1. Identity
ID BCSO:0442, label Weaning, module M10 Response, Recovery & Prevention, release parent Process (upper level).
Definition: "A process of stepwise reduction of support while monitoring tolerance, returning the function to the host."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
A planned process with steps, tolerance checks and a stopping rule. Parent Process fits; it is also an intervention in the sense of BCSO:0133, see field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names the support, the function returned, the step schedule, the tolerance criteria, the failure criteria and the outcome. Ventilator weaning by spontaneous breathing trial and extubation [S1, high]; vasopressor weaning by down-titration as MAP holds; dialysis weaning as urine output returns [authoring judgment].
- De-escalation BCSO:0415: narrowing or reducing therapy generally (antibiotic de-escalation); weaning specifically returns a supported function to the host.
- Dose adjustment BCSO:0401: a single change; weaning is a sequence with tolerance checks.
- Stopping rule BCSO:0153: the criteria that halt it; weaning is the process.
- Recovery process BCSO:0157: weaning is one phase; recovery continues after support ends.

## 4. Necessary conditions
- A support on which a function currently depends (BCSO:0440).
- Stepwise reduction, not abrupt withdrawal.
- Monitoring of tolerance at each step, with failure criteria that stop or reverse.

## 5. Required attributes
- `support_ref`, `function_ref`, `readiness_criteria`, `step_schedule`, `tolerance_criteria`, `failure_criteria`, `interval` (A02), `outcome` (weaned, failed, reinstated), `category` (simple, difficult, prolonged for ventilation).

## 6. Connections
- is_a Process (release parent, upper level).
- targets (BCSOR:039) BCSO:0440 Support dependence: the state weaning ends.
- requires precondition (BCSOR:041) BCSO:0156 Stabilized state: readiness criteria include resolution of the cause [S1, high].
- uses decision rule (BCSOR:093) BCSO:0409 Titration rule: down-titration of vasopressor to MAP target.
- constrained by (BCSOR:018) BCSO:0153 Stopping rule: failure criteria end a trial [S1, high].
- follows (BCSOR:044) BCSO:0403 Function substitution.
- phase of (BCSOR:109) BCSO:0157 Recovery process.

## 7. Domain profile bindings
Not warranted: profiles code ventilator modes and trial results, but no terminology concept covers weaning as a process across supports.

## 8. Physiological exemplar
A patient ventilated for septic shock meets readiness criteria (cause improving, adequate oxygenation, haemodynamic stability on low or no vasopressor, able to initiate breaths) and undergoes a spontaneous breathing trial of 30 to 120 minutes on low pressure support or T-piece; tolerance is judged by respiratory rate, gas exchange, haemodynamics and comfort [S1, high]. A rapid shallow breathing index (frequency divided by tidal volume) above 105 breaths/min/L predicted weaning failure in the original study [S2, high].

## 9. Failure and pathophysiology
Weaning fails when load exceeds capacity: respiratory muscle weakness, cardiac dysfunction unmasked by the switch to spontaneous breathing, persistent infection, delirium [S1, high]. Reasoning failures: weaning on a single good value, delaying weaning by not screening daily, and reading a falling heart rate during a trial as tolerance when it may signal decompensation [authoring judgment].

## 10. Observables and measurement
Readiness screens, trial outcomes, rapid shallow breathing index, gas exchange, MAP and vasopressor dose over time, extubation failure within 48 hours to 7 days by profile definition [S1, high] [S2, high].

## 11. Temporal behaviour
Ventilator weaning is classified as simple (successful first trial), difficult (up to three trials or seven days) or prolonged (more than three trials or more than seven days) [S1, high]. Vasopressor weaning proceeds over hours as vasoplegia resolves [authoring judgment].

## 12. Clinical reasoning use
Question: is the host function ready to take back the load, and how should support be reduced? Ignoring the class leaves patients on support longer than needed, or withdraws it abruptly [S1, high].

## 13. Intervention and pharmacological evidence
Once-daily T-piece trials led to extubation about three times faster than intermittent mandatory ventilation and about twice as fast as pressure support weaning in one randomized comparison [Evidence: RCT] [S3, moderate]. Pairing daily sedation interruption with spontaneous breathing trials reduced ventilator days and mortality compared with usual care plus spontaneous breathing trials [Evidence: RCT] [S4, high].

## 14. Non-biological realization
Gradual handover of autonomy to an automated system or a trainee: guardrails or scaffolds removed step by step while performance is monitored, reinstated on failure. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A sequence of support levels s_0 > s_1 > ... > s_n = 0; at step k, advance if Tolerated(x(t), C_tol) over the observation window T_k, otherwise return to s_{k−1} and stop (failure criteria C_fail). Tolerance is a capacity-load test: Capacity(host) ≥ Load(s_k) + margin [authoring judgment].

## 16. Parameters and ranges
- spontaneous breathing trial duration | T_SBT | 30 to 120 | min | [S1, high]
- rapid shallow breathing index threshold predicting failure | RSBI_fail | above 105 | breaths per min per L | [S2, high]
- trials defining prolonged weaning | N_SBT_prolonged | more than 3 | attempts | [S1, high]

## 17. Computational realization
A `Weaning` process in the care plan with readiness screen, step schedule, tolerance and failure criteria. RT11 runs the daily readiness screen while support dependence holds; RT09 gates each step on readiness and monitoring (P007); RT05 records each step's tolerance and returns support on failure. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. Each step is checked by P007 ActionAdmissible; successful completion is one input to P009 Recovered, not a substitute for it. [authoring judgment]

## 19. Executable check
`weaning_step(support, k, observations)` refuses a step without a readiness screen, refuses to advance without tolerance observations over the declared window, and refuses to record "weaned" until support has been off for the profile's persistence window.

## 20. Falsifier
If patients weaned by stepwise reduction with tolerance monitoring did no better (time on support, reintubation, mortality) than those withdrawn abruptly when ready, the stepwise structure would not be needed for that support.

## 21. Competency questions
- Is the patient ready for a weaning step today?
- Was the last step tolerated, by which criteria?
- Which weaning category is the patient in?

## 22. Axiom bindings
- A16 Intervention rationale: each step names its target, expected response and monitoring criterion.
- A19 Sequence semantics: steps are ordered dependencies.
- A21 Adverse response monitoring: tolerance and failure are monitored together.
- A22 Recovery persistence: weaned status needs a persistence window.

## 23. Source register
- S1: Boles JM, Bion J, Connors A et al., 2007, Weaning from mechanical ventilation, European Respiratory Journal 29(5):1033 to 1056, doi:10.1183/09031936.00010206.
- S2: Yang KL and Tobin MJ, 1991, A prospective study of indexes predicting the outcome of trials of weaning from mechanical ventilation, New England Journal of Medicine 324(21):1445 to 1450, doi:10.1056/NEJM199105233242101.
- S3: Esteban A, Frutos F, Tobin MJ et al., 1995, A comparison of four methods of weaning patients from mechanical ventilation, New England Journal of Medicine 332(6):345 to 350, doi:10.1056/NEJM199502093320601.
- S4: Girard TD, Kress JP, Fuchs BD et al., 2008, Efficacy and safety of a paired sedation and ventilator weaning protocol for mechanically ventilated patients in intensive care (ABC trial), Lancet 371(9607):126 to 134, doi:10.1016/S0140-6736(08)60105-1.

## 24. Known gaps and limitations
Release finding: the parent Process is right but weaning is also an intervention (a planned change to treatment); the record uses intervention relations (BCSOR:039, 041) on a Process-parented class. No sourced vasopressor weaning schedule exists (order of withdrawal of noradrenaline and vasopressin is debated), so none is given. BCSOR:109 phase of is read as weaning being a phase of recovery; the domain lists Phase or stage as range, and Weaning is not formally a phase class.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
