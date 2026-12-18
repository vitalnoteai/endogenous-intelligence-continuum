---
id: BCSO:0745
label: Recombination
module: M24
parent: BCSO:0014
constraints: A02, A14, A53
predicates: none
links:
  - BCSOR:024 BCSO:0739 | recombination causes new specification variants by joining segments from different sources
  - BCSOR:001 BCSO:0736 | part of: meiotic recombination is part of sexual reproduction
  - BCSOR:025 BCSO:0772 | somatic V(D)J recombination contributes most of the diversity of the lymphocyte detector repertoire
  - BCSOR:044 BCSO:0752 | precedes: receptor genes are recombined before clonal selection acts on the receptors they encode
  - BCSOR:098 BCSO:0288 | aberrant recombination is a hazard: chromosomal translocations can create oncogenic fusion genes
---
# BCSO:0745 Recombination

## 1. Identity
ID BCSO:0745, label Recombination, module M24 Biological Organization & Function, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 3).
Definition: "A process combining parts of two or more encoded specifications into a new specification."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process acting on information content entities (encoded specifications) and producing a new one. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
Instances: meiotic crossing over between homologous chromosomes; V(D)J recombination assembling antigen receptor genes in developing lymphocytes; class-switch recombination; bacterial conjugation and transduction; crossover in a genetic algorithm.
- Specification variant BCSO:0739: the product (a difference from a reference); point mutation produces variants without recombination.
- Reproduction BCSO:0736: may include recombination (sexual) or not (clonal).
- Division cycle BCSO:0743: mitotic division copies without recombining (mitotic recombination is rare and usually pathological).
- Clonal selection BCSO:0752: acts after recombination on the products.
- DNA repair by homologous recombination: uses a template to restore, not to create a new combination; it falls under Component quality control BCSO:0726 unless it yields a new combination.

## 4. Necessary conditions
- Two or more source specifications (or segments).
- Joining of parts from different sources into one specification.
- A product that differs from each source. If the product equals a source, it was copying or repair.

## 5. Required attributes
- `source_specs[]`, `product_spec`, `mechanism` (meiotic crossover, V(D)J, class switch, horizontal transfer, algorithmic crossover), `breakpoints[]`, `scale` (A53), `time` (A02), `fidelity` (in-frame or not).

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- causes (BCSOR:024) BCSO:0739 Specification variant: the causal model is strand exchange or segment joining.
- part of (BCSOR:001) BCSO:0736 Reproduction: meiotic recombination in sexual reproduction.
- contributes to (BCSOR:025) BCSO:0772 Detector repertoire: combinatorial and junctional diversity of receptors.
- precedes (BCSOR:044) BCSO:0752 Clonal selection.
- has hazard (BCSOR:098) BCSO:0288 Hazard: translocations (BCR-ABL in chronic myeloid leukaemia).

## 7. Domain profile bindings
Not warranted: recombination is a molecular process; specific recombination products are described with HGVS and cytogenetic nomenclature (ISCN) in a genetics profile, not by a code for the process.

## 8. Physiological exemplar
In developing B and T lymphocytes, RAG enzymes join one of many V, D and J segments; combinatorial choice plus junctional additions and deletions yield a receptor repertoire far larger than the genome could encode segment by segment [S1, high] [S2, high]. Human meiosis averages several dozen crossovers per meiosis, at least one per chromosome pair for correct segregation [S1, moderate]. The haemorrhage exemplar does not fit; the honest example is immunological.

## 9. Failure and pathophysiology
RAG deficiency abolishes V(D)J recombination and causes severe combined immunodeficiency [S2, high]. Illegitimate recombination produces translocations; the Philadelphia chromosome t(9;22) fuses BCR and ABL1 and drives chronic myeloid leukaemia [S3, high]. Meiotic failure of crossing over leads to non-disjunction and aneuploidy [S1, high].

## 10. Observables and measurement
Karyotype and fluorescence in situ hybridization for translocations, sequencing of receptor repertoires (clonotype counts), linkage maps (centimorgans) for meiotic recombination rates, and PCR for specific fusion transcripts (BCR-ABL1 quantified as a percentage on the international scale) [S2, high] [S4, high].

## 11. Temporal behaviour
V(D)J recombination occurs during lymphocyte development (thymus and marrow), declining with thymic involution in adults; meiotic recombination occurs in prophase I; translocations arise as discrete events and are inherited by descendants [S1, high] [S2, high].

