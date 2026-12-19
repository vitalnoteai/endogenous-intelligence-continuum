---
id: BCSO:0784
label: Determinant
module: M26
parent: BCSO:0083
constraints: A14, A15, A37, A48, A53
predicates: none
links:
  - BCSOR:025 BCSO:0787 | a determinant contributes to the incidence of a condition in a population
  - BCSOR:025 BCSO:0788 | determinants that differ in distribution across subpopulations contribute to outcome disparities
  - BCSOR:025 BCSO:0129 | at the individual scale a determinant contributes to risk
  - BCSOR:094 BCSO:0276 | a determinant is asserted at a declared scale (individual, community, policy) and its effect is not transported across scales without a rule
---
# BCSO:0784 Determinant

## 1. Identity
ID BCSO:0784, label Determinant, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0083 Etiologic factor. Tier 2.
Definition (RC-3.0 additions): "A factor at any scale that causally shapes the occurrence or distribution of states or outcomes in a system or population."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An entity, process or condition in a causal role toward occurrence or distribution of outcomes. Parent Etiologic factor (contributes to initiation of a pathological or failure process) fits determinants of disease, but the definition is wider: determinants also shape favourable outcomes and distributions, not only the initiation of a pathological process; field 24. Rose distinguished causes of cases (why this individual) from causes of incidence (why this population has this rate) [S1, high]. [authoring judgment]

## 3. Scope and distinctions
An instance names the factor, the outcome, the scale, the population, and the causal claim with its evidence. Examples: tobacco smoking for lung cancer incidence; road design and speed limits for injury incidence; distance to a trauma centre for mortality after major haemorrhage; income for many health outcomes [S2, high].
- Etiologic factor BCSO:0083 (parent): causes initiation of a pathological process in a system. Test: a determinant may act on a population's distribution without being a cause of any one case (Rose's causes of incidence).
- Predisposing factor BCSO:0084: raises a system's susceptibility. Test: a predisposing factor is one kind of individual-scale determinant.
- Risk BCSO:0129: a probability. Test: the determinant is the cause, risk the probability it shapes.
- Confounder BCSO:0254 and Exposure variable BCSO:0252: roles of variables in a causal model. Test: a determinant is a factor in the world; it may play those roles in an analysis.
- Contextual factor BCSO:0783: modifies functioning given a condition. Test: a determinant shapes occurrence or distribution of the condition or outcome.

## 4. Necessary conditions
- A named factor and a named outcome.
- A causal claim (not only association) with a declared model and evidence (A14).
- A declared scale. Remove the causal claim and it is only a correlate.

## 5. Required attributes
- `factor_ref`, `outcome_ref`, `scale` (A53), `population_ref`, `causal_model_ref`, `effect_estimate_ref`, `evidence_ref`, `layer` (individual, community, living and working conditions, structural), `modifiable`, `time` (A02).

## 6. Connections
- is_a BCSO:0083 Etiologic factor (RC-3.0 parent; narrow fit, field 24).
- contributes to (BCSOR:025) BCSO:0787 Incidence: speed limits change injury incidence.
- contributes to (BCSOR:025) BCSO:0788 Outcome disparity: unequal distance to trauma care contributes to rural-urban differences in trauma mortality.
- contributes to (BCSOR:025) BCSO:0129 Risk: smoking raises an individual's risk of lung cancer.
- valid at scale (BCSOR:094) BCSO:0276 Scale.
- Incoming: Population-level intervention BCSO:0792 targets determinants.

## 7. Domain profile bindings
Not warranted: determinants span every scale from genes to policy and are coded through their specific content (exposure codes, social history codes), with no class-level terminology code.

## 8. Physiological exemplar
For death from traumatic haemorrhage in a region, determinants include individual factors (anticoagulant use, age), event factors (mechanism, seat belt use), and system factors (prehospital time, access to a trauma centre). Care at trauma centres was associated with lower mortality than at non-trauma centres for severely injured patients [S3, moderate]; access to them is a population-scale determinant. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning failures: treating a correlate as a determinant (A15); reading a population determinant as an individual cause (ecological fallacy); and looking only for causes of cases, which misses determinants that act on the whole distribution and that matter most for incidence [S1, high]. [authoring judgment]

## 10. Observables and measurement
Effect estimates (relative risk, risk difference) from cohort, case-control or experimental studies; the population attributable fraction combines prevalence of the determinant with its effect [S4, high].

