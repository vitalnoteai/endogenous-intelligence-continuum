---
id: BCSO:0404
label: Indication
module: M09
parent: Information content entity
constraints: A16, A18, A38, A51
predicates: P007, P018
links:
  - BCSOR:103 BCSO:0133 | is about: an indication is about one intervention (or class of intervention)
  - BCSOR:103 BCSO:0188 | is about: an indication names the clinical condition under which the intervention is warranted
  - BCSOR:088 BCSO:0192 | has objective: an indication holds only for a declared goal of care
  - BCSOR:018 BCSO:0130 | constrained by: the indication holds only when expected benefit over harm crosses a decision threshold
  - BCSOR:101 BCSO:0101 | derived from: the indication is derived from an evidence set (trials, guidelines, mechanism)
  - BCSOR:033 BCSO:0145 | conflicts with: an active contraindication to the same intervention conflicts with the indication and must be resolved explicitly
---
# BCSO:0404 Indication

## 1. Identity
ID BCSO:0404, label Indication, module M09 Intervention & Treatment Logic, release parent Information content entity (upper level).
Release definition (RC-3.0 draft, Tier 1): "A condition under which an intervention is warranted because its expected benefit for a declared goal exceeds expected harm and alternatives."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a conditional warrant linking a condition, an intervention and a goal. Parent Information content entity fits; the condition itself is a state in the patient, while the indication is the assertion about it (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the condition, the intervention, the goal and the comparison: "septic shock with MAP below 65 mmHg after initial fluid resuscitation indicates a vasopressor, noradrenaline first-line, for the goal of restoring perfusion pressure" [S2, high].
- Contraindication BCSO:0145: the negative counterpart; a condition that blocks or raises the threshold. Both can be active at once; field 6 links them as conflicting.
- Intervention rationale BCSO:0140: the mechanistic reason the intervention should work. An indication is the warrant to use it here and now, which needs the rationale plus a benefit-harm comparison.
- Precondition BCSO:0144: what must be true before the action is executable (IV access). An indicated intervention can still lack its preconditions.
- Medical necessity assertion BCSO:0197: an administrative assertion for coverage; it often cites an indication but serves payment.
- Decision threshold BCSO:0130: the probability or benefit level at which action is warranted; the indication holds when that threshold is crossed.

## 4. Necessary conditions
- A named condition and a named intervention.
- A declared goal; without it "benefit" is undefined (A51).
- A comparison of expected benefit and harm against alternatives, including doing nothing, that comes out in favour.

## 5. Required attributes
- `condition_ref`, `intervention_ref`, `goal_ref`, `alternatives[]`, `benefit_harm_basis` (evidence set, guideline, strength), `threshold_ref`, `population_scope`, `version`, `time` of evaluation (A02).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0133 Intervention: noradrenaline infusion.
- is about (BCSOR:103) BCSO:0188 Clinical condition: septic shock with persisting hypotension.
- has objective (BCSOR:088) BCSO:0192 Care goal: restore perfusion pressure, survive.
- constrained by (BCSOR:018) BCSO:0130 Decision threshold.
- derived from (BCSOR:101) BCSO:0101 Evidence set: Surviving Sepsis Campaign 2021 and the trials behind it.
- conflicts with (BCSOR:033) BCSO:0145 Contraindication: for example severe bradycardia under beta-blockade when an inotrope is considered.

## 7. Domain profile bindings
In a medication profile, labelled indications map to the indications section of a drug label (DailyMed) and to SNOMED CT disorder codes for the condition [authoring judgment]. These belong to the profile, not the neutral class.

## 8. Physiological exemplar
In septic shock the Surviving Sepsis Campaign recommends noradrenaline as first-line vasopressor over other agents, and suggests adding vasopressin rather than escalating noradrenaline at 0.25 to 0.5 micrograms/kg/min [S2, high]. In haemorrhagic shock the indication runs the other way: blood products and haemorrhage control are indicated, and vasopressors are not a substitute for volume [S3, moderate].

## 9. Failure and pathophysiology
An indication fails when its condition is misdiagnosed (vasopressor for hypovolaemic shock read as distributive), when the goal is undeclared (aggressive support against a patient's goals), when the alternative was not considered, or when the evidence does not transport to the patient (A50) [authoring judgment]. Treating a proxy that is not on the mechanism pathway is a failure P018 is meant to catch [S5, high].

## 10. Observables and measurement
The condition is observed (MAP below target after fluids, lactate above 2 mmol/L for the septic shock definition) [S4, high]; the indication is evaluated, not measured. Its evidence grade (strong or weak recommendation, certainty of evidence) is read from the guideline [S2, high].

## 11. Temporal behaviour
An indication holds at an evaluation time and lapses when the condition resolves or the goal changes; it must be re-evaluated as state evolves, for example when shock resolves and vasopressor weaning starts [authoring judgment].

## 12. Clinical reasoning use
Question: is this intervention warranted here, for this goal, over the alternatives? Ignoring the class produces treatment by habit or by proxy, and makes it impossible to show why an action was chosen [authoring judgment].

## 13. Intervention and pharmacological evidence
Noradrenaline first-line for septic shock is a strong recommendation [Evidence: guideline] [S2, high]. The threshold approach (treat when the probability of disease exceeds the point at which expected benefit equals expected harm) gives the formal basis for "exceeds expected harm" [Evidence: expert consensus] [S6, high].

## 14. Non-biological realization
An action applicability condition in an operations runbook: "if error rate exceeds 5 percent for 10 minutes and the release is less than an hour old, rollback is indicated for the goal of restoring availability", weighed against alternatives such as a hotfix. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Indicated(a, c, g, t) ⟺ c holds at t ∧ E[B(a | c, g)] − E[H(a | c)] > max over alternatives a' of (E[B(a' | c, g)] − E[H(a' | c)]), including a' = no action. Under the threshold model, act when p(c) > p* = H / (B + H) [S6, high].

## 16. Parameters and ranges
- MAP below which vasopressor is indicated in septic shock (initial target) | MAP_target | 65 | mmHg | [S2, high]
- lactate criterion in the Sepsis-3 definition of septic shock | Lac_shock | above 2 | mmol/L | [S4, high]

## 17. Computational realization
An `Indication` assertion attached to an intervention proposal. RT08 (planner) generates candidate interventions from indications that hold in the current state and goal; RT07 (differential and inference engine) supplies the condition probability; RT09 (assurance kernel) refuses to execute an indicated action whose contraindication or precondition fails (A17, A18); RT06 (event-sourced state store) records which indication justified each action. [authoring judgment]

## 18. Predicate roles
- P018 MechanismMatched(intervention, hypothesis, Profile): the indication supplies the link between the intervention and the maintained hypothesis about the condition, and its decision threshold (BCSO:0130) must be satisfied; proxy improvement alone is insufficient [S5, high].
- P007 ActionAdmissible(a, Z_t): an indication is not one of P007's conjuncts. It makes an action worth proposing; P007 then decides whether it may be taken. An indication never overrides NOT HardContraindication [S5, high]. Neither predicate names this class; binding by authoring judgment.

## 19. Executable check
`indication(intervention, condition, goal)` refuses an indication without a declared goal; refuses one with no evidence basis or alternatives considered; and refuses to mark an action executable on the indication alone when a hard contraindication is active and no authorized exception exists.

## 20. Falsifier
If, in a population meeting the declared condition, patients given the indicated intervention did not have better outcomes for the declared goal than with the alternatives, the indication would be wrong for that population.

## 21. Competency questions
- For which condition and goal is this intervention warranted, and against which alternatives?
- Does an active contraindication conflict with the indication?
- Is the indicated intervention on the mechanism pathway, or treating a proxy?

## 22. Axiom bindings
- A16 Intervention rationale: an indicated intervention references its target, rationale and expected response.
- A18 Contraindication precedence: a hard contraindication blocks an indicated action unless an authorized exception applies.
- A38 Goal plurality: the declared goal is one among possibly conflicting goals.
- A51 Decision objective explicitness: benefit and harm are stated against a goal.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/source/class_additions.csv, row BCSO:0404.
- S2: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S4: Singer M, Deutschman CS, Seymour CW et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007 and P018.
- S6: Pauker SG and Kassirer JP, 1980, The threshold approach to clinical decision making, New England Journal of Medicine 302(20):1109 to 1117.

## 24. Known gaps and limitations
Release finding: the definition says "A condition under which", which reads as a state in the patient, while the parent is Information content entity; the record treats the indication as the assertion about that condition. The why_needed draft [S1, high] (positive counterpart of contraindication) is right; there is no relation from an intervention to its indication ("indicated by / indication for"), the counterpart of BCSOR:042 contraindicated by, so BCSOR:103 is about is used twice. BCSOR:033 conflicts with is defined for evidence and assertions and fits only if the indication and contraindication are both treated as assertions.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
