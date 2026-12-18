---
id: BCSO:0836
label: Recommendation strength
module: M27
parent: Quality
constraints: A12, A51, A52, A59
predicates: none
links:
  - BCSOR:117 BCSO:0835 | quality of: the recommendation whose strength it grades
  - BCSOR:080 BCSO:0243 | has scale: the ordinal GRADE scale with two levels, strong and conditional (weak)
  - BCSOR:027 BCSO:0102 | moderated by: certainty of the evidence is one determinant; low certainty usually, not always, pushes strength toward conditional
  - BCSOR:027 BCSO:0271 | moderated by: variability and uncertainty in patients' values and preferences push strength toward conditional
  - BCSOR:027 BCSO:0487 | moderated by: resource use and cost can weaken a recommendation even when net benefit is clear
---
# BCSO:0836 Recommendation strength

## 1. Identity
ID BCSO:0836, label Recommendation strength, module M27 Knowledge Generation & Learning Systems, release parent Quality (RC-3.0 draft, Tier 2).
Definition: "A quality expressing confidence that the desirable consequences of following a recommendation outweigh the undesirable ones (GRADE strong/conditional)."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A graded quality of a recommendation, assigned by a guideline panel's judgment on an ordinal scale. It is assigned rather than measured, so it behaves like a declared attribute of an information artifact; parent Quality fits with that caveat. [authoring judgment]

## 3. Scope and distinctions
Instances: "strong recommendation" for an initial MAP target of 65 mmHg in septic shock; a "conditional recommendation" where values vary, such as the choice between two vasopressors with similar outcomes; the confidence level an AI policy attaches to advice before it may act without confirmation.
- Evidence quality BCSO:0102 (certainty of evidence): confidence in the effect estimates. Strength is confidence that following the advice does more good than harm, which also depends on values, resources, feasibility and equity. Test: a strong recommendation can rest on low-certainty evidence (for example when an alternative is clearly catastrophic), and high-certainty evidence can yield a conditional recommendation when benefits and harms are closely balanced.
- Uncertainty BCSO:0104: a representation of uncertainty about a quantity; strength is a decision-level judgment.
- Recommendation BCSO:0835: the bearer.
- Diagnostic confidence BCSO:0125: confidence in a diagnosis for one patient, not in population advice.

## 4. Necessary conditions
- A recommendation that bears it.
- A judgment of the balance of desirable and undesirable consequences of following the recommendation (remove it and what remains is evidence certainty).
- A value on the declared scale (strong or conditional, for or against).

## 5. Required attributes
- `level` (strong, conditional), `direction` (for, against), `rationale` (balance of effects, certainty, values, resources, equity, acceptability, feasibility), `scale` (GRADE), `assigned_by` (panel), `date`, `scale_binding` (A53: population-level judgment).

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0835 Recommendation.
- has scale (BCSOR:080) BCSO:0243 Measurement scale.
- moderated by (BCSOR:027) BCSO:0102 Evidence quality.
- moderated by (BCSOR:027) BCSO:0271 Preference.
- moderated by (BCSOR:027) BCSO:0487 Cost.

## 7. Domain profile bindings
Not warranted: recommendation strength is expressed in each grading system's own labels, and no terminology code identifies it as a class.

## 8. Physiological exemplar
Surviving Sepsis Campaign 2021 grades its recommendation of an initial MAP target of 65 mmHg in adults with septic shock on vasopressors as strong with moderate-quality evidence [S3, moderate]: the panel judged that nearly all informed patients would choose it, which is what "strong" means for patients under GRADE [S1, high].

## 9. Failure and pathophysiology
Strength is misassigned when panels equate it with certainty of evidence, when strong recommendations rest on low or very low certainty outside the few paradigmatic situations GRADE allows, and when conflicts of interest inflate strength [S2, moderate]. Users misread it when they treat conditional recommendations as mandates, or strong ones as optional. [authoring judgment]

## 10. Observables and measurement
Read from the guideline text and its evidence-to-decision table, which records judgments on each determinant [S4, moderate]. The proportion of strong recommendations resting on low-certainty evidence is a measurable audit of a guideline's discipline. [authoring judgment]

