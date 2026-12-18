---
id: BCSO:0665
label: Pre-receptor regulation
module: M22
parent: BCSO:0014
constraints: A01, A02, A03, A53
predicates: none
links:
  - BCSOR:124 BCSO:0637 | transformed into: the circulating messenger is transformed into its active or inactive form before it reaches the receptor
  - BCSOR:121 BCSO:0609 | modulates: local conversion sets the target-site exposure independently of the circulating concentration
  - BCSOR:044 BCSO:0519 | precedes: conversion happens before binding at the receptor
  - BCSOR:026 BCSO:0857 | mediated by: the conversion step is enzymatic catalysis within the receiver
  - BCSOR:111 BCSO:0662 | inhibits: inactivating conversion protects an intracellular receptor from a messenger it would otherwise bind
  - BCSOR:025 BCSO:0652 | locally reduced activation contributes to apparent receiver resistance despite an adequate circulating level
---
# BCSO:0665 Pre-receptor regulation

## 1. Identity
ID BCSO:0665, label Pre-receptor regulation, module M22 Signalling & Neuromodulation, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 3).
Definition: "Receiver-local conversion of a messenger between active and inactive forms that sets local signal strength independently of circulating level."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process: an enzymatic conversion located in or at the receiver, upstream of receptor binding. Parent Process BCSO:0014 fits, though it is the most general available; the class is a regulation process and could as well sit under a modulation parent. [authoring judgment]

## 3. Scope and distinctions
An instance requires a messenger with active and inactive forms, an enzyme in the receiver that interconverts them, and a demonstrable dissociation between circulating and local active concentration: 11-beta-hydroxysteroid dehydrogenase type 1 regenerating cortisol from cortisone in liver and adipose tissue; type 2 inactivating cortisol to cortisone in the distal nephron and so protecting the mineralocorticoid receptor; deiodinases D1 and D2 converting thyroxine to the active triiodothyronine and D3 inactivating both.
- Biotransformation BCSO:0589 (M21): systemic metabolism that changes exposure for the whole system; pre-receptor regulation is local and sets a tissue-specific level.
- Prodrug BCSO:0608 and Active metabolite BCSO:0586: the pharmacological counterparts of the same chemistry, declared at the agent level rather than the receiver level.
- Signal sensitivity BCSO:0653: a receiver property at or after the receptor; this class acts before it, by changing how much active messenger reaches the receptor at all.
- Carrier-bound reservoir BCSO:0660: changes free concentration in the circulation; this class changes the active concentration inside the receiver.
- Signal amplification BCSO:0651: increases output downstream of binding, not the ligand available for binding.

## 4. Necessary conditions
- A messenger with distinguishable active and inactive forms.
- A conversion step located in or at the receiver, not in a clearing organ acting for the whole system.
- Dissociation of local from circulating active concentration: identical plasma levels must be able to produce different local signal strengths in different receivers. Remove this and the step is ordinary metabolism.
- A declared receiver and scale (A53) and a time index (A02).

