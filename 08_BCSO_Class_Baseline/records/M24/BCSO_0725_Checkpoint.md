---
id: BCSO:0725
label: Checkpoint
module: M24
parent: BCSO:0183
constraints: A12, A17, A19
predicates: none
links:
  - BCSOR:115 BCSO:0023 | gates: a checkpoint gates the transition to the next phase of a process
  - BCSOR:001 BCSO:0029 | has part: damage, replication and spindle-attachment sensors report the integrity condition
  - BCSOR:111 BCSO:0345 | inhibits: intact checkpoints restrain autonomous proliferation of damaged cells
  - BCSOR:105 BCSO:0735 | triggers: unrepairable damage detected at a checkpoint triggers regulated elimination
  - BCSOR:115 BCSO:0732 | gates: proliferative growth proceeds only through checkpoint-gated division
---
# BCSO:0725 Checkpoint

## 1. Identity
ID BCSO:0725, label Checkpoint, module M24 Biological Organization & Function, parent BCSO:0183 Permission gate (RC-3.0 draft addition, Tier 2).
Definition: "A control point within a process that halts progression until declared integrity or completion conditions are verified."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A control relation inside a process: a gate whose open condition is integrity or completion. Parent Permission gate BCSO:0183 fits the gating logic; the biological instance has no authority or role behind it, which the parent's governance reading assumes (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: the G1/S DNA-damage checkpoint (p53-p21), the G2/M checkpoint (ATM/ATR-CHK1/CHK2), the spindle assembly checkpoint at metaphase-anaphase, and developmental quality checkpoints such as thymic selection when read as a completion gate.
- Permission gate BCSO:0183 (parent): any gate on an action; a checkpoint is the intrinsic, condition-verified kind, with no external authority.
- Defense checkpoint BCSO:0754: an inhibitory immune control limiting defense activity (PD-1, CTLA-4); same word, different function. Test: does the gate verify integrity before progression (this class) or limit an immune response (BCSO:0754)?
- Component quality control BCSO:0726: detects and fixes defects continuously; a checkpoint halts a process until the fixing is done.
- Precondition BCSO:0144: the condition itself; the checkpoint is the point that enforces it.

## 4. Necessary conditions
- A process with ordered phases.
- A declared integrity or completion condition sensed at the gate.
- Halting of progression while the condition is unmet. Remove the halt and it is a monitor, not a checkpoint.

## 5. Required attributes
- `process_ref`, `gate_position` (between which phases), `condition` (declared), `sensor_refs`.
- `outcome_on_fail` (arrest, repair then release, elimination), `max_hold` before an alternative outcome, `time` (A02).

## 6. Connections
- is_a BCSO:0183 Permission gate.
- gates (BCSOR:115) BCSO:0023 Transition: the phase transition is permitted only when the condition is verified.
- has part (BCSOR:001) BCSO:0029 Sensor: checkpoint signalling begins with sensors of damage, stalled replication or unattached kinetochores.
- inhibits (BCSOR:111) BCSO:0345 Autonomous proliferation: checkpoint loss is a recurring step toward cancer.
- triggers (BCSOR:105) BCSO:0735 Regulated component elimination: persistent unrepaired damage leads to apoptosis or senescence.
- gates (BCSOR:115) BCSO:0732 Growth: proliferation, as a form of growth, passes through the gates.

## 7. Domain profile bindings
Gene Ontology has cell cycle checkpoint signalling process terms, identifiers to confirm against the current release [S4, moderate]; clinical profiles do not code checkpoints directly, they code the genes (TP53 variants) whose loss disables them.

## 8. Physiological exemplar
DNA damage activates ATM/ATR, which stabilize p53; p53 induces p21, which inhibits cyclin-dependent kinases and holds the cell at G1/S until repair, or drives apoptosis if damage persists [S1, high] [S2, high]. The spindle assembly checkpoint holds anaphase until every kinetochore is attached, preventing chromosome missegregation [S1, high]. The haemorrhage exemplar does not fit this class directly; the nearest tie is that the proliferative bone-marrow response that restores red cells after blood loss runs through these gates.

## 9. Failure and pathophysiology
Loss of checkpoint function (TP53 mutation in about half of human cancers) lets damaged cells divide, accumulating genomic instability [S3, high]. Excess checkpoint activity produces arrest or senescence, contributing to tissue ageing [S5, moderate]. The reasoning error is reading progression as proof that conditions were verified: when the gate itself is broken, progress is evidence of nothing.

## 10. Observables and measurement
Cell-cycle phase distribution by flow cytometry, phosphorylation markers of checkpoint kinases, p53 and p21 levels in research settings; in clinical oncology, TP53 sequencing and mismatch-repair or homologous-recombination status as indirect evidence of checkpoint and repair competence [S1, high] [S3, moderate].

