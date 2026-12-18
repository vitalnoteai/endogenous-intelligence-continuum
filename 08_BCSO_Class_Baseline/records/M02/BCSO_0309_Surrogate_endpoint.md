---
id: BCSO:0309
label: Surrogate endpoint
module: M02
parent: BCSO:0024
constraints: A15, A30, A31, A49
predicates: none
links:
  - BCSOR:102 BCSO:0253 | indicator of: the surrogate stands in for the outcome variable that is actually of interest
  - BCSOR:086 BCSO:0263 | depends on assumption: surrogacy rests on an identification assumption that the effect on the surrogate carries the effect on the outcome
  - BCSOR:066 BCSO:0213 | has boundary condition: validity holds only for the population, intervention class and horizon in which it was validated
  - BCSOR:067 BCSO:0212 | has counterexample: arrhythmia suppression after myocardial infarction with increased mortality is the standing counterexample
  - BCSOR:112 BCSO:0821 | tested by: a trial that measures both the surrogate and the target outcome is the falsification test of the surrogacy claim
  - BCSOR:032 BCSO:0104 | has uncertainty: the strength of the surrogate relation is itself an estimate with uncertainty
---
# BCSO:0309 Surrogate endpoint

## 1. Identity
ID BCSO:0309, label Surrogate endpoint, module M02 Function & State, release parent BCSO:0024 Outcome specification, tier 2.
Release definition (RC-3.0 draft): "An outcome specification used in place of a target outcome because it is expected, on validated grounds, to predict effect on that outcome (BEST)."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity: a specification of what will be measured and counted as the endpoint, consistent with the parent Outcome specification BCSO:0024. The surrogate relation is a property of a specification pair plus an evidence base, not of a biological quantity: blood pressure is a state variable, and "blood pressure at 12 weeks" used in place of stroke is a surrogate endpoint. [authoring judgment]

## 3. Scope and distinctions
An instance names the surrogate specification, the target outcome it replaces, the intervention class and population for which the substitution is claimed, the evidence supporting it, and the horizon. Examples: viral load for AIDS-free survival, blood pressure for stroke, HbA1c for microvascular complications, bone mineral density for fracture.
- Outcome specification BCSO:0024: the parent. Any endpoint is a specification; this subclass adds the claim that it stands for another one.
- Outcome variable BCSO:0253 (M15): the variable in a causal analysis. The surrogate is an indicator of it, not the thing itself (A03, A15).
- Biomarker BCSO:0191: a measured characteristic. A biomarker becomes a surrogate endpoint only when a specific substitution claim is made and validated; most biomarkers never do.
- Predictive indicator BCSO:0367 (M07): predicts the outcome under no intervention. Surrogacy is stronger and different: it requires that the treatment effect on the surrogate track the treatment effect on the outcome, which prognostic value alone does not deliver.
- Indicator BCSO:0099: the generic stand-in; this class is the endpoint-level case with a formal validation burden.
- Target state BCSO:0018 and Care goal BCSO:0192: what is wanted for a patient; a surrogate endpoint is a measurement decision in a study or monitoring plan, not a goal.

## 4. Necessary conditions
- A named target outcome: with no outcome being replaced, the endpoint is simply an endpoint.
- A substitution claim: that an intervention effect on the surrogate predicts the effect on the target.
- A validation basis, declared and gradeable; "expected on validated grounds" is part of the definition, so an unvalidated proxy is a candidate surrogate, not a surrogate endpoint.
- A declared scope: intervention class, population and horizon (A31).

## 5. Required attributes
- `surrogate_spec`, `target_outcome_ref`, `intervention_class`, `population_ref`, `validation_evidence[]` with level, `effect_measure` on both endpoints, `horizon`, `known_counterexamples[]`, `time`.

## 6. Connections
- is_a BCSO:0024 Outcome specification (release parent).
- indicator of (BCSOR:102) BCSO:0253 Outcome variable: the surrogate stands in for the variable of interest in the analysis.
- depends on assumption (BCSOR:086) BCSO:0263 Identification assumption: the substitution needs an explicit assumption, which the record must state rather than imply.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: validity is bounded by population, intervention mechanism and horizon.
- has counterexample (BCSOR:067) BCSO:0212 Counterexample: the antiarrhythmic case is retained as a standing counterexample (A30).
- tested by (BCSOR:112) BCSO:0821 Falsification test: a trial measuring both endpoints tests the claim.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the surrogate-to-outcome relation is an estimate.
- Incoming: Knowledge claim BCSO:0812 and Model validation BCSO:0814 in M27 read this class when a claim rests on a proxy; Objective BCSO:0266 in M16 is what the surrogate is a proxy for.

