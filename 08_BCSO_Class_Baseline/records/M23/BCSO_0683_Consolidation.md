---
id: BCSO:0683
label: Consolidation
module: M23
parent: BCSO:0014
constraints: A02, A35, A53
predicates: none
links:
  - BCSOR:044 BCSO:0684 | follows: consolidation acts on a trace that encoding has just produced
  - BCSOR:002 BCSO:0697 | process of: consolidation is a process of a memory system (synaptic stabilization within it, systems reorganization across hippocampus and neocortex)
  - BCSOR:026 BCSO:0706 | mediated by: systems consolidation is proposed to be mediated by hippocampal replay of recent experience during sleep and rest
  - BCSOR:027 BCSO:0700 | moderated by: offline states, especially slow-wave sleep, increase consolidation relative to time spent awake
  - BCSOR:111 BCSO:0696 | inhibited by: new learning soon after encoding interferes with stabilization of the earlier trace
  - BCSOR:109 BCSO:0229 | has phase: consolidation has an early labile phase and a later stabilized phase
  - BCSOR:064 BCSO:0831 | maps to: offline retraining that distils logged experience into a deployed model's weights corresponds to model updating (heuristic)
---
# BCSO:0683 Consolidation

## 1. Identity
ID BCSO:0683, label Consolidation, module M23 Cognition & Learning, parent BCSO:0014 Process. Tier 2, RC-3.0 draft addition.
Definition: "A process by which a newly encoded memory trace is stabilized and reorganized over time, at synaptic and systems levels, becoming resistant to disruption."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process acting on an existing memory trace (BCSO:0673) over time; its outcome is a change in the trace's stability and in which subsystem supports it. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a recently encoded trace, an interval after encoding, and a measured increase in resistance to disruption (or a shift in which structure is needed for retrieval). Protein-synthesis-dependent stabilization of long-term potentiation over hours (synaptic consolidation) and the gradual loss of hippocampal dependence of a memory over weeks to years (systems consolidation) are instances.
- Encoding BCSO:0684: forms the initial trace; consolidation acts after it. Test: does the process need the experience to be present? Encoding does; consolidation does not.
- Retrieval BCSO:0707: reactivates a trace for use; retrieval can destabilize a consolidated trace, which then needs reconsolidation (Tier 3, BCSO:0720).
- Replay BCSO:0706: a candidate mechanism of systems consolidation, not consolidation itself.
- Learning BCSO:0672: the whole process from experience to lasting change; consolidation is the stabilization phase within it.
- Forgetting BCSO:0691: the opposing outcome; failed consolidation is one route to forgetting.

## 4. Necessary conditions
- A newly encoded trace. Stabilization of something never encoded is not consolidation.
- Elapsed time after encoding. Consolidation is time-dependent by definition.
- A change in vulnerability: disruption that works early fails late (temporal gradient). Without the gradient the class does not apply.

## 5. Required attributes
- `trace_ref`, `encoding_time`, `assessment_times[]` (A02).
- `level` (synaptic or systems) and `scale` (A53); `disrupting_agent` and `interval_after_encoding` where tested.
- `offline_state` during the interval (sleep, wake), `retention_measure` at each time.

## 6. Connections
- is_a BCSO:0014 Process.
- follows (BCSOR:044) BCSO:0684 Encoding: the lifecycle order.
- process of (BCSOR:002) BCSO:0697 Memory system: where it occurs.
- mediated by (BCSOR:026) BCSO:0706 Replay: the proposed systems mechanism.
- moderated by (BCSOR:027) BCSO:0700 Offline processing state: sleep increases it.
- inhibited by (BCSOR:111) BCSO:0696 Interference: retroactive interference.
- has phase (BCSOR:109) BCSO:0229 Phase: labile then stable.
- maps to (BCSOR:064) BCSO:0831 Model updating: artificial counterpart.

