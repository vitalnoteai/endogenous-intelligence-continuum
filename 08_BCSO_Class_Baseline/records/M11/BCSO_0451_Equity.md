---
id: BCSO:0451
label: Equity
module: M11
parent: Quality
constraints: A37, A45, A52, A53
predicates: none
links:
  - BCSOR:117 BCSO:0777 | quality of: the distribution of outcomes, resources or access across the groups of a population
  - BCSOR:063 BCSO:0452 | evaluated under: a declared fairness criterion grounded in the justice principle
  - BCSOR:102 BCSO:0788 | indicated by: measured outcome disparities between subpopulations are the evidence judged for inequity
  - BCSOR:094 BCSO:0276 | equity is asserted at population scale, not of an individual case
---
# BCSO:0451 Equity

## 1. Identity
ID BCSO:0451, label Equity, module M11 Governance & Workflow, RC-3.0 parent Quality. Tier 2.
Definition (RC-3.0 additions): "A quality of a distribution of outcomes, resources or access across groups judged against a declared fairness criterion; an avoidable, unjust disparity is an inequity."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A quality of a population-level distribution, with a normative component: it requires a fairness criterion. Parent Quality fits for the distributional property; the judgment against a criterion is evaluative (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: equity of access to timely trauma care across regions; equity of a deterioration model's sensitivity across racial groups; equity of oximetry accuracy across skin pigmentation [S4, moderate].
- Outcome disparity BCSO:0788: a measured difference stated without normative judgment; inequity is a disparity judged avoidable and unjust [S2, high] [S3, high].
- Access BCSO:0457: one of the distributed goods.
- Bias BCSO:0108: systematic error in measurement or estimation; bias can produce inequity (oximetry) but is not itself a distributional judgment.
- Ethical principle BCSO:0452: justice supplies the criterion.

## 4. Necessary conditions
- A distribution across declared groups.
- A declared fairness criterion (equal outcomes, equal access for equal need, calibration parity, and others).
- A judgment of avoidability and injustice for inequity. Without the criterion, only disparity is stated.

## 5. Required attributes
- `population_ref`, `groups[]` (definition and source), `distributed_good` (outcome, resource, access), `measure`, `fairness_criterion`, `disparity_estimates` with uncertainty, `avoidability_judgment`, `authority_ref`, `time`.

## 6. Connections
- quality of (BCSOR:117) BCSO:0777 Population.
- evaluated under (BCSOR:063) BCSO:0452 Ethical principle: justice.
- indicated by (BCSOR:102) BCSO:0788 Outcome disparity.
- valid at scale (BCSOR:094) BCSO:0276 Scale: population.

## 7. Domain profile bindings
Not warranted: equity is a normative population quality without a clean code in clinical terminologies or measurement standards.

## 8. Physiological exemplar
Pulse oximetry overestimates arterial oxygen saturation more often in Black than in White patients: occult hypoxaemia (arterial saturation below 88 percent with pulse oximetry 92 to 96 percent) occurred about three times as often in Black patients in a large US cohort [S4, moderate]. In shock monitoring, a device-level bias becomes an inequity in who is recognized as hypoxaemic. [authoring judgment]

## 9. Failure and pathophysiology
Inequity arises from unequal access, from biased measurement, and from algorithms that encode biased proxies: a widely used care-management algorithm that predicted cost as a proxy for need underestimated the illness of Black patients [S5, moderate]. Reasoning errors: judging equity without declaring the criterion; incompatible fairness criteria cannot all hold at once when base rates differ. [authoring judgment]

## 10. Observables and measurement
Group-stratified rates, differences and ratios of outcomes, access or error rates, with uncertainty; group definitions and data sources declared [S2, high].

## 11. Temporal behaviour
Distributional; tracked over months to years; changes with policy, practice and device updates. [authoring judgment]

## 12. Clinical reasoning use
Question: are benefits and errors of this care, device or model distributed fairly across groups? Equity is one of the six Institute of Medicine aims for health care quality [S1, high]. Ignoring it lets an average performance figure hide systematic failure in a subgroup. [authoring judgment]

## 13. Intervention and pharmacological evidence
Health-system bodies recommend stratified reporting of quality measures to detect inequity [Evidence: expert consensus] [S1, high]. Recalibrating or replacing biased proxies reduced measured algorithmic inequity in a simulation study [Evidence: observational] [S5, moderate].

## 14. Non-biological realization
Fairness metrics across user groups for an AI system (error-rate parity, calibration within groups) judged against a declared criterion. Mapping kind: identity (same statistical construct); TM0. [authoring judgment]

## 15. Mathematical representation
For groups g ∈ G and good or outcome Y: disparity D = h(E[Y | g_1], E[Y | g_2]) with h a difference or ratio; equity judgment E = criterion κ(D, need, context) ∈ {equitable, inequitable, UNKNOWN}. Different κ (demographic parity, equalized odds, calibration) are not jointly satisfiable in general.

## 16. Parameters and ranges
- occult hypoxaemia frequency, Black patients (University of Michigan cohort) | p_occult_Black | 11.7 | percent of paired measurements | [S4, moderate]
- occult hypoxaemia frequency, White patients (same cohort) | p_occult_White | 3.6 | percent of paired measurements | [S4, moderate]

## 17. Computational realization
An `EquityAssessment` object: population, groups, good, measure, criterion, estimates and judgment. RT12 (provenance and replay) computes stratified metrics from pinned data; RT05 (semantic validator) refuses an equity claim with no declared criterion or group definition; RT09 refuses deployment where a profile's equity requirement is unmet. [authoring judgment]

## 18. Predicate roles
No predicate names this class. An equity requirement in a profile can enter P007 ActionAdmissible as a policy constraint and P012 MappingEntitled when a model is transported to a population whose subgroups were not validated. [authoring judgment]

## 19. Executable check
`equity(distribution, groups, criterion)` refuses a judgment without a declared fairness criterion, refuses groups without a stated definition and data source, and refuses to report equity from an unstratified average.

## 20. Falsifier
If group-stratified analysis under the declared criterion found no disparity where the record's exemplar asserts one (for example, equal occult hypoxaemia rates across groups in replication), the exemplar claim would be wrong.

## 21. Competency questions
- Under which fairness criterion was this distribution judged, and with what result?
- Which subgroups bear disproportionate error or harm?

## 22. Axiom bindings
- A37 Multi-scale consistency: population equity is not projected to an individual case.
- A45 Reference contextuality: group comparisons name population, method and context.
- A52 Value plurality: the fairness criterion is a value choice and must be declared.
- A53 Scale binding: equity is asserted at a stated population scale.

## 23. Source register
- S1: Institute of Medicine, 2001, Crossing the Quality Chasm: A New Health System for the 21st Century, National Academies Press.
- S2: Braveman P and Gruskin S, 2003, Defining equity in health, Journal of Epidemiology and Community Health 57(4):254 to 258.
- S3: Whitehead M, 1992, The concepts and principles of equity and health, International Journal of Health Services 22(3):429 to 445.
- S4: Sjoding MW et al., 2020, Racial bias in pulse oximetry measurement, New England Journal of Medicine 383(25):2477 to 2478.
- S5: Obermeyer Z et al., 2019, Dissecting racial bias in an algorithm used to manage the health of populations, Science 366(6464):447 to 453.

## 24. Known gaps and limitations
Release finding: the class mixes a descriptive quality (the distribution) with a normative judgment (against a criterion); a Quality parent covers the first only. No relation reads "judged against"; evaluated under (BCSOR:063) is a healthcare-lifecycle relation used here by analogy. Wished relation: "judged against / criterion for".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
