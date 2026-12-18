---
id: BCSO:0688
label: Executive control
module: M23
parent: BCSO:0015
constraints: A38, A53
predicates: none
links:
  - BCSOR:121 BCSO:0668 | modulates: goal representations bias attentional selection toward goal-relevant input (top-down control)
  - BCSOR:111 BCSO:0692 | inhibits: executive control overrides habitual responses when the goal or outcome value has changed
  - BCSOR:018 BCSO:0715 | constrained by: goals and rules must be held in limited-capacity working memory to bias processing
  - BCSOR:088 BCSO:0266 | executive control serves a declared objective, held as a goal representation
  - BCSOR:111 BCSO:0343 | inhibited by: frontal injury (traumatic, vascular, degenerative) impairs executive control
---
# BCSO:0688 Executive control

## 1. Identity
ID BCSO:0688, label Executive control, module M23 Cognition & Learning, parent BCSO:0015 System process. Tier 2, RC-3.0 draft addition.
Definition: "A process by which goal representations bias perception, memory and action selection to achieve goals over habitual or prepotent responses."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A system process in which a goal representation acts on other processes (attention, memory, action selection). Parent System process fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs an active goal or rule, a competing habitual or prepotent response, and a bias of processing toward the goal that changes the outcome. Naming the ink colour of the word "RED" printed in green (Stroop), and a trauma leader who stops the team from chasing a dramatic limb wound to first control an occult pelvic bleed, are instances.
- Inhibitory control BCSO:0695: the subclass that suppresses prepotent responses or distractors; executive control also covers updating and shifting.
- Attention BCSO:0668: selection among inputs; executive control is one of its drivers.
- Working memory BCSO:0715: holds goals; executive control uses them to bias processing.
- Metacognitive monitoring BCSO:0674: evaluates the system's own processing and signals the need for control; executive control acts on that signal.
- Controller arbitration BCSO:0316: allocation between goal-directed and habitual controllers; executive control is the goal-directed side's bias.
- Controller BCSO:0031: an engineered or physiological controller of a regulated variable; executive control is a cognitive controller of processing.

## 4. Necessary conditions
- An active goal or rule representation. Without a goal there is nothing to bias toward.
- A competing default (habitual, prepotent or stimulus-driven response). Without competition, control is not demonstrable.
- A bias that changes processing or action toward the goal. A goal that does not alter behaviour shows no control.

## 5. Required attributes
- `agent_ref`, `goal_ref` (objective), `competing_response`, `task` and `time` (A02).
- `components_engaged` (inhibition, updating, shifting) and `measures` (Stroop interference, Trail Making B, task-switch cost).
- `load_and_state` (fatigue, sedation, delirium), `scale` (person, team, multi-agent system) (A53).

## 6. Connections
- is_a BCSO:0015 System process.
- modulates (BCSOR:121) BCSO:0668 Attention: top-down bias.
- inhibits (BCSOR:111) BCSO:0692 Habit: overriding habitual responses.
- constrained by (BCSOR:018) BCSO:0715 Working memory: capacity to hold goals.
- has objective (BCSOR:088) BCSO:0266 Objective: the goal served.
- inhibited by (BCSOR:111) BCSO:0343 Injury: frontal injury.
- Incoming: Inhibitory control BCSO:0695 is a subclass.

## 7. Domain profile bindings
Not warranted: executive control is a cognitive process; terminologies code test scores and dysexecutive disorders, which belong to assessment and condition classes.

## 8. Physiological exemplar
Naming the ink colour of an incongruent colour word is slower than naming a colour patch (Stroop interference), a classic measure of overriding a prepotent response [S1, high]. Executive functions show unity and diversity: inhibition, updating and shifting are correlated but separable latent factors [S2, high]. The prefrontal cortex is proposed to maintain goal and rule representations that bias processing in posterior and subcortical regions toward task-relevant pathways [S3, high]. Core executive functions develop through childhood and adolescence and decline with age [S4, high].

## 9. Failure and pathophysiology
Frontal injury and degeneration (traumatic brain injury, frontotemporal dementia) produce perseveration, distractibility and difficulty switching. Delirium includes disorganized thinking and inattention [S5, high]. Fatigue and sleep loss degrade control. In teams: a leader absorbed in a task loses overview (task fixation). Reasoning failure: interpreting a patient's failure to follow a plan as unwillingness when executive capacity is impaired. [authoring judgment]

## 10. Observables and measurement
Stroop interference [S1, high]; Trail Making Test part B minus part A [S6, high]; task-switch costs and latent-variable batteries [S2, high]; in teams, closed-loop communication and adherence to priorities. [authoring judgment]

