---
id: BCSO:0371
label: Dissemination bias
module: M07
parent: BCSO:0108
constraints: A12, A13, A15
predicates: none
links:
  - BCSOR:117 BCSO:0101 | quality of: the bias inheres in an accumulated evidence set whose membership depended on results
  - BCSOR:026 BCSO:0258 | mediated by: a selection mechanism acting on which studies or outcomes are published, reported or made available
  - BCSOR:104 BCSO:0841 | assessed by: systematic reviews assess risk of bias due to missing results
  - BCSOR:027 BCSO:0848 | moderated by: prospective registration makes unpublished studies and switched outcomes visible, reducing the bias's effect
  - BCSOR:025 BCSO:0829 | contributes to: a pooled estimate inflated toward benefit when negative studies are missing
---
# BCSO:0371 Dissemination bias

## 1. Identity
ID BCSO:0371, label Dissemination bias, module M07 Observation & Evidence, release parent BCSO:0108 Bias (RC-3.0 draft, Tier 3).
Definition: "A bias in which publication, reporting or availability of results depends on their direction, size or significance."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality (systematic deviation) of an evidence base, arising from a selection process acting on results. Parent Bias fits. [authoring judgment]

## 3. Scope and distinctions
Kinds: publication bias (whole studies unpublished), time-lag bias, selective outcome reporting, selective analysis reporting, location and language bias, citation bias [S1, high] [S2, high].
- Bias BCSO:0108: parent; dissemination bias acts after results exist, not in their generation.
- Selection mechanism BCSO:0258: the mechanism; dissemination bias is its consequence for the evidence base.
- Multiplicity BCSO:0365: inflates false positives within an analysis; dissemination bias filters which analyses are seen. They compound.
- Between-study heterogeneity BCSO:0361: genuine variation in effects; small-study effects in a funnel plot can be heterogeneity or dissemination bias.
- Missingness BCSO:0105: missing data within a study; dissemination bias is missing results across the literature.

## 4. Necessary conditions
- A population of results (studies, outcomes, analyses) generated.
- A dependence of their dissemination on direction, size or significance.
- A resulting evidence set that differs systematically from the full set. If dissemination were independent of results, missing studies would reduce precision but not bias.

## 5. Required attributes
- `evidence_set_ref`, `kind` (publication, outcome reporting, time lag, location), `detection_method` (registry comparison, funnel plot, regulatory documents), `estimated_direction`, `estimated_magnitude` (if any), `assessment_tool` (for example ROB-ME), `assessor`, `date`.

## 6. Connections
- is_a BCSO:0108 Bias (release parent).
- quality of (BCSOR:117) BCSO:0101 Evidence set.
- mediated by (BCSOR:026) BCSO:0258 Selection mechanism.
- assessed by (BCSOR:104) BCSO:0841 Systematic review.
- moderated by (BCSOR:027) BCSO:0848 Preregistration.
- contributes to (BCSOR:025) BCSO:0829 Meta-analysis: a biased pooled estimate.

## 7. Domain profile bindings
Not warranted: dissemination bias is a methodological concept appraised by review tools; no terminology code identifies it.

## 8. Physiological exemplar
Not a physiological entity. Clinical case: of 74 FDA-registered antidepressant trials, 37 of 38 judged positive by the FDA were published as positive, while of 36 negative or questionable trials 22 were unpublished and 11 were published as if positive; the published literature showed 94 percent positive trials against 51 percent in the FDA data, and effect sizes about 32 percent larger [S3, high]. For the shock case, a meta-analysis of vasopressor strategies built only from published trials would inherit the same risk unless registries and regulatory reviews are searched. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning fails when a meta-analysis or guideline is built only from published reports, when outcome reporting bias inside published trials is missed, and when funnel-plot asymmetry is read as proof of publication bias rather than one of several causes of small-study effects [S4, high] [S5, high].

## 10. Observables and measurement
Comparison of registered with published studies and outcomes; regulatory review documents; funnel plots and asymmetry tests (Egger regression), meaningful only with at least about 10 studies [S4, high] [S6, high]; empirical studies showing that studies with significant results are more likely to be published [S2, high].

## 11. Temporal behaviour
Accumulates as results are generated and selectively published; time-lag bias means early literature is more positive than later literature [S1, high].

## 12. Clinical reasoning use
Question: is the evidence I can see a fair sample of the evidence that exists? The error from ignoring it is overestimating benefit and underestimating harm from published literature [S3, high].

