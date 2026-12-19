---
id: BCSO:0494
label: Optimization process
module: M17
parent: BCSO:0014
constraints: A32, A38, A39, A52
predicates: none
links:
  - BCSOR:088 BCSO:0266 | has objective: the quantity maximized or minimized, such as expected utility or a loss
  - BCSOR:018 BCSO:0181 | constrained by: safety invariants bound the feasible set and take precedence over the objective
  - BCSOR:093 BCSO:0409 | uses decision rule: dose titration is an optimization that searches dose space by a titration rule
  - BCSOR:108 BCSO:0231 | has horizon: the interval over which the objective is evaluated
  - BCSOR:098 BCSO:0288 | has hazard: optimizing a proxy objective can drive the true goal or unmodelled constraints into harm
---
# BCSO:0494 Optimization process

## 1. Identity
ID BCSO:0494, label Optimization process, module M17 Decision, Objective & Value Semantics, release parent BCSO:0014 Process, tier 2.
Release definition (RC-3.0 draft): "A process that searches a space of alternatives for one that maximises or minimises an objective subject to constraints."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process: iterative or analytic search over a declared space. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the search space, the objective, the constraints, the method and the stopping criterion. Titrating noradrenaline to a MAP target within dose and adverse-effect limits, training a model by gradient descent and searching a planning tree are instances.
- Decision rule BCSO:0273: a rule for choosing. Test: optimization is the search; a rule may be its outcome or a step in it.
- Planning BCSO:0701: generating action sequences by simulation. Test: planning often uses optimization but also includes model use and sequencing.
- Adaptive control BCSO:0038: online adjustment of controller parameters. Test: a controller can be an optimizer, but control also covers non-optimizing feedback.
- Pareto front BCSO:0495: the result of multi-objective optimization.

## 4. Necessary conditions
- A declared space of alternatives.
- An objective to maximize or minimize.
- Constraints, possibly empty, stated explicitly.
- A search or solution method.

## 5. Required attributes
- `space` (variables, domains), `objective_ref` with direction, `constraints[]` (hard, soft), `method`, `stopping_criterion`, `result` with optimality status (global, local, approximate), `horizon`, `version`.

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- has objective (BCSOR:088) BCSO:0266 Objective.
- constrained by (BCSOR:018) BCSO:0181 Safety invariant.
- uses decision rule (BCSOR:093) BCSO:0409 Titration rule.
- has horizon (BCSOR:108) BCSO:0231 Decision horizon.
- has hazard (BCSOR:098) BCSO:0288 Hazard.
- Incoming: Pareto front BCSO:0495 is derived from it.

## 7. Domain profile bindings
Not warranted: optimization is a mathematical process with no clinical terminology code; solver standards are a computational concern outside named profiles.

## 8. Physiological exemplar
Vasopressor titration in septic shock is a constrained one-dimensional search: adjust noradrenaline dose to bring MAP to the 65 mmHg target while limiting dose and adverse effects [S3, high]. Formally, an optimization problem minimizes f_0(x) subject to f_i(x) ≤ 0 and h_j(x) = 0. Convex problems have any local optimum global, which non-convex problems lack [S1, high].

## 9. Failure and pathophysiology
Failures: converging to a local optimum; optimizing a proxy (MAP) while the true goal (perfusion) worsens; constraints left implicit, so the optimizer violates them; overfitting a model objective to noise [S1, moderate] [authoring judgment]. No single search method is best over all problems [S2, high].

## 10. Observables and measurement
Objective value and constraint violations by iteration; convergence diagnostics; distance from target over time in titration [S1, high].

## 11. Temporal behaviour
Runs over iterations (milliseconds in solvers, minutes to hours in titration); online optimization tracks a moving optimum as the system changes [authoring judgment].

## 12. Clinical reasoning use
Question: what are we optimizing, under what constraints, and is the objective the true goal or a proxy? It makes titration and protocol targets explicit. Ignoring it optimizes numbers that do not reflect patient benefit. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Surviving Sepsis Campaign recommends an initial MAP target of 65 mmHg over higher targets for adults with septic shock on vasopressors [Evidence: guideline] [S3, high].

## 14. Non-biological realization
Model training by gradient descent, hyperparameter search and planning by tree search are optimization processes [S1, high]. Mapping kind: functional; TM1, since these are direct instances of the formal object [authoring judgment].

## 15. Mathematical representation
Find x* = argmin_{x ∈ X} f_0(x) subject to f_i(x) ≤ 0 (i = 1..m) and h_j(x) = 0 (j = 1..p). Lagrangian L(x, λ, ν) = f_0 + Σ λ_i f_i + Σ ν_j h_j. Under convexity and constraint qualification, the KKT conditions are necessary and sufficient [S1, high]. Titration as a sequential case: x_{k+1} = x_k + step(y_k − y*), with dose bounds as constraints [authoring judgment].

## 16. Parameters and ranges
- MAP target in septic shock, initial | MAP_target | 65 | mmHg | [S3, high]
- optimality tolerance | eps_opt | declared per method | objective units | [authoring judgment]

## 17. Computational realization
An `Optimization` process record `{space, objective, constraints, method, stopping, result, optimality_status}`. RT08 (planner) runs it; RT09 (assurance kernel) enforces hard constraints and safety invariants as filters, never as penalty terms that can be traded against the objective (A32); RT05 (semantic validator) refuses an optimization with an undeclared objective direction or implicit constraints. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Optimization process in its source basis; each proposed optimum is checked by P007 ActionAdmissible like any other action.

## 19. Executable check
`check_optimization(o)` refuses a run with no declared objective or direction, refuses safety invariants encoded only as soft penalties, and refuses a reported optimum without its optimality status.

## 20. Falsifier
If an alternative in the declared feasible space had a better objective value than the reported result, and the result was reported as globally optimal, the process or report was wrong.

## 21. Competency questions
- What is being optimized, over what space, under which constraints?
- Is the objective the true goal or a proxy for it?
- Is the result a global, local or approximate optimum?

## 22. Axiom bindings
- A32 Safety priority: safety invariants dominate the objective and are not traded off.
- A38 Goal plurality: multiple objectives need a declared trade-off or a Pareto analysis.
- A39 Model-error allowance: the objective is a model of the goal and can be wrong.
- A52 Value plurality: a single optimization score is not value-neutral.

## 23. Source register
- S1: Boyd S and Vandenberghe L, 2004, Convex Optimization, Cambridge University Press; chapters 1, 4 and 5.
- S2: Wolpert DH and Macready WG, 1997, No free lunch theorems for optimization, IEEE Transactions on Evolutionary Computation 1(1):67 to 82.
- S3: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
Release finding: why_needed calls evolution an optimization, which is contested because evolution has no declared objective. Profiles should not treat it as an instance without a stated fitness function. Wanted relation: "searches over" from the process to its space of alternatives (Intervention option set BCSO:0493 or State space BCSO:0306); none exists. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
