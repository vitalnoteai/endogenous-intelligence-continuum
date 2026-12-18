---
id: BCSO:0696
label: Interference
module: M23
parent: BCSO:0082
constraints: A35, A39
predicates: none
links:
  - BCSOR:111 BCSO:0707 | inhibits: competing traces cued by the same retrieval cue impair retrieval of the target (proactive and retroactive interference)
  - BCSOR:025 BCSO:0691 | interference contributes to forgetting, and in many accounts is its main cause
  - BCSOR:111 BCSO:0670 | inhibits: new learning with overlapping representations degrades previously learned generalization (catastrophic interference)
  - BCSOR:111 BCSO:0683 | inhibits: learning soon after encoding interferes with consolidation of the earlier trace
  - BCSOR:028 BCSO:0026 | interference manifests as loss of previously acquired performance on the old task or item
  - BCSOR:099 BCSO:0706 | mitigated by: interleaved replay or rehearsal of earlier experience mitigates catastrophic interference
---
# BCSO:0696 Interference

## 1. Identity
ID BCSO:0696, label Interference, module M23 Cognition & Learning, parent BCSO:0082 Failure mechanism. Tier 2, RC-3.0 draft addition.
Definition: "A mechanism in which acquisition or retrieval of some information impairs retention or retrieval of other information (proactive, retroactive; catastrophic interference)."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A mechanism (causal process) that generates a failure (loss of retention or retrieval). Parent Failure mechanism fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs two bodies of information sharing cues or representational resources, acquisition or retrieval of one, and a measured impairment of the other compared with a control without it. A nurse who keeps using an old infusion-pump protocol after a change (proactive), a list learned second impairing recall of the first (retroactive), and a network trained on task B losing task A (catastrophic) are instances.
- Forgetting BCSO:0691: the outcome; interference is one mechanism of it.
- Decay: loss with time alone; interference requires other information. Test: does matched time without competing learning show the same loss?
- Distraction: attention drawn away at encoding (Attention BCSO:0668); interference concerns competition between stored or retrieved information.
- Dataset shift BCSO:0811: change in input distribution in deployment; catastrophic interference is loss of old performance from new training.
- Inhibitory control BCSO:0695: one process that resolves interference at retrieval.

## 4. Necessary conditions
- At least two bodies of information sharing cues, representations or parameters.
- Acquisition or retrieval of one.
- Impaired retention or retrieval of the other, relative to a control without the competing information.

## 5. Required attributes
- `target_info_ref`, `competing_info_ref`, `direction` (proactive, retroactive), `overlap` (shared cues or parameters).
- `control_condition`, `test_times` (A02), `impairment_measure`.
- For artificial systems: model versions before and after new training (A35).

## 6. Connections
- is_a BCSO:0082 Failure mechanism.
- inhibits (BCSOR:111) BCSO:0707 Retrieval: cue competition.
- contributes to (BCSOR:025) BCSO:0691 Forgetting.
- inhibits (BCSOR:111) BCSO:0670 Generalization: catastrophic interference.
- inhibits (BCSOR:111) BCSO:0683 Consolidation: retroactive interference with stabilization.
- manifests as (BCSOR:028) BCSO:0026 Functional loss.
- mitigated by (BCSOR:099) BCSO:0706 Replay: interleaved rehearsal.
- Incoming: Forgetting BCSO:0691 is mediated by it; Consolidation BCSO:0683 is inhibited by it.

## 7. Domain profile bindings
Not warranted: interference is a memory and learning mechanism with no clinical terminology or laboratory code.

## 8. Physiological exemplar
McGeoch argued that forgetting is caused by interference from other learning rather than disuse [S1, high]; Underwood showed that forgetting of a list over a day depended strongly on the number of lists learned previously (proactive interference) [S2, high]. Connectionist networks trained sequentially showed catastrophic interference, losing earlier associations abruptly [S3, high] [S4, high]. The complementary learning systems account proposes a fast hippocampal learner and a slow, interleaved neocortical learner to avoid catastrophic interference [S5, high]. Clinical exemplar: interruptions during medication administration were associated with more procedural failures and clinical errors per interruption [S6, moderate].

## 9. Failure and pathophysiology
In people: protocol changes in which old steps intrude (proactive interference), look-alike and sound-alike drug names, and retrieval of the wrong patient's details. In machines: catastrophic forgetting in continual learning and in fine-tuning, where new training erases earlier capabilities [S7, high]. Reasoning failure: validating a model only on the new task after an update and assuming old performance persists (A39). [authoring judgment]

## 10. Observables and measurement
Recall of target information with and without competing learning (proactive and retroactive designs) [S2, high]; intrusion errors; in models, performance on earlier tasks after training on new ones, and backward transfer metrics [S7, high].

