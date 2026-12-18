---
id: BCSO:0706
label: Replay
module: M23
parent: BCSO:0014
constraints: A02, A03, A53
predicates: none
links:
  - BCSOR:025 BCSO:0683 | replay of recent sequences during sleep and rest contributes to consolidating the memory traces they encode
  - BCSOR:003 BCSO:0701 | forward sequences generated at rest or at choice points participate in planning routes to goals
  - BCSOR:027 BCSO:0709 | moderated by: rewarded and salient experiences are replayed more often (prioritized replay)
  - BCSOR:111 BCSO:0696 | inhibits: interleaving replay of old experience with new learning reduces catastrophic interference
---
# BCSO:0706 Replay

## 1. Identity
ID BCSO:0706, label Replay, module M23 Cognition & Learning, parent BCSO:0014 Process. Tier 2, RC-3.0 draft addition.
Definition: "Reactivation of stored activity sequences, often time-compressed, during offline or rest states, supporting consolidation and planning."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process: an occurrence of patterned reactivation over a time interval. Parent Process fits. The stored sequence (a memory trace) and the offline state it occurs in are not the process. [authoring judgment]

## 3. Scope and distinctions
An instance needs a stored sequence (from prior activity or experience), a reactivation that reproduces its order (forward or reverse), an offline or rest context, and a time. Hippocampal place-cell sequences from a run on a track reactivating during sharp-wave ripples in subsequent sleep, compressed in time, are one [S1, high] [S2, high]; reverse replay at the end of a rewarded run is another [S3, high]; a deep Q-network sampling stored transitions from its replay buffer during training is a machine one [S4, high].
- Retrieval BCSO:0707: cued reactivation that makes information available for current use, usually during engagement. Test: is the reactivation spontaneous during rest or sleep and sequence-preserving? Then replay.
- Consolidation BCSO:0683: the stabilization process that replay is proposed to drive.
- Planning BCSO:0701: forward sequences toward goals can serve planning; replay of past sequences is not planning in itself.
- Memory trace BCSO:0673: what is reactivated.

## 4. Necessary conditions
- A stored sequence that existed before the reactivation. Novel sequences with no prior experience are preplay or generation, not replay of stored sequences (field 24).
- Preservation of order (forward or reverse) beyond chance. Reactivation of the same cells in random order is co-reactivation, not sequence replay.
- Occurrence during offline or rest states, as the definition requires.

## 5. Required attributes
- `source_episode_ref` (what was experienced), `sequence` (order of elements), `direction` (forward, reverse).
- `compression_factor`, `context` (slow-wave sleep, quiet wake, training batch), `time` (A02), `scale` (A53).
- `detection_method` and significance against shuffled controls.

## 6. Connections
- is_a BCSO:0014 Process.
- contributes to (BCSOR:025) BCSO:0683 Consolidation.
- participates in (BCSOR:003) BCSO:0701 Planning.
- moderated by (BCSOR:027) BCSO:0709 Salience: prioritization.
- inhibits (BCSOR:111) BCSO:0696 Interference.
- Incoming: Offline processing state BCSO:0700 has process replay.

## 7. Domain profile bindings
Not warranted: replay is a research construct detected by neural decoding or present in training code, with no clinical or device terminology code.

## 8. Physiological exemplar
Hippocampal cell pairs that fired together during a task fired together more in the following sleep [S1, high]. Place-cell sequences from track running were replayed in order during slow-wave sleep at a faster timescale [S2, high]. At the end of a run, sequences were replayed in reverse in the awake state [S3, high]. Replay occurs during sharp-wave ripples, oscillations of about 150 to 250 Hz in hippocampal CA1 [S5, high]; suppressing ripples after training impaired spatial memory [S6, high]. Rewarded outcomes increased reactivation of the preceding experience [S7, moderate]. In humans, magnetoencephalography shows fast sequential reactivation of task states at rest [S8, moderate].

## 9. Failure and pathophysiology
Loss of replay through ripple disruption or sleep loss impairs consolidation in animal models [S6, high]. In machines, a replay buffer that is too small or too recent fails to prevent catastrophic forgetting; replay of stale data from a changed environment teaches outdated values [authoring judgment]. Reasoning failure: treating replayed data as fresh observation (A03).

## 10. Observables and measurement
Decoding of sequential place-cell or ensemble activity during ripples, tested against shuffled controls [S5, high]; sequenceness measures in human MEG [S8, moderate]. In machines: buffer size, sampling distribution, age of sampled transitions. [authoring judgment]

## 11. Temporal behaviour
Replay events last about 50 to a few hundred milliseconds and compress behavioural sequences of seconds [S2, moderate] [S5, moderate]. Replay of a new experience is strongest in the first hours of sleep after it and declines over subsequent sessions [S1, moderate].

## 12. Clinical reasoning use
Question: has a new memory had the chance to be replayed and consolidated? It links sleep disruption in hospital and in rehabilitation to poor retention of new skills and information, and it is the mechanism behind targeted memory reactivation research. Ignoring it schedules teaching and discharge education when patients cannot consolidate it. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Presenting sounds that had been associated with learned object locations during slow-wave sleep improved later recall of those locations compared with locations whose cues were not presented (targeted memory reactivation) [Evidence: mechanistic] [S9, moderate].
- Electrical suppression of ripples after training impaired spatial memory in rats [Evidence: mechanistic] [S6, high].

