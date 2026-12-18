---
id: BCSO:0421
label: Maintenance dose
module: M09
parent: BCSO:0141
constraints: A34, A42, A43
predicates: none
links:
  - BCSOR:001 BCSO:0402 | part of: the maintenance dose is the sustained element of a dosing regimen
  - BCSOR:101 BCSO:0577 | derived from: its rate is computed from clearance, maintenance rate = CL·C_ss/F
  - BCSOR:101 BCSO:0581 | derived from: its rate is computed from the declared exposure target
  - BCSOR:101 BCSO:0588 | derived from: for a non-intravenous route its rate is divided by bioavailability
  - BCSOR:008 BCSO:0307 | has target: the maintenance rate is chosen to hold the steady state at which input equals elimination
  - BCSOR:018 BCSO:0152 | constrained by: the steady-state peak and trough it produces must lie within the therapeutic window
---
# BCSO:0421 Maintenance dose

## 1. Identity
ID BCSO:0421, label Maintenance dose, module M09 Intervention & Treatment Logic, release parent BCSO:0141 Dose or intensity.
Release definition (RC-3.0 draft, Tier 2): "Dose rate chosen to replace elimination and hold target steady-state exposure, scaled to clearance."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a dose rate (an infusion rate, or a dose per dosing interval) specified as the sustained element of a regimen. Parent Dose or intensity fits. [authoring judgment]

## 3. Scope and distinctions
An instance carries agent, target (average steady-state concentration or AUC), clearance used, bioavailability, interval, and the resulting rate. The noradrenaline label gives an average maintenance rate of 2 to 4 micrograms/min [S3, moderate]; with CL_NE 3.1 L/min that rate sustains a plasma rise of about 0.65 to 1.3 micrograms/L above endogenous levels [S3, high] [authoring judgment].
- Loading dose BCSO:0420: scaled to Vd, given once to reach the target. Test: is the quantity a rate that replaces elimination?
- Dose adjustment BCSO:0401: changes the maintenance rate when clearance changes (renal or hepatic failure, shock) [S2, high].
- Titration rule BCSO:0409: for response-targeted drugs the rate is set by feedback; the label "maintenance" then names the rate at which titration settles, not one computed from CL.
- Dosing regimen BCSO:0402: the whole specification; maintenance is one part.

## 4. Necessary conditions
- A declared steady-state target (concentration, AUC, or response settled under titration).
- A clearance (or apparent clearance CL/F) from which the rate is computed, or a titration history at steady state.
- Continuous infusion or a repeated dose at a fixed interval.

## 5. Required attributes
- `agent_ref`, `target` (C_ss, C_ss_avg or AUC24, with unit), `CL` with unit and basis (population, covariate-scaled, individual estimate), `F`, `interval` τ or `infusion: continuous`, `rate` or `dose_per_interval`, `peak_trough_check` against the therapeutic window, `renal_hepatic_adjustment` rule.

## 6. Connections
- is_a Dose or intensity BCSO:0141 (release parent, M09).
- part of (BCSOR:001) BCSO:0402 Dosing regimen.
- derived from (BCSOR:101) BCSO:0577 Clearance: CL_NE 3.1 L/min.
- derived from (BCSOR:101) BCSO:0581 Exposure target.
- derived from (BCSOR:101) BCSO:0588 Bioavailability: F_iv = 1.
- has target (BCSOR:008) BCSO:0307 Steady state: input rate equals elimination rate.
- constrained by (BCSOR:018) BCSO:0152 Therapeutic window: peak and trough within the window.
- Incoming: Loading dose BCSO:0420 precedes it.

## 7. Domain profile bindings
In a medication profile, a maintenance dose maps to an HL7 FHIR Dosage element with doseAndRate and timing repeat [authoring judgment]; the neutral class carries no code.

## 8. Physiological exemplar
Noradrenaline in septic shock: the label starting rate is 8 to 12 micrograms/min and the average maintenance 2 to 4 micrograms/min [S3, moderate]; in practice the rate is titrated to MAP 65 mmHg rather than computed from a concentration target [S4, high]. Shock lowers hepatic and renal perfusion and so can lower the clearance of high-extraction and renally cleared drugs, which raises the steady state reached by an unchanged maintenance rate [S5, moderate]. Vancomycin is the exposure-targeted contrast: maintenance is chosen to give AUC24 400 to 600 mg·h/L (assuming MIC 1 mg/L), and the daily dose scales with clearance, which tracks renal function [S6, high].

## 9. Failure and pathophysiology
Failures: keeping a maintenance rate unchanged when clearance falls (accumulation and toxicity, as with renally cleared drugs in acute kidney injury) or rises (augmented renal clearance in young critically ill patients, under-exposure) [S5, moderate]; scaling maintenance to Vd instead of CL; and judging maintenance before steady state (4 to 5 half-lives) is reached [S2, high].

## 10. Observables and measurement
At steady state: trough or average concentration, or AUC from two levels or Bayesian estimation; for response-targeted drugs, the settled response and the rate at which it settles [S2, high] [S6, high]. Clearance is estimated from the steady-state rate and concentration, CL = R/C_ss [S2, high].

