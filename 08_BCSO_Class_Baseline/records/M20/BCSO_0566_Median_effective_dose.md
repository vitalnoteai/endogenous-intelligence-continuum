---
id: BCSO:0566
label: Median effective dose
module: M20
parent: Information content entity
constraints: A01, A34, A42, A45
predicates: none
links:
  - BCSOR:101 BCSO:0556 | derived from: the value is the 50% point of a quantal dose-response relationship in a declared population
  - BCSOR:103 BCSO:0141 | is about: the value describes a dose or intensity of an intervention, not a concentration at a target
  - BCSOR:102 BCSO:0530 | indicator of: it is the population-level stand-in for potency towards the intended effect
  - BCSOR:025 BCSO:0428 | contributes to: it is the denominator of the therapeutic index
  - BCSOR:066 BCSO:0213 | the value holds only for the endpoint, route, population and time window it was measured in
---
# BCSO:0566 Median effective dose

## 1. Identity
ID BCSO:0566, label Median effective dose, module M20 Pharmacodynamics & Modulation, release parent Information content entity.
Release definition (RC-3.0 draft, Tier 3): "The dose producing a specified response in 50% of a population (ED50)."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
An information content entity: a population statistic read from a cumulative frequency distribution, carrying the endpoint, route and population it was computed for. The parent fits. The bearer of the quantity is a population and an endpoint, not an individual and not a molecule. [authoring judgment]

## 3. Scope and distinctions
An instance is one agent, one all-or-none endpoint, one route, one population and one observation window, with the dose at which half the population shows the endpoint: for example the dose of an anaesthetic agent at which half of a stated population no longer responds to a stated stimulus [S1, high] [S2, high].
- Half-maximal effective concentration BCSO:0539 (EC50): the midpoint of a graded curve in one system. The "50%" means the midpoint of one subject's response magnitude, not the fraction of subjects responding. The two classes are the single most consequential confusion in this part of the module, and a validator should refuse to interconvert them.
- Quantal dose-response relationship BCSO:0556: the curve this value is read from; without it the number has no construction.
- Median toxic dose BCSO:0567: the same statistic for a harmful endpoint; the pair is what makes the therapeutic index computable.
- Therapeutic index BCSO:0428 and Therapeutic window BCSO:0152: the derived ratio and the exposure range. The ratio is only as transportable as the two medians that made it.
- Dose or intensity BCSO:0141: the quantity kind the value belongs to, which is why its unit is a dose unit and not a concentration.
- Potency BCSO:0530: the concept. This value operationalizes it at the population level, and it mixes pharmacokinetic variability between individuals with pharmacodynamic sensitivity, so it is a less pure potency measure than EC50.

## 4. Necessary conditions
- An all-or-none endpoint defined before measurement: "responded" must be decidable for each individual (A34).
- A declared population, because between-subject variability is what the distribution describes and a different population gives a different median (A45).
- A declared route and observation window, since the same agent by a different route or read at a different time gives a different value.
- A dose range spanning the distribution on both sides of the median, or the value is an extrapolation (A42).

## 5. Required attributes
- `agent_ref`, `endpoint_definition`, `route`, `population_description`, `n`, `observation_window`, `ED50` with units and confidence interval, `slope` of the fitted probit or logit, `fit_method`, `species_or_setting`, `source_ref`.

## 6. Connections
- is_a Information content entity (upper level, not one of the 300).
- derived from (BCSOR:101) BCSO:0556 Quantal dose-response relationship: the median is the 50% point of that cumulative distribution, and it inherits the distribution's endpoint and population.
- is about (BCSOR:103) BCSO:0141 Dose or intensity: the subject of the value is an administered dose, which is why it is not interchangeable with a concentration statistic.
- indicator of (BCSOR:102) BCSO:0530 Potency: at population level this value is what potency towards the intended effect is reported as.
- contributes to (BCSOR:025) BCSO:0428 Therapeutic index: it is the denominator of that ratio, and the ratio cannot be more transportable than it is.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: endpoint, route, population and window are the validity limits of the value.
- Incoming: Quantal dose-response relationship BCSO:0556, Potency BCSO:0530 and Therapeutic index BCSO:0428 name this class as a wanted link in their field 24.

## 7. Domain profile bindings
Not warranted: no clinical terminology codes a population dose statistic; terminologies code the substance and the endpoint separately, and the median belongs to a study rather than to either. [authoring judgment]

