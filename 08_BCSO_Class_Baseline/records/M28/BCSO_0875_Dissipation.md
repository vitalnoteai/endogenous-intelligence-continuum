---
id: BCSO:0875
label: Dissipation
module: M28
parent: BCSO:0014
constraints: A06, A31, A43, A53
predicates: none
links:
  - BCSOR:015 BCSO:0324 | in cells, dissipation consumes the free energy of ATP hydrolysis, released as heat when pumps, motors and signalling cascades run
  - BCSOR:025 BCSO:0863 | dissipation contributes entropy to the surroundings: entropy production σ = Q/T ≥ 0 for heat Q released at temperature T
  - BCSOR:025 BCSO:0325 | the continuous dissipation needed to hold gradients and structures away from equilibrium is the physical basis of maintenance cost
  - BCSOR:002 BCSO:0039 | process of: homeostatic regulation keeps ion gradients, temperature and concentrations away from equilibrium only by continuously dissipating free energy
  - BCSOR:107 BCSO:0880 | a dissipating system violates the zero-flux and detailed-balance conditions that define thermodynamic equilibrium
  - BCSOR:066 BCSO:0213 | has boundary condition: the Landauer bound applies only to logically irreversible operations, and linear (Onsager) flux-force relations only near equilibrium
---
# BCSO:0875 Dissipation

