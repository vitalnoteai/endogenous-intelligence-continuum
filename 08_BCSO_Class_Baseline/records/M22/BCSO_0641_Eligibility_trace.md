---
id: BCSO:0641
label: Eligibility trace
module: M22
parent: BCSO:0017
constraints: A02, A39, A60
predicates: none
links:
  - BCSOR:003 BCSO:0669 | an eligibility trace participates in temporal credit assignment by marking recently active components
  - BCSOR:003 BCSO:0657 | the trace is the state read when a modulatory third factor arrives
  - BCSOR:070 BCSO:0228 | the trace persists for a window set by its decay time constant
  - BCSOR:001 BCSO:0702 | part of: the trace is a state variable of a three-factor plasticity rule
---
# BCSO:0641 Eligibility trace

## 1. Identity
ID BCSO:0641, label Eligibility trace, module M22 Signalling & Neuromodulation, parent BCSO:0017 State variable (RC-3.0 draft addition, Tier 2).
Definition: "Decaying record of recent activity or co-activity that marks components as eligible for modification if a later gating signal arrives."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A state variable, one per eligible component (synapse, parameter), decaying with time. Parent State variable BCSO:0017 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the component it marks, the activity that set it, its decay time constant and the gating signal it awaits: the synaptic tag left by pre- and postsynaptic co-activity at a corticostriatal synapse awaiting dopamine; the per-parameter trace in TD(lambda).
- Memory trace BCSO:0673: a lasting stored change. The eligibility trace is transient and produces no lasting change unless gated.
- Three-factor plasticity gating BCSO:0657: the process that reads the trace. The trace is its state.
- Plasticity BCSO:0675: the disposition to change; the trace marks where change may occur.

## 4. Necessary conditions
- It is set by local activity or co-activity at the component. Without this it marks nothing specific.
- It decays: a non-decaying mark would be a memory trace.
- It changes the component only if a later gating signal arrives within the window.

## 5. Required attributes
- `component_ref`, `value` e(t), `decay time constant` τ_e with unit, `setting rule` (pre, post, co-activity), `gating signal ref`, `time` (A02).

## 6. Connections
- is_a BCSO:0017 State variable (parent).
- participates in (BCSOR:003) BCSO:0669 Credit assignment: bridging the delay between action and outcome.
- participates in (BCSOR:003) BCSO:0657 Three-factor plasticity gating: the trace is the first two factors held in memory.
- persists for (BCSOR:070) BCSO:0228 Time constant: decay sets the eligibility window.
- part of (BCSOR:001) BCSO:0702 Plasticity rule: Δw = η·e·M contains the trace e.

## 7. Domain profile bindings
Not warranted: eligibility trace is a computational and synaptic construct with no clinical terminology code in any current domain profile.

## 8. Physiological exemplar
At striatal spiny projection neurons, pairing glutamatergic input with postsynaptic spiking enlarged dendritic spines only when dopamine arrived within a short window after the pairing, roughly 0.3 to 2 seconds in slice experiments, which is direct evidence for a decaying synaptic eligibility trace [S1, moderate]. Reviews collect similar windows for other synapses and modulators, ranging from about a second to minutes [S2, moderate].

## 9. Failure and pathophysiology
A trace that decays too fast fails to bridge delayed outcomes; one that decays too slowly credits irrelevant activity [S3, high]. Reasoning fails when outcome feedback is delayed beyond the window and learning failure is attributed to the learner rather than to the delay [authoring judgment].

## 10. Observables and measurement
Biologically, traces are inferred from the dependence of plasticity on the delay between co-activity and modulator (window width in seconds) [S1, moderate]. In software the trace is directly readable per parameter [S3, high].

## 11. Temporal behaviour
Exponential decay with time constant τ_e; in TD(lambda) the per-step decay factor is γλ [S3, high]. Biological windows run from under a second to minutes, depending on synapse and modulator [S2, moderate].

## 12. Clinical reasoning use
Question: can feedback delivered at this delay still shape the behaviour or parameter that produced it? The class supports behavioural-intervention design (immediate versus delayed reinforcement) and explains why delayed feedback teaches less [S2, low]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no drug is used clinically to alter eligibility traces; dopaminergic drugs act on the gating signal, which BCSO:0657 carries.

## 14. Non-biological realization
The per-parameter decaying trace of TD(lambda) and policy-gradient methods: e ← γλ·e + ∇θ log π (or ∇V), and θ ← θ + α·δ·e [S3, high]. Mapping kind: mechanism-preserving for the decaying-mark function; TM0 until validated in a target system.

## 15. Mathematical representation
de/dt = −e/τ_e + H(pre, post), with H the co-activity (Hebbian) term; discrete form e_t = γλ·e_{t−1} + ∇_t. The parameter change is Δw = η·M(t)·e(t), where M is the gating signal. [S3, high]

## 16. Parameters and ranges
- trace decay time constant, striatal dopamine-gated spine enlargement | τ_e_striatal | about 0.3 to 2 | s | [S1, moderate]
- trace decay factor per step in TD(lambda) | γλ | 0 to 1 | dimensionless | [S3, high]

## 17. Computational realization
A per-component float buffer updated every step and read by the plasticity rule. RT06 (event-sourced state store) need not version it (it is transient), but RT05 refuses an update that uses a trace older than its declared window; RT07 uses τ_e to decide whether delayed feedback can be credited. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names Eligibility trace in its source basis, and no predicate reads a transient learning trace directly.

## 19. Executable check
`validate_trace(e)` refuses a trace with no component, no decay constant or no unit on τ_e, refuses a non-decaying trace (τ_e infinite), and refuses a gated update arriving after e has fallen below the declared threshold.

## 20. Falsifier
If plasticity at the declared component occurred equally when the gating signal arrived long after the declared window as within it, the eligibility trace with that time constant does not exist.

## 21. Competency questions
- Which components are eligible for change when a gating signal arrives now?
- Is the feedback delay shorter than the trace window?

## 22. Axiom bindings
- A02 State-time binding: the trace is meaningless without a time index and a decay constant.
- A39 Model-error allowance: biological trace windows are estimated from few preparations; the model must admit error.
- A60 Executable validation: the window check runs as code.

## 23. Source register
- S1: Yagishita S et al., 2014, A critical time window for dopamine actions on the structural plasticity of dendritic spines, Science 345(6204):1616 to 1620.
- S2: Gerstner W, Lehmann M, Liakoni V, Corneil D, Brea J, 2018, Eligibility traces and plasticity on behavioral time scales: experimental support of neoHebbian three-factor learning rules, Frontiers in Neural Circuits 12:53.
- S3: Sutton RS, Barto AG, 2018, Reinforcement Learning: An Introduction, 2nd edition, MIT Press; chapter 12, eligibility traces.

## 24. Known gaps and limitations
The biological substrate of the trace (CaMKII, synaptic tagging, other molecules) is unresolved and may differ between synapses. Relation "persists for" targets a duration-type class; Time constant is the closest class.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
