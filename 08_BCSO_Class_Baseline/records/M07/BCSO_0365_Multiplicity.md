---
id: BCSO:0365
label: Multiplicity
module: M07
parent: Quality
constraints: A12, A15, A40
predicates: none
links:
  - BCSOR:117 BCSO:0817 | quality of: multiplicity inheres in a study's analysis (many endpoints, subgroups, looks or comparisons)
  - BCSOR:025 BCSO:0833 | multiplicity in model selection contributes to overfitting
  - BCSOR:027 BCSO:0840 | moderated by: pre-specification in a study protocol and declared adjustment limit the false-positive inflation
---
# BCSO:0365 Multiplicity

## 1. Identity
ID BCSO:0365, label Multiplicity, module M07 Observation & Evidence, release parent Quality (upper level), tier 2.
Release definition (RC-3.0 draft): "A quality of an analysis in which multiple comparisons, endpoints, looks or subgroups inflate the probability of false-positive conclusions."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality of an analysis plan or analysis as performed. Parent Quality fits. It is countable (number and dependence of tests) and has a consequence (inflated family-wise error) that can be computed. [authoring judgment]

## 3. Scope and distinctions
An instance names the analysis, the family of tests, their number and dependence, and the adjustment applied: "a trial reporting 24 subgroup analyses of mortality without adjustment".
- Bias BCSO:0108: systematic error in each estimate. Test: would each test be valid alone? Under multiplicity each test may be valid; the family is not.
- Overfitting BCSO:0833 (Tier 2): a model property; multiplicity is a main driver of it in model selection, but is a quality of the analysis.
- Noise BCSO:0107: the random error that multiplicity exploits.
- Evidence quality BCSO:0102: overall trustworthiness; multiplicity is one factor in it.

## 4. Necessary conditions
- More than one test or comparison bearing on a conclusion (endpoints, subgroups, interim looks, model variants).
- A conclusion drawn from whichever tests are significant.
- No adjustment, or an adjustment that does not cover the full family actually tested.

## 5. Required attributes
- `analysis_ref`, `family` (declared set of hypotheses), `k` (number of tests, including those not reported), `dependence`, `alpha_nominal`, `error_rate_controlled` (FWER, FDR, none), `method` (Bonferroni, Holm, Benjamini-Hochberg, alpha spending), `prespecified` (yes or no).

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0817 Study.
- contributes to (BCSOR:025) BCSO:0833 Overfitting.
- moderated by (BCSOR:027) BCSO:0840 Study protocol: pre-specification and alpha allocation.

## 7. Domain profile bindings
Not warranted: multiplicity is a statistical quality; reporting standards name it, but no terminology codes it.

## 8. Physiological exemplar
In the ISIS-2 trial, aspirin reduced vascular mortality after myocardial infarction overall, but a deliberately silly subgroup analysis by astrological birth sign showed no benefit in patients born under Gemini or Libra, illustrating how subgroup multiplicity generates spurious findings [S1, high]. With 20 independent tests at α = 0.05, the chance of at least one false positive is about 64% [S2, high].

## 9. Failure and pathophysiology
Reasoning fails when a significant subgroup or secondary endpoint is reported as a discovery without counting the tests run, when interim looks stop a trial early on a random high, and when hyperparameter or feature searches report the best of many runs as the expected performance [S2, high] [S3, high].

## 10. Observables and measurement
Count of tests (from protocol and analysis code), dependence among them, the error rate controlled, and adjusted p-values or adjusted significance thresholds [S2, high] [S4, high].

## 11. Temporal behaviour
Multiplicity accumulates over a study's life: each interim analysis and each post hoc comparison adds to the family. Group-sequential designs spend α across looks so that the overall error stays at the nominal level [S3, high].

## 12. Clinical reasoning use
Question: how many tries produced this significant result? Ignoring the class lets a chance subgroup finding change practice, or a model's best benchmark result be taken as its true performance. [authoring judgment]

