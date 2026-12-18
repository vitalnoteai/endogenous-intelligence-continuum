---
id: BCSO:0389
label: Diagnostic reasoning mode
module: M08
parent: Process
constraints: A11, A39, A40
predicates: none
links:
  - BCSOR:002 BCSO:0172 | process of: the reasoning agent, human or machine
  - BCSOR:001 BCSO:0823 | has part: hypothesis generation, whose method distinguishes the modes
  - BCSOR:012 BCSO:0674 | controlled by: metacognitive monitoring that decides when to slow down or switch mode
  - BCSOR:034 BCSO:0115 | updates belief in: the differential, by recognition or by deductive testing
---
# BCSO:0389 Diagnostic reasoning mode

## 1. Identity
ID BCSO:0389, label Diagnostic reasoning mode, module M08 Diagnostic Reasoning, release parent Process (RC-3.0 draft, Tier 2).
Definition: "A process type of diagnostic inference characterized by how hypotheses are generated and evaluated, such as pattern recognition or hypothetico-deductive reasoning."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process type: each episode of diagnostic inference is an instance of one or more modes. Parent Process fits. The modes are descriptions of how inference runs, not separate brain systems. [authoring judgment]

## 3. Scope and distinctions
Instances: pattern recognition (fast match of the case to a stored schema); hypothetico-deductive reasoning (generate a few hypotheses early, then test them with targeted questions and tests); exhaustive data gathering (collect everything, then interpret; inefficient and rarely used by experts); rule-based or algorithmic reasoning (follow a protocol); Bayesian or probabilistic reasoning.
- Diagnostic revision BCSO:0132: the update step; any mode revises.
- Hypothesis generation BCSO:0823: one part of each mode.
- Cognitive bias BCSO:0385: a systematic distortion; it occurs in all modes, not only in fast ones.
- Evidence accumulation (BCSO:0687, Tier 2): a formal process for integrating noisy evidence to a bound; it models some modes but is not itself a clinical reasoning mode.
- Dual-process theory ("System 1" fast and intuitive, "System 2" slow and analytical) is one account of how modes relate; the class does not commit to it.

## 4. Necessary conditions
- A diagnostic inference episode by an agent.
- A characteristic way of generating hypotheses (recognition, early hypothesis, exhaustive collection, rule).
- A characteristic way of evaluating them. Two episodes that generate and evaluate in the same way are the same mode.

## 5. Required attributes
- `agent_ref`, `episode_ref`, `mode` (from a declared list), `switch_events[]` (time, from, to, trigger), `time_spent`, `hypotheses_generated` with times (A02), `confidence_at_closure`, `outcome` for later audit.

## 6. Connections
- is_a Process (release parent).
- process of (BCSOR:002) BCSO:0172 Agent.
- has part (BCSOR:001) BCSO:0823 Hypothesis generation.
- controlled by (BCSOR:012) BCSO:0674 Metacognitive monitoring.
- updates belief in (BCSOR:034) BCSO:0115 Differential set.
- Incoming: Condition schema BCSO:0386 participates in it (pattern recognition).

## 7. Domain profile bindings
Not warranted: reasoning modes are constructs of cognitive psychology and medical education with no clinical terminology codes.

## 8. Physiological exemplar
An experienced trauma clinician sees a pale, sweaty patient with a stab wound and a heart rate of 130 and recognizes haemorrhagic shock in seconds (pattern recognition), then checks it deliberately when the blood pressure is unexpectedly high and the patient takes a beta-blocker (switch to analytic testing). Classic studies of physicians found that hypotheses are generated very early in an encounter, from a few cues, and then tested (hypothetico-deductive) [S1, high]. A universal model describes intuitive and analytic modes with switching between them [S2, moderate]. [authoring judgment]

## 9. Failure and pathophysiology
The common claim is that fast pattern recognition causes most errors and slowing down prevents them. The evidence is contested. In controlled studies, residents told to go fast were not less accurate than those told to be careful, and faster responses were often more accurate, which suggests that errors track knowledge rather than mode [S3, moderate] [S4, moderate]. Reflective reasoning helped in specific conditions (difficult cases, induced availability bias) [S5, moderate]. Reviews conclude that dual-process accounts are useful descriptions but that "debias by switching to System 2" is not well supported [S6, moderate]. Within psychology, whether there are two distinct types of process is itself debated [S7, moderate].

## 10. Observables and measurement
Inferred from think-aloud protocols, response time, eye tracking and the timing of hypothesis generation; manipulated by instructions (speed versus accuracy) in vignette studies [S1, high] [S3, moderate]. In machine agents, observed directly: cached policy lookup versus explicit search, and the compute spent. [authoring judgment]

