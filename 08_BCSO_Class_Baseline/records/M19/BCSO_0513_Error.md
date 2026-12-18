---
id: BCSO:0513
label: Error
module: M19
parent: BCSO:0014
constraints: A15, A26, A57, A58
predicates: none
links:
  - BCSOR:054 BCSO:0172 | an error is an action or omission performed by an agent, human or automated
  - BCSOR:107 BCSO:0193 | a slip or lapse departs from the plan or order it was meant to carry out
  - BCSOR:025 BCSO:0435 | an error can contribute to an adverse event, usually with other contributing factors
  - BCSOR:025 BCSO:0297 | an error can contribute to an incident, including near misses caught before harm
  - BCSOR:025 BCSO:0437 | an execution error is one route to implementation failure of an intended intervention
  - BCSOR:099 BCSO:0295 | the hazard posed by errors is mitigated by layered defence mechanisms (checks, forcing functions, smart pumps)
  - BCSOR:104 BCSO:0436 | assessed by: failure attribution judges whether an error contributed to an outcome
  - BCSOR:060 BCSO:0182 | errors in governed actions are recorded in the audit trail for reconstruction (A26)
---
# BCSO:0513 Error

## 1. Identity
ID BCSO:0513, label Error, module M19 Safety, Security & Adversarial Systems, release parent BCSO:0014 Process, tier 1.
Release definition (RC-3.0 draft): "An action or omission that fails to achieve its intended outcome because of faulty execution (slip, lapse) or an inadequate plan (mistake)."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process (an action, or the omission of a planned action) by an agent, classified by its relation to an intention and a plan. Parent Process BCSO:0014 fits actions; an omission is the non-occurrence of a process, which Process covers only if omissions are reified (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the intention, the plan, the action or omission, the intended outcome and how it was missed, and the error type. Programming a noradrenaline pump at 0.1 µg/min instead of 0.1 µg/kg/min (a slip), forgetting to restart the infusion after a line change (a lapse), and giving a beta-blocker to "treat" the sinus tachycardia of a compensating haemorrhage patient (a mistake: the plan rests on a wrong diagnosis) are instances.
- Failure mode BCSO:0079 and Acute failure BCSO:0088: component or system failures not tied to an agent's intention. Test: is there an agent whose plan or execution went wrong?
- Adversarial perturbation BCSO:0293: an intended harm by a threat actor. Test: did the agent intend the outcome that occurred? Errors are unintended; attacks are intended (A58).
- Violation (not a release class): a deliberate departure from a rule; Reason separates it from error [S1, high].
- Implementation failure BCSO:0437 (Tier 1): an intervention not delivered as intended, for any reason; errors are one cause.
- Adverse event BCSO:0435 (Tier 1): harm; many adverse events involve no error, and most errors cause no harm.

## 4. Necessary conditions
- An agent with an intention and a plan (explicit or implicit).
- An action or omission in pursuit of it.
- Failure to achieve the intended outcome.
- Attribution to faulty execution or to an inadequate plan, not to chance intervention of an outside event alone [S1, high].

## 5. Required attributes
- `agent_ref`, `intention`, `plan_ref`, `action_or_omission`, `intended_outcome`, `actual_outcome`, `type` (slip, lapse, rule-based mistake, knowledge-based mistake), `detected_by`, `time` (A02), `harm` (none, near miss, harm with severity), `contributing_factors[]`, `audit_ref` (A26).

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- performed by (BCSOR:054) BCSO:0172 Agent: nurse, physician, automated dosing agent.
- violates (BCSOR:107) BCSO:0193 Care plan: the slip departs from the planned dose.
- contributes to (BCSOR:025) BCSO:0435 Adverse event: hypotension from an under-dosed vasopressor.
- contributes to (BCSOR:025) BCSO:0297 Incident: including near misses.
- contributes to (BCSOR:025) BCSO:0437 Implementation failure: the intended dose was not delivered.
- mitigated by (BCSOR:099) BCSO:0295 Defense mechanism: independent double checks, dose-limit software, standard concentrations.
- assessed by (BCSOR:104) BCSO:0436 Failure attribution: the review that decides whether error, disease or system caused the outcome.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.

## 7. Domain profile bindings
Not warranted: no single clean code covers agent error as defined here; patient-safety classifications (WHO ICPS incident types) are a profile matter and partly overlap with this class rather than matching it.

## 8. Physiological exemplar
Not warranted: error is an agent-level process with no physiological instance; the clinical exemplar (vasopressor programming slip, beta-blockade of compensatory tachycardia) is given in fields 3 and 12.

## 9. Failure and pathophysiology
Errors arise from attention and memory failures in skilled action (slips, lapses) and from wrong rules or wrong mental models (mistakes) [S1, high] [S2, high]. Most do not cause harm because defences intercept them; harm follows when holes in successive defences align (the "Swiss cheese" model) [S1, high]. The reasoning failure is hindsight attribution: after a bad outcome, an action that preceded it is labelled the error without showing that it failed its intended outcome or caused the harm (A15). [authoring judgment]

## 10. Observables and measurement
Errors are counted by incident reporting (under-counts), direct observation of medication administration, chart review and trigger tools; rates are expressed per opportunity (for example per dose administered) [S3, high] [authoring judgment]. The intention and plan are rarely recorded, so classification as slip, lapse or mistake depends on interview. [authoring judgment]

## 11. Temporal behaviour
An error occurs at a time but its effect has a latency: a pump programming slip with a short-half-life drug such as noradrenaline shows in blood pressure within minutes [S4, moderate], while a lapse in a daily dose shows over days. Latent conditions (poor pump interfaces, look-alike labels) persist and generate errors repeatedly [S1, high].

## 12. Clinical reasoning use
Question: did this outcome happen because the plan was wrong, because it was executed wrongly, or because the disease did it anyway? The answer decides whether to change the diagnosis, the process or nothing. Treating a compensatory tachycardia as the problem is a knowledge-based mistake that the compensation concept (BCSO:0065) is meant to prevent. Ignoring the class leads to blaming the disease for implementation failures, or individuals for system-induced slips. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Intravenous adrenergic agonists such as noradrenaline are on the list of high-alert medications for which independent checks, standard concentrations and dose limits are recommended [Evidence: expert consensus] [S5, high].
- Smart infusion pumps with dose-error-reduction software intercept some programming errors, but evidence for reduced harm is mixed because of bypass and other error types [Evidence: observational] [S6, moderate].
- System redesign rather than individual blame is the recommended approach to reducing error-related harm [Evidence: expert consensus] [S3, high].

## 14. Non-biological realization
An AI agent calling the right tool with a wrong argument (slip) or omitting a planned step (lapse), versus planning a wrong sequence from a wrong world model (mistake); an operator typing a command against the wrong server. Mapping kind: functional (same taxonomy of execution versus planning failure); TM0. [authoring judgment]

## 15. Mathematical representation
Let an agent hold intention g, plan π (a sequence of intended actions a_1..a_k), and executed sequence â_1..â_m. Execution error: π would achieve g under the agent's model, but â ≠ π (substitution is a slip, deletion a lapse). Planning error (mistake): â = π but π does not achieve g in the true dynamics. Rate: human error probability HEP = errors / opportunities [S7, high]. Under independent defences with failure probabilities p_1..p_n, P(harm per opportunity) ≈ HEP · Π p_i, which is why layered checks reduce harm multiplicatively while dependence between layers erodes the gain [S1, high] [authoring judgment]. Unit-confusion slip in the exemplar: a weight-based order entered as non-weight-based scales the delivered dose by 1/W; for W = 70 kg, 0.1 µg/kg/min intended (7 µg/min) becomes 0.1 µg/min, a 70-fold under-dose. [authoring judgment]

## 16. Parameters and ranges
- human error probability | HEP | 0 to 1 per opportunity, task-specific | probability | [S7, high]
- dose-scaling factor of a weight-unit confusion | k_unit | 1/W (about 1/70 for a 70 kg adult) | dimensionless | [authoring judgment]
- typical noradrenaline infusion range in shock (weight-based bedside range from common practice, not stated on the US label, which doses 8 to 12 then 2 to 4 microgram/min) | R_NA | about 0.01 to 1 | µg/kg/min | [authoring judgment]

## 17. Computational realization
An `Error` event `{agent_ref, intention, plan_ref, executed_actions, intended_outcome, actual_outcome, type, detected_by, harm, contributing_factors, time}` appended to RT06 (event-sourced state store) and RT12's audit record. RT09 (assurance kernel) enforces defences at action time: unit and range checks on orders via RT04 (type and unit checker), comparison of executed action against plan, and refusal of a pump rate outside profile limits. RT05 (semantic validator) refuses an error classification with no intention or plan, and refuses to label an action as an error from outcome alone. RT11 (monitor) routes unexplained nonresponse to P017 ReassessmentRequired, which lists implementation failure, so an execution error is considered before the diagnosis is abandoned. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Error in its source basis; errors enter P017 ReassessmentRequired through Implementation failure BCSO:0437, which is named there, rather than directly.

## 19. Executable check
`classify_error(e)` refuses a record with no agent, no intention or plan, or no stated intended outcome; it refuses to classify as error an intended harmful act (route to adversarial classes, A58) and refuses to infer an error from a bad outcome alone.

## 20. Falsifier
If slips and mistakes, as classified here, responded equally to execution-targeted defences (forcing functions, checklists, dose-limit software) and to plan-targeted ones (decision support, second opinion), the execution-versus-planning split would be doing no explanatory work in that setting.

## 21. Competency questions
- Was the outcome missed because of the plan, its execution, or neither?
- Which defences should have intercepted this error, and why did they not?
- Is the patient's nonresponse an implementation failure caused by an error rather than a wrong diagnosis?

## 22. Axiom bindings
- A15 Association non-equivalence: an action preceding harm is not thereby the cause.
- A26 Audit reconstructability: errors in governed actions are reconstructable from the audit trail.
- A57 Hazard primacy: error-prone steps are declared hazards with defences.
- A58 Adversarial distinction: unintended error is modelled separately from intended attack.

## 23. Source register
- S1: Reason J, 1990, Human Error, Cambridge University Press; chapters on error types and latent errors; page to confirm.
- S2: Norman DA, 1981, Categorization of action slips, Psychological Review 88(1):1 to 15.
- S3: Kohn LT, Corrigan JM and Donaldson MS (eds), Institute of Medicine, 2000, To Err Is Human: Building a Safer Health System, National Academy Press.
- S4: Levophed (norepinephrine bitartrate) injection, US prescribing information (DailyMed); dosing and pharmacokinetics sections; values to confirm against current label.
- S5: Institute for Safe Medication Practices, ISMP List of High-Alert Medications in Acute Care Settings (current edition; edition year to confirm).
- S6: Ohashi K, Dalleur O, Dykes PC and Bates DW, 2014, Benefits and risks of using smart pumps to reduce medication error rates: a systematic review, Drug Safety 37(12):1011 to 1020.
- S7: Swain AD and Guttmann HE, 1983, Handbook of Human Reliability Analysis with Emphasis on Nuclear Power Plant Applications, NUREG/CR-1278, US Nuclear Regulatory Commission.

## 24. Known gaps and limitations
Release finding: parent Process covers actions but an omission is the absence of a process; the release needs either an explicit statement that omissions are represented as processes of a declared kind, or a parent such as Occurrent. Reason's taxonomy also includes violations (deliberate departures), which this definition excludes; the release has no violation class (wanted, Tier 2 or 3). No relation reads "intended" from an action to its plan or goal; BCSOR:107 violates is used for slips and lapses only and does not fit mistakes, where the action conforms to the plan. The noradrenaline range in field 16 follows the authoring brief and the label; verify against the current label.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 tier 1. CM0: coherent specification only, not independently reviewed or tested.
