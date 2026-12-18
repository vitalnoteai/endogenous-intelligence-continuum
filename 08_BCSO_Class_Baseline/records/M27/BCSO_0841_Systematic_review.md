---
id: BCSO:0841
label: Systematic review
module: M27
parent: Planned process
constraints: A12, A13, A26, A30, A54
predicates: P006
links:
  - BCSOR:112 BCSO:0838 | tests: the review answers a prespecified research question from all eligible studies
  - BCSOR:059 BCSO:0840 | governed by: a prespecified, ideally registered, review protocol fixing eligibility, search and synthesis methods
  - BCSOR:104 BCSO:0817 | assesses: each included study is appraised for risk of bias
  - BCSOR:001 BCSO:0829 | has part: a meta-analysis, when studies are similar enough to pool
  - BCSOR:075 BCSO:0101 | has result: the appraised body of evidence, with a certainty rating per outcome
  - BCSOR:044 BCSO:0835 | precedes: guideline recommendations are developed from completed systematic reviews
  - BCSOR:105 BCSO:0819 | triggered by: in a living review, evidence surveillance detecting new studies triggers an update
---
# BCSO:0841 Systematic review

## 1. Identity
ID BCSO:0841, label Systematic review, module M27 Knowledge Generation & Learning Systems, release parent Planned process (RC-3.0 draft, Tier 2).
Definition: "A planned process that identifies, appraises and synthesises all studies meeting prespecified criteria for a research question using explicit, reproducible methods."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A planned process with ordered phases (protocol, search, screening, extraction, risk-of-bias appraisal, synthesis, certainty rating, report). It produces an evidence set and a report. The word is also used for the report; this class is the process, and the report is its output. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: the Cochrane review of antifibrinolytic drugs for acute traumatic injury; the Cochrane review of colloids versus crystalloids for fluid resuscitation; a guideline panel's evidence review for a PICO question; a living systematic review updated monthly.
- Meta-analysis BCSO:0829 (Tier 2): the statistical pooling step, optional within a review and possible without one (pooling a convenience set of trials is a meta-analysis, not a systematic review).
- Narrative review: no prespecified criteria or exhaustive search; not in this class.
- Study BCSO:0817: generates primary evidence; a review synthesizes studies. Some taxonomies count reviews as secondary studies; the release keeps them separate.
- Evidence surveillance BCSO:0819 (Tier 2): continuous monitoring of new evidence; it triggers review updates.
- Guideline BCSO:0822 (Tier 2): uses review results with values and resources to make recommendations.

## 4. Necessary conditions
- A research question and prespecified eligibility criteria.
- A search designed to identify all eligible studies, documented so it can be reproduced.
- Explicit appraisal of included studies and explicit synthesis methods.
Remove the exhaustive, reproducible search or the prespecified criteria and it is a narrative review.

## 5. Required attributes
- `question_ref`, `protocol_ref` and registration (PROSPERO or Cochrane), `eligibility`, `sources_searched[]` with dates and strategies, `screening_counts` (PRISMA flow), `included_studies[]`, `risk_of_bias[]` per study and tool, `synthesis_method` (meta-analysis, narrative synthesis without meta-analysis), `heterogeneity`, `certainty_per_outcome` (GRADE), `search_date`, `update_policy` (static or living), `reporting_standard` (PRISMA 2020).

## 6. Connections
- is_a Planned process (release parent, upper level).
- tests (BCSOR:112) BCSO:0838 Research question.
- governed by (BCSOR:059) BCSO:0840 Study protocol (the review protocol).
- assesses (BCSOR:104) BCSO:0817 Study.
- has part (BCSOR:001) BCSO:0829 Meta-analysis.
- has result (BCSOR:075) BCSO:0101 Evidence set.
- precedes (BCSOR:044) BCSO:0835 Recommendation.
- triggered by (BCSOR:105) BCSO:0819 Evidence surveillance.

## 7. Domain profile bindings
Not warranted: systematic reviews are identified by registry and database identifiers (PROSPERO, Cochrane review numbers), and no terminology code identifies the class.

## 8. Physiological exemplar
The Cochrane review of antifibrinolytic drugs for acute traumatic injury searched systematically for randomized trials, found that the evidence was dominated by CRASH-2, and concluded that tranexamic acid safely reduces mortality in bleeding trauma patients without increasing vascular occlusive events, with early treatment important [S4, moderate]. The Cochrane review of colloids versus crystalloids found that colloids make little or no difference to mortality in critically ill people needing fluid resuscitation [S5, moderate].

## 9. Failure and pathophysiology
Reviews fail by incomplete search (missing unpublished or non-English studies, producing publication bias), by changing eligibility after seeing results, by not appraising risk of bias, by pooling clinically heterogeneous studies, by double counting, and by becoming outdated as new trials appear [S1, high] [S3, high]. With about 75 trials and 11 systematic reviews published each day by 2010, keeping reviews current is a structural problem [S6, high].

## 10. Observables and measurement
Reporting completeness per the PRISMA 2020 checklist of 27 items [S2, high]; methodological quality per AMSTAR 2 [S3, high]; PRISMA flow counts; heterogeneity statistics (I², tau²) where pooled; certainty of evidence per outcome with GRADE. [authoring judgment]

