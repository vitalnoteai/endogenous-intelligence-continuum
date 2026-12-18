---
id: BCSO:0345
label: Autonomous proliferation
module: M06
parent: BCSO:0081
constraints: A04, A05, A09, A53
predicates: none
links:
  - BCSOR:002 BCSO:0003 | process of: a component population (a clone of cells) replicates outside system control
  - BCSOR:105 BCSO:0739 | triggered by: a driver variant in the encoded specification, such as JAK2 V617F, starts signal-independent replication
  - BCSOR:111 BCSO:0725 | inhibited by: intact cell-cycle checkpoints restrain replication; their loss is what lets proliferation become autonomous
  - BCSOR:015 BCSO:0046 | consumes resources (nutrients, oxygen, space) that the system allocated to other functions
  - BCSOR:025 BCSO:0080 | contributes to a pathological state such as a neoplasm or myeloproliferative disorder
  - BCSOR:025 BCSO:0351 | contributes to intra-system clonal evolution by supplying the expanding, varying population on which selection acts
  - BCSOR:044 BCSO:0346 | precedes: autonomous proliferation precedes invasion; invasion requires an expanded population that can breach its compartment
  - BCSOR:126 BCSO:0524 | counteracted by: an antiproliferative mechanism of action, such as JAK1/2 inhibition in polycythaemia vera
---
# BCSO:0345 Autonomous proliferation

## 1. Identity
ID BCSO:0345, label Autonomous proliferation, module M06 Dysfunction & Pathology, release parent BCSO:0081 Pathological process, tier 2.
Release definition (RC-3.0 draft): "Pathological process in which a component replicates independent of system-level growth signals and restraints."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process: replication of a component population whose rate no longer depends on the system's growth signals and restraints. Parent Pathological process BCSO:0081 fits: it produces and propagates dysfunction. [authoring judgment]

## 3. Scope and distinctions
An instance names the replicating component, the system signals and restraints that should govern it, and evidence that replication continues when those signals are absent or opposing. Neoplastic growth and erythrocytosis in polycythaemia vera are instances.
- Growth BCSO:0732: signal-dependent increase in size or number. Test: does replication stop when the driving signal is withdrawn or the set point is reached? Post-haemorrhage erythropoiesis falls as erythropoietin falls; polycythaemia vera does not.
- Compartment invasion BCSO:0346: breach of the compartment boundary. Test: autonomous proliferation can stay confined (benign adenoma); invasion is a separate step.
- Intra-system clonal evolution BCSO:0351: variation and selection among descendants. Test: one clone replicating autonomously without diversifying is proliferation without evolution.
- Invasive replicator BCSO:0761: a foreign self-replicating agent. Test: the replicator here is the system's own component.
- Feedback-autonomous signalling BCSO:0349: autonomous emission of a signal, not autonomous replication; the two often co-occur (secreting adenoma).

## 4. Necessary conditions
- A replicating component belonging to the system.
- Declared system-level growth signals and restraints that normally set its replication rate.
- Replication that continues, or exceeds the set point, in the absence of those signals or against those restraints.

## 5. Required attributes
- `component_ref`, `governing_signals[]` and `restraints[]`, `signal_dependence_evidence` (for example growth in absence of ligand), `replication_rate` or doubling time with unit, `driver_ref` if known, `scale` (A53: cellular, tissue, organ), `time` (A02).

## 6. Connections
- is_a BCSO:0081 Pathological process (release parent).
- process of (BCSOR:002) BCSO:0003 Component: the replicating clone.
- triggered by (BCSOR:105) BCSO:0739 Specification variant: a driver mutation such as JAK2 V617F.
- inhibited by (BCSOR:111) BCSO:0725 Checkpoint: intact checkpoints oppose it.
- consumes (BCSOR:015) BCSO:0046 Resource: substrate, oxygen and space.
- contributes to (BCSOR:025) BCSO:0080 Pathological state: neoplasm, myeloproliferative neoplasm.
- contributes to (BCSOR:025) BCSO:0351 Intra-system clonal evolution: the substrate for selection.
- precedes (BCSOR:044) BCSO:0346 Compartment invasion.
- counteracted by (BCSOR:126) BCSO:0524 Mechanism of action: antiproliferative drugs.

## 7. Domain profile bindings
Not warranted: autonomous proliferation is a domain-neutral process; codes exist only for specific neoplasms (ICD-O morphology, SNOMED CT disorders), which belong in an oncology profile.

## 8. Physiological exemplar
After haemorrhage, renal erythropoietin rises and drives erythroid proliferation until red cell mass is restored, then falls: signal-dependent growth [S2, high]. In polycythaemia vera, an acquired JAK2 V617F mutation makes JAK2 signalling constitutive, so erythroid progenitors proliferate without erythropoietin and serum erythropoietin is low while red cell mass rises [S3, high]. Liver regeneration after partial hepatectomy stops when liver mass is restored, the contrasting non-autonomous case [S4, high].

## 9. Failure and pathophysiology
Autonomy arises from gain of growth-signalling function (sustained proliferative signalling) and loss of restraint (evading growth suppressors, resisting cell death), the core hallmarks of cancer [S1, high]. The reasoning failure is to read a raised cell count as a driven response and look for the driver, or to read a driven response as autonomous and treat it: a high haematocrit with high erythropoietin (hypoxia, an EPO-secreting tumour) is secondary erythrocytosis, not polycythaemia vera [S3, high].

