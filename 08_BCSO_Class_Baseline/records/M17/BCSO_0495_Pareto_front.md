---
id: BCSO:0495
label: Pareto front
module: M17
parent: Information content entity
constraints: A38, A51, A52
predicates: none
links:
  - BCSOR:101 BCSO:0494 | derived from: the front is computed by a multi-objective optimization process
  - BCSOR:118 BCSO:0133 | has member: the non-dominated alternatives, such as treatment plans or doses
  - BCSOR:103 BCSO:0266 | is about: the declared set of objectives on which dominance is judged
  - BCSOR:032 BCSO:0104 | has uncertainty: estimated objective values are uncertain, so membership of the front is uncertain
---
# BCSO:0495 Pareto front

## 1. Identity
ID BCSO:0495, label Pareto front, module M17 Decision, Objective & Value Semantics, release parent Information content entity, tier 2.
Release definition (RC-3.0 draft): "The set of alternatives for which no objective can be improved without worsening another."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity: a set defined relative to a declared set of alternatives and objectives. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the alternatives considered, the objectives with directions, and the non-dominated subset. In radiotherapy planning, the plans trading tumour coverage against dose to organs at risk form one.
- Intervention option set BCSO:0493: all candidates. Test: the front is the non-dominated subset.
- Utility BCSO:0267 and Aggregation rule BCSO:0277: a scalarization that picks one point. Test: the front is computed before any weights are set.
- Allocation trade-off BCSO:0322: a physical constraint creating the trade-off. Test: the front describes the best available trade-offs among options.
- Decision rule BCSO:0273: picks a member of the front.

## 4. Necessary conditions
- A declared set of alternatives.
- Two or more objectives with directions.
- Membership only for alternatives that no other alternative dominates (at least as good on all objectives and better on one).

## 5. Required attributes
- `alternatives_ref`, `objectives[]` with direction and unit, `members[]` with objective vectors, `method` (exact, approximated), `uncertainty`, `version`.

## 6. Connections
- is_a Information content entity (release parent).
- derived from (BCSOR:101) BCSO:0494 Optimization process.
- has member (BCSOR:118) BCSO:0133 Intervention.
- is about (BCSOR:103) BCSO:0266 Objective.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.

## 7. Domain profile bindings
Not warranted: the Pareto front is a mathematical construct with no clinical terminology code in any named profile.

## 8. Physiological exemplar
Not a physiological entity. Clinical case: multicriteria radiotherapy planning approximates the Pareto surface of plans, so the planner can navigate trade-offs between target coverage and organ-at-risk dose [S3, moderate]. In optimization theory a point is Pareto optimal if no feasible point improves one objective without worsening another; for convex problems, scalarization with positive weights recovers the front [S1, high].

## 9. Failure and pathophysiology
Reasoning failures: presenting a single "optimal" option that silently embeds weights (A52); omitting an objective, which makes dominated options look efficient; treating noisy estimates as exact, so options near the front are wrongly excluded [authoring judgment].

## 10. Observables and measurement
Computed from objective estimates for each alternative; approximated by evolutionary algorithms (for example NSGA-II) when exact computation is infeasible [S2, high].

## 11. Temporal behaviour
Changes when alternatives, objective estimates or objectives change; recomputed with new evidence [authoring judgment].

## 12. Clinical reasoning use
Question: which options are not beaten on every count, and what does choosing among them trade? It separates technical dominance (which can be settled) from value trade-offs (which need preference). Ignoring it hides value choices inside a single score. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a Pareto front is a representation of trade-offs among options; no intervention acts on it, and its use in planning is not a clinical treatment effect.

## 14. Non-biological realization
Multi-objective model selection, for example accuracy against inference cost or safety-violation rate across candidate models [S2, moderate]. Mapping kind: structural; TM1, as the same mathematical object [authoring judgment].

## 15. Mathematical representation
For alternatives X and objectives f = (f_1 … f_k) to minimize, x dominates y if f_i(x) ≤ f_i(y) for all i and f_j(x) < f_j(y) for some j. Pareto set P = {x ∈ X : no y ∈ X dominates x}; the front is f(P). For convex problems, every Pareto-optimal point minimizes Σ w_i f_i for some w ≥ 0, w ≠ 0 [S1, high].

## 16. Parameters and ranges
- number of objectives | k_obj | 2 or more | count | [S1, high]

## 17. Computational realization
A `ParetoFront` artifact with objectives, members and objective vectors. RT08 (planner) presents the front instead of a single option when no declared aggregation rule exists; RT05 (semantic validator) refuses a front computed on fewer than two objectives or with members that are dominated; RT12 (provenance and replay) records objective estimates and versions. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Pareto front in its source basis; it serves option presentation, not runtime state predicates.

## 19. Executable check
`check_front(p)` refuses a front with fewer than two objectives, refuses any member dominated by another listed alternative, and refuses objectives without directions.

## 20. Falsifier
If an alternative listed on the front were dominated by another alternative in the declared set, under the declared objectives, the front was computed wrongly.

## 21. Competency questions
- Which options are non-dominated under the declared objectives?
- What does moving along the front trade?
- Would adding or removing an objective change the front?

## 22. Axiom bindings
- A38 Goal plurality: the front exists only with several conflicting objectives.
- A51 Decision objective explicitness: objectives and directions are declared.
- A52 Value plurality: choosing a point on the front is a value judgment that must be made explicitly.

## 23. Source register
- S1: Boyd S and Vandenberghe L, 2004, Convex Optimization, Cambridge University Press; section 4.7 on vector optimization.
- S2: Deb K, Pratap A, Agarwal S and Meyarivan T, 2002, A fast and elitist multiobjective genetic algorithm: NSGA-II, IEEE Transactions on Evolutionary Computation 6(2):182 to 197.
- S3: Craft DL, Halabi TF, Shih HA and Bortfeld TR, 2006, Approximating convex Pareto surfaces in multiobjective radiotherapy planning, Medical Physics 33(9):3399 to 3407; details to confirm.

## 24. Known gaps and limitations
Release finding: the definition omits the reference set ("of a declared set of alternatives"), but the front is always relative to one; the record makes it an attribute. Strictly, the Pareto set is the alternatives and the front is their image in objective space. The definition conflates the two, which is harmless for most uses. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
