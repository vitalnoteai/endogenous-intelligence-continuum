---
id: BCSO:0019
label: Target range
module: M02
parent: Information content entity
constraints: A04, A43, A45
predicates: none
links:
  - BCSOR:079 BCSO:0242 | has unit: a range is expressed in a unit
  - BCSOR:064 BCSO:0247 | maps to: a target range is not the reference interval but is often compared with it
  - BCSOR:031 BCSO:0109 | has provenance: who set the range and on what basis
---
# BCSO:0019 Target range

## 1. Identity
ID BCSO:0019, label Target range, module M02 Function & State, frozen parent Information content entity.
Frozen definition: "An interval, region, or set of admissible values associated with a regulated or required variable."
Development record. RC-2.2 frozen definition controls.

## 2. Ontological category
An information artifact: a set of admissible values for one variable. Parent fits. [authoring judgment]

## 3. Scope and distinctions
- Target state BCSO:0018: the joint region across variables.
- Reference interval BCSO:0247: a population description of usual values; a target range is a chosen admissible set and can lie outside it.
- Safety margin BCSO:0060: distance from a limit; not the admissible set itself.

## 4. Necessary conditions
- Associated with one regulated or required variable.
- Specifies admissible values (interval, region or set).

## 5. Required attributes
- `variable_ref`, `lower`, `upper` (or set), `unit`, `basis` (source or authority), `context_ref`.

## 6. Connections
- is_a Information content entity (frozen parent, upper level).
- has unit (BCSOR:079) BCSO:0242 Unit of measure: mmHg.
- maps to (BCSOR:064) BCSO:0247 Reference interval: a permissive-hypotension range sits below the population reference interval on purpose.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: the guideline or clinician that set the range.

## 7. Domain profile bindings
Not warranted: ranges are context and protocol specific, with no external code for the range itself.

## 8. Physiological exemplar
Haemoglobin transfusion trigger range in the stable, non-bleeding critically ill patient: transfuse below 70 g/L, target 70 to 90 g/L [S1, high]. In active haemorrhage this range does not apply; transfusion follows ongoing loss.

## 9. Failure and pathophysiology
Applying a range outside its context is the main failure: using a restrictive haemoglobin trigger in a patient who is still bleeding delays needed transfusion. [authoring judgment]

## 10. Observables and measurement
Not warranted: a range is specified, not measured; the variable it constrains is measured.

## 11. Temporal behaviour
Not warranted: a range is fixed per context version; changes are new versions.

## 12. Clinical reasoning use
Every number compared with a range should come with the question "which population and context was this range set for?" (A45). [authoring judgment]

## 13. Intervention and pharmacological evidence
A restrictive transfusion threshold of 70 g/L was non-inferior to a liberal threshold of 100 g/L for mortality in critically ill patients without active bleeding [Evidence: RCT] [S1, high].

## 14. Non-biological realization
A voltage tolerance band of ±5 percent around nominal on a distribution feeder [authoring judgment]. Mapping kind: identity/reuse for the class.

## 15. Mathematical representation
An interval [a, b] or set A in the variable's value domain, in the variable's unit. [authoring judgment]

## 16. Parameters and ranges
- restrictive haemoglobin transfusion threshold, stable ICU patients | Hb_T | 70 | g/L | [S1, high]

## 17. Computational realization
A `Range` `{variable, lower, upper, unit, basis, context}` evaluated by RT04 with unit conversion; RT05 refuses comparison when the range and the measurement units are incompatible (A43) or when the range's context does not match the current context (A45). [authoring judgment]

## 18. Predicate roles
Not warranted: no frozen predicate names Target range; ranges are used inside target and viability checks.

## 19. Executable check
`in_range(value, range)` converts units then compares. It refuses incompatible units, a lower bound above the upper bound, or a range with no basis.

## 20. Falsifier
If outcomes are no different whether the variable is held inside or outside the range in the declared context, the range has no support there.

## 21. Competency questions
- Is this value inside the range set for this context?
- Who set the range, and for which population?

## 22. Axiom bindings
- A04 Targeted regulation: a regulated variable references a range or other target.
- A43 Unit compatibility: comparison requires compatible units.
- A45 Reference contextuality: a range names the population and context it applies to.

## 23. Source register
- S1: Hebert PC et al., 1999, A multicenter, randomized, controlled clinical trial of transfusion requirements in critical care (TRICC), New England Journal of Medicine 340(6).

## 24. Known gaps and limitations
The frozen core does not distinguish hard limits from preferred ranges; a range record has to state which it is in free text.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
