---
id: BCSO:0306
label: State space
module: M02
parent: Information content entity
constraints: A02, A34, A56
predicates: none
links:
  - BCSOR:118 BCSO:0017 | has member: the space is spanned by a declared collection of state variables
  - BCSOR:001 BCSO:0020 | has part: the viability envelope is a region of the state space
  - BCSOR:103 BCSO:0016 | is about: system states are points of the space
  - BCSOR:001 BCSO:0501 | has part: a basin of attraction is a region of the space
  - BCSOR:018 BCSO:0011 | constrained by: which variables span the space is fixed by the declared system context
  - BCSOR:094 BCSO:0276 | the space is declared at one organizational scale
---
# BCSO:0306 State space

## 1. Identity
ID BCSO:0306, label State space, module M02 Function & State, parent Information content entity (upper level).
Definition: "The set of all admissible values of a declared collection of state variables, within which system states are points and trajectories are paths."
RC-3.0 draft class, Tier 1. Development record; the release definition controls.

## 2. Ontological category
An information content entity: a declared set, not a material thing. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the state variables, their admissible ranges, units and the resulting product set, usually a subset of R^n with box or inequality constraints. For the haemorrhage exemplar: X = {(V, MAP, HR, Lac) : V in [0, 6] L, MAP in [0, 250] mmHg, HR in [0, 300] /min, Lac in [0, 30] mmol/L}.
- System state BCSO:0016: a point in the space, at a time.
- Trajectory BCSO:0022: a path in the space.
- State variable BCSO:0017: one axis.
- Viability envelope BCSO:0020: a declared region inside the space, not the space.
- Basin of attraction BCSO:0501 (Tier 1) and Attractor BCSO:0500 (Tier 1): regions and limit sets defined relative to a model's dynamics on the space.
- Dynamical model BCSO:0303: the rule acting on the space; the space itself asserts no dynamics.

## 4. Necessary conditions
- A declared, finite list of state variables with units.
- Admissible value ranges for each, so that membership is decidable.
- No dynamics: remove the model and the space still exists.

## 5. Required attributes
- `axes[]` (variable, unit, admissible range, scale type), `constraints[]` beyond boxes, `dimension`, `context_ref` (A01), `scale` (A53), `version`.

## 6. Connections
- is_a Information content entity (upper level).
- has member (BCSOR:118) BCSO:0017 State variable: the axes.
- has part (BCSOR:001) BCSO:0020 Viability envelope: the region in which the system remains viable.
- is about (BCSOR:103) BCSO:0016 System state: each state is a point in it.
- has part (BCSOR:001) BCSO:0501 Basin of attraction: a region whose trajectories converge to one attractor.
- constrained by (BCSOR:018) BCSO:0011 System context: the declared boundary and purpose fix which variables count.
- valid at scale (BCSOR:094) BCSO:0276 Scale: cell, organ or whole organism.
- Incoming: Dynamical model BCSO:0303 evolves states within it; Tipping point BCSO:0285 and Regime shift BCSO:0287 are defined as boundaries and crossings in it.

## 7. Domain profile bindings
Not warranted: a state space is a formal declaration whose axes are bound per profile; no external code set enumerates spaces.

## 8. Physiological exemplar
A clinically used two-axis space: blood pressure against heart rate, in which the shock index HR/SBP is a ray through the origin and SI above 0.9 to 1.0 marks a region of raised transfusion requirement and mortality [S1, moderate]. A three-axis space (volume deficit, MAP, lactate) separates compensated from decompensated regions better than either axis alone, because the compensated region holds MAP in range while deficit grows [S2, high].

## 9. Failure and pathophysiology
The characteristic failure is a space too small: one left out of the declared axes hides the deficit. A space of (MAP, HR) alone cannot distinguish a healthy resting adult from a beta-blocked patient with 25 percent blood loss, because both lie near the same point [S2, high] [authoring judgment]. Second failure: assuming the dynamics on the space are reversible across a tipping point when hysteresis is present (A56) [S3, high].

## 10. Observables and measurement
The axes are measured individually by their own procedures and units; the space adds the requirement that units and scale types be compatible for distance and region membership to mean anything (A43) [authoring judgment].

