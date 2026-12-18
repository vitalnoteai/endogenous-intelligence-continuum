---
id: BCSO:0724
label: Ageing
module: M24
parent: BCSO:0014
constraints: A02, A08, A45, A53
predicates: none
links:
  - BCSOR:023 BCSO:0050 | ageing depletes reserve capacity (cardiac, renal, pulmonary and regenerative reserve)
  - BCSOR:025 BCSO:0284 | ageing contributes to fragility: smaller perturbations cause failure
  - BCSOR:111 BCSO:0726 | inhibits: ageing is accompanied by declining component quality control (loss of proteostasis)
  - BCSOR:110 BCSO:0601 | bears role: the ageing state bears the kinetic covariate role in dose individualization (reduced renal clearance)
  - BCSOR:044 BCSO:0727 | follows: ageing follows maturation, the end of the developmental process
---
# BCSO:0724 Ageing

## 1. Identity
ID BCSO:0724, label Ageing, module M24 Biological Organization & Function, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 2).
Definition: "A progressive, time-dependent decline in function, reserve and repair capacity that increases failure probability, occurring in the absence of a specific disease."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process, characterized by a trajectory (decline) rather than a single state. Parent Process BCSO:0014 fits. [authoring judgment]

## 3. Scope and distinctions
Instances: age-related decline of glomerular filtration, maximal heart rate, baroreflex sensitivity, muscle mass and bone density in people without the corresponding disease.
- Progression BCSO:0090: worsening of a specific condition. Test: is there a named disease whose course explains the decline? Then it is progression, not ageing.
- Degeneration BCSO:0348: a pathological loss of structure in a specific tissue.
- Allostatic load BCSO:0070: burden accumulated from repeated adaptation; it can accelerate ageing but is defined by exposure, not time.
- Functional age BCSO:0744 (Tier 3): an estimate of the ageing state, not the process.

## 4. Necessary conditions
- Decline over time in function, reserve or repair capacity.
- An associated rise in failure probability for a given perturbation.
- Absence of a specific disease explaining the decline. Remove it and the class is progression.

## 5. Required attributes
- `subject_ref`, `chronological_age`, `measures` (functional, reserve, repair) with units and reference population (A45).
- `rate_of_decline` per measure, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process.
- depletes (BCSOR:023) BCSO:0050 Reserve capacity: resting function is often preserved while reserve shrinks.
- contributes to (BCSOR:025) BCSO:0284 Fragility.
- inhibits (BCSOR:111) BCSO:0726 Component quality control: declining proteostasis, DNA repair and autophagy are hallmarks.
- bears role (BCSOR:110) BCSO:0601 Kinetic covariate: age enters dose individualization through reduced clearance and changed distribution.
- follows (BCSOR:044) BCSO:0727 Developmental process: ageing begins as maturation ends.

## 7. Domain profile bindings
Gene Ontology has an "aging" biological process term (GO:0007568, to confirm against the current release) [S6, moderate]; ICD-10 code R54 "age-related physical debility" exists but codes a clinical state, not this process [authoring judgment].

## 8. Physiological exemplar
An older adult with haemorrhage: maximal heart rate falls with age (about 208 − 0.7 × age beats per minute) and baroreflex sensitivity declines, so the tachycardic response is smaller, and beta-blocker use is more common; shock index and heart rate understate blood loss, and ATLS warns that older patients may not mount a tachycardia [S2, high] [S3, high]. Renal and cardiac reserve are lower, so the same blood loss produces earlier organ dysfunction [S3, high].

## 9. Failure and pathophysiology
Ageing is not a failure but raises failure probability; reasoning fails in two ways. Attributing disease to age delays diagnosis (anaemia, heart failure, cognitive change are not normal ageing). Applying young-adult reference ranges to an older patient misreads normal ageing as disease or masks compensation [S1, high] [authoring judgment].

## 10. Observables and measurement
No single observable; ageing is inferred from measures against age-specific reference populations: estimated GFR (mL/min/1.73 m2), maximal heart rate, grip strength (kg), gait speed (m/s), frailty indices; epigenetic clocks are research measures of ageing state [S1, high] [S5, moderate].

## 11. Temporal behaviour
Decades. Many functions decline roughly linearly after early adulthood, for example creatinine clearance by about 1 mL/min per year in the Cockcroft-Gault relation [S4, high]; failure probability rises roughly exponentially with age (Gompertz) [authoring judgment].

## 12. Clinical reasoning use
Question: how much of this patient's reduced function or reserve is age-expected, and how does age change the meaning of signs and the dose? Ignoring the class misreads a normal heart rate in an older bleeding patient as stability, and doses renally cleared drugs on a normal serum creatinine despite reduced clearance [S3, high] [S4, high].