## 13. Intervention and pharmacological evidence
Regulatory and methodological guidance requires pre-specified primary endpoints and control of the family-wise error for confirmatory claims, and treats unadjusted subgroup findings as hypothesis-generating [Evidence: expert consensus] [S2, high] [S5, moderate].

## 14. Non-biological realization
Benchmark and hyperparameter search: evaluating many configurations on one test set and reporting the best inflates the apparent gain; a held-out set used once restores validity [authoring judgment]. Mapping kind: identity/reuse; TM0.

## 15. Mathematical representation
For k independent tests each at level α under the global null, FWER = 1 − (1 − α)^k. Bonferroni controls FWER at α by testing each at α/k [S2, high]. Benjamini-Hochberg controls the false discovery rate at q by ordering p-values p_(1) ≤ … ≤ p_(k) and rejecting all up to the largest i with p_(i) ≤ i·q/k [S4, high]. O'Brien-Fleming boundaries spend little α at early looks [S3, high].

## 16. Parameters and ranges
- family-wise error rate for k independent tests | FWER | 1 − (1 − alpha)^k | probability | [S2, high]
- FWER for 20 independent tests at alpha 0.05 | FWER_20 | about 0.64 | probability | [S2, high]
- Bonferroni per-test threshold | alpha_bonf | alpha / k | probability | [S2, high]

## 17. Computational realization
A `Multiplicity` descriptor on each analysis `{family, k, dependence, method, error_rate, prespecified}`. RT05 (semantic validator) refuses to label a result confirmatory when it lies outside the pre-specified family or lacks adjustment; RT07 (reasoning engine) down-weights unadjusted secondary findings as evidence. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Multiplicity; it bears on the uncertainty policy inside P006 EvidenceSufficient rather than being an argument.

## 19. Executable check
`confirmatory(result, analysis)` refuses when k is undeclared, refuses an unadjusted p-value from a family with k > 1 as confirmatory, and refuses a post hoc subgroup as anything but hypothesis-generating.

## 20. Falsifier
If unadjusted significant secondary and subgroup findings replicated in independent studies as often as pre-specified, adjusted primary findings, the multiplicity penalty would be unwarranted in that domain.

## 21. Competency questions
- How many tests were run to produce this result, including unreported ones?
- What error rate does the adjustment control?
- Was this comparison pre-specified?

## 22. Axiom bindings
- A12 Uncertainty explicitness: inflated false-positive risk is represented, not hidden.
- A15 Association non-equivalence: a significant association found by search is weaker still.
- A40 Falsifiability: claims of benefit need tests capable of showing none, which multiplicity undermines.

## 23. Source register
- S1: ISIS-2 (Second International Study of Infarct Survival) Collaborative Group, 1988, Randomised trial of intravenous streptokinase, oral aspirin, both, or neither among 17,187 cases of suspected acute myocardial infarction: ISIS-2, Lancet 2(8607):349 to 360.
- S2: Bland JM and Altman DG, 1995, Multiple significance tests: the Bonferroni method, BMJ 310(6973):170.
- S3: O'Brien PC and Fleming TR, 1979, A multiple testing procedure for clinical trials, Biometrics 35(3):549 to 556.
- S4: Benjamini Y and Hochberg Y, 1995, Controlling the false discovery rate: a practical and powerful approach to multiple testing, Journal of the Royal Statistical Society Series B 57(1):289 to 300.
- S5: Sun X, Briel M, Walter SD and Guyatt GH, 2010, Is a subgroup effect believable? Updating criteria to evaluate the credibility of subgroup analyses, BMJ 340:c117.

## 24. Known gaps and limitations
The 64% figure assumes independent tests; correlated endpoints give less inflation. The release has no relation from multiplicity to the conclusions it undermines (it is not evidence against them, but a reason to discount them). Wished relation: "discounts" or "weakens credibility of" (analysis quality to finding).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
