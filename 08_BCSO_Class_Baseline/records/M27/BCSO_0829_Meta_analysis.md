---
id: BCSO:0829
label: Meta-analysis
module: M27
parent: Planned process
constraints: A12, A13, A49, A50, A54
predicates: none
links:
  - BCSOR:075 BCSO:0262 | has result: the pooled effect estimate with its confidence or credible interval
  - BCSOR:117 BCSO:0361 | has quality: the between-study heterogeneity it estimates and must report
  - BCSOR:001 BCSO:0841 | part of: the quantitative synthesis step of a systematic review, when pooling is appropriate
  - BCSOR:112 BCSO:0113 | tests: the hypothesis of a non-null effect across the pooled studies
  - BCSOR:032 BCSO:0104 | has uncertainty: the uncertainty of the pooled estimate, including that from heterogeneity
---
# BCSO:0829 Meta-analysis

## 1. Identity
ID BCSO:0829, label Meta-analysis, module M27 Knowledge Generation & Learning Systems, release parent Planned process (RC-3.0 draft, Tier 2).
Definition: "A planned process statistically combining effect estimates from multiple studies to produce a pooled estimate and characterise heterogeneity."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A planned process: select estimates, choose a model (fixed or random effects), weight, pool, assess heterogeneity and bias, report. Its outputs are information artifacts. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: the meta-analysis of hydroxyethyl starch trials in critically ill patients requiring volume resuscitation; a cumulative meta-analysis of tranexamic acid in surgery; an individual-participant-data meta-analysis.
- Systematic review (BCSO:0841, Tier 2): identifies and appraises all eligible studies; a meta-analysis may be its quantitative step, or may be done without a systematic search (then it inherits selection bias).
- Study BCSO:0817: generates primary evidence; a meta-analysis combines estimates from studies.
- Causal effect estimate BCSO:0262: the pooled output, one kind of estimate.
- Aggregation rule BCSO:0277: the pooling model is an aggregation rule across studies (A54).
- Evidence set BCSO:0101: the inputs as a set; the meta-analysis is the computation over them.

## 4. Necessary conditions
- Effect estimates from two or more studies on a sufficiently similar question.
- A declared statistical model for combining them.
- A pooled estimate and a characterization of heterogeneity. Pooling without heterogeneity assessment, or a narrative summary without pooling, is not a meta-analysis in this sense.

## 5. Required attributes
- `ma_id`, `question` (PICO), `included_studies[]` with estimates and variances, `effect_measure` (risk ratio, odds ratio, mean difference), `model` (fixed effect, random effects with estimator), `pooled_estimate` and interval, `heterogeneity` (Q, tau-squared, I-squared, prediction interval), `sensitivity_analyses[]`, `small_study_bias_assessment`, `certainty` (GRADE), `performed_at` (A02), `protocol_ref`.

## 6. Connections
- is_a Planned process (release parent, upper level).
- has result (BCSOR:075) BCSO:0262 Causal effect estimate: the pooled estimate.
- has quality (BCSOR:117) BCSO:0361 Between-study heterogeneity.
- part of (BCSOR:001) BCSO:0841 Systematic review.
- tests (BCSOR:112) BCSO:0113 Hypothesis.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.

## 7. Domain profile bindings
Reporting binds to PRISMA 2020 in a health-research profile [S6, high]; methods bind to the Cochrane Handbook [S4, high].

## 8. Physiological exemplar
Hydroxyethyl starch in shock and critical illness. A meta-analysis pooled randomized trials comparing starch with other resuscitation fluids; after excluding seven trials by an investigator whose research had been retracted, starch was associated with increased mortality (relative risk 1.09, 95% CI 1.02 to 1.17) and more renal replacement therapy [S5, moderate]. The sensitivity analysis excluding retracted work is part of the meta-analysis: it changed what the pooled evidence showed. The exemplar connects to the haemorrhagic shock case, where choice of resuscitation fluid is a recurring decision. [authoring judgment]

## 9. Failure and pathophysiology
Meta-analyses fail by pooling incompatible studies (clinical heterogeneity hidden behind a single number), by publication and small-study bias, by including fraudulent or retracted trials, by choosing a fixed-effect model when true effects vary, by double counting, and by over-precise confidence intervals that ignore heterogeneity [S4, high] [S5, high]. The DerSimonian-Laird random-effects estimator can understate uncertainty when there are few studies [S4, moderate].

## 10. Observables and measurement
Pooled estimate and interval; heterogeneity by Cochran's Q, tau-squared and I-squared [S2, high]; I-squared values of about 25, 50 and 75 percent were proposed as low, moderate and high [S3, high]; prediction intervals; funnel-plot asymmetry for small-study effects [S4, high].

## 11. Temporal behaviour
A meta-analysis is a snapshot at its search date; cumulative and living meta-analyses re-pool as trials appear. A pooled estimate can change sign or significance as studies are added or removed, as in the starch example [S5, high].

## 12. Clinical reasoning use
Question: what do all comparable studies together show, how consistent are they, and how certain is the pooled answer? The error from ignoring the class is relying on the single most memorable trial, or trusting a pooled number without its heterogeneity and the studies behind it. [authoring judgment]

