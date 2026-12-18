---
id: BCSO:0622
label: Phenoconversion
module: M21
parent: BCSO:0604
constraints: A03, A02, A45, A12
predicates: none
links:
  - BCSOR:019 BCSO:0606 | perturbed by: a strong pathway inhibitor converts a genotypic normal metabolizer into a functional poor metabolizer
  - BCSOR:019 BCSO:0605 | perturbed by: an inducer raises functional capacity above the genotype prediction
  - BCSOR:019 BCSO:0759 | perturbed by: inflammation down-regulates several drug-metabolizing enzymes, lowering functional capacity
  - BCSOR:025 BCSO:0401 | contributes to: dose or drug choice must follow the functional, not the genotypic, phenotype
  - BCSOR:098 BCSO:0288 | carries the hazard of toxicity or therapeutic failure when genotype alone guides dosing
---
# BCSO:0622 Phenoconversion

## 1. Identity
ID BCSO:0622, label Phenoconversion, module M21 Pharmacokinetics & Exposure, parent BCSO:0604 Pathway capacity phenotype (RC-3.0 Tier 3 addition).
Definition: "Mismatch between genotype-predicted and functional pathway phenotype caused by interactions, disease or other states."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A state of mismatch between two phenotype assignments for one individual and pathway at a time. The parent is a stable phenotype category; phenoconversion is a time-bound departure from the genotype-predicted category (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is one individual and pathway at one time where functional phenotype differs from genotype prediction, with its cause: a CYP2D6 genotypic normal metabolizer taking paroxetine behaving as a poor metabolizer [S1, moderate].
- Pathway capacity phenotype BCSO:0604 (parent): the category; phenoconversion is the mismatch.
- Pathway inhibition BCSO:0606 and Pathway induction BCSO:0605: causes; phenoconversion is the resulting phenotype-level mismatch.
- Pharmacokinetic interaction BCSO:0408: the drug-drug relation; phenoconversion is its consequence for one pathway's phenotype.

## 4. Necessary conditions
- A genotype-predicted phenotype for the pathway.
- A functional phenotype (measured or inferred) in a different category.
- A declared cause (inhibitor, inducer, disease state).

## 5. Required attributes
- `patient_ref`, `pathway`, `genotype_phenotype`, `functional_phenotype`, `cause` (agent or state), `time_interval`, `basis` (probe phenotyping, inferred from inhibitor strength).

## 6. Connections
- is_a BCSO:0604 Pathway capacity phenotype (parent).
- perturbed by (BCSOR:019) BCSO:0606 Pathway inhibition, BCSO:0605 Pathway induction and BCSO:0759 Inflammatory response.
- contributes to (BCSOR:025) BCSO:0401 Dose adjustment.
- has hazard (BCSOR:098) BCSO:0288 Hazard.

## 7. Domain profile bindings
Not warranted: phenoconversion has no clean code in pharmacogenomic or clinical terminologies; genotype and phenotype each have codes, the mismatch does not.

## 8. Physiological exemplar
Metoprolol is cleared mainly by CYP2D6; poor metabolizers and patients on strong CYP2D6 inhibitors (paroxetine, fluoxetine, quinidine) have several-fold higher metoprolol concentrations [S3, moderate]. A patient on chronic metoprolol who starts paroxetine is phenoconverted toward poor metabolizer status: more beta-blockade and bradycardia, and in shock a more complete masking of compensatory tachycardia [authoring judgment]. Codeine fails as an analgesic in phenoconverted CYP2D6 poor metabolizers, as in genetic ones [S4, moderate].

## 9. Failure and pathophysiology
Genotype-guided dosing without a medication and illness review mispredicts exposure. Inflammation and infection reduce CYP3A and other enzyme activity, so a normal metabolizer in sepsis may behave as intermediate [S1, moderate] [S2, moderate].

## 10. Observables and measurement
Probe-drug phenotyping (metabolic ratios) or concentration-to-dose ratios compared with genotype expectation; in practice inferred from inhibitor strength [S2, moderate].

## 11. Temporal behaviour
Onset and offset follow the cause: reversible inhibition within days of starting or stopping the inhibitor; mechanism-based inhibition and induction over days to weeks; inflammation-related change with the illness course [S1, moderate].

## 12. Clinical reasoning use
Question: does this patient's genotype still predict their metabolic capacity now? Ignoring phenoconversion makes a pharmacogenomic result falsely reassuring. [authoring judgment]

## 13. Intervention and pharmacological evidence
CPIC guidance advises considering concomitant CYP2D6 inhibitors when translating genotype to phenotype [Evidence: guideline] [S4, moderate]. Label recommendations for metoprolol with strong CYP2D6 inhibitors (monitoring, dose caution) [Evidence: guideline] [S3, moderate].

## 14. Non-biological realization
Runtime conditions overriding a nominal specification: a service specified for high throughput that runs slowly because a co-tenant saturates a shared resource. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Activity score AS_functional = AS_genotype·m, where m is a multiplier for inhibitor or state (for example 0 for a strong inhibitor, 0.5 for a moderate one, in proposed schemes); phenotype category assigned from AS_functional; phenoconversion if category(AS_functional) differs from category(AS_genotype). [S2, low]

## 16. Parameters and ranges
- genotype-derived activity score | AS_geno | genotype-specific | dimensionless | [S4, moderate]
- inhibitor multiplier on activity score | m_inhib | inhibitor-specific, proposed 0 for strong inhibitors | dimensionless | [S2, low]

## 17. Computational realization
A `PhenoconversionFlag{patient, pathway, genotype_phenotype, functional_phenotype, cause, interval}` raised when a medication list or state contains a known modifier. RT05 refuses genotype-only dosing when a flag is active (A03, A12); RT07 recomputes exposure with the functional phenotype. [authoring judgment]

## 18. Predicate roles
No predicate names this class. An active flag is a reason for P017 ReassessmentRequired when exposure or effect differs from genotype-based expectation. [authoring judgment]

## 19. Executable check
`functional_phenotype(genotype, meds, states)` returns the category. It refuses a genotype-only phenotype when a listed strong inhibitor or inducer is present, refuses a result without a time interval, and refuses unknown modifiers silently treated as neutral.

## 20. Falsifier
If CYP2D6 genotypic normal metabolizers on a strong CYP2D6 inhibitor showed metoprolol exposure equal to uninhibited normal metabolizers, the exemplar would be wrong.

## 21. Competency questions
- Is this patient's functional metabolizer status different from their genotype today?
- Which co-medications or states cause the difference, and for how long?

## 22. Axiom bindings
- A03 Observation-state separation: genotype is an observation; functional capacity is the state.
- A02 State-time binding: phenoconversion holds over an interval.
- A45 Reference contextuality: pathway and cause are named.
- A12 Uncertainty explicitness: inferred functional phenotype carries uncertainty.

## 23. Source register
- S1: Shah RR and Smith RL, 2015, Addressing phenoconversion: the Achilles' heel of personalized medicine, British Journal of Clinical Pharmacology 79(2):222 to 240.
- S2: Klomp SD, Manson ML, Guchelaar HJ and Swen JJ, 2020, Phenoconversion of cytochrome P450 metabolism: a systematic review, Journal of Clinical Medicine 9(9):2890.
- S3: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, clinical pharmacology and drug interactions (revision to confirm).
- S4: Clinical Pharmacogenetics Implementation Consortium (CPIC) guideline for CYP2D6 and opioid therapy, Clinical Pharmacology and Therapeutics (2021 update; volume and pages to confirm).

## 24. Known gaps and limitations
Release finding: the parent Pathway capacity phenotype is a "stable categorical level"; phenoconversion is a mismatch state, not a level, and not stable. It is better a state relating two phenotype assignments (a child of System state or a Relational entity). Release finding: the relation set lacks a "causes" reading from the effect side, so causes are linked with BCSOR:019 perturbed by. The activity-score multipliers are proposals in the literature, graded low.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
