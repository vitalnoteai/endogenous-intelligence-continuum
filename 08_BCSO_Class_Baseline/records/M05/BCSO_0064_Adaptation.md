---
id: BCSO:0064
label: Adaptation
module: M05
parent: Process
constraints: A31, A56
predicates: none
links:
  - BCSOR:020 BCSO:0061 | responds to: adaptation follows persistent or anticipated perturbation
  - BCSOR:022 BCSO:0069 | increases burden on: adaptation has costs that accumulate
  - BCSOR:070 BCSO:0222 | persists for: an adaptation outlasts the stimulus and changes future response
  - BCSOR:027 BCSO:0045 | moderated by: adaptability sets how far and how fast the system can adapt
---
# BCSO:0064 Adaptation

## 1. Identity
ID BCSO:0064, label Adaptation, module M05 Stress, Adaptation & Compensation, RC-3.0 parent Process.
RC-3.0 definition: "Change that improves fit to persistent or anticipated conditions and modifies future system response."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process that changes structure or parameters, not only state. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
- Compensation BCSO:0065: preserves function now despite a deficit, by working harder with the same structure. Adaptation changes the structure or parameters so that future responses differ. Baroreflex tachycardia in haemorrhage is compensation; a larger plasma volume after weeks of training is adaptation.
- Adaptive control BCSO:0038: a controller that retunes its own parameters; one mechanism of adaptation within regulation.
- Allostatic adaptation BCSO:0040: shifts in set points under predicted demand.
- Maladaptation BCSO:0075: a subclass of this class under RC-3.0 C020, an adaptation that has become harmful under current conditions. The distinction is the net effect under current conditions, not the kind of process.
- Replenishment BCSO:0056: restoring a depleted resource to its former level (red cell regeneration after haemorrhage) is replenishment, not adaptation, unless the system ends with a changed response.

## 4. Necessary conditions
- Persistent or anticipated conditions (not a one-off pulse).
- A change in structure or parameters that persists after the stimulus.
- Improved fit under those conditions, measured against a declared criterion.

## 5. Required attributes
- `conditions_ref`, `changed_parameters[]`, `onset`, `time_constant`, `fit_criterion`, `reversibility`.

## 6. Connections
- is_a Process (release parent, upper level).
- responds to (BCSOR:020) BCSO:0061 Perturbation: chronic anaemia or repeated training load.
- increases burden on (BCSOR:022) BCSO:0069 Adaptive burden: higher resting cardiac output in chronic anaemia is a sustained cost.
- persists for (BCSOR:070) BCSO:0222 Duration: training-induced plasma volume expansion lasts weeks after training stops, then regresses.
- moderated by (BCSOR:027) BCSO:0045 Adaptability: age and disease limit how far adaptation can go.
- Incoming: Adaptive control BCSO:0038 responds to it; Maladaptation BCSO:0075 is a subclass of it (RC-3.0 C020), reached when the same adaptive change becomes harmful.

## 7. Domain profile bindings
Not warranted: adaptation is a general process class; specific adaptations carry their own codes if any exist.

## 8. Physiological exemplar
In chronic anaemia, red cell 2,3-bisphosphoglycerate rises, shifting the oxygen dissociation curve right and improving oxygen unloading, and resting cardiac output rises [S1, high]. Endurance training expands plasma volume within days and red cell mass over weeks [S2, moderate]. Both change how the system will respond to a later haemorrhage. [authoring judgment]

## 9. Failure and pathophysiology
Adaptation fails when conditions change faster than its time constant, or when the adapted state is mismatched to new conditions (maladaptation). Reasoning fails when an adapted baseline (lower haemoglobin tolerated well in chronic anaemia) is judged against an acute reference [S1, high].

## 10. Observables and measurement
Change in a parameter over time: plasma volume (mL/kg) by tracer dilution, haemoglobin mass (g) by carbon monoxide rebreathing, P50 of the dissociation curve (mmHg) [S2, moderate].

## 11. Temporal behaviour
Slower than compensation: days to months. Partially reversible when conditions end, with its own decay time constant [S2, moderate].

## 12. Clinical reasoning use
Question: is this patient's baseline adapted to a chronic condition, and does that change what counts as normal and how they will tolerate a new insult? Ignoring it leads to over-reading chronic values as acute. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: adaptation as such is not a drug target; specific adaptations have specific evidence elsewhere.

## 14. Non-biological realization
Capacity planning that permanently adds servers after a sustained rise in load. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A slow change in parameters θ(t) driven by persistent conditions c: dθ/dt = h(θ, c), with τ_θ much greater than the state time constant, so that the response map x(t) = Φ(x0, d; θ) changes. [authoring judgment]

## 16. Parameters and ranges
Not warranted: adaptation time constants differ by mechanism by orders of magnitude, so no class-level range holds.

## 17. Computational realization
A versioned change to profile parameters (baseline, set point, gain) with a time stamp and evidence. RT05 must use the adapted baseline when one is declared; RT03 keeps the prior parameter version for replay. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names adaptation; it changes the baselines and profiles that predicates are evaluated against.

## 19. Executable check
`adaptation(a)` requires a changed parameter, persisting conditions and a fit criterion. It refuses a transient change that reverses within the stimulus window, which is compensation or response, not adaptation.

## 20. Falsifier
If the declared adaptation left the response to a later standard perturbation unchanged, it did not modify future response and is not an adaptation.

## 21. Competency questions
- Has the system's baseline or response changed because of persistent conditions?
- Does the adapted state fit current conditions?

## 22. Axiom bindings
- A31 Boundary-condition obligation: an adaptation improves fit only within the conditions it adapted to.
- A56 Regime awareness: an adapted system may not return along the same path when conditions reverse.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; red blood cells, anaemia and oxygen transport (chapter/page not verified); verified 2026-12-18.
- S2: Convertino VA, 1991, Blood volume: its adaptation to endurance training, Medicine and Science in Sports and Exercise 23(12).

## 24. Known gaps and limitations
The boundary between compensation and adaptation is a time-scale and structure judgment, not a sharp line. The haemorrhage exemplar mainly exercises compensation; adaptation enters as the prior state of the patient.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
