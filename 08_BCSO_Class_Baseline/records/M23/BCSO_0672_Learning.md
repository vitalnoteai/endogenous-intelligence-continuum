---
id: BCSO:0672
label: Learning
module: M23
parent: BCSO:0064
constraints: A02, A33, A35
predicates: none
links:
  - BCSOR:026 BCSO:0677 | mediated by: in error-driven and reinforcement learning the change is driven by a prediction error signal
  - BCSOR:121 BCSO:0632 | modulated by: the size of the change per unit error is set by learning-rate modulation (uncertainty, volatility, neuromodulators)
  - BCSOR:024 BCSO:0673 | learning produces a persistent memory trace in its substrate (the trace is defined as the product of learning)
  - BCSOR:025 BCSO:0075 | learned change can be harmful (maladaptive habits, conditioned fear, chronic pain sensitization)
  - BCSOR:003 BCSO:0038 | learning is the parameter- or model-update component of an adaptive controller
  - BCSOR:064 BCSO:0813 | maps to: in a knowledge system, learning maps to knowledge update of explicit claims (heuristic)
---
# BCSO:0672 Learning

## 1. Identity
ID BCSO:0672, label Learning, module M23 Cognition & Learning, parent BCSO:0064 Adaptation. Tier 1, RC-3.0 draft addition.
Definition: "A process by which experience produces a lasting change in a system's representations, parameters or policy that alters its future performance."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process with an input (experience), a lasting product (changed representations, parameters or policy; see Memory trace BCSO:0673) and a consequence (altered future performance). The parent Adaptation is defined as change that "improves fit", while this class's own justification says learned change can be harmful or neutral; the parent is therefore too narrow (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance needs a system, an experience, a change in representations, parameters or policy that outlasts the experience, and a change in later performance attributable to it. A resident who, after reviewing a missed splenic haemorrhage, thereafter treats "normal blood pressure with a heart rate of 110 after trauma" as possible compensated shock is one; a sepsis model retrained on a new year's data is another.
- Adaptation BCSO:0064: change that improves fit; learning may worsen fit (field 24). Test: is the change driven by experience and is improvement required? Learning requires experience but not improvement.
- Plasticity BCSO:0675: the disposition to change; learning is one realization of it.
- Reinforcement learning BCSO:0678: the subclass driven by evaluative feedback.
- Desensitization BCSO:0328 and Sensitization BCSO:0330: exposure-driven changes in responsiveness of a receiver; they count as (non-associative) learning only when the change is in the system's representations or policy rather than receptor availability. Test: is the change reversed by receptor recovery alone?
- Knowledge update BCSO:0813: revision of explicit claims in a knowledge base; the artifact-level counterpart (mapped).
- Short-term change in state (fatigue, drug effect while present) is not learning: it does not outlast the cause.

## 4. Necessary conditions
- Experience: input from the environment or the system's own activity. Change from development or injury alone is not learning.
- A lasting change in representations, parameters or policy. Transient state change does not count.
- Altered future performance attributable to the change. A change with no behavioural or functional consequence is not detectable as learning.

## 5. Required attributes
- `learner_ref`, `experience_ref` (data, cases, trials) with time interval (A02).
- `changed_component` (representation, parameter set, policy) with before and after versions (A35).
- `update_rule` and learning rate; `performance_measure` before and after; `retention_interval`.

## 6. Connections
- is_a BCSO:0064 Adaptation (parent too narrow; field 24).
- mediated by (BCSOR:026) BCSO:0677 Prediction error: the teaching signal of error-driven learning.
- modulated by (BCSOR:121) BCSO:0632 Learning-rate modulation: acetylcholine and noradrenaline are proposed to set learning rate by uncertainty.
- causes (BCSOR:024) BCSO:0673 Memory trace: the lasting product.
- contributes to (BCSOR:025) BCSO:0075 Maladaptation: learned harmful change.
- participates in (BCSOR:003) BCSO:0038 Adaptive control: learning updates the controller's model or parameters.
- maps to (BCSOR:064) BCSO:0813 Knowledge update: artifact counterpart in a knowledge system.
- Incoming: Credit assignment BCSO:0669 is part of learning; Plasticity BCSO:0675 is realized in it; Reinforcement learning BCSO:0678 is a subclass; Generalization BCSO:0670 is a quality of its product.

