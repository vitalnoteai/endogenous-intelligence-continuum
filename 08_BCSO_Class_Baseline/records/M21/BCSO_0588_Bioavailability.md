---
id: BCSO:0588
label: Bioavailability
module: M21
parent: BCSO:0603
constraints: A43, A45, A39
predicates: none
links:
  - BCSOR:103 BCSO:0584 | is about: bioavailability summarizes the extent and rate of absorption into the reference compartment
  - BCSOR:101 BCSO:0580 | derived from: F is computed from dose-normalized exposure metrics, AUC by the route over AUC IV
  - BCSOR:027 BCSO:0587 | bioavailability is moderated by the administration route (first-pass loss)
  - BCSOR:027 BCSO:0593 | bioavailability is moderated by the delivery formulation
  - BCSOR:077 BCSO:0240 | bioavailability has the quantity kind dimensionless fraction (extent) plus a rate
  - BCSOR:032 BCSO:0104 | bioavailability estimates carry uncertainty and between-subject variability
---
# BCSO:0588 Bioavailability

## 1. Identity
ID BCSO:0588, label Bioavailability, module M21 Pharmacokinetics & Exposure, parent BCSO:0603 Kinetic parameter (RC-3.0 Tier 2 addition).
Definition: "Fraction and rate of an administered dose that reaches the reference compartment in unchanged, active form."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A quantity (model parameter) with two components, extent (F, a fraction) and rate (ka or Tmax). Parent Kinetic parameter (BCSO:0603) fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the F (and rate) of one agent, one formulation, one route, in one population: oral metoprolol tartrate F about 50 percent.
- Absorption BCSO:0584: the process; bioavailability its summary.
- Clearance BCSO:0577: CL estimated after an extravascular dose is CL/F; without F the two cannot be separated. Test: is F known independently (IV reference)?
- Bioequivalence BCSO:0615 (Tier 3): a relation between two formulations' bioavailability.
- Unbound fraction BCSO:0611: the fraction not bound to carriers in a compartment, not the fraction of dose arriving.

## 4. Necessary conditions
- An administered dose by a declared route and formulation.
- A reference compartment (systemic circulation) where unchanged agent is measured.
- An IV reference (absolute F) or another formulation (relative F).

## 5. Required attributes
- `agent_ref`, `formulation_ref`, `route`, `F` (0 to 1), `type` (absolute or relative), `reference_formulation`, `rate_measure` (ka, Tmax), `population_ref`, `fed_state`, `regime`.

## 6. Connections
- is_a BCSO:0603 Kinetic parameter (parent).
- is about (BCSOR:103) BCSO:0584 Absorption.
- derived from (BCSOR:101) BCSO:0580 Exposure metric: AUC ratios.
- moderated by (BCSOR:027) BCSO:0587 Administration route and (BCSOR:027) BCSO:0593 Delivery formulation.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: dimensionless fraction.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.

## 7. Domain profile bindings
In a US regulatory profile, bioavailability is defined in 21 CFR 320.1 as the rate and extent to which the active ingredient or moiety is absorbed and becomes available at the site of action [S4, high].

## 8. Physiological exemplar
IV noradrenaline: F = 1 by definition of the route [S2, high] [S1, high]. Oral metoprolol tartrate: absorbed almost completely, but systemic availability about 50 percent because of first-pass hepatic metabolism [S3, moderate]. Bioequivalence of two formulations is accepted when the 90 percent confidence interval of the AUC and Cmax ratios lies within 80 to 125 percent [S5, high].

## 9. Failure and pathophysiology
F falls when absorption fails (ileus, gut oedema, subcutaneous hypoperfusion in shock) and rises when first-pass extraction falls (liver cirrhosis with portosystemic shunting raises oral F of high-extraction drugs) [S2, high] [S6, high]. The reasoning failure is using a healthy-volunteer F after a route switch in critical illness. [authoring judgment]

## 10. Observables and measurement
Absolute F = (AUC_ev / D_ev)/(AUC_iv / D_iv) from studies with an IV reference; relative F compares two extravascular products [S2, high]. Rate is reported as Cmax and Tmax [S5, high].

## 11. Temporal behaviour
F is a property of a formulation and route but changes with patient state (gut function, liver blood flow, interactions that inhibit first-pass enzymes) over hours to days. [authoring judgment]

