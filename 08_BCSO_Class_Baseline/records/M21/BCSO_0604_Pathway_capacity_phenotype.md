---
id: BCSO:0604
label: Pathway capacity phenotype
module: M21
parent: BCSO:0601
constraints: A45, A12, A39, A53
predicates: none
links:
  - BCSOR:102 BCSO:0607 | indicator of: the phenotype category stands in for the pathway-specific clearance an individual can achieve
  - BCSOR:103 BCSO:0589 | is about: the phenotype is about a biotransformation pathway, whose capacity it grades
  - BCSOR:024 BCSO:0150 | causes: a poor-metabolizer phenotype causes nonresponse to an agent that needs that pathway for activation
  - BCSOR:025 BCSO:0401 | contributes to: phenotype-guided dose adjustment reads the category
  - BCSOR:080 BCSO:0243 | the phenotype is reported on a declared ordinal scale (poor, intermediate, normal, rapid, ultrarapid)
  - BCSOR:098 BCSO:0288 | an ultrarapid phenotype carries the hazard of toxic active-metabolite exposure at ordinary doses
---
# BCSO:0604 Pathway capacity phenotype

## 1. Identity
ID BCSO:0604, label Pathway capacity phenotype, module M21 Pharmacokinetics & Exposure, release parent BCSO:0601 Kinetic covariate (RC-3.0 Tier 2 addition).
Release definition (RC-3.0 draft): "Stable categorical level of an individual's capacity for a disposition pathway (e.g. poor, intermediate, normal, rapid, ultrarapid), genetically or constitutively determined."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of an individual, reported as a category: the individual's standing capacity for one declared pathway. Used as a covariate, it is read as a categorical predictor, which is why the parent Kinetic covariate (BCSO:0601) fits; strictly the phenotype inheres in the person and the covariate is its recorded value. [authoring judgment]

## 3. Scope and distinctions
An instance is one individual's category for one pathway: CYP2D6 poor metabolizer; CYP2C19 intermediate metabolizer; a normal-function transporter phenotype.
- Kinetic covariate BCSO:0601 (parent): the general class, including continuous covariates such as weight.
- Pathway-specific clearance BCSO:0607: the continuous quantity the category predicts. Test: a number with a unit, or a label from a closed set?
- Phenoconversion BCSO:0622 (Tier 3): the mismatch when inhibition, inflammation or disease makes functional capacity differ from the genotype-predicted category; the phenotype class alone asserts stability, phenoconversion denies it.
- Pathway inhibition BCSO:0606: an acquired, reversible reduction caused by an agent; this class is constitutive.
- Phenotype BCSO:0366: the general observable-characteristics class; this is restricted to disposition pathway capacity.
- A genotype is not a phenotype: the diplotype predicts the category through a declared translation table, and the record keeps both (field 10).

## 4. Necessary conditions
- A named pathway (enzyme or transporter) whose capacity is graded.
- A declared, ordered, closed category set, with the translation rule used to assign the individual to a category.
- Stability over the relevant horizon: a capacity that changes with an interacting agent or illness within the decision window is inhibition, induction or phenoconversion, not this class.

## 5. Required attributes
- `pathway_ref` (enzyme or transporter), `category`, `category_set`, `assignment_basis` (genotype with diplotype, probe-drug metrics, or activity score), `population_ref` (allele frequencies differ by ancestry), `assay_ref`, `declared_stability_horizon`, `time`.

## 6. Connections
- is_a BCSO:0601 Kinetic covariate (parent).
- indicator of (BCSOR:102) BCSO:0607 Pathway-specific clearance: the category stands in for the partial clearance.
- is about (BCSOR:103) BCSO:0589 Biotransformation: the pathway whose capacity is graded.
- causes (BCSOR:024) BCSO:0150 Nonresponse: failure of prodrug activation in a poor metabolizer.
- contributes to (BCSOR:025) BCSO:0401 Dose adjustment: phenotype-guided dosing.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: an ordinal category set.
- has hazard (BCSOR:098) BCSO:0288 Hazard: ultrarapid conversion of a prodrug to an active form at ordinary doses.
- Incoming: BCSO:0608 Prodrug and BCSO:0606 Pathway inhibition are moderated by the phenotype; BCSO:0622 Phenoconversion (Tier 3) is defined against it.
- Wanted: BCSO:0622 Phenoconversion (Tier 3).

