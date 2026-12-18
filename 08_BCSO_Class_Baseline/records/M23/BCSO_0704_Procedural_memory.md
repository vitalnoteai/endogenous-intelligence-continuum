---
id: BCSO:0704
label: Procedural memory
module: M23
parent: BCSO:0697
constraints: A03, A44, A53
predicates: none
links:
  - BCSOR:004 BCSO:0308 | has function: the system realizes the cognitive function of acquiring and retaining skills expressed in performance
  - BCSOR:025 BCSO:0692 | repeated practice stored in procedural memory contributes to habit formation
  - BCSOR:002 BCSO:0683 | has process: newly practised motor skills are consolidated offline, partly during sleep
  - BCSOR:003 BCSO:0159 | procedural memory participates in rehabilitation, where skills are relearned through practice even when declarative memory is impaired
---
# BCSO:0704 Procedural memory

## 1. Identity
ID BCSO:0704, label Procedural memory, module M23 Cognition & Learning, parent BCSO:0697 Memory system. Tier 2, RC-3.0 draft addition.
Definition: "A nondeclarative memory system storing skills and habits, expressed through performance rather than conscious recollection."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A functional subsystem (corticostriatal and cerebellar circuits in mammals; compiled routines in machines). Parent Memory system fits. The stored skills are memory traces in it; the performance that expresses them is a process. [authoring judgment]

## 3. Scope and distinctions
An instance needs a bearer subsystem, a class of stored skills or habits, acquisition through practice, and expression through performance that does not require conscious recollection. Patient H.M., unable to form new declarative memories after medial temporal lobe removal, improved on mirror drawing and rotary pursuit across days without remembering the sessions [S1, high] [S2, high]; a trainee's improving speed and smoothness at central line insertion is another; a cached, compiled tool-use routine in an agent is a machine one.
- Semantic memory BCSO:0710 and Episodic memory BCSO:0685: declarative systems whose content can be reported. Test: is retention shown by performance with no requirement to recall the learning?
- Habit BCSO:0692: an outcome-insensitive action disposition; one product stored in procedural memory, not the system.
- Working memory BCSO:0715: active maintenance over seconds; procedural memory persists for years.
- Intervention protocol (BCSO:0418): an explicit written sequence; a skilled clinician's procedural memory is what lets them perform it fluently.

## 4. Necessary conditions
- Acquisition through repeated practice. A single exposure that is reportable is declarative.
- Expression through performance (speed, accuracy, fluency). Without performance change there is no evidence of the memory.
- Independence from conscious recollection. If performance requires recalling the episode or rule, it is declarative.

## 5. Required attributes
- `bearer_subsystem` and `scale` (circuit, person, team, agent) (A53).
- `skill_or_habit` stored, `performance_measure` with procedure (A44), `practice_history`.
- `retention_interval`, `declarative_status` (whether the learner can report the content), `time`.

## 6. Connections
- is_a BCSO:0697 Memory system.
- has function (BCSOR:004) BCSO:0308 Cognitive function: skill acquisition and retention.
- contributes to (BCSOR:025) BCSO:0692 Habit.
- has process (BCSOR:002) BCSO:0683 Consolidation.
- participates in (BCSOR:003) BCSO:0159 Rehabilitation.

## 7. Domain profile bindings
Not warranted: procedural memory is a construct of memory research measured by research tasks, with no dedicated clinical or laboratory terminology code.

## 8. Physiological exemplar
H.M. improved on a rotary-pursuit and mirror-tracing task across days of practice despite profound amnesia for the training [S1, high] [S2, high]. Patients with Parkinson disease, whose striatum is affected, failed to learn a probabilistic classification task that amnesic patients learned normally, while amnesic patients could not remember the training episode — a double dissociation between striatal habit learning and medial temporal declarative memory [S3, high]. Motor skill on a finger-tapping sequence improved by about 20% in speed after a night of sleep, but not after equal time awake [S4, moderate].

## 9. Failure and pathophysiology
Striatal disease (Parkinson, Huntington) impairs procedural and habit learning [S3, high]. Cerebellar damage impairs motor adaptation and skill timing [authoring judgment]. Overlearned procedures can run when they no longer fit, producing slips (an action habitually completed on the wrong patient or device) [authoring judgment]. Errors made during learning are also learned when declarative memory cannot correct them, a problem in amnesia [S5, high].

## 10. Observables and measurement
Learning curves on rotary pursuit, mirror tracing, serial reaction time and sequence tapping (speed, errors) [S1, high] [S6, high]; probabilistic classification learning [S3, high]; in clinical training, time and error rate on simulated procedures. Performance is the observable; the memory is inferred (A03). [authoring judgment]

## 11. Temporal behaviour
Skill improves with practice roughly as a power function of trials [S7, moderate]; gains can appear after offline consolidation, including sleep [S4, moderate]; well-learned skills persist for years with little practice [authoring judgment].

