---
id: BCSO:0013
label: Function
module: M02
parent: Disposition
constraints: A05, A08
predicates: none
links:
  - BCSOR:005 BCSO:0015 | realized in: a function is realized in a system process
  - BCSOR:007 BCSO:0025 | has state variable: functional performance characterizes how well the function is realized
  - BCSOR:018 BCSO:0020 | constrained by: a function must be realized within the viability envelope
  - BCSOR:015 BCSO:0046 | consumes: realizing a function consumes resources
---
# BCSO:0013 Function

## 1. Identity
ID BCSO:0013, label Function, module M02 Function & State, RC-3.0 parent Disposition.
RC-3.0 definition: "A realizable capacity of an entity or system that contributes to an intended, selected, or clinically relevant role."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A disposition: a capacity that exists even when not being exercised, and is realized in processes. Parent Disposition fits. [authoring judgment]

## 3. Scope and distinctions
- System process BCSO:0015: the occurrence that realizes a function; the function persists between occurrences.
- Functional performance BCSO:0025: the degree of realization, a quality; the function is the capacity.
- Objective BCSO:0266: a goal set by an agent; a function contributes to a role whether or not anyone states it as a goal.

## 4. Necessary conditions
- Borne by an entity or system.
- Realizable in at least one process.
- Contributes to an intended, selected or clinically relevant role. A side effect with no role is not a function.

## 5. Required attributes
- `bearer_ref`, `role` (what it contributes to), `realizing_processes[]`, `performance_measure`.

## 6. Connections
- is_a Disposition (release parent, upper level).
- realized in (BCSOR:005) BCSO:0015 System process: pumping is realized in each cardiac cycle.
- has state variable (BCSOR:007) BCSO:0025 Functional performance: stroke volume and cardiac output measure how well pumping is realized.
- constrained by (BCSOR:018) BCSO:0020 Viability envelope: pumping must keep perfusion inside viable bounds.
- consumes (BCSOR:015) BCSO:0046 Resource: myocardial work consumes oxygen and ATP.

## 7. Domain profile bindings
Not warranted: Function is domain-neutral; specific biological functions have Gene Ontology biological process terms, which belong in a biology domain profile.

## 8. Physiological exemplar
The circulation's function of oxygen delivery, DO2 = cardiac output × arterial oxygen content, about 1000 mL/min at rest in an adult [S1, high]. The capacity persists while the patient sleeps; it is realized moment to moment by flow.

## 9. Failure and pathophysiology
Loss of function is recorded in Functional loss BCSO:0026. The commonest reasoning failure is equating realized output with intact function: a heart can maintain output at rest while its capacity to raise output under load is gone (A08). [authoring judgment]

## 10. Observables and measurement
Not warranted: a capacity is not observed directly; its realization is measured through Functional performance BCSO:0025 and state variables.

## 11. Temporal behaviour
Not warranted: functions persist as capacities; time courses belong to the processes that realize them and to performance changes.

## 12. Clinical reasoning use
Separating function from performance lets a clinician ask "can this system still do more?" rather than "is it doing enough now?", which is the question that decides how much margin is left in a compensating patient (A08). [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: Function is a general capacity class, and interventions target specific functions and their bearers, which are recorded in those records and in M09.

## 14. Non-biological realization
A generator's function of supplying power at rated output; mapping kind identity/reuse. [authoring judgment]

## 15. Mathematical representation
A mapping f: (inputs, state) → contribution to a role, with an admissible operating domain; capacity is the supremum of achievable output over that domain. [authoring judgment]

## 16. Parameters and ranges
- exemplar resting oxygen delivery | DO2 | about 900 to 1100 | mL/min | [S1, high]

## 17. Computational realization
A `Function` record `{id, bearer, role, realizing_processes, performance_measure}` referenced by state variables and objectives. RT05 requires a performance measure before a function can appear in a viability or recovery predicate; RT08 plans interventions against named functions. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Function as a source, though P002 Compensated reads "FunctionWithinTarget" over Z_t, which depends on the performance measure this class names.

## 19. Executable check
`declare_function(bearer, role, processes, measure)` refuses a function with no bearer, no realizing process, or no performance measure.

## 20. Falsifier
If the declared function's performance measure never changes when its realizing process is blocked, the function was mis-assigned to that process.

## 21. Competency questions
- Is this function still intact, or only being realized at rest?
- Which process realizes this function, and what does it consume?

## 22. Axiom bindings
- A05 Action is not success: exercising a function does not entail achieving its role.
- A08 Health beyond output: function is not judged on current output alone.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 41 (transport of oxygen and carbon dioxide); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.

## 24. Known gaps and limitations
"Clinically relevant role" in the release definition lets observers assign functions freely; the record relies on the role field to keep this checkable.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