## 12. Clinical reasoning use
Questions: is a lymphocyte population polyclonal (recombination diversity intact) or clonal (malignancy or selection)? Is a fusion gene present that defines a disease and a target? Clonality assays rely on recombined receptor gene rearrangements [S2, high]. Ignoring the class misses the origin of both immune diversity and some leukaemias.

## 13. Intervention and pharmacological evidence
Imatinib, inhibiting the BCR-ABL tyrosine kinase produced by a recombination event, induced high rates of haematological response in chronic-phase chronic myeloid leukaemia [Evidence: RCT] [S4, high]. No drug targets physiological recombination; haematopoietic stem cell transplant corrects RAG-deficient immunodeficiency [Evidence: observational] [S2, moderate].

## 14. Non-biological realization
Crossover in genetic algorithms, combining parts of two parent solutions into an offspring solution, and model merging that combines weights from two models [S5, high] [authoring judgment]. Mapping kind: structural; TM0. A merge conflict that produces an inconsistent configuration is the counterpart of an illegitimate recombination.

## 15. Mathematical representation
Specifications as sequences s_1, s_2 over an alphabet; single-point crossover at position k yields c = s_1[1..k] ⊕ s_2[k+1..n]. Repertoire diversity from V(D)J: combinatorial count N_comb = n_V · n_D · n_J (heavy chain) times light-chain combinations, multiplied by junctional diversity, giving a potential diversity many orders larger than the realized repertoire. Genetic map distance d (in morgans) relates to recombination fraction r by Haldane's function r = (1 − e^{−2d})/2.

## 16. Parameters and ranges
- recombination fraction as a function of map distance (Haldane) | r_Haldane | (1 − e^(−2d))/2 | fraction | [S1, moderate]
- crossovers per human meiosis | n_CO_meiosis | several dozen, at least one per chromosome pair | count | [S1, low]
- realized naive T cell receptor diversity in a human adult | D_TCR | about 2.5 × 10^7 | distinct receptors | [S6, moderate]

## 17. Computational realization
A `Recombination` event `{sources[], product, mechanism, breakpoints, time}` linking specification records. RT12 (provenance and replay) keeps the lineage so a product can be traced to its sources; RT05 (semantic validator) refuses a recombination record whose product equals a source; RT06 (event-sourced state store) records clonal lineages derived from one recombination. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Recombination; it acts on specification lineage, which no predicate in the release evaluates.

## 19. Executable check
`validate_recombination(x)` refuses an instance with fewer than two source specifications, refuses one whose product equals a source, and refuses a mechanism label inconsistent with scale (V(D)J outside lymphocytes).

## 20. Falsifier
If a process labelled recombination produced a product attributable entirely to one source (for example, gene conversion that restores the template exactly), it would not meet the definition and would be repair or copying.

## 21. Competency questions
- Which sources were combined, and where are the breakpoints?
- Is this lymphocyte population polyclonal or clonal?
- Is a disease-defining fusion product present?

## 22. Axiom bindings
- A02 State-time binding: recombination events are dated in a lineage.
- A14 Causal-claim burden: a variant attributed to recombination names the mechanism and breakpoints.
- A53 Scale binding: molecular events with cell- and population-level consequences.

## 23. Source register
- S1: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; meiosis and genetic recombination chapters; edition and page to confirm.
- S2: Murphy K and Weaver C, 2022, Janeway's Immunobiology, 10th edition, W. W. Norton; generation of lymphocyte antigen receptors; edition and page to confirm.
- S3: Rowley JD, 1973, A new consistent chromosomal abnormality in chronic myelogenous leukaemia identified by quinacrine fluorescence and Giemsa staining, Nature 243(5405):290 to 293.
- S4: Druker BJ et al., 2001, Efficacy and safety of a specific inhibitor of the BCR-ABL tyrosine kinase in chronic myeloid leukemia, New England Journal of Medicine 344(14):1031 to 1037.
- S5: Holland JH, 1975, Adaptation in Natural and Artificial Systems, University of Michigan Press.
- S6: Arstila TP et al., 1999, A direct estimate of the human alphabeta T cell receptor diversity, Science 286(5441):958 to 961.

## 24. Known gaps and limitations
Release finding: the definition requires "two or more encoded specifications", but V(D)J recombination rearranges segments within one locus of one genome; it fits only if gene segments count as specifications, which stretches BCSO:0729 Encoded specification. Translocations combine parts of two chromosomes of one genome, with the same issue. Part of BCSO:0736 uses BCSOR:001 for a process-in-process relation. The meiotic crossover count is graded low; the exact mean differs by sex and study. Wished relation: "produces" from a process to an information artifact (causes is used), and "has descendant" for lineage.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0: coherent specification only.
