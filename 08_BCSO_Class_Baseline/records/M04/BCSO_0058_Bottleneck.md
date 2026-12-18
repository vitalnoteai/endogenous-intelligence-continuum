---
id: BCSO:0058
label: Bottleneck
module: M04
parent: System role
constraints: A01, A37
predicates: none
links:
  - BCSOR:018 BCSO:0048 | constrained by: the bearer holds the role because its capacity is the lowest on the path
  - BCSOR:025 BCSO:0025 | contributes to: the bottleneck sets the ceiling on end-to-end performance
  - BCSOR:066 BCSO:0011 | has boundary condition: which element is the bottleneck holds only under current conditions
---
# BCSO:0058 Bottleneck

## 1. Identity
ID BCSO:0058, label Bottleneck, module M04 Resource, Capacity & Reserve, RC-3.0 parent System role.
RC-3.0 definition: "A component, resource, interface, or process whose capacity constrains end-to-end system performance under current conditions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role borne by a component, resource, interface or process, held only while its capacity is the binding one. Parent System role fits. [authoring judgment]

## 3. Scope and distinctions
- Capacity BCSO:0048: the quality; bottleneck is the role of whichever element's capacity binds. Test: does raising this element's capacity raise end-to-end performance?
- Saturation BCSO:0072: a state of running at capacity; a bottleneck is usually saturated, but saturated elements that are not binding are not bottlenecks.
- Dependency BCSO:0008: a requirement relation; the bottleneck is the dependency that binds.
- Failure mode BCSO:0079: a way of failing; a bottleneck can be functioning normally.

## 4. Necessary conditions
- A declared end-to-end function with a path of elements.
- An element whose capacity binds: raising it would raise end-to-end performance, and raising others would not.
- Current conditions; the role moves when conditions change.

## 5. Required attributes
- `bearer_ref`, `path_ref` (the end-to-end function and its elements), `capacity_ref`, `conditions` (A01), `scale` (A37), `time`, `evidence` (test of binding).

## 6. Connections
- is_a System role (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0048 Capacity: the bottleneck's own capacity is what limits the path.
- contributes to (BCSOR:025) BCSO:0025 Functional performance: oxygen delivery cannot exceed what the binding step allows.
- has boundary condition (BCSOR:066) BCSO:0011 System context: at rest in health no step binds; in haemorrhage, cardiac output becomes binding; after crystalloid dilution, haemoglobin can.

## 7. Domain profile bindings
Not warranted: Bottleneck is a role in a declared path and has no external terminology code in any established clinical profile.

## 8. Physiological exemplar
Oxygen delivery is the product of cardiac output and arterial oxygen content, so in a serial transport chain whichever falls furthest becomes binding [S1, high]. In healthy people at maximal exercise, oxygen delivery by cardiac output is the main limit on maximal oxygen uptake [S2, moderate]. In massive haemorrhage replaced with red cells and crystalloid, fibrinogen reaches a critical level before platelets do, making it the first haemostatic bottleneck [S3, moderate].

## 9. Failure and pathophysiology
Treating a non-binding step yields no gain: raising haemoglobin when cardiac output binds, or giving vasopressors when volume binds. When one bottleneck is relieved, another takes its place. [authoring judgment] [S4, moderate]

## 10. Observables and measurement
Identified by intervention response (does relieving this element raise output?) or by comparing utilization along the path; the most utilized element at saturation is the candidate [S4, moderate].

## 11. Temporal behaviour
The role moves as conditions change: early in haemorrhage volume binds, after dilution haemoglobin or fibrinogen may bind. [authoring judgment]

## 12. Clinical reasoning use
"What single thing, if fixed, would most improve oxygen delivery now?" Ignoring this spreads effort across non-binding steps and delays the one fix that matters. [authoring judgment]

## 13. Intervention and pharmacological evidence
Major-haemorrhage guidance recommends fibrinogen replacement when fibrinogen is about 1.5 g/L or below, which targets the bottleneck that develops with dilution and consumption [Evidence: guideline] [S5, moderate].

## 14. Non-biological realization
The constraint in a production line under the theory of constraints, where throughput is set by the slowest station [S4, moderate]. Mapping kind: structural; TM0.

## 15. Mathematical representation
For a serial path with stage capacities C_i, end-to-end capacity C_path = min_i C_i and the bottleneck is argmin_i C_i; for a product form such as DO2 = Q × CaO2, the binding factor is the one with the largest elasticity of DO2 to feasible change.

## 16. Parameters and ranges
- fibrinogen critical level in dilutional coagulopathy | Fib_crit | about 1.0 | g/L | [S3, moderate]
- blood loss at which fibrinogen reached critical level, red-cell replacement | L_fib | about 142 (95% CI 117 to 169) | percent of blood volume | [S3, moderate]

## 17. Computational realization
A role assignment `{bearer_ref, path_ref, conditions, time, evidence}` computed by RT05 (semantic validator) from capacities along a declared path; RT08 (planner) uses it to rank interventions; the assignment is versioned in RT06 (event-sourced state store) so that a moved bottleneck is a new assertion. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Bottleneck; P018 MechanismMatched would use it informally as the target of a mechanism-matched intervention, but its source basis does not list this class.

## 19. Executable check
`bottleneck(path, conditions)` refuses an assignment with no declared path, no conditions, or an element whose capacity is not the minimum along the path; it refuses carrying the assignment forward after conditions change without re-evaluation.

## 20. Falsifier
If relieving the declared bottleneck does not raise end-to-end performance while relieving another element does, the assignment is wrong.

## 21. Competency questions
- Which step currently limits oxygen delivery?
- Has the bottleneck moved since the last intervention?

## 22. Axiom bindings
- A01 Contextualized identity: the role holds only under declared current conditions.
- A37 Multi-scale consistency: a bottleneck at one scale (a vessel) is not projected to another (the organism) without a model.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, oxygen transport chapter (chapter/page not verified); verified 2026-12-18.
- S2: Bassett DR Jr and Howley ET, 2000, Limiting factors for maximum oxygen uptake and determinants of endurance performance, Medicine and Science in Sports and Exercise 32(1):70-84, doi:10.1097/00005768-200001000-00012; verified 2026-12-18.
- S3: Hiippala ST, Myllyla GJ and Vahtera EM, 1995, Hemostatic factors and replacement of major blood loss with plasma-poor red cell concentrates, Anesthesia and Analgesia 81(2):360-365, doi:10.1097/00000539-199508000-00026; fibrinogen fell to 1.0 g/L at about 142 percent blood loss (95% CI 117 to 169) and platelets to 50 × 10^9/L at about 230 percent; verified 2026-12-18.
- S4: Goldratt EM and Cox J, The Goal: A Process of Ongoing Improvement, North River Press, first published 1984 (subtitle and edition vary across printings; edition used and page not verified); verified 2026-12-18.
- S5: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.

## 24. Known gaps and limitations
RC-3.0 C084 corrected the typographic break in the definition ("end-to- end" to "end-to-end") and changed no other wording, so field 1 no longer quotes a broken hyphenation. For product-form physiology (DO2 = Q × CaO2) there is no strict single bottleneck, and the elasticity criterion is authoring judgment. No release relation expresses "is the bottleneck of" a path; constrained by plus contributes to are used.
Source check 2026-12-18: S3 (Hiippala 1995) gives 142 percent (95% CI 117 to 169) blood loss for fibrinogen at 1.0 g/L; L_fib corrected from 140-150 to about 142.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
