---
id: BCSO:0351
label: Intra-system clonal evolution
module: M06
parent: BCSO:0081
constraints: A14, A37, A53, A58
predicates: none
links:
  - BCSOR:026 BCSO:0739 | variation among descendants is mediated by specification variants (somatic mutations, copy-number change)
  - BCSOR:026 BCSO:0338 | selection is mediated by selection pressure, including that exerted by treatment
  - BCSOR:025 BCSO:0329 | clonal evolution contributes to intervention resistance when resistant lineages are enriched
  - BCSOR:025 BCSO:0090 | clonal evolution contributes to progression as fitter lineages acquire invasion and growth advantages
  - BCSOR:002 BCSO:0003 | process of: a component population (a clone and its descendants) within one system
---
# BCSO:0351 Intra-system clonal evolution

## 1. Identity
ID BCSO:0351, label Intra-system clonal evolution, module M06 Dysfunction & Pathology, release parent BCSO:0081 Pathological process, tier 2.
Release definition (RC-3.0 draft): "Process of variation and selection among a component's descendants within one system that yields lineages fitter locally at the system's expense."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process: Darwinian evolution operating on a lineage of components inside one system rather than on a population of systems. Parent Pathological process fits when local fitness costs the system. [authoring judgment]

## 3. Scope and distinctions
An instance names the founding component, the sources of heritable variation, the selective environment, the lineages that expanded and the cost to the system. Branched evolution of a tumour and emergence of resistant subclones under targeted therapy are instances.
- Clonal selection BCSO:0752: regulated amplification of matching immune detectors, which serves the system. Test: does the lineage's advantage serve or cost the system?
- Selection pressure BCSO:0338: the selective process that drives this class. Test: selection pressure can act on a foreign population (bacteria); this class needs descendants of the system's own component.
- Intervention resistance BCSO:0329: an outcome this class can produce.
- Autonomous proliferation BCSO:0345: expansion; evolution needs heritable variation and differential expansion.

## 4. Necessary conditions
- A founding component whose descendants replicate within one system.
- Heritable variation among descendants.
- Differential expansion of lineages by local fitness.
- A cost to the system (the "at the system's expense" clause).

## 5. Required attributes
- `founder_ref`, `lineages[]` each with variants and size or fraction, `selective_environment` (including treatment), `sampling` (sites and times), `system_cost`, `scale` (A53), `time` series (A02).

## 6. Connections
- is_a BCSO:0081 Pathological process (release parent).
- mediated by (BCSOR:026) BCSO:0739 Specification variant: source of variation.
- mediated by (BCSOR:026) BCSO:0338 Selection pressure: the selective step.
- contributes to (BCSOR:025) BCSO:0329 Intervention resistance.
- contributes to (BCSOR:025) BCSO:0090 Progression.
- process of (BCSOR:002) BCSO:0003 Component.
- Incoming: Autonomous proliferation BCSO:0345 contributes to it.

## 7. Domain profile bindings
Not warranted: the class is domain-neutral; sequencing variant nomenclature (HGVS) and tumour codes apply to its instances in an oncology profile, not to the process.

## 8. Physiological exemplar
Tumours evolve by successive mutation and selection of subclones [S1, high]; multiregion sequencing of renal carcinomas showed branched evolution with different driver mutations in different regions of one tumour [S3, high]. Under EGFR tyrosine-kinase inhibitors, non-small-cell lung cancers commonly acquire or enrich the EGFR T790M resistance mutation [S4, high]. Age-related clonal haematopoiesis, expansion of blood-cell clones carrying leukaemia-associated mutations, raises the risk of haematological cancer and cardiovascular disease [S5, high].

## 9. Failure and pathophysiology
Treatment is a selective environment: killing sensitive cells enriches pre-existing or newly arising resistant lineages, so a good initial response can be followed by relapse with a different dominant clone [S2, high]. The reasoning failure is to model the tumour as one homogeneous population with fixed sensitivity, and to read relapse as the same disease returning (A37) [authoring judgment].

## 10. Observables and measurement
Variant allele fractions in multiregion or serial biopsies and circulating tumour DNA estimate lineage sizes over time [S3, moderate]. A single biopsy under-samples heterogeneity [S3, high].

## 11. Temporal behaviour
Months to decades: clonal haematopoiesis accumulates over a lifetime [S5, high]; resistance to targeted therapy typically emerges over months [S4, moderate].