## 8. Physiological exemplar
Anaesthesia provides the cleanest clinical instance of the construction, because the endpoint is genuinely all-or-none for each patient: a stated fraction of patients fail to respond to a stated stimulus at a stated exposure, and the dose or concentration at which that fraction is one half is the median for that population and endpoint [S1, high] [S2, high]. The steepness of the distribution matters as much as its median: a steep distribution means almost all of a population crosses the endpoint within a narrow dose band, while a shallow one means the median describes few of its members well [S3, high]. In the haemorrhage and shock exemplar the class does not describe the vasopressor infusion, which is titrated to a continuous target and so is described by a graded exposure-response relationship and EC50 rather than by a population median; the record notes this because the two are frequently conflated in exactly that setting [authoring judgment].

## 9. Failure and pathophysiology
Endpoint drift: if "responded" is redefined between studies, the medians are not comparable, and this is the commonest reason published values for one agent differ [S2, high]. Population substitution: a median from a healthy population carried to a sick one is a transport claim without its assumptions, and in shock both exposure and sensitivity differ [S4, moderate]. Individual inference: the median says nothing about any individual, and using it as a starting dose for a patient treats a population statistic as a personal prediction, which the slope of the distribution shows to be unjustified when the distribution is shallow [S3, high]. Species or setting substitution: a value from a preclinical setting is not a clinical value, however its units are written.

## 10. Observables and measurement
Observable: the dose at which the cumulative fraction of the population showing the endpoint reaches one half, in dose units (for example mass per body mass). Procedure: dose groups across a range, a binary endpoint recorded per individual, probit or logistic regression of cumulative fraction on log dose, with the median and its confidence interval reported together with the slope [S3, high] [S2, high]. Limits: the value is an estimate with a confidence interval that widens sharply when the dose range is narrow or the groups small; it is specific to its endpoint, route, population and window; and no bedside measurement corresponds to it, since it cannot be observed in one patient [S3, high].

## 11. Temporal behaviour
A static statistic of a completed study, but endpoint-time dependent: the same population read at a later time shows a different cumulative fraction, so the window is part of the value. Over longer horizons the median for a population drifts as the population changes, for example with co-medication patterns or comorbidity prevalence, which is a reason to treat published values as versioned rather than permanent [S2, high].

## 12. Clinical reasoning use
Question: at what intensity does half of this population achieve the intended effect, and how tightly is the population grouped around it? The second half is what makes the first usable, and the class is one of the two inputs to a safety ratio. The error from ignoring it is twofold: to treat the median as a dose for an individual, and to compare two agents' medians obtained with different endpoints, routes or populations as though they measured the same thing [S2, high] [S3, high].

## 13. Intervention and pharmacological evidence
Dose selection from quantal data, with the median and the distribution's slope together, is standard pharmacological practice and is described as such in the textbooks rather than established by any single trial [Evidence: mechanistic] [S2, high] [S1, high]. Where a regulator defines a narrow-therapeutic-index agent, it does so by the ratio of such medians together with evidence of exposure variability, which is a regulatory rather than a trial basis [Evidence: guideline] [S5, moderate].

## 14. Non-biological realization
The intensity at which half of a set of test cases shows the intended behaviour: the setting of a parameter, such as a retrieval threshold or an intervention strength, at which half an evaluation suite passes a declared binary criterion, reported with the suite and the criterion, since a median that comes from one suite describes no individual case. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Let P(D) be the cumulative fraction of the population showing the endpoint at dose D. Under a log-normal tolerance distribution, probit(P) = (log D - log ED50)/sigma, so ED50 is the dose at P = 0.5 and sigma is the dispersion of individual thresholds; equivalently a logistic form P(D) = 1/(1 + (ED50/D)^nH), where the fitted nH here describes population dispersion and not molecular cooperativity, a point the record keeps explicit because the same symbol is used in graded curves for a different quantity. The ratio of a toxic to an effective median gives the therapeutic index, and a slope-robust alternative uses extreme percentiles rather than the two medians, because two distributions with equal medians and different slopes do not carry equal risk [S3, high] [S2, high].

## 16. Parameters and ranges
- median effective dose for the declared endpoint, route and population | ED50 | agent-, endpoint- and population-specific; reported with its confidence interval or it is not a quantity | mass per body mass per administration | [S2, high]
- dispersion of individual thresholds in the fitted tolerance distribution | sigma_pop | wider dispersion makes the median less informative for any individual | log dose units | [S3, high]
- slope parameter of the fitted quantal curve, describing population dispersion rather than molecular cooperativity | nH | fitted per distribution; not interchangeable with a graded-curve coefficient | dimensionless | [S3, high]
- therapeutic index formed with the corresponding toxic median | TI | TD50/ED50 | dimensionless | [S2, high]
- half-maximal effective concentration, the graded-curve statistic this class must not be conflated with | EC50 | a concentration at a midpoint of one subject's graded response, not a population fraction | mol/L | [S6, high]

