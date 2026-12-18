---
id: BCSO:0556
label: Quantal dose-response relationship
module: M20
parent: Information content entity
constraints: A01, A42, A45, A53, A54
predicates: none
links:
  - BCSOR:103 BCSO:0777 | is about: a quantal curve is about a population, not about one patient's graded response
  - BCSOR:101 BCSO:0097 | derived from: it is built from measurement records of an all-or-none endpoint across individuals
  - BCSOR:097 BCSO:0520 | coupled to: the graded and quantal views describe the same pharmacology at different scales
  - BCSOR:025 BCSO:0428 | contributes to: the median effective and median toxic doses read from quantal curves give the therapeutic index
  - BCSOR:095 BCSO:0152 | aggregated by: the therapeutic window for a population is an aggregation over individual thresholds, and the aggregation rule must be declared
---
# BCSO:0556 Quantal dose-response relationship

## 1. Identity
ID BCSO:0556, label Quantal dose-response relationship, module M20 Pharmacodynamics & Modulation, frozen parent Information content entity.
Frozen definition: "The relationship between dose and the proportion of a population showing a specified all-or-none response; the cumulative distribution of individual thresholds."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
An information content entity: a cumulative distribution function over dose, whose values are proportions of a declared population. The definition's second clause is the important one, since it says what the curve is rather than what it looks like: the sigmoid shape of a quantal curve comes from the distribution of individual thresholds and not from receptor occupancy. [authoring judgment]

## 3. Scope and distinctions
An instance is one endpoint in one population: the proportion of patients in whom a specified degree of analgesia is achieved at each dose; the proportion in whom a defined toxic effect occurs; in the shared case, the proportion of patients with septic shock whose mean arterial pressure reaches 65 mmHg at each noradrenaline infusion rate, which is a quantal curve over a criterion rather than a graded curve over pressure [S1, high] [S2, high].
- Concentration-response relationship BCSO:0520: graded, within one system. The two are at different scales and are the commonest pair to be confused: a graded curve's EC50 is a concentration at which an individual shows half its own maximal effect, while a quantal curve's ED50 is a dose at which half a population crosses a threshold, and neither can be read off the other without the distribution of thresholds (A53) [S3, high].
- Median effective dose (BCSO:0566, Tier 3) and Median toxic dose (BCSO:0567, Tier 3): the parameters read from this curve. They are Tier 3 while the curve is Tier 2, so this record carries ED50 and TD50 in field 16 without being able to link to their classes.
- Therapeutic index BCSO:0428: the ratio of a toxic to an effective dose, which only this class's curves can supply, since both numbers are population medians for all-or-none endpoints.
- Non-monotonic dose-response BCSO:0547: a graded curve whose slope changes sign. A cumulative distribution cannot decrease, so a falling quantal curve is evidence of a changed endpoint, a mixture of populations or an error, which is a useful diagnostic.
- Diagnostic sensitivity BCSO:0374: also a proportion of a population meeting a criterion, but with respect to a condition rather than a dose. The forms are similar and the subjects differ.
- Prevalence BCSO:0778 and Incidence BCSO:0787: population quantities without a dose axis.

## 4. Necessary conditions
- A specified all-or-none criterion, declared in advance: a graded response dichotomised after the fact produces a curve whose shape depends on the cut-point, which must then be reported as part of the endpoint (A42).
- A declared population with its composition, since the curve is the distribution of that population's thresholds and no other's (A45).
- Dose or exposure on the x-axis with a declared regimen, and the proportion responding on the y-axis, bounded 0 to 1 and non-decreasing.
- A declared observation window, because "showing the response" is time-bounded and a longer window moves every point up.

## 5. Required attributes
- `agent_ref`, `endpoint` with its criterion and cut-point, `population_ref` with composition, `dose_levels` and the number observed at each, `proportion_responding` with confidence intervals, `observation_window`, `ED50` or `TD50` with uncertainty, `slope`, `model` (probit, logit, empirical), `covariates` where the distribution is stratified.

