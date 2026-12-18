---
id: BCSO:0736
label: Reproduction
module: M24
parent: BCSO:0014
constraints: A02, A45, A53
predicates: none
links:
  - BCSOR:044 BCSO:0727 | precedes: reproduction produces the compact specification and initial unit from which development proceeds
  - BCSOR:015 BCSO:0046 | reproduction consumes resources (maternal substrate, energy, oxygen)
  - BCSOR:022 BCSO:0053 | pregnancy increases burden on the maternal circulation (raised cardiac output and blood volume)
  - BCSOR:025 BCSO:0739 | reproduction contributes to specification variants through mutation and recombination
---
# BCSO:0736 Reproduction

## 1. Identity
ID BCSO:0736, label Reproduction, module M24 Biological Organization & Function, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 2).
Definition: "A process by which a system produces new systems of its kind that inherit its encoded specification, with or without variation."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process producing new systems. Parent Process BCSO:0014 fits. [authoring judgment]

## 3. Scope and distinctions
Instances: human sexual reproduction including gametogenesis, fertilization and pregnancy; bacterial binary fission; viral replication in a host.
- Developmental process BCSO:0727: builds the new system after reproduction starts it; pregnancy contains both.
- Growth BCSO:0732: more or bigger units of the same system; reproduction yields new systems.
- Division cycle BCSO:0743 (Tier 3): cell-level reproduction of units within an organism.
- Transmission BCSO:0804: spread of an agent between hosts; for an invasive replicator, reproduction occurs inside hosts and transmission between them.

## 4. Necessary conditions
- A parent system with an encoded specification.
- Production of a new, separate system of the same kind.
- Inheritance of the specification, with or without variation. Remove inheritance and it is manufacture, not reproduction.

