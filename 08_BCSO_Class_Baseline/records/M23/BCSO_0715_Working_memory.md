---
id: BCSO:0715
label: Working memory
module: M23
parent: BCSO:0697
constraints: A02, A44, A53
predicates: none
links:
  - BCSOR:018 BCSO:0048 | constrained by: working memory holds only a few items or chunks at once, a hard capacity limit on ongoing tasks
  - BCSOR:121 BCSO:0633 | modulated by: prefrontal working memory depends on catecholamine signalling (dopamine D1, noradrenaline alpha-2A) with an inverted-U relation
  - BCSOR:003 BCSO:0688 | working memory participates in executive control by keeping goals and task rules active
  - BCSOR:111 BCSO:0062 | inhibited by: acute uncontrollable stress impairs prefrontal working memory
---
# BCSO:0715 Working memory

## 1. Identity
ID BCSO:0715, label Working memory, module M23 Cognition & Learning, parent BCSO:0697 Memory system. Tier 2, RC-3.0 draft addition.
Definition: "A limited-capacity memory system that maintains and manipulates information in an active, accessible state over seconds for ongoing tasks."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A functional subsystem (prefrontal-parietal networks with persistent or dynamic activity in primates; a context window or registers in machines). Parent Memory system fits. Its contents are transient states, not lasting traces. [authoring judgment]

## 3. Scope and distinctions
An instance needs a bearer subsystem, content held in an active state, a capacity limit, a time scale of seconds, and use in an ongoing task (including manipulation). A monkey's dorsolateral prefrontal neurons firing through a delay to hold a cued location [S1, high]; a nurse holding a verbal order in mind while drawing up a drug; a language model's context window during a task [S2, moderate] are instances.
- Attention BCSO:0668: selects; working memory holds. They interact (attention gates what enters). Test: must the content be kept available after the stimulus is gone?
- Semantic memory BCSO:0710 and Episodic memory BCSO:0685: long-term stores; working memory content is lost within seconds without rehearsal.
- Executive control BCSO:0688: uses working memory to keep goals active and also covers inhibition and switching.
- Retrieval BCSO:0707: brings long-term content into working memory.

## 4. Necessary conditions
- Active maintenance after the input is gone. If the information is still present in the environment, it is perception.
- Limited capacity. A store without a limit is not this system.
- Use or manipulation in an ongoing task over seconds. Storage over hours is long-term memory.

## 5. Required attributes
- `bearer_subsystem`, `scale` (A53), `content_type` (verbal, visuospatial, object).
- `capacity_estimate` with task and procedure (A44), `maintenance_interval`, `time` (A02).
- `load` (current items or chunks), `interference` and `distraction` conditions.

## 6. Connections
- is_a BCSO:0697 Memory system.
- constrained by (BCSOR:018) BCSO:0048 Capacity.
- modulated by (BCSOR:121) BCSO:0633 Modulatory signal: catecholamines.
- participates in (BCSOR:003) BCSO:0688 Executive control.
- inhibited by (BCSOR:111) BCSO:0062 Stressor.
- Incoming: Planning BCSO:0701 is constrained by working memory.

## 7. Domain profile bindings
Not warranted: working memory is measured by neuropsychological tasks such as digit span, which no domain profile in this release binds to a terminology code.

## 8. Physiological exemplar
Neurons in monkey dorsolateral prefrontal cortex fired persistently during delays of a few seconds in an oculomotor delayed-response task, tuned to the remembered location [S1, high]. The multicomponent model separates a phonological loop, a visuospatial sketchpad and a central executive [S3, high], later with an episodic buffer [S4, high]. Visual working memory holds about four objects, each with several features bound together [S5, high]; across tasks capacity is about three to five chunks [S6, high]. Prefrontal working memory follows an inverted-U relation to catecholamine levels, and high levels during stress impair it [S7, high].

## 9. Failure and pathophysiology
Inattention is a required feature of delirium in the Confusion Assessment Method [S8, high]; at the bedside it is commonly tested with working-memory tasks such as digits or months backwards [authoring judgment]. Working memory is impaired by stress, sleep loss and fatigue [S7, high]. Overload: tasks whose intrinsic and extraneous demands exceed capacity degrade learning and performance [S9, moderate]. Unrehearsed verbal items are largely lost within about 18 seconds of distraction [S10, moderate]. Interruptions during medication preparation are a recognized route to error [authoring judgment].

## 10. Observables and measurement
Digit span forward and backward; n-back; change-detection capacity K = N·(H − FA) [S5, high] [S6, moderate]; months-backwards and digit tests in delirium screening [authoring judgment]. In machines: context length used, retrieval accuracy by position in the context [S2, moderate]. [authoring judgment]

## 11. Temporal behaviour
Maintenance lasts seconds and decays or is overwritten without rehearsal [S10, moderate]; prefrontal delay activity spans the delay of the task, typically a few seconds [S1, high]. Capacity falls with fatigue, stress and delirium, often among the first functions to fail [S7, moderate].

## 12. Clinical reasoning use
Question: can this person (patient or clinician) hold and manipulate what the task requires right now? For patients, it underlies delirium screening and the design of discharge instructions; for clinicians, it is why verbal orders, interrupted tasks and complex mental calculations under load cause errors and why checklists and read-backs work. Ignoring it overloads both patients and staff. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Working memory training produced short-lived improvements on trained and similar tasks but no convincing transfer to other cognitive abilities in a meta-analysis of controlled studies [Evidence: RCT] [S11, high].
- Methylphenidate improved spatial working memory performance and reduced task-related frontal and parietal blood flow in healthy volunteers [Evidence: mechanistic] [S12, moderate].
- Stress-related catecholamine release impairs prefrontal working memory; alpha-2A agonism (guanfacine) strengthens prefrontal delay activity in animals [Evidence: mechanistic] [S7, moderate].

