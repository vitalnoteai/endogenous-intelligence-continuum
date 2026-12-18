---
id: BCSO:0583
label: Volume of distribution
module: M21
parent: BCSO:0603
constraints: A43, A45, A39
predicates: none
links:
  - BCSOR:079 BCSO:0242 | volume of distribution carries a volume unit (L or L/kg)
  - BCSOR:077 BCSO:0240 | volume of distribution has the quantity kind volume
  - BCSOR:103 BCSO:0301 | is about: Vd relates total amount to concentration in the declared reference compartment
  - BCSOR:027 BCSO:0016 | Vd is moderated by system state: capillary leak and resuscitation fluid expand it in shock
  - BCSOR:032 BCSO:0104 | Vd estimates carry uncertainty and between-patient variability
---
# BCSO:0583 Volume of distribution

## 1. Identity
ID BCSO:0583, label Volume of distribution, module M21 Pharmacokinetics & Exposure, parent BCSO:0603 Kinetic parameter (RC-3.0 Tier 1 addition).
Definition: "Apparent proportionality constant relating total amount of agent in a system to its concentration in the reference compartment."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A model parameter (information content entity), apparent rather than anatomical: it is the volume the agent would occupy at the reference concentration, and can exceed total body water. Parent Kinetic parameter (BCSO:0603) fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a Vd for one agent, reference fluid, model and population: noradrenaline 8.8 L [S1, high].
- Compartment BCSO:0301: a modelled region. Vd is a parameter of the model; it equals a physical volume only for agents confined to that space.
- Clearance BCSO:0577: volume per time; Vd is volume.
- V1, Vss, Vz (Varea): central volume, steady-state volume and terminal-phase volume differ in multi-compartment models; the record names which.
- Body fluid volumes (plasma about 3 L, ECF about 14 L, total body water about 42 L in a 70 kg adult) are physical references for interpreting Vd [S2, high].

## 4. Necessary conditions
- A declared reference compartment and fluid (plasma).
- A declared model, and which volume (V1, Vss, Vz).
- Linear binding and distribution over the concentration range.

## 5. Required attributes
- `agent_ref`, `value`, `unit` (L or L/kg), `volume_kind` (V1, Vss, Vz), `reference_fluid`, `model_ref`, `population_ref` or `patient_ref`, `regime`, `variability`.

## 6. Connections
- is_a BCSO:0603 Kinetic parameter (parent).
- has unit (BCSOR:079) BCSO:0242 and has quantity kind (BCSOR:077) BCSO:0240.
- is about (BCSOR:103) BCSO:0301 Compartment: concentration is measured in the central (plasma) compartment.
- moderated by (BCSOR:027) BCSO:0016 System state: shock with capillary leak and fluid resuscitation.
- has uncertainty (BCSOR:032) BCSO:0104.
- Incoming: BCSO:0578 Elimination half-life is derived from it.
- Wanted: BCSO:0594 Distribution (Tier 2) and BCSO:0420 Loading dose (Tier 2).

## 7. Domain profile bindings
In a CDISC SDTM PP profile, VZO (volume of distribution, terminal phase, observed) and VSSO (volume at steady state, observed) are the matching PK parameter test codes [S5, moderate].

## 8. Physiological exemplar
Noradrenaline Vd 8.8 L, about 25 percent protein bound [S1, high]: between plasma volume and extracellular fluid volume, consistent with a hydrophilic catecholamine largely confined to extracellular space plus uptake [S2, high] [authoring judgment]. Loading dose = C_target × Vd; for noradrenaline this is rarely used because steady state arrives within minutes [S1, high].

## 9. Failure and pathophysiology
In shock and sepsis, capillary leak and large-volume resuscitation expand the Vd of hydrophilic drugs (beta-lactams, aminoglycosides, vancomycin), lowering early concentrations after standard loading doses [S3, moderate]. Hypoalbuminaemia increases unbound fraction and can raise Vd of highly bound drugs [S3, moderate]. The reasoning failure is reducing a loading dose for organ dysfunction; loading depends on Vd, not clearance. [authoring judgment]

## 10. Observables and measurement
Estimated as Dose/C_0 after an IV bolus (back-extrapolated), as CL/λz for Vz, or as CL × MRT for Vss, from serial concentrations [S4, high].

## 11. Temporal behaviour
Changes over hours to days in critical illness with fluid balance and capillary integrity, and returns as oedema resolves. [authoring judgment]

## 12. Clinical reasoning use
Question: how much do I need to give to reach a target concentration now? Ignoring Vd changes in sepsis produces under-dosed first doses of antibiotics in the patients who most need them [S3, moderate].

## 13. Intervention and pharmacological evidence
Full or increased loading doses of hydrophilic antibiotics in septic shock, regardless of renal function, are supported by PK studies [Evidence: observational] [S3, moderate].

## 14. Non-biological realization
Ratio of total stored influence (entries in all cache tiers) to the influence visible in a measured channel (the front tier). Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Vd = A(t)/C_ref(t) at distribution equilibrium. Loading dose D_L = C_target × Vd / F. With f_u and f_uT the unbound fractions in plasma and tissue, V = V_p + V_T × f_u/f_uT [S4, high]. With clearance, k = CL/V and t1/2 = 0.693 V/CL.

## 16. Parameters and ranges
- noradrenaline volume of distribution | Vd_NE | 8.8 | L | [S1, high]
- adult plasma volume, 70 kg | V_plasma | about 3 | L | [S2, high]
- adult extracellular fluid volume, 70 kg | V_ECF | about 14 | L | [S2, high]
- adult total body water, 70 kg | V_TBW | about 42 | L | [S2, high]

## 17. Computational realization
A `KineticParameter(kind=volume, volume_kind)`. RT04 (type and unit checker) refuses mixing L and L/kg without weight; RT05 (semantic validator) refuses use of V1 where Vss or Vz is required and flags healthy-population Vd in a fluid-overloaded septic patient (A39, A45); RT07 (reasoning engine) computes loading doses. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Vd feeds predicted exposure after loading, an input to P017 ReassessmentRequired through exposure adequacy. [authoring judgment]

## 19. Executable check
`loading_dose(C_target, Vd, F)` refuses an unspecified volume kind, refuses L/kg without body weight, and refuses a Vd from a population whose regime does not match the patient without an explicit override.

## 20. Falsifier
If concentrations after equal doses did not scale inversely with measured Vd across patients with different fluid status, the apparent-volume representation would not be capturing distribution for that agent.

## 21. Competency questions
- What loading dose reaches the target concentration now?
- Has resuscitation expanded this patient's Vd for a hydrophilic drug?
- Is a long half-life in this patient due to a larger volume or lower clearance?

## 22. Axiom bindings
- A43 Unit compatibility: L and L/kg require a weight conversion.
- A45 Reference contextuality: a Vd names its population and regime.
- A39 Model-error allowance: healthy Vd is out of distribution after capillary leak and large-volume resuscitation.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; body fluid compartments chapter (chapter/page to confirm).
- S3: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S5: CDISC, SDTM Controlled Terminology, PK Parameters Test Code (PKPARMCD) codelist (version to confirm).

## 24. Known gaps and limitations
The definition does not distinguish V1, Vss and Vz; t1/2 = ln2·V/CL in BCSO:0578 holds with Vz. The interpretation that noradrenaline's 8.8 L reflects extracellular confinement plus uptake is authoring judgment. Wanted links: BCSO:0594 Distribution and BCSO:0420 Loading dose, Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