## 13. Intervention and pharmacological evidence
Dose individualization by estimated creatinine clearance (Cockcroft-Gault includes age) is standard for renally cleared drugs [Evidence: guideline] [S4, high]. The AGS Beers Criteria list drugs to avoid or use with caution in older adults [Evidence: expert consensus] [S7, high]. No intervention is established to slow human ageing itself; exercise and other lifestyle measures preserve function [Evidence: observational] [S1, moderate].

## 14. Non-biological realization
Software rot, hardware wear, model drift and accumulated technical debt: performance and reserve decline with operating time, raising failure probability without a single fault [authoring judgment]. Mapping kind: heuristic; TM0. Hardware wear (bathtub curve, rising hazard) is the closest counterpart. Software does not age in the material sense: drift and rot come from a changing environment and accumulated change, and a fresh deployment fully resets them, which no biological intervention does.

## 15. Mathematical representation
Per-measure decline M(t) = M_0 − r·(t − t_0) for t after maturity, with reserve R(t) = M_max(t) − M_rest(t) shrinking faster than M_rest. Gompertz hazard h(t) = a·exp(b·t) gives failure probability; doubling time ln(2)/b.

## 16. Parameters and ranges
- predicted maximal heart rate | HR_max | 208 − 0.7·age | beats/min | [S2, high]
- Cockcroft-Gault creatinine clearance | CrCl | (140 − age)·weight/(72·S_Cr), × 0.85 if female | mL/min | [S4, high]
- adult human mortality doubling time | t_double_mort | about 8 | years | [authoring judgment]

## 17. Computational realization
An `AgeingProfile` attached to the subject: `{age, measures[], reference_population, rates, reserve_estimates}`. RT03 (ontology and profile resolver) selects age-appropriate reference intervals; RT05 (semantic validator) refuses to attribute a decline to ageing while a disease explanation is untested, and refuses young-adult reference ranges for an older subject (A45); RT08 (planner) uses age as a kinetic covariate. [authoring judgment]

## 18. Predicate roles
No predicate names Ageing in its source basis. Shrinking reserve with normal resting output bears on P005 ReserveAdequate and on the reserve conjunct of P009 Recovered [S8, high]. [authoring judgment]

## 19. Executable check
`validate_ageing(a)` refuses an ageing attribution when a disease explanation for the decline is unexcluded, refuses comparison against a reference population of a different age band, and refuses a rate of decline with no time base.

## 20. Falsifier
If, in a population free of the relevant diseases, function and reserve were shown not to decline with age and failure probability not to rise, the class would not apply to that population.

## 21. Competency questions
- How much of this decline is age-expected, against which reference?
- Does age change the meaning of this sign (heart rate, creatinine)?
- How does age change the dose?

## 22. Axiom bindings
- A02 State-time binding: ageing is defined by time-indexed decline.
- A08 Health beyond output: resting output is preserved while reserve falls.
- A45 Reference contextuality: normal bands depend on the age of the reference population.
- A53 Scale binding: cellular hallmarks and organismal decline are claims at different scales.

## 23. Source register
- S1: López-Otín C et al., 2023, Hallmarks of aging: an expanding universe, Cell 186(2):243 to 278.
- S2: Tanaka H, Monahan KD and Seals DR, 2001, Age-predicted maximal heart rate revisited, Journal of the American College of Cardiology 37(1):153 to 156.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition; shock and geriatric trauma chapters; edition and page to confirm.
- S4: Cockcroft DW and Gault MH, 1976, Prediction of creatinine clearance from serum creatinine, Nephron 16(1):31 to 41.
- S5: Horvath S, 2013, DNA methylation age of human tissues and cell types, Genome Biology 14(10):R115.
- S6: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.
- S7: American Geriatrics Society Beers Criteria Update Expert Panel, 2023, American Geriatrics Society 2023 updated AGS Beers Criteria for potentially inappropriate medication use in older adults, Journal of the American Geriatrics Society 71(7):2052 to 2081.
- S8: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P005 and P009.

## 24. Known gaps and limitations
"In the absence of a specific disease" makes the class hard to apply: most older people carry some disease, and ageing and disease interact (ageing is the main risk factor for most chronic disease). In practice the class will be assigned to the residual decline after known diseases are accounted for, which the definition should say. The Gompertz form and the mortality doubling time row rest on general demographic knowledge with no primary demographic source in the register, so they are marked authoring judgment. Wanted link (Tier 3): BCSOR:102 indicated by BCSO:0744 Functional age.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