## 11. Temporal behaviour
Determinants act with latencies from minutes (alcohol on injury risk) to decades (tobacco on cancer) and can act across the life course; structural determinants change slowly. [authoring judgment]

## 12. Clinical reasoning use
Question: what shapes how often this outcome occurs here, and which of those factors can be changed? Ignoring the class limits prevention to high-risk individuals and misses determinants that shift the whole distribution [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Rose argued that a population strategy acting on a determinant across the whole distribution can prevent more cases than a high-risk strategy, because many cases arise among the many at moderate risk [Evidence: expert consensus] [S1, high]. The WHO Commission on Social Determinants of Health recommended action on daily living conditions and on the distribution of power, money and resources [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
Upstream drivers of fleet-level failure distributions: training regime, deployment policy, monitoring budget, incentive structures for operators. Changing one shifts the failure rate across the whole fleet. Mapping kind: causal/mechanistic only where a causal model is declared, otherwise heuristic; TM0. [authoring judgment]

## 15. Mathematical representation
A determinant D of outcome Y at scale σ: a variable in a causal model with causal effect E[Y | do(D = d1)] − E[Y | do(D = d0)] ≠ 0 at σ. Population attributable fraction (Levin) for a binary determinant with prevalence p and relative risk RR: PAF = p (RR − 1) / (1 + p (RR − 1)) [S4, high].

## 16. Parameters and ranges
- population attributable fraction for a binary determinant | PAF | p (RR − 1) / (1 + p (RR − 1)) | proportion | [S4, high]

## 17. Computational realization
A `Determinant` record with factor, outcome, scale, causal model and estimate. RT05 (semantic validator) refuses a determinant asserted from an association alone and refuses projecting a population-scale effect onto an individual without a rule; RT08 (planner) ranks modifiable determinants as prevention targets. [authoring judgment]

## 18. Predicate roles
No predicate names Determinant. A causal claim that a factor is a determinant must meet P006 EvidenceSufficient for its intended use, and targeting it in a plan is checked by P018 MechanismMatched (here a policy or causal relation, not a pathophysiological mechanism) [S5, high]. [authoring judgment]

## 19. Executable check
`validate_determinant(d)` refuses one with no causal model or evidence, refuses one with no declared scale, refuses using a population attributable fraction as the probability that an individual's case was caused by the determinant, and refuses a determinant whose outcome is undefined.

## 20. Falsifier
If changing a factor recorded as a determinant, by intervention or natural experiment, left the occurrence or distribution of the outcome unchanged at the declared scale, the determinant claim would be wrong.

## 21. Competency questions
- What determines the incidence of this outcome in this population, at which scales?
- Which determinants are modifiable, and what fraction of cases are attributable to each?
- Is the evidence causal or only associational?

## 22. Axiom bindings
- A14 Causal-claim burden: a determinant is a causal claim with model and evidence.
- A15 Association non-equivalence: a correlate is not a determinant.
- A37 Multi-scale consistency: population and individual determinant effects are kept apart.
- A48 Causal role contextuality: a factor may be a determinant in one model and a confounder in another.
- A53 Scale binding: the determinant's scale is declared.

## 23. Source register
- S1: Rose G, 1985, Sick individuals and sick populations, International Journal of Epidemiology 14(1):32 to 38.
- S2: Commission on Social Determinants of Health, 2008, Closing the gap in a generation: health equity through action on the social determinants of health, Final report, Geneva: World Health Organization.
- S3: MacKenzie EJ et al., 2006, A national evaluation of the effect of trauma-center care on mortality, New England Journal of Medicine 354(4):366 to 378.
- S4: Rothman KJ, Greenland S and Lash TL, 2008, Modern Epidemiology, 3rd edition, Lippincott Williams and Wilkins; measures of effect and impact, attributable fractions (page to confirm).
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006, P018.

## 24. Known gaps and limitations
Release finding: the parent BCSO:0083 Etiologic factor is defined by initiation of a pathological or failure process; the definition of Determinant covers favourable outcomes and distributions and causes of incidence that are not causes of any case. The parent is too narrow; Etiologic factor would fit better as a subclass of Determinant, or both under "Causal factor". Wished relation: "determinant of" (factor to the distribution of an outcome in a population), distinct from contributes to, which is read as a cause of individual events. Wanted Tier 3 link: Structural determinant BCSO:0810 will hang from this class.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