## 13. Intervention and pharmacological evidence
Hydroxyethyl starch for volume resuscitation in critically ill patients was associated with increased mortality in pooled randomized trials [Evidence: RCT] [S5, moderate]; the tag reflects the design of the pooled studies.

## 14. Non-biological realization
Pooling results across runs, sites or environments: combining benchmark scores across seeds with a random-effects model, aggregating A/B test results across markets, or ensembling estimates from several evaluation campaigns while reporting between-run variance. Mapping kind: functional; TM2, since the statistics are identical. [authoring judgment]

## 15. Mathematical representation
Study estimates y_i with within-study variances v_i, i = 1..k. Fixed effect: θ̂ = Σ w_i y_i / Σ w_i, w_i = 1/v_i. Random effects: y_i ~ N(θ, v_i + τ²), w_i* = 1/(v_i + τ²). Cochran's Q = Σ w_i (y_i − θ̂)²; I² = max(0, (Q − (k − 1))/Q) [S2, high]; DerSimonian-Laird τ̂² = max(0, (Q − (k − 1)) / (Σ w_i − Σ w_i²/Σ w_i)) [S1, high].

## 16. Parameters and ranges
- pooled mortality relative risk, hydroxyethyl starch vs other fluids, retracted trials excluded | RR_HES_pooled | 1.09 (1.02 to 1.17) | ratio | [S5, moderate]
- I-squared values proposed as low, moderate and high heterogeneity | I2_bands | 25, 50 and 75 | percent | [S3, high]
- between-study variance of true effects | tau2 | (Q − (k − 1)) / (Σw − Σw²/Σw), truncated at 0 | squared effect-measure units | [S1, high]

## 17. Computational realization
A `MetaAnalysis` record in RT06 (event-sourced state store) with pinned study estimates, model choice and outputs. RT04 (type and unit checker) refuses pooling of estimates on different effect measures or scales without conversion; RT05 (semantic validator) refuses a pooled estimate with no heterogeneity statistics and flags included studies whose status is retracted; RT12 replays the pooling from pinned inputs. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0829 in its source basis; its pooled estimates reach P006 EvidenceSufficient as evidence items, not as processes.

## 19. Executable check
`validate_meta_analysis(m)` requires at least two included estimates, a declared effect measure and model, the pooled estimate with interval and heterogeneity statistics. It refuses pooling of estimates on incompatible effect measures, refuses a result that omits heterogeneity, and refuses inclusion of a study whose status is retracted unless a sensitivity analysis excluding it is reported.

## 20. Falsifier
If pooled estimates from meta-analyses predicted the results of subsequent large trials no better than the largest single prior trial did, the claim that statistical combination accumulates evidence would be wrong for those questions.

## 21. Competency questions
- What is the pooled effect, with what interval and heterogeneity?
- Which studies were included, and does the result survive excluding high-risk or retracted ones?
- Which model and estimator were used?

## 22. Axiom bindings
- A12 Uncertainty explicitness: heterogeneity and imprecision are reported, not collapsed into a point estimate.
- A13 Provenance requirement: each pooled input traces to its study and extraction.
- A49 Estimand declaration: the pooled effect names its population, contrast, outcome and measure.
- A50 Transportability burden: pooling across populations assumes the effect transports; heterogeneity tests that assumption.
- A54 Aggregation transparency: the pooling rule is declared and its uncertainty preserved.

## 23. Source register
- S1: DerSimonian R and Laird N, 1986, Meta-analysis in clinical trials, Controlled Clinical Trials 7(3):177 to 188.
- S2: Higgins JPT and Thompson SG, 2002, Quantifying heterogeneity in a meta-analysis, Statistics in Medicine 21(11):1539 to 1558.
- S3: Higgins JPT, Thompson SG, Deeks JJ and Altman DG, 2003, Measuring inconsistency in meta-analyses, BMJ 327(7414):557 to 560.
- S4: Higgins JPT et al. (eds), 2019, Cochrane Handbook for Systematic Reviews of Interventions, 2nd edition, Wiley; chapter 10; edition and page to confirm.
- S5: Zarychanski R et al., 2013, Association of hydroxyethyl starch administration with mortality and acute kidney injury in critically ill patients requiring volume resuscitation: a systematic review and meta-analysis, JAMA 309(7):678 to 688.
- S6: Page MJ et al., 2021, The PRISMA 2020 statement: an updated guideline for reporting systematic reviews, BMJ 372:n71.

## 24. Known gaps and limitations
Release finding: the definition says "effect estimates", which excludes meta-analysis of diagnostic accuracy or prognostic performance (common in model evaluation); a profile should read "estimates". There is no relation from a meta-analysis to the Aggregation rule BCSO:0277 it applies (BCSOR:095 aggregated by runs from the lower-scale elements, not from the process); wanted relation: "uses aggregation rule". The pooled relative risk for starch is graded moderate because I cite it from memory of the paper. BCSOR:075 has result is defined for observation acts; its use for a synthesis process follows BCSO:0817.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