## 7. Domain profile bindings
Not warranted: a surrogate endpoint is a study-design and regulatory construct with no terminology code of its own; the measured quantity carries the LOINC or SNOMED code, and the substitution claim lives in the protocol rather than in a coded field.

## 8. Physiological exemplar
Ventricular ectopy after myocardial infarction was treated as a surrogate for arrhythmic death on the mechanistic grounds that premature ventricular complexes predict mortality. The Cardiac Arrhythmia Suppression Trial found that encainide and flecainide suppressed the ectopy and increased mortality, with excess death from arrhythmia and non-fatal cardiac arrest in the treated arm, and the trial was stopped [S1, high]. In haemorrhage, the same pattern threatens the shock index and the heart rate: a pressor or a beta-blocker normalizes the number without changing oxygen delivery, so the vital sign is a surrogate whose link to the outcome the intervention itself has broken [authoring judgment].

## 9. Failure and pathophysiology
The characteristic failure is a surrogate that is prognostic but not surrogate: the marker predicts the outcome in untreated people while the treatment effect on the marker does not transfer, because the intervention acts on the marker by a path that bypasses the outcome, or carries off-target harm that the marker cannot see [S2, high] [S3, moderate]. The second failure is scope creep: a surrogate validated for one drug class is reused for another with a different mechanism, which the validation never covered [S2, high].

## 10. Observables and measurement
What is observed is the surrogate quantity itself, with its own unit, procedure and limits; what is being claimed is a relation between two treatment effects. The quantitative check is the proportion of treatment effect explained, or a trial-level association between effects on surrogate and outcome across trials, with a correlation or R-squared and its confidence interval [S3, moderate] [S4, moderate]. A single-arm association between marker and outcome does not measure this and must not be reported as if it did (A15).

## 11. Temporal behaviour
A surrogate is chosen because it moves earlier than the outcome: weeks to months against years. The horizon gap is the whole point and the whole risk, since harms that appear after the surrogate is read are invisible to it [S2, high]. Validity can also decay over time as background therapy changes, which is why a validation carries a knowledge-base version (A35 is handled in M27).

## 12. Clinical reasoning use
Question: does this evidence bear on what the patient cares about, or on a number that stands in for it, and under what conditions is the substitution licensed? The error from ignoring the class is accepting a marker improvement as benefit; the error from over-applying it is dismissing well-validated surrogates such as virological suppression, where the substitution has survived testing [S2, high] [S5, moderate].

## 13. Intervention and pharmacological evidence
Regulatory use is explicit: accelerated approval in the United States is granted on an endpoint reasonably likely to predict clinical benefit, with confirmatory trials required, and the framework distinguishes validated surrogates from reasonably likely ones [Evidence: guideline] [S6, moderate]. The CAST result stands as the strongest single piece of evidence that a mechanistically plausible, strongly prognostic marker can mislead about a treatment effect [Evidence: RCT] [S1, high]. HIV viral load is the standing positive case, where suppression predicts clinical progression across antiretroviral classes [Evidence: observational] [S5, moderate].

## 14. Non-biological realization
A proxy metric or a reward model standing in for the true objective: click-through for user value, a benchmark score for capability, a reward model for human preference. The failure mode is the same and is known as Goodhart's law: optimizing against the proxy breaks the relation that made it a proxy, exactly as an intervention can break the surrogate-to-outcome link. Mapping kind: mechanism-preserving for the inferential structure (effect on proxy substituted for effect on target); TM0. [authoring judgment]

## 15. Mathematical representation
Let S be the surrogate and T the target outcome, with treatment Z. Prentice's criterion requires that T be conditionally independent of Z given S, so that f(T | S, Z) = f(T | S): the treatment acts on the outcome only through the surrogate. The practical measures are the proportion of treatment effect explained, PTE = 1 - beta_adj / beta_unadj, where beta_unadj is the treatment coefficient for T and beta_adj the coefficient after adjusting for S, and the trial-level R-squared from a regression of per-trial outcome effects on per-trial surrogate effects. Surrogacy fails when a direct path Z -> T exists that does not pass through S, which is the CAST structure: the drug suppressed S and acted on T through proarrhythmia.

