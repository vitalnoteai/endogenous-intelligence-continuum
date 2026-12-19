---
id: BCSO:0268
label: Loss
module: M17
parent: Information content entity
constraints: A34, A43, A52
predicates: none
links:
  - BCSOR:080 BCSO:0243 | has scale: a loss is declared on an ordinal or interval scale
  - BCSOR:095 BCSO:0277 | aggregated by: expected loss or risk is formed from per-outcome losses by a declared rule
  - BCSOR:032 BCSO:0104 | has uncertainty: loss weights for rare, severe errors are poorly known
  - BCSOR:031 BCSO:0109 | has provenance: who set the loss weights and on what basis
  - BCSOR:064 BCSO:0267 | maps to: a loss can be restated as negative utility under a declared mapping
---
# BCSO:0268 Loss

## 1. Identity
ID BCSO:0268, label Loss, module M17 Decision, Objective & Value Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A declared numerical or ordered representation of undesirable consequence or decision error for a stated context."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a representation that assigns cost to consequences or errors. It is not the harm that happens and not a measured quantity. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance assigns numbers or ranks to undesirable consequences or decision errors for a stated context. The pair "missed massive-transfusion need costs more than an unneeded activation" is an ordered loss; a 2 × 2 table of losses for true and false activations is a numerical one.
- Utility BCSO:0267: oriented to preference over outcomes; a loss is oriented to undesirable consequence or error. Under a declared mapping they convert (negation or regret), but the mapping must be stated because regret and negated utility rank options differently in some problems.
- Harm BCSO:0270: an assessment of adverse consequence against a comparator. A harm is something that is judged to have happened or to be expected; a loss is the weight given to it.
- Resource deficit BCSO:0057 and Functional loss BCSO:0026: physiological losses of quantity or function. Same word, different class; neither is a decision-theoretic loss.
- Decision threshold BCSO:0130: in a threshold model the threshold is derived from the ratio of losses, so the threshold depends on this class but is not the same object.

## 4. Necessary conditions
- A set of consequences or decision errors being weighted.
- A declared scale and direction (larger is worse).
- A stated context and source of the weights. Remove the source and the loss cannot be audited or contested (A52).

## 5. Required attributes
- `consequence_set_ref` or `error_set_ref`, `values`, `scale`, `unit` or declared dimensionless status (A43), `source`, `context_ref`, `uncertainty`, `aggregation_rule_ref`, `time`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has scale (BCSOR:080) BCSO:0243 Measurement scale: ranks (missed need worse than overactivation) or interval values.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: expected loss R(a) = Σ_θ p(θ) L(a, θ), or a worst-case rule.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the cost of a death from delayed blood against a wasted unit of plasma is a value judgement with wide spread.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: the transfusion committee that set the weights, and when.
- maps to (BCSOR:064) BCSO:0267 Utility: L = −U, or regret against the best action for each state.

## 7. Domain profile bindings
Not warranted: no clinical terminology codes a decision-theoretic loss function; machine-learning loss names are method labels, not concept codes.

## 8. Physiological exemplar
Activating a massive transfusion protocol in a bleeding trauma patient carries two errors. A false negative delays blood to a patient who needs it, and death from haemorrhage in trauma is concentrated in the first hours [S1, high]. A false positive releases blood products that may be wasted and exposes the patient to transfusion risks [S2, moderate]. Most teams weight the false negative more heavily; the ratio of the two losses sets how low the activation threshold should sit [S3, high]. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning fails when losses are implicit, so a rule built for accuracy treats both errors as equal although their consequences differ by orders of magnitude [S3, high]. It also fails when a loss is defined on a proxy, for example on blood pressure error instead of on oxygen delivery, so minimizing loss pushes the proxy while the objective worsens, and when losses set by one stakeholder are presented as neutral (A52). [authoring judgment]

## 10. Observables and measurement
Losses are declared or elicited, not observed. Numerical losses may be in money, in quality-adjusted life years, or dimensionless; comparing or summing them requires compatible units (A43). Ordinal losses can only be compared. [S4, high]