## 7. Domain profile bindings
Not warranted: learning is a domain-neutral process; no clinical terminology code identifies the process rather than its disorders.

## 8. Physiological exemplar
Brief high-frequency stimulation of the perforant path produced long-lasting potentiation of dentate synaptic transmission, the first demonstration of long-term potentiation [S1, high], a cellular realization of Hebb's postulate that co-active cells strengthen their connection [S2, high]. In Aplysia, short-term sensitization involves covalent modification of existing proteins and long-term sensitization requires gene expression and new synapse growth [S3, high]. Clinical exemplar: after a missed haemorrhage, a clinician's future triage changes only if the outcome is fed back and attributed; expertise develops reliably in environments with valid cues and timely feedback [S4, moderate].

## 9. Failure and pathophysiology
Failure to learn: amnesia, benzodiazepine-induced anterograde amnesia [S5, high], learning environments without outcome feedback (emergency clinicians rarely learn what happened to discharged patients) [S4, moderate]. Wrong learning: maladaptive associations (conditioned fear, drug cues), superstitious learning from chance outcomes. In artificial systems: catastrophic forgetting, where training on a new task erases performance on an old one [S6, high]. Reasoning failure: an online-learning model changing silently in deployment so that its validated version no longer exists (A33, A35). [authoring judgment]

## 10. Observables and measurement
Performance before and after experience on a defined task, with a retention interval to show the change lasts; learning curves; in synapses, the size and duration of potentiation [S1, high]; in clinicians, audited practice indicators before and after feedback [S7, high]; in models, held-out loss and versioned weights. [authoring judgment]

## 11. Temporal behaviour
Encoding during experience (milliseconds to minutes), early labile phase, then stabilization over hours (protein-synthesis-dependent) [S3, high]. Clinical learning accumulates over cases and years; without reinforcement and use it decays. Online learning in software can change parameters every sample; batch retraining changes them at release intervals. [authoring judgment]

## 12. Clinical reasoning use
Question: has this clinician, team or model actually changed after the experience, and in the right direction? Ignoring it assumes that review meetings, alerts or retraining produce learning; they do so only with feedback, attribution and a lasting change in practice. [S4, moderate] [S7, high]

