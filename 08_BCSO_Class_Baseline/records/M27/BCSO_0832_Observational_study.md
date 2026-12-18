---
id: BCSO:0832
label: Observational study
module: M27
parent: BCSO:0817
constraints: A13, A14, A15, A48, A49
predicates: none
links:
  - BCSOR:074 BCSO:0252 | observes: the exposure as it arose in routine care or life, without investigator assignment
  - BCSOR:116 BCSO:0254 | conditions on: the analysis adjusts for, stratifies on or matches on measured confounders
  - BCSOR:117 BCSO:0108 | has quality: confounding, selection and measurement bias are the characteristic threats to its comparisons
  - BCSOR:018 BCSO:0263 | constrained by: any causal conclusion rests on identification assumptions such as no unmeasured confounding and positivity
  - BCSOR:075 BCSO:0262 | has result: adjusted effect estimates with uncertainty, interpretable causally only under the declared assumptions
  - BCSOR:112 BCSO:0816 | tests: pharmacoepidemiological cohort and case-control studies verify or refute safety signals
---
# BCSO:0832 Observational study

## 1. Identity
ID BCSO:0832, label Observational study, module M27 Knowledge Generation & Learning Systems, release parent BCSO:0817 Study (RC-3.0 draft, Tier 2).
Definition: "A study in which exposures arise without investigator assignment and are observed and analysed."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A planned process (a study) whose distinguishing feature is the absence of investigator assignment of exposure. Parent Study fits. [authoring judgment]

## 3. Scope and distinctions
Instances: cohort studies (prospective or retrospective, including registry and EHR cohorts), case-control studies, cross-sectional surveys, the PROMMTT prospective cohort of trauma transfusion, a target-trial emulation in claims data, and the retrospective external validation of a sepsis model.
- Experimental study BCSO:0820 (Tier 2): the investigator assigns the exposure; the test is who decides who is exposed.
- Study BCSO:0817: the parent; observational studies are the subkind without assignment.
- Surveillance BCSO:0801 and Post-deployment surveillance BCSO:0834: continuous monitoring processes that produce data and signals; an observational study is a bounded inquiry under a protocol that answers a defined question, and may use surveillance data.
- Model validation BCSO:0814: often observational in design, but its question is a model's performance, not an exposure effect.
- Causality assessment BCSO:0479: judges whether one case's event was caused by an agent; a study estimates an effect in a population.

## 4. Necessary conditions
- Exposure status is determined by patients, clinicians, nature or policy, not by the investigator (remove this and it is an experimental study).
- A protocol and research question (inherited from Study).
- Exposure and outcome are observed and analysed for the units.

## 5. Required attributes
- Inherited Study attributes, plus `subdesign` (cohort, case-control, cross-sectional, ecological), `data_source` (registry, EHR, claims, purpose-collected), `exposure_definition` and ascertainment, `time_zero` and follow-up, `confounders_measured[]`, `adjustment_method` (regression, matching, weighting, stratification), `identification_assumptions[]`, `target_trial_spec` where causal, `reporting_standard` (STROBE or RECORD).

## 6. Connections
- is_a BCSO:0817 Study (release parent).
- observes (BCSOR:074) BCSO:0252 Exposure variable.
- conditions on (BCSOR:116) BCSO:0254 Confounder.
- has quality (BCSOR:117) BCSO:0108 Bias.
- constrained by (BCSOR:018) BCSO:0263 Identification assumption.
- has result (BCSOR:075) BCSO:0262 Causal effect estimate.
- tests (BCSOR:112) BCSO:0816 Safety signal.

## 7. Domain profile bindings
Not warranted: observational designs are described by reporting checklists and design taxonomies, and no terminology code identifies the class cleanly.

## 8. Physiological exemplar
PROMMTT was a prospective observational cohort in ten US level I trauma centres that recorded the timing of plasma, platelet and red-cell transfusion in bleeding trauma patients; higher early plasma and platelet ratios were associated with lower early mortality, but ratios change as patients survive long enough to receive more plasma (survival bias), so the association could not settle causation [S1, high]. The question was then put to an experimental study, PROPPR, which randomized 1:1:1 against 1:1:2 ratios [S2, high]. [authoring judgment]

## 9. Failure and pathophysiology
Observational studies fail by confounding (including confounding by indication, where sicker patients receive the treatment), selection bias, immortal-time and survival bias from misaligned time zero, measurement error in exposure, and reverse causation [S3, high] [S4, high]. The classic warning is hormone therapy: observational cohorts suggested cardiovascular protection, while the Women's Health Initiative randomized trial found increased coronary events [S5, high]. Target-trial emulation reduces but does not remove these risks [S4, high].

## 10. Observables and measurement
Design and conduct are reported per STROBE [S6, high]. Measures: crude and adjusted effect estimates (risk ratio, hazard ratio, odds ratio) with confidence intervals, balance diagnostics after matching or weighting, sensitivity analyses for unmeasured confounding (for example the E-value) [S3, high] [authoring judgment].