## 11. Temporal behaviour
Losses can be time-dependent: the loss of delaying haemorrhage control grows with each minute because the patient moves along the shock trajectory [S1, high]. A time-dependent loss is a function of delay rather than a constant. [authoring judgment]

## 12. Clinical reasoning use
Question: how bad is each kind of mistake, and does the rule reflect that? The error from ignoring the class is accepting a rule tuned for overall accuracy when one error type is far worse than the other. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a loss is a declared weighting, and no drug or procedure acts on it directly.

## 14. Non-biological realization
A cost-sensitive classification loss in machine learning, where a missed fraud costs more than a false alert, or the quadratic cost term of a linear-quadratic regulator. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A function L: A × Θ → ℝ≥0 (action, state of the world) or L: Ω → ℝ≥0 (outcome), or an ordering on errors. Bayesian expected loss of action a: ρ(a) = E_{θ∼p}[L(a, θ)], which the Bayes action minimizes; a Bayes decision rule minimizes the Bayes risk, the expected loss averaged over the prior and the data [S4, high]. For a binary act/do-not-act decision with losses L_FP and L_FN, acting is preferred when p > L_FP / (L_FP + L_FN), which is the threshold of the treatment-threshold model [S3, high].

## 16. Parameters and ranges
- threshold implied by equal error losses | p*_equal | 0.5 | probability | [S3, high]
- threshold implied by a false negative judged nine times worse than a false positive | p*_9to1 | 0.1 | probability | [S3, high]

## 17. Computational realization
A `Loss` object: consequence or error set, value table or function, scale, unit, source and provenance, uncertainty. RT05 uses it to compute expected loss for candidate actions and to derive thresholds; the runtime refuses to sum losses in incompatible units and refuses to treat an ordinal loss as numeric. RT12 stores the version used for each decision so the threshold can be reconstructed. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names loss in its source basis or takes it directly as an argument.

## 19. Executable check
`validate_loss(l)` confirms a consequence or error set, scale, direction, unit and source. It refuses arithmetic across losses with incompatible units (A43), refuses expected-loss computation on an ordinal loss, and refuses a loss with no declared source.

## 20. Falsifier
If decisions derived from an explicitly declared loss were no better aligned with the declaring authority's own judgements than decisions from an accuracy-only rule, the explicit loss would add nothing.

## 21. Competency questions
- Which errors does this loss weight, how heavily, and who set the weights?
- What decision threshold does the loss ratio imply?
- Is the loss defined on the objective or on a proxy?

## 22. Axiom bindings
- A34 Semantic determinacy: a loss must declare its value domain, scale and unit.
- A43 Unit compatibility: losses are summed or compared only in compatible units.
- A52 Value plurality: loss weights set by one stakeholder are not value-neutral unless the rule and authority are explicit.

## 23. Source register
- S1: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; shock chapter (chapter/page not verified); verified 2026-12-18.
- S2: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S3: Pauker SG and Kassirer JP, 1980, The threshold approach to clinical decision making, New England Journal of Medicine 302(20):1109 to 1117.
- S4: Berger JO, Statistical Decision Theory and Bayesian Analysis, 2nd edition, 1985, Springer, New York, doi:10.1007/978-1-4757-4286-2, chapter 4 Bayesian Analysis (page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): BCSOR:090 has loss lets an outcome or option point to a loss, but there is no relation from a decision rule to the loss it minimizes; Decision rule BCSO:0273 carries this as an attribute. The class definition covers both consequence loss and decision-error loss; profiles must state which, because the same table can be read either way. The word "loss" collides with physiological loss classes (BCSO:0026, BCSO:0057).
Source check 2026-12-18: field 15 called E_{θ∼p}[L(a, θ)] the Bayes risk; in Berger (S4) that quantity is the Bayesian expected loss, and Bayes risk is the prior-averaged risk of a decision rule, so the terms were corrected.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
