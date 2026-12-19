---
id: BCSO:0862
label: Driving force
module: M28
parent: BCSO:0017
constraints: A02, A34, A43, A53
predicates: none
links:
  - BCSOR:024 BCSO:0853 | a potential difference across a conductance produces a flux (J = G·Δψ)
  - BCSOR:117 BCSO:0006 | quality of: a transmural or transmembrane gradient is defined across the interface it acts over
  - BCSOR:101 BCSO:0867 | derived from: a driving force is the negative gradient of a potential over state or physical space
  - BCSOR:009 BCSO:0039 | regulated by: arterial pressure, the driving force for organ perfusion, is held near its set point by homeostatic (baroreflex) regulation
  - BCSOR:077 BCSO:0240 | a driving force has a quantity kind: pressure, electrical potential, chemical potential or temperature difference
  - BCSOR:079 BCSO:0242 | a driving force carries a unit such as mmHg, mV, J/mol or K
---
# BCSO:0862 Driving force

## 1. Identity
ID BCSO:0862, label Driving force, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0017 State variable, tier 2.
Release definition (RC-3.0 draft): "A difference or gradient of a potential (pressure, concentration, chemical or electrical potential, temperature) that produces a flux."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A state variable: a difference between the values of a potential at two places (or its spatial gradient). Parent State variable BCSO:0017 fits. "Force" is used in the generalized thermodynamic sense (a conjugate of a flux), not as a mechanical force in newtons. [authoring judgment]

## 3. Scope and distinctions
An instance names the potential, the two locations (or the gradient direction), the value with unit, the time, and the flux it drives. Perfusion pressure (MAP − CVP), the Starling forces across a capillary, the electrochemical driving force on an ion (V_m − E_ion), the alveolar-capillary PO2 difference, and the core-to-skin temperature difference are instances.
- Flux BCSO:0853 (Tier 1): what the driving force produces; a force is not a rate.
- Conductance BCSO:0860: the coefficient between force and flux.
- Potential landscape BCSO:0867: the scalar function whose gradient is the driving force in state space.
- Free energy BCSO:0865: the electrochemical potential difference is a free energy per mole; in that case the driving force is a free energy difference.
- Stressor BCSO:0062 and Load BCSO:0053: demands on a system; "pressure" in the colloquial sense of demand is not a physical driving force (heuristic only).
- Regulated variable BCSO:0027: arterial pressure is both a regulated variable and a driving force; the two classes are roles of one quantity.

## 4. Necessary conditions
- A declared potential with a quantity kind.
- Two locations (or a spatial direction) between which the difference is taken, with sign convention.
- A flux that the difference produces through some conductance; a potential difference across a perfect insulator drives nothing and is not a driving force in this sense.

## 5. Required attributes
- `potential_kind`, `location_high` and `location_low` or `gradient_direction`, `value`, `unit` (A43), `sign_convention`, `time` (A02), `scale` (A53: membrane, capillary, organ, whole circulation), `associated_flux_ref`, `components` (for composite forces: hydrostatic and oncotic; chemical and electrical).

## 6. Connections
- is_a BCSO:0017 State variable (release parent).
- causes (BCSOR:024) BCSO:0853 Flux.
- quality of (BCSOR:117) BCSO:0006 Interface: membrane, capillary wall, alveolar-capillary barrier.
- derived from (BCSOR:101) BCSO:0867 Potential landscape: force = −∇V.
- regulated by (BCSOR:009) BCSO:0039 Homeostatic regulation: arterial pressure.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.

## 7. Domain profile bindings
Not warranted: driving force is a domain-neutral physical construct; clinical pressures and potentials that realize it carry their own LOINC or device codes in a clinical profile.

## 8. Physiological exemplar
Venous return is driven by the difference between mean systemic filling pressure (about 7 mmHg) and right atrial pressure (about 0 mmHg), across the resistance to venous return; in haemorrhage, venoconstriction raises filling pressure to protect this small driving force [S1, high]. Ion driving force: the current through a channel is I = g(V_m − E_ion); at a resting potential near −90 mV, the Na⁺ driving force (E_Na about +61 mV) is about 150 mV inward, while K⁺ (E_K about −94 mV) has a small outward driving force [S1, high] [S2, high]. Capillary filtration is driven by the Starling balance of hydrostatic and oncotic pressures, with the oncotic term set across the glycocalyx in the revised principle [S3, high]. Organ perfusion pressure: MAP minus downstream pressure (CVP, or intracranial pressure for the brain). [S1, high]

## 9. Failure and pathophysiology
Loss of driving force: hypotension lowers perfusion pressure (shock), raised venous or tissue pressure (intra-abdominal hypertension, raised intracranial pressure) lowers it from below [S1, high]. Collapse of ion gradients when pumps fail removes the driving forces of excitable cells. Reasoning failure: using MAP as perfusion pressure when downstream pressure is high (cerebral perfusion pressure = MAP − ICP), or treating a concentration gradient as the whole driving force for a charged species. [authoring judgment]

## 10. Observables and measurement
Pressures by transducer (mmHg), membrane potential by electrode (mV), partial pressures by blood gas (mmHg or kPa), temperatures (°C); a driving force is computed as a difference, so its error combines the errors and zero references of both measurements [S1, high]. Transducer levelling (phlebostatic axis) matters for pressure differences. [authoring judgment]

## 11. Temporal behaviour
Driving forces change within a beat (pulsatile arterial pressure), over seconds (baroreflex), and dissipate over time without a source maintaining them: a gradient decays as the flux it drives equalizes the potentials, with time constant set by capacitance and conductance [S1, high] [authoring judgment].

