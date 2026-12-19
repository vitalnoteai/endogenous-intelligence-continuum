---
id: BCSO:0262
label: Causal effect estimate
module: M16
parent: Information content entity
constraints: A10, A12, A13, A35, A49, A50
predicates: none
links:
  - BCSOR:085 BCSO:0261 | the estimate targets a declared causal effect as its estimand
  - BCSOR:086 BCSO:0263 | the estimate is causal only under its declared identification assumptions
  - BCSOR:086 BCSO:0264 | any use of the estimate outside its source population depends on declared transportability assumptions
  - BCSOR:032 BCSO:0104 | the estimate carries an explicit uncertainty representation (interval, posterior, sensitivity bounds)
  - BCSOR:031 BCSO:0109 | the estimate carries provenance: data source, estimator, code and version
  - BCSOR:029 BCSO:0113 | the estimate is evidence for (or, by its sign, against) a causal hypothesis
  - BCSOR:087 BCSO:0209 | when proposed for another setting, the estimate names the target domain profile it is to be transported to
---
# BCSO:0262 Causal effect estimate

## 1. Identity
ID BCSO:0262, label Causal effect estimate, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "An estimate of a causal effect together with estimand, estimator, uncertainty, data source, and identification assumptions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a data-derived quantity with its full specification. The release definition makes the estimand, estimator, uncertainty, data source and assumptions part of the estimate, so a bare number is not an instance. Parent Information content entity fits.

## 3. Scope and distinctions
An instance is CRASH-2's estimate of the effect of tranexamic acid on all-cause death: relative risk 0.91 (95 percent CI 0.85 to 0.97), intention-to-treat, 20,211 randomized adults, with randomization as the identification basis [S1, high].
- Causal effect BCSO:0261: the estimand; the estimate aims at it.
- Evidence item BCSO:0100: an estimate is a kind of evidence, but evidence also includes observations and assertions without causal estimands.
- Association measure: an estimate from observational data without declared identification assumptions is not an instance (A15).
- Prediction or risk score (Risk BCSO:0129): predicts outcomes under the current course; it does not estimate a contrast between interventions.

## 4. Necessary conditions
- A declared estimand (A49).
- A named estimator applied to named data.
- An uncertainty representation.
- Declared identification assumptions. Missing any one, the record is incomplete and must not be used as a causal estimate.

## 5. Required attributes
- `estimand_ref` (BCSO:0261), `estimator` (for example intention-to-treat risk ratio, IPW, g-formula, TMLE), `value`, `uncertainty` (interval, level, method), `data_source` with population and dates, `identification_assumptions[]`, `transport_assumptions[]` (if used elsewhere), `sensitivity_analyses[]`, `provenance` and `version` (A13, A35).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has estimand (BCSOR:085) BCSO:0261 Causal effect.
- depends on assumption (BCSOR:086) BCSO:0263 Identification assumption: randomization, or exchangeability given measured confounders.
- depends on assumption (BCSOR:086) BCSO:0264 Transportability assumption: when applied outside the trial population.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- evidence for (BCSOR:029) BCSO:0113 Hypothesis: the causal hypothesis that tranexamic acid reduces bleeding death.
- transported to (BCSOR:087) BCSO:0209 Domain profile: for example from in-hospital trials to a prehospital trauma system.

## 7. Domain profile bindings
Not warranted: estimates are study-specific results, and reporting standards (CONSORT, ICH E9(R1)) describe required content rather than providing codes for estimates.

## 8. Physiological exemplar
CRASH-2: death due to bleeding 4.9 percent with tranexamic acid versus 5.7 percent with placebo, relative risk 0.85 (95 percent CI 0.76 to 0.96); all-cause death 14.5 versus 16.0 percent, relative risk 0.91 (0.85 to 0.97) [S1, high]. PROPPR: no significant difference in 24-hour or 30-day all-cause mortality between 1:1:1 and 1:1:2 ratios, with more haemostasis and fewer early exsanguination deaths in the 1:1:1 group [S2, moderate].

## 9. Failure and pathophysiology
Estimates fail by violated identification assumptions (unmeasured confounding, selection), by estimator misspecification, by uncertainty that ignores clustering or multiplicity, and by being applied to a population or horizon other than the estimand's [S3, high]. Observational ratio studies that produced large apparent benefits of high plasma ratios illustrate estimates distorted by survival bias: in one massively transfused cohort (n = 134) the relative risk of death for a high versus low plasma to red cell ratio was 0.37 (95 percent CI 0.22 to 0.64) when ratio was fixed at 24 hours, and 0.84 (0.47 to 1.50, not significant) once transfusion timing was modelled [S4, moderate].

## 10. Observables and measurement
An estimate is computed from observed data; its reported value, interval, estimator and analysis population are the observables. Trial estimates are expected to follow a pre-specified estimand with pre-specified sensitivity analyses for its assumptions [S5, high]; reproducing an estimate also needs the analysis code and data version. [authoring judgment]

## 11. Temporal behaviour
Estimates age: a later trial, a changed standard of care or a new population can make an estimate stale for current decisions; the estimate keeps its date and version (A35). [authoring judgment]