## 7. Domain profile bindings
A pharmacogenomic profile carries the gene, the diplotype and the predicted phenotype term; CPIC and the Clinical Pharmacogenetics terminology project standardised the category labels (poor, intermediate, normal, rapid, ultrarapid metabolizer) so that laboratories report comparable categories [S1, moderate]. Clinical terminologies hold codes for individual findings such as "CYP2D6 poor metabolizer", but the mapping is per gene and category rather than for this general class [S1, low].

## 8. Physiological exemplar
CYP2D6 is the standard case. It is highly polymorphic, and the activity-score system assigns individuals to poor, intermediate, normal and ultrarapid categories; the frequency of each varies substantially by ancestry, with poor metabolizers commonly cited at roughly 5 to 10 percent of European-ancestry populations [S1, moderate] [S2, moderate]. Two agents in the shared exemplar depend on it. Metoprolol is metabolized mainly by CYP2D6, and poor metabolizers reach several-fold higher plasma concentrations than normal metabolizers at the same dose [S3, moderate]. Codeine is the mirror image: it is a prodrug requiring CYP2D6 for conversion to morphine, so poor metabolizers get little analgesia while ultrarapid metabolizers form morphine unusually fast [S1, moderate] [S2, moderate].

## 9. Failure and pathophysiology
Three failure modes. The category is right but the capacity is not: inhibition or inflammation converts a genotypic normal metabolizer into a functional poor one (phenoconversion), so a genotype report over-states current capacity [S1, moderate] [S4, high]. The category is assigned from an incomplete panel: an untested variant leaves a true poor metabolizer labelled normal, and the direction of the error is systematic, not random [S1, moderate]. The category is applied to the wrong pathway: a phenotype for one enzyme says nothing about an agent cleared by a different route. [authoring judgment]

## 10. Observables and measurement
Genotyping of the gene's variant alleles, translated by a declared table into an activity score and a predicted phenotype category [S1, moderate]; or direct phenotyping with a probe substrate, reported as a metabolic ratio of parent to metabolite in plasma or urine [S4, high]. The two do not always agree, and the record must say which was used (A03). The reporting scale is ordinal, so differences between adjacent categories are not equal numeric steps [authoring judgment].

## 11. Temporal behaviour
Genetically determined capacity is fixed for life, which is why the result can be stored once and reused. Functional capacity, however, varies on the time scale of interacting agents (hours to days) and of inflammation (days), so the stored category has a declared stability horizon and should be re-read, not re-measured, against current co-medication. [authoring judgment] In children, pathway capacity matures over months to years, so an adult category set does not apply [S1, low].

## 12. Clinical reasoning use
Question: can this patient run the pathway this drug depends on, for clearance or for activation? Ignoring it produces two characteristic errors: dose-dependent toxicity in poor metabolizers of an agent cleared by that pathway, and apparent nonresponse (or, for an ultrarapid metabolizer, unexpected toxicity) with a prodrug that needs it. The second error is usually misread as drug-seeking behaviour or tolerance rather than as a disposition finding. [authoring judgment] In the beta-blocker arm of the shared exemplar, a CYP2D6 poor metabolizer on metoprolol has higher concentrations and a more complete blunting of the heart-rate response than the dose suggests, which matters because that blunting is what masks compensation in shock [S3, moderate].

## 13. Intervention and pharmacological evidence
CPIC publishes gene-drug guidelines that translate phenotype categories into prescribing actions, including avoidance of codeine in CYP2D6 poor and ultrarapid metabolizers [Evidence: guideline] [S1, moderate]. Labels for several CYP2D6 substrates state the exposure difference in poor metabolizers [Evidence: guideline] [S3, moderate]. Evidence that pre-emptive genotype-guided prescribing improves outcomes is from trials and observational programmes and is agent-dependent rather than general [Evidence: RCT] [S2, low].

## 14. Non-biological realization
A build or hardware class that fixes how fast one processing path runs for a given instance: a node without the vector instruction set, or a tenant on a tier with a throughput cap. As with a poor-metabolizer phenotype, the class is known in advance, it is stable, it affects only the paths that use that capability, and work routed through another path is unaffected. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A map from an individual to an ordered category, phi: individual -> {PM, IM, NM, RM, UM}, with a translation from the measured basis (activity score AS, or metabolic ratio MR) by declared cut points. In a kinetic model the category enters as a multiplier on the partial clearance of that pathway, CL_path,i = CL_path,NM·theta_phi, with theta_PM near zero for a pathway with no residual activity. Total clearance follows from additivity, CL_i = CL_path,i + CL_other, so the exposure effect of the category is diluted by the fraction of clearance the pathway carries, fm.

