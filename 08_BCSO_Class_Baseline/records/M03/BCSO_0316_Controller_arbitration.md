---
id: BCSO:0316
label: Controller arbitration
module: M03
parent: Control process
constraints: A11, A14, A38
predicates: none
links:
  - BCSOR:013 BCSO:0701 | acts through: arbitration allocates control to the goal-directed (planning) controller when its predictions are the more reliable
  - BCSOR:013 BCSO:0692 | acts through: arbitration allocates control to the habitual controller when cached values are reliable or time is short
  - BCSOR:121 BCSO:0634 | modulated by: stress and arousal states shift the allocation toward habit
  - BCSOR:027 BCSO:0104 | moderated by: the relative uncertainty of each controller's predictions sets its weight
  - BCSOR:019 BCSO:0062 | perturbed by: acute stressors shift control from deliberative to habitual
  - BCSOR:025 BCSO:0388 | contributes to: misallocated control (habit where deliberation was needed) is one contributor to diagnostic error
---
# BCSO:0316 Controller arbitration

## 1. Identity
ID BCSO:0316, label Controller arbitration, module M03 Regulation & Control, release parent Control process (upper level).
Definition: "Process allocating control between alternative controllers (e.g. goal-directed vs habitual) according to their reliability, cost and modulatory state."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
A process that runs above two or more controllers and sets which one (or what mixture) drives the effector. Parent Control process fits: arbitration is control of control. [authoring judgment]

## 3. Scope and distinctions
An instance names the competing controllers, the reliability or cost signal used, the modulatory state, and the resulting allocation over a time window. Canonical case: allocation between a model-based (goal-directed) and a model-free (habitual) controller by their relative uncertainty [S1, high]; acute stress shifts allocation toward habit [S2, high].
- Controller BCSO:0031: a single controller; arbitration needs at least two candidates.
- Adaptive control BCSO:0038: retunes one controller's parameters; arbitration switches or weights whole controllers.
- Executive control BCSO:0688 and Inhibitory control BCSO:0695: cognitive functions that may implement arbitration; the class is the allocation process itself, in any substrate.
- Habit BCSO:0692 and Planning BCSO:0701: the controllers arbitrated between, not the arbitration.

## 4. Necessary conditions
- At least two controllers able to act on the same effector or decision.
- A signal of reliability, cost or state that changes the allocation.
- An allocation that varies across conditions; a fixed priority is a hierarchy, not arbitration.

## 5. Required attributes
- `controllers` (two or more), `allocation_signal` (uncertainty, cost, time pressure, modulatory state), `allocation` (weight or winner), `time` (A02), `modulatory_state_ref`.

## 6. Connections
- is_a Control process (release parent, upper level).
- acts through (BCSOR:013) BCSO:0701 Planning: the goal-directed controller.
- acts through (BCSOR:013) BCSO:0692 Habit: the habitual controller.
- modulated by (BCSOR:121) BCSO:0634 Modulatory state: stress and arousal shift the weights without supplying either controller.
- moderated by (BCSOR:027) BCSO:0104 Uncertainty: relative prediction uncertainty sets the allocation [S1, high].
- perturbed by (BCSOR:019) BCSO:0062 Stressor: acute stress shifts behaviour toward habit [S2, high].
- contributes to (BCSOR:025) BCSO:0388 Diagnostic error: habitual pattern completion under load is one route to premature closure, asserted under a dual-process model (A14) [authoring judgment].

## 7. Domain profile bindings
Not warranted: arbitration between controllers is a computational construct with no clinical, laboratory or device code in any named profile.

## 8. Physiological exemplar
In rodents and humans, early in training actions are goal-directed (sensitive to outcome devaluation) and with extended training become habitual; the uncertainty-based account holds that the prefrontal model-based system and the dorsolateral striatal model-free system compete, and the one with lower uncertainty controls [S1, high]. Healthy humans given a stressor before instrumental training behaved habitually, insensitive to outcome devaluation, while unstressed controls stayed goal-directed [S2, high].

## 9. Failure and pathophysiology
Over-weighting habit: perseverative responding when contingencies change, as in compulsive behaviour [authoring judgment]. Over-weighting deliberation: slow responses when time is short. In clinical teams, stress and fatigue shift reasoning toward fast pattern recognition, which serves well on typical cases and fails on atypical ones [authoring judgment].