## 6. Connections
- is_a Information content entity (upper level, not one of the 300).
- is about (BCSOR:103) BCSO:0777 Population: the subject of the curve is a population, and the single most important thing the class does is keep that from being read as a statement about an individual.
- derived from (BCSOR:101) BCSO:0097 Measurement record: each point is a count over individuals assessed against the criterion, so provenance includes the criterion and the window as well as the doses.
- coupled to (BCSOR:097) BCSO:0520 Concentration-response relationship: the graded and the quantal view describe the same underlying pharmacology at different scales and are connected only through the distribution of individual thresholds.
- contributes to (BCSOR:025) BCSO:0428 Therapeutic index: the index is a ratio of two medians, both of which come from curves of this class, which is why an index quoted without its endpoints is uninterpretable.
- aggregated by (BCSOR:095) BCSO:0152 Therapeutic window: a population-level window is an aggregation over individual thresholds, and the rule that performs the aggregation must be declared (A54), since a window that holds for the median patient need not hold for a subgroup.
- Incoming: Potency BCSO:0530 reports ED50 from it; Median effective dose BCSO:0566 and Median toxic dose BCSO:0567 at Tier 3 are its parameters; Target population BCSO:0485 is the population class a study declares.

## 7. Domain profile bindings
Not warranted: dose-response curves are study artifacts described in protocols and statistical plans rather than coded clinical observables, and no domain profile in this release carries study-artifact vocabulary. [authoring judgment]

## 8. Physiological exemplar
Vasopressor dosing in septic shock, read quantally. The graded view is each patient's own pressure response to rising noradrenaline; the quantal view is the proportion of patients reaching the mean arterial pressure target of 65 mmHg at each infusion rate, with the endpoint "target reached and sustained for a declared interval" fixed in advance [S2, high] [S1, high]. The two views answer different questions and the quantal one is the question a protocol asks: what rate should be reachable before an additional agent is added? The companion curve is for harm, the proportion developing a defined arrhythmia or ischaemic complication at each rate, and the distance between the two curves, not the distance between two points on one patient's graded curve, is what a therapeutic index expresses [S4, high]. A second, cleaner clinical case is anaesthetic induction, where the proportion of patients losing a response to a stimulus at each dose is quantal by construction and no dichotomisation is imposed after the fact [S3, high].

## 9. Failure and pathophysiology
The characteristic failures are inferential. The ecological error: reading the ED50 as the dose that half-works in a patient, when it is the dose at which half of patients cross a threshold, and in a population with a wide threshold distribution the median patient may be far from the median dose's behaviour [S3, high]. The cut-point error: dichotomising a graded response after the fact, so that the curve's position encodes the analyst's threshold choice as much as the pharmacology [S5, moderate]. The window error: a longer observation window raises every proportion, so two curves for the same agent are comparable only at equal windows [S5, moderate]. And the mixture error: a shallow or stepped curve usually means the population contains subgroups with different thresholds, which is information about the covariates rather than about the agent [S3, high] [S6, moderate].

## 10. Observables and measurement
The observable is a count: of individuals assessed and of individuals meeting the criterion, at each dose, within the window. The derived quantities are the proportion with its confidence interval, dimensionless and bounded 0 to 1, and the fitted median dose with its slope, in dose units [S5, moderate] [S3, high]. Fitting is conventionally by probit or logit regression on log dose, where the slope expresses the spread of the threshold distribution: a steep curve means a narrow spread and a predictable population, a shallow one a heterogeneous population [S5, moderate]. Limits: the curve is specific to the criterion, window, population and regimen, and an interval estimate at the extremes needs large numbers, so ED95 is much less precisely estimated than ED50 from the same study [S5, moderate].

## 11. Temporal behaviour
The curve has no time course of its own but is doubly time-bound: the observation window fixes what counts as showing the response, and the regimen fixes when the dose was given, so a single-dose and a steady-state curve for the same agent and endpoint are different objects [S5, moderate]. Over longer periods the population's threshold distribution itself shifts, through tolerance, through case mix and through changes in supportive care, so a curve is also dated and should not be transported across eras without that declaration [S3, high].

## 12. Clinical reasoning use
Question: at this dose, what proportion of patients like this one cross the threshold we care about, and what proportion cross the one we fear? That is the question behind protocol dose selection, starting doses and the therapeutic index, and it is not answerable from an individual's graded response. Ignoring the class produces the individual-population confusion in both directions: applying a population median to a patient as though it were their own threshold, and generalising one patient's response to the population [S3, high]. Its honest use at the bedside is narrow: it sets expectations and starting points, and the individual's own response then supersedes it, which is why titration exists [S2, high].

