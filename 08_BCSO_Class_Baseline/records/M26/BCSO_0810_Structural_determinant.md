---
id: BCSO:0810
label: Structural determinant
module: M26
parent: BCSO:0784
constraints: A14, A48, A52, A53
predicates: none
links:
  - BCSOR:024 BCSO:0788 | governance, policy and the distribution of resources cause systematic differences in outcomes between subpopulations
  - BCSOR:026 BCSO:0783 | mediated by: structural determinants act through the contextual factors people meet day to day (housing, work, food, services)
  - BCSOR:027 BCSO:0779 | the susceptibility a given exposure produces is moderated by the resources and access a person's position affords
  - BCSOR:111 BCSO:0457 | inhibits: structural arrangements can limit access to needed services
  - BCSOR:084 BCSO:0251 | has causal role: in a causal model it is an upstream common cause of exposure and of outcome, so it confounds and must not be adjusted away as noise
  - BCSOR:039 BCSO:0809 | targeted by: primordial prevention is the intervention level that acts on it
  - BCSOR:018 BCSO:0179 | constrained by: the determinant is instantiated in policy, which is where it can be changed
---
# BCSO:0810 Structural determinant

## 1. Identity
ID BCSO:0810, label Structural determinant, module M26 Population, Prevention & Functioning, parent BCSO:0784 Determinant (RC-3.0 draft addition, Tier 3).
Definition: "A determinant formed by governance, policy and the distribution of resources and power that shapes exposure, susceptibility and access across a population."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A determinant: in the CSDH framework, the structural mechanisms that generate social position and, through it, differential exposure and vulnerability [S1, high]. It is not a quality of an individual; it is a feature of the arrangements a population lives under. [authoring judgment]

## 3. Scope and distinctions
Instances: income distribution and social protection policy; labour market and employment regulation; education access; housing policy and residential segregation; health system financing and coverage rules; discrimination embedded in law or institutional practice.
- Determinant BCSO:0784 (parent): any factor shaping occurrence or distribution; this class names the governance- and distribution-level ones.
- Contextual factor BCSO:0783, Barrier BCSO:0782 and Facilitator BCSO:0786: the intermediary conditions people encounter; structural determinants produce them.
- Predisposing factor BCSO:0084: changes an individual's susceptibility; a structural determinant changes the distribution of predisposing factors.
- Outcome disparity BCSO:0788: the measured difference, stated without normative judgment; Equity BCSO:0451 adds the judgment. This class is a cause of disparity, not the disparity.

## 4. Necessary conditions
- A feature of governance, policy, or the distribution of resources or power.
- Operating across a population, not on one member.
- A declared pathway to exposure, susceptibility or access. Without a pathway it is a social fact, not a determinant (A14).

## 5. Required attributes
- `domain` (economic, political, legal, institutional), `instrument` (law, rule, allocation), `population_ref`, `pathway_description` to exposure, susceptibility or access, `measure` (Gini, coverage rate, segregation index), `causal_role` in the model (A48), `scale` (A53), `time` period.

## 6. Connections
- is_a BCSO:0784 Determinant (release parent).
- causes (BCSOR:024) BCSO:0788 Outcome disparity: the causal model is the CSDH pathway from structural arrangements through social position to differential exposure and vulnerability.
- mediated by (BCSOR:026) BCSO:0783 Contextual factor: the intermediary determinants.
- moderated by (BCSOR:027) BCSO:0779 Susceptibility: position changes what a given exposure does.
- inhibits (BCSOR:111) BCSO:0457 Access.
- has causal role (BCSOR:084) BCSO:0251 Causal variable: typically an upstream common cause, so adjusting for it as a confounder can remove the very effect being studied.
- targeted by (BCSOR:039) BCSO:0809 Primordial prevention: the reading is that primordial prevention targets this class.
- constrained by (BCSOR:018) BCSO:0179 Policy.

## 7. Domain profile bindings
Health information systems code some downstream consequences as health-related social needs (ICD-10 Z55 to Z65 factors influencing health status; SNOMED CT social determinant concepts; Gravity Project value sets) [S4, moderate]. These code an individual's circumstances, not the structural arrangement, which is the distinction this class draws.

## 8. Physiological exemplar
The Whitehall II cohort of British civil servants showed a gradient of coronary heart disease and mortality by employment grade that was not explained by classical risk factors alone, with job control a substantial contributor [S2, high] [S3, high]. The pathway is physiological: chronic stress exposure and limited control act through neuroendocrine and behavioural routes to allostatic load (BCSO:0070) and disease [S1, high]. In the haemorrhage exemplar, the structural determinant appears as time to definitive care: distance to a trauma centre and the organization of trauma networks shape survival from the same injury [authoring judgment].

## 9. Failure and pathophysiology
The characteristic reasoning failure is to treat a structural determinant as an individual-level confounder and adjust it away, which attributes its effect to the behaviours it produces (A48) [S1, high] [authoring judgment]. Second, to record a disparity as a biological difference where the pathway is structural; race used as a biological variable in clinical algorithms is the standard example [S5, high]. Third, to intervene downstream only, where the gradient regenerates.

## 10. Observables and measurement
Area- and policy-level measures: income inequality (Gini coefficient), social protection expenditure, insurance coverage rates, segregation indices, area deprivation indices, and legal indicators. Outcome side: disparity measures (rate differences, rate ratios, slope and relative indices of inequality) across subpopulations [S1, high] [S6, moderate].

