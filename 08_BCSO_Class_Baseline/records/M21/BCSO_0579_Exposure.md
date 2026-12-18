---
id: BCSO:0579
label: Exposure
module: M21
parent: BCSO:0014
constraints: A02, A03, A53
predicates: none
links:
  - BCSOR:125 BCSO:0301 | exposure of: exposure is realized in a declared compartment, usually plasma as the reference compartment
  - BCSOR:125 BCSO:0001 | exposure of: the focal system receives the exposure over the declared interval
  - BCSOR:125 BCSO:0529 | exposure of: the pharmacological target is the site whose exposure drives effect
  - BCSOR:007 BCSO:0252 | in a causal model, the exposure is characterized by an exposure variable
  - BCSOR:098 BCSO:0288 | exposure to a hazardous agent or condition realizes contact with a hazard
---
# BCSO:0579 Exposure

## 1. Identity
ID BCSO:0579, label Exposure, module M21 Pharmacokinetics & Exposure, parent BCSO:0014 Process (RC-3.0 Tier 1 addition).
Definition: "The contact of a system with an agent, hazard or condition over time, characterized by route and by the amount, concentration or intensity present at a declared site."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A process: the time course of contact between an agent and a site. Parent Process (BCSO:0014) fits; the exposure is an unfolding contact, and its summaries are exposure metrics (BCSO:0580). [authoring judgment]

## 3. Scope and distinctions
An instance is the concentration-time course of an agent at a declared site over an interval: plasma noradrenaline from minute 0 to minute 120 of an infusion; alveolar oxygen fraction; environmental lead exposure.
- Exposure metric BCSO:0580: a summary (AUC, C_ss, Cmax) of the exposure. Test: is it a number or a time course?
- Exposure variable BCSO:0252: a role in a causal model. An exposure in an epidemiological sense may be a binary treatment, not a concentration.
- Administration event BCSO:0575 and Dose or intensity BCSO:0141: what was given. Exposure is what the site experiences after disposition; same dose, different exposure across patients.
- Hazard BCSO:0288: the agent or condition; exposure is the realized contact with it.

## 4. Necessary conditions
- A declared site (plasma, effect compartment, receptor, organ). Without it "concentration" is undefined.
- An agent, hazard or condition in contact with that site.
- An interval (A02). Exposure without time is a single concentration, which is a measurement, not an exposure.

## 5. Required attributes
- `agent_ref`, `site_ref`, `route`, `interval`, `profile` (C(t) predicted or observed), `sources` (administered and endogenous), `observation_refs[]`, `model_ref`.

## 6. Connections
- is_a BCSO:0014 Process (parent).
- exposure of (BCSOR:125) BCSO:0301 Compartment: plasma, the central compartment.
- exposure of (BCSOR:125) BCSO:0001 System: the patient.
- exposure of (BCSOR:125) BCSO:0529 Pharmacological target: alpha-1 adrenoceptors in vascular smooth muscle.
- has state variable (BCSOR:007) BCSO:0252 Exposure variable: in a causal analysis, exposure is represented by a variable.
- has hazard (BCSOR:098) BCSO:0288 Hazard: toxic or environmental exposure.
- Incoming: BCSO:0575 and BCSO:0576 contribute to it; BCSO:0580 is about it.

## 7. Domain profile bindings
Not warranted: exposure as a realized contact process has no clean external code; site concentrations are bound as LOINC observations in measurement records.

## 8. Physiological exemplar
During a noradrenaline infusion the plasma exposure is endogenous plus infused noradrenaline, rising to a new plateau within about 5 min with each rate change [S1, high]. At 7 microgram/min (0.1 microgram/kg/min, 70 kg) and clearance 3.1 L/min [S1, high], the infused contribution at steady state is about 2.3 microgram/L. [authoring judgment] Endogenous noradrenaline is already raised in shock by sympathetic activation, so the same infusion gives a different relative exposure in different patients [S2, moderate].

## 9. Failure and pathophysiology
Exposure fails to follow dose when delivery fails (infiltration), disposition changes (shock reduces clearance; resuscitation expands volume), or the site is not reached (poor tissue perfusion limits delivery to peripheral targets) [S3, moderate]. The reasoning failure is treating dose as exposure, and therefore treating nonresponse at adequate dose as resistance when exposure was inadequate (A20). [authoring judgment]

