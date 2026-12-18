---
id: BCSO:0807
label: Health promotion
module: M26
parent: BCSO:0133
constraints: A08, A38, A52, A53
predicates: none
links:
  - BCSOR:039 BCSO:0050 | targets: the intervention aims to raise reserve capacity rather than treat a condition
  - BCSOR:039 BCSO:0077 | targets: it aims to raise resilience to unspecified future stressors
  - BCSOR:039 BCSO:0799 | targets: it builds the system's control over its own health, realized as self-management
  - BCSOR:013 BCSO:0783 | acts through: housing, work, food environment and social support as contextual factors
  - BCSOR:044 BCSO:0809 | precedes: health promotion runs alongside and ahead of the levels that act on named risks
  - BCSOR:111 BCSO:0788 | inhibits: universal programmes can narrow or widen outcome disparities, and equity-oriented designs aim to narrow them
  - BCSOR:088 BCSO:0451 | has objective: equity is a declared objective of the Ottawa Charter framing
---
# BCSO:0807 Health promotion

## 1. Identity
ID BCSO:0807, label Health promotion, module M26 Population, Prevention & Functioning, parent BCSO:0133 Intervention (RC-3.0 draft addition, Tier 3).
Definition: "An intervention that increases a system's control over, and reserve for, its own health rather than targeting a specific condition."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process: a deliberate action, often a programme or policy rather than a single act. Parent Intervention BCSO:0133 fits; the class is deliberately not under Preventive intervention BCSO:0134, since it is not aimed at a specified future dysfunction. [authoring judgment]

## 3. Scope and distinctions
Instances: the Ottawa Charter action areas (healthy public policy, supportive environments, community action, personal skills, reorienting health services) [S1, high]; physical activity promotion; school health education; smoke-free legislation framed as environment-building; workplace wellbeing programmes.
- Primary prevention BCSO:0793: lowers the incidence of a named condition by lowering exposure or susceptibility; the test is whether a condition is named.
- Primordial prevention BCSO:0809: prevents risk factors from emerging in a population; closest neighbour, and policy instruments overlap, but primordial prevention still points at identified risk factors.
- Population-level intervention BCSO:0792: names the unit of delivery, not the aim; health promotion may be delivered individually or to populations.
- Self-management BCSO:0799: a process the system performs to manage an existing condition; health promotion builds the capability, including in people without a condition.

## 4. Necessary conditions
- An intended increase in the system's control over its own health, its reserve, or both.
- No specific condition as the primary target. If a named condition's incidence is the aim, the instance is prevention.
- A declared mechanism of capability or environment change, not only information delivery [authoring judgment].

## 5. Required attributes
- `target_capability` (control, reserve, or both), `delivery_unit` (individual, setting, population), `action_area`, `equity_objective` and distributional measure, `outcome_measures[]` (functioning, reserve proxies, wellbeing), `scale` (A53), `duration`.

## 6. Connections
- is_a BCSO:0133 Intervention (release parent).
- targets (BCSOR:039) BCSO:0050 Reserve capacity.
- targets (BCSOR:039) BCSO:0077 Resilience.
- targets (BCSOR:039) BCSO:0799 Self-management: building the capability to exercise control.
- acts through (BCSOR:013) BCSO:0783 Contextual factor: supportive environments.
- precedes (BCSOR:044) BCSO:0809 Primordial prevention: health promotion is the broader, non-condition-specific orientation that sits with and before the prevention levels.
- inhibits (BCSOR:111) BCSO:0788 Outcome disparity: equity-oriented designs; universal programmes alone can widen it.
- has objective (BCSOR:088) BCSO:0451 Equity.

## 7. Domain profile bindings
Not warranted: health promotion programmes are described in policy frameworks rather than clinical terminologies, and no clean code exists for a non-condition-specific capability intervention.

## 8. Physiological exemplar
Physical activity is the clearest physiological case: regular aerobic training raises maximal oxygen uptake and cardiac reserve, so the same stressor is tolerated at a lower fraction of capacity; this is reserve, not the treatment of a condition [S2, high] [S3, high]. In the haemorrhage exemplar, prior fitness and physiological reserve change tolerance of a given blood loss, though the effect is not quantified for this purpose in a source this record can cite [authoring judgment].

## 9. Failure and pathophysiology
Programme failures: information without capability change (knowing is not doing); interventions whose uptake is highest in the least disadvantaged, widening disparities (the inverse care and intervention-generated inequality pattern) [S4, moderate]; and victim-blaming framings that assign control to individuals whose structural determinants (BCSO:0810) limit it [S5, high]. Evaluation failure: measuring knowledge or participation instead of function or reserve (A08) [authoring judgment].

## 10. Observables and measurement
Capability measures (self-efficacy scales, health literacy), reserve proxies (maximal oxygen uptake in mL/kg/min, grip strength, gait speed), functioning and participation measures, and distributional measures across subpopulations [S3, high] [S6, moderate]. Wellbeing and quality-of-life instruments carry the "health beyond output" content [S6, moderate].

