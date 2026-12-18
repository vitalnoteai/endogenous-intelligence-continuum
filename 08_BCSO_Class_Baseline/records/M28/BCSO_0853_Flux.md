---
id: BCSO:0853
label: Flux
module: M28
parent: BCSO:0224
constraints: A02, A42, A43, A53
predicates: none
links:
  - BCSOR:117 BCSO:0006 | quality of: a flux inheres in transfer across an interface, such as the capillary wall or the alveolar membrane
  - BCSOR:066 BCSO:0004 | has boundary condition: a flux is defined only relative to a declared surface or boundary and its sign convention
  - BCSOR:018 BCSO:0048 | a carrier- or channel-mediated flux is bounded by a transport capacity (Tmax, Vmax)
  - BCSOR:077 BCSO:0240 | a flux has the quantity kind of the transferred quantity per time (amount, mass, volume, energy, charge)
  - BCSOR:079 BCSO:0242 | a flux carries a unit such as mL/min, mmol/h or µg/min
  - BCSOR:027 BCSO:0577 | an elimination flux at a given concentration scales with clearance (rate = CL × C)
  - BCSOR:009 BCSO:0722 | regulated by: tissue oxygen flux is adjusted to demand by supply-demand matching (local vasodilation, extraction)
---
# BCSO:0853 Flux

