---
id: BCSO:0865
label: Free energy
module: M28
parent: BCSO:0240
constraints: A28, A34, A43, A53
predicates: none
links:
  - BCSOR:103 BCSO:0868 | is about: the reaction free energy ΔG = ΔG° + RT ln Q determines the direction of a reaction
  - BCSOR:101 BCSO:0516 | derivation of: binding affinity follows from the standard binding free energy, ΔG° = RT ln K_D
  - BCSOR:103 BCSO:0324 | is about: the free energy of ATP hydrolysis is the cell's common energy currency
  - BCSOR:064 BCSO:0216 | maps to: variational free energy in machine learning and the free-energy principle in neuroscience are formal analogies, not thermodynamic free energy (heuristic)
  - BCSOR:079 BCSO:0242 | free energy carries a unit such as kJ/mol or J
---
# BCSO:0865 Free energy

## 1. Identity
ID BCSO:0865, label Free energy, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0240 Quantity kind, tier 2.
Release definition (RC-3.0 draft): "A thermodynamic potential measuring the work obtainable from a system at fixed conditions, whose decrease determines the direction of spontaneous processes."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quantity kind (energy), whose values are state functions of a system at fixed conditions. Parent Quantity kind fits for the kind; a particular ΔG of a particular reaction is a quantity value. [authoring judgment]

## 3. Scope and distinctions
An instance names the potential (Gibbs G at constant T and P, Helmholtz A at constant T and V), the system or process, the conditions (temperature, concentrations, pH, standard state), and the value. ΔG of ATP hydrolysis in a cell, the standard free energy of drug binding, the electrochemical potential difference of Na⁺ across a membrane are instances.
- Entropy BCSO:0863: G = H − TS; free energy combines enthalpy and entropy at a given temperature.
- Affinity BCSO:0516 (Tier 1): a disposition of a ligand to bind; its equilibrium constant K_D is set by the standard binding free energy.
- Energy currency BCSO:0324 (Tier 2, M04): a resource (ATP, phosphocreatine) whose value lies in its free energy of hydrolysis.
- Driving force BCSO:0862: a gradient of a potential; the electrochemical potential difference is a free energy per mole that drives ion flux.
- Potential landscape BCSO:0867: a function over state space; a free-energy landscape is one kind.
- Variational free energy (Friston, machine learning): an information-theoretic bound with the same algebraic form as Helmholtz free energy; not this class except by analogy (Analogy BCSO:0216).

## 4. Necessary conditions
- A declared system and fixed conditions (temperature and pressure or volume).
- A standard state or actual concentrations for ΔG of a process.
- An energy unit and per-mole or per-system basis.

