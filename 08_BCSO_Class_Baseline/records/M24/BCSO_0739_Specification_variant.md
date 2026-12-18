---
id: BCSO:0739
label: Specification variant
module: M24
parent: BCSO:0729
constraints: A03, A35, A45, A48
predicates: none
links:
  - BCSOR:101 BCSO:0729 | derived from: a variant is called by comparing a specification with a declared reference specification
  - BCSOR:025 BCSO:0604 | a pharmacogenetic variant contributes to the pathway capacity phenotype (CYP2D6 poor metabolizer)
  - BCSOR:025 BCSO:0779 | a variant contributes to susceptibility to disease or adverse drug reaction
  - BCSOR:110 BCSO:0601 | bears role: a genotype bears the kinetic covariate role in dose individualization
---
# BCSO:0739 Specification variant

## 1. Identity
ID BCSO:0739, label Specification variant, module M24 Biological Organization & Function, parent BCSO:0729 Encoded specification (RC-3.0 draft addition, Tier 2).
Definition: "A difference in an encoded specification relative to a declared reference specification, with or without functional consequence."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity describing a difference. It is not itself a specification, so the parent Encoded specification BCSO:0729 fits poorly (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: single-nucleotide variants, insertions and deletions, copy-number variants (CYP2D6 duplication), structural rearrangements (PML-RARA fusion), germline or somatic.
- Encoded specification BCSO:0729: the whole content; a variant is defined only against a declared reference.
- Phenotype BCSO:0366 and Pathway capacity phenotype BCSO:0604: the observable consequence, which may or may not follow.
- Predisposing factor BCSO:0084: a causal role a variant may take, asserted relative to a declared question (A48).

## 4. Necessary conditions
- A declared reference specification and coordinate system.
- A content difference at stated coordinates.
- Neutrality about consequence: function is asserted separately. Remove the reference and "variant" has no meaning.

## 5. Required attributes
- `reference_assembly` and version (A35), `coordinates`, `change` in standard nomenclature, `zygosity`, `origin` (germline, somatic).
- `classification` with evidence (pathogenic to benign), `population_frequency` with reference population (A45).

## 6. Connections
- is_a BCSO:0729 Encoded specification.
- derived from (BCSOR:101) BCSO:0729 Encoded specification: called by comparing two specifications.
- contributes to (BCSOR:025) BCSO:0604 Pathway capacity phenotype.
- contributes to (BCSOR:025) BCSO:0779 Susceptibility.
- bears role (BCSOR:110) BCSO:0601 Kinetic covariate: genotype-guided dosing.

## 7. Domain profile bindings
HGVS nomenclature for describing variants, ClinVar and dbSNP identifiers, ACMG/AMP classification categories, and PharmVar star-allele names for pharmacogenes bind a genomic profile [S2, high] [S3, high].

## 8. Physiological exemplar
Metoprolol, the beta-blocker of the shock exemplar, is metabolized mainly by CYP2D6; CYP2D6 poor metabolizers (loss-of-function alleles on both copies) reach several-fold higher metoprolol concentrations, with greater heart-rate lowering, which can deepen the masking of compensatory tachycardia [S4, high] [S5, moderate].

## 9. Failure and pathophysiology
A variant may be neutral, loss of function, gain of function or dominant negative. The reasoning errors: reading any variant as pathogenic (most are benign), and applying a population frequency or classification from one ancestry to another [S3, high] [authoring judgment].

## 10. Observables and measurement
Genotyping and sequencing, with variant calling quality and coverage; phenotype-level measures (drug concentrations, enzyme activity) test consequence separately [S3, high] [S5, moderate].

## 11. Temporal behaviour
Germline variants are fixed from conception; somatic variants arise over a lifetime and can be clonal (A02 applies to somatic calls) [S1, high].

## 12. Clinical reasoning use
Question: does this variant change what the system builds or how it handles an agent, and how strong is the evidence? Ignoring the class leads to doses that are wrong for a poor or ultrarapid metabolizer, and to missed hypersensitivity risk such as HLA-B*57:01 with abacavir [S5, high] [S6, high].

## 13. Intervention and pharmacological evidence
Prospective HLA-B*57:01 screening eliminated immunologically confirmed abacavir hypersensitivity in a randomized trial [Evidence: RCT] [S6, high]. CPIC guidelines give genotype-guided dosing for CYP2D6 substrates such as codeine [Evidence: guideline] [S5, high].

## 14. Non-biological realization
A version diff, fork or weight perturbation relative to a reference build [authoring judgment]. Mapping kind: structural; TM0. The diff analogy is exact in form: a difference at coordinates against a declared base. It breaks on consequence: a code diff's effect can often be read from the code, while most genomic variants have unknown function, and their effects depend on background and environment.

## 15. Mathematical representation
A variant v = (ref_id, position, ref_allele, alt_allele) with s_variant = apply(s_ref, v); the consequence is a separate map g(v, background) → phenotype distribution, not a property of v alone.

## 16. Parameters and ranges
- proportion of CYP2D6 poor metabolizers, European-ancestry populations | p_PM_CYP2D6_EUR | about 0.05 to 0.10 | fraction of population | [S5, moderate]

## 17. Computational realization
A `SpecificationVariant` `{reference, coordinates, change, zygosity, origin, classification, evidence}`. RT04 (type and unit checker) refuses coordinates without a reference assembly; RT05 (semantic validator) refuses a functional claim from a variant record with no classification evidence, and refuses a population frequency from a non-matching ancestry (A45); RT08 (planner) reads genotype as a kinetic covariate. [authoring judgment]

## 18. Predicate roles
No predicate names Specification variant in its source basis. A high-risk variant (HLA-B*57:01) is a hard contraindication input to P007 ActionAdmissible [S7, high]. [authoring judgment]

## 19. Executable check
`validate_variant(v)` refuses a variant with no declared reference, refuses nomenclature that does not resolve on that reference, and refuses treating an unclassified variant as pathogenic.

## 20. Falsifier
If CYP2D6 poor-metabolizer genotypes showed metoprolol exposure no different from normal metabolizers in an adequately powered study, the variant-to-phenotype link this record asserts for that pair would be wrong.

## 21. Competency questions
- Against which reference is this variant defined?
- Does it have a functional consequence, and on what evidence?
- Does it change dose or contraindicate an agent?

## 22. Axiom bindings
- A03 Observation-state separation: a variant call is an observation with its own error.
- A35 Version provenance: variant coordinates depend on the reference version.
- A45 Reference contextuality: frequencies and classifications depend on the reference population.
- A48 Causal role contextuality: a variant is a risk factor only relative to a declared question.

## 23. Source register
- S1: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; DNA replication, repair and recombination chapter; edition and page to confirm.
- S2: den Dunnen JT et al., 2016, HGVS recommendations for the description of sequence variants: 2016 update, Human Mutation 37(6):564 to 569.
- S3: Richards S et al., 2015, Standards and guidelines for the interpretation of sequence variants: a joint consensus recommendation of the American College of Medical Genetics and Genomics and the Association for Molecular Pathology, Genetics in Medicine 17(5):405 to 424.
- S4: US prescribing information for metoprolol tartrate (Lopressor), DailyMed, https://dailymed.nlm.nih.gov; clinical pharmacology section on CYP2D6 poor metabolizers; section text to confirm.
- S5: Crews KR et al., 2021, Clinical Pharmacogenetics Implementation Consortium guideline for CYP2D6, OPRM1, and COMT genotypes and select opioid therapy, Clinical Pharmacology and Therapeutics 110(4):888 to 896.
- S6: Mallal S et al., 2008, HLA-B*5701 screening for hypersensitivity to abacavir, New England Journal of Medicine 358(6):568 to 579.
- S7: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P007.

## 24. Known gaps and limitations
Parent Encoded specification BCSO:0729 is wrong in kind: a variant is a difference between two specifications, not a specification (it is not persistent or replicable on its own, and does not specify a system). Information content entity would be the right parent; BCSOR:101 derived from BCSO:0729 then carries the dependence. No numeric metoprolol exposure ratio is given because the label's figure was not checked in this session. The CYP2D6 poor-metabolizer frequency row is taken from CPIC background tables, graded moderate. Wished relation: "variant of / has variant" relating a variant to its reference specification, with the reference as a required argument.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
