---
id: BCSO:0730
label: Expression process
module: M24
parent: BCSO:0014
constraints: A02, A03, A53
predicates: none
links:
  - BCSOR:009 BCSO:0731 | expression is regulated by expression regulation (transcriptional and post-transcriptional control)
  - BCSOR:015 BCSO:0324 | expression consumes energy currency (ATP and GTP for transcription and translation)
  - BCSOR:071 BCSO:0227 | expression-mediated responses have a latency of hours between signal and changed protein level
  - BCSOR:018 BCSO:0729 | expression is constrained by the encoded specification: only encoded components can be expressed
  - BCSOR:073 BCSO:0224 | expression proceeds at a condition-dependent rate of change of product level
---
# BCSO:0730 Expression process

## 1. Identity
ID BCSO:0730, label Expression process, module M24 Biological Organization & Function, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 2).
Definition: "A process by which part of an encoded specification is read out into functional components at a condition-dependent rate."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process linking an information content entity to material components. Parent Process BCSO:0014 fits. [authoring judgment]

## 3. Scope and distinctions
Instances: transcription and translation of a gene into protein, production of functional non-coding RNA, induction of an enzyme by its substrate.
- Expression regulation BCSO:0731: decides which parts, when and how much; expression is the read-out itself.
- Turnover BCSO:0742: synthesis plus degradation of a component population; expression is the synthesis limb for encoded components.
- Signal transduction BCSO:0636: carries a signal to the nucleus; expression is what may follow.
- Metabolism BCSO:0734: transforms resources; expression builds encoded components.

## 4. Necessary conditions
- An encoded specification segment.
- Read-out into a functional product.
- A rate that depends on conditions. Remove condition dependence and it is constitutive synthesis, which is still expression but with a fixed rate parameter.

## 5. Required attributes
- `specification_segment` (gene), `product` (RNA, protein), `rate` with unit, `conditions`.
- `cell_or_tissue` (A53), `latency`, `product_half_life`, `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process.
- regulated by (BCSOR:009) BCSO:0731 Expression regulation.
- consumes (BCSOR:015) BCSO:0324 Energy currency: protein synthesis is among the largest ATP and GTP costs of a cell.
- has latency (BCSOR:071) BCSO:0227 Latency: hours from signal to protein.
- constrained by (BCSOR:018) BCSO:0729 Encoded specification.
- changes at rate (BCSOR:073) BCSO:0224 Rate of change.

## 7. Domain profile bindings
Gene Ontology "gene expression" (GO:0010467, to confirm against the current release) binds the molecular profile; expression measurements are reported against gene identifiers (HGNC, Ensembl) [S4, moderate].

## 8. Physiological exemplar
Glucocorticoids act largely through expression: hydrocortisone binds the glucocorticoid receptor, which changes transcription of target genes; among the effects relevant to shock is increased expression of adrenergic receptors and of enzymes of catecholamine synthesis, which is one proposed reason steroids reduce vasopressor requirements in septic shock [S2, moderate] [S5, moderate]. The response takes hours, unlike the seconds of noradrenaline's receptor action.

## 9. Failure and pathophysiology
Too little (haploinsufficiency, translational shutdown under stress), too much (oncogene amplification), wrong place or time. The reasoning error is treating an mRNA level as a protein level or as function: mRNA and protein correlate only partly, and protein activity is regulated further [S3, high] (A03).

## 10. Observables and measurement
mRNA by quantitative PCR or sequencing (relative units, transcripts per million), protein by immunoassay or mass spectrometry (concentration units), reporter assays in research [S1, high] [S3, high].

## 11. Temporal behaviour
Transcription and translation of a typical gene take minutes to an hour; a new steady-state protein level takes several product half-lives; in mammalian cells, median mRNA half-life was about 9 hours and median protein half-life about 46 hours in one large study [S3, moderate].

## 12. Clinical reasoning use
Question: does this effect require new synthesis, and how long until it appears? It explains the delayed onset of steroid, thyroid hormone and enzyme-inducer effects, and why they outlast the agent [S2, moderate] [S1, high].

## 13. Intervention and pharmacological evidence
In septic shock with ongoing vasopressor need, intravenous hydrocortisone is suggested by the Surviving Sepsis Campaign 2021, based on trials showing faster shock reversal [Evidence: guideline] [S5, high]. Enzyme inducers (rifampicin) increase expression of CYP3A4 and transporters, lowering exposure to substrates over days [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
Instantiation of modules or features from code or weights at runtime: a service starts only the components a request needs [authoring judgment]. Mapping kind: functional; TM0. The analogy holds for "the specification is not the running system" and for latency (cold start). It breaks on rate: biological expression is graded and noisy, with product levels set by synthesis and degradation, while software instantiation is mostly on or off.

## 15. Mathematical representation
Two-stage model: dm/dt = k_tx(c) − δ_m·m, dp/dt = k_tl·m − δ_p·p, where c are conditions; steady state p* = k_tx·k_tl/(δ_m·δ_p); time to approach steady state is governed by the slower of 1/δ_m and 1/δ_p.

## 16. Parameters and ranges
- median mammalian mRNA half-life, cultured fibroblasts | t_half_mRNA | about 9 | hours | [S3, moderate]
- median mammalian protein half-life, cultured fibroblasts | t_half_protein | about 46 | hours | [S3, moderate]
- steady-state protein level form | p_ss | k_tx·k_tl/(δ_m·δ_p) | molecules per cell | [S3, high]

## 17. Computational realization
An `ExpressionProcess` `{gene, product, rate_model, conditions, latency, half_lives, tissue}`. RT04 (type and unit checker) refuses mixing relative expression units with concentrations; RT05 (semantic validator) refuses treating an mRNA level as a protein or function measure, and refuses expecting an expression-mediated effect earlier than its declared latency; RT11 (monitor) sets observation windows by latency. [authoring judgment]

## 18. Predicate roles
No predicate names Expression process in its source basis. Expected latency of expression-mediated drugs sets the temporal window in which P017 ReassessmentRequired may treat absence of response as nonresponse [S6, high]. [authoring judgment]

## 19. Executable check
`validate_expression(e)` refuses an instance with no declared specification segment or product, refuses relative and absolute units in one comparison, and refuses labelling a drug nonresponsive before its expression latency has passed.

## 20. Falsifier
If an effect attributed to expression appeared fully with transcription or translation blocked, it was not mediated by expression.

## 21. Competency questions
- Does this effect need new synthesis, and when will it appear?
- Is the measured level mRNA, protein or activity?
- How long will the effect outlast the signal?

## 22. Axiom bindings
- A02 State-time binding: product levels lag signals by declared latencies.
- A03 Observation-state separation: an mRNA measurement is not the functional component.
- A53 Scale binding: expression in a cell type is not projected to tissue without a mixture model.

## 23. Source register
- S1: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; from DNA to protein and control of gene expression chapters; edition and page to confirm.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenocortical steroids and drug metabolism chapters; edition and page to confirm.
- S3: Schwanhäusser B et al., 2011, Global quantification of mammalian gene expression control, Nature 473(7347):337 to 342.
- S4: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S6: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P017.

## 24. Known gaps and limitations
The mechanism by which hydrocortisone reduces vasopressor need is not settled; the receptor-expression account is one of several (with non-genomic and anti-inflammatory effects), graded moderate. Expression of non-coding RNAs fits the definition ("functional components") but the record's model is protein-centred. Wished relation: "expresses / expressed by" from a system or process to a specification segment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