## 7. Domain profile bindings
Not warranted: consolidation is a neurobiological and computational process with no clinical terminology or laboratory code.

## 8. Physiological exemplar
The consolidation hypothesis dates to Müller and Pilzecker (1900) and is supported by a century of evidence that new memories are vulnerable to disruption for a period after learning [S1, high]. Patient H.M., after bilateral medial temporal resection, could not form new lasting declarative memories but retained remote ones [S2, high]. Retrograde amnesia after medial temporal damage is temporally graded, sparing older memories, the evidence for systems consolidation [S3, high]. Hippocampal place-cell ensembles active during exploration are reactivated during subsequent sleep [S4, high]. Inhibiting protein synthesis around training prevents long-term but not short-term memory in animals [S5, high].

## 9. Failure and pathophysiology
Disruption: electroconvulsive therapy produces retrograde amnesia with a temporal gradient, worst for the most recent memories [S6, moderate]; head injury produces retrograde amnesia for events just before the impact; sleep deprivation after learning reduces retention [S7, high]. Over-consolidation of emotional memory (noradrenaline-enhanced) is proposed in post-traumatic stress disorder [S1, moderate]. In artificial systems: distilling new experience into weights without rehearsal of old data overwrites earlier learning (catastrophic interference) [S8, high]. Reasoning failure: assuming a memory tested immediately after learning will be retained.

## 10. Observables and measurement
Retention at delays (hours, days) compared with immediate test; temporal gradient of retrograde amnesia after a disrupting event [S3, high]; sleep-dependent retention gain compared with equal time awake [S7, high]; replay events (sharp-wave ripples) in rodent recordings [S4, high]. In models: performance on earlier tasks after offline training on new data. [authoring judgment]

## 11. Temporal behaviour
Synaptic consolidation: minutes to hours, protein-synthesis-dependent [S5, high]. Systems consolidation: days to years in humans, inferred from graded retrograde amnesia [S3, high]. Offline periods, especially sleep in the first night after learning, contribute strongly [S7, high]. Retrieval can return a consolidated trace to a labile state (reconsolidation) [S9, moderate].

## 12. Clinical reasoning use
Question: has this memory had time and conditions to stabilize, or is it still vulnerable? It explains why patients forget events just before a head injury or ECT, why discharge teaching during disrupted sleep and sedation is poorly retained, and why newly trained skills decay without sleep and rehearsal. Ignoring it equates immediate recall with lasting learning. [S6, moderate] [S7, high]

## 13. Intervention and pharmacological evidence
- Re-presenting an odour cue during slow-wave sleep that had been present during learning improved next-day retention of object locations in healthy volunteers (targeted memory reactivation) [Evidence: RCT] [S10, moderate].
- Protein synthesis inhibitors block long-term memory formation in animals when given around training [Evidence: mechanistic] [S5, high].
- ECT causes temporally graded retrograde amnesia [Evidence: observational] [S6, moderate].

## 14. Non-biological realization
Distilling an episodic buffer into model weights, offline training on logged experience, and complementary-learning-system designs with a fast store and a slow learner [S8, high]. Mapping kind: functional; TM0. Each consolidation run that changes a deployed model creates a new model version that must be recorded (A35). [authoring judgment]

## 15. Mathematical representation
Vulnerability of a trace declines with age t since encoding: P(disrupted given disrupting event at t) = p_0·exp(−t/τ_c), with consolidation time constant τ_c (level-specific). Two-store model: fast store h updated per episode, slow store w updated offline by replayed samples, dw/dt = η_slow·Σ_{k in replay} ∇ℓ(w; x_k) with η_slow much smaller than η_fast [S8, high]. Systems consolidation: hippocampal dependence D_h(t) decreasing and neocortical support increasing with t. [authoring judgment]