## 11. Temporal behaviour
Structural arrangements persist for years to decades and change by legislation or allocation decisions; their health effects accumulate over the life course and appear with long lags, including across generations [S1, high]. Reversal of a policy restores the prior regime over a similar scale.

## 12. Clinical reasoning use
Questions: is the difference I am seeing between groups produced by arrangements rather than by biology, and which part of the pathway can this service act on? It redirects explanation from patient behaviour to conditions, and it sets the level at which an intervention could work (advocacy, service design, outreach), while keeping individual care unchanged [S1, high] [S5, high].

## 13. Intervention and pharmacological evidence
No agent acts on this class. Intervention is structural: the CSDH recommends improving daily living conditions and tackling the inequitable distribution of power, money and resources [Evidence: expert consensus] [S1, high]. Removing race-based adjustment from the kidney function estimating equation changed eligibility and access, an institutional change rather than a treatment [Evidence: expert consensus] [S5, moderate]. Evidence on income and housing interventions comes from natural experiments and is heterogeneous [Evidence: observational] [S6, moderate].

## 14. Non-biological realization
Organizational governance, budget allocation and access policy that systematically determine which teams or agents fail: which services get redundancy and on-call cover, which are run on minimal quota, who may request an exception. Incident rates then differ by position in the organization rather than by the code. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
In a causal diagram, S (structural determinant) → P (social position) → {E (exposure), V (vulnerability), A (access)} → Y (outcome), with S also acting on Y through other paths. The total effect of S on Y is the sum of pathways; conditioning on P or E estimates a direct effect and removes the mediated part, which is usually the effect of interest, so the estimand must be declared (A49-style reasoning carried here by A48 and A14). Disparity measures: rate difference D = Y_1 − Y_2 and the slope index of inequality from a regression of outcome on ranked socioeconomic position. [authoring judgment]

## 16. Parameters and ranges
- Gini coefficient as an income distribution measure | G | 0 to 1 | dimensionless | [S6, moderate]
- mortality gradient across employment grades in Whitehall II | RR_grade | higher in lower grades, not fully explained by classical risk factors | rate ratio | [S2, high]

## 17. Computational realization
A `StructuralDeterminant` record `{domain, instrument, population, pathway, measures, causal_role, period}`, referenced from causal models rather than from patient records. RT03 (ontology and profile resolver) keeps it distinct from individual-level social need codes; RT05 (semantic validator) refuses its use as an adjustment covariate when the declared estimand is the total effect of position on outcome, and refuses a biological interpretation of a disparity whose declared pathway is structural; RT12 (provenance and replay) keeps the subpopulation stratification so equity objectives can be audited. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Structural determinant; the predicates judge one system's state, while this class characterizes population-level arrangements.

## 19. Executable check
`validate_structural_determinant(x)` refuses an instance with no declared pathway to exposure, susceptibility or access, refuses one asserted at individual level (that is a contextual factor or social need), and refuses its use as a confounder for adjustment when the estimand declared is the total effect it mediates.

## 20. Falsifier
If outcome differences between subpopulations persisted unchanged after the structural arrangement was altered and the intermediary conditions it governs had fully equalized, the declared pathway for that determinant would be false.

## 21. Competency questions
- Which arrangement shapes exposure, susceptibility or access for this population, and by which pathway?
- Is the observed disparity attributable to this determinant, and under which causal model?
- At what level can this service act, and what remains outside its reach?

## 22. Axiom bindings
- A14 Causal-claim burden: the pathway from arrangement to outcome is declared with evidence.
- A48 Causal role contextuality: whether it is a confounder, a mediator or the exposure depends on the question.
- A52 Value plurality: fairness criteria are declared rather than assumed.
- A53 Scale binding: it is a population-scale determinant, not an individual attribute.

## 23. Source register
- S1: Solar O and Irwin A, 2010, A conceptual framework for action on the social determinants of health, WHO Commission on Social Determinants of Health discussion paper 2, World Health Organization, Geneva.
- S2: Marmot MG et al., 1991, Health inequalities among British civil servants: the Whitehall II study, Lancet 337(8754):1387 to 1393.
- S3: Bosma H, Marmot MG, Hemingway H, Nicholson AC, Brunner E and Stansfeld SA, 1997, Low job control and risk of coronary heart disease in Whitehall II (prospective cohort study), BMJ 314(7080):558 to 565.
- S4: Gravity Project, HL7 FHIR implementation guide for social determinants of health clinical care; https://www.hl7.org/gravity/; version to confirm.
- S5: Vyas DA, Eisenstein LG and Jones DS, 2020, Hidden in plain sight: reconsidering the use of race correction in clinical algorithms, New England Journal of Medicine 383(9):874 to 882.
- S6: Marmot M, Allen J, Boyce T, Goldblatt P and Morrison J, 2020, Health Equity in England: The Marmot Review 10 Years On, Institute of Health Equity, London.

## 24. Known gaps and limitations
Release finding: the parent Determinant BCSO:0784 is itself placed under Etiologic factor BCSO:0083, which is defined by initiation of a pathological process; a structural determinant shapes distributions, including favourable ones, and often initiates no case, so it inherits a parent that does not fit (Determinant's own record raises the same point). The definition names "power", which the release has no way to represent as an attribute or relation. The class and Contextual factor BCSO:0783 both come from different frameworks (CSDH and ICF) and their boundary is a matter of level, not of kind. Wished relation: "distributes" or "shapes the distribution of", between a determinant and a population-level distribution; causes BCSO:0788 is the nearest and makes a population-scale claim with individual-scale semantics.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0: coherent specification only.
