---
id: BCSO:0821
label: Falsification test
module: M27
parent: Planned process
constraints: A10, A11, A30, A40
predicates: none
links:
  - BCSOR:112 BCSO:0113 | tests: exposes the hypothesis to possible refutation
  - BCSOR:041 BCSO:0842 | requires precondition: a testable prediction derived from the hypothesis and committed before the observations are obtained
  - BCSOR:035 BCSO:0115 | discriminates among: a test whose prediction differs across competing hypotheses removes some of them
  - BCSOR:075 BCSO:0100 | has result: the observation compared with the prediction, recorded as an evidence item
  - BCSOR:075 BCSO:0212 | has result: when the prediction fails, the result is a counterexample to the hypothesis
  - BCSOR:105 BCSO:0813 | triggers: a refutation triggers a knowledge update that moves the claim's status to refuted or narrows its scope
---
# BCSO:0821 Falsification test

## 1. Identity
ID BCSO:0821, label Falsification test, module M27 Knowledge Generation & Learning Systems, release parent Planned process (RC-3.0 draft, Tier 2).
Definition: "A planned process exposing a hypothesis to possible refutation by comparing a testable prediction with independently obtained observations."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A planned process: derive or commit a prediction, obtain observations independently of the hypothesis's fitting, compare, record the verdict. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: PROWESS-SHAM, designed to test whether the mortality benefit of drotrecogin alfa reported in PROWESS would recur; a bedside test of the hypothesis "this hypotension is hypovolaemic" by a fluid challenge with a predicted rise in stroke volume; a held-out test set evaluated once against a committed accuracy prediction.
- Study BCSO:0817: a falsification test may be a study, but a bedside challenge or a software test is not; the class is defined by the logic (prediction at risk), not by size.
- Model validation BCSO:0814: estimates performance against acceptance criteria; it is a falsification test only if a failing result would refute a stated claim.
- Replication attempt (BCSO:0837, Tier 2): tests whether a finding recurs; one kind of falsification test.
- Diagnostic test BCSO:0119: measures something about a patient; it becomes a falsification test only when a hypothesis predicts its result.
- Causal transport test BCSO:0265: tests a transport assumption specifically.

## 4. Necessary conditions
- A hypothesis and a prediction derived from it whose non-occurrence would count against it.
- Observations obtained independently of the data used to generate or fit the hypothesis.
- A comparison rule fixed before the comparison. If the rule can be chosen after the result, the hypothesis is not at risk.

## 5. Required attributes
- `test_id`, `hypothesis_ref`, `prediction_ref` (with time of commitment), `auxiliary_assumptions[]`, `observation_source` and independence statement, `comparison_rule` (threshold, interval, test statistic), `result_ref`, `verdict` (corroborated, refuted, inconclusive), `scope` of the verdict, `performed_at` (A02), `performed_by`.

## 6. Connections
- is_a Planned process (release parent, upper level).
- tests (BCSOR:112) BCSO:0113 Hypothesis.
- requires precondition (BCSOR:041) BCSO:0842 Testable prediction.
- discriminates among (BCSOR:035) BCSO:0115 Differential set.
- has result (BCSOR:075) BCSO:0100 Evidence item.
- has result (BCSOR:075) BCSO:0212 Counterexample, when the prediction fails.
- triggers (BCSOR:105) BCSO:0813 Knowledge update.

## 7. Domain profile bindings
Not warranted: falsification is a methodological role a test plays, and no terminology in a named domain profile codes it as a distinct concept.

## 8. Physiological exemplar
PROWESS reported 28-day mortality of 30.8 percent with placebo versus 24.7 percent with drotrecogin alfa [S2, high]. The hypothesis "drotrecogin alfa reduces 28-day mortality in septic shock" predicted a lower mortality in a new placebo-controlled trial. PROWESS-SHAM observed 26.4 percent with the drug versus 24.2 percent with placebo (relative risk 1.09, 95% CI 0.92 to 1.28) [S3, high]: the prediction failed and the hypothesis was refuted for that population. At the bedside, the hypothesis "this patient is fluid-responsive" predicts a rise in stroke volume after a fluid challenge; no rise refutes it for now and redirects treatment. [authoring judgment] on the bedside reading.

## 9. Failure and pathophysiology
A test fails as a falsification test when the hypothesis is not really at risk: prediction chosen after seeing data, flexible analysis, observations not independent of fitting (test-set reuse), or vague predictions that any result satisfies [S1, high] [S4, high]. A failed prediction can also be blamed on an auxiliary assumption (wrong population, wrong dose, poor fidelity) rather than the hypothesis; the record must name the auxiliaries so that the blame is explicit. [authoring judgment] on auxiliary bookkeeping.

## 10. Observables and measurement
The result observable is whatever the prediction names (mortality, stroke volume, accuracy). Process observables: whether the prediction was committed before the observations (preregistration timestamp), independence of the data, and the prespecified comparison rule [S4, high].

