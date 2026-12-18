---
id: BCSO:0738
label: Self-maintaining unit
module: M24
parent: BCSO:0002
constraints: A01, A08, A37, A53
predicates: none
links:
  - BCSOR:002 BCSO:0734 | has process: the unit produces energy and building blocks by its own metabolism
  - BCSOR:002 BCSO:0726 | has process: the unit detects and repairs or removes its own defective components
  - BCSOR:002 BCSO:0742 | has process: the unit continuously renews its components by turnover
  - BCSOR:001 BCSO:0006 | has part: a boundary membrane acting as a selective interface with the environment
  - BCSOR:018 BCSO:0020 | the unit is constrained by its viability envelope (energy, ion gradients, volume)
  - BCSOR:111 BCSO:0355 | inhibited by: resource-deprivation injury (ischaemia) defeats self-maintenance
---
# BCSO:0738 Self-maintaining unit

## 1. Identity
ID BCSO:0738, label Self-maintaining unit, module M24 Biological Organization & Function, parent BCSO:0002 Subsystem (RC-3.0 draft addition, Tier 2).
Definition: "A bounded subsystem that continuously produces and repairs its own components through metabolism and maintains its distinction from the environment."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A material entity: a bounded subsystem with its own maintenance processes. Parent Subsystem BCSO:0002 fits for cells within an organism; a free-living unicellular organism is a system in its own right (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: a hepatocyte, a cardiomyocyte, a neuron, a bacterium; the repeating unit of tissues.
- Subsystem BCSO:0002 (parent): any part with its own boundary and function; the self-maintaining unit adds self-production and repair.
- Functional unit BCSO:0505: a unit defined by its function (a nephron, a sarcomere); a nephron is not self-maintaining, its cells are.
- Compartment BCSO:0301: a bounded region with a declared content; no self-production.
- Borderline: a mature red blood cell has no nucleus or ribosomes and cannot make new protein, so it maintains itself only partially and is a limit case.

## 4. Necessary conditions
- A boundary distinguishing it from its environment.
- Own metabolism producing energy and components.
- Ongoing repair or replacement of its own components. Remove self-production and it is a compartment or a structure.

## 5. Required attributes
- `unit_kind`, `boundary_ref`, `host_system` and scale (A53), `maintenance_processes` (metabolism, quality control, turnover).
- `viability_envelope`, `energy_state`, `time` (A02).

## 6. Connections
- is_a BCSO:0002 Subsystem.
- has process (BCSOR:002) BCSO:0734 Metabolism.
- has process (BCSOR:002) BCSO:0726 Component quality control.
- has process (BCSOR:002) BCSO:0742 Turnover.
- has part (BCSOR:001) BCSO:0006 Interface: the plasma membrane.
- constrained by (BCSOR:018) BCSO:0020 Viability envelope.
- inhibited by (BCSOR:111) BCSO:0355 Resource-deprivation injury.

## 7. Domain profile bindings
The Cell Ontology identifies cell types and UBERON places them in anatomy; a molecular or histological profile binds those, identifiers to confirm against the current release [S4, moderate].

## 8. Physiological exemplar
In haemorrhagic shock, each cell in a hypoperfused bed faces the same threshold: when ATP falls, Na+/K+-ATPase slows, the cell swells, and if energy is not restored, mitochondrial and membrane damage become irreversible and the cell dies [S1, high] [S2, high]. Self-maintenance is therefore what organ function rests on: lactate, creatinine and troponin rises are the observable shadow of many units failing to maintain themselves [S1, moderate].

## 9. Failure and pathophysiology
Energy failure (ischaemia), toxic injury, failure of quality control, boundary loss (membrane rupture) [S2, high]. The reasoning error is reading organ output as unit health: an organ with reserve keeps output while many units are injured, so output understates unit loss (A08, A37) [authoring judgment].

## 10. Observables and measurement
Not observed directly in patients; markers of unit injury and death (troponin in ng/L, transaminases, creatinine, lactate dehydrogenase), histology, and in research membrane integrity and ATP content [S1, high] [S2, moderate].

## 11. Temporal behaviour
Self-maintenance is continuous; under complete ischaemia, cardiomyocytes become irreversibly injured after roughly 20 to 40 minutes, neurons sooner, while skeletal muscle tolerates hours [S2, high].

## 12. Clinical reasoning use
Question: are the units that make up this organ still maintaining themselves, and how long can they tolerate the current deficit? It sets time-critical windows (reperfusion in myocardial infarction, haemorrhage control) [S2, high] [S3, high].

## 13. Intervention and pharmacological evidence
Rapid restoration of perfusion limits unit death: haemorrhage control and resuscitation in shock [Evidence: guideline] [S3, high]; timely reperfusion in myocardial infarction [Evidence: guideline] [S2, high].

## 14. Non-biological realization
A self-healing agent process or container that monitors, restarts and repairs its own components: a supervisor tree that restarts failed workers, a service that rebuilds its own corrupted cache [authoring judgment]. Mapping kind: functional; TM0. The analogy holds for the supervision loop. It breaks at self-production: a container does not manufacture its own runtime or hardware, which come from outside, whereas a cell builds its own machinery from raw substrate; software self-healing is restart from an external image, closer to replacement than to self-maintenance.

## 15. Mathematical representation
A unit is maintained while production meets loss for each critical component: for components i, dc_i/dt = P_i(E, c) − L_i(c, damage) ≥ 0 when c_i is at its floor, with E the energy supply; viability V = ∧_i (c_i ≥ c_i,min) ∧ (boundary intact). Irreversibility after time t_irr at E below E_crit.

## 16. Parameters and ranges
- time to irreversible cardiomyocyte injury under complete ischaemia | t_irr_myocyte | about 20 to 40 | minutes | [S2, high]
- maintenance condition form | V_unit | AND over components of c_i ≥ c_i,min with boundary intact | boolean | [authoring judgment]

## 17. Computational realization
A `SelfMaintainingUnit` `{kind, boundary, host, maintenance_processes, viability_envelope, energy_state}`, usually represented in aggregate (a population of units per organ). RT05 (semantic validator) refuses projecting organ output to unit health without an aggregation rule (A37); RT11 (monitor) tracks unit-injury markers alongside organ output; RT08 (planner) uses ischaemic tolerance windows to set urgency. [authoring judgment]

## 18. Predicate roles
No predicate names Self-maintaining unit in its source basis. P001 Viable applies at unit scale as well as organism scale, and loss of units with preserved organ output is the reserve problem P005 ReserveAdequate addresses [S5, high]. [authoring judgment]

## 19. Executable check
`validate_unit(u)` refuses an instance with no declared boundary or maintenance process, refuses claiming organ-level health from unit markers or unit health from organ output without an aggregation rule, and refuses classifying a mature red cell as fully self-maintaining.

## 20. Falsifier
If a unit kept its components and boundary indefinitely with its own metabolism blocked and no external replacement, it would not be self-maintaining in the sense of this class.

## 21. Competency questions
- Are the units of this organ still maintaining themselves?
- How long can they tolerate the current energy deficit?
- Does preserved organ output exclude unit loss?

## 22. Axiom bindings
- A01 Contextualized identity: a unit is asserted within a declared host and boundary.
- A08 Health beyond output: organ output does not establish unit health.
- A37 Multi-scale consistency: unit and organ claims need an aggregation rule.
- A53 Scale binding: the class is a cell-scale claim.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; cell and membrane physiology, circulatory shock chapters; edition and page to confirm.
- S2: Kumar V, Abbas AK and Aster JC (eds), 2020, Robbins and Cotran Pathologic Basis of Disease, 10th edition, Elsevier; cell injury and cell death chapter; edition and page to confirm.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition; shock chapter; edition and page to confirm.
- S4: Diehl AD et al., 2016, The Cell Ontology 2016: enhanced content, modularization, and ontology interoperability, Journal of Biomedical Semantics 7:44.
- S5: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P001 and P005.

## 24. Known gaps and limitations
Parent Subsystem BCSO:0002 fits cells in an organism; a bacterium is a system in its own right, so the parent is context-dependent. "Through metabolism" excludes mature red cells and platelets from full membership, which is correct biologically but means the clinically central oxygen carrier is a limit case. The concept follows the autopoiesis tradition (Maturana and Varela), not cited here. Wished relation: "maintains" from a unit to its own components.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
