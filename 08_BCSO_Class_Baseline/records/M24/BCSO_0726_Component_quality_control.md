---
id: BCSO:0726
label: Component quality control
module: M24
parent: BCSO:0039
constraints: A02, A04, A08
predicates: none
links:
  - BCSOR:111 BCSO:0342 | inhibits: detection and repair or removal of defective components limits accumulation of damage
  - BCSOR:001 BCSO:0747 | has part: repair of defective components (DNA repair, refolding) is one arm of quality control
  - BCSOR:105 BCSO:0735 | triggers: when repair fails, quality control triggers regulated elimination of the component
  - BCSOR:015 BCSO:0324 | quality control consumes energy currency (ATP for chaperones, proteasome and autophagy)
  - BCSOR:010 BCSO:0029 | sensed by: misfolding and damage sensors (chaperones, unfolded-protein response sensors, DNA damage sensors)
  - BCSOR:008 BCSO:0019 | the fraction of defective components is held within a tolerable target range
---
# BCSO:0726 Component quality control

## 1. Identity
ID BCSO:0726, label Component quality control, module M24 Biological Organization & Function, parent BCSO:0039 Homeostatic regulation (RC-3.0 draft addition, Tier 2).
Definition: "Ongoing detection and repair, refolding or removal of defective components during normal operation."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A regulatory process whose regulated quantity is the defective fraction of a component population. Parent Homeostatic regulation BCSO:0039 fits. [authoring judgment]

## 3. Scope and distinctions
Instances: chaperone-assisted refolding, ubiquitin-proteasome degradation of misfolded proteins, the unfolded protein response, autophagy and mitophagy, DNA mismatch and base-excision repair, mRNA surveillance.
- Repair BCSO:0747: restores structure after damage, typically episodic; quality control is continuous during normal operation and includes removal as well as repair.
- Turnover BCSO:0742: renews components regardless of defect; quality control selects defective ones.
- Checkpoint BCSO:0725: halts a process until integrity is verified; quality control does not halt operation.
- Error correction BCSO:0864: the information-theoretic process (redundancy-based correction of symbols); quality control covers physical components and removal.

## 4. Necessary conditions
- A component population in which defects arise during operation.
- Detection selective for defective components.
- A repair, refolding or removal response. Remove selectivity and it is turnover; remove the response and it is surveillance.

## 5. Required attributes
- `component_population`, `defect_kind`, `detector_refs`, `response_modes` (repair, refold, remove).
- `defective_fraction` and its tolerable range, `capacity`, `energy_cost`, `time` (A02).

## 6. Connections
- is_a BCSO:0039 Homeostatic regulation.
- inhibits (BCSOR:111) BCSO:0342 Damage: by removing defects early, quality control keeps damage from accumulating.
- has part (BCSOR:001) BCSO:0747 Repair: the repair arm.
- triggers (BCSOR:105) BCSO:0735 Regulated component elimination: unrepairable components (or cells) are eliminated.
- consumes (BCSOR:015) BCSO:0324 Energy currency: chaperone cycles, proteasomal degradation and autophagy are ATP-dependent.
- sensed by (BCSOR:010) BCSO:0029 Sensor: misfolding and DNA damage sensors.
- has target (BCSOR:008) BCSO:0019 Target range: the tolerated defective fraction (A04).

## 7. Domain profile bindings
Gene Ontology carries process terms for protein folding, proteasome-mediated protein catabolism, autophagy and DNA repair, identifiers to confirm against the current release [S5, moderate]. No clinical code exists for the process; clinical profiles code its defects (mismatch-repair deficiency, BRCA variants).

## 8. Physiological exemplar
In the endoplasmic reticulum, misfolded proteins are retained by chaperones, refolded or sent for ER-associated degradation; when the load exceeds capacity, the unfolded protein response reduces translation and increases chaperone synthesis, and sustained failure triggers apoptosis [S1, high] [S2, high]. In ischaemia-reperfusion after haemorrhagic shock, oxidative damage raises the misfolded-protein load, and heat shock protein induction is part of the cellular stress response [S2, moderate].

## 9. Failure and pathophysiology
Capacity overwhelmed (protein aggregation diseases), capacity declining with age (loss of proteostasis is a hallmark of ageing), or a repair pathway lost (mismatch-repair deficiency producing hypermutated tumours) [S3, high] [S2, high]. The reasoning error is reading a normal current output as proof of component quality: defects accumulate silently until a threshold is crossed (A08).

