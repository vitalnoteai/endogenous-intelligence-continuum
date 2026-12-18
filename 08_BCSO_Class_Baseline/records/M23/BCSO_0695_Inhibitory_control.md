---
id: BCSO:0695
label: Inhibitory control
module: M23
parent: BCSO:0688
constraints: A12, A32
predicates: none
links:
  - BCSOR:111 BCSO:0033 | inhibits: inhibitory control cancels a prepared or initiated action (stopping)
  - BCSOR:102 BCSO:0099 | indicated by: stop-signal reaction time and go/no-go commission errors are the standard indicators
  - BCSOR:121 BCSO:0633 | modulated by: noradrenergic signalling modulates response inhibition (atomoxetine shortens stop-signal reaction time)
  - BCSOR:111 BCSO:0348 | inhibited by: frontotemporal degeneration produces early behavioural disinhibition
  - BCSOR:064 BCSO:0183 | maps to: an action veto or safety filter that blocks a default output unless conditions are met is the artifact counterpart (heuristic)
---
# BCSO:0695 Inhibitory control

## 1. Identity
ID BCSO:0695, label Inhibitory control, module M23 Cognition & Learning, parent BCSO:0688 Executive control. Tier 2, RC-3.0 draft addition.
Definition: "An executive process that suppresses prepotent responses, distractors or irrelevant memories."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, a subclass of Executive control. Parent fits. The definition joins response inhibition, interference (distractor) control and memory suppression, which are correlated but separable. [authoring judgment]

## 3. Scope and distinctions
An instance needs a prepotent response, distractor or memory, a goal that requires suppressing it, and evidence that it was suppressed. Stopping a reach when a stop signal appears, withholding a response on no-go trials, and a clinician who stops a reflex order for fluid bolus when told the patient is in cardiogenic, not haemorrhagic, shock are instances.
- Executive control BCSO:0688: the parent; it also covers updating and shifting.
- Habit BCSO:0692: a prepotent response that inhibitory control may suppress.
- Inhibitory associations in Extinction BCSO:0690: learned inhibition of a conditioned response, not an executive act.
- Neural inhibition (GABAergic transmission): a cellular mechanism; inhibitory control is a cognitive process that uses it among others.
- Permission gate BCSO:0183: an engineered veto (mapped).

## 4. Necessary conditions
- A prepotent response, distractor or memory that would otherwise be expressed.
- A goal or signal requiring suppression.
- Suppression shown in behaviour or measures (cancelled action, reduced interference).

## 5. Required attributes
- `agent_ref`, `task` (stop-signal, go/no-go, flanker, Stroop, think/no-think), `time` (A02).
- `inhibition_type` (response, interference, memory), `measure` (SSRT, commission errors, interference cost).
- `state_and_drugs` (fatigue, intoxication, medication), `confounders` (motor slowing).

## 6. Connections
- is_a BCSO:0688 Executive control.
- inhibits (BCSOR:111) BCSO:0033 Control action: stopping.
- indicated by (BCSOR:102) BCSO:0099 Indicator: SSRT and commission errors.
- modulated by (BCSOR:121) BCSO:0633 Modulatory signal: noradrenaline.
- inhibited by (BCSOR:111) BCSO:0348 Degeneration: frontotemporal dementia.
- maps to (BCSOR:064) BCSO:0183 Permission gate: veto.

## 7. Domain profile bindings
Not warranted: inhibitory control is a cognitive process; terminologies code disorders (ADHD, disinhibition syndromes) and test scores, not the process.

## 8. Physiological exemplar
The race model treats stopping as a race between independent go and stop processes, which allows the latency of the unobservable stop process (stop-signal reaction time) to be estimated [S1, high]; a consensus guide sets methods for the stop-signal task [S2, high]. Right inferior frontal cortex and its connections to the basal ganglia are implicated in stopping [S3, high]. A single dose of the noradrenaline reuptake inhibitor atomoxetine shortened stop-signal reaction time in healthy volunteers, while the serotonin reuptake inhibitor citalopram did not [S4, high].

## 9. Failure and pathophysiology
Attention-deficit/hyperactivity disorder is associated with longer stop-signal reaction times in meta-analysis [S5, moderate]. Early behavioural disinhibition is a core diagnostic feature of behavioural-variant frontotemporal dementia [S6, high]. Alcohol, fatigue and acute brain injury impair inhibition. Reasoning failure: interpreting impulsive behaviour as wilful when inhibitory capacity is impaired, or treating slowed responding as better inhibition. [authoring judgment]

## 10. Observables and measurement
Stop-signal reaction time estimated by the integration method, typically around 200 to 250 ms in healthy adults [S2, moderate]; go/no-go commission errors; Stroop and flanker interference costs; informant behaviour rating scales for disinhibition [S6, high].

