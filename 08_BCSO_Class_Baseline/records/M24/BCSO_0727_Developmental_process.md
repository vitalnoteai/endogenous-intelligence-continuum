---
id: BCSO:0727
label: Developmental process
module: M24
parent: BCSO:0014
constraints: A02, A39, A45, A53
predicates: none
links:
  - BCSOR:026 BCSO:0731 | development is mediated by expression regulation that switches programs in space and time
  - BCSOR:001 BCSO:0732 | has part: growth is one component process of development
  - BCSOR:109 BCSO:0463 | has phase: development contains critical periods in which specific exposures have lasting effects
  - BCSOR:019 BCSO:0356 | development is perturbed by toxic injury from teratogenic exposure
  - BCSOR:018 BCSO:0729 | development is constrained by the encoded specification, which bounds the attainable repertoire
---
# BCSO:0727 Developmental process

## 1. Identity
ID BCSO:0727, label Developmental process, module M24 Biological Organization & Function, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 2).
Definition: "A process by which a system acquires its mature structure and functional repertoire from a compact specification through specification-environment interaction."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A long-duration process with an endpoint (maturity) defined by structure and repertoire. Parent Process BCSO:0014 fits. [authoring judgment]

## 3. Scope and distinctions
Instances: embryogenesis and fetal development, postnatal maturation of organs (renal function, hepatic enzyme systems, the nervous system), puberty.
- Growth BCSO:0732: increase in size or number; development includes growth but also patterning and specialization.
- Differentiation BCSO:0728 (child): acquisition of specialized function by a unit; one component kind of development.
- Adaptation BCSO:0064 and Learning BCSO:0672: change in a mature system in response to conditions; development builds the system that later adapts. They overlap in critical periods.
- Ageing BCSO:0724: the decline that follows maturity.

## 4. Necessary conditions
- A compact specification from which construction starts.
- Interaction with an environment that shapes the outcome.
- A trajectory toward a mature structure and repertoire. Remove the specification and it is self-organization without inheritance; remove the trajectory and it is maintenance.

## 5. Required attributes
- `subject_ref`, `stage` (gestational or postnatal age), `specification_ref`, `environmental_exposures`.
- `maturation_measures` with age-specific reference (A45), `critical_periods`, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process.
- mediated by (BCSOR:026) BCSO:0731 Expression regulation: developmental programs are expression programs.
- has part (BCSOR:001) BCSO:0732 Growth.
- has phase (BCSOR:109) BCSO:0463 Critical period: organogenesis is the teratogen-sensitive period.
- perturbed by (BCSOR:019) BCSO:0356 Toxic injury: teratogens disrupt the process.
- constrained by (BCSOR:018) BCSO:0729 Encoded specification.

## 7. Domain profile bindings
Gene Ontology "developmental process" (GO:0032502, to confirm against the current release) binds the molecular profile [S5, moderate]; clinical profiles code developmental stages (gestational age) and anomalies rather than the process.

## 8. Physiological exemplar
Developmental pharmacology: in neonates, glomerular filtration is a fraction of adult values and matures over the first year, and hepatic enzyme systems mature at different rates, so clearance per kilogram changes markedly through infancy [S2, high]. For haemorrhage, the paediatric patient has a different compensation profile: higher baseline heart rate and vigorous vasoconstriction maintain blood pressure until late, so hypotension is a late sign [S4, high].

## 9. Failure and pathophysiology
Failure by specification error (chromosomal anomalies), by environmental disruption during a critical period (thalidomide limb defects, fetal alcohol spectrum disorder), or by deprivation (growth faltering) [S1, high] [S3, high]. The reasoning error is applying mature physiology or adult doses to a developing system [S2, high].

## 10. Observables and measurement
Gestational and postnatal age, anthropometry against growth standards, developmental milestones, organ maturation markers (eGFR by age-specific equations) [S2, high] [S1, moderate].

## 11. Temporal behaviour
Embryogenesis over weeks (organogenesis roughly weeks 3 to 8 of human gestation), fetal growth over months, postnatal maturation over years to the end of puberty [S1, high].