## 10. Observables and measurement
No routine clinical observable. Research measures: aggregate burden, proteasome activity, autophagic flux markers, DNA damage foci; clinical proxies are tumour mismatch-repair immunohistochemistry and microsatellite instability testing [S1, high] [S4, moderate].

## 11. Temporal behaviour
Chaperone refolding acts in seconds to minutes; the unfolded protein response adjusts capacity over hours; age-related decline of capacity develops over decades [S1, high] [S3, high].

## 12. Clinical reasoning use
Question: is the defect load in this component population within what the system can clear, and which arm (repair, refold, remove) is failing? In oncology, a quality-control defect is also a target: PARP inhibition exploits homologous-recombination deficiency [S4, high].

## 13. Intervention and pharmacological evidence
PARP inhibitors exploit a repair defect and improved progression-free survival in BRCA-mutated metastatic breast cancer [Evidence: RCT] [S4, high]. Proteasome inhibitors (bortezomib) overload protein quality control in myeloma cells, which produce large amounts of immunoglobulin [Evidence: mechanistic] [S1, moderate]. No drug has been shown to restore declining quality control in human ageing [Evidence: expert consensus] [S3, moderate].

## 14. Non-biological realization
Garbage collection, memory scrubbing with error-correcting codes, database consistency checks and self-audit jobs that run during normal operation and repair or evict defective objects [authoring judgment]. Mapping kind: functional; TM0. The analogy is close for "continuous, selective, costs capacity, failure is silent until a threshold". It breaks because a garbage collector removes unreachable objects by a precise rule, while biological detection of misfolding is probabilistic and saturable, and its decline with age has no clean software counterpart.

## 15. Mathematical representation
Defective fraction f obeys df/dt = k_damage·(1 − f) − k_qc(f)·f, where k_qc saturates: k_qc = V_max/(K + f·N). A steady state exists while V_max exceeds the damage flux; when damage flux exceeds V_max, f rises without bound (aggregation).

## 16. Parameters and ranges
- defective fraction dynamics form | f | df/dt = k_damage·(1 − f) − k_qc·f | fraction | [authoring judgment]
- clearance capacity of quality control | V_max_qc | agent-specific | components per time | [authoring judgment]

## 17. Computational realization
A `QualityControl` loop `{population, defect_kind, detectors, responses, defective_fraction, target_range, capacity}`. RT11 (monitor) tracks the defective fraction and the capacity margin rather than output alone; RT05 (semantic validator) refuses a health claim from output when the defect load is unknown or rising (A08); RT08 (planner) chooses between restoring capacity and reducing damage flux. [authoring judgment]

## 18. Predicate roles
No predicate names Component quality control in its source basis. Rising defect load with preserved output is a case of P010 ApparentRecovery when a recovery claim is made on output alone [S6, high]. [authoring judgment]

## 19. Executable check
`validate_qc(q)` refuses an instance with no declared detector or response, refuses a defective fraction outside [0, 1], and refuses to report quality controlled when the damage flux exceeds declared capacity.

## 20. Falsifier
If inhibiting a declared quality-control pathway left the defective fraction of its components unchanged over a period long enough for damage to accumulate, that pathway was not acting as quality control for them.

## 21. Competency questions
- Is the defect load within clearing capacity?
- Which arm is failing: repair, refolding or removal?
- Can this defect be exploited therapeutically?

## 22. Axiom bindings
- A02 State-time binding: defective fraction and capacity are time indexed.
- A04 Targeted regulation: the defective fraction references a tolerated range.
- A08 Health beyond output: preserved output does not establish component quality.

## 23. Source register
- S1: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; protein folding and degradation, DNA repair chapters; edition and page to confirm.
- S2: Hipp MS, Kasturi P and Hartl FU, 2019, The proteostasis network and its decline in ageing, Nature Reviews Molecular Cell Biology 20(7):421 to 435.
- S3: López-Otín C et al., 2013, The hallmarks of aging, Cell 153(6):1194 to 1217.
- S4: Robson M et al., 2017, Olaparib for metastatic breast cancer in patients with a germline BRCA mutation, New England Journal of Medicine 377(6):523 to 533.
- S5: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.
- S6: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P010.

## 24. Known gaps and limitations
Overlap with Error correction BCSO:0864 (M28) and Repair BCSO:0747 (M25) is real: the record separates them by continuity and removal, but a reviewer may prefer to make Repair a part of this class only at molecular scale. The definition does not mention capacity, yet saturation is what makes the class clinically relevant (ageing, aggregation disease).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