## 13. Intervention and pharmacological evidence
Dose selection in regulatory development rests on quantal analyses of efficacy and safety endpoints across a declared population, and guidance requires the endpoint and the population to be prespecified rather than derived after the fact [Evidence: guideline] [S7, moderate]. The therapeutic index and its limitations as a population summary are textbook pharmacology [Evidence: mechanistic] [S3, high]. In septic shock, titration to a prespecified pressure target rather than to a fixed dose is guideline practice precisely because the population curve does not predict the individual's threshold [Evidence: guideline] [S2, high]. The statistical account of quantal curves as cumulative threshold distributions, and probit analysis as the standard fit, is long established [Evidence: mechanistic] [S5, moderate].

## 14. Non-biological realization
The fraction of model instances, seeds or prompts showing a behaviour as intervention intensity rises: a pass-rate curve over a threshold criterion, which is cumulative by construction and whose steepness reports the spread of instance-level thresholds rather than any instance's own sensitivity. The translation preserves both traps, reading a population pass rate as a single instance's probability of success, and letting the threshold be chosen after the data are seen. Mapping kind: formal; TM0. [authoring judgment]

## 15. Mathematical representation
Let individual thresholds D_i be distributed with cumulative distribution F. The quantal relationship is P(D) = F(D), the proportion of the population whose threshold is at or below D, so P is non-decreasing and bounded 0 to 1, and ED50 = F^-1(0.5). With log-normal thresholds the probit form is P(D) = Phi((log D - mu)/sigma), where mu = log ED50 and sigma is the spread; the logit form is P(D) = 1/(1 + exp(-(log D - mu)/s)). The therapeutic index is TI = TD50/ED50, both medians from curves of this class with their own endpoints, and the margin that matters for a population is the distance between the upper tail of the effective curve and the lower tail of the toxic curve, for example ED99 against TD1, which can be unfavourable even when TI is large; that discrepancy is a property of the two slopes and is the formal reason TI alone is a weak safety statement [S5, moderate] [S3, high].

## 16. Parameters and ranges
- proportion of the population showing the specified response at a given dose | P | 0 to 1, non-decreasing in dose | dimensionless | [S5, moderate]
- dose at which half the population shows the specified effect | ED50 | population-, endpoint- and window-specific | mg/kg or dose units of the declared regimen | [S3, high]
- dose at which half the population shows the specified toxic effect | TD50 | population-, endpoint- and window-specific | mg/kg or dose units of the declared regimen | [S3, high]
- therapeutic index as the ratio of the two medians | TI | TD50/ED50; larger is better, with no universal threshold and no guarantee at the tails | dimensionless | [S3, high]
- spread of the log-threshold distribution fitted by probit regression | sigma | larger values mean a more heterogeneous population and a shallower curve | log dose units | [S5, moderate]
- mean arterial pressure criterion that defines the all-or-none endpoint in the shared septic shock example | MAP_target | 65 | mmHg | [S2, high]
- number of individuals assessed at each dose level, below which an interval estimate at the tails is not supportable | n_per_dose | study-specific; tail quantiles such as ED95 need far more than the median does | count | [S5, moderate]

