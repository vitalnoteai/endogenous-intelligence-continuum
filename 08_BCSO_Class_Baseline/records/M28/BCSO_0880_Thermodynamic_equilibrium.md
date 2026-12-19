---
id: BCSO:0880
label: Thermodynamic equilibrium
module: M28
parent: BCSO:0307
constraints: A31, A34, A43, A56
predicates: none
links:
  - BCSOR:103 BCSO:0865 | is about: at equilibrium the free energy of the system is at its minimum for the given conditions, so ΔG = 0 for every allowed process
  - BCSOR:101 BCSO:0516 | derivation of: binding affinity is an equilibrium constant, K_D = k_off/k_on, defined by detailed balance between association and dissociation
  - BCSOR:103 BCSO:0862 | is about: equilibrium is the state in which every driving force (gradient of pressure, concentration, electrical or chemical potential) has vanished
  - BCSOR:067 BCSO:0212 | has counterexample: a living cell at a steady state is not at equilibrium; it holds constant gradients by continuous dissipation, which is why constancy alone does not establish equilibrium
  - BCSOR:111 BCSO:0013 | inhibits: reaching thermodynamic equilibrium defeats function, because no work can be extracted and no gradient remains to carry transport or signalling
  - BCSOR:066 BCSO:0213 | has boundary condition: equilibrium is a limit concept defined for a declared system, boundary and set of allowed processes; local or partial equilibrium can hold for fast subprocesses while the whole system is far from it
---
# BCSO:0880 Thermodynamic equilibrium

## 1. Identity
ID BCSO:0880, label Thermodynamic equilibrium, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0307 Steady state, tier 3.
Release definition (RC-3.0 draft): "A steady state with zero net flux of every conserved quantity and no net free-energy dissipation, satisfying detailed balance."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A system state: the limiting state in which all net fluxes and driving forces vanish. Parent Steady state BCSO:0307 fits as the genus (time-invariant variables), with the differentiae that distinguish equilibrium from the dissipative steady states that living systems occupy. [authoring judgment]

## 3. Scope and distinctions
An instance names the system and its boundary, the conditions (temperature, pressure, composition), which equilibria hold (thermal, mechanical, chemical, electrochemical), and the allowed processes. A sealed reaction vessel after the reaction has run to completion, a ligand-receptor binding mixture at steady occupancy in vitro, and a saturated salt solution with excess solid are instances; a resting cell, an organism and a flowing circulation are not.
Confusable classes:
- Steady state BCSO:0307: the parent; includes non-equilibrium steady states with constant nonzero flux (a maintained ion gradient, a constant infusion with constant clearance). Constancy is necessary but not sufficient for equilibrium.
- Dissipation BCSO:0875: the process whose absence defines equilibrium.
- Homeostatic regulation BCSO:0039: active maintenance of a variable; it holds the system away from equilibrium.
- Baseline state BCSO:0462: an individual's pre-intervention reference state, a clinical, not thermodynamic, notion.
- Equilibrium in the pharmacological sense (binding equilibrium, distribution equilibrium): a local chemical equilibrium of one fast process within a system far from global equilibrium; an instance only for the declared subsystem.
- Attractor BCSO:0500 and Fixed point BCSO:0504: dynamical notions; a fixed point need not satisfy detailed balance.

## 4. Necessary conditions
- Time-invariant state variables (inherited from Steady state).
- Zero net flux of each conserved quantity across every internal and external surface.
- Zero net entropy production (no dissipation).
- Detailed balance: every elementary process and its reverse proceed at equal rates, so no cycles carry net flux.
- Remove any one and the state is a non-equilibrium steady state, not an equilibrium.

## 5. Required attributes
- `system_ref`, `boundary`, `conditions` (T, p, composition), `equilibria_held` (thermal, mechanical, chemical, electrochemical), `allowed_processes`, `equilibrium_constants` with units (A43), `scope` (global or local/partial), `evidence_for_zero_flux` (not merely constancy).

## 6. Connections
- is_a BCSO:0307 Steady state (release parent).
- is about (BCSOR:103) BCSO:0865 Free energy: minimized at equilibrium.
- derivation of (BCSOR:101) BCSO:0516 Affinity: K_D from detailed balance.
- is about (BCSOR:103) BCSO:0862 Driving force: all vanish.
- has counterexample (BCSOR:067) BCSO:0212 Counterexample: the living steady state.
- inhibits (BCSOR:111) BCSO:0013 Function: no work, no gradients.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: declared system, boundary and allowed processes; local equilibrium.
- Incoming: Dissipation BCSO:0875 violates the zero-flux and detailed-balance conditions.

