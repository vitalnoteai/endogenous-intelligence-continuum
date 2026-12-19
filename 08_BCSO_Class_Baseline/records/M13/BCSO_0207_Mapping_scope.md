---
id: BCSO:0207
label: Mapping scope
module: M13
parent: Information content entity
constraints: A28, A31, A37, A53
predicates: none
links:
  - BCSOR:001 BCSO:0213 | has part: a scope contains the boundary conditions that limit the mapping
  - BCSOR:094 BCSO:0276 | valid at scale: a scope names the level of organization at which the claim holds
  - BCSOR:001 BCSO:0231 | has part: a scope contains the time horizon over which the claim is meant to hold
---
# BCSO:0207 Mapping scope

## 1. Identity
ID BCSO:0207, label Mapping scope, module M13 Translation, RC-3.0 parent Information content entity.
RC-3.0 definition: "Boundary conditions, level of organization, time horizon, and context over which a translation claim is intended to hold."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a composite declaration of where, at what level, for how long and in what context a translation claim is meant to hold. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the full declared region of intended validity for one translation claim. For a control mapping from baroreflex to grid frequency control: level, one regulated variable and its fast loop; horizon, seconds to minutes; context, small disturbances around the operating point in an otherwise intact system; boundary conditions as listed.
- Boundary condition BCSO:0213: one limiting condition. A scope bundles several of them with level, horizon and context. Test: a scope without a horizon or level is incomplete; a boundary condition can stand alone.
- System context BCSO:0011: the context of a system assertion (boundary, purpose, horizon). Mapping scope is the context of a translation claim, which spans two systems.
- Domain profile BCSO:0209: where the mapping is used and bound to local variables. Scope is the intended validity region of the claim itself, which may be narrower than the profile.
- Mapping type BCSO:0206: what is claimed; scope is where it is claimed.

## 4. Necessary conditions
- A declared level of organization (scale).
- A declared time horizon.
- A declared context.
- Zero or more boundary conditions, with the explicit statement that none known does not mean universal (A31).
- Attachment to a translation claim. Remove the claim and the scope has nothing to bound.

## 5. Required attributes
- `mapping_ref`, `scale` (A53), `time_horizon` with unit, `context` (population, operating regime, deployment), `boundary_conditions[]`, `declared_at` (A02).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has part (BCSOR:001) BCSO:0213 Boundary condition: for the baroreflex example, perturbations within the linear range of the reflex, before saturation and before phase II.
- valid at scale (BCSOR:094) BCSO:0276 Scale: whole-circulation, single regulated variable; not cellular or population.
- has part (BCSOR:001) BCSO:0231 Decision horizon: the time horizon over which the claim is intended to support decisions.
- Incoming: Translation mapping BCSO:0205 and Mapping type BCSO:0206 are constrained by it.

## 7. Domain profile bindings
Not warranted: no external terminology standard defines a composite scope object combining scale, horizon, context and boundary conditions.

## 8. Physiological exemplar
Not warranted: a mapping scope is a declaration about a claim, so its content is borrowed from the mapping, not physiology of its own.

## 9. Failure and pathophysiology
Scope fails by omission (no horizon or level declared, so the claim reads as universal), by creep (a mapping validated for seconds-scale reflex control cited for hours-scale volume regulation by renin-angiotensin and renal retention, which run on different mechanisms [S2, high]), and by scale projection (a claim made about the whole circulation projected onto a single vascular bed, which A37 forbids without an aggregation or decomposition model [S1, high]).

## 10. Observables and measurement
Not warranted: scope is declared by the mapper and checked for completeness, not measured.

## 11. Temporal behaviour
The time horizon is part of the scope itself. The scope is valid as of its mapping version and is re-declared when the mapping changes. [authoring judgment]

## 12. Clinical reasoning use
The question it answers: "Over what level, time and situation was this borrowed claim meant to hold?" Ignoring it carries a model past its region: a baroreflex-like controller abstraction that describes the first minutes of haemorrhage well says nothing reliable about the transcapillary refill and renal phases that follow over hours [S2, high].

## 13. Intervention and pharmacological evidence
Not warranted: mapping scope is a declaration on an information artifact, and no intervention acts on it.

## 14. Non-biological realization
Not warranted: the class is domain-neutral by construction, and its instances already describe target-domain claims.

## 15. Mathematical representation
σ = ⟨λ, H, C, B⟩: scale λ, horizon H (an interval with unit), context C (a set of declared conditions on population or regime), boundary conditions B = {b_1, …, b_n}. A use u lies in scope iff λ(u) = λ, H(u) ⊆ H, C(u) ⊨ C and every b_i holds at u. [authoring judgment]

## 16. Parameters and ranges
- time scale of arterial baroreflex response | H_baro | seconds to about a minute | s | [S2, high]
- time scale of hormonal and renal volume regulation | H_renal | hours to days | h | [S2, high]

## 17. Computational realization
A `MappingScope` object attached to each `TranslationMapping`. RT04 (type and unit checker) checks horizon units. RT05 (semantic validator) refuses a use outside scope and treats a missing horizon or scale as incomplete rather than unlimited. RT03 (ontology and profile resolver) supplies the scale vocabulary. [authoring judgment]

## 18. Predicate roles
No release predicate names Mapping scope. P012 MappingEntitled reads boundary conditions and, through the profile contract, the scope of the proposed use, so this class is an indirect input to P012 [S1, high].

## 19. Executable check
`in_scope(use, sigma)` returns TRUE, FALSE or UNKNOWN. It refuses to return TRUE when scale or horizon is missing, refuses a use at a different scale without a declared aggregation or decomposition rule (A37), and returns UNKNOWN when a boundary condition cannot be evaluated (A12).

## 20. Falsifier
If mappings used outside their declared scope failed no more often than mappings used inside it, across a test set of translated claims, the declared scopes would not be marking the real validity region and the record would be wrong.

## 21. Competency questions
- At what scale, over what horizon and in what context does this mapping claim to hold?
- Is this proposed use inside the scope?
- Which part of the scope (scale, horizon, context, boundary condition) does a failed use violate?

## 22. Axiom bindings
- A28 Typed mapping: every cross-domain translation declares scope as well as type.
- A31 Boundary-condition obligation: known validity limits are part of the scope; their absence does not imply universality.
- A37 Multi-scale consistency: a claim at one scale is not projected to another without an aggregation or decomposition model.
- A53 Scale binding: the scope names the scale at which the claim is intended to hold.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, A_constraints_v3.0.csv (A28, A31, A37, A53) and UBSRL_predicates_v3.0.csv (P012).
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia, ISBN 978-0-323-59712-8; chapter 18, Nervous Regulation of the Circulation and Rapid Control of Arterial Pressure, and chapter 19, Role of the Kidneys in Long-Term Control of Arterial Pressure and in Hypertension (page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the release relation set has no "has scope" relation, so the mapping-to-scope link uses "constrained by" (BCSOR:018) and the scope-to-horizon link uses "has part" (BCSOR:001), which is mereological and declared for entities. Time horizon is linked to Decision horizon BCSO:0231 because no general "time horizon" class exists; a mapping's validity horizon is not strictly a decision horizon.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
