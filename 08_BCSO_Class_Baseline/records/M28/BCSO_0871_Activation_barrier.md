---
id: BCSO:0871
label: Activation barrier
module: M28
parent: BCSO:0867
constraints: A31, A34, A43, A56
predicates: none
links:
  - BCSOR:101 BCSO:0877 | derivation of: the rate constant of an activated step is computed from its barrier, k = A·exp(−E_a/RT) (Arrhenius) or k = (k_B·T/h)·exp(−ΔG‡/RT) (Eyring)
  - BCSOR:121 BCSO:0857 | modulated by: a catalyst lowers the effective barrier of the transformation it accelerates, raising forward and reverse rates by the same factor
  - BCSOR:103 BCSO:0501 | is about: the barrier height of a basin is the potential difference between its minimum and its lowest saddle, which sets the mean escape time
  - BCSOR:103 BCSO:0285 | is about: the saddle or ridge over which the barrier is measured is the tipping point between two stable states
  - BCSOR:025 BCSO:0226 | a high barrier between a pathological and a normal stable state contributes to the persistence of the pathological state after its trigger has gone
  - BCSOR:066 BCSO:0213 | has boundary condition: the exponential rate laws hold only when the barrier is large relative to the thermal or noise energy (ΔG‡ well above RT) and the system equilibrates within each well
  - BCSOR:079 BCSO:0242 | an activation barrier carries a unit: kJ/mol (chemical), J or k_B·T units (single system), or a dimensionless cost (optimization)
---
# BCSO:0871 Activation barrier

