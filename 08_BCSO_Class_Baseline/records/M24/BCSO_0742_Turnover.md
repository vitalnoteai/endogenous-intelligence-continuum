---
id: BCSO:0742
label: Turnover
module: M24
parent: BCSO:0014
constraints: A02, A07, A53
predicates: none
links:
  - BCSOR:007 BCSO:0228 | turnover is characterized by a time constant (half-life of the component population)
  - BCSOR:015 BCSO:0324 | turnover consumes energy currency for synthesis and degradation
  - BCSOR:003 BCSO:0600 | turnover participates in indirect drug responses, where agents act on synthesis or degradation (warfarin and clotting factors)
  - BCSOR:025 BCSO:0307 | equal synthesis and degradation rates contribute to a steady state of amount with renewed composition
  - BCSOR:121 BCSO:0526 | modulated by: modulators that inhibit synthesis or degradation change the level and its time course
---
# BCSO:0742 Turnover

## 1. Identity
ID BCSO:0742, label Turnover, module M24 Biological Organization & Function, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 2).
Definition: "Continuous concurrent synthesis and degradation of a component population such that composition is renewed while amount may remain constant."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process on a population of components. Parent Process BCSO:0014 fits. [authoring judgment]

## 3. Scope and distinctions
Instances: red cell production and removal (lifespan about 120 days), plasma protein and clotting factor turnover, bone remodelling, receptor recycling and replacement, gut epithelial renewal.
- Growth BCSO:0732: net increase; turnover may hold amount constant.
- Component quality control BCSO:0726: selective removal of defective components; turnover renews regardless of defect.
- Replenishment BCSO:0056: restoring a depleted resource; turnover runs continuously at steady state.
- Clearance BCSO:0577: removal of an administered agent; turnover removes endogenous components and replaces them.

## 4. Necessary conditions
- A population of components.
- Concurrent synthesis and degradation.
- Renewal of composition over time. Remove synthesis and it is depletion; remove degradation and it is accumulation.

## 5. Required attributes
- `component_population`, `synthesis_rate`, `degradation_rate_constant`, `half_life` or `lifespan`.
- `pool_size`, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process.
- has state variable (BCSOR:007) BCSO:0228 Time constant: half-life sets how fast the pool responds.
- consumes (BCSOR:015) BCSO:0324 Energy currency.
- participates in (BCSOR:003) BCSO:0600 Indirect response mechanism: drugs acting on synthesis or degradation produce delayed effects set by turnover.
- contributes to (BCSOR:025) BCSO:0307 Steady state.
- modulated by (BCSOR:121) BCSO:0526 Modulator.

## 7. Domain profile bindings
Not a clinical coding target; red cell survival, bone turnover markers and protein half-lives are measured with LOINC-coded analytes, and molecular profiles bind Gene Ontology protein turnover terms, identifiers to confirm [S5, moderate].

## 8. Physiological exemplar
Red cells live about 120 days, so about 0.8 percent of red cell mass is replaced daily; after haemorrhage, the replacement rate rises under erythropoietin but restoring the deficit still takes weeks [S1, high]. Warfarin blocks synthesis of functional clotting factors II, VII, IX and X; the anticoagulant effect appears as existing factors are degraded, at a rate set by their half-lives (factor VII about 4 to 6 hours, prothrombin about 60 to 72 hours), which is why full effect takes days [S2, high].

## 9. Failure and pathophysiology
Imbalance between synthesis and degradation: haemolysis (degradation up), marrow failure (synthesis down), osteoporosis (bone resorption exceeding formation) [S1, high] [S4, high]. The reasoning error is reading a constant level as a static pool: a steady haemoglobin can hide a large increase in both destruction and production (compensated haemolysis), which fails abruptly if production stops [authoring judgment] (A07).

## 10. Observables and measurement
Reticulocyte count as a production index, haptoglobin and LDH for destruction, INR as a readout of clotting factor depletion, bone turnover markers (CTX, P1NP), tracer half-life studies [S1, high] [S2, high] [S4, moderate].

## 11. Temporal behaviour
Set by the component half-life: hours for factor VII, days for albumin (about 3 weeks) and prothrombin, months for red cells, years for bone [S1, high] [S2, high].

