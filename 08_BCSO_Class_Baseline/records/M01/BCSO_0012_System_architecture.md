---
id: BCSO:0012
label: System architecture
module: M01
parent: Information content entity
constraints: A34, A35
predicates: none
links:
  - BCSOR:001 BCSO:0009 | has part: the architecture includes the topology
  - BCSOR:001 BCSO:0006 | has part: the architecture specifies interfaces
  - BCSOR:018 BCSO:0180 | constrained by: requirements shape the architecture
  - BCSOR:064 BCSO:0001 | maps to: an architecture describes a system
---
# BCSO:0012 System architecture

## 1. Identity
ID BCSO:0012, label System architecture, module M01 Structure & Boundary, RC-3.0 parent Information content entity.
RC-3.0 definition: "A representation of system elements, relations, constraints, functions, interfaces, and organizing principles."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact describing a system's organization. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
- System BCSO:0001: the whole; the architecture is a description of it.
- Topology BCSO:0009: connections only; the architecture adds functions, constraints, interfaces and organizing principles.
- Hierarchy level BCSO:0010: one organizing principle an architecture may use.

## 4. Necessary conditions
- Elements, relations, constraints, functions, interfaces and at least one organizing principle. Remove functions and it is a topology; remove principles and it is a parts list.

## 5. Required attributes
- `system_ref`, `elements[]`, `relations[]`, `constraints[]`, `function_allocation{function: element}`, `interfaces[]`, `principles[]`, `version`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has part (BCSOR:001) BCSO:0009 Topology: series pumps with parallel organ beds.
- has part (BCSOR:001) BCSO:0006 Interface: valves, capillary walls, autonomic synapses.
- constrained by (BCSOR:018) BCSO:0180 Requirement: brain perfusion must be maintained.
- maps to (BCSOR:064) BCSO:0001 System: the architecture describes the cardiovascular system.

## 7. Domain profile bindings
Not warranted: an architecture is a system-specific description with no external code; ISO/IEC/IEEE 42010 frames such descriptions but does not code them.

## 8. Physiological exemplar
The cardiovascular architecture: two pumps in series, organ beds in parallel, a high-pressure arterial side with fast neural control and a low-pressure venous reservoir holding most of the blood volume, with control layered by time scale (neural seconds, hormonal minutes to hours, renal volume control hours to days) [S1, high].

## 9. Failure and pathophysiology
Architectural features set failure patterns: because about two thirds of blood volume sits in the venous system [S1, high], early haemorrhage is buffered by venoconstriction before arterial pressure falls, which is why pressure is a late sign [S2, high].

## 10. Observables and measurement
Not warranted: an architecture is a description assembled from anatomy and physiology; it is not measured as a quantity.

## 11. Temporal behaviour
Not warranted: the description is static per version; architectural remodelling (for example ventricular hypertrophy) is recorded as a new version.

## 12. Clinical reasoning use
Layered control by time scale explains the sequence in haemorrhage: tachycardia and vasoconstriction first, renal salt and water retention later, red cell replacement last. Reasoning from the architecture predicts what should appear next. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: architecture is a description, not a target; interventions act on elements and functions within it and are recorded there.

## 14. Non-biological realization
A reference architecture for a hospital command centre or for grid control, with layered protection (fast relays, slower automatic generation control, slowest dispatch). Mapping kind: structural; the claim that layered grid control behaves like layered cardiovascular control is control-type and TM0 until tested. [authoring judgment]

## 15. Mathematical representation
A graph with typed nodes and edges plus a map from functions to elements and a set of constraint expressions [S3, high].

## 16. Parameters and ranges
- exemplar fraction of blood volume in systemic veins | f_v | about 0.6 to 0.7 | dimensionless | [S1, high]

## 17. Computational realization
A versioned `Architecture` document linking declarations, topology, interfaces and function allocation. RT03 resolves every element it names; RT05 rejects unallocated functions; RT13 exports invariants from it for model checking; RT12 replays decisions against the architecture version in force (A35). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes an architecture as an argument; it shapes predicates indirectly by defining which state variables and functions exist.

## 19. Executable check
`validate_architecture(A)` checks that every referenced element and connection exists and every function is allocated. It refuses an unallocated function, a dangling reference, or a missing version.

## 20. Falsifier
Two systems with the same architecture record that behave differently under the same perturbation show the record is incomplete.

## 21. Competency questions
- Which element carries this function, and what backs it up?
- What should appear next as compensation proceeds?

## 22. Axiom bindings
- A34 Semantic determinacy: the architecture must be complete enough for deterministic validation.
- A35 Version provenance: the architecture version used in a decision is identifiable later.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapters 14 and 15 (overview of the circulation; vascular distensibility); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), chapter 3 Shock; page not verified; verified 2026-12-18.
- S3: ISO/IEC/IEEE 42010:2022, Software, systems and enterprise: Architecture description.

## 24. Known gaps and limitations
Architectures that rewrite themselves (adaptive remodelling, endogenous expansion) are not covered by a static description.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
