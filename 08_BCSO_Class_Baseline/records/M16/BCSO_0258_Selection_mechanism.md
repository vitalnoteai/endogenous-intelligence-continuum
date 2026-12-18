---
id: BCSO:0258
label: Selection mechanism
module: M16
parent: Mechanism
constraints: A12, A13, A15, A31
predicates: none
links:
  - BCSOR:001 BCSO:0112 | part of: a selection mechanism is one part of the data-generating process that produced the records
  - BCSOR:025 BCSO:0108 | selection related to exposure and outcome contributes selection bias to estimates
  - BCSOR:025 BCSO:0105 | censoring and non-observation by a selection mechanism contribute to missingness in the record
  - BCSOR:018 BCSO:0249 | constrained by: inclusion operates through the declared sampling process, whose frame bounds what selection can admit
---
# BCSO:0258 Selection mechanism

## 1. Identity
ID BCSO:0258, label Selection mechanism, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent Mechanism.
RC-3.0 definition: "A mechanism governing inclusion, observation, censoring, missingness, or analysis selection that can alter inference."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process or relational structure: the causal process by which units, measurements or time points enter (or leave) the analysed data. Parent Mechanism fits: it is a causally organized set of entities and activities producing a phenomenon (the selected dataset) [S1, high].

## 3. Scope and distinctions
An instance is any process that decides which units or values are in the analysis: survival to hospital arrival, survival long enough to receive plasma, loss to follow-up, lactate drawn only in patients who look sick, exclusion of patients with missing data, or restriction to a trauma-centre registry [S1, high].
- Sampling process BCSO:0249: the deliberate selection of units by design; a selection mechanism includes unplanned and outcome-related selection.
- Data-generating process BCSO:0112: the whole process producing records; selection is one part.
- Missingness BCSO:0105: the representation that data are absent; the selection mechanism is the cause of that absence.
- Bias BCSO:0108: the distortion; selection bias is one source.
- Collider BCSO:0256: selection on a collider is the structural form of most selection bias [S1, high].

## 4. Necessary conditions
- A process that determines inclusion, observation, censoring or analysis subset.
- A dependence of that process on variables in the causal model (otherwise selection is ignorable for the estimand).
- A declared estimand for which the dependence can alter inference.

## 5. Required attributes
- `process_description`, `selection_indicator` (S), `depends_on[]` (variables affecting S), `stage` (inclusion, observation, censoring, analysis), `missingness_class` (MCAR, MAR, MNAR, unknown), `handling` (weighting, imputation, sensitivity analysis, none), provenance (A13).

## 6. Connections
- is_a Mechanism BCSO:0116 (release parent).
- part of (BCSOR:001) BCSO:0112 Data-generating process: selection is part of how the data came to be.
- contributes to (BCSOR:025) BCSO:0108 Bias: selection bias.
- contributes to (BCSOR:025) BCSO:0105 Missingness: censoring and selective measurement produce absent values.
- constrained by (BCSOR:018) BCSO:0249 Sampling process: the sampling frame bounds what selection can admit.
- Incoming: Collider BCSO:0256 participates in it.

## 7. Domain profile bindings
Not warranted: selection mechanisms are study and system specific processes, and no external terminology codes a selection process as such.

## 8. Physiological exemplar
Massive-transfusion registries include only patients who survived long enough to receive blood products; early deaths occur before high plasma ratios can accumulate, so selection on survival time favoured high-ratio groups. In one massively transfused cohort (n = 134), 54 percent of deaths and 68 percent of blood products occurred in the first 6 hours [S2, moderate]. Prospective designs that align time zero (PROMMTT) and randomization (PROPPR) were later used to address this [S3, moderate] [S4, moderate].

## 9. Failure and pathophysiology
Selection reasoning fails when an analysis treats a selected dataset as if it were the target population, when complete-case analysis assumes missing completely at random without checking, and when censoring related to prognosis (patients transferred out when stable) is treated as uninformative [S5, high] [S1, high].

## 10. Observables and measurement
Selection is assessed from the flow of units (screened, eligible, enrolled, analysed), proportions missing by variable and time, and comparisons of included versus excluded units on measured covariates [S5, high]. The missingness mechanism is not fully testable from the observed data; MNAR can only be addressed by assumptions and sensitivity analysis [S5, high].

## 11. Temporal behaviour
Selection operates at entry (eligibility), during follow-up (censoring, dropout) and at analysis; in haemorrhage the strongest selection happens in the first hours, when deaths are concentrated [S2, moderate].

