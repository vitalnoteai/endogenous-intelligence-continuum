---
id: BCSO:0616
label: Context-sensitive half-time
module: M21
parent: BCSO:0578
constraints: A31, A45, A56, A43
predicates: none
links:
  - BCSOR:101 BCSO:0591 | derived from: computed by simulation of a multicompartment model, not from a single elimination rate
  - BCSOR:101 BCSO:0222 | derived from: the value is a function of the duration of the preceding infusion
  - BCSOR:027 BCSO:0585 | moderated by: drug accumulated in peripheral compartments returns to plasma and slows the decline
  - BCSOR:025 BCSO:0612 | contributes to: after a long infusion this time, not the terminal half-life, governs washout and recovery
  - BCSOR:079 BCSO:0242 | the value carries a time unit, usually minutes
---
# BCSO:0616 Context-sensitive half-time

## 1. Identity
ID BCSO:0616, label Context-sensitive half-time, module M21 Pharmacokinetics & Exposure, parent BCSO:0578 Elimination half-life (RC-3.0 Tier 3 addition).
Definition: "Time for concentration to halve after stopping a continuous input, as a function of input duration."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A temporal quality derived from a kinetic model: a function of infusion duration rather than a single constant. The parent Elimination half-life is defined for a first-order elimination phase; this class is not one (see field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is the curve (or one point of it) for one agent and model: fentanyl after an 8-hour infusion [S1, moderate].
- Elimination half-life BCSO:0578: one constant from a first-order phase; for a one-compartment agent the two coincide and the context-sensitive half-time does not change with duration.
- Washout period BCSO:0612: the interval to a negligible level; the context-sensitive half-time is the time to a 50 percent fall.
- Context-sensitive decrement times (time to 80 or 90 percent fall): same idea, other thresholds.

## 4. Necessary conditions
- A continuous input of declared duration that is then stopped.
- A model in which redistribution from peripheral compartments affects plasma decline (otherwise the class reduces to the half-life).

## 5. Required attributes
- `agent_ref`, `model_ref`, `infusion_duration`, `value` (min), `decrement` (50 percent by default), `population_ref`.

## 6. Connections
- is_a BCSO:0578 Elimination half-life (parent).
- derived from (BCSOR:101) BCSO:0591 Compartment model and (BCSOR:101) BCSO:0222 Duration.
- moderated by (BCSOR:027) BCSO:0585 Accumulation in peripheral compartments.
- contributes to (BCSOR:025) BCSO:0612 Washout period.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.

## 7. Domain profile bindings
Not warranted: context-sensitive half-time is a model-derived quantity without a code in PK parameter terminologies.

## 8. Physiological exemplar
Simulations showed fentanyl's context-sensitive half-time rising steeply with infusion duration, to several hours after an 8-hour infusion, while sufentanil and propofol rose much less [S1, moderate]. Remifentanil's measured value stays about 3 to 4 minutes regardless of duration [S2, moderate]. Noradrenaline behaves as a one-compartment agent with a half-life of about 2.4 minutes, so its offset does not lengthen with infusion duration [S3, high] [authoring judgment].

## 9. Failure and pathophysiology
Predicting recovery from sedation after days of infusion using the terminal half-life or short-infusion experience underestimates the delay; in critical illness, reduced clearance lengthens it further. [S1, moderate] [authoring judgment]

## 10. Observables and measurement
Computed by simulating stopping the infusion at each duration in a fitted model; verified by measured plasma decline after infusions of known duration [S1, moderate] [S2, moderate].

## 11. Temporal behaviour
Increases with infusion duration toward a plateau as peripheral compartments approach equilibrium. [S1, moderate]

## 12. Clinical reasoning use
Question: how soon will the effect wear off after this infusion stops? Ignoring the context gives over-optimistic wake-up times after long infusions. [authoring judgment]

## 13. Intervention and pharmacological evidence
Choice of agents with short, duration-independent context-sensitive half-time (remifentanil) for rapid offset is supported by PK studies [Evidence: mechanistic] [S2, moderate].

## 14. Non-biological realization
Recovery time after sustained load grows with how long load ran, because secondary reservoirs (queues, caches, swap) fill and drain back. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
For a multicompartment model with infusion of duration T stopped at T, CSHT(T) = min{s : C(T + s) = 0.5·C(T)}, obtained by simulation; for a one-compartment model CSHT(T) = ln2·V/CL for all T. [S1, moderate]

## 16. Parameters and ranges
- context-sensitive half-time as a function of infusion duration | CSHT | simulated from the agent's multicompartment model | min | [S1, moderate]
- remifentanil measured context-sensitive half-time | CSHT_remi | about 3 to 4 | min | [S2, moderate]
- noradrenaline mean half-life, duration-independent offset | t_half_NE | about 2.4 | min | [S3, high]

## 17. Computational realization
A function `CSHT(agent, model, duration)` returned as a lookup or simulation. RT07 uses it to predict offset; RT05 refuses use of the terminal half-life for offset prediction when the infusion exceeded the duration where the two diverge (A56, A31). [authoring judgment]

## 18. Predicate roles
No predicate names this class. It informs P009 Recovered and P010 ApparentRecovery when the expected time for drug effect to wear off is part of the reassessment. [authoring judgment]

## 19. Executable check
`csht(model, duration)` returns minutes. It refuses a one-number answer without an infusion duration, refuses a model with only one compartment unless it returns the half-life, and refuses durations beyond the model's validated range.

## 20. Falsifier
If measured plasma decline after long infusions of fentanyl matched the decline after short infusions, the duration dependence claimed for it would be wrong.

## 21. Competency questions
- How long until plasma concentration halves after stopping this infusion of this duration?
- Is recovery delayed beyond what this agent's context-sensitive half-time predicts?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the model and duration range bound the value.
- A45 Reference contextuality: the population and model are named.
- A56 Regime awareness: short- and long-infusion regimes are distinguished.
- A43 Unit compatibility: minutes versus hours.

## 23. Source register
- S1: Hughes MA, Glass PSA and Jacobs JR, 1992, Context-sensitive half-time in multicompartment pharmacokinetic models for intravenous anesthetic drugs, Anesthesiology 76(3):334 to 341.
- S2: Kapila A, Glass PSA, Jacobs JR et al., 1995, Measured context-sensitive half-times of remifentanil and alfentanil, Anesthesiology 83(5):968 to 975.
- S3: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.

## 24. Known gaps and limitations
Release finding: the parent Elimination half-life is defined as a first-order elimination-phase constant (t1/2 = ln2 x V / CL); the context-sensitive half-time is neither a constant nor an elimination-phase property but a function of duration in a multicompartment model, so is_a is not strictly true. A sibling under Time constant (BCSO:0228) would be more accurate. Exact fentanyl and propofol values from Hughes 1992 are not given as numeric rows because the figures were not reopened this session. The definition says "concentration" without naming plasma or effect site; the record reads it as plasma.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