## 11. Temporal behaviour
Arrest is established within minutes to hours of damage; holds last hours for repair, or become permanent (senescence); the spindle checkpoint delays anaphase for minutes to hours [S1, high].

## 12. Clinical reasoning use
Question: is progression in this process gated by verification, and is the gate intact? In oncology, checkpoint status predicts sensitivity to DNA-damaging therapy; ignoring it misreads why some tumours progress through damage that would arrest normal cells [S3, moderate].

## 13. Intervention and pharmacological evidence
Many cytotoxic and targeted therapies exploit checkpoint and repair defects: PARP inhibitors are selectively lethal to homologous-recombination-deficient (BRCA-mutated) cancers and improved progression-free survival in a phase 3 trial in metastatic breast cancer [Evidence: RCT] [S6, high]. Antimitotic drugs (taxanes, vinca alkaloids) act by triggering prolonged spindle checkpoint arrest [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
Assertions, CI gates and integrity checks between pipeline stages: a build does not deploy until tests pass; a transaction does not commit until constraints hold [authoring judgment]. Mapping kind: control; TM0. The mapping is close for the halt-until-verified logic and for the failure mode (a disabled check lets corrupted state propagate). It breaks in two places: biological checkpoints are probabilistic and can adapt (checkpoint slippage after prolonged arrest), whereas a software assertion is deterministic; and a cell has a third outcome, self-elimination, that a pipeline rarely implements.

## 15. Mathematical representation
A guard on a phase transition: progress(t) = 1 iff C(x_t) = true, where C is the declared condition over state x; with a hold timer τ_max, outcome ∈ {release, arrest, eliminate} = f(C, t_hold). In stochastic form, the release probability per unit time depends on residual damage d: k_release = k0·exp(−β·d).

## 16. Parameters and ranges
- proportion of human cancers with TP53 mutation | p_TP53 | about 0.5 | fraction of cancers | [S3, moderate]
- release form under residual damage | k_release | k0·exp(−β·d) | per hour | [authoring judgment]

## 17. Computational realization
A `Checkpoint` guard `{process, position, condition, sensors, on_fail, max_hold}`. RT09 (assurance kernel) enforces it as a hard gate on state transitions; RT05 (semantic validator) refuses a transition record that skipped a declared checkpoint and refuses treating progression as evidence that the condition held when the gate's own status is unknown (A12); RT11 (monitor) raises an event when a hold exceeds max_hold. [authoring judgment]

## 18. Predicate roles
No predicate names Checkpoint in its source basis. In the runtime, a checkpoint has the shape of P007 ActionAdmissible applied inside a process: the transition is admissible only if its preconditions are verified [S7, high]. [authoring judgment]

## 19. Executable check
`validate_checkpoint(c)` refuses a checkpoint with no declared condition or sensor, refuses a transition past it while the condition is false or unknown, and refuses an instance with no outcome for a condition that is never met.

## 20. Falsifier
If cells with a fully disabled checkpoint for a given condition (e.g., p53-null, spindle checkpoint knock-out) showed no increase in progression under that condition, the gate would not be acting as a checkpoint for it.

## 21. Competency questions
- Which condition does this gate verify, and is the gate intact?
- What happens when the condition is never met: arrest, elimination or slippage?
- Does progression here count as evidence that the condition held?

## 22. Axiom bindings
- A12 Uncertainty explicitness: an unknown gate status is not read as "condition verified".
- A17 Precondition enforcement: a transition is not executable while its checkpoint condition is unsatisfied.
- A19 Sequence semantics: checkpoint order is a dependency between phases, not narrative order.

## 23. Source register
- S1: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; cell cycle chapter; edition and page to confirm.
- S2: Hartwell LH and Weinert TA, 1989, Checkpoints: controls that ensure the order of cell cycle events, Science 246(4930):629 to 634.
- S3: Hanahan D and Weinberg RA, 2011, Hallmarks of cancer: the next generation, Cell 144(5):646 to 674.
- S4: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.
- S5: López-Otín C et al., 2023, Hallmarks of aging: an expanding universe, Cell 186(2):243 to 278.
- S6: Robson M et al., 2017, Olaparib for metastatic breast cancer in patients with a germline BRCA mutation, New England Journal of Medicine 377(6):523 to 533.
- S7: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P007.

## 24. Known gaps and limitations
Parent Permission gate BCSO:0183 is a governance class in RC-2.2 whose reading involves authority and policy; a cell-cycle checkpoint has neither, so inheriting the parent's governance semantics (authorized by, overridden by) would be wrong. A neutral "control gate" parent would fit both. Wanted link: BCSOR:115 gates BCSO:0743 Division cycle (Tier 3), the process checkpoints are best known for; this record uses Transition BCSO:0023 and Growth BCSO:0732 instead. Homonym with Defense checkpoint BCSO:0754 should be flagged in any label-based search.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
