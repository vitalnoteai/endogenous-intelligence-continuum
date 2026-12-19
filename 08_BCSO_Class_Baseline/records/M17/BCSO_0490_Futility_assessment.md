---
id: BCSO:0490
label: Futility assessment
module: M17
parent: BCSO:0234
constraints: A12, A25, A36, A51
predicates: none
links:
  - BCSOR:103 BCSO:0133 | is about: the intervention judged unable to achieve the goal
  - BCSOR:103 BCSO:0192 | is about: the declared care goal against which futility is judged
  - BCSOR:101 BCSO:0128 | derived from: a prognosis for the patient with and without the intervention
  - BCSOR:032 BCSO:0104 | has uncertainty: prognostic estimates for an individual are uncertain and must be stated
  - BCSOR:105 BCSO:0153 | triggers: a futility assessment can activate a stopping rule for the intervention
  - BCSOR:053 BCSO:0174 | authorized by: the assessment is made under declared clinical authority and institutional process
---
# BCSO:0490 Futility assessment

## 1. Identity
ID BCSO:0490, label Futility assessment, module M17 Decision, Objective & Value Semantics, release parent BCSO:0234 Outcome assessment, tier 2.
Release definition (RC-3.0 draft): "An assessment that an intervention cannot achieve the declared goal with acceptable probability, benefit or burden."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity: a judgment about an intervention's prospects relative to a goal. Parent Outcome assessment fits only loosely, because futility is usually prospective rather than an assessment of a realized outcome (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the intervention, the declared goal, the probability, benefit and burden estimates, their basis, the assessor and authority. A judgment that further escalation of vasopressors and organ support cannot restore viability in refractory shock with multi-organ failure is one.
- Stopping rule BCSO:0153: a criterion requiring termination. Test: a futility assessment is a judgment that may meet a stopping rule's futility clause.
- Prognosis BCSO:0128: a prediction of outcome. Test: futility adds a goal and an acceptability threshold.
- Intervention ceiling BCSO:0459: an upper bound set by goals or preference. Test: a ceiling can be set by preference with no futility judgment.
- Treatment-refractory state BCSO:0441: failure to respond so far. Test: refractoriness is evidence for futility, not the judgment itself.
- Interim futility analysis in trials: a statistical case of the same idea at study level.

## 4. Necessary conditions
- A named intervention and a declared goal.
- An estimate of probability, benefit or burden of achieving the goal.
- A threshold of acceptability, declared rather than implicit.

## 5. Required attributes
- `intervention_ref`, `goal_ref`, `probability_estimate` with uncertainty, `benefit_estimate`, `burden_estimate`, `threshold` and its source, `evidence[]`, `assessor_ref`, `authority_ref`, `time` (A02), `second_opinion` if required.

## 6. Connections
- is_a BCSO:0234 Outcome assessment (release parent).
- is about (BCSOR:103) BCSO:0133 Intervention and BCSO:0192 Care goal.
- derived from (BCSOR:101) BCSO:0128 Prognosis.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- triggers (BCSOR:105) BCSO:0153 Stopping rule.
- authorized by (BCSOR:053) BCSO:0174 Authority.

## 7. Domain profile bindings
Not warranted: futility has no clean terminology code; institutional policies and legal frameworks differ by jurisdiction and belong in a governance profile.

## 8. Physiological exemplar
Not a physiological entity. Clinical case: Schneiderman and colleagues proposed quantitative futility (treatment that failed in the last 100 comparable cases) and qualitative futility (treatment that only preserves permanent unconsciousness or cannot end dependence on intensive care) [S1, high]. A multi-society ICU policy recommends the term "potentially inappropriate" for most contested cases. It reserves "futile" for interventions that cannot achieve their physiological goal, and calls for a fair process with second opinion when conflict persists [S2, high].

## 9. Failure and pathophysiology
Reasoning failures: hiding value judgments inside a probability threshold; using futility to override preference without process; self-fulfilling prophecy, where withdrawing support on a pessimistic prognosis produces the predicted death [S2, high]. The opposite failure is sunk-cost persistence, where an intervention continues because so much has been invested [authoring judgment].