## 11. Temporal behaviour
Retroactive interference is greatest when competing learning follows soon after the target, during consolidation [S1, high]; proactive interference builds with the number of similar prior items [S2, high]. Catastrophic interference in networks can be abrupt, within a few epochs of new training [S3, high].

## 12. Clinical reasoning use
Question: is a memory error or model degradation caused by competing information? It informs change management (retire old protocols visibly, avoid near-identical procedures), name design for drugs, interruption management, and model update validation on old as well as new tasks. Ignoring it attributes errors to carelessness or assumes an updated model retains earlier performance. [S6, moderate] [S7, high]

## 13. Intervention and pharmacological evidence
- Elastic weight consolidation reduced catastrophic forgetting in sequentially trained networks by penalizing changes to parameters important for earlier tasks [Evidence: mechanistic] [S7, high].
- Interleaving old and new training examples (rehearsal) reduces catastrophic interference in networks [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
Catastrophic forgetting in continual learning and fine-tuning [S7, high]; cache collisions and namespace conflicts in software where one entry shadows another. Mapping kind: functional for catastrophic interference (the same mechanism class acting on shared parameters); analogy for software collisions; TM0. [authoring judgment]

## 15. Mathematical representation
Shared parameters θ trained on task B after A: ΔL_A = L_A(θ_B) − L_A(θ_A) > 0 measures retroactive interference; first-order estimate ΔL_A ≈ ∇L_A(θ_A)·(θ_B − θ_A). EWC penalty: L(θ) = L_B(θ) + Σ_i (λ/2)·F_i·(θ_i − θ*_A,i)² [S7, high]. Cue overload: P(retrieve target given cue) = s_target/(s_target + Σ_j s_j) over competitors j sharing the cue. [authoring judgment]

## 16. Parameters and ranges
- EWC regularization strength | λ_EWC | model-specific | dimensionless | [S7, moderate]
- increase in procedural failure risk per interruption during medication administration | ΔP_interrupt | about 12 | percent per interruption | [S6, moderate]

## 17. Computational realization
An `InterferenceCheck` run on every model update: performance on protected earlier tasks before and after, overlap analysis, mitigation used. RT09 (assurance kernel) blocks promotion when protected-task performance falls below a floor (A39). RT06 (event-sourced state store) keeps both versions for comparison (A35). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P014 VersionClosed requires the before and after versions compared in an interference check to be resolvable.

## 19. Executable check
Given an instance, verify target and competing information, a control condition and an impairment measure. It refuses an interference claim without a control (decay not excluded), refuses validation of an updated model that tested only the new task, and returns UNKNOWN when overlap between the bodies of information is undeclared.

## 20. Falsifier
If forgetting were equal with and without competing learning when time was matched, interference would not be a mechanism of forgetting in that setting; if sequential training of networks with shared parameters never degraded earlier task performance, catastrophic interference would not hold for those architectures.

## 21. Competency questions
- Which competing information is degrading this memory or this model's earlier performance?
- Was old-task performance checked after the update?
- Which protocol or name pairs are at risk of proactive interference?

## 22. Axiom bindings
- A35 Version provenance: comparing old-task performance before and after an update requires identifiable versions.
- A39 Model-error allowance: models must represent that new learning can degrade earlier competence.

## 23. Source register
- S1: McGeoch JA, 1932, Forgetting and the law of disuse, Psychological Review 39(4):352 to 370.
- S2: Underwood BJ, 1957, Interference and forgetting, Psychological Review 64(1):49 to 60.
- S3: McCloskey M and Cohen NJ, 1989, Catastrophic interference in connectionist networks: the sequential learning problem, Psychology of Learning and Motivation 24:109 to 165.
- S4: French RM, 1999, Catastrophic forgetting in connectionist networks, Trends in Cognitive Sciences 3(4):128 to 135.
- S5: McClelland JL, McNaughton BL and O'Reilly RC, 1995, Why there are complementary learning systems in the hippocampus and neocortex, Psychological Review 102(3):419 to 457.
- S6: Westbrook JI, Woods A, Rob MI, Dunsmuir WTM and Day RO, 2010, Association of interruptions with an increased risk and severity of medication administration errors, Archives of Internal Medicine 170(8):683 to 690.
- S7: Kirkpatrick J et al., 2017, Overcoming catastrophic forgetting in neural networks, Proceedings of the National Academy of Sciences 114(13):3521 to 3526.

## 24. Known gaps and limitations
- The interruption study (S6) concerns prospective memory and task disruption as much as interference between stored items; it is used as a clinical exemplar at moderate grade.
- The mitigated-by link (BCSOR:099) is defined from a hazard or threat to a defense; interference is a mechanism, not a hazard. The reading is acceptable because the mechanism generates a hazard, but the domain is stretched.
- Relation wished: "competes with" between two bodies of information or traces, the core of the mechanism; no BCSOR relation expresses competition.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