## 16. Parameters and ranges
- duration of protein-synthesis-dependent synaptic consolidation window | T_syn | minutes to a few hours | time | [S5, high]
- duration of systems consolidation in humans inferred from retrograde gradients | T_sys | years | time | [S3, moderate]
- consolidation time constant in an exponential vulnerability model | τ_c | level-specific | time | [authoring judgment]

## 17. Computational realization
A `ConsolidationRun`: source buffer, target store, replay schedule, before and after versions, retention on old and new tasks. RT06 (event-sourced state store) records each run as a version change (A35). RT09 (assurance kernel) blocks promotion of a consolidated model whose retention on protected earlier tasks drops below a declared floor. RT11 (monitor) tracks retention over time. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P014 VersionClosed must resolve the model version produced by each consolidation run used in a decision.

## 19. Executable check
Given an instance, verify trace, encoding time, interval and a retention or disruption measure at more than one time. It refuses a consolidation claim from a single immediate test, refuses an artificial consolidation run that changed a deployed model without a new version, and returns UNKNOWN when no disruption gradient or delayed test exists.

## 20. Falsifier
If disrupting agents (protein-synthesis inhibition, ECT, interference) were equally effective at all intervals after learning, the time-limited vulnerability central to the class would be false; if sleep after learning conferred no retention benefit over equal wake across well-controlled studies, the moderator link would be wrong.

## 21. Competency questions
- How long ago was this trace encoded, and is it still in its vulnerable phase?
- Did the interval include sleep or other offline states?
- Which model version did a consolidation run produce, and was earlier performance retained?

## 22. Axiom bindings
- A02 State-time binding: vulnerability is a function of time since encoding.
- A35 Version provenance: each artificial consolidation run produces an identifiable model version.
- A53 Scale binding: synaptic and systems consolidation are claims at different scales with different time courses.

## 23. Source register
- S1: McGaugh JL, 2000, Memory: a century of consolidation, Science 287(5451):248 to 251.
- S2: Scoville WB and Milner B, 1957, Loss of recent memory after bilateral hippocampal lesions, Journal of Neurology, Neurosurgery and Psychiatry 20(1):11 to 21.
- S3: Squire LR and Alvarez P, 1995, Retrograde amnesia and memory consolidation: a neurobiological perspective, Current Opinion in Neurobiology 5(2):169 to 177.
- S4: Wilson MA and McNaughton BL, 1994, Reactivation of hippocampal ensemble memories during sleep, Science 265(5172):676 to 679.
- S5: Davis HP and Squire LR, 1984, Protein synthesis and memory: a review, Psychological Bulletin 96(3):518 to 559.
- S6: Squire LR, Slater PC and Chace PM, 1975, Retrograde amnesia: temporal gradient in very long term memory following electroconvulsive therapy, Science 187(4171):77 to 79.
- S7: Rasch B and Born J, 2013, About sleep's role in memory, Physiological Reviews 93(2):681 to 766.
- S8: McClelland JL, McNaughton BL and O'Reilly RC, 1995, Why there are complementary learning systems in the hippocampus and neocortex, Psychological Review 102(3):419 to 457.
- S9: Nader K, Schafe GE and LeDoux JE, 2000, Fear memories require protein synthesis in the amygdala for reconsolidation after retrieval, Nature 406(6797):722 to 726.
- S10: Rasch B, Büchel C, Gais S and Born J, 2007, Odor cues during slow-wave sleep prompt declarative memory consolidation, Science 315(5817):1426 to 1429.

## 24. Known gaps and limitations
- Wanted link (Tier 3): BCSOR:044 BCSO:0720 Reconsolidation (follows retrieval of a consolidated trace), Tier 3.
- The standard model of systems consolidation is contested by multiple-trace and trace-transformation accounts, in which the hippocampus remains needed for detailed episodic memories indefinitely; the record does not take a side.
- Relation wished: "stabilizes / stabilized by" between a process and the entity whose stability it raises; no relation in the set says that consolidation acts on a memory trace BCSO:0673 without causal language.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