## 12. Clinical reasoning use
Question: can this person learn or keep a skill even though they cannot remember learning it? It underpins rehabilitation for amnesic patients (train procedures, not facts), and explains why fluent performance by a clinician does not mean they can explain it, and why habitual sequences need forcing functions at checkpoints. Ignoring it under-treats amnesic patients or over-trusts fluent but outdated routines. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Errorless learning, which prevents errors during acquisition, improved learning of everyday tasks in people with memory impairment compared with trial-and-error learning in several studies, with mixed effects across tasks [Evidence: expert consensus] [S8, moderate].
- In amnesic patients, errors made during learning persisted because they could not be corrected declaratively, the basis for errorless methods [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
Compiled policies and cached action sequences; a reinforcement learner's model-free policy after extensive training; tool-use routines invoked without re-planning. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Power law of practice: T_N = a·N^{−b} + c (time per trial after N trials) [S7, moderate]. Habit strength update: H_{t+1} = H_t + α_H·(1[a_t = a] − H_t), independent of outcome value. Serial reaction time learning index: RT_random − RT_sequence [S6, high]. [authoring judgment]

## 16. Parameters and ranges
- speed gain on a finger-tapping sequence after a night of sleep | ΔS_sleep_tap | about 20 | % | [S4, moderate]
- power-law practice exponent | b_practice | form: fitted per task and learner | dimensionless | [S7, moderate]
- sequence learning index on the serial reaction time task | ΔRT_SRT | form: random-block minus sequence-block reaction time | ms | [S6, high]

## 17. Computational realization
A `ProceduralStore` component holding compiled routines with their practice history, performance measures and validity context. RT08 (planner) can invoke a cached routine instead of planning when the context matches; RT05 (semantic validator) refuses to invoke a cached routine whose validity context no longer matches the current state; RT11 (monitor) tracks performance drift. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P007 ActionAdmissible (preconditions, safety, authority) must still be evaluated when an action is produced by a fluent, habitual routine; fluency is not admissibility.

## 19. Executable check
Given an instance, verify a performance measure with procedure, a practice history and evidence of improvement or retention. It refuses a procedural-memory claim supported only by verbal report of the skill, refuses one with no performance measure, and refuses to treat preserved procedural learning as evidence of intact declarative memory.

## 20. Falsifier
If amnesic patients failed to improve on skill tasks under the same practice conditions as controls, or if striatal disease did not impair habit learning while sparing declarative memory, the separation of this system from declarative memory would be wrong [S1, high] [S3, high].

## 21. Competency questions
- Can this person still learn or retain a skill despite impaired recall?
- Is a clinician's fluent routine still valid in the present context?
- Has practice been followed by consolidation (including sleep)?

## 22. Axiom bindings
- A03 Observation-state separation: performance is observed; the memory is inferred.
- A44 Procedure dependence: what counts as retention depends on the task and measure.
- A53 Scale binding: circuit-level, individual and team procedural memory are different claims.

## 23. Source register
- S1: Corkin S, 1968, Acquisition of motor skill after bilateral medial temporal-lobe excision, Neuropsychologia 6(3):255 to 265.
- S2: Squire LR, 2004, Memory systems of the brain: a brief history and current perspective, Neurobiology of Learning and Memory 82(3):171 to 177.
- S3: Knowlton BJ, Mangels JA and Squire LR, 1996, A neostriatal habit learning system in humans, Science 273(5280):1399 to 1402.
- S4: Walker MP, Brakefield T, Morgan A, Hobson JA and Stickgold R, 2002, Practice with sleep makes perfect: sleep-dependent motor skill learning, Neuron 35(1):205 to 211.
- S5: Baddeley A and Wilson BA, 1994, When implicit learning fails: amnesia and the problem of error elimination, Neuropsychologia 32(1):53 to 68.
- S6: Nissen MJ and Bullemer P, 1987, Attentional requirements of learning: evidence from performance measures, Cognitive Psychology 19(1):1 to 32.
- S7: Newell A and Rosenbloom PS, 1981, Mechanisms of skill acquisition and the law of practice, in Anderson JR (ed), Cognitive Skills and Their Acquisition, Erlbaum, pages 1 to 55; page range to confirm.
- S8: Clare L and Jones RSP, 2008, Errorless learning in the rehabilitation of memory impairment: a critical review, Neuropsychology Review 18(1):1 to 23.

## 24. Known gaps and limitations
- Release finding: Habit BCSO:0692 is parented under Function BCSO:0013 while the definition here says procedural memory "stores habits"; a stored habit is a memory trace that underlies a disposition, so the two definitions do not yet say how a habit relates to the trace (wanted: Habit realized by a procedural memory trace).
- Wanted relation: "stores / stored in" between a memory system and its trace types; none of the 126 relations expresses storage.
- Cerebellar contribution in field 9 is authoring judgment; a source (for example a review of cerebellar motor learning) could be added.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
