---
id: BCSO:0577
label: Clearance
module: M21
parent: BCSO:0603
constraints: A43, A45, A53, A39
predicates: none
links:
  - BCSOR:077 BCSO:0240 | clearance has the quantity kind volumetric flow rate (volume per time)
  - BCSOR:079 BCSO:0242 | clearance carries a unit such as L/h, L/min or mL/min/kg
  - BCSOR:101 BCSO:0580 | derived from: clearance is computed from an exposure metric, CL = F x Dose / AUC
  - BCSOR:101 BCSO:0575 | derived from: the dose term comes from the recorded administration events
  - BCSOR:027 BCSO:0016 | clearance is moderated by system state: hepatic and renal blood flow fall in shock
  - BCSOR:032 BCSO:0104 | clearance estimates carry uncertainty and between-patient variability
---
# BCSO:0577 Clearance

## 1. Identity
ID BCSO:0577, label Clearance, module M21 Pharmacokinetics & Exposure, parent BCSO:0603 Kinetic parameter (RC-3.0 Tier 1 addition).
Definition: "Proportionality constant between elimination rate and concentration, expressed as volume of reference fluid cleared per unit time."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A quantity (a model parameter, an information content entity) that summarizes a disposition capacity of the system. Parent Kinetic parameter (BCSO:0603) fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a clearance value for one agent, one reference fluid (plasma or blood), one model and one population or patient: noradrenaline plasma metabolic clearance 3.1 L/min [S1, high].
- Volume of distribution BCSO:0583: relates amount to concentration; clearance relates rate of elimination to concentration. Test: units (volume versus volume per time).
- Elimination half-life BCSO:0578: derived from both, t1/2 = 0.693·V/CL. Half-life is not a measure of elimination capacity: a drug with large V can have a long half-life despite high clearance.
- Elimination rate constant k: CL/V, units 1/time.
- Flux BCSO:0853: the elimination rate itself (amount per time); clearance is the rate divided by concentration.
- Organ clearance (hepatic, renal) are additive parts of total clearance.

## 4. Necessary conditions
- First-order (linear) elimination over the declared concentration range. With saturable elimination clearance varies with concentration and a single value is wrong.
- A declared reference fluid (plasma or blood). Plasma and blood clearance differ by the blood-to-plasma ratio.
- A declared model and population or patient.

## 5. Required attributes
- `agent_ref`, `value`, `unit`, `reference_fluid`, `route_basis` (CL or CL/F), `model_ref`, `population_ref` or `patient_ref`, `regime`, `covariates` (weight, renal function, hepatic flow), `variability` (CV percent), `time`.

## 6. Connections
- is_a BCSO:0603 Kinetic parameter (parent).
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: volumetric flow rate.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: L/min for noradrenaline, mL/min for creatinine clearance.
- derived from (BCSOR:101) BCSO:0580 Exposure metric: AUC.
- derived from (BCSOR:101) BCSO:0575 Administration event: dose delivered.
- moderated by (BCSOR:027) BCSO:0016 System state: hypoperfusion lowers flow-limited clearance.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: population variability and estimation error.
- Incoming: BCSO:0578 Elimination half-life is derived from it.
- Wanted: BCSO:0619 Extraction ratio (Tier 3) and BCSO:0597 Elimination (Tier 2).

## 7. Domain profile bindings
In a CDISC SDTM PP (pharmacokinetic parameters) profile, total clearance after IV dosing maps to the PK parameter test code CLO (total clearance, observed) and after extravascular dosing to CLFO [S7, moderate].

## 8. Physiological exemplar
Noradrenaline average metabolic clearance 3.1 L/min [S1, high], far exceeding hepatic blood flow (about 1.5 L/min) because COMT, MAO and neuronal and extraneuronal uptake operate throughout the body [S2, moderate]. Under constant infusion, C_ss = R/CL: a 0.1 microgram/kg/min infusion in a 70 kg adult (7 microgram/min) raises plasma noradrenaline by about 7/3.1 = 2.3 microgram/L (2300 pg/mL) above the endogenous level. [authoring judgment]

## 9. Failure and pathophysiology
In shock, clearance changes by mechanism. For high-extraction drugs hepatic clearance approaches hepatic blood flow (CL_H = Q_H·f_u·CL_int/(Q_H + f_u·CL_int)), so splanchnic vasoconstriction and low cardiac output reduce it [S3, high]. Renal clearance falls with GFR in hypoperfusion and acute kidney injury; early sepsis may show augmented renal clearance [S4, moderate]. Vasopressor clearance itself may change in shock, but in practice titration to effect absorbs that uncertainty [S5, moderate]. The reasoning failure is reading a falling clearance as a stable patient state; it reflects falling organ perfusion. [authoring judgment]