## 14. Non-biological realization
Experience replay buffers in deep reinforcement learning [S4, high] [S10, high]; prioritized replay that samples transitions with larger temporal-difference errors more often [S11, high]; generative replay of past tasks in continual learning. Interleaved replay of old with new examples as the remedy for catastrophic interference in complementary learning systems [S12, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Replay sampling: draw transition i from buffer D with probability P(i) = p_i^α / Σ_k p_k^α, p_i = |δ_i| + ε, and correct with importance weights w_i = (N·P(i))^{−β} [S11, high]. Sequence detection: weighted correlation between decoded position and time within an event, compared with shuffled distributions [S5, moderate]. Compression factor c = (behavioural duration) / (replay duration). [authoring judgment]

## 16. Parameters and ranges
- sharp-wave ripple frequency | f_SWR | about 150 to 250 | Hz | [S5, high]
- replay event duration | T_replay | about 50 to 400 | ms | [S5, moderate]
- prioritized replay exponent | α_PER | form: 0 (uniform) to 1 (fully prioritized), tuned per task | dimensionless | [S11, high]

## 17. Computational realization
A `ReplayEvent` or replay schedule: source episodes, sampling rule, direction, compression, context, time. RT06 (event-sourced state store) supplies the stored episodes with their timestamps and provenance; RT05 (semantic validator) refuses to treat replayed records as new observations (A03); RT09 (assurance kernel) governs offline replay-based updates of deployed models as model changes. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. P013 ReplayValid is about reproducing a decision from pinned inputs for audit, a different sense of "replay"; the shared word must not be read as a shared class.

## 19. Executable check
Given an instance, verify a source episode that precedes the event, a sequence whose order matches beyond a shuffled control, and an offline or rest context. It refuses a replay claim with no prior source episode, refuses one with no significance test against shuffles, and refuses replayed data entered as new observations.

## 20. Falsifier
If sequences during rest matched prior experience no better than shuffled sequences, or if blocking replay events left consolidation unaffected across paradigms, the class's consolidation role would be wrong [S5, high] [S6, high].

## 21. Competency questions
- Which recent experiences were replayed, in which direction and how often?
- Did replay occur after this learning episode (sleep, rest), and was it disrupted?
- Is a learner retraining on stale replayed data from a changed environment?

## 22. Axiom bindings
- A02 State-time binding: the source episode precedes the replay; both carry times.
- A03 Observation-state separation: replayed content is a reactivated record, not a new observation.
- A53 Scale binding: ensemble replay in hippocampus and whole-brain sequenceness in humans are different claims.

## 23. Source register
- S1: Wilson MA and McNaughton BL, 1994, Reactivation of hippocampal ensemble memories during sleep, Science 265(5172):676 to 679.
- S2: Lee AK and Wilson MA, 2002, Memory of sequential experience in the hippocampus during slow wave sleep, Neuron 36(6):1183 to 1194.
- S3: Foster DJ and Wilson MA, 2006, Reverse replay of behavioural sequences in hippocampal place cells during the awake state, Nature 440(7084):680 to 683.
- S4: Mnih V et al., 2015, Human-level control through deep reinforcement learning, Nature 518(7540):529 to 533.
- S5: Buzsáki G, 2015, Hippocampal sharp wave-ripple: a cognitive biomarker for episodic memory and planning, Hippocampus 25(10):1073 to 1188.
- S6: Girardeau G, Benchenane K, Wiener SI, Buzsáki G and Zugaro MB, 2009, Selective suppression of hippocampal ripples impairs spatial memory, Nature Neuroscience 12(10):1222 to 1223.
- S7: Singer AC and Frank LM, 2009, Rewarded outcomes enhance reactivation of experience in the hippocampus, Neuron 64(6):910 to 921.
- S8: Liu Y, Dolan RJ, Kurth-Nelson Z and Behrens TEJ, 2019, Human replay spontaneously reorganizes experience, Cell 178(3):640 to 652.
- S9: Rudoy JD, Voss JL, Westerberg CE and Paller KA, 2009, Strengthening individual memories by reactivating them during sleep, Science 326(5956):1079.
- S10: Lin LJ, 1992, Self-improving reactive agents based on reinforcement learning, planning and teaching, Machine Learning 8(3-4):293 to 321.
- S11: Schaul T, Quan J, Antonoglou I and Silver D, 2016, Prioritized experience replay, International Conference on Learning Representations (arXiv:1511.05952).
- S12: McClelland JL, McNaughton BL and O'Reilly RC, 1995, Why there are complementary learning systems in the hippocampus and neocortex: insights from the successes and failures of connectionist models of learning and memory, Psychological Review 102(3):419 to 457.

## 24. Known gaps and limitations
- Release finding: the definition requires "stored activity sequences", but hippocampal sequences at rest also include never-experienced paths (preplay, novel trajectories), which the class excludes; a sibling class or a softer definition is needed.
- BCSOR:027 moderated by and BCSOR:111 inhibits have domains (causal variable, process) that a Quality (Salience) and a mechanism (Interference) fit only loosely.
- Wanted relation: "reactivates / reactivated by" between replay or retrieval and a memory trace; no relation links a process to the trace it reactivates.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