## 11. Temporal behaviour
The space is static; what moves in it is the state. The space itself may be revised when the analysis is redeclared, which is a versioning event, not a dynamic one. [authoring judgment]

## 12. Clinical reasoning use
Question: which variables must be on the axes for the regions that matter (viable, compensated, decompensated) to be separable? The error from ignoring it is monitoring a projection in which two clinically different states look identical [S2, high].

## 13. Intervention and pharmacological evidence
Protocol targets are region definitions in a state space: the Surviving Sepsis Campaign target MAP of 65 mmHg with lactate clearance defines a two-axis acceptance region rather than a single threshold [Evidence: guideline] [S4, high].

## 14. Non-biological realization
The latent or embedding space of a model; the configuration space of a software agent. Mapping kind: formal; TM0. [authoring judgment]

## 15. Mathematical representation
X = {x ∈ R^n : x_i ∈ [x_i,min, x_i,max], g(x) ≤ 0}, with states x(t) ∈ X and trajectories phi: [t0, t1] -> X. Regions of interest are subsets: viability envelope X_viable ⊆ X; an attractor A ⊆ X with basin B(A) = {x0 ∈ X : phi_t(x0) -> A as t -> infinity}. Distance to a boundary, d(x, ∂X_viable), requires a declared metric and comparable units, usually after scaling each axis by its reference range [S3, high] [S5, high].

## 16. Parameters and ranges
- dimension of a bedside haemorrhage space | n | 3 to 6 | count | [authoring judgment]
- shock index boundary of raised transfusion need | SI* | 0.9 to 1.0 | dimensionless | [S1, moderate]
- MAP axis admissible range (arterial line) | MAP range | 0 to 250 | mmHg | [authoring judgment]
- lactate axis admissible range | Lac range | 0 to 30 | mmol/L | [authoring judgment]

## 17. Computational realization
A `StateSpace` declaration: ordered axes with units, admissible ranges and scale types, plus named regions. RT05 tests region membership and distance to boundaries; RT03 validates unit compatibility across axes (A43); RT12 pins the space version, since a redeclared space changes the meaning of every stored region (A35). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class, but P001 Viable is evaluated as membership of X_viable, so a declared space is a precondition for evaluating it. [authoring judgment]

## 19. Executable check
`validate_state_space(X)` checks that every axis has a unit, an admissible range and a scale type, and that declared regions are subsets of the space. It refuses a region whose bounds lie outside the admissible ranges, and refuses a distance query when axes are not commensurable and no scaling rule is declared.

## 20. Falsifier
If two clinical states that require different actions always map to the same point of a declared space, the space is insufficient for that analysis; this is a check a profile can run against recorded cases, and it fails for (MAP, HR) in beta-blocked haemorrhage.

## 21. Competency questions
- Which variables span the space for this analysis, and at what scale?
- Is the current state inside the viability envelope, and how far from its boundary?
- Do two states that need different actions occupy different points of this space?

## 22. Axiom bindings
- A02 State-time binding: points of the space are states only when indexed to time.
- A34 Semantic determinacy: axes, units and value domains must be declared for membership to be computable.
- A56 Regime awareness: regions separated by tipping points may not be crossed back symmetrically.

## 23. Source register
- S1: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172, doi:10.1186/cc12851.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter; chapter and page to confirm.
- S3: Strogatz SH, 2015, Nonlinear Dynamics and Chaos, 2nd edition, Westview Press; bifurcation and hysteresis chapters; edition and page to confirm.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143, doi:10.1097/CCM.0000000000005337.
- S5: Khalil HK, 2002, Nonlinear Systems, 3rd edition, Prentice Hall; state space and invariant sets; edition and page to confirm.

## 24. Known gaps and limitations
Attractor BCSO:0500 is a subset of the space but is parented under Information content entity in the release and has no "has attractor" relation, so only the basin link is made mereologically. The class says nothing about scale types (ordinal and categorical axes do not support a metric); field 5 adds that requirement. Relation wished for: "has axis / axis of", distinct from the generic BCSOR:118 membership used here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