## 11. Temporal behaviour
Stopping completes within a few hundred milliseconds of the stop signal [S1, high]. Inhibitory control develops through childhood and adolescence and declines in older age; it is impaired acutely by drugs and fatigue. [authoring judgment]

## 12. Clinical reasoning use
Question: can this person withhold or stop a prepotent response when required? It informs risk assessment (falls from impulsive standing, self-harm, driving), diagnosis of ADHD and frontotemporal dementia, and design of safety checks for clinicians under pressure (pause points before irreversible actions). Ignoring it relies on instruction where inhibitory capacity is absent. [S6, high] [authoring judgment]

## 13. Intervention and pharmacological evidence
- Atomoxetine improved response inhibition (shorter SSRT) in healthy volunteers after a single dose [Evidence: RCT] [S4, high].
- Stimulant and non-stimulant medications are effective for core ADHD symptoms, including impulsivity [Evidence: guideline] [S7, high].

## 14. Non-biological realization
Action vetoes, safety filters that suppress a default model output, circuit breakers, and "hard stop" alerts that block an order until conditions are met. Mapping kind: functional (a default response is suppressed by a control process); TM0. Engineered vetoes are deterministic and auditable, unlike human inhibition. [authoring judgment]

## 15. Mathematical representation
Independent race: on a stop trial with delay SSD, the response is stopped if T_stop + SSD < T_go, with T_go ~ go RT distribution; SSRT estimated as the go RT at quantile P(respond given stop signal) minus mean SSD (integration method) [S1, high] [S2, high]. Inhibition function: P(respond given SSD) rising with SSD. [authoring judgment]

## 16. Parameters and ranges
- stop-signal reaction time in healthy young adults | SSRT | about 200 to 250 | ms | [S2, moderate]
- probability of responding on stop trials targeted by a staircase design | p_respond_stop | about 0.5 | dimensionless | [S2, high]

## 17. Computational realization
A `Veto` component: guarded action, stop conditions, override authority and logs. RT09 (assurance kernel) implements vetoes on high-consequence actions (A32). RT05 (semantic validator) refuses an executable action when an active veto condition holds. In assessment data, an `InhibitionTest` records task, SSRT and conditions. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: permission and contraindication predicates are the engineered veto that does what human inhibitory control does unreliably.

## 19. Executable check
Given an instance, verify task, measure and conditions. It refuses an SSRT estimate when stop trials violate the race-model assumption (responses on failed stops slower than go responses), refuses to infer good inhibition from slow responding alone, and returns UNKNOWN when medication or intoxication state is unrecorded.

## 20. Falsifier
If stop-signal performance were not predicted by the race model (failed-stop responses slower than go responses across studies), SSRT as an indicator would be invalid; if atomoxetine and placebo did not differ on SSRT in replications, the noradrenergic modulation link would be weakened.

## 21. Competency questions
- Can this person stop a prepared response, and how fast?
- Is disinhibition new (suggesting delirium, injury or degeneration) or longstanding?
- Which high-consequence actions in our system have a veto?

## 22. Axiom bindings
- A12 Uncertainty explicitness: a missing or confounded inhibition measure must stay unknown, not "normal".
- A32 Safety priority: engineered vetoes on unsafe actions dominate performance, the governed counterpart of inhibitory control.

## 23. Source register
- S1: Logan GD and Cowan WB, 1984, On the ability to inhibit thought and action: a theory of an act of control, Psychological Review 91(3):295 to 327.
- S2: Verbruggen F et al., 2019, A consensus guide to capturing the ability to inhibit actions and impulsive behaviors in the stop-signal task, eLife 8:e46323.
- S3: Aron AR, Robbins TW and Poldrack RA, 2014, Inhibition and the right inferior frontal cortex: one decade on, Trends in Cognitive Sciences 18(4):177 to 185.
- S4: Chamberlain SR et al., 2006, Neurochemical modulation of response inhibition and probabilistic learning in humans, Science 311(5762):861 to 863.
- S5: Lijffijt M, Kenemans JL, Verbaten MN and van Engeland H, 2005, A meta-analytic review of stopping performance in attention-deficit/hyperactivity disorder: deficient inhibitory motor control?, Journal of Abnormal Psychology 114(2):216 to 222.
- S6: Rascovsky K et al., 2011, Sensitivity of revised diagnostic criteria for the behavioural variant of frontotemporal dementia, Brain 134(9):2456 to 2477.
- S7: National Institute for Health and Care Excellence, 2018 (updated 2019), Attention deficit hyperactivity disorder: diagnosis and management, NICE guideline NG87.

## 24. Known gaps and limitations
- Release finding: the definition bundles response inhibition, interference control and memory suppression; their correlations are modest and memory suppression (think/no-think) is contested. Profiles may need separate subclasses.
- The typical SSRT range is stated from the consensus literature at moderate grade; values depend on estimation method.
- Relation wished: "vetoes / vetoed by" between a control process and the action it blocks; inhibits (BCSOR:111) is the nearest.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