## 11. Temporal behaviour
Prediction commitment precedes observation; verdict follows comparison. The bedside test resolves in minutes; PROWESS-SHAM came about a decade after PROWESS [S2, high] [S3, high]. A corroborated hypothesis remains open to later tests. [authoring judgment]

## 12. Clinical reasoning use
Question: what observation would show my working hypothesis wrong, and have I looked? The error from ignoring the class is confirmation-seeking: accumulating consistent findings while never testing a prediction that could fail, which keeps a wrong diagnosis or therapy in place. [authoring judgment]

## 13. Intervention and pharmacological evidence
Drotrecogin alfa did not reduce mortality in septic shock when its prediction was tested in a new placebo-controlled trial [Evidence: RCT] [S3, high].

## 14. Non-biological realization
An adversarial or held-out test designed to break a model's claim: a committed prediction of accuracy on a sealed test set; a red-team probe for a claimed safety property; a property-based software test that searches for counterexamples. Mapping kind: functional; TM2. [authoring judgment]

## 15. Mathematical representation
Hypothesis H with auxiliaries A entails prediction P: (H ∧ A) ⊢ P. Observation O obtained independently. Comparison rule c(O, P) ∈ {consistent, inconsistent, inconclusive}, fixed before O. If inconsistent: ¬(H ∧ A), so ¬H or ¬A. Severity of the test: Pr(c = consistent | ¬H) small. [S1, high] for the logical form; [authoring judgment] on severity notation.

## 16. Parameters and ranges
- PROWESS-SHAM relative risk of 28-day death, drug vs placebo | RR_PROWESS_SHAM | 1.09 (0.92 to 1.28) | ratio | [S3, high]
- PROWESS absolute mortality reduction that generated the prediction | ARR_PROWESS | 0.061 | proportion | [S2, high]
- conventional significance level for a confirmatory comparison rule | alpha_test | 0.05 | probability | [authoring judgment]

## 17. Computational realization
A `FalsificationTest` record in RT06 (event-sourced state store) holding the hypothesis, the committed prediction with timestamp, auxiliaries and the comparison rule. RT05 (semantic validator) refuses a verdict when the prediction timestamp is later than the observation timestamp; RT07 (reasoning engine) uses refutations to prune the differential (A11 keeps survivors representable); RT12 replays the comparison. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0821 in its source basis; its refutations reach P017 ReassessmentRequired only through the evidence items and knowledge updates they produce.

## 19. Executable check
`validate_falsification_test(t)` requires hypothesis, prediction with commitment time, observation source with independence statement, comparison rule and verdict. It refuses a test whose prediction was committed after the observations, refuses observations that overlap the hypothesis's fitting data, and refuses a "refuted" verdict that names no auxiliary assumptions.

## 20. Falsifier
If hypotheses that had survived prespecified tests at risk of refutation proved no more reliable on later replication than hypotheses supported only by post hoc consistent findings, the epistemic value claimed for this class would be wrong.

## 21. Competency questions
- What prediction did this test put at risk, and when was it committed?
- Was the hypothesis refuted, or was an auxiliary assumption blamed?
- Which hypotheses in the differential survived which tests?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: the hypothesis and the test result are separate objects.
- A11 Differential preservation: hypotheses that survive remain represented; refuted ones are excluded by explicit reasoning.
- A30 Counterexample obligation: the test is the act of looking for the counterexample a claim must specify.
- A40 Falsifiability: the test is capable of showing no benefit or harm.

## 23. Source register
- S1: Popper KR, 1959, The Logic of Scientific Discovery, Hutchinson, London (English edition of Logik der Forschung, 1934); chapter and page to confirm.
- S2: Bernard GR et al., 2001, Efficacy and safety of recombinant human activated protein C for severe sepsis, New England Journal of Medicine 344(10):699 to 709.
- S3: Ranieri VM et al., 2012, Drotrecogin alfa (activated) in adults with septic shock, New England Journal of Medicine 366(22):2055 to 2064.
- S4: Nosek BA, Ebersole CR, DeHaven AC and Mellor DT, 2018, The preregistration revolution, Proceedings of the National Academy of Sciences 115(11):2600 to 2606.

## 24. Known gaps and limitations
Release finding: the definition requires "independently obtained observations", which excludes internal checks on the fitting data but leaves independence undefined (new sample, new site, new time); profiles must declare it. Testable prediction BCSO:0842 is linked by BCSOR:041 requires precondition, defined for actions and their preconditions; a "uses prediction" or "derived from hypothesis" relation for predictions would be cleaner. PROWESS and PROWESS-SHAM differed in population (severe sepsis versus septic shock), so the refutation is scoped; the auxiliary-assumption problem (Duhem-Quine) has no class. Preregistration BCSO:0848 is Tier 3 (wanted link: BCSOR:041 requires precondition BCSO:0848, Tier 3).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