## 5. Required attributes
- `messenger_pair` (active and inactive form), `enzyme_ref` and its direction (activating or inactivating), `receiver_ref` or tissue.
- `local_active_concentration` where measurable and `circulating_concentration`, both with units (A42 through the measurement classes).
- `inhibitors` or `inducers` of the enzyme, `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process (parent).
- transformed into (BCSOR:124) BCSO:0637 Signalling messenger: the messenger is converted between forms before reaching the receptor.
- modulates (BCSOR:121) BCSO:0609 Target-site exposure: local conversion sets exposure at the target independently of plasma.
- precedes (BCSOR:044) BCSO:0519 Binding: conversion happens upstream of binding.
- mediated by (BCSOR:026) BCSO:0857 Catalysis: the step is enzymatic.
- inhibits (BCSOR:111) BCSO:0662 Intracellular receptor: inactivating conversion keeps a messenger from engaging the receptor it would otherwise bind.
- contributes to (BCSOR:025) BCSO:0652 Signal resistance: local inactivation presents as receiver resistance at a normal circulating level.

## 7. Domain profile bindings
The enzymes have authoritative gene identifiers (HSD11B1, HSD11B2, DIO1 to DIO3 in HGNC) and the analytes have laboratory codes (cortisol, cortisone, free thyroxine, triiodothyronine, reverse triiodothyronine in LOINC); a profile reuses those rather than minting BCSO children per enzyme (A27) [S5, high].

## 8. Physiological exemplar
The mineralocorticoid receptor binds cortisol and aldosterone with comparable affinity, yet aldosterone controls it in the distal nephron because 11-beta-hydroxysteroid dehydrogenase type 2 converts cortisol to inactive cortisone there; cortisol circulates at concentrations orders of magnitude above aldosterone, so without this local step the receptor would be permanently occupied by cortisol [S1, high] [S2, high]. The type 1 enzyme works in the opposite direction in liver and adipose tissue, regenerating cortisol from cortisone and raising the local glucocorticoid signal above what the plasma level implies [S2, high]. Deiodinases do the same work for thyroid hormone: the type 2 enzyme generates intracellular triiodothyronine locally in brain, pituitary and other tissues, so local thyroid signalling is partly independent of circulating triiodothyronine [S3, high].

## 9. Failure and pathophysiology
Loss of 11-beta-hydroxysteroid dehydrogenase type 2 activity, whether genetic (apparent mineralocorticoid excess) or acquired through inhibition by glycyrrhetinic acid in liquorice, allows cortisol to act at the mineralocorticoid receptor and produces hypertension with hypokalaemia and suppressed renin and aldosterone: the hormone levels look normal or low while the receptor is maximally driven [S1, high] [S2, high]. In critical illness, deiodinase activity shifts towards inactivation, with low triiodothyronine and raised reverse triiodothyronine while thyrotropin is not elevated, the non-thyroidal illness pattern, in which a low hormone level is not evidence of thyroid failure [S3, high] [S4, moderate]. The generic reasoning failure is treating a circulating level as the signal the receiver sees (A03).

## 10. Observables and measurement
The ratio of the two forms is the practical observable: the urinary cortisol to cortisone metabolite ratio for 11-beta-hydroxysteroid dehydrogenase type 2 activity, and the triiodothyronine to reverse triiodothyronine pattern with thyrotropin for deiodinase shift [S2, moderate] [S4, moderate]. Local tissue concentrations are not clinically measurable; they are inferred from the ratio, from enzyme genotype, or from the dissociation between a normal circulating level and an abnormal receiver response [S2, moderate]. Microdialysis gives local concentrations in research only [S3, low].

## 11. Temporal behaviour
The enzymatic conversion itself is fast, reaching local steady state within minutes of a change in substrate delivery [S2, moderate]. Changes in enzyme abundance, which is how the class usually varies clinically, take hours to days: deiodinase expression shifts over hours in acute illness, and the thyroid hormone pattern of non-thyroidal illness evolves over the first days [S3, high] [S4, moderate]. Inhibition by an exogenous inhibitor acts within hours, while the clinical syndrome of liquorice-induced apparent mineralocorticoid excess develops over days to weeks of exposure [S2, moderate].

## 12. Clinical reasoning use
Question: does a normal circulating hormone level rule out excessive or deficient signalling at this tissue? The error from ignoring the class is diagnosing from the plasma level alone, which yields two mirror mistakes: missing a local excess (hypertension with normal cortisol and suppressed aldosterone in apparent mineralocorticoid excess) and treating a local inactivation pattern as glandular failure (giving triiodothyronine for the low-triiodothyronine state of critical illness) [S1, high] [S4, moderate]. In the shock exemplar the class is one of the three honest explanations for a normal hormone with a poor response, alongside receptor desensitization and a permissive deficit, and only the form ratio separates them [authoring judgment].

## 13. Intervention and pharmacological evidence
- Routine thyroid hormone replacement is not recommended for the low-triiodothyronine pattern of non-thyroidal illness, because the pattern reflects local deiodinase regulation rather than thyroid failure and trials have not shown benefit [Evidence: guideline] [S4, moderate].
- Liquorice-induced apparent mineralocorticoid excess resolves on withdrawal of the inhibitor, and mineralocorticoid receptor blockade is effective where blood pressure must be controlled meanwhile, which is a direct test of the mechanism [Evidence: observational] [S2, moderate].
- Selective 11-beta-hydroxysteroid dehydrogenase type 1 inhibitors were developed to lower local glucocorticoid signalling in metabolic disease; the pharmacological target is the pre-receptor step rather than the receptor [Evidence: mechanistic] [S2, moderate].

## 14. Non-biological realization
Per-module decoding of a global broadcast: every service reads the same published value, but each applies its own scaling or feature-flag transform before acting, so the effective setting differs between services while the published value is identical, and reading the published value tells you nothing about what any one service is doing [authoring judgment]. Mapping kind: functional; TM0. The mapping carries local re-scaling and the measurement trap; it does not carry the two-direction chemistry (one enzyme activating, another inactivating) unless the transforms are declared per module.

## 15. Mathematical representation
Let C_plasma be the circulating concentration of the inactive form and C_local the active form inside the receiver. With Michaelis-Menten conversion, dC_local/dt = V_max·C_plasma/(K_m + C_plasma) − k_out·C_local, so at steady state C_local = (V_max/k_out)·C_plasma/(K_m + C_plasma): the local amplification factor V_max/k_out is tissue-specific and is what makes C_local independent of C_plasma. Receptor occupancy is then computed from C_local, not C_plasma: occ = C_local/(C_local + K_d). Inhibiting the enzyme sets V_max to V_max/(1 + [I]/K_i).

## 16. Parameters and ranges
- free fraction of plasma cortisol available as substrate | fu_cortisol | about 10 | percent | [S1, high]
- ratio of circulating cortisol to aldosterone concentration the type 2 enzyme must overcome | r_cort_aldo | about 100 to 1000 | dimensionless | [S1, moderate]
- time for the low-triiodothyronine pattern to appear in acute illness | t_NTIS | within about 24 | h | [S4, moderate]
- local steady-state amplification factor of a converting tissue | A_local | V_max/(k_out·(K_m + C_plasma)) | dimensionless | [authoring judgment]
- time scale of change in deiodinase or dehydrogenase abundance | t_enzyme | hours to days | h | [S3, moderate]

## 17. Computational realization
A `PreReceptorStep` record `{messenger_active, messenger_inactive, enzyme, direction, receiver, V_max, K_m, inhibitors[], time}` inserted between the exposure model and the receptor model, so that occupancy is computed from the local concentration. RT03 resolves enzyme and analyte codes; RT05 refuses to compute receptor occupancy from a plasma concentration when a pre-receptor step is declared for that receiver, and refuses a glandular-failure conclusion drawn from a low active-form level when the inactive-form level or ratio is missing; RT11 monitors the form ratio rather than the single analyte. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. The class is a precondition for P006 EvidenceSufficient: a single circulating level is not sufficient evidence about receiver-level signalling where a pre-receptor step exists, so the profile must require the ratio or declare the assumption. It also bears on P018 MechanismMatched, since an intervention aimed at the gland is not matched to a mechanism that lives in the receiver's conversion step.

## 19. Executable check
`validate_pre_receptor(s, claim)` requires an active and an inactive form, a named enzyme with a direction, and a declared receiver. It refuses a step whose enzyme is declared in a clearing organ acting system-wide (that is biotransformation, BCSO:0589), refuses an instance where active and inactive forms are the same entity, refuses a receiver-signal claim computed from a plasma concentration when the step is declared, and returns UNKNOWN when only one of the two forms has been measured.

## 20. Falsifier
If inhibiting the declared enzyme in the declared tissue left the local receptor response unchanged while the circulating messenger was constant, the step would not be setting local signal strength. Concretely, if 11-beta-hydroxysteroid dehydrogenase type 2 inhibition did not produce mineralocorticoid-receptor activation at an unchanged plasma cortisol, the exemplar and the class's central claim would be wrong.

## 21. Competency questions
- Does this normal plasma level guarantee a normal signal at this tissue?
- Is an abnormal response explained by conversion, by the receptor, or by the gland?
- Which measurement pair distinguishes those three, and has it been ordered?

## 22. Axiom bindings
- A01 Contextualized identity: the step is declared with its receiver, enzyme and messenger pair.
- A02 State-time binding: local and circulating concentrations and enzyme abundance are indexed to time.
- A03 Observation-state separation: a plasma measurement is an observation of the circulating pool, never of the local active signal.
- A53 Scale binding: the claim is made at tissue scale, and organism-level inference from it is declared.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; adrenocortical hormones and renal regulation chapters; edition and page to confirm.
- S2: Melmed S et al. (eds), 2020, Williams Textbook of Endocrinology, 14th edition, Elsevier; glucocorticoid metabolism, 11-beta-hydroxysteroid dehydrogenases and apparent mineralocorticoid excess; edition and page to confirm.
- S3: Bianco AC, Salvatore D, Gereben B, Berry MJ and Larsen PR, 2002, Biochemistry, cellular and molecular biology, and physiological roles of the iodothyronine selenodeiodinases, Endocrine Reviews 23(1):38 to 89.
- S4: Van den Berghe G, 2014, Non-thyroidal illness in the ICU: a syndrome with different faces, Thyroid 24(10):1456 to 1465.
- S5: HUGO Gene Nomenclature Committee (HSD11B1, HSD11B2, DIO1 to DIO3) and Regenstrief Institute LOINC (cortisol, cortisone, free thyroxine, triiodothyronine, reverse triiodothyronine), https://www.genenames.org and https://loinc.org.

## 24. Known gaps and limitations
The parent is BCSO:0014 Process, the most general process class in the release, although this is specifically a regulation process acting on a messenger; BCSO:0525 Modulation or a conversion parent would place it better, and the row's choice leaves the class with no inherited content. The definition says "receiver-local", which is right for deiodinases and the dehydrogenases but awkward for conversions that occur in the vascular endothelium or interstitium just outside the receiver: those behave identically and would have to be excluded on a strict reading. "Independently of circulating level" overstates the case, since local conversion depends on substrate delivery and so is partly coupled to the circulating level; the defensible claim, used in this record, is dissociation rather than independence. Release finding on relations: BCSOR:124 transformed into points at Signalling messenger BCSO:0637 rather than at a specific form, because the release has no class for "inactive form of a messenger"; the link therefore reads as a process-to-messenger relation when the relation's range is a transformation product. A relation "sets exposure at / exposure set by" would express the class's core claim better than BCSOR:121 modulates.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