## 16. Parameters and ranges
- proportion of treatment effect explained by the surrogate | PTE | 0 to 1; values near 1 wanted, estimates typically wide | dimensionless | [S4, moderate]
- trial-level coefficient of determination between treatment effects | R2_trial | 0 to 1; conventional thresholds of about 0.7 to 0.8 are proposed, not established | dimensionless | [S3, moderate]
- CAST: direction of the mortality effect in the encainide or flecainide arm against placebo | dir_CAST | increased total and arrhythmic mortality on active treatment (relative risk above 1; exact counts in the report, not reproduced here) | form | [S1, high]
- Prentice criterion as a formal condition | PC | f(T given S and Z) = f(T given S) | form | [authoring judgment]

## 17. Computational realization
A `SurrogateEndpoint` record `{surrogate_spec, target_outcome, intervention_class, population, validation[], PTE_or_R2 with interval, horizon, counterexamples[]}` attached to any analysis or recommendation that uses it. RT05 (semantic validator) refuses to label an endpoint a surrogate without a validation record and refuses reuse outside the declared intervention class; RT07 (reasoning engine) propagates the surrogate's uncertainty into any claim built on it instead of treating the proxy as the outcome; RT13 (audit) records which endpoint a decision actually rested on. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It constrains P006 EvidenceSufficient, since evidence read off a surrogate satisfies a use only when the profile declares the substitution licensed for that use, and it bears on P010 ApparentRecovery, whose whole point is that a normalized headline measure is not the outcome. [authoring judgment]

## 19. Executable check
`validate_surrogate(spec)` refuses a surrogate with no named target outcome, refuses one whose only evidence is a single-arm prognostic association, and refuses to carry a validation across an intervention class with a different mechanism of action. `use_surrogate(spec, claim_use)` returns UNKNOWN rather than TRUE when the claim horizon is longer than the horizon over which the substitution was validated.

## 20. Falsifier
If, in a trial measuring both endpoints, an intervention moved the surrogate in the beneficial direction while the target outcome was unchanged or worse, the surrogacy claim for that intervention class is refuted. If across a set of trials the treatment effects on surrogate and outcome showed no association, the endpoint is not a surrogate for that outcome.

## 21. Competency questions
- Which target outcome does this endpoint stand for, and for which interventions and population was the substitution validated?
- What proportion of the treatment effect on the outcome does the surrogate explain, with what uncertainty?
- Could this intervention move the surrogate by a path that bypasses the outcome, or carry harm the surrogate cannot see?

## 22. Axiom bindings
- A15 Association non-equivalence: a prognostic association between marker and outcome is not the surrogate relation, which is about treatment effects.
- A30 Counterexample obligation: the class carries known counterexamples, since the whole category exists because substitutions have failed.
- A31 Boundary-condition obligation: population, intervention class and horizon of validity are declared.
- A49 Estimand declaration: the estimand on the surrogate and the estimand on the target outcome are both stated, so the substitution is explicit.

## 23. Source register
- S1: Echt DS, Liebson PR, Mitchell LB et al., 1991, Mortality and morbidity in patients receiving encainide, flecainide, or placebo: the Cardiac Arrhythmia Suppression Trial, New England Journal of Medicine 324(12):781 to 788.
- S2: Fleming TR and DeMets DL, 1996, Surrogate end points in clinical trials: are we being misled?, Annals of Internal Medicine 125(7):605 to 613.
- S3: Buyse M, Molenberghs G, Burzykowski T, Renard D and Geys H, 2000, The validation of surrogate endpoints in meta-analyses of randomized experiments, Biostatistics 1(1):49 to 67.
- S4: Prentice RL, 1989, Surrogate endpoints in clinical trials: definition and operational criteria, Statistics in Medicine 8(4):431 to 440.
- S5: FDA-NIH Biomarker Working Group, BEST (Biomarkers, EndpointS, and other Tools) Resource, NCBI Bookshelf NBK326791; entries for surrogate endpoint and validated surrogate; section to confirm.
- S6: US Food and Drug Administration, Accelerated approval and surrogate endpoint guidance and tables, FDA website; version and page to confirm.

## 24. Known gaps and limitations
Release finding: the definition's "on validated grounds" makes validation definitional, which means a proxy in common use with no validation is outside the class; records and runtime need a separate term for the candidate case, and M27 (Knowledge claim BCSO:0812, Model validation BCSO:0814) is where that gap shows. The parent Outcome specification BCSO:0024 fits, but the class is really a relation between two specifications plus an evidence base, and the single-parent form hides the pair: a reviewer may prefer a "surrogate relation" information entity with the endpoint as one argument. Wanted relation: an explicit "stands in for / stood in for" relation between two outcome specifications; BCSOR:102 indicator of is used here and is weaker, since it was written for indicator-to-state rather than specification-to-specification. The R2_trial thresholds in field 16 are proposals in the methodological literature, not accepted standards, and are graded accordingly.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