## 13. Intervention and pharmacological evidence
- Audit and feedback to health professionals produces small to moderate improvements in practice, with a median absolute improvement in compliance of 4.3 percent across trials and larger effects when baseline performance is low and feedback is repeated [Evidence: RCT] [S7, high].
- Midazolam produces anterograde amnesia, impairing learning of events during its effect; this is a labelled effect used deliberately in procedural sedation [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
Training, fine-tuning, in-context and online learning in machine learning systems; updating a clinical decision rule after audit. Mapping kind: functional (the same class definition is met by parameter change from data); TM0. Correspondence between specific learning rules in brains and in artificial networks (for example backpropagation) is contested (see BCSO:0669). [authoring judgment]

## 15. Mathematical representation
General: θ_{t+1} = θ_t + η_t·u(θ_t, e_t), with experience e_t, update u and rate η_t; lasting means θ_{t+Δ} ≠ θ_t for retention Δ beyond the experience; learning is demonstrated if J(θ_{t+Δ}) ≠ J(θ_t) on a performance measure J. Rescorla-Wagner: ΔV_X = α_X·β·(λ − Σ_i V_i), with λ the asymptote supported by the outcome [S8, high]. Hebbian: Δw_ij = η·x_i·y_j; Oja's normalized form Δw = η·y·(x − y·w) [S9, high]. Delta (error-driven) rule: Δw = η·(t − y)·x [S9, high].

## 16. Parameters and ranges
- Rescorla-Wagner stimulus salience and outcome learning-rate parameters | α, β | 0 to 1 | dimensionless | [S8, high]
- median absolute improvement in practice from audit and feedback | ΔRD_AF | 4.3 (IQR 0.5 to 16) | percentage points | [S7, high]
- learning rate of gradient-based training | η | typically 1e-5 to 1e-1 | parameter units per gradient unit | [authoring judgment]

## 17. Computational realization
A `LearningEvent`: learner, experience batch, changed component with version before and after, rule, performance before and after. RT06 (event-sourced state store) records every parameter or policy change as an event, so a model's version at any decision can be reconstructed (A35). RT09 (assurance kernel) blocks deployment of a learned change to a governed model without validation and authorization (A33). RT12 replays decisions against the version in force at the time. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P014 VersionClosed requires the model version material to a decision to be resolvable; every learning event that changes a deployed model creates a new version that P014 must resolve.

## 19. Executable check
Given an instance, verify experience, changed component with before and after versions, and a retention interval. It refuses a claim of learning without a retention interval (transient change), refuses an undocumented parameter change in a governed model, and returns UNKNOWN when performance was not measured after the change.

## 20. Falsifier
If, for a clinician or model, documented experience and feedback were followed by no lasting change in measured performance across repeated trials, a learning claim for that system would be false; if blocking protein synthesis did not impair long-term but spare short-term retention in animal models, the record's account of stabilization would be wrong.

## 21. Competency questions
- What changed, when, from what experience, and is the change still present?
- Did performance change in the intended direction after the experience?
- Which version of the learned model was in force at the time of this decision?

## 22. Axiom bindings
- A02 State-time binding: before and after states of the learner are time-indexed.
- A33 No hidden semantic mutation: learning must not silently change an authoritative model.
- A35 Version provenance: learned parameter versions used in a decision must be identifiable later.

## 23. Source register
- S1: Bliss TVP and Lomo T, 1973, Long-lasting potentiation of synaptic transmission in the dentate area of the anaesthetized rabbit following stimulation of the perforant path, Journal of Physiology 232(2):331 to 356.
- S2: Hebb DO, 1949, The Organization of Behavior: A Neuropsychological Theory, Wiley, New York.
- S3: Kandel ER, 2001, The molecular biology of memory storage: a dialogue between genes and synapses, Science 294(5544):1030 to 1038.
- S4: Kahneman D and Klein G, 2009, Conditions for intuitive expertise: a failure to disagree, American Psychologist 64(6):515 to 526.
- S5: Midazolam injection, US prescribing information (FDA label, DailyMed), sections on clinical pharmacology and indications for sedation and amnesia; version to confirm.
- S6: Kirkpatrick J et al., 2017, Overcoming catastrophic forgetting in neural networks, Proceedings of the National Academy of Sciences 114(13):3521 to 3526.
- S7: Ivers N et al., 2012, Audit and feedback: effects on professional practice and healthcare outcomes, Cochrane Database of Systematic Reviews (6):CD000259.
- S8: Rescorla RA and Wagner AR, 1972, A theory of Pavlovian conditioning: variations in the effectiveness of reinforcement and nonreinforcement, in Black AH and Prokasy WF (eds), Classical Conditioning II: Current Research and Theory, Appleton-Century-Crofts, pages 64 to 99.
- S9: Dayan P and Abbott LF, 2001, Theoretical Neuroscience: Computational and Mathematical Modeling of Neural Systems, MIT Press; chapter on plasticity and learning (page to confirm).

## 24. Known gaps and limitations
- Release finding: parent BCSO:0064 Adaptation is defined as change that "improves fit", but the class's why_needed states learning is distinct from adaptation because learned change can be harmful or neutral. The parent contradicts the stated reason; Process or System process would be a consistent parent.
- Wanted links (Tier 2): BCSOR:059 BCSO:0702 Plasticity rule, BCSOR:044 BCSO:0684 Encoding and BCSO:0683 Consolidation (lifecycle order), BCSOR:118 BCSO:0712 Unsupervised learning, Tier 2.
- Relations wished: "updates / updated by" (learning to parameter) and "produces / produced by" without the causal burden of BCSOR:024.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
