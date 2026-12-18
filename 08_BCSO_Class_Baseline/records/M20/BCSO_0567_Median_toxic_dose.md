---
id: BCSO:0567
label: Median toxic dose
module: M20
parent: Information content entity
constraints: A01, A34, A42, A45
predicates: none
links:
  - BCSOR:101 BCSO:0556 | derived from: the value is the 50% point of a quantal dose-response relationship for a harmful endpoint
  - BCSOR:103 BCSO:0149 | is about: the value describes a stated adverse effect used as the endpoint, in a stated population
  - BCSOR:102 BCSO:0060 | indicator of: with the effective median it is a crude population indicator of how far an intensity sits from harm
  - BCSOR:025 BCSO:0428 | contributes to: it is the numerator of the therapeutic index
  - BCSOR:066 BCSO:0213 | the value holds only for the endpoint, route, population and time window it was measured in
---
# BCSO:0567 Median toxic dose

## 1. Identity
ID BCSO:0567, label Median toxic dose, module M20 Pharmacodynamics & Modulation, release parent Information content entity.
Release definition (RC-3.0 draft, Tier 3): "The dose producing a specified toxic effect in 50% of a population (TD50); the median lethal dose is a special case."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.
Scope note for this record: it treats the class as a pharmacological construct, the harm-side partner of Median effective dose BCSO:0566 in the therapeutic index. It deliberately gives no dose figures for any named agent, in field 16 or anywhere else, because such figures belong to product labels, poisons information services and regulatory dossiers and not to an ontology record.

## 2. Ontological category
An information content entity: a population statistic read from a cumulative frequency distribution for a harmful endpoint, carrying the endpoint, route, population and window it was computed for. The parent fits, and the bearer is a study population and an endpoint rather than an individual. [authoring judgment]

## 3. Scope and distinctions
An instance is one agent, one defined harmful endpoint, one route, one population and one window, with the dose at which half the population shows that endpoint. The class exists in this baseline for one structural reason: without a harm-side median there is no computable ratio to the benefit-side median, and so no quantitative statement of margin at population level [S1, high] [S2, high].
- Median effective dose BCSO:0566: the benefit-side partner, identical in construction and incomparable in endpoint.
- Therapeutic index BCSO:0428: the ratio of the two, whose transportability is bounded by the weaker of them.
- Therapeutic window BCSO:0152 and Safety margin BCSO:0060: the range and the distance a clinician actually works with; both are richer than the ratio, because they take exposure variability and the slopes of the distributions into account.
- Adverse effect BCSO:0149 and Toxic injury BCSO:0356: the realized harm. This class is a statistic about a population's frequency of a defined harm, not the harm itself, and the distinction matters because a median is not a prediction for anybody.
- Half-maximal inhibitory concentration BCSO:0562 and other graded-curve statistics: again the "50%" differs, being a fraction of one subject's response rather than a fraction of subjects.
- The median lethal dose: by the definition a special case of this class. The record treats it as a construction that belongs to regulatory toxicology and that is, for most purposes in this baseline, superseded by endpoint-specific measures; it gives no values.

## 4. Necessary conditions
- A harmful endpoint defined before measurement and decidable per individual; "toxic" with no stated endpoint is not a quantity (A34).
- A declared population, route and observation window, since all three move the value (A45).
- A dose range bracketing the distribution, or the median is an extrapolation (A42).
- A declared setting, because a value from a preclinical setting is not a clinical value whatever its units.

## 5. Required attributes
- `agent_ref`, `toxic_endpoint_definition`, `route`, `population_description`, `setting`, `n`, `observation_window`, `TD50` with units and confidence interval, `slope` of the fitted distribution, `fit_method`, `source_ref`, and a `use_restriction` flag marking that the value is population-level evidence and not a clinical threshold.

## 6. Connections
- is_a Information content entity (upper level, not one of the 300).
- derived from (BCSOR:101) BCSO:0556 Quantal dose-response relationship: the value is the 50% point of a cumulative distribution for a harmful endpoint.
- is about (BCSOR:103) BCSO:0149 Adverse effect: the subject of the value is the defined harmful endpoint whose frequency the distribution describes.
- indicator of (BCSOR:102) BCSO:0060 Safety margin: paired with the benefit-side median it is a crude population-level indicator of margin, and its crudeness is the reason richer classes exist.
- contributes to (BCSOR:025) BCSO:0428 Therapeutic index: it is the numerator of the ratio, and the ratio is no more transportable than this value is.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: endpoint, route, population and window are the validity limits.
- Incoming: Quantal dose-response relationship BCSO:0556 and Therapeutic index BCSO:0428 name this class as a wanted link in their field 24.

## 7. Domain profile bindings
Not warranted: terminologies code substances and adverse effects separately, and a study-level population median belongs to neither, so no clean code exists. [authoring judgment]