## 11. Temporal behaviour
Retrospective studies run in weeks to months on existing data; prospective cohorts take years. Time zero, the start of follow-up, must coincide with eligibility and exposure assignment, or immortal-time bias follows [S4, high].

## 12. Clinical reasoning use
Question: how much should this association change what we believe about cause, and what would a randomized comparison have shown? The error from ignoring the class is reading an observational association as a treatment effect, as with hormone therapy, or ignoring observational evidence of harm because it is not randomized [S5, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
The PROMMTT association between early high plasma and platelet ratios and lower 6-hour mortality is observational evidence and motivated, but did not replace, randomized testing [Evidence: observational] [S1, high]. Post-marketing drug safety relies heavily on observational cohort and case-control studies, because rare harms are seldom detected in pre-approval trials [Evidence: expert consensus] [authoring judgment].

## 14. Non-biological realization
Analysis of logged production data from a deployed system without controlled assignment: comparing outcomes of users who did and did not receive a model's recommendation, with confounding by which users the system chose to target. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Data (X_i, A_i, Y_i) with A_i not assigned by the investigator; target E[Y^{a=1}] − E[Y^{a=0}] identified as Σ_x (E[Y|A=1,X=x] − E[Y|A=0,X=x])·P(X=x) only under exchangeability given X, positivity and consistency [S3, high] [S4, high]. Without these assumptions the result is an association. [authoring judgment]

## 16. Parameters and ranges
- PROMMTT participating trauma centres | n_centres_PROMMTT | 10 | centres | [S1, high]
- PROPPR plasma:platelet:red-cell ratio arms | ratio_PROPPR | 1:1:1 vs 1:1:2 | units ratio | [S2, high]

## 17. Computational realization
An `ObservationalStudy` subtype of `Study` that must declare time zero, confounders, adjustment method and identification assumptions. RT05 (semantic validator) refuses a causal effect claim from it without those declarations (A14, A49); RT07 (reasoning engine) tags resulting claims with evidence type observational, so that P006 checks can weight them. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0832 in its source basis; observational studies feed predicates only through the evidence items and causal estimates they produce.

## 19. Executable check
`validate_observational_study(s)` requires exposure definition, time zero, follow-up, measured confounders and adjustment method. It refuses a result labelled causal without declared identification assumptions, refuses a design where exposure is assigned by the investigator (that is an experimental study), and refuses follow-up that starts before exposure status could be known (immortal time).

## 20. Falsifier
If well-conducted observational studies, emulating the same target trial, systematically agreed with randomized trials in effect size and direction across many clinical questions, the distinct handling of observational evidence in this record would be overcautious.

## 21. Competency questions
- Was the exposure assigned or observed, and how was confounding handled?
- What identification assumptions does this causal claim rest on?
- Which randomized evidence, if any, agrees or conflicts with this observational estimate?

## 22. Axiom bindings
- A13 Provenance requirement: the estimate traces to its data source, definitions and analysis.
- A14 Causal-claim burden: causal reading requires explicit assumptions and evidence scope.
- A15 Association non-equivalence: an observed association is not a causal effect.
- A48 Causal role contextuality: a variable is a confounder only relative to this exposure and outcome.
- A49 Estimand declaration: a causal analysis names its estimand, population and contrast.

## 23. Source register
- S1: Holcomb JB et al., 2013, The prospective, observational, multicenter, major trauma transfusion (PROMMTT) study: comparative effectiveness of a time-varying treatment with competing risks, JAMA Surgery 148(2):127 to 136.
- S2: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5):471 to 482.
- S3: Rothman KJ, Greenland S, Lash TL, 2008, Modern Epidemiology, 3rd edition, Lippincott Williams and Wilkins; chapters on validity and confounding; edition and page to confirm.
- S4: Hernán MA, Robins JM, 2016, Using big data to emulate a target trial when a randomized trial is not available, American Journal of Epidemiology 183(8):758 to 764.
- S5: Rossouw JE et al. (Writing Group for the Women's Health Initiative Investigators), 2002, Risks and benefits of estrogen plus progestin in healthy postmenopausal women, JAMA 288(3):321 to 333.
- S6: von Elm E et al., 2007, The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies, Lancet 370(9596):1453 to 1457.

## 24. Known gaps and limitations
Release finding: definition and parent fit. BCSOR:018 constrained by is the nearest relation from a study to the identification assumptions its conclusions need; BCSOR:086 depends on assumption is defined only for causal claims and estimates. Real-world evidence BCSO:0372 is Tier 3 (wanted link: BCSOR:075 has result BCSO:0372, Tier 3). No relation contrasts a design with its counterpart (observational versus experimental); the contrast to BCSO:0820 lives in field 3 only.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
