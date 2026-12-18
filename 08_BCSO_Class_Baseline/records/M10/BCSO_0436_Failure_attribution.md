---
id: BCSO:0436
label: Failure attribution
module: M10
parent: BCSO:0234
constraints: A10, A11, A14, A20
predicates: P017, P018
links:
  - BCSOR:104 BCSO:0148 | assesses: the attribution evaluates an observed response that failed to meet its criterion
  - BCSOR:035 BCSO:0115 | discriminates among: it weighs the competing causes of failure as a differential set
  - BCSOR:036 BCSO:0437 | diagnoses: implementation failure is one cause it can assign
  - BCSOR:036 BCSO:0329 | diagnoses: intervention resistance is another cause it can assign
  - BCSOR:030 BCSO:0114 | evidence against: attribution to target or mechanism weakens the mechanism hypothesis that justified the intervention
  - BCSOR:060 BCSO:0184 | recorded in: the attribution and its evidence are written to the decision record before the plan changes
---
# BCSO:0436 Failure attribution

## 1. Identity
ID BCSO:0436, label Failure attribution, module M10 Response, Recovery & Prevention, release parent BCSO:0234 Outcome assessment.
Release definition (RC-3.0 draft, Tier 1): "An assessment assigning an unmet response to implementation, exposure, target, mechanism, resistance, intolerance or measurement causes."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: an assessment over a closed set of failure causes, each with evidence and a weight. Parent Outcome assessment fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the unmet response, the candidate causes, the evidence for each and the attribution: MAP stays below 65 mmHg after 30 minutes of noradrenaline; candidates are implementation (infusion line disconnected, pump error), exposure (wrong concentration), target (alpha-1 desensitization in prolonged septic shock), mechanism (shock is hypovolaemic or obstructive, not vasodilatory), resistance, intolerance (dose limited by arrhythmia), measurement (damped arterial line). Each is checked in order of ease and consequence.
- Nonresponse BCSO:0150: declares that the response criterion was unmet after adequate exposure. Failure attribution explains why; it also covers failures where exposure was not adequate, which nonresponse excludes.
- Diagnostic revision BCSO:0132: the process of changing a diagnosis; attribution to "mechanism" triggers it.
- Implementation failure BCSO:0437 and Intervention resistance BCSO:0329: two of the causes, each a class of its own.
- Adverse effect BCSO:0149: intolerance is attributed when an adverse effect limits dose.

## 4. Necessary conditions
- An unmet response against a declared criterion.
- A set of candidate causes from the seven listed categories.
- Evidence weighed for or against each. An attribution without evidence for the chosen cause and against the alternatives is a guess.

## 5. Required attributes
- `response_ref`, `criterion_ref`, `candidates[]` each with `category` (implementation, exposure, target, mechanism, resistance, intolerance, measurement), `evidence[]`, `weight` or status (excluded, possible, probable), `attribution` and `confidence`, `assessor`, `time` (A02).

## 6. Connections
- is_a Outcome assessment BCSO:0234 (release parent, M02).
- assesses (BCSOR:104) BCSO:0148 Observed response: MAP still 58 mmHg at 30 minutes.
- discriminates among (BCSOR:035) BCSO:0115 Differential set: the candidate causes are kept as a differential (A11).
- diagnoses (BCSOR:036) BCSO:0437 Implementation failure: the infusion was not running.
- diagnoses (BCSOR:036) BCSO:0329 Intervention resistance: adrenergic hyporesponsiveness in prolonged septic shock.
- evidence against (BCSOR:030) BCSO:0114 Mechanism hypothesis: if shock is from tension pneumothorax, the vasodilatory hypothesis is weakened.
- recorded in (BCSOR:060) BCSO:0184 Decision record.

## 7. Domain profile bindings
Not warranted: failure attribution is an internal reasoning artifact; no external terminology codes the attribution of treatment failure to these categories.

## 8. Physiological exemplar
Resistant hypertension shows the structure: before a regimen is declared to have failed, pseudo-resistance from poor adherence, improper blood pressure measurement technique and white-coat effect must be excluded, then interfering drugs and secondary causes [S2, high]. In drug development the "three pillars" framework asks whether the drug reached the site of action, engaged the target and expressed pharmacological activity before a negative efficacy result is attributed to the mechanism [S3, high]. In refractory shock under noradrenaline, the same order applies: check the line and pump, then the arterial trace, then the shock mechanism, then adrenergic hyporesponsiveness [authoring judgment].

## 9. Failure and pathophysiology
Attribution fails by anchoring on resistance or disease severity without checking delivery and measurement, by switching therapy without an attribution (losing an effective drug), and by attributing to mechanism when the target was never engaged [S3, high] [authoring judgment].

## 10. Observables and measurement
Evidence per category: administration records and pump logs (implementation), drug levels (exposure), target engagement markers (target), diagnostic tests discriminating mechanisms (mechanism), dose-response shift over time (resistance), adverse effects at the dose ceiling (intolerance), measurement checks such as an arterial line flush test or cuff size (measurement) [S2, high] [authoring judgment].