## 8. Physiological exemplar
The exemplar here is the construction rather than any agent. Take a defined harmful endpoint that is decidable for each individual, a route, a population and a window; record for each dose group the fraction of individuals showing the endpoint; fit the cumulative distribution; read the dose at which that fraction is one half. The result describes the population, and its usefulness depends almost entirely on the dispersion around it: a steep distribution means nearly all members cross the endpoint within a narrow band, a shallow one means the median describes few members well [S3, high] [S2, high]. In the haemorrhage and shock exemplar the class has no direct bedside instance, because vasopressor and beta-blocker harms in that setting are graded and continuously monitored rather than all-or-none, so the harm side of the margin is handled through Therapeutic window BCSO:0152 and monitoring rather than through a population median; the record notes this as the honest limit of the class in the running case [authoring judgment].

## 9. Failure and pathophysiology
Endpoint ambiguity: "toxic" covers endpoints of utterly different consequence, and a median for a reversible laboratory abnormality and a median for an organ injury are not comparable even for one agent, although both satisfy the definition [S2, high]. Population substitution: a median from a healthy or preclinical population carried to a sick population is a transport claim, and in critical illness both exposure and susceptibility differ [S4, moderate]. Slope neglect: two agents with the same ratio of medians carry different risk if their distributions differ in steepness, which is why percentile-based margins exist [S3, high]. Misuse as a threshold: the single most consequential failure is to read a population median as a clinical threshold for an individual, which it is not and cannot be made into by any rearrangement.

## 10. Observables and measurement
Observable: the dose at which the cumulative fraction of the population showing the defined harmful endpoint reaches one half, in dose units. Procedure: dose groups, a binary endpoint per individual, probit or logistic regression on log dose, the median reported with its confidence interval and the slope [S3, high] [S2, high]. Limits: not observable in an individual; specific to endpoint, route, population, setting and window; and for many agents the harm-side distribution is estimated from heterogeneous sources rather than designed studies, so confidence intervals are wide and often not reported at all [S2, high] [S4, moderate].

## 11. Temporal behaviour
A static statistic of a completed study whose value depends on the observation window, since a longer window finds more individuals crossing a harmful endpoint. For harms with a latency, the window must exceed it or the median is an artefact of a short follow-up, and this is a standard reason harm-side values are revised upwards in severity and downwards in dose as longer observations accumulate [S2, high] [S4, moderate].

## 12. Clinical reasoning use
Question: at population level, how far is the intensity that benefits from the intensity that harms, for defined endpoints? The class supplies the harm-side half of that comparison and nothing more. Its use in reasoning is to rank agents and to flag those whose benefit and harm distributions sit close together as requiring monitoring, individualization and tighter titration; its misuse is as a number to dose against, or as a reassurance that a particular patient is far from harm [S2, high] [S3, high].

## 13. Intervention and pharmacological evidence
Where a regulator designates an agent as having a narrow therapeutic ratio, the designation rests on the ratio of harm-side to benefit-side medians together with evidence of exposure variability, and it carries consequences for prescribing and substitution; that is a regulatory basis rather than a trial result [Evidence: guideline] [S5, moderate]. The practice of replacing a single lethal-endpoint median with endpoint-specific harm measures, and of reporting the distribution's slope alongside any median, is expert consensus in toxicology rather than a trial finding [Evidence: expert consensus] [S2, high] [S6, moderate].

## 14. Non-biological realization
The intensity at which half of a set of test cases shows a defined failure or harm: the setting of a parameter at which half an evaluation suite trips a declared harm criterion, reported with the criterion and the suite. The translation keeps the structural role, the harm-side partner of a benefit-side median in a margin, and keeps the same limitation, that the median predicts nothing about any individual case. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Let Q(D) be the cumulative fraction of the population showing the defined harmful endpoint at dose D. Under a log-normal tolerance distribution, probit(Q) = (log D - log TD50)/sigma_tox, so TD50 is the dose at Q = 0.5. With the benefit-side distribution P(D) on the same dose scale, the therapeutic index is TI = TD50/ED50, and a margin robust to differing slopes uses extreme percentiles of the two distributions instead of their medians, for example a low harm percentile over a high benefit percentile; the two formulations diverge exactly when the slopes differ, which is the formal reason a ratio of medians is a crude margin [S2, high] [S3, high].

## 16. Parameters and ranges
- median toxic dose for the declared harmful endpoint, route and population | TD50 | agent-, endpoint- and population-specific; this record gives no agent-specific values, which belong to product labelling and regulatory dossiers | mass per body mass per administration | [authoring judgment]
- dispersion of individual thresholds in the fitted harm-side distribution | sigma_tox | wider dispersion makes the median less informative and a percentile-based margin preferable | log dose units | [S3, high]
- therapeutic index formed with the benefit-side median | TI | TD50/ED50 | dimensionless | [S2, high]
- slope-robust margin preferred when the two distributions differ in steepness | CSF | a low harm percentile divided by a high benefit percentile, for example TD1/ED99 | dimensionless | [S2, high]
- median effective dose, the benefit-side partner this value is read against | ED50 | the dose producing the specified intended response in half the declared population | mass per body mass per administration | [S2, high]

