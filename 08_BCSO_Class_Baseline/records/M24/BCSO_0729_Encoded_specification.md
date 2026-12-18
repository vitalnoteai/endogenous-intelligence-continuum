---
id: BCSO:0729
label: Encoded specification
module: M24
parent: Information content entity
constraints: A03, A35, A53
predicates: none
links:
  - BCSOR:103 BCSO:0003 | is about: the specification describes the components a system can construct
  - BCSOR:103 BCSO:0013 | is about: the specification bounds the operating repertoire (functions) a system can express
  - BCSOR:003 BCSO:0730 | the specification participates in the expression process as the template that is read out
  - BCSOR:003 BCSO:0736 | the specification participates in reproduction, where it is replicated and transmitted
  - BCSOR:103 BCSO:0738 | is about: a genome specifies a self-maintaining unit (the cell) and its descendants
---
# BCSO:0729 Encoded specification

## 1. Identity
ID BCSO:0729, label Encoded specification, module M24 Biological Organization & Function, parent Information content entity (RC-3.0 draft addition, Tier 2).
Definition: "A persistent, replicable information content entity that specifies the components and operating repertoire a system can construct and express."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity, carried by a material bearer (DNA) but not identical to it: two genomes with the same sequence are the same specification in different bearers. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
Instances: a human genome (nuclear and mitochondrial), a viral genome, a plasmid; outside biology, source code or a configuration repository.
- Expression process BCSO:0730: reads part of the specification out; the specification is what can be built, expression is what is being built now.
- Heritable expression state BCSO:0733: modulates which parts are read without changing content.
- Specification variant BCSO:0739 (child): a difference relative to a reference specification.
- Representation BCSO:0679 and Internal model BCSO:0671: information about the world held by a system; a specification is information about the system itself, for constructing it.
- Dataset BCSO:0474: a sequencing result is a dataset about a specification (A03: observation is not the thing observed).

## 4. Necessary conditions
- Persistence across the operating life of the system.
- Replicability: it can be copied to descendant units.
- Specificity: changing it changes what the system can construct. Remove specificity and it is a passive record, not a specification.

## 5. Required attributes
- `bearer` (molecule, file), `content_ref` and version or assembly (A35), `scope` (whole genome, locus).
- `reference_relation` where variants are described, `scale` (A53).

## 6. Connections
- is_a Information content entity.
- is about (BCSOR:103) BCSO:0003 Component: it encodes the parts (proteins, RNAs).
- is about (BCSOR:103) BCSO:0013 Function: it bounds the repertoire, without fixing which functions are active.
- participates in (BCSOR:003) BCSO:0730 Expression process: the template of expression.
- participates in (BCSOR:003) BCSO:0736 Reproduction: replicated and transmitted.
- is about (BCSOR:103) BCSO:0738 Self-maintaining unit: a cell carries the specification for constructing itself.

## 7. Domain profile bindings
Genome reference assemblies (GRCh38, T2T-CHM13) and HGNC gene symbols give the identifiers a genomic profile binds; HGVS nomenclature describes positions relative to a declared reference [S3, high] [S4, high].

## 8. Physiological exemplar
The human haploid nuclear genome is about 3.05 billion base pairs and encodes roughly 20,000 protein-coding genes; every nucleated cell carries the same specification, while cells differ in what they express [S3, high] [S2, high]. For the shock exemplar, the specification fixes which adrenergic receptor subtypes and metabolizing enzymes exist; their level and function vary with expression and variants, which is why responses to noradrenaline and metoprolol differ between people [S1, moderate].

## 9. Failure and pathophysiology
Specification errors are represented as variants (BCSO:0739): inherited or somatic changes in content. The reasoning error is genetic determinism: a specification bounds what can be built, but development, expression and environment decide what is built [S1, high].

## 10. Observables and measurement
Sequencing (whole genome, exome, panel) and genotyping produce datasets about a specification, with coverage and quality metrics; the specification itself is never observed directly (A03) [S3, high].

## 11. Temporal behaviour
Germline content is stable over a lifetime apart from somatic mutation, which accumulates with age and cell division; it changes between generations by mutation and recombination [S1, high].

