---
id: BCSO:0733
label: Heritable expression state
module: M24
parent: BCSO:0016
constraints: A02, A03, A56
predicates: none
links:
  - BCSOR:121 BCSO:0730 | modulates: the state sets which segments are read and at what level without changing specification content
  - BCSOR:117 BCSO:0286 | has quality: the state persists after the inducing signal is gone (hysteresis)
  - BCSOR:102 BCSO:0191 | indicated by: DNA methylation biomarkers and epigenetic clocks indicate the state
  - BCSOR:025 BCSO:0724 | epigenetic alteration contributes to ageing
  - BCSOR:070 BCSO:0222 | the state persists for a declared duration, often across many cell divisions
---
# BCSO:0733 Heritable expression state

## 1. Identity
ID BCSO:0733, label Heritable expression state, module M24 Biological Organization & Function, parent BCSO:0016 System state (RC-3.0 draft addition, Tier 2).
Definition: "A persistent configuration that modulates expression of an encoded specification without altering its content and can be transmitted to descendant units."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A state of a unit (chromatin configuration, DNA methylation pattern) with a memory property. Parent System state BCSO:0016 fits. [authoring judgment]

## 3. Scope and distinctions
Instances: DNA methylation at promoters, X-chromosome inactivation, genomic imprinting, Polycomb-maintained silencing of lineage genes, cell-identity chromatin states.
- Encoded specification BCSO:0729: content; this class changes read-out, not content.
- Specification variant BCSO:0739: a content change; this class leaves sequence unchanged.
- Modulatory state BCSO:0634: fast, reversible state that changes gain; this class persists through division.
- Memory trace BCSO:0673: a learned representation in neural tissue; some of its maintenance may use epigenetic mechanisms, but the class is defined by what it stores (experience), not by inheritance.

## 4. Necessary conditions
- A configuration that changes expression of specification segments.
- No change to specification content.
- Persistence and transmissibility to descendant units. Remove transmissibility and it is an ordinary regulatory state.

## 5. Required attributes
- `unit_ref`, `loci`, `mark_kind` (methylation, histone modification, chromatin state), `expression_effect`.
- `inducing_signal` where known, `persistence` (divisions or time), `reversibility`, `time` (A02).

## 6. Connections
- is_a BCSO:0016 System state.
- modulates (BCSOR:121) BCSO:0730 Expression process: changes read-out without supplying content.
- has quality (BCSOR:117) BCSO:0286 Hysteresis: the state outlasts its cause.
- indicated by (BCSOR:102) BCSO:0191 Biomarker: methylation profiles; epigenetic clocks estimate ageing state.
- contributes to (BCSOR:025) BCSO:0724 Ageing: epigenetic alteration is a hallmark of ageing.
- persists for (BCSOR:070) BCSO:0222 Duration.

## 7. Domain profile bindings
Not a clinical coding target; research profiles bind assay identifiers (methylation array probes) and Gene Ontology terms for chromatin silencing, identifiers to confirm [S4, moderate].

## 8. Physiological exemplar
In differentiated cells, lineage-inappropriate genes are silenced by Polycomb and DNA methylation, and the pattern is copied to daughter cells by maintenance methyltransferase (DNMT1) during replication, which is why a hepatocyte divides into hepatocytes [S1, high] [S2, high]. Epigenetic clocks built from methylation at a few hundred CpG sites estimate age with errors of a few years across tissues [S3, high].

## 9. Failure and pathophysiology
Aberrant promoter hypermethylation silences tumour suppressors in cancer and myelodysplasia; imprinting disorders (Prader-Willi, Angelman) follow loss of parent-specific expression [S1, high] [S2, high]. The reasoning error is treating a heritable effect as genetic: an inherited expression difference is not evidence of a sequence variant (A03).

## 10. Observables and measurement
Bisulfite sequencing or methylation arrays (beta values 0 to 1 per CpG), chromatin immunoprecipitation, methylation-based clocks (estimated age in years) [S3, high].

## 11. Temporal behaviour
Established over hours to days, maintained across many divisions for years, reversible by active demethylation or by hypomethylating drugs over treatment cycles [S1, high] [S5, high].

## 12. Clinical reasoning use
Question: is this persistent expression difference carried by content or by state? The answer decides whether a hypomethylating agent can help and whether a germline test is informative [S5, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Azacitidine, a DNA methyltransferase inhibitor, prolonged overall survival compared with conventional care in higher-risk myelodysplastic syndromes [Evidence: RCT] [S5, high].

## 14. Non-biological realization
Adapter layers, configuration overlays or cached state inherited by spawned instances without changing base weights or code [authoring judgment]. Mapping kind: functional; TM0. The analogy holds for "same specification, different persistent behaviour, inherited by copies". It breaks because a configuration overlay is explicit and can be read in full, while a biological expression state is distributed over many marks whose combined effect is only partly understood, and its copying is error-prone (epigenetic drift).

## 15. Mathematical representation
A bistable mark system: dm/dt = k_rec·m·(1 − m) − k_loss·m + s(t), with m the marked fraction at a locus; after s(t) returns to zero, m stays at the high stable point if k_rec > k_loss. Across division, m_daughter = f_maint·m_parent with maintenance fidelity f_maint close to 1.

## 16. Parameters and ranges
- methylation beta value per CpG | beta_CpG | 0 to 1 | dimensionless | [S3, high]
- maintenance fidelity per division form | f_maint | m_daughter/m_parent | dimensionless | [authoring judgment]

## 17. Computational realization
A `HeritableExpressionState` `{unit, loci, marks, expression_effect, persistence, reversibility}` carried with a unit and copied to descendants. RT05 (semantic validator) refuses classifying an inherited expression difference as a sequence variant without sequence evidence (A03), and refuses a state with no persistence evidence; RT06 (event-sourced state store) keeps the inheritance lineage of the state. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate in the release names or reads heritable expression states, and none of the 18 has a conjunct this class supplies.

## 19. Executable check
`validate_heritable_state(h)` refuses an instance that alters specification content (that is a variant), refuses one with no evidence of transmission to descendant units, and refuses methylation values outside 0 to 1.

## 20. Falsifier
If the expression difference disappeared in the first division after the inducing signal was removed, it was not heritable and does not belong to this class.

## 21. Competency questions
- Is this persistent expression difference carried by content or by state?
- Will it be passed to daughter cells?
- Can it be reversed pharmacologically?

## 22. Axiom bindings
- A02 State-time binding: the state is time indexed and has a declared persistence.
- A03 Observation-state separation: an inherited expression pattern is not evidence of a sequence change.
- A56 Regime awareness: bistable marks do not revert when the inducing signal is removed.

## 23. Source register
- S1: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; control of gene expression chapter, epigenetic mechanisms; edition and page to confirm.
- S2: Allis CD and Jenuwein T, 2016, The molecular hallmarks of epigenetic control, Nature Reviews Genetics 17(8):487 to 500.
- S3: Horvath S, 2013, DNA methylation age of human tissues and cell types, Genome Biology 14(10):R115.
- S4: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.
- S5: Fenaux P et al., 2009, Efficacy of azacitidine compared with that of conventional care regimens in the treatment of higher-risk myelodysplastic syndromes: a randomised, open-label, phase III study, Lancet Oncology 10(3):223 to 232.

## 24. Known gaps and limitations
Whether azacitidine's benefit is mediated by reversing heritable silencing (rather than cytotoxicity) is not established; the record cites the outcome, not the mechanism. Transgenerational epigenetic inheritance in humans is contested and is not asserted here; "descendant units" is read as daughter cells. Wished relation: "inherited by / inherits from" between a unit's state and its descendants.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