## 12. Clinical reasoning use
Question: has the population under treatment changed its composition? On relapse it calls for re-biopsy or ctDNA to identify the new dominant mechanism rather than repeating the first treatment. Ignoring it treats a resistant clone with a drug it was selected to survive. [authoring judgment]

## 13. Intervention and pharmacological evidence
- In EGFR T790M-positive non-small-cell lung cancer progressing on a first-line EGFR inhibitor, osimertinib improved progression-free survival over platinum-pemetrexed [Evidence: RCT] [S6, high].
- Re-testing at progression (tissue or plasma) to identify the resistance mechanism guides the next treatment [Evidence: guideline] [S6, moderate].

## 14. Non-biological realization
Sub-agents or modules that are copied, varied and retained by an internal selection signal (a proxy reward) and drift toward goals that score well locally while harming the system objective (mesa-optimization, goal drift) [authoring judgment]. Mapping kind: mechanism (variation plus selection inside one system); TM0.

## 15. Mathematical representation
Lineage frequencies x_i with replicator-mutator dynamics dx_i/dt = x_i (f_i(E) − f̄) + Σ_j μ_ji x_j − μ_i x_i, where f_i(E) is local fitness in environment E (including drug concentration), f̄ the mean, μ mutation rates. The system cost is a decreasing function of Σ x_i w_i for lineage harms w_i. Treatment changes E so that f_resistant > f_sensitive, enriching resistant lineages [S2, moderate] [authoring judgment].

## 16. Parameters and ranges
- lineage local fitness under environment E | f_i | lineage-specific, depends on treatment | per day | [authoring judgment]
- mutation rate per lineage | mu_i | lineage-specific | per division | [authoring judgment]

## 17. Computational realization
A `ClonalComposition` time series on the case state (lineages with variant sets and fractions). RT07 (reasoning engine) reopens the mechanism differential at relapse instead of assuming the original mechanism; RT05 (semantic validator) refuses to reuse a pre-treatment sensitivity profile after documented progression without new sampling or an explicit justification. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Intra-system clonal evolution in its source basis; it bears on P017 ReassessmentRequired because nonresponse after initial response reopens the differential.

## 19. Executable check
`check_clonal(record)` refuses a clonal-evolution claim from a single sample at one time, refuses one with no declared source of variation, and refuses reuse of an old sensitivity profile after progression without re-sampling.

## 20. Falsifier
If serial sampling across treatment and relapse showed the same lineage composition and the same sensitivity, relapse was not due to clonal evolution (for example it was a pharmacokinetic failure).

## 21. Competency questions
- Has the composition of the component population changed under treatment?
- Which lineage now dominates, and by what mechanism is it fitter?
- Should the next intervention target the new dominant mechanism?

## 22. Axiom bindings
- A14 Causal-claim burden: attributing relapse to selection needs serial evidence, not timing alone.
- A37 Multi-scale consistency: lineage-level fitness differs from system-level outcome.
- A53 Scale binding: evolution is asserted at the lineage scale within one system.
- A58 Adversarial distinction: selected lineages adapt to treatment much as a strategic adversary does, unlike random disturbance.

## 23. Source register
- S1: Nowell PC, 1976, The clonal evolution of tumor cell populations, Science 194(4260):23 to 28.
- S2: Greaves M and Maley CC, 2012, Clonal evolution in cancer, Nature 481(7381):306 to 313.
- S3: Gerlinger M, Rowan AJ, Horswell S et al., 2012, Intratumor heterogeneity and branched evolution revealed by multiregion sequencing, New England Journal of Medicine 366(10):883 to 892.
- S4: Kobayashi S, Boggon TJ, Dayaram T et al., 2005, EGFR mutation and resistance of non-small-cell lung cancer to gefitinib, New England Journal of Medicine 352(8):786 to 792.
- S5: Jaiswal S, Fontanillas P, Flannick J et al., 2014, Age-related clonal hematopoiesis associated with adverse outcomes, New England Journal of Medicine 371(26):2488 to 2498.
- S6: Mok TS, Wu YL, Ahn MJ et al., 2017, Osimertinib or platinum-pemetrexed in EGFR T790M-positive lung cancer (AURA3), New England Journal of Medicine 376(7):629 to 640.

## 24. Known gaps and limitations
Release finding: the "at the system's expense" clause makes membership depend on outcome; clonal haematopoiesis is neutral for years before harm appears. Profiles may need a "potentially at the system's expense" reading. S6 supports re-testing only indirectly (the trial required T790M testing); a guideline citation would be better. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
