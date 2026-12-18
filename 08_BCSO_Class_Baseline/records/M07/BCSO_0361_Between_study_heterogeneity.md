---
id: BCSO:0361
label: Between-study heterogeneity
module: M07
parent: Quality
constraints: A31, A49, A50, A54
predicates: none
links:
  - BCSOR:117 BCSO:0101 | quality of: heterogeneity inheres in a set of study results about one effect
  - BCSOR:025 BCSO:0104 | heterogeneity contributes to uncertainty about the effect in a new setting beyond the pooled confidence interval
  - BCSOR:030 BCSO:0264 | substantial unexplained heterogeneity is evidence against the assumption that the effect transports unchanged
  - BCSOR:102 BCSO:0257 | indicator of: heterogeneity indicates that some effect modifier differs across study populations
---
# BCSO:0361 Between-study heterogeneity

## 1. Identity
ID BCSO:0361, label Between-study heterogeneity, module M07 Observation & Evidence, release parent Quality (upper level), tier 2.
Release definition (RC-3.0 draft): "A quality denoting variation in true effects across studies beyond that expected from sampling error."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality of a body of evidence about one estimand: the spread of true study effects. Parent Quality fits. Statistics such as τ², Q and I² are estimates of it, not the quality itself. [authoring judgment]

## 3. Scope and distinctions
An instance names the evidence set, the estimand and effect measure, and an estimate of heterogeneity with its uncertainty: "τ² for the log odds ratio of mortality across 12 trials of early goal-directed therapy".
- Evidence conflict BCSO:0106: material disagreement between items. Test: is the variation in true effects (heterogeneity), or are two items incompatible about one fact (conflict)? Heterogeneity can be fully explained without either study being wrong.
- Noise BCSO:0107 and sampling error: within-study random error; heterogeneity is what remains after it is accounted for.
- Bias BCSO:0108: systematic error within studies; bias that differs between studies can masquerade as heterogeneity.
- Effect modifier BCSO:0257: a cause of heterogeneity, not the variation itself.
- Meta-analysis BCSO:0829 (Tier 2): the process that estimates it.

## 4. Necessary conditions
- Two or more studies estimating the same declared estimand on the same effect scale.
- Variation in their true effects, inferred beyond within-study sampling error.
- A declared effect scale (heterogeneity on the risk difference scale may vanish on the ratio scale).

## 5. Required attributes
- `evidence_set_ref`, `estimand_ref` (A49), `effect_scale`, `tau2` with confidence interval, `I2` with interval, `Q` and degrees of freedom, `prediction_interval`, `explained_by[]` (covariates, subgroups), `model` (random-effects estimator).

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0101 Evidence set.
- contributes to (BCSOR:025) BCSO:0104 Uncertainty: the prediction interval is wider than the pooled confidence interval.
- evidence against (BCSOR:030) BCSO:0264 Transportability assumption.
- indicator of (BCSOR:102) BCSO:0257 Effect modifier.
- Incoming: Meta-analysis BCSO:0829 has it as a quality it must report.

## 7. Domain profile bindings
Not warranted: heterogeneity is a statistical quality of evidence sets; no clinical terminology codes it, and methods guidance names the statistics instead.

## 8. Physiological exemplar
Trials of a resuscitation strategy in septic shock run in different eras and health systems show different true effects, because usual care, baseline severity and time to antibiotics differ; a meta-analysis estimates τ² and reports I², the proportion of total variability due to heterogeneity rather than chance [S1, high] [S2, high]. Cochrane guidance gives rough bands: 0 to 40% might not be important, 30 to 60% moderate, 50 to 90% substantial, 75 to 100% considerable, with overlap because interpretation depends on effect size and direction [S3, high].

## 9. Failure and pathophysiology
Reasoning fails when I² is read as the amount of heterogeneity (it is a proportion and rises with study precision even when τ² is small), when a non-significant Q test is read as homogeneity with few studies (low power), and when a pooled average is applied to a setting whose true effect may lie anywhere in the prediction interval [S1, high] [S4, high].

## 10. Observables and measurement
Cochran's Q compared with its degrees of freedom; τ² by DerSimonian-Laird, REML or Paule-Mandel estimators; I² = (Q − df)/Q; the 95% prediction interval for a new study's true effect [S1, high] [S4, high] [S5, high].

## 11. Temporal behaviour
Not warranted: heterogeneity is a property of an evidence set at a declared version; it changes only when studies are added, which is versioning, not temporal behaviour.

## 12. Clinical reasoning use
Question: does the pooled result apply to my patient or setting? High unexplained heterogeneity says the average may not, and points to look for effect modifiers that match the local population. Ignoring it turns an average across different settings into a precise-looking local prediction. [authoring judgment]