## 11. Temporal behaviour
Months to more than a year from protocol to publication; results are current as of the search date and age from then on. Living reviews update continuously as new evidence appears. [authoring judgment]

## 12. Clinical reasoning use
Question: what does all the relevant evidence, appraised for bias, say about this question, and how certain is it? The error from ignoring the class is relying on the latest or most cited single study, or on a non-systematic review that selected studies to fit a conclusion [S1, high].

## 13. Intervention and pharmacological evidence
Tranexamic acid reduces death in bleeding trauma patients, according to a systematic review whose evidence was dominated by one large trial [Evidence: RCT] [S4, moderate]. Colloids make little or no difference to mortality compared with crystalloids in critically ill people [Evidence: RCT] [S5, moderate].

## 14. Non-biological realization
An exhaustive retrieval, appraisal and synthesis pipeline over a corpus: an agent that searches all sources with logged queries, screens by explicit criteria, scores each item's reliability, and synthesizes with a reproducible method. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Review = ⟨question Q, protocol Π, search S (sources, strings, date t_s), eligibility predicate e, included set I = {s ∈ S(t_s) : e(s)}, appraisal r: I → risk-of-bias levels, synthesis σ(I, r) → (estimates or narrative, heterogeneity), certainty per outcome⟩. Reproducibility: re-running S and e at t_s reproduces I. [authoring judgment]

## 16. Parameters and ranges
- PRISMA 2020 checklist items | n_PRISMA | 27 | items | [S2, high]
- trials published per day around 2010 | rate_trials_2010 | about 75 | trials per day | [S6, high]
- systematic reviews published per day around 2010 | rate_reviews_2010 | about 11 | reviews per day | [S6, high]

## 17. Computational realization
A `SystematicReview` planned process with a protocol, logged searches, screening decisions, risk-of-bias records and synthesis code. RT12 replays searches and synthesis from pinned versions; RT05 (semantic validator) refuses a review with no search date or eligibility criteria; RT11 (monitor) with evidence surveillance flags a review whose search date exceeds the profile's freshness limit. The resulting evidence set is what P006 evaluates. [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient: the evidence set produced by a systematic review is the input whose scope, freshness (search date), provenance and certainty P006 checks for a proposed use. P006 names Evidence set BCSO:0101, not BCSO:0841; the binding is by role. [authoring judgment]

## 19. Executable check
`validate_systematic_review(r)` requires question, protocol, eligibility, sources with search dates, screening counts, risk-of-bias assessments and a synthesis method. It refuses a review with no documented search strategy, refuses eligibility criteria dated after the search, refuses a pooled estimate without a heterogeneity assessment, and flags a review whose search date is older than the profile's freshness limit.

## 20. Falsifier
If conclusions from systematic reviews were found no more reliable (in agreement with later large trials, or reproducibility across independent teams) than conclusions from narrative reviews on the same questions, the methodological requirements of this class would not be adding value.

## 21. Competency questions
- Is there a systematic review answering this question, and how current is its search?
- How were included studies appraised, and how certain is the evidence per outcome?
- Has new evidence appeared since the search that could change the conclusion?

## 22. Axiom bindings
- A12 Uncertainty explicitness: certainty is rated per outcome.
- A13 Provenance requirement: every included study and judgment is traceable.
- A26 Audit reconstructability: search, screening and synthesis can be reconstructed.
- A30 Counterexample obligation: studies against the conclusion must be found and reported, not omitted.
- A54 Aggregation transparency: the rule for pooling or synthesizing studies is explicit.

## 23. Source register
- S1: Higgins JPT, Thomas J et al. (editors), 2023, Cochrane Handbook for Systematic Reviews of Interventions, version 6.4, Cochrane; chapter numbers to confirm.
- S2: Page MJ et al., 2021, The PRISMA 2020 statement: an updated guideline for reporting systematic reviews, BMJ 372:n71.
- S3: Shea BJ et al., 2017, AMSTAR 2: a critical appraisal tool for systematic reviews that include randomised or non-randomised studies of healthcare interventions, or both, BMJ 358:j4008.
- S4: Ker K, Roberts I, Shakur H, Coats TJ, 2015, Antifibrinolytic drugs for acute traumatic injury, Cochrane Database of Systematic Reviews, CD004896; issue and version to confirm.
- S5: Lewis SR et al., 2018, Colloids versus crystalloids for fluid resuscitation in critically ill people, Cochrane Database of Systematic Reviews, CD000567; issue to confirm.
- S6: Bastian H, Glasziou P, Chalmers I, 2010, Seventy-five trials and eleven systematic reviews a day: how will we ever keep up?, PLoS Medicine 7(9):e1000326.

## 24. Known gaps and limitations
Release finding: the definition says "all studies meeting prespecified criteria", which is an aim; in practice reviews include all studies found by a documented search. Reviews of observational, diagnostic or prognostic studies follow the same structure with different appraisal tools. BCSOR:059 governed by points at Study protocol BCSO:0840, whose definition is written for a study; a review protocol fits only loosely, and a Review protocol class does not exist. BCSOR:104 assesses is defined for outcome realizations, states or processes; applying it to risk-of-bias appraisal of studies is a stretch. Dissemination bias BCSO:0371 is Tier 3 (wanted link: BCSOR:098 has hazard or BCSOR:117 has quality BCSO:0371, Tier 3).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
