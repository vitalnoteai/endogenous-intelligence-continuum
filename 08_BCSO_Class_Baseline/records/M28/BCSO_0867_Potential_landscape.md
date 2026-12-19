---
id: BCSO:0867
label: Potential landscape
module: M28
parent: Information content entity
constraints: A28, A31, A39, A56
predicates: none
links:
  - BCSOR:103 BCSO:0306 | is about: a potential landscape is a scalar function defined over a declared state space
  - BCSOR:101 BCSO:0303 | derived from: a landscape is derived from a dynamical model whose flow is (or is dominated by) the negative gradient dx/dt = −∇V(x)
  - BCSOR:118 BCSO:0500 | has member: the local minima of the landscape are the stable point attractors of the dynamics
  - BCSOR:118 BCSO:0501 | has member: each minimum has a basin of attraction bounded by ridges and saddles
  - BCSOR:118 BCSO:0285 | has member: saddles and ridges are the tipping points over which a perturbation carries the state into another basin
  - BCSOR:066 BCSO:0213 | has boundary condition: a single scalar potential exists only for gradient (curl-free) dynamics; non-equilibrium systems add a rotational flux term
  - BCSOR:064 BCSO:0216 | maps to: Waddington's epigenetic landscape and clinical "resilience landscapes" are heuristic uses unless a potential is derived from a model
---
# BCSO:0867 Potential landscape

## 1. Identity
ID BCSO:0867, label Potential landscape, module M28 Physical, Chemical & Information Foundations, release parent Information content entity (upper level), tier 2.
Release definition (RC-3.0 draft): "A scalar function over state space whose gradients drive or bias dynamics, with minima corresponding to stable states and saddles to transition barriers."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information artifact: a mathematical function belonging to a model, not a physical object. Parent Information content entity fits. A physical potential energy surface is a property of a physical system; the landscape is its representation over a chosen state space. [authoring judgment]

## 3. Scope and distinctions
An instance names the state space, the function V(x), how it was obtained (physical potential, derived from a gradient model, quasi-potential estimated from stationary distribution), the minima, saddles and barrier heights, and the noise level against which barriers are compared. A protein free-energy landscape over conformations, the energy function of a Hopfield network, a quasi-potential of a bistable gene circuit, and a loss landscape in training are instances.
- Attractor BCSO:0500 and Basin of attraction BCSO:0501 (Tier 1, M18): features of dynamics; a landscape represents them as minima and their catchments, but attractors exist (limit cycles) where no potential does.
- State space BCSO:0306 (Tier 1): the domain of the landscape.
- Tipping point BCSO:0285 and Regime shift BCSO:0287: a threshold and a transition; in a landscape picture, a saddle and a crossing.
- Driving force BCSO:0862: the negative gradient of a potential in physical or state space.
- Free energy BCSO:0865: a free-energy landscape is one kind of potential landscape; a fitness landscape is another, with no energy meaning.
- Dynamical model BCSO:0303 (Tier 1): the model from which the landscape is derived; a landscape is a summary of a model, not a replacement.

## 4. Necessary conditions
- A declared state space.
- A scalar function on it.
- A declared relation to dynamics: the flow is the negative gradient, or the function is a quasi-potential (−ln of the stationary density) with a stated rotational remainder.

## 5. Required attributes
- `state_space_ref`, `function` (closed form or numeric grid), `derivation` (physical potential, gradient model, quasi-potential, heuristic), `minima[]` with depths, `saddles[]` with barrier heights ΔV, `noise_intensity` D (for escape rates), `rotational_component` (zero for gradient systems), `validity_range`, `units` of V.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0306 State space.
- derived from (BCSOR:101) BCSO:0303 Dynamical model.
- has member (BCSOR:118) BCSO:0500 Attractor: minima.
- has member (BCSOR:118) BCSO:0501 Basin of attraction.
- has member (BCSOR:118) BCSO:0285 Tipping point: saddles and ridges.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: gradient dynamics only.
- maps to (BCSOR:064) BCSO:0216 Analogy: heuristic landscapes.
- Incoming: Driving force BCSO:0862 is derived from a potential landscape.

## 7. Domain profile bindings
Not warranted: a potential landscape is a model artifact with no clinical terminology code; physical potential energy surfaces are described in chemistry formats outside this release.

## 8. Physiological exemplar
Protein folding: a funnel-shaped free-energy landscape over conformations explains how proteins reach their native state quickly and why misfolded states can be kinetically trapped in local minima [S1, high]. Cell fate: Waddington drew development as a ball rolling down a branching landscape; bistable gene circuits have quasi-potentials whose minima are cell states [S2, high] [S3, moderate]. Clinical persistence: a stable pathological state (persistent atrial fibrillation, chronic pain) can be described heuristically as a deep minimum with a high barrier to recovery; this is TM0 unless a model is fitted. [authoring judgment]

## 9. Failure and pathophysiology
Landscapes do not fail; reasoning with them fails when a landscape is drawn for non-gradient dynamics (oscillators, flux-driven non-equilibrium systems, where the rotational flux carries real dynamics), when barrier heights are guessed, or when a metaphorical landscape is read as a model [S3, moderate] [authoring judgment]. Loss of resilience appears as a shallowing basin, with critical slowing down before a tipping point. [S4, moderate]

## 10. Observables and measurement
Landscapes are inferred: from physical potential calculations, from fitted gradient models, or from the stationary distribution P_ss(x) of observed states as quasi-potential U(x) = −ln P_ss(x) [S3, moderate]. Barrier heights can be estimated from transition rates (Kramers) and noise [S5, high]. Recovery rate after small perturbations estimates local basin curvature. [S4, moderate]