## 13. Intervention and pharmacological evidence
GRADE rates the certainty of evidence down for unexplained inconsistency between studies, which lowers the strength with which a guideline can recommend an intervention [Evidence: guideline] [S6, high].

## 14. Non-biological realization
Across-environment variance of a model's effect: an intervention to a recommender gives different true uplift in different markets; random-effects pooling of A/B tests across markets estimates τ² [authoring judgment]. Mapping kind: identity/reuse (same statistics); TM0 for claims about any particular system.

## 15. Mathematical representation
Random-effects model: y_i = θ_i + ε_i, θ_i ~ N(μ, τ²), ε_i ~ N(0, v_i). Q = Σ w_i (y_i − ȳ_w)², w_i = 1/v_i; DerSimonian-Laird τ²_DL = max(0, (Q − (k − 1)) / (Σ w_i − Σ w_i² / Σ w_i)); I² = max(0, (Q − (k − 1))/Q); approximate 95% prediction interval μ̂ ± t_{k−2} · √(τ̂² + SE(μ̂)²) [S1, high] [S4, high] [S5, high].

## 16. Parameters and ranges
- between-study variance of true effects | tau2 | 0 or more; scale-specific | squared effect-measure units | [S5, high]
- proportion of variability due to heterogeneity | I2 | 0 to 100 | % | [S2, high]
- I² band that might not be important | I2_low | 0 to 40 | % | [S3, high]
- I² band of considerable heterogeneity | I2_considerable | 75 to 100 | % | [S3, high]

## 17. Computational realization
A `Heterogeneity` object attached to each pooled estimate: `{evidence_set_ref, estimand_ref, scale, tau2, tau2_ci, I2, I2_ci, Q, df, prediction_interval, estimator}`. RT05 (semantic validator) refuses to present a pooled estimate as applicable to a target profile without its prediction interval when τ² > 0; RT07 (reasoning engine) uses the prediction interval, not the confidence interval, for individual-setting expectations. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Between-study heterogeneity; it is read as part of uncertainty policy within P006 EvidenceSufficient rather than as an argument.

## 19. Executable check
`pool(studies)` refuses to pool estimates of different estimands or effect scales, refuses to report I² without an interval when k < 10, and refuses to label a fixed-effect pooled estimate as applicable to a new setting when τ² is estimated above zero.

## 20. Falsifier
If prediction intervals from random-effects pooling covered the true effects of subsequent large studies no better than the pooled confidence intervals did, the heterogeneity estimate is not carrying the information claimed.

## 21. Competency questions
- Do these studies estimate one effect or a distribution of effects?
- What range of effects should I expect in a new setting?
- Which study-level factors explain the heterogeneity?

## 22. Axiom bindings
- A31 Boundary-condition obligation: heterogeneity marks where a pooled claim stops holding.
- A49 Estimand declaration: heterogeneity is defined only for one estimand on one scale.
- A50 Transportability burden: heterogeneity bears directly on transport to a new population.
- A54 Aggregation transparency: pooling must keep the between-study variance, not hide it.

## 23. Source register
- S1: Higgins JPT and Thompson SG, 2002, Quantifying heterogeneity in a meta-analysis, Statistics in Medicine 21(11):1539 to 1558.
- S2: Higgins JPT, Thompson SG, Deeks JJ and Altman DG, 2003, Measuring inconsistency in meta-analyses, BMJ 327(7414):557 to 560.
- S3: Deeks JJ, Higgins JPT and Altman DG (eds Higgins JPT, Thomas J et al.), Cochrane Handbook for Systematic Reviews of Interventions, version 6, chapter 10, Analysing data and undertaking meta-analyses, section on identifying and measuring heterogeneity (version and section number to confirm).
- S4: Riley RD, Higgins JPT and Deeks JJ, 2011, Interpretation of random effects meta-analyses, BMJ 342:d549.
- S5: DerSimonian R and Laird N, 1986, Meta-analysis in clinical trials, Controlled Clinical Trials 7(3):177 to 188.
- S6: Guyatt GH, Oxman AD, Kunz R et al., 2011, GRADE guidelines: 7. Rating the quality of evidence: inconsistency, Journal of Clinical Epidemiology 64(12):1294 to 1302.

## 24. Known gaps and limitations
Release finding: heterogeneity is a quality, but the links that matter (evidence against transportability, indicator of effect modification) are carried by its estimate, an information artifact; the release relations' domains fit the estimate better than the quality. A class "heterogeneity estimate" may be wanted. The septic shock example in field 8 is illustrative; no specific meta-analysis value is quoted.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