## 11. Temporal behaviour
Pattern recognition runs in seconds; hypothetico-deductive testing over minutes to days as results return. Switches happen on surprise, high stakes or conflict. [authoring judgment]

## 12. Clinical reasoning use
Question: how am I reasoning about this case, and should I change how? Useful as a prompt to check a fast impression when stakes are high or the case does not fit, and as a description for teaching. The error from ignoring it is to apply one mode everywhere; the error from over-believing it is to expect that deliberation alone fixes knowledge gaps [S6, moderate].

## 13. Intervention and pharmacological evidence
Instructional interventions (slow down, reflect, consider alternatives) have mixed RCT evidence: no general benefit from speed instructions, some benefit of structured reflection in difficult cases [Evidence: RCT] [S4, moderate] [S5, moderate]. No pharmacological intervention applies to the mode itself. [authoring judgment]

## 14. Non-biological realization
Fast amortized inference (a cached policy or a single forward pass) versus deliberate search or planning in an AI system, with meta-control that switches to search when confidence is low or stakes are high. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A mode is a pair (G, V) of a hypothesis generator G: x → H' ⊆ H and an evaluator V: (H', x, tests) → P(H' | E). Pattern recognition: G returns argmax similarity(x, schema) and V accepts above a threshold θ_fast; hypothetico-deductive: G returns a short list and V chooses tests by expected information gain. Meta-control chooses the mode m maximizing E[accuracy | m, x] − λ·cost(m). [authoring judgment]

## 16. Parameters and ranges
Not warranted: the modes have no class-level numeric constants that a source states; time and accuracy differ by agent, task and expertise and are reported study by study.

## 17. Computational realization
A `ReasoningMode` field on each inference episode in RT07 (reasoning engine), with mode switches logged. RT11 (monitor) triggers a switch to deliberate search when confidence is low, a red flag is present or the case conflicts with the matched schema; RT12 (provenance and replay) keeps the mode trace for audit. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0389 in its source basis; the mode describes how inference runs, while predicates take its outputs.

## 19. Executable check
`check_mode_trace(episode)` requires the mode and switch events. It refuses closure of a high-consequence episode run only in fast mode when a declared conflict trigger (red flag, schema mismatch, low confidence) fired without a switch or a recorded reason.

## 20. Falsifier
If episodes classified as pattern recognition and as hypothetico-deductive reasoning did not differ in hypothesis-generation timing, number of hypotheses or test selection, the distinction between modes would not describe real differences in process.

## 21. Competency questions
- Which mode produced this diagnosis, and were there switches?
- Did a conflict trigger fire, and did the agent switch mode?
- For this agent and task, how does accuracy vary by mode and time spent?

## 22. Axiom bindings
- A11 Differential preservation: fast closure must still leave the differential representable.
- A39 Model-error allowance: each mode has its own error profile.
- A40 Falsifiability: claims that one mode is safer must face comparative tests (field 9).

## 23. Source register
- S1: Elstein AS, Shulman LS and Sprafka SA, 1978, Medical Problem Solving: An Analysis of Clinical Reasoning, Harvard University Press, Cambridge MA; page to confirm.
- S2: Croskerry P, 2009, A universal model of diagnostic reasoning, Academic Medicine 84(8):1022 to 1028.
- S3: Sherbino J et al., 2012, The relationship between response time and diagnostic accuracy, Academic Medicine 87(6):785 to 791.
- S4: Norman G et al., 2014, The etiology of diagnostic errors: a controlled trial of system 1 versus system 2 reasoning, Academic Medicine 89(2):277 to 284.
- S5: Mamede S et al., 2010, Effect of availability bias and reflective reasoning on diagnostic accuracy among internal medicine residents, JAMA 304(11):1198 to 1203.
- S6: Norman GR, Monteiro SD, Sherbino J, Ilgen JS, Schmidt HG and Mamede S, 2017, The causes of errors in clinical reasoning: cognitive biases, knowledge deficits, and dual process thinking, Academic Medicine 92(1):23 to 30.
- S7: Evans JStBT and Stanovich KE, 2013, Dual-process theories of higher cognition: advancing the debate, Perspectives on Psychological Science 8(3):223 to 241.

## 24. Known gaps and limitations
Release finding: the release row's why_needed says dual-process theory "determines speed, error profile and when to slow down"; that is stronger than the evidence (field 9). The record keeps the class as a descriptive process type and does not assert that fast modes are more error-prone. The parent is the upper-level label Process, not a BCSO class; the nearest BCSO classes (Process BCSO:0014, System process BCSO:0015) were not used by the release. Controlled by BCSOR:012 to Metacognitive monitoring BCSO:0674 states the meta-control claim, which is itself a model, not an established mechanism.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