## 11. Temporal behaviour
Attribution happens after a response window closes and before the plan changes; for a vasopressor that is minutes, for an antihypertensive weeks [authoring judgment]. It may need revision when new evidence arrives.

## 12. Clinical reasoning use
Question: why did this intervention not work, and does that mean change the drug, the dose, the delivery, the diagnosis, or the measurement? Ignoring the class leads to switching or escalating without knowing the reason, which repeats the failure when the cause was delivery or measurement [S2, high].

## 13. Intervention and pharmacological evidence
Excluding pseudo-resistance (adherence, measurement technique, white-coat effect) before escalating antihypertensive therapy is recommended [Evidence: guideline] [S2, high]. Demonstrating exposure at the site of action and target engagement before attributing failure to the mechanism improved decision quality in drug development programmes [Evidence: observational] [S3, high].

## 14. Non-biological realization
Credit assignment in a postmortem: a failed remediation is classified as not executed, executed with wrong parameters, executed on the wrong host, executed on the right host without effect (wrong diagnosis), or monitoring was wrong. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Over cause categories K = {impl, exp, tgt, mech, res, intol, meas}, posterior P(k | E) ∝ P(E | k) P(k) for evidence set E; attribution = argmax_k P(k | E) only if it exceeds a declared threshold, otherwise the attribution remains a differential. Categories can co-occur; a profile may allow a set-valued attribution [authoring judgment].

## 16. Parameters and ranges
Not warranted: attribution weights are case-specific posterior judgments, and no population parameter applies across interventions.

## 17. Computational realization
A `FailureAttribution` assessment produced by RT07 (differential and inference engine) when RT11 (monitor) reports an unmet response. It reads adherence, fidelity, exposure, target engagement and measurement validity records; RT05 (semantic validator) refuses an attribution to "mechanism" or "resistance" while "implementation", "exposure" or "measurement" are UNKNOWN; RT08 (planner) may not re-propose or switch the intervention until an attribution or an explicit unknown is recorded. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): when P017 fires, failure attribution is the assessment that does the reassessing; it consumes the trigger and outputs which part of the plan or differential is reopened [S4, high].
- P018 MechanismMatched(intervention, hypothesis, Profile): an attribution to mechanism sets the evidence for MechanismMatched to fail for the current hypothesis; an attribution to implementation or exposure leaves it standing [S4, high]. Neither predicate names this class; binding by authoring judgment.

## 19. Executable check
`attribute_failure(response, evidence)` refuses to return an attribution to mechanism, target or resistance while implementation, exposure and measurement are unassessed; refuses an attribution without evidence for the chosen cause; and returns a differential with UNKNOWN categories when evidence is missing (A12).

## 20. Falsifier
If attributing failures in this order (delivery and measurement before mechanism) produced no fewer unnecessary therapy switches or missed delivery errors than attributing by clinical impression, the structure would add nothing.

## 21. Competency questions
- Why did the intervention fail: delivery, exposure, target, mechanism, resistance, intolerance or measurement?
- Has each cheaper explanation been excluded before the mechanism is blamed?
- What change in plan follows from the attribution?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: each cause is held separately from the evidence for it.
- A11 Differential preservation: causes stay open until excluded.
- A14 Causal-claim burden: the attribution states its evidence and model.
- A20 Nonresponse reassessment: reassessment covers mechanism, diagnosis, implementation and boundary assumptions.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/source/class_additions.csv, row BCSO:0436.
- S2: Calhoun DA, Jones D, Textor S et al., 2008, Resistant hypertension: diagnosis, evaluation, and treatment. A scientific statement from the American Heart Association Professional Education Committee, Hypertension 51(6):1403 to 1419.
- S3: Morgan P, Van Der Graaf PH, Arrowsmith J et al., 2012, Can the flow of medicines be improved? Fundamental pharmacokinetic and pharmacological principles toward improving Phase II survival, Drug Discovery Today 17(9-10):419 to 424.
- S4: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P017 and P018.

## 24. Known gaps and limitations
Release finding: the why_needed draft [S1, high] is right that failure must be explained before switching. The seven categories overlap (implementation failure is a cause of inadequate exposure; resistance is often a target change), so a profile must allow set-valued attributions. "Resistance" maps to Intervention resistance BCSO:0329 (Tier 1); the other categories have Tier 1 classes for implementation (BCSO:0437), exposure (BCSO:0579) and target engagement (BCSO:0438) but none for measurement failure in M10 (Measurement validity BCSO:0250 is nearest). Wanted links: Treatment-refractory state BCSO:0441 (Tier 2; BCSOR:036 diagnoses) and Causality assessment BCSO:0479 (Tier 2). Relation wished for: "attributes to" from an assessment to the cause it assigns, distinct from diagnoses.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