## 12. Clinical reasoning use
Question: how big is the effect, how sure are we, and under what assumptions and for whom? Ignoring the class leads to quoting a point estimate without its interval, estimand or assumptions, and applying it where it does not hold. [authoring judgment]

## 13. Intervention and pharmacological evidence
Tranexamic acid within 3 hours of injury in bleeding trauma patients is recommended on the basis of the CRASH-2 estimate and its timing analysis [Evidence: guideline] [S6, moderate]. The CRASH-2 estimate itself is randomized evidence [Evidence: RCT] [S1, high].

## 14. Non-biological realization
An online experiment's reported lift in conversion, with confidence interval, analysis unit, variance estimator and the assumption of no interference between users [S7, high]. Mapping kind: identity/reuse.

## 15. Mathematical representation
An estimate is a tuple (θ, θ̂, ψ, U, D, H): estimand θ, estimate θ̂ = ψ(D) from estimator ψ applied to data D, uncertainty U (for example a 95 percent interval), and identification assumptions H under which E[ψ(D)] → θ [S3, high]. Example: IPW estimator θ̂ = n⁻¹ Σ [A_i Y_i / e(L_i) − (1 − A_i) Y_i / (1 − e(L_i))], with e(L) the propensity score [S8, high].

## 16. Parameters and ranges
- CRASH-2 all-cause death relative risk | RR_all | 0.91 (95% CI 0.85 to 0.97) | ratio | [S1, high]
- CRASH-2 death due to bleeding relative risk | RR_bleed | 0.85 (95% CI 0.76 to 0.96) | ratio | [S1, high]
- CRASH-2 randomized participants | n | 20211 | patients | [S1, high]

## 17. Computational realization
A `CausalEffectEstimate` record with all required attributes. RT05 refuses one missing estimand, estimator, uncertainty, data source or identification assumptions; RT06 versions it; RT12 replays the analysis from pinned data and code; RT09 blocks its use for a high-consequence action in a target profile unless transport assumptions are declared and a transport test result exists. [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0262. In practice an estimate is a main input to P006 EvidenceSufficient(E, Use, Profile), which checks scope, provenance and uncertainty for a proposed use; the estimate is an element of E, not a named source of the predicate. [authoring judgment]

## 19. Executable check
`validate_estimate(est)` refuses an estimate lacking any of estimand, estimator, uncertainty, data source or identification assumptions; refuses a point estimate with no interval; refuses use in a target profile whose population differs from the estimand's unless a transportability assumption is attached.

## 20. Falsifier
If estimates reported without estimands, intervals or assumptions led to decisions as accurate as fully specified ones in a blinded comparison, the record's insistence on the full tuple would be weakened.

## 21. Competency questions
- What estimand does this number estimate, with what estimator and uncertainty?
- Which identification assumptions make it causal, and are they defensible?
- Does it apply to this target population, or does it need transport?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: an estimate is evidence, separate from the mechanism hypothesis it supports.
- A12 Uncertainty explicitness: the estimate carries its uncertainty.
- A13 Provenance requirement: data source, estimator and transformations are recorded.
- A35 Version provenance: the estimate's version and the data and code versions are identifiable later.
- A49 Estimand declaration: estimand, population, contrast, outcome, horizon, estimator and uncertainty are mandatory.
- A50 Transportability burden: use in another population requires declared transport assumptions.

## 23. Source register
- S1: CRASH-2 trial collaborators (Shakur H, Roberts I et al.), 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734), 23 to 32, doi:10.1016/S0140-6736(10)60835-5. Verified 2026-12-18.
- S2: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5), 471 to 482.
- S3: Hernán MA and Robins JM, 2020, Causal Inference: What If, Boca Raton: Chapman and Hall/CRC (citation form recommended by the authors; book available online), part II (chapters 11 to 18); page not verified. Verified 2026-12-18.
- S4: Snyder CW, Weinberg JA, McGwin G et al., 2009, The relationship of blood product ratio to mortality: survival benefit or survival bias?, Journal of Trauma 66(2), 358 to 364 including published discussion, doi:10.1097/TA.0b013e318196c3ac, PMID 19204508. Verified 2026-12-18.
- S5: International Council for Harmonisation, 2019, E9(R1) addendum on estimands and sensitivity analysis in clinical trials to the guideline on statistical principles for clinical trials, Step 4 (section numbering not verified). Verified 2026-12-18.
- S6: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23, article 98 (recommendation number not verified). Verified 2026-12-18.
- S7: Kohavi R, Tang D and Xu Y, 2020, Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing, Cambridge University Press; chapter/page not verified. Verified 2026-12-18.
- S8: Rosenbaum PR and Rubin DB, 1983, The central role of the propensity score in observational studies for causal effects, Biometrika 70(1), 41 to 55.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): no UBSRL predicate names this class, although causal estimates are the main evidential input for intervention decisions; P006 and P018 take them only implicitly. BCSOR:087 transported to has domain "Causal claim or model", and an estimate is used here as the claim. PROPPR figures are given qualitatively.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