## 7. Domain profile bindings
Not warranted: thermodynamic equilibrium is a domain-neutral physical state concept; no clinical terminology codes it, and chemical equilibrium constants are identified per reaction in chemistry resources.

## 8. Physiological exemplar
Life is a non-equilibrium steady state, and the contrast is the point of the class: the resting neuron holds Na⁺, K⁺ and Ca²⁺ far from electrochemical equilibrium, paying for it by continuous Na⁺/K⁺-ATPase activity; at 37 °C the Nernst potential for a tenfold concentration ratio of a monovalent ion is about 61.5 mV, and the resting membrane potential sits near the K⁺ equilibrium potential of roughly −90 mV but not at it, because other conductances carry net current [S1, high] [S2, high] [authoring judgment]. Death is the approach to equilibrium: when ATP supply stops, pumps fail, gradients collapse toward equality and the cell swells and depolarizes [S1, high]. Local equilibrium does apply usefully within living systems: ligand-receptor binding reaches an occupancy equilibrium in which K_D = k_off/k_on, and blood gas partial pressures equilibrate across the alveolar membrane in well-perfused alveoli [S3, high] [S1, high].

## 9. Failure and pathophysiology
Reasoning failures: calling a constant physiological variable "at equilibrium" when it is a maintained non-equilibrium steady state, which hides the energy cost and the speed of collapse when supply stops; using equilibrium binding constants during rapid concentration changes, where the binding has not equilibrated (a problem for short half-life agents and for receptors with long residence times) [S3, moderate] [authoring judgment]; assuming detailed balance for a system driven by ATP-consuming cycles (kinetic proofreading, active transport), where it does not hold [S4, high].

## 10. Observables and measurement
Equilibrium cannot be confirmed by constancy alone; it requires showing zero net flux, for example no net heat flow, no net current and no net chemical conversion, or confirming that the free energy change of every allowed process is zero [S5, high]. Equilibrium constants are measured by composition at equilibrium (K), by binding assays at steady occupancy (K_D), or by the ratio of forward and reverse rate constants when both are measured [S3, high] [S5, high].

## 11. Temporal behaviour
Approach to equilibrium is exponential in the simplest relaxation (time constant set by the rate constants); living systems never complete it while they are alive. Time to approach local binding equilibrium is set by k_off (a residence time of 1/k_off), which matters when concentrations change faster than that [S3, moderate] [S5, high].

## 12. Clinical reasoning use
Question: is this constancy maintained at a cost, or is it a true equilibrium? The distinction separates a compensated patient (constant blood pressure paid for by vasoconstriction and tachycardia, with reserve being consumed) from a patient who needs nothing, and separates binding equilibria that can be assumed from those that cannot during fast titration. Ignoring it makes a maintained state look free. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: thermodynamic equilibrium is a limiting state, not a target of therapy; interventions act by changing driving forces, rate constants or supply, which are recorded at Driving force BCSO:0862, Rate law BCSO:0877 and Dissipation BCSO:0875.

## 14. Non-biological realization
Detailed balance in Markov chain Monte Carlo samplers: a sampler is constructed so that its stationary distribution satisfies π_i·P_ij = π_j·P_ji, the same condition that defines equilibrium in physical systems; samplers that break detailed balance (non-reversible chains) are deliberately out of equilibrium [S6, high] [S7, moderate]. Mapping kind: identity/reuse for physical and chemical equilibria outside biology; structural for detailed balance in samplers, where the condition is the same mathematical relation on a probability flow but carries no thermodynamics, TM1.

## 15. Mathematical representation
Equilibrium condition for a chemical reaction: ΔG = ΔG° + R·T·ln Q = 0, so Q = K and ΔG° = −R·T·ln K [S5, high]. Binding: K_D = k_off/k_on; fractional occupancy at equilibrium f = C/(K_D + C) [S3, high]. Detailed balance in a Markov model: π_i·P_ij = π_j·P_ji for all i, j, which implies the stationary distribution π but is stronger than stationarity (π = π·P) [S6, high]. Nernst equilibrium potential: E_ion = (R·T/(z·F))·ln([ion]_out/[ion]_in), about 61.5 mV per decade for z = 1 at 310 K [S1, high] [S5, high]. Entropy production at equilibrium: σ = 0; every flux J_i = 0 and every force X_i = 0 [S8, high].

