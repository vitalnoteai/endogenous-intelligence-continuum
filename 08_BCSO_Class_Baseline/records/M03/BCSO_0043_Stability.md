---
id: BCSO:0043
label: Stability
module: M03
parent: System quality
constraints: A56, A31
predicates: none
links:
  - BCSOR:019 BCSO:0061 | perturbed by: stability is defined by response to perturbation
  - BCSOR:066 BCSO:0020 | has boundary condition: stability is judged relative to an admissible region
  - BCSOR:027 BCSO:0227 | moderated by: loop delay reduces stability
---
# BCSO:0043 Stability

## 1. Identity
ID BCSO:0043, label Stability, module M03 Regulation & Control, RC-3.0 parent System quality.
RC-3.0 definition: "Property describing whether system trajectories remain bounded or return toward an admissible region following perturbation under stated conditions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A system quality concerning dynamics after perturbation. Parent "System quality" is upper level. [authoring judgment]

## 3. Scope and distinctions
- Robustness BCSO:0044: preserving function across a class of perturbations; stability is about trajectories returning or staying bounded.
- Resilience BCSO:0077: recovery capacity, often including reorganization.
- Viability envelope BCSO:0020: a region; stability is whether trajectories stay in or return to it.

## 4. Necessary conditions
- A perturbation class and stated conditions.
- An admissible region.
- A claim that trajectories stay bounded or return.

## 5. Required attributes
- `admissible_region`, `perturbation_class`, `conditions`, `kind` (local, global, bounded-input bounded-output), `margin`.

## 6. Connections
- is_a System quality (release parent, upper level).
- perturbed by (BCSOR:019) BCSO:0061 Perturbation: a small additional blood loss.
- has boundary condition (BCSOR:066) BCSO:0020 Viability envelope: stability is assessed relative to it.
- moderated by (BCSOR:027) BCSO:0227 Latency: longer loop delays reduce stability margin.

## 7. Domain profile bindings
Not warranted: Stability is a neutral dynamical property with no clinical code.

## 8. Physiological exemplar
Early in haemorrhage, pressure is stable: a small further loss produces a dip that the baroreflex corrects within tens of seconds [S1, high]. Near the phase II threshold, the same small loss can trigger an abrupt fall, a loss of stability rather than a loss of level [S2, high].

## 9. Failure and pathophysiology
Instability appears as oscillation (exaggerated Mayer waves with delayed loops) or runaway (positive feedback in late shock) [S3, moderate] [S1, high].

## 10. Observables and measurement
Observed through response to small perturbations: passive leg raise or fluid challenge responses, or spontaneous variability in pressure and heart rate; reduced heart rate variability has been reported with progressive central hypovolaemia [S4, moderate].

## 11. Temporal behaviour
Stability can be lost abruptly near thresholds even when levels changed little beforehand. [authoring judgment]

## 12. Clinical reasoning use
Ask "if this patient bleeds a little more, what happens?" A stable compensated patient dips and recovers; one near the edge falls. A fluid or leg-raise challenge probes this. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: stability is an emergent dynamic property; interventions change volume, gain or delay, recorded with those classes, and none targets stability directly.

## 14. Non-biological realization
Small-signal and transient stability in power systems [S5, high]. Mapping kind: control; TM0 for physiological transfer.

## 15. Mathematical representation
Lyapunov stability of an equilibrium x*: for every ε there is δ such that |x(0) − x*| < δ implies |x(t) − x*| < ε; asymptotic if x(t) → x*. Linear test: all eigenvalues of the Jacobian at x* have negative real part [S6, high].

## 16. Parameters and ranges
- real part of dominant eigenvalue at operating point (stable if negative) | Re(λ_max) | below 0 | 1/s | [S6, high]

## 17. Computational realization
A computed property of a model at an operating point (RT07 adapters return eigenvalues or simulated responses as evidence). RT05 refuses a stability claim without stated conditions and perturbation class (A31) and refuses to extend a local stability result across a regime boundary (A56). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Stability, though P009 Recovered includes stability-related sustainability terms through the M10 classes.

## 19. Executable check
`stability(model, x_star, perturbation_class)` refuses without stated conditions and refuses global claims from a local linearization.

## 20. Falsifier
If trajectories from small perturbations within the declared class fail to return or stay bounded, the stability claim is false under those conditions.

## 21. Competency questions
- Will a small further disturbance be corrected or amplified?
- Is the patient's stability margin shrinking?

## 22. Axiom bindings
- A56 Regime awareness: stability near tipping points is not extrapolated.
- A31 Boundary-condition obligation: stability claims state their conditions.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; regulation of arterial pressure and circulatory shock (chapter/page not verified); verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S3: Julien C, 2006, The enigma of Mayer waves: facts and models, Cardiovascular Research 70(1).
- S4: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11, 1531 to 1574, doi:10.1002/cphy.c200016; verified 2026-12-18.
- S5: Kundur P, 1994, Power System Stability and Control, McGraw-Hill.
- S6: Strogatz SH, 2015, Nonlinear Dynamics and Chaos, 2nd edition, Westview Press.

## 24. Known gaps and limitations
Stability of physiological loops is rarely computed from validated models; most clinical stability judgments are probes, not proofs.
Source check 2026-12-18: Convertino et al. 2021 corrected from issue 11(1) to 11(2), pages 1531 to 1574, DOI added.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
