---
id: BCSO:0743
label: Division cycle
module: M24
parent: BCSO:0014
constraints: A02, A17, A19, A53
predicates: none
links:
  - BCSOR:115 BCSO:0725 | gated by: checkpoints at G1/S, G2/M and the spindle assembly halt the cycle until integrity is verified
  - BCSOR:001 BCSO:0732 | part of: proliferative growth is made up of repeated division cycles
  - BCSOR:015 BCSO:0046 | a cycle consumes resources (nucleotides, amino acids, energy) to build two units from one
  - BCSOR:025 BCSO:0739 | replication errors that escape repair contribute to specification variants in descendants
  - BCSOR:111 BCSO:0524 | inhibited by: antiproliferative mechanisms of action (CDK4/6 inhibition, antimetabolites, spindle poisons)
  - BCSOR:025 BCSO:0742 | division of progenitors contributes to turnover of short-lived component populations
---
# BCSO:0743 Division cycle

## 1. Identity
ID BCSO:0743, label Division cycle, module M24 Biological Organization & Function, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 3).
Definition: "An ordered, checkpoint-gated cycle of growth, specification replication and partition by which a unit produces descendant units."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A cyclic process with ordered phases. Parent Process BCSO:0014 fits; Reproduction BCSO:0736 is a candidate parent at cell scale but is defined over systems producing new systems of their kind, and the release keeps them separate (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: the eukaryotic cell cycle (G1, S, G2, M) in a haematopoietic progenitor; bacterial binary fission; a hepatocyte re-entering the cycle after partial hepatectomy.
- Growth BCSO:0732: increase in size or number; division cycles are one route (proliferation), cell enlargement another.
- Reproduction BCSO:0736: production of new systems of the organism's kind; division cycles within an organism produce components, not new organisms (except in unicellular organisms, where the two coincide).
- Recombination BCSO:0745: recombining specifications; occurs in meiosis, a specialized division, but is not required for the mitotic cycle.
- Autonomous proliferation BCSO:0345: division cycles running without system-level restraint; a pathological use of this process.
- Checkpoint BCSO:0725: the gate within the cycle, not the cycle.

## 4. Necessary conditions
- Replication of the encoded specification before partition. Without it, the products are not complete units.
- Partition into descendant units.
- Ordered phases with at least one gate; if order is lost (re-replication, division without replication), the process is failed division, not a cycle.

## 5. Required attributes
- `unit_ref`, `cell_type` and `scale` (A53), `phase` with entry time (A02), `cycle_duration`, `checkpoint_status[]`, `replication_fidelity`, `descendant_refs[]`, `mitogen_context`.

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- gated by (BCSOR:115) BCSO:0725 Checkpoint: each phase transition waits for integrity conditions.
- part of (BCSOR:001) BCSO:0732 Growth: proliferative growth is composed of cycles.
- consumes (BCSOR:015) BCSO:0046 Resource: duplication of mass and genome.
- contributes to (BCSOR:025) BCSO:0739 Specification variant: replication errors.
- inhibited by (BCSOR:111) BCSO:0524 Mechanism of action: antiproliferative agents act on cycle machinery.
- contributes to (BCSOR:025) BCSO:0742 Turnover: renewal of blood, gut epithelium and skin.
- Incoming: Replicative senescence BCSO:0357 inhibits it permanently.

## 7. Domain profile bindings
Not warranted: the division cycle is a cell-biology process without a clinical code; gene ontology terms for cell cycle would belong to a molecular-biology domain profile not yet declared.

## 8. Physiological exemplar
A proliferating human cell in culture completes a cycle in roughly 24 hours, with S phase about 8 hours and mitosis about an hour [S1, high]. After haemorrhage, erythroid progenitors in the marrow accelerate division under erythropoietin; reticulocytes rise within days and red cell mass recovers over weeks, so recovery of oxygen-carrying capacity after blood loss is paced by division cycles [S1, moderate] [authoring judgment].

## 9. Failure and pathophysiology
Unchecked cycling (loss of checkpoint control, e.g. Rb or p53 loss, cyclin D amplification) is a hallmark of cancer [S2, high]. Too little cycling causes marrow failure and mucositis, the dose-limiting toxicities of cytotoxic chemotherapy [S1, high]. Replication errors and mis-segregation produce mutations and aneuploidy [S1, high] [S2, high].

## 10. Observables and measurement
Proliferation markers (Ki-67 index in percent), DNA content by flow cytometry (G1, S, G2/M fractions), mitotic count per high-power field in pathology, and blood counts as an aggregate readout of marrow cycling (reticulocyte count, neutrophil recovery) [S1, high].

## 11. Temporal behaviour
Cycle times range from under an hour in early embryos and bacteria to about a day in proliferating mammalian cells; many adult cells sit out of the cycle (G0) and re-enter under signals [S1, high]. Checkpoints add delay in proportion to damage [S3, high].

## 12. Clinical reasoning use
Question: is a tissue's capacity to renew itself intact, and is a therapy acting on dividing cells? It explains the timing of chemotherapy nadirs (neutrophil nadir about 7 to 14 days after many regimens) and why rapidly renewing tissues bear toxicity [S1, moderate]. Ignoring it misreads a falling blood count after therapy as a new disease.

## 13. Intervention and pharmacological evidence
CDK4/6 inhibition with palbociclib added to letrozole prolonged progression-free survival in advanced hormone-receptor-positive breast cancer [Evidence: RCT] [S4, high]. Antimetabolites (S phase) and spindle poisons (M phase) are cycle-phase-specific cytotoxics, with marrow suppression as the expected adverse effect [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
Fork-and-copy of an agent instance: snapshot state, replicate it, verify the copy (checksum, health probe) and hand traffic to both. The checkpoint maps to verification before the switch. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
A cyclic state machine with phases G1 → S → G2 → M → G1 and gate predicates g_k(x) at each transition. Population growth with cycle time T_c and growth fraction f: N(t) = N_0 · 2^{f·t/T_c} for an asynchronous population, ignoring loss. Fraction in a phase of duration T_i ≈ T_i/T_c under steady-state exponential growth (with a correction for age distribution). [authoring judgment]

## 16. Parameters and ranges
- cycle time of proliferating mammalian cells in culture | T_c | about 24 | hours | [S1, high]
- S phase duration in proliferating mammalian cells | T_S | about 8 | hours | [S1, moderate]
- neutrophil nadir after common cytotoxic regimens | t_nadir | about 7 to 14 | days | [S1, moderate]

## 17. Computational realization
A `DivisionCycle` process with phase state and gate checks: RT06 (event-sourced state store) records phase transitions; RT05 (semantic validator) refuses a transition whose gate predicate is unmet or out of order (A19); RT11 (monitor) tracks aggregate cycling through blood counts after antiproliferative therapy. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Division cycle; its effects reach P005 ReserveAdequate only through regenerative reserve and blood counts.

## 19. Executable check
`validate_division_cycle(x)` refuses an instance that partitions without completed replication, refuses one that skips a declared gate, and refuses a cycle on a unit recorded as senescent.

## 20. Falsifier
If cells routinely produced viable descendant units with complete specifications without passing any gate (checkpoint-deficient cells divide but accumulate errors and die or transform), the "checkpoint-gated" clause would be false as a necessary condition.

## 21. Competency questions
- Is this unit cycling, and in which phase?
- Did a checkpoint halt the cycle, and on which condition?
- Which tissues will a cycle-active agent suppress, and when?

## 22. Axiom bindings
- A02 State-time binding: phase entry and cycle time are time indexed.
- A17 Precondition enforcement: replication must complete before partition.
- A19 Sequence semantics: the phase order is part of the class.
- A53 Scale binding: the cycle is at cell or unit scale; growth and turnover are aggregates.

## 23. Source register
- S1: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; cell cycle chapter; edition and page to confirm.
- S2: Hanahan D and Weinberg RA, 2011, Hallmarks of cancer: the next generation, Cell 144(5):646 to 674.
- S3: Hartwell LH and Weinert TA, 1989, Checkpoints: controls that ensure the order of cell cycle events, Science 246(4930):629 to 634.
- S4: Finn RS et al., 2016, Palbociclib and letrozole in advanced breast cancer (PALOMA-2), New England Journal of Medicine 375(20):1925 to 1936.
- S5: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; cytotoxic agents chapter; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the class and Reproduction BCSO:0736 overlap in unicellular organisms, and the release gives no rule for when a division cycle is reproduction. The definition requires growth as a phase, but early embryonic cleavage divisions do not grow; "growth" should be optional. Part of BCSO:0732 is used for process-in-process parthood, a stretch of BCSOR:001 (Entity to Entity). Inhibited by BCSO:0524 links to the generic mechanism class; an "antiproliferative agent" class would be the honest target, and BCSOR:126 counteracts would fit only where cycling is pathological. Wished relation: "produces descendant" for lineage.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0: coherent specification only.