## 10. Observables and measurement
Outcome-devaluation tests and two-step sequential decision tasks estimate the relative weight of model-based and model-free control from choice data [S1, high] [S2, high]. No bedside measure exists.

## 11. Temporal behaviour
Allocation shifts over training (sessions to weeks) and within minutes under acute stress [S2, high]. It is reversible when stress ends or when contingencies change sharply [authoring judgment].

## 12. Clinical reasoning use
Question: which controller is driving this behaviour, and is it the right one for the current conditions? Ignoring arbitration treats habitual errors under stress as knowledge gaps, so training is prescribed where workload, checklists or a forced pause would help [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: no drug or clinical intervention is established to set arbitration weights; manipulations so far are experimental stress induction and task design.

## 14. Non-biological realization
An agent that switches between model-based planning and a cached policy by uncertainty and time budget, for example falling back to a learned policy when the planner's search exceeds its deadline. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With controllers i = 1..n giving value estimates Q_i(a) and posterior variances σ_i²(a), uncertainty-based arbitration selects or weights by precision: w_i = (1/σ_i²) / Σ_j (1/σ_j²), Q(a) = Σ_i w_i Q_i(a) [S1, high]. A cost term c_i (time, effort) and a modulatory state m shift the weights: w_i ∝ exp(−β(σ_i² + λ c_i)) with β, λ functions of m [authoring judgment].

## 16. Parameters and ranges
- controller weight by precision | w_i | (1/σ_i²) / Σ_j (1/σ_j²) | dimensionless | [S1, high]

## 17. Computational realization
An `Arbitration` process in the agent controller: it holds the candidate controllers, their uncertainty and cost estimates, the modulatory state, and logs the allocation at each decision. RT08 (planner) uses it to choose between planning and a cached policy; RT12 records the allocation so that an error can be traced to the controller that made it. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. Under P016 SafeAbstentionRequired, an arbitration that hands a consequence-bearing action to a cached policy outside the conditions that policy was validated for should abstain or escalate. [authoring judgment]

## 19. Executable check
`arbitrate(controllers, state)` returns an allocation and the signal that set it. It refuses an allocation over fewer than two controllers, refuses weights that do not sum to one, and refuses a habitual allocation for a consequence-bearing action when the habit's validation context does not cover the current state.

## 20. Falsifier
If, across conditions that change the relative uncertainty of the two controllers, the allocation (measured by devaluation sensitivity) did not change, uncertainty-based arbitration would be wrong for that system. If stress left devaluation sensitivity unchanged in a well-powered replication, the stress claim would be wrong.

## 21. Competency questions
- Which controller drove this action, and on what reliability signal?
- Did stress or time pressure shift control toward habit when the situation was novel?
- Should a planner override the cached policy here?

## 22. Axiom bindings
- A11 Differential preservation: both controllers' proposals remain represented until the allocation is made.
- A14 Causal-claim burden: the link to diagnostic error holds only under a stated dual-process model.
- A38 Goal plurality: speed and accuracy conflict; the allocation must declare the trade-off.

## 23. Source register
- S1: Daw ND, Niv Y and Dayan P, 2005, Uncertainty-based competition between prefrontal and dorsolateral striatal systems for behavioral control, Nature Neuroscience 8(12):1704 to 1711, doi:10.1038/nn1560.
- S2: Schwabe L and Wolf OT, 2009, Stress prompts habit behavior in humans, Journal of Neuroscience 29(22):7191 to 7198, doi:10.1523/JNEUROSCI.0979-09.2009.

## 24. Known gaps and limitations
Release finding: the definition's three criteria (reliability, cost, modulatory state) are of different kinds; the first two are inputs to an allocation rule and the third modulates that rule. The why_needed draft is right that stress shifts control toward habit [S2, high], but "explains stress-induced error patterns" overreaches; the clinical link is plausible, not shown. The parent Control process is an upper-level label with no BCSO class; Feedforward control BCSO:0037 and Adaptive control BCSO:0038 share it. Relation wished for: "allocates control to" from an arbitration to a controller, more specific than acts through.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
