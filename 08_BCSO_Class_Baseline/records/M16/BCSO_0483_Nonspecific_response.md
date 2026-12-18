---
id: BCSO:0483
label: Nonspecific response
module: M16
parent: BCSO:0148
constraints: A03, A14, A15
predicates: none
links:
  - BCSOR:020 BCSO:0783 | the response is to context (ritual of care, expectation, attention), not to the intervention's mechanism
  - BCSOR:011 BCSO:0480 | estimated by: the response in a placebo, sham or no-treatment comparator arm estimates the nonspecific part
  - BCSOR:049 BCSO:0166 | a nonspecific response can meet a response criterion, so meeting the criterion does not attribute the response to the mechanism
  - BCSOR:104 BCSO:0369 | assessed by: nonspecific responses are largest on self-reported outcomes such as pain and nausea
---
# BCSO:0483 Nonspecific response

## 1. Identity
ID BCSO:0483, label Nonspecific response, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent BCSO:0148 Observed response. Tier 2.
Definition (RC-3.0 additions): "A response attributable to context, expectation, attention or regression to the mean rather than the intervention's specific mechanism."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An observed response (or the part of one) assigned to nonspecific causes. Parent Observed response (BCSO:0148) fits. It mixes true contextual effects (placebo, Hawthorne) with a statistical artefact (regression to the mean); see field 24. [authoring judgment]

## 3. Scope and distinctions
Instances: improvement in pain in a placebo arm [S1, moderate]; a blood pressure that was remeasured because it was low and is higher on repeat with no treatment effect [S2, high]; behaviour change because participants know they are observed [S3, moderate].
- Observed response BCSO:0148 (parent): any observed change; nonspecific is the part not due to mechanism.
- Partial response BCSO:0151: a specific response of insufficient size.
- Expected response BCSO:0147: what the mechanism predicts.
- Measurement artifact BCSO:0364: an error in measurement; regression to the mean arises from selection on noisy measurements, not from a faulty instrument.

## 4. Necessary conditions
- An observed change after an intervention.
- Attribution, with an explicit design or model, to context, expectation, attention or regression rather than mechanism.
Without a comparator or a model, the nonspecific part cannot be separated (A15).

## 5. Required attributes
- `response_ref`, `outcome_ref`, `component` (placebo/expectation, attention/Hawthorne, regression to the mean, natural history), `estimation_method` (comparator arm, repeat baseline, model), `estimate` with uncertainty.

## 6. Connections
- is_a BCSO:0148 Observed response (RC-3.0 parent).
- responds to (BCSOR:020) BCSO:0783 Contextual factor.
- estimated by (BCSOR:011) BCSO:0480 Comparator.
- meets response criterion (BCSOR:049) BCSO:0166 Response criterion.
- assessed by (BCSOR:104) BCSO:0369 Self-reported outcome.

## 7. Domain profile bindings
Not warranted: nonspecific responses are an analytic attribution and have no code in clinical terminologies.

## 8. Physiological exemplar
In hypotension, a mean arterial pressure triggers a fluid bolus because a single reading was low; part of the rise on the next reading is regression to the mean, which would occur without the bolus [S2, high]. [authoring judgment] A Cochrane review found placebo interventions had no important clinical effects in general but possible effects on patient-reported outcomes, especially pain and nausea [S1, moderate].

## 9. Failure and pathophysiology
Reasoning failure: treating improvement after an intervention as its effect (post hoc), especially when patients were selected for extreme values. Overestimating response leads to continuing ineffective treatments; ignoring real contextual effects underuses them. [authoring judgment]

## 10. Observables and measurement
Response in a placebo or sham arm; difference between first and repeat baseline measurement; regression to the mean estimated from test-retest correlation [S2, high].

## 11. Temporal behaviour
Regression to the mean appears at the first remeasurement; placebo responses may wane over weeks. [authoring judgment]

## 12. Clinical reasoning use
Question: how much of this improvement is the treatment? Ignoring the class credits interventions with changes that would have happened anyway. [authoring judgment]

## 13. Intervention and pharmacological evidence
Placebo interventions show possible small effects on patient-reported outcomes such as pain and nausea but not on objective outcomes, across trials comparing placebo with no treatment [Evidence: RCT] [S1, moderate]. Randomized comparison with a placebo or untreated arm separates the specific effect [Evidence: guideline] [S4, high].

## 14. Non-biological realization
Evaluation artefacts in agent benchmarks: improvement on a re-run because the first run was selected for being poor (regression), or a system behaving differently when it detects evaluation (Hawthorne analogue). Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Observed change Δ = Δ_specific + Δ_nonspecific + ε. With a comparator arm, Δ_specific = E[Δ | treated] − E[Δ | comparator]. Regression to the mean for a unit selected at x_0: E[x_1 | x_0] − x_0 = (1 − r)(μ − x_0), r the test-retest correlation [S2, high].

## 16. Parameters and ranges
- expected regression to the mean on remeasurement | RTM | form: (1 − r) × (μ − x_0) | unit of the measured variable | [S2, high]
- test-retest correlation | r | form: between 0 and 1, measure- and population-specific | dimensionless | [S2, high]

## 17. Computational realization
A `ResponseAttribution` decomposition attached to each observed response: specific and nonspecific parts with method. RT07 (reasoning engine) keeps nonspecific explanations in the differential; RT05 refuses a claim of specific effect from an uncontrolled before-after change on a unit selected for an extreme value. [authoring judgment]

## 18. Predicate roles
No predicate names this class. P018 MechanismMatched requires more than proxy improvement, and a nonspecific response is a common reason improvement is not mechanism-matched; P017 ReassessmentRequired treats an apparently good response as unexplained when it is likely nonspecific. [authoring judgment]

## 19. Executable check
`attribute_response(response, design)` refuses to label a response specific when there is no comparator or model, refuses to ignore selection on an extreme baseline, and requires a regression-to-the-mean estimate when entry was conditioned on the measured value.

## 20. Falsifier
If responses in placebo or no-treatment arms were consistently zero across outcomes and settings, and repeat measurements after selection on extremes did not move toward the mean, the class would be empty in practice.

## 21. Competency questions
- How much of this response would have occurred without the specific mechanism?
- Was the patient selected on an extreme value, so regression to the mean is expected?

## 22. Axiom bindings
- A03 Observation-state separation: a reading selected for being extreme is not the state.
- A14 Causal-claim burden: attributing a response to mechanism needs a model or design.
- A15 Association non-equivalence: improvement after treatment is not by itself caused by it.

## 23. Source register
- S1: Hróbjartsson A and Gøtzsche PC, 2010, Placebo interventions for all clinical conditions, Cochrane Database of Systematic Reviews (1):CD003974.
- S2: Barnett AG, van der Pols JC and Dobson AJ, 2005, Regression to the mean: what it is and how to deal with it, International Journal of Epidemiology 34(1):215 to 220.
- S3: McCambridge J, Witton J and Elbourne DR, 2014, Systematic review of the Hawthorne effect: new concepts are needed to study research participation effects, Journal of Clinical Epidemiology 67(3):267 to 277.
- S4: ICH, 2000, E10 Choice of Control Group and Related Issues in Clinical Trials.

## 24. Known gaps and limitations
Release finding: the definition groups causal contextual effects (expectation, attention) with a non-causal statistical artefact (regression to the mean); they need different handling (a placebo arm controls both, a repeat baseline only the second). Natural history (spontaneous recovery) is not named but behaves the same way. No relation reads "attributable to"; responds to (BCSOR:020) is the nearest.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
