---
id: BCSO:0367
label: Predictive indicator
module: M07
parent: BCSO:0099
constraints: A14, A15, A16, A50
predicates: none
links:
  - BCSOR:084 BCSO:0257 | the indicator variable has the causal role of effect modifier for a named intervention's effect
  - BCSOR:103 BCSO:0147 | is about: the indicator predicts the expected response to a specific intervention
  - BCSOR:115 BCSO:0404 | gates: a positive predictive indicator is a condition of the indication (companion test before targeted therapy)
---
# BCSO:0367 Predictive indicator

## 1. Identity
ID BCSO:0367, label Predictive indicator, module M07 Observation & Evidence, release parent BCSO:0099 Indicator, tier 2.
Release definition (RC-3.0 draft): "An indicator whose value predicts differential response to a specific intervention, as distinct from prognosis."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An indicator (a measured or derived quantity with an interpretive role) whose role is fixed by an intervention. Parent Indicator fits. Predictive status is intervention-specific: a marker is predictive for one drug and not another. [authoring judgment]

## 3. Scope and distinctions
An instance names the indicator, the intervention, the comparator, and the evidence for differential effect: "pulse pressure variation above 13% predicts a rise in cardiac index after a fluid bolus in ventilated septic patients".
- Indicator BCSO:0099: any quantity that points to a state.
- Prognosis BCSO:0128 and prognostic markers: predict outcome regardless of treatment. Test: does the treatment effect differ across indicator values (interaction), or only the baseline risk?
- Biomarker BCSO:0191: a measured characteristic; it can be predictive, prognostic, diagnostic or monitoring.
- Predictive value BCSO:0377 (Tier 1): a test accuracy measure; a homonym risk.
- Prediction model BCSO:0376 (Tier 1): a mapping to a probability; it may include predictive indicators.

## 4. Necessary conditions
- A named intervention and comparator.
- An indicator measured before the intervention.
- Evidence that the intervention's effect differs across indicator values (treatment-by-indicator interaction), not just that outcome differs.

## 5. Required attributes
- `indicator_ref`, `intervention_ref`, `comparator_ref`, `threshold` or function, `effect_by_stratum` with uncertainty, `interaction_evidence_ref`, `validity_conditions` (population, measurement conditions), `procedure_ref`.

## 6. Connections
- is_a BCSO:0099 Indicator (release parent).
- has causal role (BCSOR:084) BCSO:0257 Effect modifier.
- is about (BCSOR:103) BCSO:0147 Expected response.
- gates (BCSOR:115) BCSO:0404 Indication.

## 7. Domain profile bindings
Not warranted: predictive status is a role relative to an intervention; terminologies code the measured analyte or test (LOINC), not the predictive role.

## 8. Physiological exemplar
In hypotensive, mechanically ventilated septic patients, respiratory variation in arterial pulse pressure reflects preload dependence; a variation above about 13% discriminated fluid responders from non-responders with high accuracy in the original study [S1, moderate]. It predicts response to one intervention (fluid), not outcome, and only under the conditions studied (controlled ventilation, sinus rhythm) [authoring judgment]. In oncology, HER2 overexpression predicts benefit from trastuzumab added to chemotherapy [S2, high]. The BEST glossary defines a predictive biomarker in these terms [S3, high].

## 9. Failure and pathophysiology
Reasoning fails when a prognostic marker is read as predictive (patients with high lactate do worse whatever is done, so lactate does not by itself predict who benefits), when a predictive marker is used outside its validity conditions (pulse pressure variation in spontaneous breathing or arrhythmia), and when single-arm data are taken as evidence of differential response [S4, high] [authoring judgment].

## 10. Observables and measurement
The indicator's own measurement, with procedure and conditions; validation needs a comparison of treatment effect across strata, ideally within randomized trials, with a test of interaction [S4, high].

## 11. Temporal behaviour
The indicator must be measured before the intervention, within a window in which it still reflects the state; dynamic indicators such as pulse pressure variation change within minutes with ventilation and volume status [authoring judgment].