## 10. Observables and measurement
Signal dependence is shown by growth when the signal is absent or suppressed: low serum erythropoietin with erythrocytosis, ligand-independent colony growth in vitro [S3, high]. Proliferation fraction (Ki-67 index, percent of nuclei) and doubling time on serial imaging measure rate [S2, high]. Clonality (a single driver variant) supports autonomy but does not prove it [authoring judgment].

## 11. Temporal behaviour
Persistent once established: it does not end when the stimulus that started it ends, unlike growth [S1, high]. Rates span weeks to years; many neoplasms grow slowly for years before detection [S2, moderate].

## 12. Clinical reasoning use
Question: is this expansion driven by a signal the system is sending (treat the cause of the signal) or independent of it (treat the replicating component)? Ignoring the distinction leads to venesecting a hypoxic patient whose erythrocytosis is compensatory, or to searching for a driver of an autonomous clone. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Polycythaemia vera: keeping haematocrit below 45 percent by phlebotomy reduced cardiovascular death and major thrombosis compared with 45 to 50 percent [Evidence: RCT] [S6, high].
- Ruxolitinib (JAK1/2 inhibitor) controlled haematocrit better than standard therapy in hydroxyurea-intolerant or resistant polycythaemia vera [Evidence: RCT] [S5, high].
Both counteract the mechanism (constitutive JAK2 signalling) or its product, not a system signal, which is the treatment consequence of autonomy. [authoring judgment]

## 14. Non-biological realization
A fork bomb or a sub-agent that spawns copies of itself regardless of scheduler quotas and keeps acquiring compute [authoring judgment]. Mapping kind: control (replication decoupled from the governing quota signal); TM0.

## 15. Mathematical representation
Population N(t) with net growth dN/dt = (b(s, c, N) − d) · N, where b is the birth rate as a function of system growth signal s and restraints c. In governed growth, ∂b/∂s > 0, ∂b/∂c < 0 and b − d → 0 at the set point N*. Autonomous proliferation: ∂b/∂s ≈ 0 and ∂b/∂c ≈ 0 over the observed range, and b − d > 0 at N = N*, so N passes the set point and grows until resource limits (Gompertzian or logistic saturation) [S1, moderate] [authoring judgment].

## 16. Parameters and ranges
- haematocrit target in polycythaemia vera | Hct_PV_target | below 45 | percent | [S6, high]
- serum erythropoietin in polycythaemia vera | EPO_PV | below the reference interval (assay-specific) | IU/L | [S3, high]
- signal sensitivity of birth rate | db_ds | about 0 in autonomous proliferation | per unit signal per day | [authoring judgment]

## 17. Computational realization
An `AutonomousProliferation` process record `{component_ref, governing_signals, signal_level, replication_rate, set_point, evidence}`. RT07 (reasoning engine) classifies an expansion as driven or autonomous by testing rate against signal; RT05 (semantic validator) refuses the autonomous label when the governing signal is high and not measured as suppressed; RT11 (monitor) tracks rate against set point. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Autonomous proliferation in its source basis; it enters P018 MechanismMatched only as the mechanism an antiproliferative intervention is matched to.

## 19. Executable check
`check_autonomy(instance)` refuses an autonomous-proliferation assertion with no declared governing signal, refuses one where the signal was raised and replication is proportionate to it (that is growth), and returns UNKNOWN when signal level was not measured (A12).

## 20. Falsifier
If replication of the component stopped or reversed when the system's growth signal was withdrawn, with no direct antiproliferative treatment, the process was driven growth, not autonomous proliferation.

## 21. Competency questions
- Is this expansion proportionate to a system signal, or independent of it?
- Which restraints has the component escaped, and is it still confined to its compartment?
- Does treatment target the replicating component's mechanism or the signal?

## 22. Axiom bindings
- A04 Targeted regulation: autonomy is defined against the target (set point) that governs normal replication.
- A05 Action is not success: a rising suppressive signal (low EPO) does not mean regulation succeeded.
- A09 Many-to-many manifestation: erythrocytosis arises from autonomous and driven mechanisms alike.
- A53 Scale binding: autonomy is asserted at the clone or cell scale; organ-level growth may be mixed.

## 23. Source register
- S1: Hanahan D and Weinberg RA, 2011, Hallmarks of cancer: the next generation, Cell 144(5):646 to 674, doi:10.1016/j.cell.2011.02.013.
- S2: Kumar V, Abbas AK and Aster JC, 2020, Robbins and Cotran Pathologic Basis of Disease, 10th edition, Elsevier; chapters on neoplasia and red cell disorders; edition and page to confirm.
- S3: James C, Ugo V, Le Couédic JP et al., 2005, A unique clonal JAK2 mutation leading to constitutive signalling causes polycythaemia vera, Nature 434(7037):1144 to 1148.
- S4: Michalopoulos GK and DeFrances MC, 1997, Liver regeneration, Science 276(5309):60 to 66.
- S5: Vannucchi AM, Kiladjian JJ, Griesshammer M et al., 2015, Ruxolitinib versus standard therapy for the treatment of polycythemia vera (RESPONSE), New England Journal of Medicine 372(5):426 to 435.
- S6: Marchioli R, Finazzi G, Specchia G et al., 2013, Cardiovascular events and intensity of treatment in polycythemia vera (CYTO-PV), New England Journal of Medicine 368(1):22 to 33.

## 24. Known gaps and limitations
Release finding: "independent of" is absolute; most neoplasms show reduced, not absent, signal dependence (hormone-sensitive breast cancer still responds to oestrogen). Profiles need a threshold of independence. No relation says "escapes" or "is independent of" a regulator, so the relation to the governing signal is carried only in attributes; BCSOR:009 regulated by would assert the opposite. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
