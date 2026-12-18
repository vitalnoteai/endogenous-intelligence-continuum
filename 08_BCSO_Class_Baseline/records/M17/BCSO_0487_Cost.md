---
id: BCSO:0487
label: Cost
module: M17
parent: Quality
constraints: A34, A43, A51
predicates: none
links:
  - BCSOR:117 BCSO:0133 | quality of: cost inheres in an intervention or activity, valued over a declared perspective and horizon
  - BCSOR:079 BCSO:0242 | has unit: a currency unit and price year (for example 2024 GBP), or a non-monetary unit such as compute-hours
  - BCSOR:095 BCSO:0277 | aggregated by: total cost sums resource quantities times unit prices by a declared rule
  - BCSOR:025 BCSO:0498 | out-of-pocket and time costs borne by the principal contribute to treatment burden
---
# BCSO:0487 Cost

## 1. Identity
ID BCSO:0487, label Cost, module M17 Decision, Objective & Value Semantics, release parent Quality (upper level), tier 2.
Release definition (RC-3.0 draft): "Value of resources consumed by an activity or intervention, expressed in a common unit, including the opportunity cost of foregone alternatives."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality of an activity: the value of what it uses up, relative to a declared perspective, price basis and horizon. Parent Quality fits if the perspective is part of the bearer's context. A cost is perspective-relative, which a plain quality is not (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the activity, the resources counted, unit prices, the perspective (health system, societal), the price year and the horizon. The cost of a day of ICU noradrenaline infusion, including drug, pumps and nursing time, is one.
- Consumption BCSO:0055: the physical use of a resource. Test: consumption is in resource units (litres, hours), cost is their value in a common unit.
- Maintenance cost BCSO:0325: physiological resource needed to stay viable. Test: that is a demand in resource units, not a valuation.
- Treatment burden BCSO:0498: workload and disruption felt by the principal. Test: out-of-pocket cost is part of burden; the health-system cost is not.
- Harm BCSO:0270 and Loss BCSO:0268: undesirable consequences. Test: cost values the inputs used; harm is a consequence.

## 4. Necessary conditions
- A bearer activity or intervention.
- Identified resources consumed.
- Valuation in a common unit with a declared price basis.
- A declared perspective, which fixes whose resources count.

## 5. Required attributes
- `activity_ref`, `resource_items[]` (quantity, unit, unit price), `currency` and `price_year`, `perspective`, `horizon`, `discount_rate` if multi-year, `uncertainty`.

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0133 Intervention.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule.
- contributes to (BCSOR:025) BCSO:0498 Treatment burden.
- Incoming: Economic evaluation BCSO:0488 is derived from it.

## 7. Domain profile bindings
Not warranted: no clean external code exists for cost as a class; national reference-cost schedules and currency codes (ISO 4217) belong in a health-economics profile.

## 8. Physiological exemplar
Not a physiological quantity. Clinical case: in economic evaluation, cost is the value of resources used, measured from a stated perspective, and the relevant concept is opportunity cost, meaning the benefit forgone from the best alternative use of those resources [S1, high]. US reference-case analyses report both a health care sector and a societal perspective [S2, high].

## 9. Failure and pathophysiology
Reasoning failures: comparing costs in different price years or currencies without adjustment (A43); counting only acquisition price and omitting staff, monitoring and downstream costs; mixing perspectives in one total; treating charges or list prices as costs [S1, high].

## 10. Observables and measurement
Micro-costing (resource quantities times unit costs) or gross costing (per-diem, diagnosis-related group tariffs) [S1, high]. Costs are adjusted to a common price year with a price index and discounted when they fall in different years [S2, high].

## 11. Temporal behaviour
Costs accrue over the horizon. Future costs are discounted (3.5 percent per year in NICE reference case; 3 percent in the US Second Panel) [S2, high] [S3, high].

## 12. Clinical reasoning use
Question: what does this option use up, and what else could those resources have done? It enters economic evaluation and capacity planning. Ignoring opportunity cost treats resources as free and displaces care from others. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: cost is a valuation of resource use; no intervention acts on it as a mechanism, and evidence on costs belongs to the economic evaluation that uses them.

## 14. Non-biological realization
Compute, energy, token and latency cost of serving a model or running a pipeline, valued in a common unit for comparing architectures [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
C = Σ_t Σ_k q_{k,t} · p_k / (1 + r)^t over resource items k and periods t, with quantities q, unit prices p in a declared price year, and discount rate r. Opportunity cost of choosing a: OC(a) = max_{b ≠ a} V(b | same resources), the value of the best foregone use [S1, high].

## 16. Parameters and ranges
- discount rate for costs, NICE reference case | r_cost_NICE | 3.5 | percent per year | [S3, high]
- discount rate for costs, US Second Panel reference case | r_cost_US | 3 | percent per year | [S2, high]

## 17. Computational realization
A `Cost` value object `{activity_ref, items[], currency, price_year, perspective, horizon, discount_rate, uncertainty}`. RT04 (type and unit checker) refuses arithmetic across currencies, price years or perspectives without declared conversion; RT05 (semantic validator) refuses a cost with no perspective. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Cost in its source basis. Cost reaches P007 ActionAdmissible only through the Resources conjunct, as a profile-defined budget constraint.

## 19. Executable check
`validate_cost(c)` refuses a cost with no currency and price year, refuses sums across perspectives, and refuses discounting with no declared rate.

## 20. Falsifier
If two analyses using the same resource quantities, prices, perspective, price year and discount rate produced different costs, the representation would be underspecified.

## 21. Competency questions
- From whose perspective, in which currency and price year, is this cost stated?
- Which resources were counted, and which omitted?
- What alternative use of these resources is foregone?

## 22. Axiom bindings
- A34 Semantic determinacy: cost needs units, price year and perspective to be computable.
- A43 Unit compatibility: costs in different currencies or years cannot be compared without conversion.
- A51 Decision objective explicitness: costs entering a recommendation must be stated with their perspective.

## 23. Source register
- S1: Drummond MF, Sculpher MJ, Claxton K, Stoddart GL and Torrance GW, 2015, Methods for the Economic Evaluation of Health Care Programmes, 4th edition, Oxford University Press; chapters on costing; page to confirm.
- S2: Sanders GD, Neumann PJ, Basu A et al., 2016, Recommendations for conduct, methodological practices, and reporting of cost-effectiveness analyses: Second Panel on Cost-Effectiveness in Health and Medicine, JAMA 316(10):1093 to 1103.
- S3: National Institute for Health and Care Excellence, 2022, NICE health technology evaluations: the manual, process and methods guide PMG36.

## 24. Known gaps and limitations
Release finding: parent Quality hides perspective dependence; the same activity has different costs from health-system and societal perspectives. A cost may be better modelled as an information content entity (an estimate) with the activity as subject. The definition puts opportunity cost inside cost itself; in practice the opportunity cost is approximated by market prices. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
