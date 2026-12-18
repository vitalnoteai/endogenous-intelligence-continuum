---
id: BCSO:0860
label: Conductance
module: M28
parent: Quality
constraints: A34, A42, A43, A53
predicates: none
links:
  - BCSOR:117 BCSO:0006 | quality of: conductance inheres in the interface or conduit that a flux crosses (vessel bed, airway, membrane, glomerular filter)
  - BCSOR:025 BCSO:0853 | together with the driving force it determines the flux (J = G·Δψ)
  - BCSOR:025 BCSO:0228 | with capacitance it sets the time constant τ = C/G of filling and emptying
  - BCSOR:121 BCSO:0517 | modulated by: alpha-1 agonists such as noradrenaline lower vascular conductance (raise systemic vascular resistance)
  - BCSOR:009 BCSO:0722 | regulated by: local metabolic vasodilation raises vascular conductance to match flow to tissue demand
  - BCSOR:079 BCSO:0242 | conductance carries a unit such as mL/min/mmHg, siemens or its reciprocal mmHg·min/L
---
# BCSO:0860 Conductance

## 1. Identity
ID BCSO:0860, label Conductance, module M28 Physical, Chemical & Information Foundations, release parent Quality (upper level), tier 2.
Release definition (RC-3.0 draft): "A transport coefficient relating flux to driving force; its reciprocal is resistance (Ohm, Fick, Fourier, Darcy–Poiseuille forms)."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality of a conduit or interface: a coefficient, defined only for the pair (flux kind, driving force kind). Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the conduit or interface, the flux and the driving force, the value with unit (or its reciprocal, resistance), the operating point and the time. Systemic vascular resistance, airway resistance, ionic membrane conductance, glomerular ultrafiltration coefficient, alveolar diffusing capacity and thermal conductance of the skin are instances.
- Flux BCSO:0853: the transfer rate; conductance is the coefficient that converts a driving force into it.
- Driving force BCSO:0862: the potential difference; conductance is not a force.
- Capacitance BCSO:0856: storage per unit potential; conductance is passage per unit potential per time.
- Clearance BCSO:0577 (Tier 1): volume per time relating elimination rate to concentration; formally a conductance-like coefficient for a concentration "driving force", but defined at the whole-body scale with a reference concentration.
- Capacity BCSO:0048: a bound on flux (Tmax); conductance is a proportionality constant valid below saturation.
- Throughput BCSO:0327 (Tier 2, M04): realized output rate; conductance is a property, throughput an outcome.

## 4. Necessary conditions
- A declared flux kind and driving force kind.
- An approximately proportional relation between them over a declared range (linear or locally linearized).
- A conduit or interface to which the coefficient belongs.

## 5. Required attributes
- `element_ref`, `flux_kind`, `force_kind`, `form` (Ohm, Poiseuille, Fick, Fourier, Darcy, Starling filtration coefficient), `value` and `reciprocal` flag (conductance or resistance), `unit` (A43), `operating_range`, `normalization` (indexed to body surface area or not), `scale` (A53), `time` (A02).

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0006 Interface: vascular bed, airway tree, membrane, filtration barrier.
- contributes to (BCSOR:025) BCSO:0853 Flux: flux = conductance × driving force.
- contributes to (BCSOR:025) BCSO:0228 Time constant: τ = C·R = C/G.
- modulated by (BCSOR:121) BCSO:0517 Agonist: noradrenaline vasoconstriction.
- regulated by (BCSOR:009) BCSO:0722 Supply–demand matching: metabolic autoregulation of blood flow.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- Related, not linked: Capacitance BCSO:0856 links to this class as its RC partner.

## 7. Domain profile bindings
Not warranted: conductance is a domain-neutral transport coefficient; clinical derived values (systemic vascular resistance, airway resistance) are coded in haemodynamic and respiratory device profiles, not here.

## 8. Physiological exemplar
Vascular: flow equals pressure difference divided by resistance; total peripheral resistance is about 1 peripheral resistance unit (1 mmHg per mL/s; 100 mmHg driving about 100 mL/s) [S1, high]. By Poiseuille's law conductance rises with the fourth power of radius, so a fourfold rise in radius raises flow 256-fold at the same pressure [S1, high]. In haemorrhage, sympathetic arteriolar constriction lowers conductance in skin, gut and kidney, holding arterial pressure while diverting flow to heart and brain [S1, high]. Membrane: ionic current I_i = g_i (V_m − E_i); at rest potassium conductance dominates, so the resting potential lies near E_K (about −94 mV for K+ concentrations of 4 and 140 mmol/L) [S1, high] [S2, high].

## 9. Failure and pathophysiology
Too little vascular conductance: hypertension, vasospasm, critical stenosis (flow falls steeply as radius falls). Too much: vasodilatory (distributive) shock, where low systemic vascular resistance lowers MAP despite high cardiac output [S1, high] [S3, high]. Airways: bronchoconstriction lowers airway conductance. Reasoning failure: inferring resistance from a single pressure without flow, or treating Poiseuille's law as exact for pulsatile, non-Newtonian blood in branching vessels. [authoring judgment]

## 10. Observables and measurement
Systemic vascular resistance = 80 × (MAP − CVP)/CO in dyn·s·cm⁻⁵ with MAP and CVP in mmHg and CO in L/min [S4, high]. Airway resistance by body plethysmography or ventilator occlusion manoeuvres (cmH2O·s/L). Membrane conductance by voltage clamp (siemens per area) [S2, high]. Diffusing capacity for carbon monoxide (mL/min/mmHg) as a lung transfer conductance. Every resistance is computed from a flux and a driving force, so its error combines both. [authoring judgment]

