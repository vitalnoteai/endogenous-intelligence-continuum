---
id: BCSO:0501
label: Basin of attraction
module: M18
parent: Information content entity
constraints: A12, A31, A55, A56
predicates: none
links:
  - BCSOR:103 BCSO:0500 | is about: a basin is defined relative to one attractor
  - BCSOR:001 BCSO:0306 | part of: a basin is a region of the declared state space
  - BCSOR:101 BCSO:0303 | derived from: the basin is computed from, or estimated against, a declared dynamical model
  - BCSOR:066 BCSO:0285 | has boundary condition: the basin boundary (separatrix) is where state-space tipping points lie
  - BCSOR:102 BCSO:0077 | indicator of: basin size and the distance from the current state to its boundary indicate resilience
  - BCSOR:032 BCSO:0104 | has uncertainty: basin geometry in a patient is estimated with large uncertainty
---
# BCSO:0501 Basin of attraction

## 1. Identity
ID BCSO:0501, label Basin of attraction, module M18 Multiscale, Network & Regime Dynamics, release parent Information content entity (upper level), tier 1.
Release definition (RC-3.0 draft): "The region of state space whose trajectories converge to a given attractor."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information artifact: a region in a model's state space, defined relative to one attractor. Parent Information content entity fits the model object; the physical counterpart (how far a real patient can be pushed and still come back) is what the region is used to describe. [authoring judgment]

## 3. Scope and distinctions
An instance names the attractor, the model, the state variables, and an estimate of the region (boundary location, size, or basin stability). The set of combinations of blood volume deficit and hypoperfusion duration from which the circulation returns to the compensated state without intervention is the compensated attractor's basin.
- Attractor BCSO:0500: the set trajectories converge to; the basin is where they start.
- Viability envelope BCSO:0020: states compatible with continued viability; a state can be viable yet outside the healthy basin (falling, not yet dead), or inside the basin yet briefly outside the envelope.
- Safety margin BCSO:0060: a distance to a limit; the distance from the current state to the basin boundary is one safety margin.
- Resilience BCSO:0077: the system quality that basin size and depth indicate.
- Tipping point BCSO:0285: a boundary at which dynamics change; the basin boundary is the state-space kind.
- Hysteresis BCSO:0286: different paths across basin boundaries in each direction.

## 4. Necessary conditions
- A declared attractor and the model it belongs to.
- A region of states from which trajectories converge to that attractor.
- A boundary separating it from other basins or from divergent regions, declared or estimated.

## 5. Required attributes
- `attractor_ref`, `model_ref`, `state_variables[]` with units, `boundary` description (separatrix, threshold surface) with uncertainty, `size` or `basin_stability` estimate with method, `current_distance` from the system's state to the boundary, `parameter_values` at which the basin was computed, `scale`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0500 Attractor: the compensated circulation.
- part of (BCSOR:001) BCSO:0306 State space.
- derived from (BCSOR:101) BCSO:0303 Dynamical model.
- has boundary condition (BCSOR:066) BCSO:0285 Tipping point: crossing the basin boundary is state-space tipping.
- indicator of (BCSOR:102) BCSO:0077 Resilience: a wide basin with the state deep inside means large perturbations are tolerated.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- Related, not linked: Safety margin BCSO:0060 and Viability envelope BCSO:0020 (field 3).

## 7. Domain profile bindings
Not warranted: basin of attraction is a dynamical-systems construct with no clinical terminology code; it is used only through models in domain profiles.

## 8. Physiological exemplar
A healthy adult survives loss of about 30 to 40 percent of blood volume with intact sympathetic reflexes, but only about 15 to 20 percent without them [S1, high]: removing the reflexes shrinks the basin of the compensated state. Beyond a critical severity and duration, shock progresses on its own through positive feedback, and late in that course restoring volume no longer returns the circulation [S1, high]; the state has crossed the basin boundary into the collapsed attractor's basin. [authoring judgment]

## 9. Failure and pathophysiology
A basin can shrink without any change in the current state: beta-blockade, age, sepsis or cardiomyopathy reduce compensatory gain, so the same blood loss that a healthy patient absorbs pushes a frail one across the boundary [S1, high] [authoring judgment]. Local stability (fast return after small perturbations) says little about basin size, so a patient can look stable and be close to the edge [S2, high]. The reasoning failure is to infer safety from return after small challenges alone.

## 10. Observables and measurement
Basins are estimated, not measured: by simulation of a calibrated model (sample initial states and count returns, "basin stability") [S2, high], by population outcome data (which combinations of loss and delay were survivable), or indirectly by early-warning signals of shrinking resilience (rising variance and autocorrelation) [S3, moderate].

## 11. Temporal behaviour
Basin geometry changes on the slow time scale of parameters (reserve depletion, accumulating acidosis, duration of hypoperfusion) while the state moves on the fast scale; progressive shock is the basin shrinking around a state that is itself sliding [S1, high] [authoring judgment]. The time spent near a boundary matters because noise can carry the state across [S3, moderate].