## 16. Parameters and ranges
- CYP2D6 poor metabolizer frequency, European-ancestry populations | f_PM_CYP2D6 | about 5 to 10 | percent | [S2, moderate]
- activity score assigned to a non-functional allele | AS_null | 0 | dimensionless | [S1, moderate]
- pathway clearance multiplier for a phenotype category | theta_phi | category-specific, 0 to above 1 | dimensionless | [S1, moderate]
- fraction of total clearance carried by the affected pathway | fm | agent-specific, 0 to 1 | dimensionless | [S4, high]

## 17. Computational realization
A `PathwayPhenotype{pathway, category, basis, diplotype, assay, population, asserted_at}` stored once per patient and read on each prescribing decision. RT05 (semantic validator) refuses a phenotype asserted for an agent whose pathway is not declared, and flags a stored genotype-based category when a strong inhibitor of that pathway is on the current medication list (phenoconversion, A12, A39); RT07 (reasoning engine) applies the multiplier to the partial clearance; RT11 (audit and provenance) keeps the assay and translation table version, since category assignments change as tables are revised (A45). [authoring judgment]

## 18. Predicate roles
No release predicate names this class. The phenotype is the usual explanation offered when P017 ReassessmentRequired fires on a prodrug with no response: it separates "wrong mechanism" from "the active form was never formed", which is what P018 MechanismMatched needs to stay honest. [authoring judgment]

## 19. Executable check
`assign_phenotype(gene, diplotype, table)` and `apply_phenotype(agent, phenotype)`. The validator refuses a category outside the declared set, refuses a category asserted without the gene and translation-table version, refuses application to an agent whose pathway does not match the phenotype's pathway, refuses to treat a genotype as a functional phenotype when a strong inhibitor of the same pathway is co-prescribed, and refuses an adult category set for a patient below the declared maturation age.

## 20. Falsifier
If, in genotyped patients free of interacting drugs, CYP2D6 poor metabolizers showed no higher metoprolol exposure and no lower morphine formation from codeine than normal metabolizers, the claim that the category indicates pathway capacity would fail for its two best-established examples, and this record would be wrong.

## 21. Competency questions
- Can this patient activate this prodrug, or clear this substrate, by the pathway the regimen depends on?
- Is the stored category still functionally valid given today's co-medication and inflammatory state?
- What share of total clearance does the affected pathway carry, and is the category therefore clinically material?

## 22. Axiom bindings
- A45 Reference contextuality: a category names the gene, assay, translation table and reference population it came from, since allele frequencies and tables differ.
- A12 Uncertainty explicitness: an untested or indeterminate genotype is not recorded as normal function.
- A39 Model-error allowance: a genotype-predicted category is out of distribution under strong inhibition or severe inflammation.
- A53 Scale binding: enzyme-level capacity and whole-body clearance are different scales; the category changes exposure only in proportion to the pathway's share.

## 23. Source register
- S1: Clinical Pharmacogenetics Implementation Consortium (CPIC) guideline for CYP2D6, OPRM1 and COMT genotypes and codeine, tramadol and other opioid therapy, Clinical Pharmacology and Therapeutics (2021 update; volume and pages to confirm), with the CPIC CYP2D6 genotype-to-phenotype standardisation.
- S2: Zhou SF, 2009, Polymorphism of human cytochrome P450 2D6 and its clinical significance, Clinical Pharmacokinetics 48(11 and 12) (two-part review; pages to confirm).
- S3: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, clinical pharmacology and drug interactions (revision to confirm).
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: the definition's "genetically or constitutively determined" and "stable" are in tension with Phenoconversion BCSO:0622 (Tier 3), which exists because the functional phenotype is not stable. The release should say that this class carries the constitutive capacity and that the functional capacity in use at a time is a separate, derived value; this record handles that with a declared stability horizon in field 5 and a validator rule in field 19. Release finding: the parent makes a quality of a person into a covariate, which is a category shift; the covariate is properly the recorded value of the phenotype. Release finding: the relation set has no "predicts" relation, so BCSOR:102 indicator of is used for the phenotype-to-clearance tie, and no relation ties a phenotype to the gene or allele set it was derived from, so that provenance lives in field 5 only. Wanted link: BCSOR:066 BCSO:0622 Phenoconversion, Tier 3. The 5 to 10 percent poor-metabolizer frequency is a widely quoted range cited at review level, and varies by ancestry and by the alleles a panel tests, so it is graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