## 10. Observables and measurement
Plasma concentration by assay (catecholamines by HPLC or LC-MS/MS; drug levels for therapeutic drug monitoring), sampled at declared times; target-site exposure is rarely measured and is inferred through models. [authoring judgment] Each sample is an observation of exposure, not the exposure itself (A03).

## 11. Temporal behaviour
Rises after administration, plateaus under constant input after about 4 to 5 half-lives, decays after stopping; for intermittent dosing, oscillates between peak and trough [S4, high].

## 12. Clinical reasoning use
Question: did the system actually see enough of the agent? Before declaring nonresponse or resistance, exposure adequacy is checked; for drugs with TDM (vancomycin, aminoglycosides) it is measured. [authoring judgment]

## 13. Intervention and pharmacological evidence
Exposure-guided dosing (TDM) for vancomycin using AUC is recommended in a consensus guideline [Evidence: guideline] [S5, high]. For vasopressors, exposure is not measured and dose is titrated to response [Evidence: guideline] [S6, high].

## 14. Non-biological realization
The time series of a model's contact with specific inputs (training data from a source, adversarial prompts) or of a service's exposure to a load pattern. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
An exposure is a function C_site: [t_0, t_1] → R≥0 together with route and site. In the one-compartment model with input u(t), C(t) = (1/V)∫ u(s)·e^(−k(t−s)) ds + C_endo(t). Exposure metrics are functionals of C_site (AUC = ∫C dt, Cmax = sup C).

## 16. Parameters and ranges
- infused noradrenaline steady-state plasma increment at 0.1 microgram/kg/min, 70 kg | dC_ss_NE | about 2.3 | microgram/L | [authoring judgment]
- noradrenaline time to steady-state exposure | t_ss_NE | about 5 | min | [S1, high]
- fraction of steady state after 4 half-lives | f_ss_4 | 0.94 | dimensionless | [S4, high]

## 17. Computational realization
An `Exposure` time series attached to an agent and site, predicted by RT07 (reasoning engine) from administration events and a disposition model, and updated with observations by RT06 (event-sourced state store). RT05 (semantic validator) keeps predicted and observed exposure separate (A03) and refuses an exposure with no site. RT11 (monitor) checks exposure adequacy before nonresponse logic runs. [authoring judgment]

## 18. Predicate roles
No predicate names this class. It is an input to P017 ReassessmentRequired (nonresponse is judged only at adequate exposure) and to P018 MechanismMatched (target exposure is needed to say the intervention engaged its mechanism). [authoring judgment]

## 19. Executable check
`exposure(agent, site, interval)` refuses a request with no declared site or interval, refuses to merge observed and predicted values into one series without labelling them, and refuses an exposure where only the dose is known and no disposition model is declared (returns UNKNOWN rather than dose).

## 20. Falsifier
If effect were better predicted by dose than by any measure of site exposure across patients with differing disposition, exposure would be an unnecessary intermediate and the modulation chain could skip it.

## 21. Competency questions
- What was the plasma exposure to this agent over the last hour, predicted and observed?
- Was exposure adequate when nonresponse was declared?
- How much of the exposure is administered and how much endogenous?

## 22. Axiom bindings
- A02 State-time binding: exposure is defined over an interval.
- A03 Observation-state separation: a concentration sample observes exposure; it is not the exposure.
- A53 Scale binding: plasma exposure and target-site exposure are different claims.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; circulatory shock and sympathetic activation (chapter/page to confirm).
- S3: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S5: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864.
- S6: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Intensive Care Medicine 47(11):1181 to 1247, doi:10.1007/s00134-021-06506-y.

## 24. Known gaps and limitations
The definition merges pharmacokinetic exposure (a concentration profile) with epidemiological exposure (contact with a hazard or condition, often binary); the two share structure but not measurement, and a profile should say which applies. "Characterized by route" fits administered agents but not conditions (heat, altitude). The link to BCSO:0252 uses has state variable for want of a "represented by" relation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