## 12. Clinical reasoning use
Question: how big a further perturbation (more bleeding, induction of anaesthesia, a fall in preload on positive-pressure ventilation) can this patient absorb and still return? Ignoring it leads to inducing anaesthesia in a compensated but narrow-basin patient, where the loss of sympathetic tone tips the circulation into collapse. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no intervention acts on a basin directly; interventions move the state deeper into a basin or change parameters that reshape it, and their evidence is recorded with those interventions.

## 14. Non-biological realization
In a power grid, the set of post-fault states from which generators resynchronize is the basin of the synchronous state; basin stability was introduced partly for this problem [S2, high]. In machine learning, the set of initializations or prompts from which a model converges to a given output mode. Mapping kind: identity/reuse for the mathematical object; control-kind analogy for clinical-to-grid claims, TM0.

## 15. Mathematical representation
For dx/dt = f(x, μ) with flow φ_t and attractor A, the basin is B(A) = {x ∈ X : dist(φ_t(x), A) → 0 as t → ∞} [S4, high]. B(A) is open and invariant; its boundary ∂B is formed by stable manifolds of saddle-type invariant sets (separatrices). Basin stability is S_B(A) = ∫ 1_{B(A)}(x) ρ(x) dx, the probability that a random perturbation drawn from density ρ returns to A, estimated by Monte Carlo as k/N with standard error √(S_B(1 − S_B)/N) [S2, high]. Distance to the boundary from the current state x_0 is d(x_0) = inf_{y ∈ ∂B} ‖x_0 − y‖ in a declared metric. In the canonical bistable model dx/dt = −x³ + x + c, for c = 0 the basin of x = +1 is (0, ∞) and the distance from the attractor to the boundary is 1; as c falls toward −2/(3√3) ≈ −0.385 the boundary (unstable fixed point) moves toward the attractor and the distance shrinks to zero at the fold [S4, high] [authoring judgment].

## 16. Parameters and ranges
- blood loss survivable with intact sympathetic reflexes | L_reflex | about 30 to 40 | percent of blood volume | [S1, high]
- blood loss survivable without sympathetic reflexes | L_noreflex | about 15 to 20 | percent of blood volume | [S1, high]
- basin stability | S_B | 0 to 1 | probability | [S2, high]
- Monte Carlo standard error of S_B with N samples | SE_SB | √(S_B(1 − S_B)/N) | probability | [S2, high]
- distance from attractor to boundary, canonical model at c = 0 | d_0 | 1 | dimensionless | [authoring judgment]

## 17. Computational realization
A `Basin` record `{attractor_ref, model_ref, variables, boundary, size_or_SB, method, N, current_distance, parameter_values, uncertainty}`. RT07 (reasoning engine) estimates basin stability by simulation for the patient-calibrated model; RT08 (planner) treats actions that reduce distance to the boundary (anaesthetic induction, removal of vasopressor, large diuresis) as high consequence and requires the margin to be declared; RT11 (monitor) tracks early-warning statistics as a proxy for basin shrinkage; RT05 (semantic validator) refuses to infer a wide basin from local return rate alone. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Basin of attraction in its source basis; basin geometry informs the Robustness term of P009 Recovered and the reserve judgement of P005 ReserveAdequate without being an argument of either.

## 19. Executable check
`validate_basin(b)` refuses a basin with no attractor, no model, no method for its estimate, or a basin-stability value without sample size; `infer_margin(state, basin)` refuses to report a margin when the basin was computed at parameter values different from the current ones.

## 20. Falsifier
If states declared inside the basin repeatedly failed to return to the attractor without further perturbation, or states declared outside returned to it, the declared basin boundary is wrong for the system.

## 21. Competency questions
- How large a further perturbation can this patient absorb and still return to the compensated state?
- Is the basin shrinking (reserve depletion, loss of reflex gain) even though current values are unchanged?
- How was the basin estimated, and at which parameter values?

## 22. Axiom bindings
- A12 Uncertainty explicitness: an unestimated basin is UNKNOWN, not assumed wide.
- A31 Boundary-condition obligation: the parameter values at which the basin holds are declared.
- A55 Network reserve semantics: in networked systems (grid, organ networks) the basin depends on topology and routing, not on local reserve alone.
- A56 Regime awareness: crossing a basin boundary is not reversible by local reasoning.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, chapter on circulatory shock; chapter/page to confirm.
- S2: Menck PJ, Heitzig J, Marwan N and Kurths J, 2013, How basin stability complements the linear-stability paradigm, Nature Physics 9:89 to 92, doi:10.1038/nphys2516.
- S3: Scheffer M, Bascompte J, Brock WA et al., 2009, Early-warning signals for critical transitions, Nature 461:53 to 59.
- S4: Strogatz SH, 2015, Nonlinear Dynamics and Chaos, 2nd edition, Westview Press; chapters on phase plane and bifurcations; page to confirm.

## 24. Known gaps and limitations
Release finding: no release relation connects a basin to a safety margin or viability envelope; "bounds" or "measured within" would serve. BCSOR:102 indicator of is used for basin-to-resilience, but its range is a system state or state variable, and Resilience BCSO:0077 is a system quality, so the fit is loose. The definition omits that the attractor and model must be declared ("a given attractor" implies it). Basin size in a patient cannot currently be measured; the class is used through models and population data.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 tier 1. CM0: coherent specification only, not independently reviewed or tested.