## 17. Computational realization
An `ED50` study-level record `{agent_ref, endpoint_definition, route, population_description, n, window, value, unit, ci, slope, fit_method}` held as evidence about a population, never as a dosing parameter for a patient. RT04 (type and unit checker) enforces dose units and refuses a concentration unit in this field (A34, A42); RT05 (semantic validator) refuses to interconvert this value with a half-maximal effective concentration, refuses a value with no endpoint definition (A45), and refuses to use it as an individual starting dose; RT07 (plan composer) may use it to rank agents and to form a therapeutic index, not to set a dose; RT09 (assurance kernel) requires the distribution's slope alongside the median before any safety ratio is accepted. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class supplies P006 EvidenceSufficient with population-level efficacy evidence whose endpoint and population are recorded, and P012 MappingEntitled with the quantity whose transport between populations must be declared; it is also one of the two inputs P007 ActionAdmissible needs when admissibility rests on a benefit-to-harm ratio [S7, high].

## 19. Executable check
`ed50_valid(record)` requires the agent, a binary endpoint definition, the route, the population, the sample size, the window, the value with units and confidence interval, and the fitted slope. It refuses a value whose dose range did not bracket the median; refuses a value given in concentration units; refuses to apply the value to an individual as a starting dose; and refuses to form a therapeutic index from medians obtained in different populations, routes or windows without a declared transport assumption.

## 20. Falsifier
If repeated studies in the same declared population, endpoint, route and window returned medians differing far beyond their confidence intervals, the claim that the condition set determines the value would be wrong. At class level: if the dose needed by individuals were unrelated to the population distribution from which the median was computed, the tolerance-distribution interpretation underlying the class would fail.

## 21. Competency questions
- At what intensity does half of this population achieve the intended effect, and how dispersed are its members around that point?
- Is this published median comparable with that one, given their endpoints, routes and populations?
- Can this median be used to choose a dose for this patient, and if not, what can it be used for?

## 22. Axiom bindings
- A01 Contextualized identity: the value inherits the population, endpoint, route and window it was computed in.
- A34 Semantic determinacy: the endpoint must be a decidable binary criterion and the units must be dose units for the value to be computable.
- A42 Measurement determinacy: the value is a measurement record and carries quantity kind, value, unit and uncertainty.
- A45 Reference contextuality: the population and endpoint are the reference context the median is defined against.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on measuring drug action and on general anaesthetics (chapter and page to confirm); not opened in this session.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter, quantal dose-response and therapeutic index sections (edition and page to confirm); not opened in this session.
- S3: Finney DJ, 1971, Probit Analysis, 3rd edition, Cambridge University Press; cited for the tolerance-distribution model, the median and its confidence interval (page to confirm); not opened in this session.
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams and Wilkins; variability and special population chapters (edition and page to confirm); not opened in this session, graded moderate.
- S5: United States Code of Federal Regulations, 21 CFR 320.33, criteria for drugs with a narrow therapeutic ratio; cited as the regulatory use of a ratio of medians; regulation text not opened in this session, graded moderate.
- S6: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606; cited for the distinction between graded and quantal statistics.
- S7: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006, P007 and P012.

## 24. Known gaps and limitations
Release finding: the definition says "a specified response in 50% of a population" without requiring the population, route or observation window to be declared, and those three are what make two published medians incomparable; A45 and the BCSOR:066 boundary-condition link carry the obligation here. Second finding: nothing in the release prevents a profile from treating this class and Half-maximal effective concentration BCSO:0539 as the same kind of "50%", although one is a fraction of individuals and the other a fraction of one subject's maximal response; the record asks a validator to refuse the interconversion, and a release-level unit or quantity-kind distinction would be better. Third: the median alone is not a safe basis for any ratio, since two distributions with equal medians and different slopes carry different risk; the release has no class for the slope of a quantal curve, so it lives here as a required attribute. Fourth: no relation in this release expresses "is a percentile of" or "is a statistic of a population", so BCSOR:101 derived from and BCSOR:103 is about together have to carry the construction.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
