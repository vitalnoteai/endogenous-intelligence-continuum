---
id: BCSO:0701
label: Planning
module: M23
parent: BCSO:0015
constraints: A19, A39, A51
predicates: none
links:
  - BCSOR:026 BCSO:0671 | mediated by: candidate sequences are evaluated by simulating their consequences with an internal model
  - BCSOR:088 BCSO:0266 | planning evaluates simulated outcomes against a declared objective
  - BCSOR:108 BCSO:0231 | planning looks ahead over a declared decision horizon (search depth, prediction horizon)
  - BCSOR:025 BCSO:0143 | planning generates and ranks candidate intervention sequences before one is chosen
  - BCSOR:018 BCSO:0715 | constrained by: in people, working memory capacity limits how deep and wide a plan can be searched
---
# BCSO:0701 Planning

## 1. Identity
ID BCSO:0701, label Planning, module M23 Cognition & Learning, parent BCSO:0015 System process. Tier 2, RC-3.0 draft addition.
Definition: "A process that generates and evaluates candidate action sequences by simulating their consequences with an internal model before acting."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process of a focal agent. Parent System process fits. Its output is an information artifact (a plan, an intervention sequence), which is not the process. [authoring judgment]

## 3. Scope and distinctions
An instance needs an agent, an internal model used to simulate consequences, a set of candidate action sequences, an evaluation against an objective, a horizon, and completion before the action it selects. A rat at a choice point in a maze whose hippocampal place-cell sequences sweep ahead along paths to a remembered goal is one [S1, high]; a trauma team leader running "if we intubate now, then pressure falls; if we transfuse first, then..." before induction is another; model-predictive control computing a 30-minute pressor trajectory is a third [S2, high].
- Habit BCSO:0692 and model-free reinforcement learning BCSO:0678: action chosen from cached values without simulating consequences. Test: does the choice change immediately when the outcome is devalued or the environment changes, without new experience? Then planning [S3, high].
- Intervention sequence BCSO:0143 and Care plan BCSO:0193: stored artifacts; planning is the process that produces or revises them.
- Optimization process BCSO:0494: search for a maximizing alternative, with or without a model of consequences; planning is model-based and sequential.
- Executive control BCSO:0688: goal-directed biasing of processing; it supports planning but also covers inhibition and switching.

## 4. Necessary conditions
- An internal model that predicts consequences of actions. Without one there is lookup, not planning.
- More than one candidate sequence, generated and compared. One fixed sequence is execution of a protocol.
- Evaluation before acting. Trial and error in the world is learning, not planning.

## 5. Required attributes
- `agent_ref`, `model_ref` with version and validity limits (A39).
- `objective` (A51), `horizon`, `candidates[]` each with predicted trajectory and value.
- `selected_sequence`, `time_started`, `time_committed`, ordering and conditional steps (A19).

## 6. Connections
- is_a BCSO:0015 System process.
- mediated by (BCSOR:026) BCSO:0671 Internal model: simulation of consequences.
- has objective (BCSOR:088) BCSO:0266 Objective.
- has horizon (BCSOR:108) BCSO:0231 Decision horizon.
- contributes to (BCSOR:025) BCSO:0143 Intervention sequence: its output.
- constrained by (BCSOR:018) BCSO:0715 Working memory.

## 7. Domain profile bindings
Not warranted: planning is a cognitive and computational process with no clinical, device or laboratory terminology code of its own.

## 8. Physiological exemplar
Rats that showed latent learning in mazes behaved as if they had a "cognitive map" they could use to plan new routes [S4, high]. At goal-directed choice points, hippocampal place-cell sequences depict future paths to the remembered goal before the rat moves [S1, high]. In humans, a two-step choice task separates model-based (planning) from model-free influences; both are present, and striatal prediction-error signals reflect both [S5, high]. Arbitration between prefrontal model-based and striatal model-free control is proposed to follow their relative uncertainty [S3, high].

## 9. Failure and pathophysiology
Patients with left frontal lesions were impaired on the Tower of London, a planning task, despite normal performance on simpler tasks [S6, high]. Acute stress shifts human behaviour from goal-directed toward habitual control [S7, moderate]. Planning with a wrong model gives confident wrong plans; planning with too short a horizon misses delayed harms; people prune decision trees at large losses, missing better paths behind them [S8, moderate]. In clinical teams, plans made but not re-simulated after a change in state become stale [authoring judgment].

## 10. Observables and measurement
Tower of London or Tower of Hanoi (moves above minimum, planning time before first move) [S6, high]; two-step task indices of model-based control [S5, high]; hippocampal sequence decoding in animals [S1, high]. In machines and clinical systems: logged candidate plans, predicted trajectories and the selected plan. [authoring judgment]

## 11. Temporal behaviour
Hippocampal look-ahead sequences last a few hundred milliseconds [S1, moderate]. Human planning time grows with problem depth [S6, moderate]. MPC re-plans each control interval over a receding horizon [S2, high]. Plans age: their predictions lose validity as state drifts from the model's assumptions. [authoring judgment]

## 12. Clinical reasoning use
Question: before acting, which sequences were considered, what consequences were predicted, and over what horizon? It makes explicit the alternatives to an intervention sequence and the predictions that later reveal nonresponse. Ignoring it means acting from a habitual protocol when the state no longer matches the protocol's assumptions, or committing to a plan whose model has not been checked. [authoring judgment]