## 14. Non-biological realization
A model's context window or scratchpad; CPU registers and caches. Long-context language models retrieve information less accurately from the middle of the context than from the start or end [S2, moderate], a capacity effect without a fixed item limit. Self-attention over the context is the mechanism of access [S13, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Capacity from change detection: K = N·(H − FA) for set size N, hit rate H and false alarm rate FA [S6, moderate]. Decay without rehearsal: P(recall at t) ≈ P_0·e^{−t/τ_WM} as a descriptive fit [authoring judgment]. Load constraint: Σ items (as chunks) ≤ K. Machine analogue: attention softmax(QKᵀ/√d)·V over a context of length L ≤ L_max [S13, high].

## 16. Parameters and ranges
- working memory capacity in chunks | K_WM | about 3 to 5 | chunks | [S6, high]
- visual working memory capacity for objects | K_VWM | about 4 | objects | [S5, high]
- interval over which unrehearsed verbal items are largely lost | T_WM_decay | about 18 | s | [S10, moderate]
- prefrontal delay-period activity interval in delayed-response tasks | T_delay_PFC | about 1 to 6 | s | [S1, moderate]

## 17. Computational realization
A `WorkingMemoryLoad` estimate for an agent and task: items or chunks required, interruptions, time held. RT08 (planner) and RT11 (monitor) flag tasks whose demand exceeds human capacity (more than about four items held without external aid) and require external memory (checklist, written order, read-back); RT05 (semantic validator) refuses to rely on content held only in a person's working memory across a handoff. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: handoff sufficiency (A24) and P008 ObligationsResolved fail when obligations exist only in someone's working memory and are lost at a handoff or interruption.

## 19. Executable check
Given an instance, verify content type, capacity measure with procedure, maintenance interval and load. It refuses a working-memory claim for content still physically present (perception), refuses a capacity estimate with no task or procedure, and refuses a care process that requires holding more items than the declared capacity without an external aid.

## 20. Falsifier
If people could hold and manipulate arbitrarily many unrelated items for seconds without rehearsal or chunking, or if prefrontal delay activity bore no relation to remembered content, the limited-capacity active-maintenance account would be wrong [S6, high] [S1, high].

## 21. Competency questions
- How many items must be held to complete this task, and does that exceed capacity?
- Is a patient's poor performance due to inattention (delirium) rather than long-term memory loss?
- Which task steps depend on information held only in someone's head?

## 22. Axiom bindings
- A02 State-time binding: content is held for seconds; every instance has a time and interval.
- A44 Procedure dependence: capacity estimates depend on task and scoring.
- A53 Scale binding: neuronal delay activity, individual capacity and team working memory are different claims.

## 23. Source register
- S1: Funahashi S, Bruce CJ and Goldman-Rakic PS, 1989, Mnemonic coding of visual space in the monkey's dorsolateral prefrontal cortex, Journal of Neurophysiology 61(2):331 to 349.
- S2: Liu NF et al., 2024, Lost in the middle: how language models use long contexts, Transactions of the Association for Computational Linguistics 12:157 to 173.
- S3: Baddeley AD and Hitch G, 1974, Working memory, in Bower GH (ed), The Psychology of Learning and Motivation 8, Academic Press, pages 47 to 89.
- S4: Baddeley A, 2000, The episodic buffer: a new component of working memory?, Trends in Cognitive Sciences 4(11):417 to 423.
- S5: Luck SJ and Vogel EK, 1997, The capacity of visual working memory for features and conjunctions, Nature 390(6657):279 to 281.
- S6: Cowan N, 2001, The magical number 4 in short-term memory: a reconsideration of mental storage capacity, Behavioral and Brain Sciences 24(1):87 to 114.
- S7: Arnsten AFT, 2009, Stress signalling pathways that impair prefrontal cortex structure and function, Nature Reviews Neuroscience 10(6):410 to 422.
- S8: Inouye SK et al., 1990, Clarifying confusion: the confusion assessment method, Annals of Internal Medicine 113(12):941 to 948.
- S9: Sweller J, 1988, Cognitive load during problem solving: effects on learning, Cognitive Science 12(2):257 to 285.
- S10: Peterson LR and Peterson MJ, 1959, Short-term retention of individual verbal items, Journal of Experimental Psychology 58(3):193 to 198.
- S11: Melby-Lervåg M and Hulme C, 2013, Is working memory training effective? A meta-analytic review, Developmental Psychology 49(2):270 to 291.
- S12: Mehta MA et al., 2000, Methylphenidate enhances working memory by modulating discrete frontal and parietal lobe regions in the human brain, Journal of Neuroscience 20(6):RC65.
- S13: Vaswani A et al., 2017, Attention is all you need, Advances in Neural Information Processing Systems 30.

## 24. Known gaps and limitations
- Release finding: the parent Memory system is defined as specialized to "store and retrieve"; working memory maintains and manipulates, and its "storage" is active state rather than a trace. The fit holds only under a broad reading of storage.
- The Peterson and Peterson decay interval reflects interference as much as decay; graded moderate.
- Wanted link: Inverted-U modulation BCSO:0644 (Tier 2, M22) describes the catecholamine relation; it is a relation-like class with no fitting BCSOR to attach it, so it is named only here; the link goes to Modulatory signal BCSO:0633.
- CAM (S8) is cited for inattention as a delirium feature; the specific bedside working-memory items (months backwards) come from later CAM-based tools and should be cited to them.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