## 11. Temporal behaviour
Fixed for a guideline version; changes when new evidence, new options or changed costs alter the balance at the next update. [authoring judgment]

## 12. Clinical reasoning use
Question: how firmly should this advice be followed for this patient, and how much room is there for the patient's values? Under GRADE a strong recommendation means most informed patients would want the action and it can be adopted as policy or a quality measure; a conditional one means many would not, and shared decision making is appropriate [S1, high]. The error from ignoring the class is applying all recommendations with the same force.

## 13. Intervention and pharmacological evidence
Not warranted: recommendation strength grades advice about interventions but is not itself acted on by any drug or intervention; the advice and its evidence sit in BCSO:0835 and its evidence set.

## 14. Non-biological realization
A confidence level gating whether an AI agent may act autonomously on advice (strong: default action with audit) or only suggest it to a human (conditional: requires confirmation). Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Strength s ∈ {strong, conditional} × direction d ∈ {for, against}, assigned as a panel judgment s = J(net benefit Δ, certainty q, value variability σ_V, resource use R, equity, acceptability, feasibility). A decision-analytic reading: s = strong when P(Δ_U > 0 | E, V) is high for nearly all value profiles in the population; this formalization is an authoring interpretation, not part of GRADE. [authoring judgment]

## 16. Parameters and ranges
- number of GRADE strength levels | s_levels | 2 (strong, conditional) | categories | [S1, high]
- number of GRADE certainty levels used as one determinant | q_levels | 4 (high, moderate, low, very low) | categories | [S1, high]

## 17. Computational realization
An enumerated `strength` field on each recommendation, with a required rationale. RT09 (assurance kernel) uses it in gating: strong recommendations may set default actions, conditional ones require human confirmation or a patient-preference check before RT10 executes. RT05 (semantic validator) flags strong recommendations on low or very low certainty evidence that lack a declared justification. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0836 in its source basis; strength reaches action gating through runtime policy, not through a release predicate.

## 19. Executable check
`validate_strength(r)` requires a level, a direction and a rationale naming the determinants. It refuses a strength value outside the declared scale, refuses a strength with no certainty-of-evidence rating on the same recommendation, and flags a strong recommendation on low-certainty evidence without a stated paradigmatic justification.

## 20. Falsifier
If strength of recommendation were found to be fully predictable from certainty of evidence alone across guidelines, the distinction between this class and Evidence quality BCSO:0102 would collapse.

## 21. Competency questions
- Is this recommendation strong or conditional, and why?
- Does its strength match the certainty of its evidence, and if not, what justifies the difference?
- May the system act on it without human confirmation?

## 22. Axiom bindings
- A12 Uncertainty explicitness: strength and certainty are stated separately and explicitly.
- A51 Decision objective explicitness: strength is a judgment about desirable versus undesirable consequences, which must be named.
- A52 Value plurality: patients' values and preferences enter the strength judgment.
- A59 Maturity-gated use: strength gates how far advice may drive action without confirmation.

## 23. Source register
- S1: Guyatt GH et al., 2008, Going from evidence to recommendations, BMJ 336(7652):1049 to 1051.
- S2: Andrews JC et al., 2013, GRADE guidelines: 15. Going from evidence to recommendation: determinants of a recommendation's direction and strength, Journal of Clinical Epidemiology 66(7):726 to 735.
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143; recommendation strength and certainty wording to confirm.
- S4: Alonso-Coello P et al., 2016, GRADE Evidence to Decision (EtD) frameworks: a systematic and transparent approach to making well informed healthcare choices. 1: Introduction, BMJ 353:i2016.

## 24. Known gaps and limitations
Release finding: the definition ties the class to GRADE; other grading systems (for example ACC/AHA classes of recommendation, older Oxford levels) use different scales, and a profile would map them. Parent Quality is acceptable, but strength is an assigned judgment rather than a measured property. BCSOR:027 moderated by is a causal relation; using it for the determinants of a judgment is a stretch, and a relation such as "determined by" would fit better. Cost BCSO:0487 is Tier 2 and in scope.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