## 1. Identity
ID BCSO:0853, label Flux, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0224 Rate of change, tier 1.
Release definition (RC-3.0 draft): "The rate of transfer of a quantity across a surface or between compartments per unit time."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality of a transfer process: a rate. Parent Rate of change BCSO:0224 fits loosely: a flux is a rate of transfer, which equals a rate of change of the stock on either side only when nothing else enters or leaves (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the quantity, the surface or pair of compartments, the direction (sign convention), the value with unit and time, and how it was obtained. Oxygen delivery (cardiac output times arterial oxygen content), transcapillary fluid filtration, renal sodium excretion, and the infusion and elimination rates of noradrenaline are instances.
- Rate of change BCSO:0224: the parent; the rate at which a stock changes is the net of all fluxes plus generation and consumption (Balance relation BCSO:0852).
- Balance relation BCSO:0852: the equation in which fluxes are terms.
- Consumption BCSO:0055: a process that destroys or uses the quantity inside the system; a flux moves it across a boundary.
- Clearance BCSO:0577 (Tier 1, M21): a proportionality constant (volume per time) between concentration and elimination flux; not itself a flux of drug.
- Load BCSO:0053 and Demand BCSO:0052: requirements; a flux is what is actually transferred.
- Compartment BCSO:0301 (Tier 1, M01): the regions between which fluxes are defined.

## 4. Necessary conditions
- A declared quantity.
- A declared surface or pair of compartments, with a sign convention. Without it, "in" and "out" are undefined.
- A transfer per unit time with a value and unit.

## 5. Required attributes
- `quantity` and `quantity_kind`, `surface_ref` or `from_compartment` and `to_compartment`, `sign_convention`, `value`, `unit` (A42), `time` or interval (A02), `basis` (measured, computed from a model, set by a device), `normalization` (none, per kg, per m² body surface area, per unit area of surface), `scale` (A53).

## 6. Connections
- is_a BCSO:0224 Rate of change (release parent).
- quality of (BCSOR:117) BCSO:0006 Interface: capillary endothelium, alveolar-capillary membrane, infusion line to vein.
- has boundary condition (BCSOR:066) BCSO:0004 System boundary: the surface across which it is counted.
- constrained by (BCSOR:018) BCSO:0048 Capacity: renal glucose transport maximum, enzyme Vmax.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- moderated by (BCSOR:027) BCSO:0577 Clearance: drug elimination flux equals CL × C.
- regulated by (BCSOR:009) BCSO:0722 Supply–demand matching: oxygen delivery and extraction follow tissue demand.
- Incoming: Balance relation BCSO:0852 has fluxes as members; Restoration injury BCSO:0344 is mediated by an abrupt flux.

## 7. Domain profile bindings
Not warranted: flux is a domain-neutral physical quantity; specific measured fluxes (urine output, oxygen consumption) carry LOINC codes in a clinical profile, and units align with UCUM there.

## 8. Physiological exemplar
Oxygen delivery DO2 = cardiac output × arterial oxygen content: about 5 L/min × 200 mL O2/L ≈ 1000 mL O2/min at rest, against consumption of about 250 mL/min, so resting extraction is about 25 percent [S1, high]. In haemorrhage, falling cardiac output and haemoglobin reduce DO2; below a critical delivery (about 330 mL/min/m² in anaesthetized adults) consumption becomes supply-dependent and lactate rises [S2, moderate]. Drug flux: noradrenaline infused at 0.1 µg/kg/min into a 70 kg patient is an input flux of 7 µg/min; at steady state the elimination flux CL × C equals it [S3, high]. Transcapillary filtration follows the Starling relation, with the revised principle placing the oncotic gradient across the endothelial glycocalyx [S4, high].

## 9. Failure and pathophysiology
Flux fails by falling below demand (shock: DO2 below critical), by exceeding a capacity (glycosuria when filtered glucose exceeds the tubular transport maximum), or by an abrupt rise into an adapted compartment (restoration injury) [S1, high] [S2, moderate]. Reasoning failures: confusing a concentration with a flux (normal SpO2 with low cardiac output still means low DO2), and confusing flux with flux density (per area) or with indexed values (per m²) when comparing patients. [authoring judgment]

## 10. Observables and measurement
Cardiac output by thermodilution or other methods (L/min), arterial oxygen content from haemoglobin and saturation (mL/dL), urine output (mL/h), infusion pump rate (mL/h, converted to µg/min through concentration), oxygen consumption by indirect calorimetry (mL/min) [S1, high]. Most clinical fluxes are computed from a flow and a concentration, so their error combines both. [authoring judgment]

## 11. Temporal behaviour
Fluxes can change within a heartbeat (cardiac output) or be set stepwise by devices (infusion rate). The stock they feed responds with a lag set by volume over the outflow constant, so a step in flux reaches a new steady stock only after about four to five time constants [S3, high].

## 12. Clinical reasoning use
Question: how much is actually getting across per unit time, compared with what is needed? DO2 versus VO2, fluid in versus out, drug in versus eliminated. Ignoring the class leads to treating a reassuring concentration (normal SpO2, normal haemoglobin after crystalloid) as adequate delivery. [authoring judgment]

## 13. Intervention and pharmacological evidence
Vasopressors and inotropes are titrated to pressure targets, not directly to flux; in septic shock the initial MAP target is 65 mmHg, and noradrenaline is the first-line vasopressor [Evidence: guideline] [S5, high]. Maintenance infusion rates follow from the flux balance at steady state: input rate = CL × target concentration [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
Throughput across an interface: requests per second through a load balancer, bytes per second over a link, tokens per second into a model server; Little's law and queue balances use these fluxes as their terms [authoring judgment]. Mapping kind: identity/reuse for the physical quantity (transfer per time); TM0 for claims carried from physiology to a specific service.

## 15. Mathematical representation
Total flux across surface Σ: Φ = ∫_Σ J · n dA, with flux density J (quantity per area per time) [S6, high]. Convective flux: J = c · v, so total flux through a vessel is Φ = c · Q (concentration times volume flow), which gives DO2 = Q · CaO2 with CaO2 = 1.34 · Hb · SaO2 + 0.003 · PaO2 (mL O2/dL; Hb in g/dL, PaO2 in mmHg) [S1, high]. Diffusive flux (Fick's first law): J = −D ∇c, or for a membrane of area A and thickness Δx, Φ = D · A · Δc/Δx [S6, high]. Transcapillary fluid flux (Starling): J_v = K_f [(P_c − P_i) − σ(π_c − π_g)], with π_g the subglycocalyx oncotic pressure in the revised form [S4, high]. Saturable carrier flux: Φ = Φ_max · c/(K_m + c). Elimination flux: Φ_el = CL · C [S3, high].

## 16. Parameters and ranges
- resting oxygen delivery, adult | DO2 | about 1000 | mL O2/min | [S1, high]
- resting oxygen consumption, adult | VO2 | about 250 | mL O2/min | [S1, high]
- critical oxygen delivery, anaesthetized adults | DO2crit | about 330 | mL/min/m² | [S2, moderate]
- haemoglobin oxygen-binding constant used in CaO2 | k_Hb | 1.34 | mL O2/g Hb | [S1, high]
- oxygen solubility in plasma | α_O2 | 0.003 | mL O2/dL/mmHg | [S1, high]
- noradrenaline input flux at 0.1 µg/kg/min, 70 kg | Φ_NA | 7 | µg/min | [authoring judgment]

## 17. Computational realization
A typed `Flux` value `{quantity, quantity_kind, from, to, sign, value, unit, normalization, time, basis, uncertainty}`. RT04 (type and unit checker) refuses arithmetic between a flux and a stock or a concentration, and between indexed and non-indexed fluxes, without explicit conversion (A43). RT07 (reasoning engine) composes fluxes into balance relations (BCSO:0852) and computes derived fluxes (DO2 from cardiac output and CaO2). RT11 (monitor) compares DO2 to declared critical thresholds and drug input flux to profile limits. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Flux in its source basis; fluxes such as oxygen delivery feed the resource-floor terms of P001 Viable through declared state variables rather than as predicate arguments.

## 19. Executable check
`validate_flux(f)` refuses a flux with no surface or compartment pair, no sign convention, or a unit lacking a per-time dimension; it refuses comparison of an indexed flux (per m²) with a non-indexed one without declared body surface area.

## 20. Falsifier
If the stock in a compartment changed while the sum of all declared fluxes across its boundary (plus declared generation and consumption) was zero within measurement error, a flux was missing or mismeasured, and the declared set of fluxes does not describe the compartment.

## 21. Competency questions
- How much oxygen (or drug, or fluid) is crossing into the tissues per minute, and is it above the critical value?
- Is a reassuring concentration hiding a low flux because flow is low?
- What input flux keeps a drug at its target concentration given its clearance?

## 22. Axiom bindings
- A02 State-time binding: a flux value holds at a time or over an interval.
- A42 Measurement determinacy: a flux value carries quantity kind, unit and procedure.
- A43 Unit compatibility: flux, flux density and indexed flux are not compared without conversion.
- A53 Scale binding: a flux at cell membrane scale is not read as an organ-level flux without aggregation.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on cardiac output, oxygen transport and renal tubular transport; chapter/page to confirm.
- S2: Shibutani K, Komatsu T, Kubal K et al., 1983, Critical level of oxygen delivery in anesthetized man, Critical Care Medicine 11(8):640 to 643.
- S3: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins; chapters on clearance and constant-rate infusion; page to confirm.
- S4: Levick JR and Michel CC, 2010, Microvascular fluid exchange and the revised Starling principle, Cardiovascular Research 87(2):198 to 210.
- S5: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S6: Bird RB, Stewart WE and Lightfoot EN, 2002, Transport Phenomena, 2nd edition, John Wiley & Sons; chapters on diffusivity and mass transport; chapter/page to confirm.

## 24. Known gaps and limitations
Release finding: the definition reads flux as a total rate across a surface (quantity per time), while physics often uses flux for flux density (quantity per area per time); profiles must declare which, and the record carries a normalization attribute. Parent Rate of change BCSO:0224 is a quality of a variable's change; a flux is a rate of transfer, and the two coincide only when a single flux is the only term in a balance. Wanted relation: "proportional to" or "parameterized by" (flux to clearance, flux to permeability); BCSOR:027 moderated by is used as the nearest fit. No release relation reads "between" from a flux to its source and destination compartments (Compartment BCSO:0301); wanted relation "transfers from / transfers to".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 tier 1. CM0: coherent specification only, not independently reviewed or tested.
