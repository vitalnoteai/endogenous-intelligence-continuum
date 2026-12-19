---
id: BCSO:0856
label: Capacitance
module: M28
parent: BCSO:0048
constraints: A06, A34, A43, A53
predicates: none
links:
  - BCSOR:117 BCSO:0301 | quality of: compliance inheres in a distensible compartment such as the arterial tree, the venous reservoir or the lungs
  - BCSOR:117 BCSO:0320 | quality of: the capacitance of a buffer sets how much it absorbs per unit change in driving potential
  - BCSOR:097 BCSO:0860 | capacitance and conductance are the coupled storage and transport elements of an RC (Windkessel) circuit
  - BCSOR:025 BCSO:0228 | with resistance it sets the time constant τ = R·C of filling, emptying and pressure decay
  - BCSOR:025 BCSO:0050 | the unstressed venous volume held by high venous capacitance is a volume reserve that venoconstriction mobilizes in haemorrhage
  - BCSOR:121 BCSO:0517 | modulated by: alpha-1 agonists such as noradrenaline lower venous capacitance and shift unstressed into stressed volume
  - BCSOR:079 BCSO:0242 | capacitance carries a unit such as mL/mmHg, mL/cmH2O or farad
---
# BCSO:0856 Capacitance

## 1. Identity
ID BCSO:0856, label Capacitance, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0048 Capacity, tier 2.
Release definition (RC-3.0 draft): "A storage property equal to the change in stored quantity per unit change in driving potential, e.g. electrical capacitance or vascular and pulmonary compliance."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality (a disposition-like storage coefficient) of a compartment or element. Parent Capacity BCSO:0048 fits loosely: capacitance is not a maximum but a slope (stored quantity per unit potential); the maximum storable amount is a separate capacity (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the storing element, the stored quantity (charge, volume), the driving potential (voltage, transmural pressure), the operating point, and the value with unit. Arterial compliance, venous capacitance, lung and chest wall compliance, and membrane capacitance are instances.
- Capacity BCSO:0048: the parent; a capacity is a bound, capacitance a derivative dQ/dψ.
- Conductance BCSO:0860: a transport coefficient (flux per driving force); capacitance stores, conductance passes. Test: does the element accumulate the quantity (capacitance) or let it through at a rate (conductance)?
- Buffer BCSO:0320 (Tier 1): a resource pool that absorbs perturbations; capacitance quantifies how much per unit potential.
- Reserve capacity BCSO:0050: the mobilizable part of a stock; venous capacitance holds the unstressed volume that becomes reserve when venoconstriction mobilizes it.
- Elastance: the reciprocal, dψ/dQ (cardiac elastance, lung elastance); same class, inverse quantity.

## 4. Necessary conditions
- A stored quantity and a driving potential, both declared.
- A storing element whose stock changes when the potential changes.
- An operating point or range: biological compliances are non-linear, so a single value holds only locally.

## 5. Required attributes
- `element_ref`, `stored_quantity` and `potential` with quantity kinds, `value`, `unit` (A43), `operating_point` or pressure-volume curve, `definition` (static, dynamic, chord or tangent), `scale` (A53: membrane patch, vessel segment, whole circulation), `time` (A02 where it changes with tone).

## 6. Connections
- is_a BCSO:0048 Capacity (release parent).
- quality of (BCSOR:117) BCSO:0301 Compartment: arterial tree, venous reservoir, lungs.
- quality of (BCSOR:117) BCSO:0320 Buffer: the volume-absorbing side of a buffer.
- coupled to (BCSOR:097) BCSO:0860 Conductance: the RC pair of the Windkessel and of the membrane.
- contributes to (BCSOR:025) BCSO:0228 Time constant: τ = R·C.
- contributes to (BCSOR:025) BCSO:0050 Reserve capacity: unstressed venous volume as mobilizable reserve.
- modulated by (BCSOR:121) BCSO:0517 Agonist: noradrenaline at alpha-1 receptors on veins.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.

## 7. Domain profile bindings
Not warranted: capacitance is a domain-neutral physical coefficient; clinical compliance observables (static lung compliance on a ventilator) are coded in device and clinical profiles, not at this class.

## 8. Physiological exemplar
Systemic veins are about 8 times as distensible as arteries and hold about 3 times the volume per segment, so venous compliance is about 24 times arterial compliance; veins contain about 64 percent of the blood volume [S1, high]. Most venous volume is unstressed (it fills the vessels without raising pressure); sympathetic venoconstriction in haemorrhage converts unstressed to stressed volume, raising mean systemic filling pressure (about 7 mmHg normally) and venous return [S1, high] [S2, moderate]. Arterial compliance makes the aorta a Windkessel that stores part of each stroke volume in systole and releases it in diastole [S3, high]. Lungs alone have a compliance of about 200 mL/cmH2O, lungs and thorax together about 110 mL/cmH2O [S1, high]. Cell membranes have a specific capacitance of about 1 µF/cm², which with membrane resistance sets the membrane time constant [S4, high].

## 9. Failure and pathophysiology
Loss of arterial compliance with age and arteriosclerosis raises pulse pressure and systolic load for the same stroke volume [S3, high]. Low lung compliance (ARDS, fibrosis) raises the pressure needed for each tidal volume [S1, high]. In haemorrhage the venous reservoir is the first buffer: once unstressed volume is exhausted, further loss falls directly on stressed volume and venous return [S2, moderate]. Reasoning failure: treating central venous pressure as volume, when the pressure-volume relation depends on capacitance and tone. [authoring judgment]

## 10. Observables and measurement
Compliance C = ΔV/ΔP: static lung compliance from a ventilator inspiratory hold (mL/cmH2O); arterial compliance estimated as stroke volume over pulse pressure or from the diastolic decay time constant τ = R·C (mL/mmHg) [S3, high]; membrane capacitance by voltage-clamp charging transients (µF/cm²) [S4, high]. Venous capacitance and unstressed volume are hard to measure in patients; estimates come from mean systemic filling pressure manoeuvres [S2, moderate].

## 11. Temporal behaviour
Capacitance sets the time course of charging and discharging: a step in driving potential across a resistance fills the storage element exponentially with time constant R·C [S3, high]. Vascular capacitance changes within seconds with sympathetic tone and over years with vessel stiffening [S1, high].

## 12. Clinical reasoning use
Question: how much volume (or charge) does this element take up per unit pressure (or voltage), and how much stored volume can be mobilized? It explains why early haemorrhage can be tolerated with little fall in pressure (venous reservoir), why the elderly have wide pulse pressures, and why a ventilator pressure limit allows small tidal volumes in stiff lungs. Ignoring it leads to reading pressure as volume. [authoring judgment]

## 13. Intervention and pharmacological evidence
Noradrenaline in septic shock raised mean systemic filling pressure and venous return in patients, consistent with recruitment of unstressed venous volume by venoconstriction [Evidence: observational] [S5, moderate]. Lung-protective ventilation sets tidal volume by predicted body weight because compliance of the aerated lung is reduced in ARDS [Evidence: RCT] [S6, high].

## 14. Non-biological realization
Buffers, caches and queues as storage elements: buffer depth per unit backlog pressure smooths bursts exactly as a capacitor smooths current; electrical capacitors in power supplies [authoring judgment]. Mapping kind: identity/reuse for electrical capacitance (the same physical quantity); structural for software buffers, TM0 until a buffer's queueing behaviour is validated against the RC model.

## 15. Mathematical representation
C = dQ/dψ, with Q the stored quantity and ψ the driving potential; linear case Q = C·ψ [S7, high]. Electrical: C = dq/dV (farad = coulomb/volt), current into a capacitor I = C·dV/dt [S7, high]. Vascular and pulmonary compliance: C = dV/dP (mL/mmHg, mL/cmH2O); elastance E = 1/C [S1, high]. Two-element Windkessel: C·dP/dt = Q_in(t) − P/R, with diastolic decay P(t) = P_0·e^(−t/RC) [S3, high]. Venous return (Guyton): VR = (P_msf − P_ra)/R_vr, with P_msf = V_stressed/C_systemic [S1, high]. Membrane: C_m·dV/dt = −Σ g_i(V − E_i) + I_ext [S4, high].

## 16. Parameters and ranges
- venous to arterial compliance ratio, systemic | C_v/C_a | about 24 | dimensionless | [S1, high]
- fraction of blood volume in systemic veins | f_venous | about 64 | percent | [S1, high]
- compliance of the lungs alone, adult | C_L | about 200 | mL/cmH2O | [S1, high]
- compliance of lungs and thorax together, adult | C_rs | about 110 | mL/cmH2O | [S1, high]
- mean systemic filling pressure, normal | P_msf | about 7 | mmHg | [S1, high]
- specific membrane capacitance | c_m | about 1 | µF/cm² | [S4, high]
- arterial compliance estimate from stroke volume over pulse pressure | C_a | SV/PP | mL/mmHg | [S3, high]

## 17. Computational realization
A `Capacitance` value `{element_ref, stored_quantity, potential, value, unit, operating_point, curve_ref, definition}`. RT04 (type and unit checker) refuses to combine capacitance with conductance into a time constant unless the units yield seconds; RT07 (reasoning engine) uses C with R in lumped circulation and ventilation models (Windkessel, single-compartment lung) to predict pressure from volume and to infer mobilizable reserve; RT05 (semantic validator) refuses a single compliance value applied far from its declared operating point. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Capacitance in its source basis; venous capacitance enters P005 ReserveAdequate only through a declared reserve function, not as a predicate argument.

## 19. Executable check
`check_capacitance(c)` refuses a value with no declared stored quantity and potential, a unit that is not quantity per potential, or a negative value for a passive element; it refuses extrapolation outside the declared pressure-volume range and returns UNKNOWN instead.

## 20. Falsifier
If, for an element declared to have capacitance C, imposed changes in driving potential produced no change in stored quantity (or a change inconsistent with C beyond measurement error within the declared operating range), the record's capacitance for that element is wrong.

## 21. Competency questions
- How much blood volume can be lost before stressed volume and venous return fall?
- What time constant do this compliance and resistance produce for diastolic decay or lung emptying?
- Does a vasopressor change venous capacitance as well as arterial resistance?

## 22. Axiom bindings
- A06 Reserve contextuality: unstressed volume counts as reserve only relative to the mobilizing mechanism (venoconstriction) and the demand.
- A34 Semantic determinacy: stored quantity, potential and unit are declared.
- A43 Unit compatibility: compliances in mL/mmHg and mL/cmH2O are not compared without conversion.
- A53 Scale binding: membrane, vessel and whole-circulation capacitances are distinct scales.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on vascular distensibility, venous return and mechanics of pulmonary ventilation; chapter/page to confirm.
- S2: Gelman S, 2008, Venous function and central venous pressure: a physiologic story, Anesthesiology 108(4):735 to 748.
- S3: Westerhof N, Lankhaar JW and Westerhof BE, 2009, The arterial Windkessel, Medical and Biological Engineering and Computing 47(2):131 to 141.
- S4: Hille B, 2001, Ion Channels of Excitable Membranes, 3rd edition, Sinauer; chapter on classical biophysics (membrane capacitance); page to confirm.
- S5: Persichini R, Silva S, Teboul JL et al., 2012, Effects of norepinephrine on mean systemic pressure and venous return in human septic shock, Critical Care Medicine 40(12):3146 to 3153.
- S6: The Acute Respiratory Distress Syndrome Network, 2000, Ventilation with lower tidal volumes as compared with traditional tidal volumes for acute lung injury and the acute respiratory distress syndrome, New England Journal of Medicine 342(18):1301 to 1308.
- S7: Feynman RP, Leighton RB and Sands M, 1964, The Feynman Lectures on Physics, Volume II, Addison-Wesley; chapter on capacitors; page to confirm.

## 24. Known gaps and limitations
Release finding: the parent Capacity BCSO:0048 reads as a maximum (how much can be done or held); capacitance is a slope, dQ/dψ, and the maximum stored quantity is a separate property; a better parent would be Quality or a "storage coefficient" sibling of Conductance. Biological compliances are non-linear and tone-dependent, so the class needs an operating point; the record makes it a required attribute. The why_needed note correctly pairs capacitance with conductance for time constants; the time constant uses resistance (1/G). Wanted relation: "defined against" for a coefficient and the potential it is defined over (capacitance to Driving force BCSO:0862); BCSOR:113 is restricted to capacity-demand pairs.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
