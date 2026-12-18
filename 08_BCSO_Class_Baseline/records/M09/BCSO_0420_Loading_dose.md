---
id: BCSO:0420
label: Loading dose
module: M09
parent: BCSO:0141
constraints: A19, A34, A42, A43
predicates: none
links:
  - BCSOR:001 BCSO:0402 | part of: a loading dose is the initial structural element of a dosing regimen that has one
  - BCSOR:044 BCSO:0421 | precedes: the loading dose comes before the maintenance dose, which then holds the exposure it reached
  - BCSOR:101 BCSO:0583 | derived from: its size is computed from the volume of distribution, D_L = C_target·Vd/F
  - BCSOR:101 BCSO:0581 | derived from: its size is computed from the declared exposure target concentration
  - BCSOR:101 BCSO:0588 | derived from: for a non-intravenous route its size is divided by bioavailability
  - BCSOR:018 BCSO:0152 | constrained by: the peak produced by the loading dose must stay below the toxic edge of the therapeutic window
---
# BCSO:0420 Loading dose

## 1. Identity
ID BCSO:0420, label Loading dose, module M09 Intervention & Treatment Logic, release parent BCSO:0141 Dose or intensity.
Release definition (RC-3.0 draft, Tier 2): "Initial dose or doses chosen to reach target exposure rapidly, scaled to volume of distribution rather than clearance."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a dose quantity (amount, route, timing) specified as the opening element of a regimen. Parent Dose or intensity fits. [authoring judgment]

## 3. Scope and distinctions
An instance carries the agent, target concentration, volume of distribution used, bioavailability for the route, the resulting amount, and whether it is given at once or divided. Vancomycin in critically ill adults: a loading dose of 20 to 35 mg/kg actual body weight, not above 3000 mg, may be considered to reach target exposure quickly [S4, moderate].
- Maintenance dose BCSO:0421: a dose rate that replaces elimination, scaled to clearance. Test: is the amount set by how much drug must fill the body (Vd) or by how fast it leaves (CL)?
- Bolus administration event: an administration event BCSO:0575 can deliver a loading dose, but any bolus is not one; a rescue bolus to treat a response is not chosen to reach a steady exposure.
- Dose adjustment BCSO:0401: a change to a running regimen after kinetic parameters change; a re-load after a dose is missed or the target rises is a loading dose computed on the gap, C_target − C_current.
- Titration rule BCSO:0409: approaches a response target stepwise; a load jumps to an exposure target at once.

## 4. Necessary conditions
- A declared exposure target.
- A volume of distribution (and bioavailability for the route) from which the amount is computed.
- Administration before, or at the start of, the maintenance phase.
- A reason to reach the target faster than the 4 to 5 half-lives that maintenance alone would take [S2, high].

## 5. Required attributes
- `agent_ref`, `C_target` with unit, `Vd` with unit and basis (population, per kg, individual estimate), `F` for the route, `amount`, `divided` (number and interval of fractions, if any), `rate_of_administration`, `peak_check` against the therapeutic window, `C_current` for a re-load.

## 6. Connections
- is_a Dose or intensity BCSO:0141 (release parent, M09).
- part of (BCSOR:001) BCSO:0402 Dosing regimen: the opening element of a loaded regimen.
- precedes (BCSOR:044) BCSO:0421 Maintenance dose.
- derived from (BCSOR:101) BCSO:0583 Volume of distribution: noradrenaline Vd_NE 8.8 L.
- derived from (BCSOR:101) BCSO:0581 Exposure target: the concentration to reach.
- derived from (BCSOR:101) BCSO:0588 Bioavailability: F_iv = 1 for intravenous dosing.
- constrained by (BCSOR:018) BCSO:0152 Therapeutic window: the peak must not cross the toxic edge.

## 7. Domain profile bindings
In a medication profile, a loading dose maps to the first element of an HL7 FHIR Dosage sequence with its own dose and timing [authoring judgment]; the neutral class carries no code.

## 8. Physiological exemplar
Noradrenaline shows why a loading dose is usually unnecessary for a short half-life drug: with Vd_NE 8.8 L, CL_NE 3.1 L/min and a half-life of about 2.4 minutes, an infusion reaches near steady state in about 10 to 12 minutes without a load [S3, high]. The formula would give D_L = 2.3 micrograms/L × 8.8 L / 1 ≈ 20 micrograms to jump at once to the plasma rise that a 7 micrograms/min infusion produces at steady state; that figure is arithmetic on label parameters, not a label dose, and the noradrenaline label gives no bolus [authoring judgment] [S3, high]. Vancomycin, with a half-life of several hours in normal renal function and longer in renal failure, is the contrasting case where a load is used [S4, moderate].

## 9. Failure and pathophysiology
Failures: omitting a load for a long half-life drug, so the target is reached only after days; computing it from clearance instead of Vd; giving it too fast for a multi-compartment drug, so the peak in the central compartment overshoots before distribution (the reason lidocaine and phenytoin loads are given slowly or divided) [S2, high]; and failing to rescale Vd in critical illness, where fluid resuscitation and capillary leak enlarge the volume of hydrophilic drugs [S5, moderate].