## 10. Observables and measurement
Inputs are prognostic models, trajectory of organ scores, response to adequate trials of treatment. Individual prognostic estimates carry wide uncertainty, which the assessment must state (A12) [S2, moderate].

## 11. Temporal behaviour
Futility is time-indexed: a time-limited trial of treatment, with goals and review time agreed in advance, gives evidence before reassessment [S2, moderate].

## 12. Clinical reasoning use
Question: can this intervention achieve the goal we agreed, with acceptable chance, benefit and burden? It informs de-escalation and goals-of-care conversations. Ignoring it continues burdensome treatment without benefit; misusing it ends treatment without legitimate process. [authoring judgment]

## 13. Intervention and pharmacological evidence
- For contested requests for potentially inappropriate ICU treatment, the policy statement recommends a process that includes expert consultation, a second medical opinion, institutional committee review and offering transfer [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
Abandoning an unachievable goal in a planning agent: a planner declares a subgoal unreachable with acceptable probability or cost and stops spending effort on it, avoiding sunk-cost persistence [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Judgment F(a, g) = 1 if P(g | a, state) < p_min, or E[benefit | a] − E[burden | a] < Δ_min, under declared thresholds p_min and Δ_min. Because the estimate is uncertain, the assessment carries P(P(g|a) < p_min | evidence), and the threshold is a value choice, not a statistical fact [S1, moderate] [authoring judgment].

## 16. Parameters and ranges
- probability threshold for goal achievement | p_min | declared by profile or policy | probability | [authoring judgment]
- quantitative futility heuristic | n_fail | failure in the last 100 comparable cases | cases | [S1, high]

## 17. Computational realization
A `FutilityAssessment` record with intervention, goal, estimates, uncertainty, threshold, evidence, assessor and authority. RT09 (assurance kernel) gates any withdrawal or withholding action on authority and process (A25); RT05 (semantic validator) refuses a futility record with no declared goal or threshold; RT12 (provenance and replay) keeps the assessment and its inputs for audit. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Futility assessment in its source basis. It enters P007 ActionAdmissible only through the authority and stopping rules it triggers.

## 19. Executable check
`check_futility(f)` refuses a futility assessment with no declared goal, with no stated uncertainty, or without authority and process when it would trigger withdrawal of treatment.

## 20. Falsifier
If interventions assessed futile under a given method achieved the declared goal at rates above the method's threshold in follow-up cohorts, the method would be miscalibrated and its assessments wrong.

## 21. Competency questions
- Which goal is the intervention judged unable to achieve, and with what threshold?
- How uncertain is the prognosis behind the judgment?
- Under whose authority and through what process was it made?

## 22. Axiom bindings
- A12 Uncertainty explicitness: individual prognostic uncertainty is stated, not collapsed into "futile".
- A25 Authority before mutation: withdrawing or withholding on a futility judgment requires declared authority.
- A36 Reversibility awareness: stopping life-sustaining treatment is irreversible, so evidence and authority thresholds are higher.
- A51 Decision objective explicitness: the goal and threshold must be explicit.

## 23. Source register
- S1: Schneiderman LJ, Jecker NS and Jonsen AR, 1990, Medical futility: its meaning and ethical implications, Annals of Internal Medicine 112(12):949 to 954.
- S2: Bosslet GT, Pope TM, Rubenfeld GD et al., 2015, An official ATS/AACN/ACCP/ESICM/SCCM policy statement: responding to requests for potentially inappropriate treatments in intensive care units, American Journal of Respiratory and Critical Care Medicine 191(11):1318 to 1330.

## 24. Known gaps and limitations
Release finding: parent Outcome assessment is defined (A46) as assessing a realized outcome, while futility is a prospective judgment. Prognosis BCSO:0128 or a new "prospective assessment" parent would fit better. The definition bundles probability, benefit and burden, which the policy literature separates (physiological futility versus potentially inappropriate treatment). BCSOR:104 assesses could not be used for the same reason. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
