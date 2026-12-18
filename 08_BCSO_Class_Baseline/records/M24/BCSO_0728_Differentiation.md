---
id: BCSO:0728
label: Differentiation
module: M24
parent: BCSO:0727
constraints: A02, A53, A56
predicates: none
links:
  - BCSOR:026 BCSO:0731 | differentiation is mediated by expression regulation that selects the specialized program
  - BCSOR:006 BCSO:0733 | the differentiated identity is held as a heritable expression state
  - BCSOR:025 BCSO:0505 | differentiation contributes to forming specialized functional units
  - BCSOR:111 BCSO:0739 | inhibited by: a fusion specification variant (PML-RARA) blocks myeloid differentiation in acute promyelocytic leukaemia
  - BCSOR:121 BCSO:0643 | modulated by: hormones such as erythropoietin drive erythroid differentiation
---
# BCSO:0728 Differentiation

## 1. Identity
ID BCSO:0728, label Differentiation, module M24 Biological Organization & Function, parent BCSO:0727 Developmental process (RC-3.0 draft addition, Tier 2).
Definition: "A process by which a generic unit acquires a specialized, typically stable function through selective expression."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process at unit (cell) scale. Parent Developmental process BCSO:0727 fits in development, and covers adult haematopoiesis only if that is read as development continuing (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: haematopoietic stem cell to erythrocyte, myeloblast to neutrophil, embryonic cell to cardiomyocyte, T-cell lineage commitment.
- Developmental process BCSO:0727 (parent): the whole construction; differentiation is the specialization of units.
- Growth BCSO:0732: more or bigger units, not different ones.
- Adaptation BCSO:0064: reversible functional change of an already specialized unit.
- Heritable expression state BCSO:0733: the memory that keeps the differentiated identity; differentiation is the process that sets it.
- Reprogramming (induced pluripotency): reversal of differentiation by imposed expression, which shows "typically stable" is not "irreversible" [S2, high].

## 4. Necessary conditions
- A less specialized starting unit.
- Selective expression of a specialized program.
- Persistence of the specialized function. Remove persistence and the change is a transient activation state.

## 5. Required attributes
- `unit_ref`, `start_state`, `end_state` (lineage), `driving_signals`, `expression_markers`.
- `commitment_point`, `stability`, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0727 Developmental process.
- mediated by (BCSOR:026) BCSO:0731 Expression regulation: lineage transcription factors select the program.
- has state (BCSOR:006) BCSO:0733 Heritable expression state: chromatin state stabilizes identity across divisions.
- contributes to (BCSOR:025) BCSO:0505 Functional unit: specialized units compose tissues and organs.
- inhibited by (BCSOR:111) BCSO:0739 Specification variant: PML-RARA blocks promyelocyte maturation.
- modulated by (BCSOR:121) BCSO:0643 Hormone: erythropoietin acts on erythroid progenitors.

## 7. Domain profile bindings
Gene Ontology "cell differentiation" (GO:0030154, to confirm against the current release) and the Cell Ontology for lineage end states bind the molecular profile [S5, moderate].

## 8. Physiological exemplar
After haemorrhage, falling renal oxygen delivery raises erythropoietin, which acts on erythroid progenitors in the marrow to increase red cell production; reticulocytes appear in blood in about 2 to 3 days and red cell mass recovers over weeks [S1, high]. Differentiation here is the limiting step of red cell repair, and it needs iron.

## 9. Failure and pathophysiology
Blocked differentiation (acute leukaemias, myelodysplasia), wrong lineage (metaplasia), or insufficient drive (anaemia of chronic kidney disease from low erythropoietin) [S1, high] [S3, high]. The reasoning error is treating a cell count as a function count: immature cells in blood (blasts) raise counts without adding function [authoring judgment].

## 10. Observables and measurement
Reticulocyte count (percent or 10^9/L), blood film morphology, flow-cytometric lineage markers, marrow biopsy [S1, high].

## 11. Temporal behaviour
Erythroid differentiation from progenitor to reticulocyte takes about one week in marrow; reticulocyte response to erythropoietin is seen in 2 to 3 days; differentiated states persist for the life of the cell [S1, high].

## 12. Clinical reasoning use
Question: is a deficit of a specialized cell type due to failed drive, failed differentiation or loss? The answer selects therapy: erythropoietin for failed drive, differentiation therapy for blocked differentiation, transfusion for loss [S3, high] [S4, high].

## 13. Intervention and pharmacological evidence
All-trans retinoic acid plus arsenic trioxide, which release the differentiation block in acute promyelocytic leukaemia, was non-inferior to ATRA plus chemotherapy in low-to-intermediate-risk disease, with higher event-free survival at two years [Evidence: RCT] [S3, high]. Erythropoiesis-stimulating agents increase haemoglobin in anaemia of chronic kidney disease, with label limits on haemoglobin targets because of cardiovascular risk [Evidence: guideline] [S4, high].

## 14. Non-biological realization
Fine-tuning a specialist from a base model, or role specialization in a multi-agent system: a generic unit acquires a specialized, stable function [authoring judgment]. Mapping kind: heuristic; TM0. Selective expression maps to routing or adapters better than to fine-tuning, which changes the weights (the analogue of changing the specification, not the expression). The analogy also breaks on stability: a specialized model can be reverted at zero cost, while biological differentiation is stable and its reversal is rare and laborious.

## 15. Mathematical representation
A bistable or multistable expression system: dx/dt = f(x, s) with attractors x_A (progenitor) and x_B (differentiated); a signal s above threshold moves the system across the separatrix, and hysteresis keeps it in x_B after s falls (Waddington landscape as a potential V(x)).

## 16. Parameters and ranges
- reticulocyte response onset after erythropoietin rise | t_retic | 2 to 3 | days | [S1, high]
- erythroid maturation time in marrow | t_ery_mat | about 7 | days | [S1, moderate]

## 17. Computational realization
A `DifferentiationProcess` `{unit, start_state, end_state, signals, markers, commitment, stability}`. RT05 (semantic validator) refuses counting immature cells as specialized function, and refuses a reversible activation recorded as differentiation; RT08 (planner) maps the failure locus (drive, block, loss) to therapy classes. [authoring judgment]

## 18. Predicate roles
No predicate names Differentiation in its source basis. Restored counts without restored differentiated function fit the case P010 ApparentRecovery separates from recovery [S6, high]. [authoring judgment]

## 19. Executable check
`validate_differentiation(d)` refuses an instance with no declared start and end state, refuses one with no persistence evidence, and refuses scoring a blast count as functional cells.

## 20. Falsifier
If cells reached the specialized function without any change in expression of the lineage program, the "through selective expression" condition would be wrong for that lineage.

## 21. Competency questions
- Is this deficit due to failed drive, blocked differentiation or loss?
- Is the specialized state stable, and what holds it?
- Does the count reflect functional differentiated units?

## 22. Axiom bindings
- A02 State-time binding: commitment and maturation are time indexed.
- A53 Scale binding: differentiation is a unit-scale claim, separate from tissue function.
- A56 Regime awareness: differentiation crosses a bistable boundary and is not reversed by removing the signal.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; red blood cells and erythropoiesis chapter; edition and page to confirm.
- S2: Takahashi K and Yamanaka S, 2006, Induction of pluripotent stem cells from mouse embryonic and adult fibroblast cultures by defined factors, Cell 126(4):663 to 676.
- S3: Lo-Coco F et al., 2013, Retinoic acid and arsenic trioxide for acute promyelocytic leukemia, New England Journal of Medicine 369(2):111 to 121.
- S4: US prescribing information for epoetin alfa, DailyMed, https://dailymed.nlm.nih.gov; boxed warning and dosing sections; section text to confirm.
- S5: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.
- S6: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P010.

## 24. Known gaps and limitations
Parent Developmental process BCSO:0727 is defined from "a compact specification" to maturity, but most clinically relevant differentiation (haematopoiesis, epithelial renewal) happens in adults; the parent should be Process or the developmental definition widened. Later follow-up of the APL trial (not in the register) is reported to strengthen the result; field 13 states only what the 2013 paper reports.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
