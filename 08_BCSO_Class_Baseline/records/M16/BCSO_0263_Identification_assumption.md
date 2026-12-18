---
id: BCSO:0263
label: Identification assumption
module: M16
parent: Information content entity
constraints: A12, A14, A30, A31
predicates: none
links:
  - BCSOR:001 BCSO:0117 | part of: identification assumptions are among the explicit causal assumptions of a declared causal model
  - BCSOR:067 BCSO:0212 | an identification assumption can be shown violated by a counterexample, such as a stratum with no exposed units
  - BCSOR:066 BCSO:0213 | an identification assumption states the boundary conditions under which observed contrasts equal causal contrasts
---
# BCSO:0263 Identification assumption

## 1. Identity
ID BCSO:0263, label Identification assumption, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "An assumption required to identify a causal estimand from observed or experimental data."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a proposition about the data-generating process that, if true, makes a causal estimand a known function of the observed-data distribution. Most identification assumptions are not fully testable from the data they license [S1, high]. Parent Information content entity fits.

## 3. Scope and distinctions
Instances: exchangeability (no unmeasured confounding), conditional on declared covariates; positivity (every covariate stratum has a non-zero probability of each exposure level); consistency (well-defined versions, observed outcome equals the potential outcome for the received exposure); no interference; no measurement error in key variables; and for mediation, no mediator-outcome confounding affected by exposure [S1, high]. Instrumental-variable and front-door assumptions are further instances [S2, high].
- Transportability assumption BCSO:0264: licenses moving an identified effect from a source to a target population, not identifying it in the source.
- Hypothesis BCSO:0113: a proposition under test; an identification assumption is a proposition taken as given for an analysis, with sensitivity analysis for departures.
- Boundary condition BCSO:0213: a validity limit of a model in general; an identification assumption is the specific condition under which data identify an estimand.
- Precondition BCSO:0144: a condition for executing an action, not for identifying an effect.

## 4. Necessary conditions
- It names the estimand it serves to identify.
- It is required: dropping it leaves the estimand unidentified, or identified only within bounds.
- It is stated precisely enough to be assessed (by design, by data checks where partly testable, or by sensitivity analysis).

## 5. Required attributes
- `estimand_ref`, `type` (exchangeability, positivity, consistency, no interference, IV relevance or exclusion, front-door, MAR, other), `statement`, `conditioning_set`, `basis` (design, subject-matter knowledge, data check), `testability` (testable, partly testable, untestable), `sensitivity_analysis_ref`, `status` (assumed, supported, doubted, violated).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- part of (BCSOR:001) BCSO:0117 Causal model: identification assumptions are among the model's explicit assumptions.
- has counterexample (BCSOR:067) BCSO:0212 Counterexample: for example an empty covariate stratum refuting positivity.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the conditions under which the identification holds.
- Incoming: Causal effect estimate BCSO:0262 depends on it.

## 7. Domain profile bindings
Not warranted: identification assumptions are statements about specific analyses, and no external terminology codes them independently of the analysis they serve.

## 8. Physiological exemplar
In CRASH-2, randomization with concealed allocation and placebo control supports exchangeability by design, and the fixed dose and route support consistency [S3, high]. In a registry comparison of plasma ratios, exchangeability requires that injury severity, shock depth and time from injury fully capture why patients received different ratios, and positivity requires that patients dying in the first hour had a real chance of receiving a high ratio, which is doubtful [S4, moderate] [authoring judgment].

## 9. Failure and pathophysiology
Identification fails by unmeasured confounding (exchangeability), by deterministic treatment rules or rapid death (positivity), by bundled treatment versions (consistency), and by spill-over such as blood-bank depletion during a mass-casualty event (no interference) [S1, high] [S5, high]. The reasoning failure is leaving assumptions implicit, so that an estimate looks causal by default. [authoring judgment]

## 10. Observables and measurement
Positivity is partly checkable from the distribution of propensity scores and covariate overlap [S5, high]. Exchangeability given measured covariates is not testable from the data; negative-control outcomes or exposures can detect some violations [S6, moderate]. Sensitivity analyses such as the E-value quantify how strong a violation would need to be [S7, moderate].

## 11. Temporal behaviour
For time-varying treatments, sequential exchangeability and positivity must hold at every decision time [S1, high].

## 12. Clinical reasoning use
Question: what must be true for this number to be a causal effect, and is it true here? Ignoring the class leads to treating adjusted registry associations as causal without stating, or checking, what they rely on. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: identification assumptions concern how evidence licenses a causal reading, and no clinical intervention acts on them; design choices such as randomization are recorded with the estimate.