## 11. Temporal behaviour
Capability and reserve change over weeks to months with training; environmental and policy changes act over years, with effects that persist after the intervention ends when the environment itself has changed [S1, high] [S3, high].

## 12. Clinical reasoning use
Question: is this action aimed at a named condition or at the system's capacity to handle whatever comes? The distinction decides which outcome measures are legitimate (incidence for prevention, capability and reserve for promotion) and prevents a programme being judged a failure because it did not change the incidence of one disease. [authoring judgment]

## 13. Intervention and pharmacological evidence
WHO recommends at least 150 to 300 minutes of moderate-intensity aerobic activity per week for adults, with evidence of benefit across many outcomes [Evidence: guideline] [S2, high]. Exercise training raises maximal oxygen uptake, the physiological basis of the reserve claim [Evidence: mechanistic] [S3, high]. The Ottawa Charter sets out the action areas as expert consensus, not trial evidence [Evidence: expert consensus] [S1, high]. No pharmacological agent realizes this class; drugs act on specified conditions [authoring judgment].

## 14. Non-biological realization
Capability and reserve building in a deployed system that is not aimed at any identified failure mode: headroom provisioning, chaos engineering to build operational competence, documentation and on-call training. The system becomes better able to absorb unspecified future stress. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Let C be capability (control) and R reserve. Health promotion is an action a with E[ΔC] > 0 or E[ΔR] > 0 and no declared condition-specific hazard reduction. Its value appears as a change in the system's response to a future stressor distribution: E_s[Loss(s | C + ΔC, R + ΔR)] < E_s[Loss(s | C, R)], taken over all stressors s rather than one named hazard. Equity adds a distributional constraint on ΔC and ΔR across subpopulations. [authoring judgment]

## 16. Parameters and ranges
- WHO recommended moderate-intensity aerobic activity for adults | t_PA_week | 150 to 300 | minutes per week | [S2, high]
- expected gain in maximal oxygen uptake with aerobic training in previously sedentary adults | ΔVO2max | about 10 to 25 | percent | [S3, moderate]

## 17. Computational realization
A `HealthPromotion` plan `{target_capability, action_area, delivery_unit, equity_objective, outcome_measures, horizon}`. RT08 (planner) schedules it without a condition target; RT05 (semantic validator) refuses an instance that names a condition as its primary target (that is prevention) and refuses evaluation by condition incidence alone; RT12 (provenance and replay) keeps distributional outcomes by subpopulation so equity objectives can be assessed. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Health promotion; its effects appear in P005 ReserveAdequate only as a change in the reserve that predicate evaluates.

## 19. Executable check
`validate_health_promotion(x)` refuses an instance whose primary target is a named condition, refuses one with no capability or reserve outcome measure, and refuses an equity claim with no measure stratified by subpopulation.

## 20. Falsifier
If interventions of this kind produced no measurable gain in control or reserve, and their benefits were entirely attributable to reductions in specific named risk factors, the class would collapse into primary and primordial prevention.

## 21. Competency questions
- Does this intervention target capability and reserve rather than a named condition?
- Which measures will show whether control or reserve increased?
- Did the benefit reach the subpopulations with the worst outcomes?

## 22. Axiom bindings
- A08 Health beyond output: health promotion targets capacity, not a single output measure.
- A38 Goal plurality: promotion pursues several goals at once rather than one condition's incidence.
- A52 Value plurality: whose definition of health and control is used must be declared.
- A53 Scale binding: effects are claimed at individual, setting or population scale.

## 23. Source register
- S1: World Health Organization, 1986, Ottawa Charter for Health Promotion, First International Conference on Health Promotion, Ottawa.
- S2: Bull FC et al., 2020, World Health Organization 2020 guidelines on physical activity and sedentary behaviour, British Journal of Sports Medicine 54(24):1451 to 1462.
- S3: Levine BD, 2008, VO2max: what do we know, and what do we still need to know?, Journal of Physiology 586(1):25 to 34.
- S4: Lorenc T, Petticrew M, Welch V and Tugwell P, 2013, What types of interventions generate inequalities? Evidence from systematic reviews, Journal of Epidemiology and Community Health 67(2):190 to 193.
- S5: Solar O and Irwin A, 2010, A conceptual framework for action on the social determinants of health, WHO Commission on Social Determinants of Health discussion paper 2, World Health Organization, Geneva.
- S6: World Health Organization, 2001, International Classification of Functioning, Disability and Health (ICF), WHO, Geneva.

## 24. Known gaps and limitations
Release finding: "a system's control over its own health" presumes an agentive system, so the class applies awkwardly to a population or to a patient whose structural determinants limit control; the Ottawa Charter means enabling, which includes changing the environment, and the definition reads as if control were internal. The class is an Intervention but not a Preventive intervention, which means a graph reader looking under prevention will not find it, although in practice it is delivered by the same programmes. Promotion and primordial prevention BCSO:0809 overlap heavily in instruments (policy, environment); only the aim distinguishes them, and nothing in the release records an aim. Wished relation: "builds capability of" or "raises" from an intervention to a capacity; targets is the nearest and reads as if reserve were a treatment target.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0: coherent specification only.