## 13. Intervention and pharmacological evidence
Prospective trial registration and results reporting reduce dissemination bias, and systematic reviews should search registries and regulatory sources [Evidence: expert consensus] [S1, high] [S6, high]. Selective publication inflated apparent antidepressant efficacy [Evidence: observational] [S3, high].

## 14. Non-biological realization
Survivorship in reported machine-learning benchmarks: methods and runs that beat the state of the art are published, failures are not, and leaderboards overstate expected gains; training corpora filtered by popularity carry a similar selection. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Let results r_i with effect estimates θ̂_i be generated, and published with probability p(θ̂_i, SE_i) increasing in θ̂_i / SE_i. The published-set estimator E[θ̂ | published] ≠ θ when p depends on θ̂. Egger test: regress θ̂_i / SE_i on 1 / SE_i; a non-zero intercept indicates small-study asymmetry [S4, high]. [authoring judgment]

## 16. Parameters and ranges
- antidepressant trials appearing positive, published literature versus FDA data | p_pos_pub_vs_FDA | 0.94 vs 0.51 | proportion | [S3, high]
- minimum studies for funnel-plot asymmetry tests | k_min_funnel | about 10 | studies | [S6, high]

## 17. Computational realization
A `DisseminationBiasAssessment` attached to an evidence set, with registry-comparison results and asymmetry statistics. RT07 (reasoning engine) down-weights an evidence set at high risk; RT05 (semantic validator) refuses a synthesis that declares no search of registries for a question where trials should be registered. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Dissemination bias in its source basis; it bears on the integrity and uncertainty policy inside P006 rather than being an argument.

## 19. Executable check
`assess_dissemination(es)` requires a declared search of registries or regulatory sources. It refuses a funnel-plot test with fewer than the profile minimum of studies, refuses an evidence set labelled low-risk without a registry comparison, and refuses to read funnel asymmetry alone as proof of publication bias.

## 20. Falsifier
If, across fields, published and unpublished (registry-identified) studies showed the same distribution of effect directions and sizes, dissemination bias would not be distorting the evidence base there.

## 21. Competency questions
- How many registered studies on this question are unpublished or report different outcomes?
- Is there small-study asymmetry, and what else could explain it?
- How much would the pooled estimate change with the missing results?

## 22. Axiom bindings
- A12 Uncertainty explicitness: the risk of missing results is represented, not ignored.
- A13 Provenance requirement: the search sources of an evidence set are traceable.
- A15 Association non-equivalence: an association surviving selective publication is weaker evidence than it appears.

## 23. Source register
- S1: Song F, Parekh S, Hooper L et al., 2010, Dissemination and publication of research findings: an updated review of related biases, Health Technology Assessment 14(8).
- S2: Dwan K, Altman DG, Arnaiz JA et al., 2008, Systematic review of the empirical evidence of study publication bias and outcome reporting bias, PLoS ONE 3(8):e3081.
- S3: Turner EH, Matthews AM, Linardatos E, Tell RA, Rosenthal R, 2008, Selective publication of antidepressant trials and its influence on apparent efficacy, New England Journal of Medicine 358(3):252 to 260.
- S4: Egger M, Davey Smith G, Schneider M, Minder C, 1997, Bias in meta-analysis detected by a simple, graphical test, BMJ 315(7109):629 to 634.
- S5: Chan AW, Hróbjartsson A, Haahr MT, Gøtzsche PC, Altman DG, 2004, Empirical evidence for selective reporting of outcomes in randomized trials: comparison of protocols to published articles, JAMA 291(20):2457 to 2465.
- S6: Sterne JAC, Sutton AJ, Ioannidis JPA et al., 2011, Recommendations for examining and interpreting funnel plot asymmetry in meta-analyses of randomised controlled trials, BMJ 343:d4002.

## 24. Known gaps and limitations
Release finding: definition and parent fit. Systematic review BCSO:0841 asked for has hazard or has quality BCSO:0371; this record writes BCSOR:104 assessed by BCSO:0841 (an assessment relation defined for outcome realizations, states or processes, stretched to a quality) and BCSOR:117 quality of BCSO:0101 Evidence set, where the bias honestly inheres. BCSOR:025 contributes to BCSO:0829 reads causally into a process; the bias contributes to the pooled estimate the meta-analysis produces, which has no class of its own. Wished relation: "discounts" (bias to the finding it weakens). Sources cited from knowledge, not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
