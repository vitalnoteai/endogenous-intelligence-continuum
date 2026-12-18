---
id: BCSO:0322
label: Allocation trade-off
module: M04
parent: BCSO:0046
constraints: A30, A38, A53
predicates: none
links:
  - BCSOR:018 BCSO:0048 | constrained by: the trade-off exists because total acquisition and processing capacity is finite
  - BCSOR:018 BCSO:0861 | constrained by: energy and matter budgets are conserved, so a unit spent on one function is not available to another
  - BCSOR:113 BCSO:0052 | defined against: the trade-off is stated relative to the competing demands of named functions
  - BCSOR:097 BCSO:0013 | the trade-off couples functions (growth, maintenance, reproduction, defence) that draw on one budget
  - BCSOR:025 BCSO:0724 | under the disposable-soma model, allocation away from somatic maintenance contributes to ageing
---
# BCSO:0322 Allocation trade-off

## 1. Identity
ID BCSO:0322, label Allocation trade-off, module M04 Resource, Capacity & Reserve, RC-3.0 parent BCSO:0046 Resource. Tier 2.
Definition (RC-3.0 additions): "A constraint by which a finite resource assigned to one function (growth, maintenance, reproduction, defence) is unavailable to others."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A constraint (a relational fact about a budget shared by functions), not a resource. The parent Resource (BCSO:0046) does not fit: the definition itself says "a constraint", so the natural parent would be a constraint or quality class. See field 24. [authoring judgment]

## 3. Scope and distinctions
Instances: energy spent on mounting an immune response is not available for growth or reproduction [S3, moderate]; investment in reproduction versus somatic repair in life-history theory [S1, high] [S2, high].
- Resource allocation BCSO:0321: a process that distributes resources under declared criteria; the trade-off is the constraint that makes any allocation costly.
- Resource deficit BCSO:0057: a shortfall of supply against demand; a trade-off holds even when supply is adequate for each function singly but not for all at once.
- Pareto front BCSO:0495: the set of non-dominated allocations; it is the trade-off made explicit for a decision.
- Supply-demand matching BCSO:0722: the regulation that moves a resource between beds; the trade-off is why that move has a cost.

## 4. Necessary conditions
- A shared, finite resource or budget over a stated interval.
- At least two functions drawing on it.
- Non-zero marginal cost: an increment to one function reduces what is available to another. If the resource is not limiting, there is no trade-off.

## 5. Required attributes
- `budget_ref`, `functions[]`, `interval`, `scale` (cell, organism, population; A53), `marginal_cost` or sign of covariance, `model_ref`, `evidence_ref`.

## 6. Connections
- is_a BCSO:0046 Resource (RC-3.0 parent; poor fit, field 24).
- constrained by (BCSOR:018) BCSO:0048 Capacity: total intake and processing capacity bounds the budget.
- constrained by (BCSOR:018) BCSO:0861 Conserved quantity: energy spent is not available twice.
- defined against (BCSOR:113) BCSO:0052 Demand: the competing demands of each function.
- coupled to (BCSOR:097) BCSO:0013 Function: the functions sharing the budget.
- contributes to (BCSOR:025) BCSO:0724 Ageing: a model-dependent claim (disposable soma) [S2, high].

## 7. Domain profile bindings
Not warranted: allocation trade-off is a theoretical constraint without a clean code in SNOMED CT, LOINC or other clinical terminologies.

## 8. Physiological exemplar
Immune activation is energetically costly and competes with growth and reproduction; experimental immune challenge reduces other energy-demanding functions in many vertebrates [S3, moderate]. In critical illness after haemorrhage, the hypermetabolic stress response diverts substrate to defence and repair at the expense of muscle mass. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning fails when an enhancement of one function is assumed free: boosting one output (for example, raising a function by adding load) silently draws on maintenance or reserve. Under the disposable-soma model, chronic under-investment in repair accumulates damage [S2, high]. [authoring judgment]

## 10. Observables and measurement
Not directly measurable; inferred from negative covariation between functions under manipulation of supply or of one function's demand, ideally experimentally rather than from cross-sectional correlation [S1, high].

## 11. Temporal behaviour
Acute (minutes to days: fever and sickness behaviour reduce activity) to life-history scale (years: reproduction versus survival) [S1, high] [S3, moderate].

## 12. Clinical reasoning use
Question: what does improving this function cost elsewhere? Ignoring it overstates the benefit of driving one target (for example, maximizing one organ's perfusion) without accounting for what is withdrawn. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no intervention acts on the trade-off itself; interventions change supply or demand, recorded in Resource and Demand classes.

## 14. Non-biological realization
A fixed compute budget split among training, inference, safety checks and memory: compute spent on extra safety evaluation is unavailable for throughput. Mapping kind: functional analogy; TM0. [authoring judgment]

## 15. Mathematical representation
Budget constraint Σ_i x_i ≤ B over interval Δt, x_i ≥ 0, with function outputs f_i(x_i). Trade-off: ∂f_j/∂x_i = 0 but dx_j/dx_i = −1 on the binding constraint, so increasing f_i at fixed B lowers some f_j. The feasible output set {f(x)} has a Pareto boundary.

## 16. Parameters and ranges
- total budget over interval | B | context specific | resource unit per interval | [authoring judgment]
- marginal rate of substitution between functions i and j | MRS_ij | form: −dx_j/dx_i on the binding budget, equal to 1 for a single conserved resource | dimensionless | [authoring judgment]

## 17. Computational realization
A `TradeOff` constraint object attached to a resource budget, listing the functions that share it. RT08 (planner) must evaluate candidate actions against all functions on the budget, not only the targeted one; RT05 (semantic validator) refuses a plan that raises one function's allocation without a declared source for the increment. [authoring judgment]

## 18. Predicate roles
No predicate names this class. It informs P005 ReserveAdequate (reserve drawn into one function is not available to another) and P007 ActionAdmissible (Resources term). [authoring judgment]

## 19. Executable check
`check_tradeoff(budget, allocations)` refuses an allocation set whose sum exceeds the budget, and refuses a plan that increases one function's allocation without naming which other allocation or reserve is reduced.

## 20. Falsifier
If, with supply held fixed and the budget binding, experimentally raising investment in one function produced no reduction in any other function or reserve, the constraint would not hold for that system.

## 21. Competency questions
- Which functions share this resource budget, and is the budget binding?
- What is withdrawn from other functions when this one is enhanced?

## 22. Axiom bindings
- A30 Counterexample obligation: the record states what would show no trade-off.
- A38 Goal plurality: competing functions need declared priorities, not a single objective.
- A53 Scale binding: a trade-off at organism scale need not hold at cell or population scale.

## 23. Source register
- S1: Stearns SC, 1992, The Evolution of Life Histories, Oxford University Press (chapter/page to confirm).
- S2: Kirkwood TBL, 1977, Evolution of ageing, Nature 270(5635):301 to 304.
- S3: Lochmiller RL and Deerenberg C, 2000, Trade-offs in evolutionary immunology: just what is the cost of immunity?, Oikos 88(1):87 to 98.

## 24. Known gaps and limitations
Release finding: the definition calls the class "a constraint" but the parent is BCSO:0046 Resource; a trade-off is not a consumable or enabling quantity. A constraint or quality parent would fit. No relation means "competes with" between functions on one budget; BCSOR:097 coupled to is the nearest. Wished relation: "competes for / contested by".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