## 12. Clinical reasoning use
Question: how much of this oral or subcutaneous dose will be systemically available, compared with IV? Ignoring it leads to underdosing after IV-to-oral switches or overdosing when first-pass is lost. [authoring judgment] Oral to IV dose conversion uses D_iv = F·D_oral [S2, high].

## 13. Intervention and pharmacological evidence
Generic substitution rests on demonstrated bioequivalence within the 80 to 125 percent limits [Evidence: guideline] [S5, high]. Route conversion of metoprolol follows the label's IV and oral dosing [Evidence: guideline] [S3, moderate].

## 14. Non-biological realization
The fraction of an injected signal that survives filtering, truncation and sanitization to reach the operative state of a system: of a 20,000-token document, the share that fits in the context window and passes the safety filter unchanged. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
F = (AUC_ev·D_iv)/(AUC_iv·D_ev). With first-pass loss through gut and liver, F = fa·F_G·F_H, F_H = 1 − E_H, where fa is the fraction absorbed and E_H the hepatic extraction ratio. Apparent clearance after extravascular dosing is CL/F = D_ev / AUC_ev. [S2, high] [S6, high]

## 16. Parameters and ranges
- IV bioavailability | F_iv | 1 | dimensionless | [S2, high]
- metoprolol tartrate oral systemic availability | F_metoprolol_po | about 50 | percent | [S3, moderate]
- bioequivalence acceptance range for AUC and Cmax ratio, 90 percent CI | BE_range | 80 to 125 | percent | [S5, high]
- oral bioavailability decomposed | F_po | fa·F_G·(1 − E_H) | dimensionless | [S2, high]

## 17. Computational realization
A typed `KineticParameter(kind=bioavailability)` keyed on agent, formulation and route, with type (absolute or relative) and reference. RT04 (type and unit checker) refuses F outside 0 to 1 and refuses arithmetic that mixes CL and CL/F (A43); RT05 (semantic validator) flags an F from a population or regime not matching the patient (A45, A39); RT07 (reasoning engine) applies F in route conversion. [authoring judgment]

## 18. Predicate roles
No predicate names this class. F is an input to the exposure predicted before P017 ReassessmentRequired can conclude that an adequate dose failed. [authoring judgment]

## 19. Executable check
`bioavailability(auc_ev, d_ev, auc_iv, d_iv)` returns F; it refuses missing reference dose or AUC, refuses AUCs from different populations without declaration, refuses F above 1 unless flagged as a measurement artifact, and refuses use of F for a formulation other than the one it was measured for.

## 20. Falsifier
If an oral dose scaled by the declared F produced, across patients, an AUC systematically different from the IV dose it was converted from, the declared F (or the assumption of linear kinetics behind it) would be wrong for that product.

## 21. Competency questions
- What oral dose gives the same exposure as this IV dose?
- Has liver disease or an interaction changed first-pass loss and thus F?
- Are these two formulations interchangeable?

## 22. Axiom bindings
- A43 Unit compatibility: F is a fraction and CL/F is not CL; arithmetic must keep them apart.
- A45 Reference contextuality: F names the formulation, route, population and fed state it came from.
- A39 Model-error allowance: healthy-volunteer F is out of distribution in critical illness.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, sections 2 and 12.3.
- S2: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S3: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, clinical pharmacology and dosage sections (revision to confirm).
- S4: US Code of Federal Regulations, Title 21, Part 320, section 320.1 Definitions (current edition to confirm).
- S5: US Food and Drug Administration, 2001, Guidance for Industry: Statistical Approaches to Establishing Bioequivalence.
- S6: Wilkinson GR and Shand DG, 1975, Commentary: a physiological approach to hepatic drug clearance, Clinical Pharmacology and Therapeutics 18(4):377 to 390.

## 24. Known gaps and limitations
The definition joins extent and rate in one class; most profiles store F alone, and rate is carried by ka or Tmax, so a record holding "bioavailability" without saying which component is ambiguous. "Active form" is odd for prodrugs, whose parent is inactive. Wanted links: BCSO:0615 Bioequivalence and BCSO:0619 Extraction ratio (Tier 3); BCSO:0624 Presystemic elimination (Tier 3).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
