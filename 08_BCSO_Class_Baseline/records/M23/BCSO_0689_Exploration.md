---
id: BCSO:0689
label: Exploration
module: M23
parent: BCSO:0033
constraints: A12, A32
predicates: none
links:
  - BCSOR:001 BCSO:0678 | part of: exploration is the information-seeking component of reinforcement learning, balanced against exploitation
  - BCSOR:046 BCSO:0131 | an exploratory action is expected to produce information gain about uncertain options
  - BCSOR:040 BCSO:0275 | justified by: exploration is worth its immediate cost when the value of the information exceeds it
  - BCSOR:027 BCSO:0104 | moderated by: directed exploration is aimed at options whose value is most uncertain
  - BCSOR:018 BCSO:0181 | constrained by: in a governed system, exploration must not violate safety invariants (safe exploration)
  - BCSOR:121 BCSO:0633 | modulated by: noradrenergic tone from the locus coeruleus is proposed to shift the balance toward exploration
  - BCSOR:064 BCSO:0137 | maps to: a diagnostic intervention done to reduce uncertainty rather than to treat is the clinical counterpart (heuristic)
---
# BCSO:0689 Exploration

## 1. Identity
ID BCSO:0689, label Exploration, module M23 Cognition & Learning, parent BCSO:0033 Control action. Tier 2, RC-3.0 draft addition.
Definition: "Action selection aimed at acquiring information or reducing uncertainty rather than exploiting current value estimates."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A kind of action selection (a process), placed under Control action. The parent fits when exploration acts on a system to learn about it; it fits less well when exploration is purely observational (looking, sampling). [authoring judgment]

## 3. Scope and distinctions
An instance needs a choice among options with uncertain values, an action chosen at least partly for its information rather than its current estimated value, and a learner that updates on the result. Trying a rarely chosen slot machine, a forager leaving a known patch, and a clinician giving a fluid challenge to learn whether a patient is preload-responsive are instances.
- Exploration-exploitation balance BCSO:0489: a quality of a policy (how much it explores); exploration is the action.
- Diagnostic intervention BCSO:0137: an intervention done to generate discriminating evidence; the clinical counterpart (mapped).
- Information gain BCSO:0131 and Value of information BCSO:0275: the expected result and the justification; exploration is the act.
- Random error: an action that is non-greedy by mistake is not exploration unless chosen for information (random exploration by design counts).

## 4. Necessary conditions
- Uncertainty about option values. With known values there is nothing to learn.
- Selection not maximizing current estimated value, chosen for information (directed) or by designed randomness (random exploration).
- A learner that uses the result. Information never used is wasted action, not exploration in the learning sense.

## 5. Required attributes
- `agent_ref`, `options[]` with value estimates and uncertainties, `chosen_option`, `time` (A02).
- `exploration_type` (directed, random), `expected_information_gain`, `immediate_cost` (value forgone).
- `safety_constraints` that bound the permitted actions (A32), `update` made after the result.

## 6. Connections
- is_a BCSO:0033 Control action.
- part of (BCSOR:001) BCSO:0678 Reinforcement learning: its information-seeking component.
- expected to produce (BCSOR:046) BCSO:0131 Information gain.
- justified by (BCSOR:040) BCSO:0275 Value of information.
- moderated by (BCSOR:027) BCSO:0104 Uncertainty: directed exploration targets uncertain options.
- constrained by (BCSOR:018) BCSO:0181 Safety invariant: safe exploration.
- modulated by (BCSOR:121) BCSO:0633 Modulatory signal: noradrenergic tone (hypothesis).
- maps to (BCSOR:064) BCSO:0137 Diagnostic intervention: clinical counterpart.

## 7. Domain profile bindings
Not warranted: exploration is a domain-neutral action-selection category with no clinical terminology or laboratory code.

## 8. Physiological exemplar
In a four-armed bandit task, human choices were best fit by a softmax rule, and exploratory choices engaged frontopolar cortex and intraparietal sulcus [S1, high]. Humans use both directed exploration (choosing more uncertain options) and random exploration (more decision noise) when more future choices remain, so the information can be used [S2, high]. The adaptive gain theory proposes that phasic locus coeruleus firing supports exploitation and elevated tonic firing supports disengagement and exploration [S3, moderate]. Clinical exemplar: a fluid challenge in a hypotensive trauma patient is partly exploratory, chosen to learn whether cardiac output responds before committing to more fluid or blood. [authoring judgment]

## 9. Failure and pathophysiology
Too little exploration: perseveration on a first option, missing better ones; proposed in anhedonia and depression (not sourced here) [authoring judgment]. Too much: erratic switching, proposed in some impulsivity states. In clinicians: premature closure (no further exploration of the differential) or excessive testing. In artificial agents: unsafe exploration of actions with irreversible consequences (A32). [authoring judgment]