## 5. Required attributes
- `parent_refs`, `offspring_ref`, `mode` (sexual, asexual), `specification_transmitted`, `variation`.
- For human pregnancy: `gestational_age`, maternal physiological adaptations with pregnancy-specific references (A45), `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process.
- precedes (BCSOR:044) BCSO:0727 Developmental process.
- consumes (BCSOR:015) BCSO:0046 Resource.
- increases burden on (BCSOR:022) BCSO:0053 Load: pregnancy raises circulatory load.
- contributes to (BCSOR:025) BCSO:0739 Specification variant.

## 7. Domain profile bindings
Gene Ontology "reproduction" (GO:0000003, to confirm) binds the molecular profile; clinical profiles code pregnancy, gestational age and obstetric conditions in SNOMED CT and ICD-10 chapter O [S4, moderate].

## 8. Physiological exemplar
Pregnancy changes the haemorrhage picture: maternal blood volume rises by about 40 to 50 percent and cardiac output by about 30 to 50 percent by the third trimester, so a pregnant patient can lose a large volume (ATLS cites up to about 1500 mL) before showing signs of hypovolaemia, while the fetus may already be hypoperfused through uterine vasoconstriction [S1, high] [S2, high]. Aortocaval compression in the supine position further reduces venous return after about 20 weeks [S2, high].

## 9. Failure and pathophysiology
Infertility, pregnancy complications (pre-eclampsia, postpartum haemorrhage), and specification errors in offspring (aneuploidy, more frequent with maternal age) [S1, high] [S3, high]. The reasoning error is applying non-pregnant reference ranges: a normal-looking heart rate and blood pressure can hide substantial blood loss in pregnancy [S2, high] (A45).

## 10. Observables and measurement
Pregnancy tests (hCG), gestational age by ultrasound, maternal vital signs and haemoglobin against pregnancy-specific references, fetal heart rate monitoring as an early sign of maternal hypoperfusion [S2, high].

## 11. Temporal behaviour
Human gestation about 40 weeks; maternal cardiovascular adaptations begin in the first trimester and peak in the late second to third trimester; postpartum return over about six weeks [S1, high].

## 12. Clinical reasoning use
Question: is this patient pregnant, at what gestation, and how does that change normal values, compensation and drug choice? Ignoring the class misses concealed haemorrhage, supine hypotension and teratogenic drug risk [S2, high] [S3, high].

## 13. Intervention and pharmacological evidence
In injured pregnant patients, left uterine displacement and maternal resuscitation are the priorities, since fetal outcome depends on maternal perfusion [Evidence: guideline] [S2, high]. Tranexamic acid reduced death from bleeding in postpartum haemorrhage when given early [Evidence: RCT] [S5, high].

## 14. Non-biological realization
Spawning, forking or distilling agents that inherit a specification [authoring judgment]. Mapping kind: heuristic; TM0. Forking a process or repository matches inheritance with optional variation. The analogy breaks on cost and autonomy: biological reproduction draws heavily on the parent's resources over a long period (pregnancy is a physiological load), whereas a fork is nearly free, and offspring then build themselves, while a forked agent is complete at once.

## 15. Mathematical representation
Offspring specification s_child = M(R(s_parent1, s_parent2)) with recombination R and mutation M (asexual: s_child = M(s_parent)); population growth dN/dt = (b − d)·N. Maternal load in pregnancy: CO_preg = CO_baseline·(1 + Δ), Δ about 0.3 to 0.5 in the third trimester.

## 16. Parameters and ranges
- maternal blood volume increase by third trimester | dV_blood_preg | about 40 to 50 | percent of non-pregnant | [S1, high]
- maternal cardiac output increase by third trimester | dCO_preg | about 30 to 50 | percent of non-pregnant | [S1, high]
- blood loss tolerated before signs in pregnancy, ATLS | V_loss_preg_signs | up to about 1500 | mL | [S2, moderate]

## 17. Computational realization
A `PregnancyContext` on a patient `{gestational_age, adaptations, references}` and a `Reproduction` event for lineage `{parents, offspring, specification, variation}`. RT03 (ontology and profile resolver) loads pregnancy-specific reference intervals; RT05 (semantic validator) refuses applying non-pregnant references to a pregnant patient, and refuses a stable-haemodynamics claim in pregnancy from vital signs alone; RT09 (assurance kernel) checks teratogenic contraindications. [authoring judgment]

## 18. Predicate roles
No predicate names Reproduction in its source basis. Pregnancy changes the profile against which P001 Viable and P002 Compensated are evaluated, since compensation masks blood loss longer [S6, high]. [authoring judgment]

## 19. Executable check
`validate_reproduction(r)` refuses an offspring record with no inherited specification, refuses interpreting vital signs in pregnancy against non-pregnant references, and refuses a gestation-dependent recommendation without gestational age.

## 20. Falsifier
If offspring were produced whose specification bore no inheritance relation to the parents' (beyond what mutation explains), the process was not reproduction in the sense of this class.

## 21. Competency questions
- Is this patient pregnant, and at what gestation?
- How does pregnancy change the normal values and the meaning of compensation?
- Which drugs are contraindicated at this stage?

## 22. Axiom bindings
- A02 State-time binding: gestational age indexes the physiology.
- A45 Reference contextuality: pregnancy-specific references apply.
- A53 Scale binding: organism reproduction is distinct from cell division.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; pregnancy and lactation chapter; edition and page to confirm.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition; trauma in pregnancy chapter; edition and page to confirm.
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; drug therapy in pregnancy chapter; edition and page to confirm.
- S4: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.
- S5: WOMAN Trial Collaborators, 2017, Effect of early tranexamic acid administration on mortality, hysterectomy, and other morbidities in women with post-partum haemorrhage (WOMAN): an international, randomised, double-blind, placebo-controlled trial, Lancet 389(10084):2105 to 2116.
- S6: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P001 and P002.

## 24. Known gaps and limitations
The ATLS blood-loss figure in field 16 is from memory of the manual and graded moderate; it must be checked against the edition. The definition fits organism and viral reproduction equally; clinically the class is used almost entirely as a pregnancy context, for which no dedicated class is in scope. Wanted link (Tier 3): BCSOR:001 has part BCSO:0745 Recombination; and a "has descendant" relation for lineage.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
