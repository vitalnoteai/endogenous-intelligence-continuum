# BCSO class record template (v0.3.1, locked 2026-12-18; clarified at the RC-3.0 Tier 1 gate)

Every one of the 300 BCSO classes gets one record with the same 25 fields, in the same order, under the same headings. The field set was engineered on BCSO:0001 System. It merges the 17-column pilot ("BCSO class definition table: schema and M01 pilot"), the 12-section clinical draft, and Cody's review on 2026-12-18, which added computational realization, predicate roles, and parameters with ranges, tied each source to the claim it supports, and moved external codes into domain profiles.

The rule for including a field: it does a job no other field does, and something downstream (the checker, the graph, the runtime, or the case test) breaks or goes blind without it.

A record is a non-normative development artifact. The canonical RC-3.0 definition in release/RC-3.0/BCSO_classes_v3.0.csv controls meaning; RC-2.2 (semantic SHA-256 `97a7d2e6…b465f1`) is archived in archive/RC-2.2/. A record may explain, exemplify, compute, test and connect a class. It may not redefine it. Disagreements with the release go in field 24 as findings, and a finding can now be fixed in the next release rather than only recorded.

## Required core and "not warranted"

Seven fields are the **required core** and must be filled for every class: 1 Identity, 3 Scope and distinctions, 6 Connections, 15 Mathematical representation, 17 Computational realization, 20 Falsifier, 25 Status and claim maturity.

The other 18 fields fill **only when warranted**. When one does not apply, it says why:

```
Not warranted: <reason, at least eight words, about the class, not about effort>.
```

This keeps an agent from padding cells to look complete. It also makes an empty field a claim a reviewer can check: "System boundary is a declared analytic criterion, so no drug acts on it" is a statement you can disagree with, and a blank isn't.

## Sources and confidence

Field 23 is a numbered register (`- S1: author, year, title, edition/page or "to confirm"`). Every factual claim in another field cites its source inline with a confidence grade: `[S1, high]`, `[S2, moderate]`, `[S3, low]`. Anything that rests on the author's reasoning rather than a source is marked `[authoring judgment]`. Filled fields 7 to 14 and 16 must carry at least one citation or that marker. Every register entry must be cited somewhere, and every citation must resolve.

Grades: **high** = textbook or guideline fact, stable across editions; **moderate** = supported by primary literature but variable across populations or methods; **low** = plausible, extrapolated or single-source.

## Front matter (machine-readable)

```
---
id: BCSO:0001
label: System
module: M01
parent: Entity
constraints: A01, A02
predicates: none
links:
  - BCSOR:001 BCSO:0002 | a system has subsystems as proper parts
---
```

`id`, `label`, `module` and `parent` must match the release registry. `constraints` are axioms A01 to A60; `predicates` are UBSRL predicates P001 to P018, and any predicate whose `source_basis` names the class must be listed. Links use BCSOR:001 to BCSOR:126 and point at any class in scope. `tools/build_graph.py` writes all of them into `graph/bcso_graph.json`.

## The 25 fields

**A. What it is**
1. **Identity** (core). ID, label, module, parent, and the release definition quoted verbatim.
2. **Ontological category**. Material entity, process, quality or state, information artifact, relation, role, or declaration, and whether the release parent fits.
3. **Scope and distinctions** (core). What counts as an instance; the nearest confusable classes by ID, and the test that separates each.
4. **Necessary conditions**. Each testable: remove it and the class no longer applies.
5. **Required attributes**. Fields an instance must declare, including scale (A53) and time index (A02) where relevant.

**B. How it connects**
6. **Connections** (core). A plain reading of the parent and every link, citing the target ID.
7. **Domain profile bindings**. External codes (SNOMED CT, LOINC, UBERON, ISO) only where a clean match exists in a named domain profile. Domain-neutral classes say not warranted.

**C. How it presents**
8. **Physiological exemplar**. One canonical instance with named structures and values.
9. **Failure and pathophysiology**. How it fails, or how reasoning about it fails.
10. **Observables and measurement**. Observable, unit, procedure, limits.
11. **Temporal behaviour**. Time scale, latency, persistence, trajectory.
12. **Clinical reasoning use**. The question it answers and the error from ignoring it.
13. **Intervention and pharmacological evidence**. Each claim tagged `[Evidence: guideline|RCT|observational|mechanistic|expert consensus]` as well as cited.
14. **Non-biological realization**. Instance outside biology with a mapping kind from the release and TM ceiling (default heuristic, TM0).

**D. What it becomes in a built system, and how to test it**
15. **Mathematical representation** (core). Formal object and variables.
16. **Parameters and ranges**. Rows of `- name | symbol | value or range | unit | basis`, giving the executable check real numbers. Basis is a citation or `[authoring judgment]`. Two kinds of row are allowed and a case test treats them differently: a *numeric* row (value starts with a number or "about"/"above"/"below" and a number) and a *form* row (a formula or "agent-specific"), which a test reads as symbolic. Reuse a symbol across records only for the same quantity in the same unit (for example `CL_NE` in L/min); add the agent or population to the symbol when values differ. A weight-based dose is not a label dose: say which, and cite the source that actually states it. Clarified at the RC-3.0 Tier 1 gate (pressor case test), where class-level pharmacodynamic constants (EC50, E_max, phi_inf, DR) existed only as forms and the case had to fall back to SYNTHETIC values.
17. **Computational realization** (core). What the class becomes as a data structure, process or control loop, and which runtime components (RT01 to RT14) create, read or enforce it.
18. **Predicate roles**. Which of the 18 UBSRL predicates take the class as input or produce it as output, so classes can run together.
19. **Executable check**. What a validator does with an instance, including at least one case it refuses.
20. **Falsifier** (core). A concrete observation that would show the record wrong (A30).
21. **Competency questions**. Two or three questions the class must help answer; these become the per-class tests in the case run.

**E. Basis and status**
22. **Axiom bindings**. Each constraint in the front matter with the reason it applies.
23. **Source register**. Numbered sources cited by the fields above.
24. **Known gaps and limitations**. Unresolved issues, including tension with the release registry.
25. **Status and claim maturity** (core). Draft, reviewed, verified or released, with date, and CM level.

## What the checker enforces (`tools/check_module.py`)

1. All 25 headings exist, in order, titled exactly, non-empty.
2. Core fields are never "not warranted"; every "not warranted" has a reason of eight or more words.
3. Field 1 quotes the release definition verbatim; id, label, module and parent match the registry.
4. Relations are among the 100, targets are real classes, there are no self or duplicate links, and field 6 names every target.
5. Constraints and predicates are real; every predicate naming the class is bound; field 22 explains each constraint and field 18 gives the role of each predicate.
6. Citations resolve to the register, carry a grade, and every register entry is used; filled fields 7 to 14 and 16 cite or mark authoring judgment.
7. Field 13 carries evidence-type tags; field 16 rows have five filled cells; field 19 has a refusal case; field 25 states a CM level.
8. No class in a checked module is unconnected, and `graph/bcso_graph.json` is in sync with the records.