## 12. Clinical reasoning use
Question: does the specification allow this component or function, and in what form? It separates "cannot build" (a null variant) from "is not building now" (expression), which matter differently for therapy: replacement versus induction [authoring judgment].

## 13. Intervention and pharmacological evidence
Gene-directed therapies alter or supplement the specification in target cells, e.g. adeno-associated virus gene therapy for spinal muscular atrophy (onasemnogene abeparvovec), first shown in an open-label single-arm trial [Evidence: observational] [S5, moderate]. Most drugs act on expression or on components, not on the specification [Evidence: expert consensus] [S1, moderate].

## 14. Non-biological realization
Source code, model weights or a configuration repository from which running instances are built [authoring judgment]. Mapping kind: structural; TM0. The analogy is close for the "can build" versus "is running" distinction, for versioning and diffs, and for replication. It breaks on two points: source code is designed and documented, while a genome has no designer and much of it has no known function; and code is compiled once into a binary, whereas a genome is read continuously and selectively by the system it built.

## 15. Mathematical representation
A string s over an alphabet Σ (four bases), with an expression map E: (s, state) → component levels; the constructible set C(s) = {components with a coding region in s}; repertoire R(s) ⊆ functions realizable from C(s). Two specifications are equal iff their strings are equal under a declared reference coordinate system.

## 16. Parameters and ranges
- human haploid nuclear genome length, T2T assembly | L_genome | about 3.05 × 10^9 | base pairs | [S3, high]
- human protein-coding gene count | N_genes | about 20,000 | genes | [S2, high]

## 17. Computational realization
An `EncodedSpecification` record `{bearer, assembly_version, content_hash, scope}`. RT03 (ontology and profile resolver) resolves the reference assembly; RT06 (event-sourced state store) versions specifications so variants refer to a fixed reference (A35); RT05 (semantic validator) refuses treating a sequencing dataset as the specification itself, and refuses inferring current function from specification alone. [authoring judgment]

## 18. Predicate roles
No predicate names Encoded specification in its source basis. The version-pinning a specification needs is the concern of P014 VersionClosed [S6, high]. [authoring judgment]

## 19. Executable check
`validate_specification(s)` refuses an instance with no declared reference assembly or version, refuses a claim of active function derived from the specification alone, and refuses variant coordinates that do not match the declared assembly.

## 20. Falsifier
If replacing a specification segment with an altered one changed nothing about what any descendant system could construct, under any condition tested, that segment would not be part of the specification in the sense of this class.

## 21. Competency questions
- Can the system build this component at all?
- Which reference assembly and version is this specification read against?
- Is this a "cannot build" or a "not building now" problem?

## 22. Axiom bindings
- A03 Observation-state separation: a sequencing result is not the specification.
- A35 Version provenance: specifications and reference assemblies are versioned and pinned.
- A53 Scale binding: locus, genome and population-level claims are distinct.

## 23. Source register
- S1: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; DNA, chromosomes and genomes, and control of gene expression chapters; edition and page to confirm.
- S2: International Human Genome Sequencing Consortium, 2004, Finishing the euchromatic sequence of the human genome, Nature 431(7011):931 to 945.
- S3: Nurk S et al., 2022, The complete sequence of a human genome, Science 376(6588):44 to 53.
- S4: den Dunnen JT et al., 2016, HGVS recommendations for the description of sequence variants: 2016 update, Human Mutation 37(6):564 to 569.
- S5: Mendell JR et al., 2017, Single-dose gene-replacement therapy for spinal muscular atrophy, New England Journal of Medicine 377(18):1713 to 1722.
- S6: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P014.

## 24. Known gaps and limitations
The definition says the specification "specifies the components and operating repertoire", which overstates: a genome specifies the components (and many regulatory elements) but the repertoire depends on development and environment, so the record reads "specifies" as "bounds". S2 reported 20,000 to 25,000 genes; later annotation has converged near 20,000, so the row is graded on that convergence. Wished relation: "specifies / specified by" from a specification to a component.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