## 14. Non-biological realization
In online experiments, the stable unit treatment value assumption (no interference) fails in marketplaces and social networks where one user's treatment affects another's outcome; cluster-randomized designs address it [S8, moderate]. Mapping kind: identity/reuse.

## 15. Mathematical representation
Under conditional exchangeability Y^a ⊥ A | L, positivity P(A = a | L = l) > 0 for all l with P(L = l) > 0, and consistency Y = Y^A, the counterfactual mean is identified by the g-formula E[Y^a] = Σ_l E[Y | A = a, L = l] P(L = l) [S1, high]. Graphically, identification follows from the back-door or front-door criterion or do-calculus [S2, high].

## 16. Parameters and ranges
- practical positivity flag, propensity score near bounds | e(L) | below about 0.05 or above about 0.95 flags poor overlap | probability | [authoring judgment]

## 17. Computational realization
An `IdentificationAssumption` record attached to the estimand and estimate. RT05 refuses to label an estimate causal unless every assumption required by the declared identification strategy is listed; runs available checks (overlap diagnostics for positivity) and sets status to doubted when they fail; requires a sensitivity-analysis link for untestable assumptions in high-consequence use. RT07 propagates a violated status to every estimate that depends on the assumption. [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0263. P006 EvidenceSufficient can, by profile policy, require that causal evidence for a proposed use declare its identification assumptions and their status; the assumption is not a predicate argument. [authoring judgment]

## 19. Executable check
`check_identification(estimate)` refuses an estimate whose identification strategy lacks a required assumption (for example back-door adjustment without exchangeability and positivity), refuses positivity marked "supported" when overlap diagnostics fail, and returns UNKNOWN rather than "satisfied" for untestable assumptions without sensitivity analysis (A12).

## 20. Falsifier
If a declared identification assumption were violated (shown by a negative control or an empty stratum) and yet estimates relying on it matched randomized benchmarks closely and repeatedly, the claim that the assumption was required for that estimand would be weakened.

## 21. Competency questions
- Which assumptions identify this estimand from these data?
- Which of them are testable, which were checked, and with what result?
- How strong a violation would overturn the conclusion?

## 22. Axiom bindings
- A12 Uncertainty explicitness: untestable assumptions are marked unverified, not satisfied.
- A14 Causal-claim burden: a causal claim must identify the assumptions under which it holds; these are those assumptions.
- A30 Counterexample obligation: each assumption should state what observation would count against it.
- A31 Boundary-condition obligation: the assumption fixes the limits within which the identified effect is valid.

## 23. Source register
- S1: Hernán MA and Robins JM, 2020, Causal Inference: What If, Boca Raton: Chapman and Hall/CRC (citation form recommended by the authors; book available online), chapters 3, 7 and 19; page not verified. Verified 2026-12-18.
- S2: Pearl J, 2009, Causality: Models, Reasoning, and Inference, 2nd edition, Cambridge University Press, chapter 3 (starts p. 65). Verified 2026-12-18.
- S3: CRASH-2 trial collaborators (Shakur H, Roberts I et al.), 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734), 23 to 32, doi:10.1016/S0140-6736(10)60835-5. Verified 2026-12-18.
- S4: Snyder CW, Weinberg JA, McGwin G et al., 2009, The relationship of blood product ratio to mortality: survival benefit or survival bias?, Journal of Trauma 66(2), 358 to 364 including published discussion, doi:10.1097/TA.0b013e318196c3ac, PMID 19204508. Verified 2026-12-18.
- S5: Westreich D and Cole SR, 2010, Invited commentary: positivity in practice, American Journal of Epidemiology 171(6), 674 to 677.
- S6: Lipsitch M, Tchetgen Tchetgen E and Cohen T, 2010, Negative controls: a tool for detecting confounding and bias in observational studies, Epidemiology 21(3), 383 to 388.
- S7: VanderWeele TJ and Ding P, 2017, Sensitivity analysis in observational research: introducing the E-value, Annals of Internal Medicine 167(4), 268 to 274.
- S8: Kohavi R, Tang D and Xu Y, 2020, Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing, Cambridge University Press, chapter 22, Leakage and Interference between Variants (starts p. 226). Verified 2026-12-18.

## 24. Known gaps and limitations
The positivity flag thresholds are authoring judgment; practice varies. The RC-2.2 core, carried into RC-3.0 has no "tests" relation from a check or sensitivity analysis to an assumption; BCSOR:067 has counterexample covers only refutation. BCSOR:001 part of is used for assumption-in-model, matching the Causal model definition's "makes explicit causal assumptions".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