## 10. Observables and measurement
Estimated as F·Dose/AUC from serial concentrations, as R/C_ss during constant infusion, or from population models with covariates. Creatinine clearance (mL/min) is a measured or estimated endogenous clearance used as a covariate for renally cleared drugs [S6, high].

## 11. Temporal behaviour
A parameter, but not a constant: in critical illness it drifts over hours to days as perfusion and organ function change, and returns as they recover. [authoring judgment] Steady-state concentration responds to a clearance change with the half-life time scale [S6, high].

## 12. Clinical reasoning use
Question: what maintenance rate holds the exposure I want? Maintenance rate = CL × C_target [S6, high]. Ignoring it produces accumulation of renally cleared drugs in AKI and under-exposure in augmented clearance. [authoring judgment]

## 13. Intervention and pharmacological evidence
Dose adjustment of renally cleared drugs to estimated creatinine clearance is standard labelling practice [Evidence: guideline] [S6, high]. Therapeutic drug monitoring to compensate for altered clearance in critical illness is supported by PK studies [Evidence: observational] [S4, moderate].

## 14. Non-biological realization
Eviction throughput of a cache or queue per unit occupancy: items removed per second divided by items present, expressed as effective capacity swept per second. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Elimination rate = CL × C. From mass balance after an IV dose, CL = F·Dose / AUC_0→∞; at steady state under infusion R, CL = R / C_ss. Total clearance is the sum of organ clearances, CL = CL_H + CL_R + CL_other. Organ clearance CL_organ = Q·E with E the extraction ratio; hepatic well-stirred model CL_H = Q_H·f_u·CL_int / (Q_H + f_u·CL_int) [S3, high] [S6, high].

## 16. Parameters and ranges
- noradrenaline average metabolic clearance | CL_NE | 3.1 | L/min | [S1, high]
- adult hepatic blood flow, resting | Q_H | about 1.5 | L/min | [S2, moderate]
- normal adult creatinine clearance | CrCl | about 90 to 130 | mL/min | [S6, moderate]
- steady-state rise in plasma noradrenaline at 7 microgram/min | dC_ss_NE | about 2.3 | microgram/L | [authoring judgment]

## 17. Computational realization
A typed `KineticParameter(kind=clearance)` with unit, reference fluid, model, population and regime. RT04 (type and unit checker) refuses arithmetic mixing CL and CL/F or L/h with mL/min/kg without conversion (A43); RT05 (semantic validator) flags a clearance from a non-matching regime (A39, A45); RT07 (reasoning engine) computes maintenance rates and C_ss. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Clearance feeds predicted exposure used in P017 ReassessmentRequired (was exposure adequate before declaring nonresponse?). [authoring judgment]

## 19. Executable check
`clearance(dose, auc, F)` returns CL with unit. It refuses an AUC that is not extrapolated to infinity for a single dose (or not a steady-state dosing-interval AUC), refuses missing F for non-IV routes, refuses a clearance claimed in the nonlinear range, and refuses unit-incompatible inputs.

## 20. Falsifier
If measured steady-state concentrations under several constant infusion rates of the same agent in the same patient did not scale linearly with rate, a single clearance value would be the wrong representation for that agent in that range.

## 21. Competency questions
- What maintenance infusion rate gives a target steady-state concentration in this patient?
- Has hypoperfusion or kidney injury reduced clearance enough to require dose change?
- Is this drug's clearance flow-limited or capacity-limited?

## 22. Axiom bindings
- A43 Unit compatibility: CL in L/min and mL/min/kg are not compared without conversion.
- A45 Reference contextuality: a clearance value names the population and regime it came from.
- A53 Scale binding: whole-body clearance is distinct from organ clearance.
- A39 Model-error allowance: healthy-population clearance is out of distribution in shock.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; hepatic circulation and adrenergic transmitter removal (chapter/page to confirm).
- S3: Wilkinson GR and Shand DG, 1975, Commentary: a physiological approach to hepatic drug clearance, Clinical Pharmacology and Therapeutics 18(4):377 to 390.
- S4: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.
- S5: Beloeil H, Mazoit JX, Benhamou D and Duranteau J, 2005, Norepinephrine kinetics and dynamics in septic shock and trauma patients, British Journal of Anaesthesia 95(6):782 to 788.
- S6: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S7: CDISC, SDTM Controlled Terminology, PK Parameters Test Code (PKPARMCD) codelist (version to confirm).

## 24. Known gaps and limitations
The definition assumes linear elimination; saturable (Michaelis-Menten) agents need a concentration-dependent clearance, which the class does not cover. The label clearance (3.1 L/min) with Vd 8.8 L gives t1/2 about 2.0 min, against the label's 2.4 min; values likely come from different studies. Wanted links: extraction ratio BCSO:0619 (Tier 3) and Elimination BCSO:0597 (Tier 2).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
