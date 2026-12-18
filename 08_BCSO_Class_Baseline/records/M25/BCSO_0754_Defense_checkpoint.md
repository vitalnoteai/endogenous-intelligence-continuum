---
id: BCSO:0754
label: Defense checkpoint
module: M25
parent: BCSO:0183
constraints: A21, A32, A36, A38
predicates: none
links:
  - BCSOR:115 BCSO:0750 | gates: the checkpoint gates the magnitude and duration of adaptive effector action
  - BCSOR:111 BCSO:0746 | inhibits: checkpoint signalling limits damage to the system's own components
  - BCSOR:025 BCSO:0766 | contributes to: peripheral checkpoints help maintain self-tolerance
  - BCSOR:120 BCSO:0635 | bound by: checkpoint receptors are bound by their ligands to deliver the inhibitory signal
  - BCSOR:019 BCSO:0756 | perturbed by: tumours and chronic infections exploit the checkpoint to evade defense
  - BCSOR:048 BCSO:0765 | has adverse effect: releasing the checkpoint produces self-directed defense (immune-related adverse events)
---
# BCSO:0754 Defense checkpoint

## 1. Identity
ID BCSO:0754, label Defense checkpoint, module M25 Defense, Immunity & Repair, parent BCSO:0183 Permission gate (RC-3.0 draft addition, Tier 2).
Definition: "Inhibitory control that limits the magnitude or duration of defense activation to prevent self-damage."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A control structure, realized by receptor-ligand pairs and by regulatory cell populations. Parent Permission gate BCSO:0183 fits functionally, though BCSO:0183 is written for governed state mutation by an authority, and a molecular checkpoint has no authority or policy in that sense (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances are the inhibitory controls on defense activation: CTLA-4 competing with CD28 for B7 ligands at priming, PD-1 engaged by PD-L1 in tissue, regulatory T cells suppressing effector cells, and complement regulatory proteins such as CD55 and CD59 limiting complement on host cells [S1, high] [S2, high].
- Checkpoint BCSO:0725: a control point that halts a process until integrity conditions are verified (cell-cycle sense). A defense checkpoint does not verify and release; it continuously restrains. The two share a label stem and are easily confused in a graph.
- Self-tolerance BCSO:0766: the acquired state of non-responsiveness; checkpoints are among the mechanisms maintaining it.
- Resolution BCSO:0748: terminates a response after containment. Checkpoints cap it while it runs.
- Self-nonself discrimination BCSO:0749: decides whether to act; the checkpoint decides how much and how long.
- Signal termination BCSO:0654: the general off-switch of a signalling process, without the self-protection purpose.

## 4. Necessary conditions
- An inhibitory control acting on an active or activatable defense mechanism.
- Its effect is on magnitude or duration, not on target selection.
- Its function is preventing self-damage; remove that and the control is ordinary negative feedback.

## 5. Required attributes
- `checkpoint_identity` (receptor-ligand pair or cell population), `defense_ref` gated, `axis` (priming, effector, complement), `set_point` or strength, `time` (A02).

## 6. Connections
- is_a BCSO:0183 Permission gate (parent).
- gates (BCSOR:115) BCSO:0750 Adaptive defense: effector action proceeds only to the extent the checkpoint permits.
- inhibits (BCSOR:111) BCSO:0746 Defense-induced damage: the checkpoint's purpose is limiting self-damage.
- contributes to (BCSOR:025) BCSO:0766 Self-tolerance: peripheral tolerance depends on PD-1 and CTLA-4 signalling and on regulatory T cells [S1, high].
- bound by (BCSOR:120) BCSO:0635 Receptor: PD-1 bound by PD-L1, CTLA-4 by CD80 and CD86; binding delivers the inhibitory signal.
- perturbed by (BCSOR:019) BCSO:0756 Defense evasion: tumours upregulate PD-L1 and chronic infections drive checkpoint expression, turning a protective control into an escape route [S2, high].
- has adverse effect (BCSOR:048) BCSO:0765 Self-directed defense: checkpoint blockade produces immune-related adverse events, the predictable cost of lifting the gate [S3, high].

## 7. Domain profile bindings
Clinical profiles bind the pharmacology and the toxicity rather than the control: immune checkpoint inhibitors are a recognized drug class with FDA labels, and immune-related adverse events have graded toxicity criteria (CTCAE) and SNOMED CT findings for the individual organ toxicities [S3, high] [S4, moderate].

## 8. Physiological exemplar
A T cell recognizing antigen in peripheral tissue meets PD-L1 on that tissue; PD-1 engagement recruits SHP-2, dephosphorylates proximal T-cell receptor signalling, and the cell's cytotoxic output falls [S1, high]. CTLA-4, induced after activation, outcompetes CD28 for B7 ligands and caps clonal expansion at priming. Mice lacking CTLA-4 die of lymphoproliferative disease within weeks, which is the clearest demonstration that the control prevents self-damage [S5, high].

## 9. Failure and pathophysiology
Too much checkpoint signalling leaves threats uncontrolled: T-cell exhaustion in chronic viral infection and in tumours is checkpoint-dominated [S2, high]. Too little produces autoimmunity: CTLA-4 haploinsufficiency in humans causes immune dysregulation with lymphocytic infiltration and autoimmunity [S5, moderate]. The reasoning error is treating the checkpoint as a defect to remove; it is a safety invariant whose removal has to be paid for (A32, A38) [authoring judgment].

## 10. Observables and measurement
PD-L1 expression by immunohistochemistry (tumour proportion score or combined positive score, percent), PD-1 and CTLA-4 expression by flow cytometry, regulatory T-cell fraction (percent of CD4 cells) [S3, high] [S4, moderate]. PD-L1 scoring is assay- and antibody-dependent and predicts response only imperfectly, so it is a moderate-grade biomarker, not a gate on treatment in every indication (A44) [S4, moderate].

## 11. Temporal behaviour
Checkpoint expression is induced within hours to days of activation and persists while antigen persists [S1, high]. Pharmacological blockade acts over weeks: responses to checkpoint inhibitors typically appear over 2 to 3 months and can be durable for years, while immune-related adverse events cluster in the first weeks to months but can occur at any time, including after stopping [S3, high].

## 12. Clinical reasoning use
Question: is the defense being held back, and should it be? It separates "the response is absent" from "the response is present but restrained", which have opposite treatments, and it explains why one drug class produces both tumour regression and autoimmune colitis, hypophysitis or hepatitis from the same mechanism [S3, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Ipilimumab, an anti-CTLA-4 antibody, improved overall survival in metastatic melanoma, the first agent to do so, with grade 3 to 4 immune-related adverse events in about 10 to 15 percent of patients [Evidence: RCT] [S6, high]. Anti-PD-1 and anti-PD-L1 antibodies are approved across many tumour types and are generally better tolerated than anti-CTLA-4 [Evidence: guideline] [S3, high]. Management of immune-related adverse events is corticosteroids, escalating to other immunosuppressants, which re-imposes a checkpoint pharmacologically [Evidence: guideline] [S3, high]. Checkpoint inhibitors do not fit the shock exemplar, and are not used for infection.

## 14. Non-biological realization
Rate limits and approval gates on automated remediation: a cap on how many hosts an auto-remediation system may quarantine per hour, or a human-approval gate before a blocking rule goes live [authoring judgment]. Mapping kind: control; TM0. The counterpart is unusually close: the gate limits magnitude and duration rather than target selection, removing it raises both true and false positives, and an adversary who learns the limit can hide beneath it, which is the engineering form of checkpoint-mediated evasion.

## 15. Mathematical representation
Effector output E with activation drive A and checkpoint occupancy theta: E = A/(1 + beta·theta), so the checkpoint divides gain rather than subtracting from it. With blockade fraction b, theta becomes theta·(1 − b) and E rises nonlinearly; self-damage S = s(E) is convex in E, so a small increase in E near saturation buys little threat control and much self-damage. The therapeutic question is the ratio dE_threat/dE_self, not E itself.

## 16. Parameters and ranges
- grade 3 to 4 immune-related adverse events with ipilimumab monotherapy | f_irAE34_ipi | about 0.10 to 0.15 | fraction of patients | [S6, high]
- time to first response on checkpoint blockade | t_response | about 2 to 3 | months | [S3, moderate]
- checkpoint gain divisor relating occupancy to effector output | beta | agent-specific | dimensionless | [authoring judgment]

## 17. Computational realization
A `DefenseCheckpoint` control record `{identity, axis, gated_defense_ref, strength, blockade_state}`. RT09 treats the checkpoint as a safety invariant: an action that lifts it requires explicit authorization and a declared monitoring plan (A32, A21); RT11 runs benefit and harm monitoring concurrently once blockade is active; RT05 refuses an "immune deficiency" assertion where the evidence shows restraint rather than absence. [authoring judgment]

## 18. Predicate roles
No predicate names Defense checkpoint in its source basis. Lifting a checkpoint is the kind of action P007 ActionAdmissible must gate, and the immune-related adverse event it permits is monitored under A21 alongside benefit [authoring judgment].

## 19. Executable check
`validate_defense_checkpoint(c)` refuses an instance that selects targets rather than limiting magnitude or duration, refuses a blockade action with no adverse-event monitoring plan, refuses a blockade recorded without authorization, and refuses to classify restrained defense as absent defense.

## 20. Falsifier
If blocking the named checkpoint increased threat clearance with no measurable rise in self-directed damage across a population, the claim that the control exists to prevent self-damage would be wrong for that checkpoint; the consistent appearance of immune-related adverse events with every approved agent of the class is the standing evidence against that outcome [S3, high].

## 21. Competency questions
- Is this defense absent, or present and restrained?
- What does lifting the restraint cost, and is that cost monitored?
- Is the threat exploiting the checkpoint to persist?

## 22. Axiom bindings
- A21 Adverse response monitoring: benefit and immune-related harm are monitored together.
- A32 Safety priority: the checkpoint is a safety invariant, so removing it is governed rather than optimized away.
- A36 Reversibility awareness: some immune-related adverse events (hypophysitis, type 1 diabetes) are permanent, raising the evidence threshold.
- A38 Goal plurality: threat clearance and self-protection conflict, and the profile must declare the priority.

## 23. Source register
- S1: Sharpe AH and Pauken KE, 2018, The diverse functions of the PD1 inhibitory pathway, Nature Reviews Immunology 18(3):153 to 167.
- S2: Wherry EJ, 2011, T cell exhaustion, Nature Immunology 12(6):492 to 499.
- S3: Brahmer JR et al., 2021, Society for Immunotherapy of Cancer clinical practice guideline on immune checkpoint inhibitor-related adverse events, Journal for ImmunoTherapy of Cancer 9(6):e002435.
- S4: Doroshow DB et al., 2021, PD-L1 as a biomarker of response to immune-checkpoint inhibitors, Nature Reviews Clinical Oncology 18(6):345 to 362.
- S5: Tivol EA et al., 1995, Loss of CTLA-4 leads to massive lymphoproliferation and fatal multiorgan tissue destruction, Immunity 3(5):541 to 547.
- S6: Hodi FS et al., 2010, Improved survival with ipilimumab in patients with metastatic melanoma, New England Journal of Medicine 363(8):711 to 723.

## 24. Known gaps and limitations
Parent Permission gate BCSO:0183 is defined around required authority and policy conditions for state mutation; a molecular checkpoint gates magnitude continuously and has no authority, so the fit is functional rather than literal, and a reader may expect an authorizing role that does not exist. The label collides with Checkpoint BCSO:0725 (M24), which is a verify-and-release control; the release does not disambiguate them. Release finding: BCSOR:048 has adverse effect is written for interventions, so using it from the checkpoint to self-directed defense states the consequence of lifting the gate rather than of the gate itself, which field 6 has to say in prose. Wanted relation: a "released by" or "lifted by" relation joining a control to the action that removes it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