## 13. Intervention and pharmacological evidence
- L-DOPA increased the model-based contribution to choice compared with placebo in healthy volunteers [Evidence: mechanistic] [S9, moderate].
- Goal Management Training, a structured strategy for stating goals, splitting them into subgoals and checking, improved performance on everyday planning tasks in patients with brain injury in an early controlled study [Evidence: RCT] [S10, moderate].

## 14. Non-biological realization
Tree search (A*, Monte Carlo tree search combined with learned value and policy networks in AlphaGo) [S11, high] [S12, high]; model-predictive control [S2, high]; chain-of-thought or tool-based planning in language-model agents. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Choose a* = argmax over sequences a_{0:H−1} of Σ_{k=0}^{H−1} γ^k·R(ŝ_k, a_k) + γ^H·V(ŝ_H), with ŝ_{k+1} = f̂(ŝ_k, a_k) from the internal model [S2, high]. MPC executes a_0 only and re-solves at the next step (receding horizon) [S2, high]. Search cost grows as b^d for branching factor b and depth d; A* expands nodes in order of g(n) + h(n) with admissible heuristic h [S11, high].

## 16. Parameters and ranges
- planning horizon | H | form: number of steps or time span, declared per problem | steps | [S2, high]
- discount factor applied to simulated rewards | γ | 0 to 1 | dimensionless | [S2, moderate]
- search cost for exhaustive tree search | N_nodes | form: b^d | nodes | [S11, high]

## 17. Computational realization
A `PlanningEpisode`: agent, model reference and version, objective, horizon, candidates with predicted trajectories and values, selected plan, timestamps. RT08 (planner) creates it; RT05 (semantic validator) checks the model is within its declared validity limits for the current state (A39) and that the objective is declared (A51); RT06 (event-sourced state store) keeps the rejected candidates so the decision is reconstructable; RT11 (monitor) compares observed trajectories with the selected plan's predictions and triggers re-planning. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P017 ReassessmentRequired fires when observed response departs from the plan's predicted response, which is a cue to re-plan.

## 19. Executable check
Given an instance, verify a model reference, at least two candidates (or a declared reason only one is feasible), predictions for each, an objective and a horizon, and that the commit time precedes the first action. It refuses a plan whose model is outside its validity limits for the current state, refuses a plan with no declared objective, and refuses one whose "selected" sequence was not among the evaluated candidates.

## 20. Falsifier
If behaviour never changed after outcome devaluation or a new route without new experience, there would be no evidence of planning in that agent [S3, high]; if hippocampal look-ahead sequences did not relate to the subsequently chosen path, the neural account in field 8 would be wrong [S1, high].

## 21. Competency questions
- Which action sequences were considered, with which model and horizon, and why was this one chosen?
- Is the model used to plan valid for the current state?
- Was this action planned or habitual?

## 22. Axiom bindings
- A19 Sequence semantics: a plan is an ordered, possibly conditional sequence.
- A39 Model-error allowance: plans inherit the error of the model used to simulate them.
- A51 Decision objective explicitness: candidates are compared against a declared objective.

## 23. Source register
- S1: Pfeiffer BE and Foster DJ, 2013, Hippocampal place-cell sequences depict future paths to remembered goals, Nature 497(7447):74 to 79.
- S2: Camacho EF and Bordons C, 2007, Model Predictive Control, 2nd edition, Springer; edition and page to confirm.
- S3: Daw ND, Niv Y and Dayan P, 2005, Uncertainty-based competition between prefrontal and dorsolateral striatal systems for behavioral control, Nature Neuroscience 8(12):1704 to 1711.
- S4: Tolman EC, 1948, Cognitive maps in rats and men, Psychological Review 55(4):189 to 208.
- S5: Daw ND, Gershman SJ, Seymour B, Dayan P and Dolan RJ, 2011, Model-based influences on humans' choices and striatal prediction errors, Neuron 69(6):1204 to 1215.
- S6: Shallice T, 1982, Specific impairments of planning, Philosophical Transactions of the Royal Society of London B 298(1089):199 to 209.
- S7: Schwabe L and Wolf OT, 2009, Stress prompts habit behavior in humans, Journal of Neuroscience 29(22):7191 to 7198.
- S8: Huys QJM et al., 2012, Bonsai trees in your head: how the Pavlovian system sculpts goal-directed choices by pruning decision trees, PLoS Computational Biology 8(3):e1002410.
- S9: Wunderlich K, Smittenaar P and Dolan RJ, 2012, Dopamine enhances model-based over model-free choice behavior, Neuron 75(3):418 to 424.
- S10: Levine B et al., 2000, Rehabilitation of executive functioning: an experimental-clinical validation of Goal Management Training, Journal of the International Neuropsychological Society 6(3):299 to 312.
- S11: Hart PE, Nilsson NJ and Raphael B, 1968, A formal basis for the heuristic determination of minimum cost paths, IEEE Transactions on Systems Science and Cybernetics 4(2):100 to 107.
- S12: Silver D et al., 2016, Mastering the game of Go with deep neural networks and tree search, Nature 529(7587):484 to 489.

## 24. Known gaps and limitations
- Wanted relation: "produces / produced by" for a process and its information output (planning produces a plan); BCSOR:025 contributes to was used for Intervention sequence.
- Wanted class: Plan (the information artifact); Intervention sequence BCSO:0143 and Care plan BCSO:0193 cover only clinical plans.
- The arbitration between planning and habit (Controller arbitration BCSO:0316, Tier 2, M03) could be linked once that record exists; it is in scope but its definition was not checked against this use.
- The working-memory constraint on planning depth is stated for humans; it does not hold for machines in the same form.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