## 12. Clinical reasoning use
Question: will this patient benefit from this particular intervention more than from the alternative? Ignoring the class treats everyone with the average effect, or treats a poor prognosis as a reason to give a treatment that does not work better in that group. [authoring judgment]

## 13. Intervention and pharmacological evidence
Trastuzumab with chemotherapy improved survival in HER2-overexpressing metastatic breast cancer, the basis for HER2 testing as a companion test [Evidence: RCT] [S2, high]. Dynamic preload indices guide fluid decisions in ventilated patients [Evidence: observational] [S1, moderate].

## 14. Non-biological realization
A routing feature that predicts which of several strategies or models will work better for a task (for example input length predicting that a retrieval-augmented pipeline beats a plain model), validated by randomized assignment across strata [authoring judgment]. Mapping kind: structural; TM0.

## 15. Mathematical representation
Outcome model Y = β0 + β1·T + β2·M + β3·T·M + ε, with treatment T and indicator M. M is prognostic if β2 ≠ 0 and predictive if β3 ≠ 0; the treatment effect at M = m is β1 + β3·m [S4, high].

## 16. Parameters and ranges
- pulse pressure variation threshold for fluid responsiveness in ventilated septic patients | PPV_thr | 13 | % | [S1, moderate]
- treatment-by-indicator interaction coefficient | beta3 | estimated per intervention and indicator | outcome-scale units per indicator unit | [S4, high]

## 17. Computational realization
A `PredictiveIndicator` binding `{indicator_ref, intervention_ref, comparator_ref, threshold, effect_by_stratum, validity_conditions, evidence_ref}` resolved by RT03 (ontology and profile resolver). RT08 (planner) uses it to rank options; RT05 (semantic validator) refuses use outside validity conditions; RT09 (assurance kernel) treats a missing required companion test as an unmet precondition for the targeted intervention. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Predictive indicator; it informs the rationale checked by P018 MechanismMatched without being one of its arguments.

## 19. Executable check
`predicts_response(indicator, intervention)` refuses when no comparator or interaction evidence is declared, refuses use outside declared validity conditions (for pulse pressure variation: spontaneous breathing, arrhythmia), and refuses to treat a prognostic-only marker as predictive.

## 20. Falsifier
If treatment effect was the same across values of the indicator in adequately powered randomized data, it is not predictive for that intervention.

## 21. Competency questions
- Does this indicator change the expected benefit of this intervention, or only the baseline risk?
- Are the measurement conditions valid for this patient?
- What is the expected effect in this patient's stratum?

## 22. Axiom bindings
- A14 Causal-claim burden: predictive claims are about differential causal effects and need a model.
- A15 Association non-equivalence: association with outcome is not differential response.
- A16 Intervention rationale: the indicator is part of why this intervention is chosen.
- A50 Transportability burden: validity conditions limit where the indicator applies.

## 23. Source register
- S1: Michard F, Boussat S, Chemla D et al., 2000, Relation between respiratory changes in arterial pulse pressure and fluid responsiveness in septic patients with acute circulatory failure, American Journal of Respiratory and Critical Care Medicine 162(1):134 to 138.
- S2: Slamon DJ, Leyland-Jones B, Shak S et al., 2001, Use of chemotherapy plus a monoclonal antibody against HER2 for metastatic breast cancer that overexpresses HER2, New England Journal of Medicine 344(11):783 to 792.
- S3: FDA-NIH Biomarker Working Group, 2016, BEST (Biomarkers, EndpointS, and other Tools) Resource, NCBI Bookshelf NBK326791, glossary entry predictive biomarker.
- S4: Ballman KV, 2015, Biomarker: predictive or prognostic?, Journal of Clinical Oncology 33(33):3968 to 3971.

## 24. Known gaps and limitations
Release finding: the parent Indicator and BCSOR:102 indicator of target states and variables, but a predictive indicator points at a differential treatment effect; no release relation reads "predicts response to" from indicator to intervention, so BCSOR:103 is about Expected response is used. Wished relation: "predicts response to" (indicator to intervention). The 13% threshold is from one small study; later work narrowed its validity conditions (grade moderate).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
