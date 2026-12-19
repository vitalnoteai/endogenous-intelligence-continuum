---
id: BCSO:0011
label: System context
module: M01
parent: Information content entity
constraints: A01, A31, A45
predicates: none
links:
  - BCSOR:001 BCSO:0004 | has part: the context includes the boundary
  - BCSOR:001 BCSO:0231 | has part: the context includes the decision horizon
  - BCSOR:088 BCSO:0266 | has objective: the context states the purpose
  - BCSOR:031 BCSO:0109 | has provenance: who set the context and when
---
# BCSO:0011 System context

## 1. Identity
ID BCSO:0011, label System context, module M01 Structure & Boundary, RC-3.0 parent Information content entity.
RC-3.0 definition: "The boundary, purpose, environment, time horizon, stakeholder frame, and assumptions under which a system assertion is intended to hold."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared frame bundling boundary, purpose, environment, horizon, stakeholders and assumptions. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
- Environment BCSO:0005: the physical surroundings; the context is the frame that names them.
- Outcome specification BCSO:0024: a target endpoint; the context is the frame in which targets are set.
- System boundary BCSO:0004: one element of the context.

## 4. Necessary conditions
All six frozen elements present or explicitly inherited: boundary, purpose, environment, time horizon, stakeholder frame, assumptions. Missing any one makes some assertion uninterpretable.

## 5. Required attributes
- `boundary_ref`, `purpose`, `environment_ref`, `horizon`, `stakeholders[]`, `assumptions[]`, `version`, `declared_by`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has part (BCSOR:001) BCSO:0004 System boundary: the context includes the boundary.
- has part (BCSOR:001) BCSO:0231 Decision horizon: "the next hour of resuscitation" is a horizon.
- has objective (BCSOR:088) BCSO:0266 Objective: maintain tissue oxygen delivery until haemorrhage control.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: who set the frame and when.

## 7. Domain profile bindings
Not warranted: a context is analysis-specific and has no external code; terms used inside it (care setting, encounter type) are coded in domain profiles.

## 8. Physiological exemplar
The same circulation under two contexts: in the trauma bay, the purpose is keeping the brain and heart perfused until bleeding is controlled, the horizon is about an hour, and permissive hypotension is an accepted assumption [S1, moderate]; on the ward three days later, the purpose is restoring red cell mass and renal function, over days.

## 9. Failure and pathophysiology
Context errors produce right answers to the wrong question: targeting a normal blood pressure before haemorrhage control can increase bleeding, which is the reason permissive hypotension strategies exist [S1, moderate] [S2, moderate].

## 10. Observables and measurement
Not warranted: context is declared, not measured; it determines which observables matter rather than being one.

## 11. Temporal behaviour
Not warranted: a context does not evolve on its own; changing purpose or horizon creates a new context version.

## 12. Clinical reasoning use
Stating context explicitly at handoff ("we are holding systolic around 80 to 90 until theatre") prevents the next clinician from correcting a deliberate target as an error. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: the context frames which interventions are appropriate, but it is not itself an intervention target; specific strategies such as permissive hypotension are recorded with target and intervention classes.

## 14. Non-biological realization
The architecture viewpoint and concerns that frame an architecture description in ISO/IEC/IEEE 42010 [S3, high]. Mapping kind: equivalence within the scope of system description.

## 15. Mathematical representation
A tuple C = (B, P, E, H, K, A) of boundary, purpose, environment, horizon, stakeholders and assumptions; system identity includes C, so the same members under different C are different systems. [authoring judgment]

## 16. Parameters and ranges
- exemplar trauma-bay horizon before definitive haemorrhage control | H | about 0.5 to 2 | h | [authoring judgment]
- exemplar permissive hypotension systolic target before haemorrhage control | SBP_target | about 80 to 90 | mmHg | [S2, moderate]

## 17. Computational realization
A required `Context` object referenced by every declaration, state, evidence item and decision. It is Σ.B in the Sigma-to-Z crosswalk, held as profile and context rather than as state [S4, high]. RT05 refuses any assertion with no resolvable context (A01); RT12 replays decisions against the context version in force at the time; RT10 handoff packets carry it (A24). [authoring judgment]

## 18. Predicate roles
Every release predicate takes a Profile argument (for example P001 Viable(Z_t, Profile)), and the context supplies the boundary, purpose and horizon that the profile is instantiated against [S5, high]. No predicate outputs a context. [authoring judgment]

## 19. Executable check
`validate_context(C)` requires all six elements present or inherited. It refuses an assertion with no context, a context with a blank purpose or horizon, or two analyses with different contexts sharing one system identifier.

## 20. Falsifier
If two analyses with different contexts produce identical conclusions in every case tested, the context elements that differed were not doing work, and the context definition is over-specified.

## 21. Competency questions
- Under what purpose and horizon was this target set?
- Does this claim still hold after the context changes from resuscitation to recovery?

## 22. Axiom bindings
- A01 Contextualized identity: the frozen axiom this class exists to satisfy.
- A31 Boundary-condition obligation: assumptions in the context state validity limits.
- A45 Reference contextuality: reference bands are interpreted against the declared context.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), chapter 3 Shock; page not verified; verified 2026-12-18.
- S2: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23(98).
- S3: ISO/IEC/IEEE 42010:2022, Software, systems and enterprise: Architecture description.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, Sigma_to_Z_crosswalk_v2.2.csv, row Σ.B.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv.

## 24. Known gaps and limitations
No formal language for stating purpose is chosen, so purposes are free text and two contexts cannot yet be compared automatically.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