## 1. Identity
ID BCSO:0871, label Activation barrier, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0867 Potential landscape, tier 3.
Release definition (RC-3.0 draft): "The minimum increase in potential, free energy or cost that must be overcome for a transition between two stable states."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quantity read off a landscape: the height of the lowest saddle on any path between two minima, measured from the starting minimum. It is not itself a scalar function over state space, so the release parent Potential landscape BCSO:0867 fits only loosely: a barrier is a feature of (derived from) a landscape, not a kind of landscape. The record treats it as an information content entity derived from a landscape, carrying a quantity and unit (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the landscape (free-energy surface, potential, cost function), the two stable states, the direction of the transition (barriers are asymmetric: ΔG‡_forward − ΔG‡_reverse = ΔG° of the transition), the value and unit, and the conditions (temperature, noise intensity). The activation free energy of an enzyme-catalysed step, the energy barrier that keeps a bistable switch in its current state, and the cost increase a local search must accept to leave a local minimum are instances.
Confusable classes:
- Potential landscape BCSO:0867: the whole function; the barrier is one derived number per pair of minima and direction.
- Tipping point BCSO:0285: the boundary (saddle or ridge) itself; the barrier is the height difference to reach it.
- Free energy BCSO:0865: a state function; the barrier is a difference between a transition state and a minimum, not a difference between end states (ΔG° sets the direction and equilibrium, ΔG‡ the rate).
- Driving force BCSO:0862: a gradient that pushes the state; a barrier is a hump that opposes it.
- Threshold-type classes such as Decision threshold BCSO:0130: a declared criterion; a barrier is a property of dynamics.
- Excitability BCSO:0503: a threshold for a large excursion from a single stable state; an activation barrier separates two stable states.

## 4. Necessary conditions
- At least two stable states (local minima) on a declared landscape.
- A transition path between them whose highest point lies above the starting minimum.
- A declared direction (from which state to which).
- Remove the second stable state, or the hump between them, and there is no barrier, only relaxation down a gradient.

## 5. Required attributes
- `landscape_ref`, `from_state`, `to_state`, `barrier_value` with `unit` (kJ/mol, J, k_B·T, cost units; A43), `kind` (enthalpic E_a, free energy ΔG‡, potential ΔU, cost), `conditions` (temperature or noise intensity D), `estimation_method` (Arrhenius fit, computed surface, inferred from escape times), `scale` (molecule, cell, organism; A53 via A56 regime context).

## 6. Connections
- is_a BCSO:0867 Potential landscape (release parent; loose fit, see field 2).
- derivation of (BCSOR:101) BCSO:0877 Rate law: Arrhenius and Eyring rate constants.
- modulated by (BCSOR:121) BCSO:0857 Catalysis: a catalyst lowers the barrier.
- is about (BCSOR:103) BCSO:0501 Basin of attraction: basin depth to the lowest saddle.
- is about (BCSOR:103) BCSO:0285 Tipping point: the saddle the barrier is measured to.
- contributes to (BCSOR:025) BCSO:0226 Persistence: high barriers make states persist.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: ΔG‡ well above RT, local equilibration.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- Related, not linked: Hysteresis BCSO:0286 and Regime shift BCSO:0287 arise when a parameter change removes or lowers a barrier.

## 7. Domain profile bindings
Not warranted: activation barrier is a domain-neutral physical and computational quantity; no clinical or laboratory terminology codes it, and individual reactions carry their own identifiers in chemistry profiles.

## 8. Physiological exemplar
Temperature dependence of physiological rates: most enzyme-catalysed and membrane processes have a Q10 of about 2 to 3 [S1, high]; read through the Arrhenius equation between 27 °C and 37 °C, Q10 = 2 corresponds to an apparent activation energy of about 54 kJ/mol and Q10 = 3 to about 85 kJ/mol [S2, high] [authoring judgment]. This is one reason hypothermia slows drug metabolism and coagulation enzyme activity in the injured patient [S1, moderate]. Catalysis lowers barriers: at 37 °C each 5.9 kJ/mol of barrier lowering raises a rate tenfold, and enzymes such as carbonic anhydrase reach rate enhancements of many orders of magnitude [S2, high] [authoring judgment]. Bistable cellular switches (for example the cell-cycle and differentiation switches) persist in a state because noise rarely carries them over the barrier; the landscape reading is a model, not a measurement [S3, moderate].

## 9. Failure and pathophysiology
Pathological persistence: a disease state that sits in its own basin persists after the trigger is removed because the barrier back to the normal state is high (sustained arrhythmia, chronic pain states, treatment-refractory states BCSO:0441 in landscape models); interventions then need a large enough kick, or a parameter change that lowers the barrier, not just removal of the cause [S3, low] [authoring judgment]. Reasoning failures: reading an Arrhenius fit over a narrow temperature range as a molecular barrier; treating the barrier as symmetric; using exponential escape formulas when the barrier is only a few RT high, where they fail [S4, high].

## 10. Observables and measurement
Chemical: measure rate constants at several temperatures and fit ln k against 1/T (slope −E_a/R) or ln(k/T) against 1/T (Eyring, giving ΔH‡ and ΔS‡) [S2, high]. Physiological: Q10 of a rate across a temperature range [S1, high]. Stochastic systems: mean first-passage time between states as a function of noise intensity gives the barrier through Kramers' law [S4, high]. Computed: transition-state search on a model energy surface. [authoring judgment]

## 11. Temporal behaviour
The barrier sets the time scale of the transition exponentially: the mean waiting time grows as exp(ΔG‡/RT) (or exp(ΔU/D) in a noisy system), so small changes in barrier height change dwell times by orders of magnitude [S4, high] [S5, high]. Barriers themselves change on slower time scales when parameters drift (enzyme amount, temperature, disease progression); a barrier shrinking toward zero shows critical slowing down BCSO:0502 before the state is lost [S3, moderate].

## 12. Clinical reasoning use
Question: why does this state persist, and what would it take to move the system out of it? The barrier explains why temperature, catalysts and enzyme inhibitors change rates exponentially, and, in landscape models of disease, why a pathological state can outlast its cause and why a large transient intervention (cardioversion of a sustained arrhythmia) may work where a small sustained one does not. Ignoring it leads to linear expectations of rate change and to stopping treatment once the trigger is gone. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no intervention acts on an activation barrier as such; drugs that change reaction barriers do so as catalysts or enzyme inhibitors, recorded at Catalysis BCSO:0857 and Inhibitor BCSO:0540, and landscape readings of disease are models.

## 14. Non-biological realization
In optimization and machine learning the barrier is the cost increase a search must accept to leave a local minimum; simulated annealing sets a temperature so that uphill moves of size ΔE are accepted with probability exp(−ΔE/T), mirroring Arrhenius escape [S6, high]. Chemical barriers in industrial chemistry are the same physical object as in biology. Mapping kind: identity/reuse for chemical and physical barriers; functional for cost barriers in stochastic optimization (the acceptance rule is designed to mimic Boltzmann statistics); heuristic for clinical "landscape" talk without a derived potential, TM0.

## 15. Mathematical representation
Landscape V(x) with minima x_a, x_b and saddle x_s on the minimum-energy path; barrier ΔV_ab = V(x_s) − V(x_a); asymmetry ΔV_ab − ΔV_ba = V(x_b) − V(x_a) [S4, high]. Arrhenius: k = A·exp(−E_a/(RT)) [S2, high]. Eyring (transition state theory): k = κ·(k_B·T/h)·exp(−ΔG‡/(RT)), ΔG‡ = ΔH‡ − T·ΔS‡ [S5, high] [S2, high]. Kramers (overdamped Brownian escape): k = (ω_a·ω_s/(2π·γ))·exp(−ΔU/(k_B·T)), valid for ΔU ≫ k_B·T [S4, high]. Q10 relation: E_a = R·T1·T2·ln(Q10)/10 for temperatures 10 K apart [S2, high]. Catalytic rate enhancement: k_cat/k_uncat = exp(ΔΔG‡/(RT)) [S2, high].

## 16. Parameters and ranges
- thermal energy per mole at 310 K | RT_310 | about 2.58 | kJ/mol | [authoring judgment]
- barrier lowering per tenfold rate increase at 310 K | ΔΔG‡_10 | about 5.94 | kJ/mol | [authoring judgment]
- Eyring prefactor at 310 K | kBT_h_310 | about 6.46 × 10¹² | s⁻¹ | [authoring judgment]
- Q10 of typical enzyme-catalysed physiological rates | Q10_enz | about 2 to 3 | dimensionless | [S1, high]
- apparent activation energy for Q10 = 2 between 300 and 310 K | Ea_Q10_2 | about 53.7 | kJ/mol | [authoring judgment]
- Arrhenius rate law | k_Arr | A·exp(−E_a/(RT)) | per time (order-dependent) | [S2, high]

## 17. Computational realization
An `ActivationBarrier` record `{landscape_ref, from_state, to_state, value, unit, kind, conditions, method}`. RT04 (type and unit checker) refuses kJ/mol, J per molecule and k_B·T units mixed without conversion; RT07 (reasoning engine) converts barriers to rate constants or mean dwell times and propagates temperature changes; RT05 (semantic validator) refuses a barrier with no declared direction or a barrier claimed for a system with a single stable state; RT11 (monitor) can watch for critical slowing down as an early sign that a barrier is collapsing (A56). [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Activation barrier in its source basis; barriers feed rate laws and dynamical models, which reach predicates only through the states and mechanisms they describe.

## 19. Executable check
`check_barrier(b)` refuses an instance without two declared stable states and a direction, a negative barrier, a unit inconsistent with the kind, or the use of an exponential escape formula when the barrier is below about 3 RT (or 3 k_B·T), where such formulas are not valid.

## 20. Falsifier
If a transition rate between two declared stable states were shown not to depend exponentially on temperature or noise intensity when the inferred barrier is many RT high, or if a catalyst were shown to change the equilibrium constant rather than only the barrier, the record's representation would be wrong.

## 21. Competency questions
- How much would a 4 °C fall in temperature slow this rate, given its activation energy?
- Why does this state persist after its trigger has gone, and what would move the system out of it?
- Is the transition time scale consistent with the claimed barrier height?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the large-barrier and local-equilibrium conditions for the rate formulas are stated.
- A34 Semantic determinacy: kind (E_a, ΔG‡, ΔU, cost), direction and conditions are declared.
- A43 Unit compatibility: kJ/mol, J and k_B·T units are not mixed.
- A56 Regime awareness: a barrier separates regimes; its collapse is a regime shift.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on body temperature regulation and metabolism; chapter/page to confirm.
- S2: Atkins P, de Paula J and Keeler J, 2018, Atkins' Physical Chemistry, 11th edition, Oxford University Press; chapters on reaction kinetics, the Arrhenius equation and transition state theory; page to confirm.
- S3: Strogatz SH, 2015, Nonlinear Dynamics and Chaos, 2nd edition, Westview Press; chapters on bifurcations and bistability; page to confirm.
- S4: Hänggi P, Talkner P and Borkovec M, 1990, Reaction-rate theory: fifty years after Kramers, Reviews of Modern Physics 62(2):251 to 341.
- S5: Eyring H, 1935, The activated complex in chemical reactions, Journal of Chemical Physics 3(2):107 to 115.
- S6: Kirkpatrick S, Gelatt CD and Vecchi MP, 1983, Optimization by simulated annealing, Science 220(4598):671 to 680.

## 24. Known gaps and limitations
Release finding: the parent Potential landscape BCSO:0867 is a scalar function over state space; an activation barrier is a number derived from such a function (a saddle height relative to a minimum), not a landscape itself. A better parent would be Quantity kind BCSO:0240, with BCSOR:101 derived from to the landscape. The definition's "minimum increase" is right (the lowest saddle over all paths) but should say the barrier is directional. Non-equilibrium systems with no single potential (rotational flux) need a quasi-potential; the record does not cover that case. The landscape reading of disease persistence (field 9) is graded low. Wanted relation: "separates / separated by" between a barrier and the two states it divides; BCSOR:103 is about is used for the basin and tipping point instead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 3. CM0: coherent specification only, not independently reviewed or tested.
