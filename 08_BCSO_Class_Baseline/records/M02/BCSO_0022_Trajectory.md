---
id: BCSO:0022
label: Trajectory
module: M02
parent: Information content entity
constraints: A02, A12, A56
predicates: none
links:
  - BCSOR:072 BCSO:0223 | has trend: a trajectory has a trend
  - BCSOR:073 BCSO:0224 | changes at rate: a trajectory has a rate of change
  - BCSOR:001 BCSO:0023 | has part: transitions are segments of a trajectory
  - BCSOR:018 BCSO:0020 | constrained by: a trajectory is judged against the viability envelope
---
# BCSO:0022 Trajectory

## 1. Identity
ID BCSO:0022, label Trajectory, module M02 Function & State, RC-3.0 parent Information content entity.
RC-3.0 definition: "An ordered sequence or continuous path of system states through time."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: the record or model of states over time. Parent fits. [authoring judgment]

## 3. Scope and distinctions
- System state BCSO:0016: one point; a trajectory is the path.
- Trend BCSO:0223: a summary pattern of one variable; a trajectory is the full multivariable path.
- Transition BCSO:0023: a segment moving between regions.

## 4. Necessary conditions
- Two or more time-ordered states, or a continuous path.
- All states belong to the same system and context.

## 5. Required attributes
- `system_ref`, `states[]` with times, `sampling`, `gaps[]` (A12).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has trend (BCSOR:072) BCSO:0223 Trend: heart rate rising over 30 minutes.
- changes at rate (BCSOR:073) BCSO:0224 Rate of change: shock index rising by 0.1 per 10 minutes.
- has part (BCSOR:001) BCSO:0023 Transition: compensated to decompensated is one segment.
- constrained by (BCSOR:018) BCSO:0020 Viability envelope: the path is judged against viable bounds.

## 7. Domain profile bindings
Not warranted: trajectories are patient and analysis specific; no external code applies.

## 8. Physiological exemplar
Progressive haemorrhage in conscious mammals follows a biphasic path: in phase I, heart rate and resistance rise and arterial pressure is held; at roughly 20 to 30 percent loss, a sympathoinhibitory phase II begins with sudden falls in pressure and often heart rate [S1, high].

## 9. Failure and pathophysiology
The phase II turn is the trajectory's failure point. Reading a falling heart rate late in haemorrhage as improvement, rather than as the phase II vagal response, is a known trap [S1, moderate].

## 10. Observables and measurement
Trajectories are built from repeated measurements. Sampling interval matters: hourly vital signs can miss a phase II turn that continuous monitoring would show. [authoring judgment]

## 11. Temporal behaviour
By definition time-ordered; in haemorrhage the clinically relevant trajectory spans minutes to hours [S1, high].

## 12. Clinical reasoning use
Judging direction and rate, not position, is the core of early warning: a patient moving steadily toward the edge needs action before any single value is abnormal. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: trajectories are records of state over time; interventions change future trajectories and are recorded with interventions and responses.

## 14. Non-biological realization
Frequency and voltage traces after a generator trip; identity/reuse. [authoring judgment]

## 15. Mathematical representation
A function x: [t0, t1] → X, or a time-ordered sequence (x(t_1), …, x(t_k)) with sampling times. [authoring judgment]

## 16. Parameters and ranges
- blood loss fraction at the phase I to phase II turn in conscious mammals | L_turn | about 20 to 30 | percent of blood volume | [S1, moderate]

## 17. Computational realization
An append-only time series in RT06 built from state events, with gaps marked. RT11 monitors trajectories against expected-response windows; RT05 refuses to compute a trend across an unmarked gap. [authoring judgment]

## 18. Predicate roles
P004 Decompensated(Z_t-1, Z_t, Profile) and P009 Recovered(Z_[t:t+H], Profile) take more than one state, so they read trajectory segments as input [S2, high]. No predicate names Trajectory as a source in the release registry. [authoring judgment]

## 19. Executable check
`trend(trajectory)` refuses fewer than two timed states, states from different systems, or a gap longer than the declared maximum sampling interval.

## 20. Falsifier
If patients with different recorded trajectories but the same current state have the same outcomes, the trajectory added no information for that question.

## 21. Competency questions
- Which way is the patient moving, and how fast?
- Has the trajectory turned from phase I to phase II?

## 22. Axiom bindings
- A02 State-time binding: each point is time indexed.
- A12 Uncertainty explicitness: gaps are marked, not interpolated silently.
- A56 Regime awareness: paths across regime boundaries are not assumed reversible.

## 23. Source register
- S1: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S2: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv.

## 24. Known gaps and limitations
The RC-2.2 core, carried into RC-3.0 does not set a minimum sampling density for a trajectory to be valid.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