## 10. Observables and measurement
Choice data in bandit tasks fitted with models that separate directed (uncertainty bonus) and random (softmax temperature) exploration [S2, high]; pupil diameter as an indirect index of locus coeruleus tone [S3, moderate]; in clinical audit, testing patterns relative to pre-test uncertainty. [authoring judgment]

## 11. Temporal behaviour
Exploration is most valuable early and when the horizon is long; it should decline as uncertainty falls or as the remaining horizon shortens [S2, high] [S4, high]. In non-stationary environments, exploration must recur. [authoring judgment]

## 12. Clinical reasoning use
Question: is it worth acting to learn rather than acting on the current best estimate? It frames diagnostic tests, therapeutic trials and fluid challenges as information-seeking actions whose value depends on uncertainty and on whether the result will change management. Ignoring it either stops exploring too early (premature closure) or tests without decision value. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no intervention with clinical evidence targets exploration as such; manipulations of noradrenergic and dopaminergic tone in laboratory studies have inconsistent effects on exploration.

## 14. Non-biological realization
Epsilon-greedy and softmax action selection, upper-confidence-bound algorithms [S5, high], Thompson sampling and curiosity-driven intrinsic rewards [S4, high]; adaptive clinical trial designs that allocate patients partly to learn. Mapping kind: functional; TM0. In a governed system, exploration runs inside safety constraints (A32). [authoring judgment]

## 15. Mathematical representation
Softmax: P(a) = exp(Q(a)/τ)/Σ_b exp(Q(b)/τ), with temperature τ controlling random exploration [S4, high]. UCB1: choose argmax_a [Q̂(a) + c·sqrt(2·ln n / n_a)], where n_a is the count of a and n the total [S5, high]. Epsilon-greedy: random action with probability ε. Value of exploration = expected value of information minus immediate value forgone. [authoring judgment]

## 16. Parameters and ranges
- probability of a random action in epsilon-greedy selection | ε | 0 to 1, commonly 0.01 to 0.1 | dimensionless | [S4, moderate]
- softmax temperature | τ | above 0, task-specific | value units | [S4, high]
- UCB exploration coefficient | c | about 1 in UCB1 | dimensionless | [S5, high]

## 17. Computational realization
An `ExploratoryAction` record: options with estimates and uncertainty, chosen action, expected information gain, cost, constraints checked. RT08 (planner) computes value of information. RT09 (assurance kernel) restricts exploration to actions that satisfy safety invariants (A32). RT11 (monitor) checks that the information gained was used in a later update. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: safety and permission predicates gate exploratory actions exactly as they gate exploitative ones.

## 19. Executable check
Given an instance, verify options with uncertainty, a chosen action that is not the current best estimate, and a declared information goal. It refuses an exploratory action that violates a safety invariant, refuses to label a non-greedy action exploration when no uncertainty was represented, and returns UNKNOWN when no later update used the result.

## 20. Falsifier
If people explored as much with one remaining choice as with many, the horizon dependence and the information-seeking account of the class would be wrong for humans; if choices of uncertain options were fully explained by value noise without any uncertainty term, directed exploration would be unsupported.

## 21. Competency questions
- Is this action taken to learn, and what uncertainty does it address?
- Will the result change what is done next?
- Does the exploratory action stay within safety constraints?

## 22. Axiom bindings
- A12 Uncertainty explicitness: exploration requires the uncertainty it targets to be represented.
- A32 Safety priority: safety invariants dominate the value of information.

## 23. Source register
- S1: Daw ND, O'Doherty JP, Dayan P, Seymour B and Dolan RJ, 2006, Cortical substrates for exploratory decisions in humans, Nature 441(7095):876 to 879.
- S2: Wilson RC, Geana A, White JM, Ludvig EA and Cohen JD, 2014, Humans use directed and random exploration to solve the explore-exploit dilemma, Journal of Experimental Psychology: General 143(6):2074 to 2081.
- S3: Aston-Jones G and Cohen JD, 2005, An integrative theory of locus coeruleus-norepinephrine function: adaptive gain and optimal performance, Annual Review of Neuroscience 28:403 to 450.
- S4: Sutton RS and Barto AG, 2018, Reinforcement Learning: An Introduction, 2nd edition, MIT Press; chapters on multi-armed bandits and exploration (pages to confirm).
- S5: Auer P, Cesa-Bianchi N and Fischer P, 2002, Finite-time analysis of the multiarmed bandit problem, Machine Learning 47(2-3):235 to 256.

## 24. Known gaps and limitations
- Release finding: the parent Control action is defined by influence on a regulated variable or trajectory, while exploration is defined by its epistemic aim; purely observational exploration (sampling, looking) does not influence a regulated variable. A parent like Process or a decision-action class would fit better.
- The anhedonia and impulsivity claims in field 9 come from the class's why_needed draft and are not sourced here; a clinical computational-psychiatry source is needed.
- Relation wished: "seeks information about / target of inquiry" from an action to the uncertain variable it probes.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
