---
id: BCSO:0581
label: Exposure target
module: M21
parent: BCSO:0019
constraints: A04, A05, A45
predicates: none
links:
  - BCSOR:103 BCSO:0580 | is about: the target is a declared value or range of an exposure metric
  - BCSOR:101 BCSO:0582 | derived from: the target is chosen from an exposure-response relationship
  - BCSOR:018 BCSO:0152 | constrained by: the exposure target lies inside the therapeutic window
  - BCSOR:105 BCSO:0401 | triggers: an exposure metric outside the target triggers dose adjustment
  - BCSOR:068 BCSO:0209 | the target is valid only in the domain profile and population it was derived for
---
# BCSO:0581 Exposure target

## 1. Identity
ID BCSO:0581, label Exposure target, module M21 Pharmacokinetics & Exposure, parent BCSO:0019 Target range (RC-3.0 Tier 1 addition).
Definition: "Declared value or range of an exposure metric associated with desired effect, used to select or adjust a regimen."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a declared target range. Parent Target range (BCSO:0019) fits. [authoring judgment]

## 3. Scope and distinctions
Instances: vancomycin AUC24/MIC 400 to 600 [S1, high]; aminoglycoside peak-to-MIC ratio targets; a busulfan AUC target in conditioning.
- Response target (MAP 65 mmHg): a target on an effect variable, not an exposure metric. Noradrenaline has no exposure target in practice; it is titrated to a MAP target [S2, high]. Test: is the target expressed as a concentration-derived metric?
- Therapeutic window BCSO:0152: the admissible range between minimum effect and unacceptable toxicity; the exposure target sits within it and may be narrower.
- Exposure metric BCSO:0580: the measured value compared with the target.
- Titration rule BCSO:0409: how dose is changed; it may read an exposure target or a response target.

## 4. Necessary conditions
- A declared exposure metric with unit and interval.
- A value or range.
- An association with desired effect, from an exposure-response relationship or consensus.
- A use in regimen selection or adjustment.

## 5. Required attributes
- `metric_kind`, `interval`, `range` (lower, upper), `unit`, `population_ref`, `indication`, `basis_ref` (exposure-response evidence or guideline), `adjustment_rule_ref`.

## 6. Connections
- is_a BCSO:0019 Target range (parent).
- is about (BCSOR:103) BCSO:0580 Exposure metric: AUC24/MIC.
- derived from (BCSOR:101) BCSO:0582 Exposure-response relationship: the efficacy-nephrotoxicity relation for vancomycin.
- constrained by (BCSOR:018) BCSO:0152 Therapeutic window.
- triggers (BCSOR:105) BCSO:0401 Dose adjustment.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile: adult MRSA infection.

## 7. Domain profile bindings
Not warranted: exposure targets are agent- and indication-specific declarations, and no external terminology codes the target range itself.

## 8. Physiological exemplar
Vancomycin for serious MRSA infection: AUC24/MIC 400 to 600 (assuming MIC 1 mg/L by broth microdilution), estimated by Bayesian methods, to balance efficacy against nephrotoxicity [S1, high]. In the shock exemplar, noradrenaline is titrated to a MAP of 65 mmHg rather than to any plasma level [S2, high]: the target belongs to the response, and the titration rule BCSO:0409 reads MAP. [authoring judgment]

## 9. Failure and pathophysiology
Target missed because clearance changed (augmented renal clearance in early sepsis lowers AUC; acute kidney injury raises it) [S3, moderate]. The reasoning failure is applying a target outside its population (adult targets in neonates) or treating target attainment as success when the infection is not responding (A05). [authoring judgment]

## 10. Observables and measurement
Attainment is judged by comparing a measured or model-estimated exposure metric with the target range, with uncertainty [S1, high].

## 11. Temporal behaviour
Assessed once exposure is near steady state (after about 4 to 5 half-lives) and reassessed when clearance changes [S4, high].

## 12. Clinical reasoning use
Question: is the regimen achieving the exposure associated with benefit without excess harm? Ignoring it leaves dosing on population averages in patients whose clearance is far from average. [authoring judgment]

## 13. Intervention and pharmacological evidence
AUC-guided vancomycin dosing to 400 to 600 is recommended by a consensus guideline of infectious disease and pharmacy societies [Evidence: guideline] [S1, high]. For vasopressors in septic shock, the recommended target is a MAP of 65 mmHg [Evidence: guideline] [S2, high], and SEPSISPAM found no mortality difference between MAP targets of 80 to 85 and 65 to 70 mmHg [Evidence: RCT] [S5, high]; neither is an exposure target.

## 14. Non-biological realization
A target band for an input's integrated influence: the desired fraction of training tokens from a curated source, or a target cumulative exposure of a canary to production traffic. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
A target range T = [L, U] on an exposure metric M with unit u, interval I and population P. Attainment: M ∈ T. A dose adjustment under linear kinetics scales dose by target/observed, D_new = D_old × M_target / M_observed.

## 16. Parameters and ranges
- vancomycin AUC24/MIC target for serious MRSA infection | AUC_MIC_target_vanc | 400 to 600 | mg·h/L per mg/L | [S1, high]
- MAP target for vasopressor titration in septic shock (response target, not exposure) | MAP_target | 65 | mmHg | [S2, high]

## 17. Computational realization
An `ExposureTarget` attached to an agent, indication and population. RT11 (monitor) compares exposure metrics with it and raises a dose-adjustment obligation when outside; RT05 (semantic validator) refuses a target with no population or a population that does not match the patient (A45); RT09 (assurance kernel) refuses an adjustment that would leave the therapeutic window. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Target attainment is one evidence input to P017 ReassessmentRequired: nonresponse at attained exposure reopens the differential, nonresponse below target first triggers dose adjustment. [authoring judgment]

## 19. Executable check
`attained(metric, target)` returns TRUE, FALSE or UNKNOWN. It refuses comparison when metric kind, interval or unit differ, refuses a target whose population does not match, and returns UNKNOWN when metric uncertainty straddles a bound.

## 20. Falsifier
If patients whose exposure fell within the target did no better (in benefit or harm) than those outside it, the target's declared association with desired effect would fail.

## 21. Competency questions
- Is this patient's exposure within the target for their indication?
- What dose change would bring it into range?
- Is the target here an exposure target or a response target?

## 22. Axiom bindings
- A04 Targeted regulation: the exposure-regulated variable references a declared target range.
- A05 Action is not success: attaining exposure does not entail clinical response.
- A45 Reference contextuality: the target names its population, indication and method.

## 23. Source register
- S1: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864.
- S2: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Intensive Care Medicine 47(11):1181 to 1247, doi:10.1007/s00134-021-06506-y.
- S3: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S5: Asfar P et al., 2014, High versus low blood-pressure target in patients with septic shock, New England Journal of Medicine 370(17):1583 to 1593.

## 24. Known gaps and limitations
The shared vasopressor exemplar does not instantiate this class: noradrenaline dosing uses a response target, and RC-3.0 has no Tier 1 "response target" class distinct from Target range BCSO:0019. The dose-adjustment link uses BCSOR:105 triggers, which asserts initiation without causation, as intended.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
