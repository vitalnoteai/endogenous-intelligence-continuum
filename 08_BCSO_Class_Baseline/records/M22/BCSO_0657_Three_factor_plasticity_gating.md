---
id: BCSO:0657
label: Three-factor plasticity gating
module: M22
parent: BCSO:0525
constraints: A02, A14, A39
predicates: none
links:
  - BCSOR:115 BCSO:0675 | gates: the third factor gates whether eligible co-activity becomes lasting change
  - BCSOR:003 BCSO:0641 | the gating process reads the eligibility trace left by recent co-activity
  - BCSOR:026 BCSO:0705 | mediated by: the third factor is a reinforcement or modulatory signal
  - BCSOR:001 BCSO:0669 | part of: gating by a delayed signal is how credit is assigned to earlier activity
  - BCSOR:121 BCSO:0702 | modulates: the third factor multiplies the update prescribed by the local plasticity rule
---
# BCSO:0657 Three-factor plasticity gating

## 1. Identity
ID BCSO:0657, label Three-factor plasticity gating, module M22 Signalling & Neuromodulation, parent BCSO:0525 Modulation (RC-3.0 draft addition, Tier 2).
Definition: "Neuromodulation in which a modulatory signal arriving within an eligibility window gates whether co-activity-dependent changes are consolidated."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process: a modulation whose effect is on whether a plastic change is retained. Parent Modulation BCSO:0525 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the two local factors (pre- and postsynaptic activity), the third factor and the window: dopamine gating corticostriatal spine enlargement after paired activity.
- Learning-rate modulation BCSO:0632: graded scaling of the update size; gating is the conditional retention of an already marked change.
- Eligibility trace BCSO:0641: the state read; this class is the process reading it.
- Plasticity rule BCSO:0702: the specification; gating is a term in it.

## 4. Necessary conditions
- Local co-activity sets an eligibility trace at the component.
- A third, non-local modulatory signal arrives.
- The lasting change occurs only if the third factor arrives while the trace is above threshold.

## 5. Required attributes
- `component_ref`, `local factors`, `third factor ref`, `eligibility window` with unit, `sign` of the gate, `time` (A02).

## 6. Connections
- is_a BCSO:0525 Modulation (parent).
- gates (BCSOR:115) BCSO:0675 Plasticity: whether the disposition to change is realised.
- participates in (BCSOR:003) BCSO:0641 Eligibility trace: the trace is the state the gate reads.
- mediated by (BCSOR:026) BCSO:0705 Reinforcement signal: the third factor is typically an evaluative broadcast.
- part of (BCSOR:001) BCSO:0669 Credit assignment: gating is how a delayed outcome reaches the components responsible.
- modulates (BCSOR:121) BCSO:0702 Plasticity rule: the rule's update becomes the product of local term and third factor.

## 7. Domain profile bindings
Not warranted: three-factor gating is a synaptic learning mechanism with no clinical terminology code in any current domain profile.

## 8. Physiological exemplar
At striatal spiny projection neurons, pairing glutamatergic input with postsynaptic spiking produced lasting spine enlargement only when dopamine was released within a narrow time window after the pairing, of the order of one second; dopamine outside that window did not produce the change [S1, moderate]. Reviews describe the same architecture at other synapses with noradrenaline, acetylcholine and neuropeptides as third factors, with windows from about a second to minutes [S2, moderate].

## 9. Failure and pathophysiology
Loss of the third factor abolishes outcome-driven learning while leaving activity intact, an account offered for learning deficits in dopaminergic disorders; a third factor delivered indiscriminately consolidates irrelevant co-activity [S2, moderate] [S3, moderate]. Reasoning fails when a learning failure is attributed to attention or effort while the gating signal is pharmacologically blocked [authoring judgment].

## 10. Observables and measurement
Measured as the dependence of a plasticity outcome (spine volume, synaptic strength, behavioural learning) on the delay between pairing and modulator delivery; the window width in seconds is the observable [S1, moderate].

## 11. Temporal behaviour
The window is short, roughly one second in the striatal case, with wider windows reported elsewhere; the gating decision is made once per eligible episode and the resulting change persists over hours or longer [S1, moderate] [S2, moderate].

## 12. Clinical reasoning use
Question: can an outcome delivered at this delay still shape the behaviour that produced it, and is the gating signal intact? This bears on behavioural interventions and on drugs that block dopaminergic signalling [S3, moderate]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Dopamine receptor antagonists impair reinforcement learning from rewards in human and animal studies, consistent with blocking the gating factor [Evidence: mechanistic] [S3, moderate].

## 14. Non-biological realization
Update equals eligibility times a global reinforcement signal, which determines which parameters change, as in policy-gradient and actor-critic learning with traces [authoring judgment]. Mapping kind: mechanism-preserving for the gated-update architecture; TM0.

## 15. Mathematical representation
Delta w = eta · M(t) · e(t), with e the eligibility trace, M the third factor relative to its baseline, and eta the step size; the change is near zero unless M departs from baseline while e is above threshold. [S4, high]

## 16. Parameters and ranges
- eligibility window for dopamine gating at striatal synapses | T_gate_striatal | about 0.3 to 2 | s | [S1, moderate]
- gate threshold on the eligibility trace | e_min | authoring-set fraction of peak trace | dimensionless | [authoring judgment]

## 17. Computational realization
A gated update step `{component, e, M_baseline, window, threshold}` evaluated whenever the third factor departs from baseline. RT05 refuses an update applied outside the declared window; RT07 reports learning failures as gate failures when the third factor is blocked; RT06 timestamps both the co-activity and the third-factor event. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names Three-factor plasticity gating in its source basis, and no predicate reads synaptic update events.

## 19. Executable check
`validate_gating(g)` refuses a gate with no declared window or threshold, refuses an update where the third factor arrived outside the window, and refuses a two-factor rule presented as three-factor gating.

## 20. Falsifier
If lasting change at the declared component occurred equally whether or not the third factor arrived within the window, the gating claimed does not operate there.

## 21. Competency questions
- Did the gating signal arrive while this change was still eligible?
- Is a learning failure due to missing co-activity or to a missing third factor?

## 22. Axiom bindings
- A02 State-time binding: the window makes the claim inherently time-indexed.
- A14 Causal-claim burden: gating needs the delay-manipulation evidence, not correlation of modulator with learning.
- A39 Model-error allowance: window estimates come from few preparations and may not transfer.

## 23. Source register
- S1: Yagishita S et al., 2014, A critical time window for dopamine actions on the structural plasticity of dendritic spines, Science 345(6204):1616 to 1620.
- S2: Gerstner W, Lehmann M, Liakoni V, Corneil D, Brea J, 2018, Eligibility traces and plasticity on behavioral time scales: experimental support of neoHebbian three-factor learning rules, Frontiers in Neural Circuits 12:53.
- S3: Frank MJ, Seeberger LC, O'Reilly RC, 2004, By carrot or by stick: cognitive reinforcement learning in parkinsonism, Science 306(5703):1940 to 1943.
- S4: Sutton RS, Barto AG, 2018, Reinforcement Learning: An Introduction, 2nd edition, MIT Press; chapters 12 and 13.

## 24. Known gaps and limitations
The definition says "consolidated", which in memory research names a distinct slower process (BCSO:0683); here it means retention of the synaptic change, which may confuse readers. Window values are drawn from a small number of preparations and are graded moderate throughout.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