## 12. Clinical reasoning use
Question: what potential difference is moving this quantity, and is it adequate? It ties MAP targets to organ perfusion, explains oedema (Starling forces), ion movements, and gas exchange. Ignoring it leads to targeting one pressure while the downstream pressure erodes the true driving force. [authoring judgment]

## 13. Intervention and pharmacological evidence
In septic shock the initial MAP target is 65 mmHg, a target for the driving force of organ perfusion, with noradrenaline as first-line vasopressor [Evidence: guideline] [S4, high]. In traumatic brain injury, cerebral perfusion pressure (MAP − ICP) is managed to a target range of about 60 to 70 mmHg [Evidence: guideline] [S5, moderate].

## 14. Non-biological realization
The loss gradient driving parameter updates in learning (the update follows −∇L), voltage in circuits, demand pressure in queues (backlog difference driving work flow between stages) [authoring judgment]. Mapping kind: identity/reuse for electrical voltage; structural for gradient descent (the same −∇V form); heuristic for queue "pressure", TM0.

## 15. Mathematical representation
Generalized force X_k = −∇ψ_k (or Δψ across a barrier); linear flux-force relation J_i = Σ_k L_ik X_k (Onsager), with L symmetric near equilibrium [S6, high]. Hydraulic: Q = ΔP/R. Electrochemical: Δμ̃ = RT ln(c_1/c_2) + zFΔψ; ionic driving force V_m − E_ion, E_ion = (RT/zF) ln(c_out/c_in) (Nernst) [S2, high]. Goldman-Hodgkin-Katz: V_m = (RT/F) ln[(P_K[K]_o + P_Na[Na]_o + P_Cl[Cl]_i)/(P_K[K]_i + P_Na[Na]_i + P_Cl[Cl]_o)] [S7, high]. Starling: J_v = K_f[(P_c − P_i) − σ(π_c − π_g)] [S3, high]. Venous return: VR = (P_msf − P_ra)/R_vr [S1, high].

## 16. Parameters and ranges
- mean systemic filling pressure, normal | P_msf | about 7 | mmHg | [S1, high]
- sodium equilibrium potential | E_Na | about +61 | mV | [S1, high]
- potassium equilibrium potential | E_K | about −94 | mV | [S1, high]
- 2.303·RT/F at 37 °C (Nernst slope per tenfold gradient) | s_Nernst | about 61.5 | mV | [authoring judgment]
- initial MAP target in septic shock | MAP_target | 65 | mmHg | [S4, high]
- ionic driving force | DF_ion | V_m − E_ion | mV | [S2, high]

## 17. Computational realization
A `DrivingForce` value `{potential_kind, location_high, location_low, value, unit, sign_convention, components[], time, scale, flux_ref}`. RT04 (type and unit checker) refuses subtraction of potentials with different zero references or units; RT07 (reasoning engine) computes perfusion pressures (MAP − CVP, MAP − ICP) and ion driving forces and combines them with conductances to predict flux; RT11 (monitor) tracks driving forces against profile targets. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Driving force in its source basis; perfusion pressure enters P001 Viable through declared state variables and viability envelopes, not as an argument.

## 19. Executable check
`check_driving_force(d)` refuses a value without two declared locations or a gradient direction, a difference of measurements with different zero references (unlevelled transducers), or a potential kind that does not match the declared flux; it refuses using MAP as cerebral perfusion pressure when ICP is recorded.

## 20. Falsifier
If, across a declared conductance, changes in the declared driving force produced no change in the associated flux (with conductance unchanged and beyond measurement error), the quantity is not the driving force of that flux, and the record's pairing is wrong.

## 21. Competency questions
- What is the true perfusion pressure for this organ, given its downstream pressure?
- Which way and how strongly is this ion driven at the current membrane potential?
- Is oedema here due to raised hydrostatic driving force or lowered oncotic force?

## 22. Axiom bindings
- A02 State-time binding: a driving force is indexed to time.
- A34 Semantic determinacy: potential kind, locations and sign are declared.
- A43 Unit compatibility: potentials are subtracted only in compatible units and references.
- A53 Scale binding: membrane, capillary and whole-circulation forces are distinct.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on venous return, membrane potentials and capillary exchange; chapter/page to confirm.
- S2: Hille B, 2001, Ion Channels of Excitable Membranes, 3rd edition, Sinauer; chapters on classical biophysics; page to confirm.
- S3: Levick JR and Michel CC, 2010, Microvascular fluid exchange and the revised Starling principle, Cardiovascular Research 87(2):198 to 210.
- S4: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Carney N, Totten AM, O'Reilly C et al., 2017, Guidelines for the management of severe traumatic brain injury, fourth edition, Neurosurgery 80(1):6 to 15.
- S6: Onsager L, 1931, Reciprocal relations in irreversible processes I, Physical Review 37(4):405 to 426.
- S7: Goldman DE, 1943, Potential, impedance, and rectification in membranes, Journal of General Physiology 27(1):37 to 60.

## 24. Known gaps and limitations
Release finding: "that produces a flux" makes driving-force status depend on a conductance being present; an imposed potential difference across an insulator is a potential difference but not a driving force under this definition (field 4). Arterial pressure is both a regulated variable and a driving force; RC-2.2 has no role relation to express "plays the driving-force role for perfusion". Wanted relation: "drives / driven by" between a driving force and a flux with a named conductance; BCSOR:024 causes is the nearest fit. The TBI CPP target range (60 to 70 mmHg) is paraphrased from the fourth edition and graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
