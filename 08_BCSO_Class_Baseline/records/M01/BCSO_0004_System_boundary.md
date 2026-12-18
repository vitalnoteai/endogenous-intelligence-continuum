---
id: BCSO:0004
label: System boundary
module: M01
parent: Information content entity
constraints: A01, A31
predicates: none
links:
  - BCSOR:001 BCSO:0011 | part of: the boundary is one element of the system context
  - BCSOR:001 BCSO:0006 | has part: interfaces are the crossing sites on a boundary
  - BCSOR:066 BCSO:0005 | has boundary condition: the boundary defines what counts as environment
  - BCSOR:031 BCSO:0109 | has provenance: who declared the boundary and when
---
# BCSO:0004 System boundary

## 1. Identity
ID BCSO:0004, label System boundary, module M01 Structure & Boundary, RC-3.0 parent Information content entity.
RC-3.0 definition: "A declared criterion separating the focal system from its environment for a particular analysis."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared criterion, not a physical surface. A membrane may be used as the criterion, but the boundary is the decision to use it. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
- Interface BCSO:0006: one crossing site on the boundary, not the whole criterion.
- Environment BCSO:0005: what lies outside, not the line that separates.
- System context BCSO:0011: the boundary plus purpose, horizon and assumptions.
- Anatomical surface (no class): a membrane or capsule is a candidate criterion, not the boundary itself.

## 4. Necessary conditions
- Assigns every considered entity and interaction to inside, outside or crossing. An unassigned item means the criterion is incomplete.
- Tied to one system, purpose and analysis.
- Declared by someone at some time.

## 5. Required attributes
- `system_ref`, `criterion` (rule or list), `declared_by`, `declared_at`, `version`.
- `crossings[]`: the interfaces through which the boundary is crossed.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- part of (BCSOR:001) BCSO:0011 System context: the boundary is one element of the context.
- has part (BCSOR:001) BCSO:0006 Interface: the venous and arterial cannulation sites, the gut and the kidney are crossing sites.
- has boundary condition (BCSOR:066) BCSO:0005 Environment: the boundary fixes what is environment.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: who declared it and when.

## 7. Domain profile bindings
Not warranted: a boundary is a declaration specific to one analysis, so no external terminology code can stand for it; anatomical surfaces used as criteria carry codes in domain profiles.

## 8. Physiological exemplar
For a circulating-volume analysis, the boundary is drawn at the vascular endothelium: plasma and red cells are inside, interstitial fluid is outside, and transcapillary fluid movement is a crossing [S1, high]. The choice is functional; the endothelium is the criterion because it is where the Starling forces act [S2, high].

## 9. Failure and pathophysiology
Boundary errors are reasoning errors. Drawing the boundary around the intravascular space and forgetting the interstitium makes transcapillary refill after haemorrhage invisible, so a falling haematocrit with stable pressure looks unexplained. [authoring judgment]

## 10. Observables and measurement
Not warranted: a boundary is a declaration, so it is stated rather than measured; what crosses it is measured through flows recorded in other classes.

## 11. Temporal behaviour
Not warranted: a boundary does not evolve by itself; when it changes, that is a new declared version, which field 17 handles as versioning rather than as dynamics.

## 12. Clinical reasoning use
Every fluid-balance question depends on where the line is. "Is this patient volume depleted?" means intravascular volume, and a patient with oedema can be intravascularly depleted and total-body overloaded at once [S1, high]. Saying which boundary is meant prevents the two answers being confused.

## 13. Intervention and pharmacological evidence
Not warranted: System boundary is a declared analytic criterion, so no drug acts on it; drugs act on the entities and flows the boundary encloses or separates.

## 14. Non-biological realization
The control surface around a control volume in a mass or energy balance [S3, high], or the network perimeter declared for a security analysis [authoring judgment]. Mapping kind: identity/reuse.

## 15. Mathematical representation
A closed partition of the declared universe U into inside M and outside U \ M; equivalently a cut set in the interaction graph, the set of edges with one end on each side [S4, high].

## 16. Parameters and ranges
Not warranted: a boundary is a categorical assignment with no continuous parameters; quantities that cross it are parameters of the flows and interfaces.

## 17. Computational realization
A versioned `Boundary` object `{id, system_ref, rule, members_in[], members_out[], crossings[], declared_by, declared_at, version}`. It is the content of Σ.B in the Sigma-to-Z crosswalk, which is held as profile/context rather than a state slot [S5, high]. RT05 rejects evidence or state that refers to an entity the boundary does not assign; RT06 stores each change as a new version so earlier decisions remain replayable (RT12). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes a boundary as an argument; boundaries act indirectly by fixing which state variables are in Z_t.

## 19. Executable check
`validate_boundary(boundary, universe)` confirms every entity and interaction in the declared universe is assigned inside, outside or crossing. It refuses an unassigned item, an entity assigned to both sides, or a boundary with no declarer or date.

## 20. Falsifier
Run a mass balance across the declared boundary. If it fails to close, some flow crosses the boundary uncounted and the boundary was drawn wrongly.

## 21. Competency questions
- Is this flow internal to the system or a crossing?
- Which boundary does this volume claim refer to: intravascular, extracellular or total body water?

## 22. Axiom bindings
- A01 Contextualized identity: the boundary is a required element of the system context.
- A31 Boundary-condition obligation: models built on a boundary state their validity limits.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 25 (body fluid compartments); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S2: Levick JR and Michel CC, 2010, Microvascular fluid exchange and the revised Starling principle, Cardiovascular Research 87(2).
- S3: Bird RB, Stewart WE and Lightfoot EN, 2002, Transport Phenomena, 2nd edition, John Wiley & Sons (New York), macroscopic balances; chapter/page not verified; verified 2026-12-18.
- S4: Newman MEJ, 2010, Networks: An Introduction, Oxford University Press.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, Sigma_to_Z_crosswalk_v2.2.csv, row Σ.B.

## 24. Known gaps and limitations
Permeable and fuzzy boundaries (the glycocalyx, partially perfused tissue) do not fit a crisp partition. The pilot doc typed this class as a "Declaration", while the release parent is Information content entity; the release parent is used here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