## 12. Clinical reasoning use
Question: at what developmental stage is this system, and how does that change its physiology, its exposure response and its vulnerability? Ignoring the class leads to adult-reference misinterpretation and to dosing errors in neonates and children [S2, high].

## 13. Intervention and pharmacological evidence
Drug dosing in children must account for maturation of clearance, not only body weight [Evidence: expert consensus] [S2, high]. Teratogenic drugs are avoided in pregnancy or subject to risk-management programs (thalidomide, isotretinoin, valproate) [Evidence: guideline] [S3, high].

## 14. Non-biological realization
A training trajectory from initialization through a curriculum to deployed capability: a compact specification (architecture and initial weights) interacts with an environment (data) to produce mature capability, with stages where certain data have lasting effects [authoring judgment]. Mapping kind: heuristic; TM0. The analogy holds for specification-environment interaction and stage-dependent sensitivity. It breaks because training is externally scheduled and can be restarted from the same checkpoint, while development is self-scheduled and unrepeatable, and an organism builds its own body, whereas a model is built by a separate process.

## 15. Mathematical representation
A trajectory x(t) = Φ(spec, e(0:t)) from initial state x_0, with mature endpoint x_mature; sensitivity to exposure e is stage-dependent: ∂x_mature/∂e(t) large only within critical windows [t_a, t_b]. Maturation of a function often fits a sigmoid in postmenstrual age: F(PMA) = PMA^γ/(TM50^γ + PMA^γ).

## 16. Parameters and ranges
- maturation function form for clearance | F_mat | PMA^γ/(TM50^γ + PMA^γ) | fraction of adult | [S2, moderate]
- human organogenesis window, weeks after conception | t_organogenesis | about 3 to 8 | weeks | [S1, high]

## 17. Computational realization
A `DevelopmentalStage` attached to a subject `{age, stage, maturation_measures, critical_period_flags}`. RT03 (ontology and profile resolver) selects stage-specific reference intervals and dose rules; RT05 (semantic validator) refuses adult references or adult dose rules for a subject flagged developing, and refuses a scale-free exposure-risk claim in pregnancy without the gestational stage (A53); RT09 (assurance kernel) blocks teratogen orders during critical periods without an authorized exception. [authoring judgment]

## 18. Predicate roles
No predicate names Developmental process in its source basis. Contraindication by stage enters P007 ActionAdmissible as a hard contraindication [S6, high]. [authoring judgment]

## 19. Executable check
`validate_development(d)` refuses a maturation measure without age-matched reference, refuses dosing from weight alone for a neonate when a maturation model is declared, and refuses an exposure assessment in pregnancy with no gestational age.

## 20. Falsifier
If a system reached its mature structure and repertoire identically regardless of its environment across the declared range of conditions, the specification-environment interaction in the definition would not hold for it.

## 21. Competency questions
- At what developmental stage is this subject?
- Is this exposure occurring in a critical period?
- How does maturation change this drug's clearance?

## 22. Axiom bindings
- A02 State-time binding: stage is time indexed.
- A39 Model-error allowance: adult models are out of distribution for developing subjects.
- A45 Reference contextuality: references are age-specific.
- A53 Scale binding: embryonic, organ and organism development are claims at different scales.

## 23. Source register
- S1: Gilbert SF and Barresi MJF, 2019, Developmental Biology, 12th edition, Sinauer Associates / Oxford University Press; edition and page to confirm.
- S2: Kearns GL et al., 2003, Developmental pharmacology: drug disposition, action, and therapy in infants and children, New England Journal of Medicine 349(12):1157 to 1167.
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; drug therapy in pregnancy chapter; edition and page to confirm.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition; paediatric trauma chapter; edition and page to confirm.
- S5: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.
- S6: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P007.

## 24. Known gaps and limitations
"From a compact specification" fits organisms but not the development of tissues regenerating in adults, which reuse developmental programs without starting from a compact specification. The maturation sigmoid in field 16 is a widely used population-PK form; S2 supports maturation of clearance, and the exact functional form should be cited from the paediatric PK literature when the record is reviewed. Wished relation: "develops into" from a developmental process to its mature structure.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
