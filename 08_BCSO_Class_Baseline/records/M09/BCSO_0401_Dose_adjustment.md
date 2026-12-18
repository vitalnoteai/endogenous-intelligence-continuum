---
id: BCSO:0401
label: Dose adjustment
module: M09
parent: BCSO:0135
constraints: A20, A34, A43, A45
predicates: none
links:
  - BCSOR:039 BCSO:0579 | targets: a dose adjustment aims at restoring the intended exposure, not at changing the response directly
  - BCSOR:021 BCSO:0577 | compensates for: the adjustment offsets an altered clearance (renal or hepatic impairment, interaction, genotype)
  - BCSOR:020 BCSO:0408 | responds to: a pharmacokinetic interaction is one of the perturbations a dose adjustment responds to
  - BCSOR:045 BCSO:0237 | requires prior completion of: the organ function, level or genotype that justifies the change must first be measured
  - BCSOR:018 BCSO:0152 | constrained by: the adjusted dose must stay within the therapeutic window
---
# BCSO:0401 Dose adjustment

## 1. Identity
ID BCSO:0401, label Dose adjustment, module M09 Intervention & Treatment Logic, release parent BCSO:0135 Corrective intervention.
Release definition (RC-3.0 draft, Tier 1): "Modification of a regimen to compensate for altered kinetic parameters due to organ function, interaction, genotype or population."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: an intervention on the regimen itself. Parent Corrective intervention fits in that the adjustment corrects a mismatch between regimen and the host's kinetics, though what it corrects is the regimen, not the host's dysfunction (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the regimen changed, the altered kinetic parameter, its cause, the evidence of the change and the new regimen: halving the maintenance dose of a renally cleared drug when estimated creatinine clearance falls from 90 to 30 mL/min; reducing metoprolol dose in a CYP2D6 poor metabolizer.
- Titration rule BCSO:0409: adjusts intensity from observed response (MAP). Dose adjustment changes the regimen because kinetics changed, before or without a response signal. Test: is the trigger a response measurement or a kinetic parameter? A level-guided change (therapeutic drug monitoring) sits between the two; this record counts it as dose adjustment when the level is used to estimate clearance.
- Dosing regimen BCSO:0402: the specification; dose adjustment is the act of changing it.
- Intervention fidelity BCSO:0405: whether what was delivered matched the (adjusted) regimen.
- Escalation criterion BCSO:0154: escalation responds to inadequate effect; dose adjustment responds to altered disposition.

## 4. Necessary conditions
- An existing or standard regimen to modify.
- A declared altered kinetic parameter (clearance, volume, bioavailability) with a named cause.
- A new regimen derived from the altered parameter. Changing dose for poor response alone is titration or escalation.

## 5. Required attributes
- `regimen_before`, `regimen_after`, `parameter` altered and its estimate with unit, `cause` (organ function, interaction, genotype, population), `evidence_ref` (eGFR, level, genotype), `method` (label table, equation, model-informed), `time` (A02).

## 6. Connections
- is_a Corrective intervention BCSO:0135 (release parent, M09).
- targets (BCSOR:039) BCSO:0579 Exposure: the goal is to bring exposure back to its intended range.
- compensates for (BCSOR:021) BCSO:0577 Clearance: altered clearance is the commonest reason; volume and bioavailability changes also qualify.
- responds to (BCSOR:020) BCSO:0408 Pharmacokinetic interaction: a CYP2D6 inhibitor raising metoprolol exposure.
- requires prior completion of (BCSOR:045) BCSO:0237 Measurement act: creatinine, drug level or genotype must be measured first.
- constrained by (BCSOR:018) BCSO:0152 Therapeutic window.

## 7. Domain profile bindings
Not warranted: dose adjustment is an action on a regimen, and the external codes belong to the drug and regimen, not to this neutral class.

## 8. Physiological exemplar
In shock, hepatic and renal hypoperfusion reduce clearance of flow-dependent and renally cleared drugs, while fluid resuscitation and capillary leak enlarge volume of distribution; doses of hydrophilic drugs may need larger loading and smaller maintenance [S2, moderate]. Lidocaine clearance, which depends on hepatic blood flow, is reduced in heart failure and liver disease, and maintenance doses are reduced accordingly [S3, high]. Metoprolol is a sensitive CYP2D6 substrate; poor metabolizers and patients on strong CYP2D6 inhibitors have higher exposure and may need lower doses [S4, high] [S5, moderate].

## 9. Failure and pathophysiology
Failure modes: no adjustment (toxicity from accumulated drug), over-adjustment (subtherapeutic exposure read later as nonresponse), adjustment from a stale or invalid estimate (creatinine-based equations are unreliable when creatinine is not at steady state, as in AKI) [S6, high] [S2, moderate], and adjusting the maintenance dose when the loading dose should have changed, or the reverse [S7, high].

## 10. Observables and measurement
Inputs: serum creatinine and estimated clearance (Cockcroft-Gault, mL/min) [S6, high]; drug levels (mg/L) with sampling time; genotype (CPIC phenotype categories) [S5, moderate]; hepatic function scores. Output observable: exposure after adjustment, where it can be measured [authoring judgment].

## 11. Temporal behaviour
A maintenance-dose change takes about four to five elimination half-lives to reach a new steady state [S7, high]; a loading dose shortens this. Adjustments must be revisited as organ function changes, especially during recovery from shock or AKI [S2, moderate].

## 12. Clinical reasoning use
Question: has the host's handling of the drug changed enough that the standard regimen no longer gives the intended exposure? Ignoring the class produces toxicity in renal failure and false nonresponse after interaction-driven loss of exposure [authoring judgment].

## 13. Intervention and pharmacological evidence
Dose reduction of renally cleared drugs by estimated creatinine clearance is standard labelled practice [Evidence: guideline] [S6, high]. Genotype-guided dosing is recommended by CPIC for selected gene-drug pairs [Evidence: guideline] [S5, moderate]. Altered pharmacokinetics in critical illness justify individualized dosing, often guided by levels [Evidence: expert consensus] [S2, moderate].

## 14. Non-biological realization
Rescaling a job's input rate when a downstream service's processing throughput is degraded (fewer healthy replicas), so the backlog stays at its intended level. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
At steady state, average concentration C_ss = (F × Dose / τ) / CL. To keep C_ss constant when clearance changes from CL_0 to CL_1, maintenance dose rate scales as Dose_1/τ_1 = (Dose_0/τ_0) × (CL_1 / CL_0); a loading dose scales with volume, D_load = C_target × V [S7, high].

## 16. Parameters and ranges
- time to approach steady state after a maintenance change | t_ss | about 4 to 5 | elimination half-lives | [S7, high]
- Cockcroft-Gault estimated creatinine clearance | CrCl | ((140 − age) × weight) / (72 × SCr), × 0.85 if female | mL/min (age years, weight kg, SCr mg/dL) | [S6, high]

## 17. Computational realization
A `DoseAdjustment` event that supersedes a regimen with a new one and records the parameter estimate and its evidence. RT04 (type and unit checker) refuses a clearance estimate or scaling in incompatible units (A43); RT05 (semantic validator) refuses an adjustment with no named altered parameter or with evidence older than the profile's freshness window; RT08 (planner) proposes it when RT11 (monitor) reports a change in organ function or a new interacting drug; RT09 (assurance kernel) checks the new dose against the therapeutic window. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names dose adjustment; it reaches P007 ActionAdmissible only as an ordinary intervention through its safety and precondition terms.

## 19. Executable check
`validate_dose_adjustment(adj)` refuses an adjustment with no altered kinetic parameter or cause, refuses one whose evidence (eGFR, level, genotype) is missing or stale, refuses a scaling between incompatible units, and refuses a result outside the therapeutic window without an authorized exception.

## 20. Falsifier
If exposure after clearance-proportional adjustment were no closer to the intended exposure than after the unadjusted regimen, in patients with measured altered clearance, the adjustment rule for that drug would be wrong.

## 21. Competency questions
- Which kinetic parameter changed, why, and how was it measured?
- What new regimen restores the intended exposure, and when will it reach steady state?
- Was a later nonresponse caused by an over-adjustment?

## 22. Axiom bindings
- A20 Nonresponse reassessment: adequacy of exposure after adjustment conditions any reading of nonresponse.
- A34 Semantic determinacy: the adjustment is computable from declared parameters and units.
- A43 Unit compatibility: clearance, dose and interval must be in compatible units.
- A45 Reference contextuality: population-based adjustments state the population they apply to.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0401 (definition and why_needed).
- S2: Smith BS, Yogaratnam D, Levasseur-Franklin KE, Forni A and Fong J, 2012, Introduction to drug pharmacokinetics in the critically ill patient, Chest 141(5):1327 to 1336.
- S3: Thomson PD, Melmon KL, Richardson JA et al., 1973, Lidocaine pharmacokinetics in advanced heart failure, liver disease, and renal failure in humans, Annals of Internal Medicine 78(4):499 to 508.
- S4: US Food and Drug Administration, Drug Development and Drug Interactions: Table of Substrates, Inhibitors and Inducers (fda.gov), CYP2D6 sensitive substrates and strong inhibitors; access date to confirm.
- S5: Relling MV and Klein TE, 2011, CPIC: Clinical Pharmacogenetics Implementation Consortium of the Pharmacogenomics Research Network, Clinical Pharmacology and Therapeutics 89(3):464 to 467.
- S6: Cockcroft DW and Gault MH, 1976, Prediction of creatinine clearance from serum creatinine, Nephron 16(1):31 to 41.
- S7: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapter on pharmacokinetics; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the parent Corrective intervention is defined against a dysfunction of the host, while a dose adjustment corrects the regimen; it fits better as a kind of regimen revision. The why_needed draft [S1, high] lists renal, hepatic, interaction and genotype dosing, which the record covers; "population" (paediatric, elderly, obese) is in the definition and is treated the same way. The Tier 2 class Model-informed dose individualization BCSO:0422 covers level-guided Bayesian dosing (wanted link: BCSOR:026 mediated by BCSO:0422, Tier 2); Maintenance dose BCSO:0421 and Loading dose BCSO:0420 are the parts actually changed (wanted links: BCSOR:039 targets BCSO:0421 and BCSO:0420, Tier 2). Kinetic parameter BCSO:0603 is the general target; Clearance is used as the commonest case. Relation wished for: "revises / revised by" between an adjustment and the regimen it changes.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