## 12. Clinical reasoning use
Question: who is missing from this evidence, and why? Ignoring the class leads to applying registry findings from survivors-to-admission to all injured patients, and to trusting associations built on who happened to have a lactate drawn. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a selection mechanism shapes evidence rather than physiology, and design or analytic remedies such as weighting and imputation are methods rather than clinical interventions.

## 14. Non-biological realization
A fraud-detection model trained only on transactions that an earlier rule flagged for review sees labels only for the selected cases; the selection rule is a selection mechanism that biases learned fraud rates [authoring judgment]. In online experiments, telemetry loss that differs by arm (sample ratio mismatch) is a selection mechanism [S6, moderate]. Mapping kind: identity/reuse.

## 15. Mathematical representation
Add a selection indicator S to the causal DAG with parents pa(S); analysis conditions on S = 1. Selection bias for the effect of A on Y is absent when Y ⊥ S | A, L in the relevant sense, and can be corrected by inverse probability of selection weighting w = 1 / P(S = 1 | A, L) when P(S = 1 | A, L) > 0 and the covariates are sufficient [S1, high]. Missingness classes MCAR, MAR, MNAR describe P(R | Y_obs, Y_mis) [S5, high].

## 16. Parameters and ranges
Not warranted: selection fractions and dependence strengths are specific to each study, registry or system and have no class-level values.

## 17. Computational realization
A `SelectionMechanism` node in the causal model with an explicit S indicator. RT05 refuses to label an estimate generalizable to a target population when an outcome-dependent selection is declared without weighting or sensitivity analysis; RT06 and the provenance store keep the inclusion flow so selection is reconstructable (A13). Missing values produced by selection are stored as UNKNOWN with the mechanism attached, never imputed as normal (A12). [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0258. P006 EvidenceSufficient can require, by profile, that the selection mechanism of causal evidence be declared and handled; the mechanism is not an argument of the predicate. [authoring judgment]

## 19. Executable check
`check_selection(estimate)` refuses to mark an estimate as applying to the target population when the declared selection depends on the outcome or its causes and no weighting or sensitivity analysis is attached; refuses complete-case analysis labelled MCAR without supporting checks; returns UNKNOWN when the selection mechanism is undeclared.

## 20. Falsifier
If estimates from survivor-selected haemorrhage registries matched randomized or time-aligned estimates for the same exposure-outcome pair across studies, the claim that survival selection materially biases them would be refuted for that question.

## 21. Competency questions
- Which processes decided which units and values are in this dataset?
- Does selection depend on the outcome or its causes?
- Is the missingness handled under an explicit and defensible mechanism?

## 22. Axiom bindings
- A12 Uncertainty explicitness: values absent because of selection are represented as missing with a mechanism, not as normal.
- A13 Provenance requirement: inclusion flow and selection rules must be reconstructable for high-consequence inference.
- A15 Association non-equivalence: an association within a selected sample does not by itself entail causation.
- A31 Boundary-condition obligation: a dataset's selection mechanism defines the limits within which its estimates are valid.

## 23. Source register
- S1: Hernán MA, Hernández-Díaz S and Robins JM, 2004, A structural approach to selection bias, Epidemiology 15(5), 615 to 625.
- S2: Snyder CW, Weinberg JA, McGwin G et al., 2009, The relationship of blood product ratio to mortality: survival benefit or survival bias?, Journal of Trauma 66(2), 358 to 364 including published discussion, doi:10.1097/TA.0b013e318196c3ac, PMID 19204508. Verified 2026-12-18.
- S3: Holcomb JB et al., 2013, The prospective, observational, multicenter, major trauma transfusion (PROMMTT) study: comparative effectiveness of a time-varying treatment with competing risks, JAMA Surgery 148(2), 127 to 136.
- S4: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5), 471 to 482.
- S5: Little RJA and Rubin DB, 2019, Statistical Analysis with Missing Data, 3rd edition, Wiley; chapter/page not verified. Verified 2026-12-18.
- S6: Kohavi R, Tang D and Xu Y, 2020, Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing, Cambridge University Press, chapter 21, Sample Ratio Mismatch and Other Trust-Related Guardrail Metrics (starts p. 219). Verified 2026-12-18.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the definition merges sampling-by-design, censoring, missingness and analysis restriction into one class; profiles may need subclasses. Selection mechanism is in M16 while Missingness BCSO:0105 and Data-generating process BCSO:0112 are in M07, so their records should cross-reference this one. Relation wished: "selects on" from a selection mechanism to a variable.
Source check 2026-12-18: the statement that early deaths were "mostly from exsanguination" is not in the Snyder 2009 abstract (S2) and was removed; it is replaced by the abstract's timing figures.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