## 1. Identity
ID BCSO:0875, label Dissipation, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0014 Process, tier 3.
Release definition (RC-3.0 draft): "Irreversible conversion of free energy into heat, accompanied by entropy production, required to sustain non-equilibrium processes."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process: the irreversible degradation of free energy into heat, with positive entropy production. Parent Process fits. The rate of dissipation (W) and the entropy production rate (W/K) are its quantities. [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the free-energy source, the rate (W, or J per operation), the temperature, and the non-equilibrium process it sustains. Na⁺/K⁺-ATPase activity holding membrane gradients, whole-body resting heat production, viscous losses of blood flow, kinetic proofreading in protein synthesis, and resistive heating in a computer chip are instances.
Confusable classes:
- Thermodynamic equilibrium BCSO:0880: zero net dissipation; the contrast class.
- Consumption BCSO:0055: use of a resource; dissipation is the thermodynamic fate of the free energy used.
- Free energy BCSO:0865: the quantity degraded; dissipation is the process.
- Maintenance cost BCSO:0325: the resource cost of keeping a system functioning, which dissipation explains physically but which is also counted in time, money or attention.
- Entropy BCSO:0863: the quantity produced; dissipation is the process that produces it.
- Damping in a mechanical or electrical oscillator: one case of dissipation (energy loss per cycle), relevant to Resonance BCSO:0878.

## 4. Necessary conditions
- A free-energy source (chemical, electrical, mechanical, gradient).
- Irreversible conversion of some of that free energy into heat at a stated temperature.
- Positive entropy production (σ > 0); a reversible process dissipates nothing.

## 5. Required attributes
- `system_ref`, `source` (ATP, gradient, electrical work), `rate` (W) or `energy_per_operation` (J), `temperature` (K), `entropy_production_rate` (W/K), `sustained_process_ref`, `scale` (molecule, cell, organ, organism; A53), `measurement_method` (calorimetry, indirect calorimetry from oxygen consumption, electrical power).

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- consumes (BCSOR:015) BCSO:0324 Energy currency: ATP.
- contributes to (BCSOR:025) BCSO:0863 Entropy: entropy production.
- contributes to (BCSOR:025) BCSO:0325 Maintenance cost.
- process of (BCSOR:002) BCSO:0039 Homeostatic regulation.
- violates (BCSOR:107) BCSO:0880 Thermodynamic equilibrium: zero net flux and detailed balance.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: Landauer and Onsager limits.

## 7. Domain profile bindings
Not warranted: dissipation is a domain-neutral thermodynamic process; resting energy expenditure is coded as a measurement in clinical profiles, but dissipation as such has no terminology code.

## 8. Physiological exemplar
Resting heat production: the basal metabolic rate of an average adult is about 65 to 70 kcal per hour [S1, moderate], about 80 W, nearly all of which ends up as heat that the body must lose to keep core temperature near 37 °C [S1, high] [authoring judgment]. In grey matter most of the energy budget goes to restoring ion gradients after action potentials and synaptic currents, through the Na⁺/K⁺-ATPase [S2, moderate]. Fidelity costs dissipation: kinetic proofreading lowers error rates in protein and DNA synthesis below the equilibrium discrimination limit by spending GTP or ATP [S3, high], and sensory adaptation in bacterial chemotaxis shows an energy-speed-accuracy trade-off [S4, moderate]. In haemorrhagic shock, falling oxygen delivery reduces aerobic ATP production and heat production, and with exposure and cold fluids the injured patient becomes hypothermic, which worsens coagulopathy [S5, moderate].

## 9. Failure and pathophysiology
When free-energy supply fails (ischaemia, shock), dissipation-dependent processes stop: ion pumps slow, gradients run down toward equilibrium, cells swell and depolarize [S1, high]. Excess dissipation: hyperthermia, malignant hyperthermia and thyroid storm raise heat production beyond the capacity to lose it [S1, moderate]. Reasoning failures: treating a living steady state as an equilibrium (it is a dissipative steady state); expecting fidelity, speed and low energy cost at once [S4, moderate] [authoring judgment].

## 10. Observables and measurement
Direct calorimetry (heat flow, W); indirect calorimetry from oxygen consumption and carbon dioxide production (resting energy expenditure, kcal/day or W) [S1, high]. Cellular: ATP turnover from oxygen consumption rate. Electrical devices: power drawn (W) and energy per operation (J). Entropy production rate = heat flow / temperature (W/K) [S6, high].

## 11. Temporal behaviour
Dissipation is continuous for as long as the non-equilibrium state is held; stopping supply lets gradients decay on time scales set by leak conductances (seconds to minutes for neuronal ion gradients under ischaemia) [S1, moderate]. Whole-body heat production follows metabolic rate, rising within minutes with shivering or exercise [S1, high].

## 12. Clinical reasoning use
Question: what does it cost, in free energy, to keep this state, and what happens when the supply stops? It links oxygen delivery and ATP supply to the maintenance of gradients, temperature and fidelity, and explains why hypothermia and gradient collapse follow shock. Ignoring it treats the normal state as passive rather than paid for. [authoring judgment]

## 13. Intervention and pharmacological evidence
Prevention of heat loss and active rewarming are part of standard initial trauma resuscitation because hypothermia worsens coagulopathy in haemorrhage [Evidence: guideline] [S5, moderate]. Dantrolene reduces the uncontrolled muscle heat production of malignant hyperthermia [Evidence: mechanistic] [S7, moderate].

## 14. Non-biological realization
Heat budget of processors; the Landauer bound of k_B·T·ln 2 per erased bit as the minimum dissipation of logically irreversible computation, verified experimentally [S8, high] [S9, high]. Mapping kind: identity/reuse (the same physical process in machines and organisms); the Landauer bound is identical in both, though real hardware and neurons dissipate many orders of magnitude more per operation. Analogies of "dissipation" to organizational effort are heuristic, TM0.

## 15. Mathematical representation
Second law for a process at temperature T: entropy production σ = ΔS_total ≥ 0; heat Q released to a reservoir at T produces entropy Q/T [S6, high]. Dissipated power from free-energy degradation: P_diss = −dG/dt at fixed T and p for an irreversible process [S6, high]. Near equilibrium (linear irreversible thermodynamics): σ = Σ_i J_i·X_i ≥ 0 with fluxes J_i = Σ_j L_ij·X_j and Onsager reciprocity L_ij = L_ji [S10, high]. Landauer: Q_erase ≥ k_B·T·ln 2 per bit [S8, high]. Viscous dissipation in laminar flow: P = ΔP·Q_flow = R·Q_flow² [authoring judgment].

## 16. Parameters and ranges
- basal metabolic rate, average adult | BMR_adult | about 65 to 70 | kcal/h | [S1, moderate]
- basal heat production, average adult | P_basal | about 80 | W | [authoring judgment]
- Landauer minimum heat per erased bit at 310 K | Q_L,310 | about 2.97 × 10⁻²¹ | J | [authoring judgment]
- Boltzmann constant (exact, SI 2019) | k_B | 1.380649 × 10⁻²³ | J/K | [S6, high]

## 17. Computational realization
A `Dissipation` process `{system_ref, source, rate_W, temperature_K, entropy_production_W_per_K, sustained_process_ref, scale}`. RT04 (type and unit checker) refuses mixing kcal/h, W and J per operation without conversion; RT07 (reasoning engine) links oxygen delivery deficits to loss of dissipation-dependent processes (gradient maintenance, thermogenesis); RT05 (semantic validator) refuses a model that labels a living steady state as thermodynamic equilibrium, or a computation claimed to erase bits below the Landauer bound. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Dissipation in its source basis; its clinical consequences reach P001 Viable and P005 ReserveAdequate through oxygen delivery and reserve classes, not as an argument.

## 19. Executable check
`check_dissipation(d)` refuses a negative entropy production, a dissipation rate without a temperature, a claimed reversible process with nonzero dissipation, and heat per erased bit below k_B·T·ln 2 for a logically irreversible operation.

## 20. Falsifier
If a living cell were shown to maintain its ion gradients and structure indefinitely with no free-energy input and no heat output, or if logically irreversible erasure were shown to dissipate reliably less than k_B·T·ln 2, the record would be wrong.

## 21. Competency questions
- What free-energy supply does this state require, and what fails first when supply stops?
- Is this steady state an equilibrium or a dissipative non-equilibrium steady state?
- What is the minimum energy cost of this operation, and how far above it does the system run?

## 22. Axiom bindings
- A06 Reserve contextuality: the free-energy reserve that sustains dissipation is judged against current demand.
- A31 Boundary-condition obligation: Landauer and Onsager limits are stated.
- A43 Unit compatibility: kcal/h, W, J and W/K are kept distinct.
- A53 Scale binding: molecular, cellular and whole-body dissipation are not interchanged without aggregation.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on energetics and metabolic rate, body temperature regulation and membrane transport; chapter/page to confirm.
- S2: Attwell D and Laughlin SB, 2001, An energy budget for signaling in the grey matter of the brain, Journal of Cerebral Blood Flow and Metabolism 21(10):1133 to 1145.
- S3: Hopfield JJ, 1974, Kinetic proofreading: a new mechanism for reducing errors in biosynthetic processes requiring high specificity, Proceedings of the National Academy of Sciences USA 71(10):4135 to 4139.
- S4: Lan G, Sartori P, Neumann S, Sourjik V and Tu Y, 2012, The energy-speed-accuracy tradeoff in sensory adaptation, Nature Physics 8(5):422 to 428.
- S5: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons; chapter on shock (hypothermia in haemorrhage); edition and page to confirm.
- S6: Atkins P, de Paula J and Keeler J, 2018, Atkins' Physical Chemistry, 11th edition, Oxford University Press; chapters on the second law and entropy; page to confirm.
- S7: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; chapter on neuromuscular blocking agents and skeletal muscle relaxants; edition and page to confirm.
- S8: Landauer R, 1961, Irreversibility and heat generation in the computing process, IBM Journal of Research and Development 5(3):183 to 191.
- S9: Bérut A, Arakelyan A, Petrosyan A, Ciliberto S, Dillenschneider R and Lutz E, 2012, Experimental verification of Landauer's principle linking information and thermodynamics, Nature 483(7388):187 to 189.
- S10: Onsager L, 1931, Reciprocal relations in irreversible processes I, Physical Review 37(4):405 to 426.

## 24. Known gaps and limitations
Release finding: the definition says dissipation is "required to sustain non-equilibrium processes"; that is true of maintained non-equilibrium steady states but dissipation also occurs in transient relaxation toward equilibrium that sustains nothing (a cooling cup). The clause reads better as a typical role than as a necessary condition, and the record does not enforce it in field 19. BCSOR:107 violates is used against Thermodynamic equilibrium BCSO:0880, treating the equilibrium definition as a criterion; a relation "departs from / contrast of" would fit better. BCSOR:025 contributes to Entropy BCSO:0863 stands for "produces entropy"; there is no "produces quantity" relation. ATLS (S5) was not opened in this session; the chapter is to confirm.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 3. CM0: coherent specification only, not independently reviewed or tested.