## 5. Required attributes
- `potential` (Gibbs, Helmholtz, electrochemical), `process_ref` or `system_ref`, `value`, `unit` (A43: kJ/mol, J), `standard` flag and standard state definition (ΔG° or ΔG°' at pH 7), `temperature`, `concentrations` (for actual ΔG), `scale` (A53: molecular, cellular, organism).

## 6. Connections
- is_a BCSO:0240 Quantity kind (release parent).
- is about (BCSOR:103) BCSO:0868 Reaction: ΔG sets direction.
- derivation of (BCSOR:101) BCSO:0516 Affinity: K_D = exp(ΔG°/RT).
- is about (BCSOR:103) BCSO:0324 Energy currency: ATP hydrolysis.
- maps to (BCSOR:064) BCSO:0216 Analogy: variational free energy, heuristic mapping only.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- Related, not linked: Entropy BCSO:0863 (G = H − TS); Potential landscape BCSO:0867.

## 7. Domain profile bindings
Not warranted: free energy is a thermodynamic quantity kind with standard SI units; no clinical terminology code applies, and units align with UCUM in any profile that records it.

## 8. Physiological exemplar
ATP hydrolysis has ΔG°' of about −30.5 kJ/mol; at cellular concentrations of ATP, ADP and Pi the actual ΔG is about −50 kJ/mol or more negative, which is the free energy that drives pumps, contraction and synthesis [S1, high]. Ion gradients store free energy: the electrochemical potential difference Δμ̃ = RT ln(c_in/c_out) + zFΔψ; for K⁺ at rest the two terms nearly cancel (V_m near E_K), whereas Na⁺ has a large inward driving free energy that the Na⁺/K⁺-ATPase maintains [S2, high]. Binding: a drug with K_D of 1 nM has a standard binding free energy of about −53 kJ/mol at 37 °C [S3, high] [authoring judgment]. In shock, falling oxygen delivery lowers the ATP/ADP ratio, the cellular ΔG of ATP hydrolysis becomes less negative, and ion pumping fails (cell swelling). [authoring judgment]

## 9. Failure and pathophysiology
Energy failure: when ATP synthesis falls below use, the phosphorylation potential falls, Na⁺/K⁺-ATPase activity falls and cells depolarize and swell, a common path in ischaemia and shock [S2, high]. Reasoning failures: treating ΔG° as ΔG (ignoring concentrations), confusing a negative ΔG (direction) with a fast rate (kinetics needs a catalyst), and reading variational free energy as an energy. [authoring judgment]

## 10. Observables and measurement
ΔG is computed, not read directly: from equilibrium constants (ΔG° = −RT ln K), from measured concentrations (ΔG = ΔG° + RT ln Q), by calorimetry (ΔH) with entropy, and from membrane potential and ion concentrations for electrochemical potential [S3, high]. 31P magnetic resonance spectroscopy measures phosphocreatine, ATP and Pi in tissue, from which phosphorylation potential is estimated [S1, moderate].

## 11. Temporal behaviour
Free energy is a state function; its change between states does not depend on path or time. A process with negative ΔG proceeds at a rate set by kinetics, which may be negligible without catalysis [S3, high]. Cellular phosphorylation potential falls within seconds to minutes of ischaemia. [S2, moderate]

## 12. Clinical reasoning use
Question: can this process go in this direction under these conditions, and how much work is available to drive it? It explains why ischaemia causes cell swelling, why tight binding follows from a large negative binding free energy, and why some reactions need coupling to ATP. Ignoring it leads to expecting reactions to run uphill or to confusing thermodynamic feasibility with speed. [authoring judgment]

## 13. Intervention and pharmacological evidence
Drug affinity is often optimized in development by lowering the standard binding free energy; each tenfold gain in affinity corresponds to about 5.9 kJ/mol at 37 °C [Evidence: mechanistic] [S3, high]. Restoring oxygen delivery in shock restores mitochondrial ATP production and the phosphorylation potential, which is the energetic rationale for resuscitation targets [Evidence: mechanistic] [S2, moderate].

## 14. Non-biological realization
Energy-based models and the variational free energy bound (evidence lower bound) in machine learning; the free-energy principle in theoretical neuroscience [S4, moderate] [authoring judgment]. Mapping kind: heuristic, TM0: the algebra F = E − T·S (energy minus temperature times entropy) is shared, but variational free energy has no thermodynamic work content, its "temperature" is a parameter, and the same symbols carry different units. Thermodynamic free energy of computing hardware is identity/reuse.

## 15. Mathematical representation
Gibbs: G = H − TS; at constant T and P, ΔG = ΔH − TΔS, and a spontaneous process has ΔG < 0; maximum non-expansion work w_max = −ΔG [S3, high]. Helmholtz: A = U − TS at constant T and V [S3, high]. Reaction: ΔG = ΔG° + RT ln Q; at equilibrium ΔG = 0 and ΔG° = −RT ln K [S3, high]. Binding: ΔG°_bind = RT ln(K_D/c°) with c° = 1 M [S3, high]. Electrochemical: Δμ̃ = RT ln(c_in/c_out) + zF(ψ_in − ψ_out); at Δμ̃ = 0, the Nernst potential E = (RT/zF) ln(c_out/c_in) [S2, high]. Statistical mechanics: A = −k_B T ln Z, with Z the partition function [S3, high]. Variational (analogy): F[q] = E_q[−ln p(x, z)] − H[q] ≥ −ln p(x) [S4, moderate].

## 16. Parameters and ranges
- standard free energy of ATP hydrolysis at pH 7 | ΔG°'_ATP | about −30.5 | kJ/mol | [S1, high]
- actual free energy of ATP hydrolysis in cells | ΔG_ATP,cell | about −50 or more negative | kJ/mol | [S1, moderate]
- gas constant | R | 8.314 | J/(mol·K) | [S3, high]
- Faraday constant | F | 96485 | C/mol | [S3, high]
- RT at 37 °C | RT_310 | about 2.58 | kJ/mol | [authoring judgment]
- standard binding free energy for K_D of 1 nM at 37 °C | ΔG°_1nM | about −53 | kJ/mol | [authoring judgment]

## 17. Computational realization
A `FreeEnergy` quantity `{potential, process_ref, value, unit, standard_state, temperature, concentrations}`. RT04 (type and unit checker) refuses mixing ΔG° and ΔG, or kJ/mol with kcal/mol, without conversion; RT07 (reasoning engine) refuses a mechanism step that runs with ΔG > 0 unless it is coupled to a declared exergonic step; RT05 (semantic validator) refuses use of variational free energy in place of thermodynamic free energy unless the mapping is declared heuristic (A28). [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Free energy in its source basis; energetic feasibility enters mechanism models, not predicate arguments.

## 19. Executable check
`check_free_energy(g)` refuses a value with no declared conditions or standard state, refuses a computed K from ΔG° when temperature is missing, and refuses a claim that a catalyst changes ΔG° of a reaction.

## 20. Falsifier
If a process were observed to proceed spontaneously and net-forward under conditions where the computed ΔG (with measured concentrations, temperature and all coupled steps included) was positive, the free energy accounting in the record would be wrong for that process.

## 21. Competency questions
- Under current concentrations, which direction will this reaction or ion flux run?
- What affinity corresponds to this binding free energy, and how much would a change of 6 kJ/mol shift it?
- Has ischaemia reduced the energy available from ATP hydrolysis enough to stop ion pumping?

## 22. Axiom bindings
- A28 Typed mapping: variational free energy is mapped to thermodynamic free energy only as a declared heuristic analogy.
- A34 Semantic determinacy: potential, standard state and units are declared.
- A43 Unit compatibility: kJ/mol, kcal/mol and J per system are not mixed.
- A53 Scale binding: molecular binding energies are not read as organism energy budgets.

## 23. Source register
- S1: Berg JM, Tymoczko JL, Gatto GJ and Stryer L, 2019, Biochemistry, 9th edition, W.H. Freeman; chapter on metabolism: basic concepts (ATP as energy currency); page to confirm.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on membrane transport, membrane potentials and circulatory shock; chapter/page to confirm.
- S3: Atkins P, de Paula J and Keeler J, 2018, Atkins' Physical Chemistry, 11th edition, Oxford University Press; chapters on the Gibbs energy and chemical equilibrium; page to confirm.
- S4: Friston K, 2010, The free-energy principle: a unified brain theory?, Nature Reviews Neuroscience 11(2):127 to 138.

## 24. Known gaps and limitations
Release finding: the definition is correctly thermodynamic; the translation note's "variational free energy bound" must stay a flagged analogy (BCSO:0216), which the record makes explicit. The parent Quantity kind fits the kind but records also need per-instance values (Quantity value BCSO:0241). "Work obtainable at fixed conditions" is maximum non-expansion work for Gibbs; profiles must declare which potential. Wanted link: Dissipation BCSO:0875 and Thermodynamic equilibrium BCSO:0880 (Tier 3). Wanted relation: "drives" from a free energy difference to the process it powers, with a coupling stoichiometry.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