## 17. Computational realization
A `TD50` study-level record `{agent_ref, toxic_endpoint_definition, route, population_description, setting, n, window, value, unit, ci, slope, fit_method, use_restriction}` held strictly as population evidence. RT04 (type and unit checker) enforces dose units and the presence of a confidence interval (A34, A42); RT05 (semantic validator) refuses a record with no endpoint definition, refuses to compare two harm-side medians with different endpoints, and refuses to pair medians from different populations or windows into a ratio without a declared transport assumption (A45); RT07 (plan composer) may read the derived ratio as a flag that an agent needs individualization and monitoring, and is refused any use of the value as a dosing threshold; RT09 (assurance kernel) requires both slopes before accepting a margin claim built on medians. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class supplies P007 ActionAdmissible and P016 SafeAbstentionRequired with the harm side of a population-level ratio, and P006 EvidenceSufficient with evidence whose endpoint, population and window must be recorded before the ratio is usable; it also bears on P017 ReassessmentRequired, since a narrow ratio is grounds for closer monitoring and reassessment rather than for a different dose [S7, high].

## 19. Executable check
`td50_valid(record)` requires the agent, a decidable harmful endpoint definition, the route, the population, the setting, the window, the value with units and confidence interval, and the fitted slope. It refuses a record whose endpoint is given only as "toxicity"; refuses a value whose dose range did not bracket the median; refuses to form a therapeutic index with a benefit-side median from a different population, route or window; and refuses any request to return the value as a clinical dosing threshold for an individual.

## 20. Falsifier
If, for a defined endpoint, route, population and window, independent studies returned harm-side medians differing far beyond their confidence intervals, the claim that the condition set determines the value would be wrong. At class level: if ratios of medians ordered agents the same way as percentile-based margins across agents whose distributions differ markedly in slope, the record's insistence that the ratio is crude would be unsupported.

## 21. Competency questions
- For defined endpoints, how far apart do the benefit and harm distributions of this agent sit at population level?
- Is a ratio built from these two medians trustworthy, given their slopes, populations and windows?
- Does a narrow ratio call for a different agent, for individualization, or for closer monitoring?

## 22. Axiom bindings
- A01 Contextualized identity: the value inherits the endpoint, population, route, setting and window it was computed in.
- A34 Semantic determinacy: the harmful endpoint must be a decidable criterion and the units dose units, or no validator can use the value.
- A42 Measurement determinacy: the value is a measurement record and carries quantity kind, value, unit and uncertainty.
- A45 Reference contextuality: the population and endpoint are constitutive of the median, not metadata about it.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on measuring drug action and on unwanted effects (chapter and page to confirm); not opened in this session.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter, quantal dose-response, therapeutic index and certain safety factor sections, and the drug toxicity chapter (edition and page to confirm); not opened in this session.
- S3: Finney DJ, 1971, Probit Analysis, 3rd edition, Cambridge University Press; cited for the tolerance-distribution model, medians, slopes and their confidence intervals (page to confirm); not opened in this session.
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams and Wilkins; variability and special population chapters (edition and page to confirm); not opened in this session, graded moderate.
- S5: United States Code of Federal Regulations, 21 CFR 320.33, criteria for drugs with a narrow therapeutic ratio; cited as the regulatory use of a ratio of medians; regulation text not opened in this session, graded moderate.
- S6: Organisation for Economic Co-operation and Development, Test Guidelines for acute toxicity, which replaced classical lethal-endpoint median determinations with endpoint-specific and reduced-animal methods; cited for the move away from a single lethal median; guidelines not opened in this session, graded moderate.
- S7: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006, P007, P016 and P017.

## 24. Known gaps and limitations
Release finding: the definition treats "a specified toxic effect" as one kind of endpoint, but harms differ in reversibility and consequence, and two medians for one agent under different endpoints are not comparable; the release has no class for endpoint severity in this construction, so the record requires the endpoint definition as an attribute and asks a validator to refuse comparison. Second finding: the definition makes the median lethal dose a special case, which is formally right and practically misleading, since that construction has largely been replaced in regulatory toxicology; the record keeps the class but gives no values of either kind. Third: a ratio of medians is a crude margin whenever the two distributions differ in slope, and the release has no class for the slope of a quantal curve, so it sits here as a required attribute, as it does in BCSO:0566. Fourth: the record gives no numeric exemplar row in field 16 for the class's own quantity, because no agent-independent value exists and agent-specific values belong to labelling rather than to a class record; this is a deliberate departure from the Tier 1 gate's preference for a numeric exemplar row wherever a sourced number exists. Fifth: no relation in this release expresses "is the harm-side counterpart of", so the pairing with Median effective dose BCSO:0566 is carried only through their shared links to Therapeutic index BCSO:0428 and Quantal dose-response relationship BCSO:0556.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