## 11. Temporal behaviour
Relaxation within a basin follows the local curvature (time constant 1/V''(x*) for overdamped gradient flow); escape over a barrier ΔV with noise intensity D occurs at a rate proportional to exp(−ΔV/D), so mean residence times grow exponentially with barrier height [S5, high]. Landscapes themselves change when parameters change (bifurcation), which is how basins disappear. [S4, moderate]

## 12. Clinical reasoning use
Question: how stable is the current state, what barrier separates it from recovery or collapse, and is a perturbation large enough to cross it? It supports reasoning about why some interventions need to be large or sustained (cardioversion, induction therapy) and why systems near tipping points recover slowly. Ignoring the class's boundary condition leads to drawing landscapes for systems that have none. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a landscape is a modelling summary; interventions act on the physical system and are recorded with their mechanisms, while the landscape at most represents their effect as a change in barrier or basin.

## 14. Non-biological realization
Loss landscapes in neural network training (gradient descent on L(θ)), the energy function of Hopfield networks whose minima are stored memories, and energy-based models [S6, high] [authoring judgment]. Mapping kind: identity/reuse for Hopfield and gradient systems (the same mathematics); for loss landscapes structural, since stochastic gradient descent is not physical diffusion; heuristic for Waddington and resilience metaphors, TM0.

## 15. Mathematical representation
Gradient system: dx/dt = −∇V(x); V is a Lyapunov function, dV/dt = −|∇V|² ≤ 0 [S7, high]. Stable states: ∇V = 0 with positive definite Hessian; saddles: ∇V = 0 with one negative eigenvalue [S7, high]. With noise: dx = −∇V dt + √(2D) dW, stationary density P_ss ∝ exp(−V/D) [S5, high]. Kramers escape rate (overdamped, one dimension): k ≈ (√(V''(a)|V''(b)|)/2π)·exp(−ΔV/D) [S5, high]. Non-gradient: F(x) = −∇U(x) + F_rot(x) with quasi-potential U = −ln P_ss and rotational flux F_rot [S3, moderate]. Hopfield energy: E = −½ Σ_ij w_ij s_i s_j + Σ_i θ_i s_i, non-increasing under asynchronous updates with symmetric weights [S6, high].

## 16. Parameters and ranges
- escape rate dependence on barrier height and noise | k_esc | ∝ exp(−ΔV/D) | 1/time | [S5, high]
- quasi-potential from stationary density | U(x) | −ln P_ss(x) | dimensionless | [S3, moderate]

## 17. Computational realization
A `PotentialLandscape` artifact `{state_space_ref, V or grid, derivation, minima[], saddles[], barriers[], noise_intensity, rotational_component, validity_range}`. RT07 (reasoning engine) computes barrier heights and expected residence times from a derived landscape; RT05 (semantic validator) refuses a landscape for a model with a declared rotational component unless it is labelled quasi-potential, and refuses heuristic landscapes as decision inputs above TM0 (A28); RT11 (monitor) tracks recovery rate as an indicator of basin shallowing (A56). [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Potential landscape in its source basis; regime and resilience reasoning built on it informs profile viability envelopes rather than entering predicates as an argument.

## 19. Executable check
`check_landscape(L)` refuses a landscape with no state space or derivation, refuses use of a single scalar potential for a model with periodic attractors or non-zero curl without a declared rotational term, and refuses barrier heights used for escape-time predictions without a declared noise intensity.

## 20. Falsifier
If the observed dynamics in a declared gradient system moved uphill in V (dV/dt > 0 without external input beyond noise), or residence times did not scale with exp(ΔV/D) as barriers changed, the landscape is not the system's potential and the record's model is wrong.

## 21. Competency questions
- How deep is the current basin, and how large a perturbation is needed to leave it?
- Does this system admit a potential at all, or does it have a rotational component?
- Is recovery slowing, suggesting the basin is shallowing before a tipping point?

## 22. Axiom bindings
- A28 Typed mapping: heuristic landscapes declare mapping kind and stay at TM0.
- A31 Boundary-condition obligation: the gradient-dynamics condition is stated.
- A39 Model-error allowance: a landscape is a model summary with declared inadequacy (rotational remainder).
- A56 Regime awareness: landscapes with several basins do not assume reversibility.

## 23. Source register
- S1: Dill KA and MacCallum JL, 2012, The protein-folding problem, 50 years on, Science 338(6110):1042 to 1046.
- S2: Waddington CH, 1957, The Strategy of the Genes, George Allen and Unwin.
- S3: Wang J, Xu L and Wang E, 2008, Potential landscape and flux framework of nonequilibrium networks: robustness, dissipation, and coherence of biochemical oscillations, Proceedings of the National Academy of Sciences USA 105(34):12271 to 12276.
- S4: Scheffer M, Bascompte J, Brock WA et al., 2009, Early-warning signals for critical transitions, Nature 461(7260):53 to 59.
- S5: Kramers HA, 1940, Brownian motion in a field of force and the diffusion model of chemical reactions, Physica 7(4):284 to 304.
- S6: Hopfield JJ, 1982, Neural networks and physical systems with emergent collective computational abilities, Proceedings of the National Academy of Sciences USA 79(8):2554 to 2558.
- S7: Strogatz SH, 2015, Nonlinear Dynamics and Chaos, 2nd edition, Westview Press; chapters on gradient systems and Lyapunov functions; page to confirm.

## 24. Known gaps and limitations
Release finding: the definition says gradients "drive or bias dynamics", which covers non-gradient systems only loosely; the record requires a declared rotational component for them. Parent Information content entity is right for the model artifact; a physical potential energy surface is a property of matter and would need a quality class. Wanted link: Activation barrier BCSO:0871 (Tier 3), its child, for barrier heights. Wanted relation: "has minimum / has saddle" with a value; BCSOR:118 has member is the nearest fit and does not carry depth.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