## 10. Observables and measurement
A post-load concentration once distribution is complete confirms the load; a peak measured too early overestimates it. For drugs dosed to a response, the response after the load is the observable [S2, high]. The load is read from the order and administration record.

## 11. Temporal behaviour
A load reaches the target in the time it takes to administer and distribute, rather than the 4 to 5 half-lives maintenance alone needs [S2, high]. Its effect decays with the elimination half-life unless maintenance follows. A divided load spreads administration over minutes to hours to limit the peak.

## 12. Clinical reasoning use
Question: does this drug need to be at target now, and is its half-life long enough that maintenance alone would be too slow? Ignoring the class leaves a patient under-exposed for days on a long half-life drug, or overdosed when a load is repeated on top of an existing level; the why_needed draft (avoid waiting 4 to 5 half-lives) holds [S1, high].

## 13. Intervention and pharmacological evidence
Loading dose D_L = C_target·Vd/F is standard pharmacokinetic practice [Evidence: mechanistic] [S2, high]. Vancomycin loading 20 to 35 mg/kg in critically ill adults may be considered, per consensus guideline [Evidence: expert consensus] [S4, moderate]. Vd of hydrophilic drugs increases in critical illness, which argues for a larger load [Evidence: observational] [S5, moderate].

## 14. Non-biological realization
Pre-filling a cache or a thermal store before service starts: the amount needed is set by the store's capacity (its volume), not by its leak rate, and once full a smaller sustained input holds it. The release note calls this a warm-start priming input [S1, high]. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
One-compartment: D_L = C_target·Vd/F; re-load D_L = (C_target − C_current)·Vd/F [S2, high]. Multi-compartment: a load computed with the central volume V_c reaches C_target only transiently, and one computed with V_ss overshoots the central peak if given rapidly; the administration time T_load is chosen so that C_peak = D_L/(V_c) × g(T_load) stays below the toxic limit [S2, high] [authoring judgment].

## 16. Parameters and ranges
- noradrenaline volume of distribution | Vd_NE | 8.8 | L | [S3, high]
- intravenous bioavailability | F_iv | 1 | dimensionless | [S2, high]
- steady-state rise in plasma noradrenaline at 7 microgram/min, used as an illustrative target | dC_ss_NE | about 2.3 | microgram/L | [authoring judgment]
- illustrative noradrenaline loading amount from the formula, not a label dose | D_L_NE_illustrative | about 20 | microgram | [authoring judgment]
- vancomycin loading dose in critically ill adults, actual body weight | D_L_vanc | 20 to 35 | mg/kg | [S4, moderate]
- vancomycin loading dose ceiling | D_L_vanc_max | 3000 | mg | [S4, moderate]
- loading dose formula | D_L | C_target·Vd/F | amount unit | [S2, high]

## 17. Computational realization
A `LoadingDose` element in a `DosingRegimen`, computed by a dose calculator from C_target, Vd and F. RT04 (type and unit checker) refuses unit-inconsistent arithmetic (micrograms/L × L / dimensionless = micrograms; A43); RT09 (assurance kernel) refuses a load whose predicted peak exceeds the therapeutic window or that is ordered when C_current already meets the target; RT08 (planner) schedules the maintenance dose after it. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names the loading dose; it enters P007 ActionAdmissible as the dose content of the first administration event.

## 19. Executable check
`validate_loading_dose(d)` refuses a load without C_target, Vd and F; refuses a load computed from clearance; refuses a re-load that ignores a measured C_current; refuses a load whose predicted peak exceeds the toxic edge of the therapeutic window; and refuses a per-kg load without a weight and weight basis (actual, ideal, adjusted).

## 20. Falsifier
If, for a drug with linear one-compartment kinetics, the measured post-distribution concentration after a load computed as C_target·Vd/F systematically missed C_target by more than the uncertainty of Vd, the scaling to volume of distribution in this record would be wrong for that drug.

## 21. Competency questions
- Does this drug need a loading dose, given its half-life and how soon the target must be reached?
- What amount follows from target, Vd and F, and what peak will it produce?
- After a missed dose or a raised target, what re-load fills the gap?

## 22. Axiom bindings
- A19 Sequence semantics: load then maintenance is represented as ordered structure.
- A34 Semantic determinacy: target, Vd, F and amount are typed for deterministic computation.
- A42 Measurement determinacy: concentrations and volumes carry quantity kind and unit.
- A43 Unit compatibility: the formula is computed only with compatible units.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0420.
- S2: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins; edition and page to confirm.
- S3: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3 (as cited in the M21 records; not opened in this session).
- S4: Rybak MJ, Le J, Lodise TP et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline and review, American Journal of Health-System Pharmacy 77(11):835 to 864.
- S5: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.

## 24. Known gaps and limitations
Release finding: "scaled to volume of distribution rather than clearance" holds for one-compartment kinetics; for multi-compartment drugs the choice between central volume and steady-state volume, and the administration time, matter as much as the scaling, and the definition could say so. For response-targeted drugs such as vasopressors there is no exposure load; "push-dose" pressor boluses are rescue doses, not loading doses, and fall outside this class. The noradrenaline loading amount is illustrative arithmetic on label parameters (Vd_NE, dC_ss_NE from the M21 records) and is not a clinical recommendation. Vancomycin loading values are from the 2020 consensus; the record did not open the article in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
