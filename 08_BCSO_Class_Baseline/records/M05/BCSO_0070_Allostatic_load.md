---
id: BCSO:0070
label: Allostatic load
module: M05
parent: Adaptive burden
constraints: A27, A28, A54
predicates: none
links:
  - BCSOR:095 BCSO:0277 | aggregated by: allostatic load is a composite index built by a declared rule
  - BCSOR:028 BCSO:0191 | manifests as: it is read from a battery of biomarkers
  - BCSOR:038 BCSO:0128 | has prognosis: higher scores predict later disease and decline
  - BCSOR:068 BCSO:0209 | valid in domain profile: used only where the biological construct is intended
---
# BCSO:0070 Allostatic load

## 1. Identity
ID BCSO:0070, label Allostatic load, module M05 Stress, Adaptation & Compensation, RC-3.0 parent Adaptive burden.
RC-3.0 definition: "Cumulative multisystem burden associated with repeated or sustained adaptive regulation, used here only where the source biological construct is explicitly intended."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality (a cumulative burden), operationalized as a composite index. Parent Adaptive burden fits: it is the chronic, multisystem biological case. [authoring judgment]

## 3. Scope and distinctions
- Adaptive burden BCSO:0069: the general class. Acute burden from a single haemorrhage is adaptive burden, not allostatic load.
- Allostatic adaptation BCSO:0040: the regulatory process whose repeated or sustained activation produces the load.
- Load BCSO:0053: realized burden on a component now; allostatic load is cumulative and multisystem.
- Non-biological systems: the release definition restricts this class to the biological construct; machine wear is adaptive burden, not allostatic load.

## 4. Necessary conditions
- A biological organism and the source construct explicitly intended.
- Repeated or sustained adaptive regulation over a long interval (months to years).
- More than one physiological system contributing.

## 5. Required attributes
- `organism_ref`, `index_definition` (markers, cut-offs, aggregation rule), `population_reference`, `assessment_time`, `interval`.

## 6. Connections
- is_a Adaptive burden (release parent, in M05).
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: the MacArthur score counts markers in the highest-risk quartile.
- manifests as (BCSOR:028) BCSO:0191 Biomarker: blood pressure, waist-hip ratio, HDL and total cholesterol, HbA1c, urinary cortisol and catecholamines, DHEA-S.
- has prognosis (BCSOR:038) BCSO:0128 Prognosis: higher scores predicted incident cardiovascular disease and functional decline.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile: human and biomedical profiles only, per the release definition.
- Incoming: Allostatic adaptation BCSO:0040 and Stress response BCSO:0063 increase burden on it.

## 7. Domain profile bindings
Not warranted: no standard terminology code exists for allostatic load; it is defined by study-specific indices.

## 8. Physiological exemplar
The construct: wear and tear from chronic overactivity or dysregulation of mediators such as cortisol and catecholamines [S1, moderate] [S2, moderate]. In the MacArthur studies of successful ageing, a 10-marker index (systolic and diastolic pressure, waist-hip ratio, HDL, total/HDL cholesterol, glycated haemoglobin, urinary cortisol, noradrenaline, adrenaline, serum DHEA-S) was computed by counting markers in the highest-risk quartile [S3, moderate]. Cardiovascular link: sustained sympathetic activation and hypertension are components. Acute haemorrhage is not an instance. [authoring judgment]

## 9. Failure and pathophysiology
High load is associated with cardiovascular disease, metabolic disease, and cognitive and physical decline [S3, moderate]. Reasoning fails when the construct is borrowed for acute burden or for non-biological systems, which the release definition forbids. [authoring judgment]

## 10. Observables and measurement
A composite score (count of markers beyond cut-offs, 0 to 10 in the original battery), dimensionless; marker sets and cut-offs differ between studies, so scores are not comparable across them [S3, moderate].

## 11. Temporal behaviour
Accumulates over years; partly reversible with sustained change in exposures, slowly. [authoring judgment]

## 12. Clinical reasoning use
Question: is this patient carrying a chronic multisystem burden that lowers reserve for an acute insult? In haemorrhage it enters as a moderator of compensatory capacity, not as the acute burden. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: allostatic load is a research index, and no intervention is validated against it as an endpoint.

## 14. Non-biological realization
Not warranted: the release definition restricts the class to the source biological construct, so no non-biological instance applies.

## 15. Mathematical representation
AL = Σ_i 1[m_i in high-risk region_i], over k markers, with regions set by population quantiles; or a z-score sum. The aggregation rule is part of the instance (A54). [S3, moderate]

## 16. Parameters and ranges
- MacArthur battery size | k | 10 | markers | [S3, moderate]
- high-risk cut-off per marker | q | highest-risk quartile | population quantile | [S3, moderate]

## 17. Computational realization
An index object carrying its marker list, cut-offs, population reference and aggregation rule; RT05 may read it as a moderator of reserve priors in human profiles only, and RT03 refuses its use in non-biological profiles. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names allostatic load; as a subclass of adaptive burden it could feed P003 only in a chronic human profile.

## 19. Executable check
`allostatic_load(index)` requires markers, cut-offs, population and rule. It refuses an index in a non-biological profile, and refuses comparison between indices with different marker sets.

## 20. Falsifier
If higher allostatic load scores did not predict later disease or decline in independent cohorts, the construct as operationalized would not be measuring cumulative burden.

## 21. Competency questions
- Does this patient carry a chronic multisystem burden that lowers reserve?
- Which index definition and population was used?

## 22. Axiom bindings
- A27 External reuse: the class reuses the established biological construct rather than redefining it.
- A28 Typed mapping: the construct is not transported to other domains as if equivalent.
- A54 Aggregation transparency: the index must state its markers, cut-offs and rule.

## 23. Source register
- S1: McEwen BS and Stellar E, 1993, Stress and the individual: mechanisms leading to disease, Archives of Internal Medicine 153(18).
- S2: McEwen BS, 1998, Protective and damaging effects of stress mediators, New England Journal of Medicine 338(3).
- S3: Seeman TE, Singer BH, Rowe JW, Horwitz RI and McEwen BS, 1997, Price of adaptation: allostatic load and its health consequences, MacArthur studies of successful aging, Archives of Internal Medicine 157(19).

## 24. Known gaps and limitations
No standard index; marker sets and cut-offs vary. The haemorrhage exemplar does not exercise this class except as a prior moderator.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