## 12. Clinical reasoning use
Question: is this level held by a static pool or by matched synthesis and degradation, and what happens if one side changes? It predicts the delay of indirect-acting drugs (warfarin, statins, antithyroid drugs) and the speed of collapse when production fails [S2, high] [S3, high].

## 13. Intervention and pharmacological evidence
Warfarin onset is delayed by clotting-factor turnover, so heparin bridging is used when immediate anticoagulation is needed [Evidence: guideline] [S2, high]. Indirect response models describe drugs acting on synthesis or degradation and fit their delayed effects [Evidence: mechanistic] [S3, high]. Bisphosphonates reduce bone resorption and lower fracture risk in osteoporosis [Evidence: RCT] [S4, high].

## 14. Non-biological realization
Rolling replacement of instances in a fleet, cache refresh, and continual retraining of model parts: the population is renewed while capacity stays constant [authoring judgment]. Mapping kind: functional; TM0. The analogy holds for the first-order kinetics (replace a fixed fraction per interval) and for the hidden-flux point: a stable fleet size can hide high churn. It breaks because rolling replacement is scheduled and replaces components exactly, while biological turnover is stochastic and the new components may differ (ageing of the stem cell pool).

## 15. Mathematical representation
dA/dt = k_syn − k_deg·A, steady state A_ss = k_syn/k_deg, half-life t_1/2 = ln(2)/k_deg; after a step change in k_syn, A approaches its new steady state with time constant 1/k_deg. Indirect response: dR/dt = k_in·(1 − I(C)) − k_out·R for inhibition of synthesis.

## 16. Parameters and ranges
- red cell lifespan | T_RBC | about 120 | days | [S1, high]
- clotting factor VII half-life | t_half_FVII | about 4 to 6 | hours | [S2, high]
- prothrombin half-life | t_half_FII | about 60 to 72 | hours | [S2, high]
- turnover steady state form | A_ss | k_syn/k_deg | amount | [S3, high]

## 17. Computational realization
A `Turnover` model per component population `{k_syn, k_deg, pool, half_life}`. RT05 (semantic validator) refuses inferring a static pool from a constant level when production or destruction indices are raised, and refuses expecting an indirect-acting drug's full effect before about four to five component half-lives; RT11 (monitor) schedules response checks by component half-life. [authoring judgment]

## 18. Predicate roles
No predicate names Turnover in its source basis. A constant level held by raised synthesis matching raised destruction is a compensated state under P002 Compensated [S6, high]. [authoring judgment]

## 19. Executable check
`validate_turnover(t)` refuses an instance missing synthesis or degradation, refuses a half-life without units, and refuses judging an indirect-acting drug ineffective before its declared response time from component half-life.

## 20. Falsifier
If a component population showed no incorporation of newly synthesized label over a period much longer than its declared half-life, it was not turning over at that rate.

## 21. Competency questions
- Is this level held by a static pool or by balanced synthesis and degradation?
- How long until a drug acting on synthesis reaches full effect?
- What happens to the level if production stops?

## 22. Axiom bindings
- A02 State-time binding: turnover is defined by rates over time.
- A07 Compensation distinction: a constant level can mask increased destruction offset by increased production.
- A53 Scale binding: molecular, cellular and tissue turnover are distinct claims.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; red blood cells and plasma proteins chapters; edition and page to confirm.
- S2: US prescribing information for warfarin sodium (Coumadin), DailyMed, https://dailymed.nlm.nih.gov; clinical pharmacology section on clotting factor half-lives; section text to confirm.
- S3: Dayneka NL, Garg V and Jusko WJ, 1993, Comparison of four basic models of indirect pharmacodynamic responses, Journal of Pharmacokinetics and Biopharmaceutics 21(4):457 to 478.
- S4: Black DM et al., 1996, Randomised trial of effect of alendronate on risk of fracture in women with existing vertebral fractures, Lancet 348(9041):1535 to 1541.
- S5: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.
- S6: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P002.

## 24. Known gaps and limitations
P002's DeficitPersists conjunct expects a declared dysfunction or resource deficit; compensated haemolysis fits (destruction is the dysfunction), but plain steady-state turnover does not and must not be read as compensated. No relation expresses "synthesis and degradation balance" directly; BCSOR:025 to Steady state BCSO:0307 is the nearest. The albumin half-life in field 11 rests on S1 as textbook knowledge.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