## 17. Computational realization
A `QuantalDoseResponse` record `{agent_ref, endpoint{criterion, cut_point}, population_ref, observation_window, points[{dose, n, responders}], model, ED50, slope, covariates, dated}`, held as a study artifact with its provenance rather than as a property of the agent. RT04 (type and unit checker) enforces that proportions lie in 0 to 1 and that the fitted curve is non-decreasing; RT05 (semantic validator) refuses a quantal record with no prespecified criterion or no observation window, and refuses to apply a population median to an individual as that individual's threshold (A53); RT07 uses it for starting-dose selection and then yields to the individual's observed response, which is the titration handover; RT12 (cohort and aggregation) owns the aggregation rule by which population windows are formed and must declare it (A54); RT06 (evidence weighing) downgrades a curve whose cut-point was chosen after the data were seen. [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. A quantal curve is an evidence input to P006 EvidenceSufficient for dose-selection decisions, and its population character is exactly what P012 MappingEntitled and P013 ReplayValid must guard, since applying a population curve to an individual without the threshold distribution is an unentitled scale transfer [S8, high]. It also bears on P017 ReassessmentRequired in the weak sense that an individual far outside the population's threshold distribution is a reason to revisit the mechanism and the exposure rather than to keep escalating.

## 19. Executable check
`quantal_curve(points, model, endpoint)` returns the fitted median, slope and interval estimates. It refuses a dataset whose fitted proportions decrease with dose, since a cumulative distribution cannot fall, and reports a changed endpoint or a mixed population instead; refuses a curve with no prespecified criterion or no observation window; refuses to report an ED50 as an individual's threshold; refuses tail quantiles such as ED95 when the number observed per dose cannot support them; and refuses to form a therapeutic index from curves with different populations, endpoints or windows.

## 20. Falsifier
If, for a curve recorded under a fixed criterion, population and window, the proportion responding fell as dose rose over a replicated range, the class's cumulative-distribution premise would be violated for that case and the endpoint or the population would have to be wrong. At class level: if quantal curves for all-or-none endpoints systematically failed to behave as threshold distributions, for instance if ED50 were independent of the population's composition, the definition's second clause would be false. The practical instance-level falsifier is a re-analysis with a different cut-point that moves ED50 while the underlying graded data are unchanged, which falsifies the claim that the endpoint was all-or-none in the first place.

## 21. Competency questions
- At this dose, what proportion of patients like this one are expected to reach the criterion, and over what window?
- How heterogeneous is the population's threshold distribution, and does the curve's slope warrant a single starting dose?
- Is the therapeutic index quoted for this agent built from comparable effective and toxic curves, and does the margin hold at the tails?

## 22. Axiom bindings
- A01 Contextualized identity: a curve holds for one agent, endpoint, population, regimen and window.
- A42 Measurement determinacy: the all-or-none criterion and its cut-point must be declared in advance, or the curve's position is an artefact of the analysis.
- A45 Reference contextuality: the curve is the threshold distribution of the declared population and does not transport to another without a stated assumption.
- A53 Scale binding: population medians are not individual thresholds, and the class exists largely to enforce that boundary.
- A54 Aggregation transparency: the rule by which individual thresholds are aggregated into a population statement, and into a population therapeutic window, must be declared.

## 23. Source register
- S1: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; dosage and administration section, used here only for the dosing frame of the example (label version and revision date to confirm).
- S2: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter on quantal dose-response, ED50, TD50 and the therapeutic index (edition and page to confirm).
- S4: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on drug toxicity and on measurement of drug effect (chapter and page to confirm).
- S5: Finney DJ, 1971, Probit Analysis, 3rd edition, Cambridge University Press; quantal responses as cumulative threshold distributions and probit estimation (chapter and page to confirm).
- S6: Vandenberg LN et al., 2012, Hormones and endocrine-disrupting chemicals: low-dose effects and nonmonotonic dose responses, Endocrine Reviews 33(3):378 to 455; cited here only for the point that curve shape can reflect population heterogeneity and design, details not re-extracted.
- S7: International Council for Harmonisation, ICH E4, Dose-response information to support drug registration, 1994; requirement for prespecified endpoints and populations in dose-response assessment (section not verified).
- S8: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P006, P012, P013 and P017.

## 24. Known gaps and limitations
Release finding: the parent is the upper-level Information content entity rather than Response function BCSO:0314, which is the parent of the graded sibling BCSO:0520. The two sibling concepts therefore sit under different parents, and nothing in the ontology records that they are two views of the same pharmacology at different scales; the BCSOR:097 coupled to link carries that by hand. Second finding: the parameters this class exists to supply, Median effective dose BCSO:0566 and Median toxic dose BCSO:0567, are Tier 3 while the curve is Tier 2, so ED50 and TD50 appear in field 16 as symbols with no classes to link to, and Therapeutic index BCSO:0428, which is built from them, is Tier 2 and can be linked. Third: the definition does not mention the observation window, although every proportion in a quantal curve is window-dependent, nor the requirement that the criterion be prespecified; both are carried in fields 4, 5 and 19 of this record and should arguably be in the definition. Fourth: there is no relation for "parameter of", so the relationship between this curve and the medians read from it cannot be expressed even when those classes come into scope. Wanted links: BCSOR:077 BCSO:0566 Median effective dose and BCSO:0567 Median toxic dose, Tier 3; a scale-pairing relation to BCSO:0520 stronger than BCSOR:097 coupled to.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