## 11. Temporal behaviour
Vascular conductance changes within seconds (baroreflex, local metabolites) and over weeks (vascular remodelling, angiogenesis) [S1, high]. Ion channel conductances change in milliseconds with gating [S2, high]. A conductance with a capacitance gives an exponential approach with time constant C/G. [authoring judgment]

## 12. Clinical reasoning use
Question: is low flow (or low pressure) due to the driving force or to the conductance? It separates vasodilatory from cardiogenic and hypovolaemic shock (SVR low versus high), and explains why a small change in vessel radius has large effects. Ignoring it leads to treating pressure as flow (a normal MAP with intense vasoconstriction can hide low organ flow). [authoring judgment]

## 13. Intervention and pharmacological evidence
Noradrenaline raises systemic vascular resistance through alpha-1 vasoconstriction and is the first-line vasopressor in septic shock, titrated to an initial MAP target of 65 mmHg [Evidence: guideline] [S3, high]. Vasodilators (nitrates, calcium channel blockers) raise vascular conductance and lower afterload [Evidence: mechanistic] [S5, high]. Bronchodilators raise airway conductance. [Evidence: mechanistic] [S5, high]

## 14. Non-biological realization
Link bandwidth or capacity per unit demand pressure, thermal conductance of a heat sink, and the learning rate as a conductance from loss gradient to parameter update (Δθ = −η ∇L) [authoring judgment]. Mapping kind: identity/reuse for electrical and thermal conductance (same mathematics, physical units differ); heuristic for learning rate, TM0.

## 15. Mathematical representation
General: J = G·Δψ, R = 1/G [S6, high]. Ohm: I = G·ΔV (siemens). Poiseuille (laminar, Newtonian, rigid tube): Q = ΔP·π r⁴/(8 η L), so R = 8 η L/(π r⁴) [S1, high]. Fick (membrane): Φ = (D·A/Δx)·Δc, permeability-area product PS = D·A/Δx [S6, high]. Fourier: q = (k·A/Δx)·ΔT. Darcy: Q = (κ A/μ)·ΔP/L. Series resistances add, parallel conductances add [S1, high]. Starling filtration: J_v = K_f[(P_c − P_i) − σ(π_c − π_g)], with K_f a hydraulic conductance. Ionic: I_i = g_i (V_m − E_i) [S2, high].

## 16. Parameters and ranges
- total peripheral resistance, adult at rest | R_TPR | about 1 | mmHg·s/mL | [S1, high]
- conversion of resistance units | k_dyn | 80 | dyn·s·cm⁻⁵ per mmHg·min/L | [S4, high]
- radius exponent of Poiseuille conductance | n_r | 4 | dimensionless | [S1, high]
- potassium equilibrium potential, K+ 4 out and 140 in mmol/L | E_K | about −94 | mV | [S1, high]
- ionic current through a conductance | I_i | g_i·(V_m − E_i) | A | [S2, high]

## 17. Computational realization
A `Conductance` value `{element_ref, flux_kind, force_kind, form, value, is_resistance, unit, operating_range, normalization, time}`. RT04 (type and unit checker) converts resistance units (Wood units, dyn·s·cm⁻⁵, PRU) and refuses mixed indexed and non-indexed values; RT07 (reasoning engine) composes series and parallel elements and computes flux from driving force; RT11 (monitor) tracks derived SVR during vasopressor titration. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Conductance in its source basis; it is a coefficient inside the state models that predicates read, not a predicate argument.

## 19. Executable check
`check_conductance(g)` refuses a value without declared flux and force kinds, a negative passive conductance, or a derived resistance computed from pressure without a measured flux; it refuses arithmetic between resistances in different units without conversion.

## 20. Falsifier
If, within the declared operating range, flux through the element did not change in proportion to imposed changes in driving force (beyond measurement error), the element does not have a conductance in the declared form, and the linear coefficient in the record is wrong for it.

## 21. Competency questions
- Is this low blood pressure due to low conductance-adjusted flow (cardiac output) or to high conductance (vasodilation)?
- How much does flow change for a given change in vessel radius?
- What flux does this driving force produce through this membrane or vascular bed?

## 22. Axiom bindings
- A34 Semantic determinacy: flux kind, force kind and units are declared.
- A42 Measurement determinacy: derived resistances carry the procedure (thermodilution CO, invasive MAP).
- A43 Unit compatibility: resistance units are converted before comparison.
- A53 Scale binding: channel, vessel and whole-circulation conductances are distinct.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on blood flow, pressure and resistance, membrane potentials and nervous regulation of the circulation; chapter/page to confirm.
- S2: Hille B, 2001, Ion Channels of Excitable Membranes, 3rd edition, Sinauer; chapters on classical biophysics; page to confirm.
- S3: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: Marino PL, 2014, Marino's The ICU Book, 4th edition, Wolters Kluwer; chapter on haemodynamic monitoring (derived variables); page to confirm.
- S5: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; chapters on vasodilators and bronchodilators; edition and page to confirm.
- S6: Bird RB, Stewart WE and Lightfoot EN, 2002, Transport Phenomena, 2nd edition, John Wiley & Sons; chapters on molecular transport laws; chapter/page to confirm.

## 24. Known gaps and limitations
Release finding: the definition lists Ohm, Fick, Fourier and Darcy-Poiseuille forms as one coefficient; their units differ, so a profile must fix the form per instance (the record makes form a required attribute). Biological conductances are often non-linear (rectifying channels, pressure-dependent vessel radius), so "relating flux to driving force" holds locally. Wanted relation: "proportionality coefficient of" from a coefficient to the flux it scales; BCSOR:025 contributes to is used as the nearest fit. The translation note's "learning rate as conductance" is a heuristic analogy and should be flagged as such (Analogy BCSO:0216).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