## 16. Parameters and ranges
- Nernst slope for a monovalent ion at 310 K | S_Nernst_310 | about 61.5 | mV per decade | [authoring judgment]
- dissociation constant from rate constants | K_D_ratio | k_off/k_on | concentration | [S3, high]
- resting membrane potential of a typical mammalian neuron | V_rest | about −70 to −90 | mV | [S1, high]
- standard free energy from an equilibrium constant | dG0_K | −R·T·ln K | kJ/mol | [S5, high]

## 17. Computational realization
An `EquilibriumAssertion` `{system_ref, boundary, conditions, equilibria_held, scope, constants, evidence_for_zero_flux}`. RT05 (semantic validator) refuses an equilibrium assertion supported only by constancy of state variables, and refuses detailed balance for a model containing an ATP-driven or otherwise driven cycle; RT07 (reasoning engine) uses equilibrium constants only within their declared local scope and switches to kinetic (rate-law) treatment when concentrations change faster than the relaxation time; RT04 (type and unit checker) keeps K (dimensionless or concentration-based by stoichiometry), K_D (concentration) and potentials (mV) distinct. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Thermodynamic equilibrium in its source basis; the compensated-versus-free distinction it supports is expressed through P002 Compensated and reserve classes, not through this class as an argument.

## 19. Executable check
`check_equilibrium(e)` refuses an assertion of equilibrium with no evidence of zero net flux (constancy alone), an assertion for a system with a declared continuous energy input, detailed balance in a model whose cycle has nonzero net flux, and the use of an equilibrium constant when the declared concentration change rate exceeds the relaxation rate of that process.

## 20. Falsifier
If a system declared at thermodynamic equilibrium were shown to carry a net flux of any conserved quantity, to produce entropy, or to run a cycle in a preferred direction, the assertion would be false; conversely, if a living cell were shown to hold its gradients with no free-energy input, the record's contrast between equilibrium and the living steady state would be wrong.

## 21. Competency questions
- Is this constant value a true equilibrium or a maintained non-equilibrium steady state, and what does maintaining it cost?
- Has this binding reached equilibrium on the time scale of the concentration changes in question?
- Does this kinetic model satisfy detailed balance, and should it?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the system, boundary, allowed processes and local-versus-global scope are declared.
- A34 Semantic determinacy: which equilibria are claimed (thermal, chemical, electrochemical) is explicit.
- A43 Unit compatibility: K, K_D and equilibrium potentials carry their own units.
- A56 Regime awareness: equilibrium and non-equilibrium steady states are different regimes with different dynamics.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on membrane potentials, transport and gas exchange; chapter/page to confirm.
- S2: Kandel ER, Koester JD, Mack SH and Siegelbaum SA (eds), 2021, Principles of Neural Science, 6th edition, McGraw-Hill; chapters on ion channels and membrane potential; chapter/page to confirm.
- S3: Kenakin T, 2018, A Pharmacology Primer: Techniques for More Effective and Strategic Drug Discovery, 5th edition, Academic Press; chapters on drug-receptor binding and kinetics; page to confirm.
- S4: Hopfield JJ, 1974, Kinetic proofreading: a new mechanism for reducing errors in biosynthetic processes requiring high specificity, Proceedings of the National Academy of Sciences USA 71(10):4135 to 4139.
- S5: Atkins P, de Paula J and Keeler J, 2018, Atkins' Physical Chemistry, 11th edition, Oxford University Press; chapters on chemical equilibrium and electrochemistry; page to confirm.
- S6: Metropolis N, Rosenbluth AW, Rosenbluth MN, Teller AH and Teller E, 1953, Equation of state calculations by fast computing machines, Journal of Chemical Physics 21(6):1087 to 1092.
- S7: Hastings WK, 1970, Monte Carlo sampling methods using Markov chains and their applications, Biometrika 57(1):97 to 109.
- S8: Onsager L, 1931, Reciprocal relations in irreversible processes I, Physical Review 37(4):405 to 426.

## 24. Known gaps and limitations
Release finding: the definition makes equilibrium a kind of steady state, which is right, but the three differentiae (zero flux, no dissipation, detailed balance) are not independent: for a system with a well-defined dynamics, detailed balance implies zero net cycle flux and zero entropy production, so the definition is partly redundant. The release gives no class for "non-equilibrium steady state", which is the state living systems actually occupy and the one the contrast needs; Steady state BCSO:0307 covers both, so the distinction rests on this record's field 3 rather than on the registry. BCSOR:111 inhibits is used for "reaching equilibrium defeats function", which is a limit statement rather than a mechanism of impedance; a relation "incompatible with" would fit better. The resting potential range in field 16 is a textbook range across cell types, not a single value.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 3. CM0: coherent specification only, not independently reviewed or tested.