## 11. Temporal behaviour
Engaged within hundreds of milliseconds when conflict is detected; sustained control declines with time on task. Developmental rise through adolescence and decline with ageing [S4, high]; acute impairment in delirium fluctuates over hours [S5, high].

## 12. Clinical reasoning use
Question: can this patient (or team) hold a goal and act on it against habits and distractions? It informs capacity, safety at discharge, medication self-management and team leadership design. Ignoring it equates intact knowledge or memory with ability to act on it. [S4, high] [authoring judgment]

## 13. Intervention and pharmacological evidence
- Working memory training improves performance on trained and closely related tasks, without convincing transfer to other executive or academic measures in meta-analysis [Evidence: RCT] [S7, high].
- Stimulants for attention-deficit/hyperactivity disorder are covered in Attention BCSO:0668 and Inhibitory control BCSO:0695. [authoring judgment]

## 14. Non-biological realization
A meta-controller or orchestrator that holds a task goal and biases or overrides subordinate modules (planners, retrievers, default policies), and supervisory attention-system architectures [S8, moderate]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Biased competition: activation of response pathway j, a_j = w_j·x + g·G_j, with goal input G_j and control gain g; response chosen by softmax over a_j. Control is needed when the habitual weight w_habit·x exceeds w_goal·x. Expected value of control: EVC(g) = E[outcome given g] − cost(g), choosing g to maximize it. Interference cost: Δt = RT_incongruent − RT_congruent. [authoring judgment]

## 16. Parameters and ranges
- Stroop interference cost | ΔRT_Stroop | task-specific, positive in healthy adults | ms | [S1, high]
- control gain in a biased-competition model | g | model-specific | dimensionless | [authoring judgment]

## 17. Computational realization
A `ControlPolicy` component: active goals with priority, competing defaults, override rules and logs of overrides. RT08 (planner) holds goals and priorities (A38). RT09 (assurance kernel) records and gates overrides of default policies. RT11 (monitor) flags goal neglect (an active goal not acted on within its horizon). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: objective and priority declarations required by goal-plurality rules (A38) are the inputs executive control acts on.

## 19. Executable check
Given an instance, verify a goal, a competing default and a measured bias. It refuses an executive-control claim with no competing response (no demonstrable control), refuses to infer intact control from intact knowledge, and returns UNKNOWN when load or sedation state was not recorded.

## 20. Falsifier
If inhibition, updating and shifting tasks were uncorrelated across large samples, the unity component of the class would be wrong; if prefrontal damage left Stroop interference, switching and goal maintenance unaffected across patients, the neural account would be wrong.

## 21. Competency questions
- Which goal is biasing processing, and against which default?
- Is executive control impaired (delirium, frontal injury, fatigue), and does that change what the patient can safely do?
- When was a default overridden, by whom and why?

## 22. Axiom bindings
- A38 Goal plurality: control presupposes declared goals and priorities when they conflict.
- A53 Scale binding: executive control of a person, a team and a multi-agent system are claims at different scales.

## 23. Source register
- S1: Stroop JR, 1935, Studies of interference in serial verbal reactions, Journal of Experimental Psychology 18(6):643 to 662.
- S2: Miyake A et al., 2000, The unity and diversity of executive functions and their contributions to complex "frontal lobe" tasks: a latent variable analysis, Cognitive Psychology 41(1):49 to 100.
- S3: Miller EK and Cohen JD, 2001, An integrative theory of prefrontal cortex function, Annual Review of Neuroscience 24:167 to 202.
- S4: Diamond A, 2013, Executive functions, Annual Review of Psychology 64:135 to 168.
- S5: Inouye SK et al., 1990, Clarifying confusion: the confusion assessment method, Annals of Internal Medicine 113(12):941 to 948.
- S6: Reitan RM, 1958, Validity of the Trail Making Test as an indicator of organic brain damage, Perceptual and Motor Skills 8(3):271 to 276.
- S7: Melby-Lervåg M and Hulme C, 2013, Is working memory training effective? A meta-analytic review, Developmental Psychology 49(2):270 to 291.
- S8: Norman DA and Shallice T, 1986, Attention to action: willed and automatic control of behavior, in Davidson RJ, Schwartz GE and Shapiro D (eds), Consciousness and Self-Regulation, volume 4, Plenum, pages 1 to 18.

## 24. Known gaps and limitations
- Wanted link (Tier 3): subclass BCSO:0721 Set shifting, Tier 3.
- Incoming feedback from Metacognitive monitoring BCSO:0674 (BCSOR:014) was wanted by that Tier 1 record; the lead adds it there.
- Relation wished: "biases / biased by" for a top-down influence that is neither modulation of gain nor causation; modulates (BCSOR:121) is the nearest.
- The inhibited-by link to Injury BCSO:0343 is broad; a frontal-specific class does not exist.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