## 11. Temporal behaviour
Without a load, maintenance reaches about 94 to 97 percent of steady state after 4 to 5 half-lives [S2, high]: about 10 to 12 minutes for noradrenaline, a day or more for vancomycin in renal impairment [S3, high] [S6, high]. A change of maintenance rate takes the same time to reach its new steady state.

## 12. Clinical reasoning use
Question: what rate replaces what the body eliminates, so that exposure holds at target, and must it change because clearance has changed? Ignoring the class leaves dose unadjusted in renal or hepatic failure and in shock; the why_needed draft (core of chronic dosing and of renal and hepatic adjustment) holds [S1, high].

## 13. Intervention and pharmacological evidence
Maintenance rate = CL·C_ss/F is standard pharmacokinetics [Evidence: mechanistic] [S2, high]. Vancomycin maintenance by AUC24 400 to 600 mg·h/L with renal-function-based adjustment [Evidence: expert consensus] [S6, high]. Noradrenaline titrated to MAP 65 mmHg rather than to a concentration [Evidence: guideline] [S4, high].

## 14. Non-biological realization
A steady trickle of input matching a leak: a token-bucket refill rate set equal to the expected consumption rate so the bucket level holds, or a heater power set to the building's heat-loss rate at the target temperature. The release note calls it sustained input matching decay to hold a level [S1, high]. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Continuous infusion: R = CL·C_ss/F; with endogenous production R_endo, C_ss = (F·R + R_endo)/CL [S2, high]. Intermittent dosing: D_M = CL·C_ss,avg·τ/F; AUC_τ,ss = F·D_M/CL [S2, high]. Renal adjustment by proportional scaling D_M,new = D_M·CL_new/CL_old under linear kinetics [S2, high].

## 16. Parameters and ranges
- noradrenaline average metabolic clearance | CL_NE | 3.1 | L/min | [S3, high]
- noradrenaline label average maintenance rate | r_maint | 2 to 4 | micrograms/min | [S3, moderate]
- steady-state plasma noradrenaline rise sustained by the label maintenance rate | dC_ss_NE_maint | about 0.65 to 1.3 | microgram/L | [authoring judgment]
- noradrenaline mean half-life | t_half_NE | about 2.4 | min | [S3, high]
- vancomycin AUC24/MIC target for serious MRSA infection | AUC_MIC_target_vanc | 400 to 600 | mg·h/L per mg/L | [S6, high]
- maintenance rate formula | R_maint | CL·C_ss/F | amount per time | [S2, high]

## 17. Computational realization
A `MaintenanceDose` element in a `DosingRegimen`, computed by a dose calculator from target, CL and F, or recorded as the settled rate of a titrated regimen. RT04 (type and unit checker) refuses arithmetic with incompatible units (L/min × micrograms/L = micrograms/min; A43); RT11 (monitor) flags a clearance change (creatinine, hepatic flow) that invalidates the rate; RT08 (planner) proposes dose adjustment. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names the maintenance dose; its administrations are actions checked by P007 ActionAdmissible as regimen content.

## 19. Executable check
`validate_maintenance(d)` refuses a maintenance computed from Vd; refuses one without CL basis and F; refuses a rate whose predicted steady-state peak or trough lies outside the therapeutic window; refuses to judge response before about 4 half-lives at the current rate; and refuses an unchanged rate when the profile's clearance covariate has moved beyond its threshold.

## 20. Falsifier
If, for a drug with linear kinetics, measured steady-state concentrations under maintenance rate R systematically differed from F·R/CL by more than the uncertainty of CL, the scaling to clearance in this record would be wrong for that drug.

## 21. Competency questions
- What rate holds the target steady state, given this patient's clearance and route?
- Has clearance changed so that the rate must change?
- Has steady state been reached, so that response can be judged?

## 22. Axiom bindings
- A34 Semantic determinacy: target, CL, F, interval and rate are typed.
- A42 Measurement determinacy: concentrations, clearances and rates carry quantity kind and unit.
- A43 Unit compatibility: the formula is computed only with compatible units.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0421.
- S2: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins; edition and page to confirm.
- S3: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, sections 2 and 12.3 (as cited in the M21 records; not opened in this session).
- S4: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Smith BS, Yogaratnam D, Levasseur-Franklin KE, Forni A and Fong J, 2012, Introduction to drug pharmacokinetics in the critically ill patient, Chest 141(5):1327 to 1336.
- S6: Rybak MJ, Le J, Lodise TP et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline and review, American Journal of Health-System Pharmacy 77(11):835 to 864.

## 24. Known gaps and limitations
Release finding: the definition fits exposure-targeted drugs; for response-targeted drugs (vasopressors) the maintenance rate is the settled output of a titration rule, not a rate computed from CL, and the class should allow both. Noradrenaline has endogenous production, so a plasma rise, not total concentration, is what R/CL predicts. The steady-state rise dC_ss_NE_maint (0.65 to 1.3 micrograms/L) is arithmetic from the label rate and CL_NE, labelled authoring judgment; it was not measured. The micrograms/min symbol r_maint is the one used in BCSO:0402.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
