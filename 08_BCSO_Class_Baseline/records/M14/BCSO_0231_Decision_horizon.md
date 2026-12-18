---
id: BCSO:0231
label: Decision horizon
module: M14
parent: Temporal specification
constraints: A01, A06, A51
predicates: P005
links:
  - BCSOR:001 BCSO:0011 | part of: the system context includes the decision horizon
  - BCSOR:001 BCSO:0273 | part of: a decision rule weighs consequences over a stated horizon
  - BCSOR:032 BCSO:0104 | has uncertainty: predicted consequences grow less certain the further ahead they lie
---
# BCSO:0231 Decision horizon

## 1. Identity
ID BCSO:0231, label Decision horizon, module M14 Temporal Semantics, RC-3.0 parent Temporal specification.
RC-3.0 definition: "Future interval over which predicted consequences are considered for a decision."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A temporal specification attached to a decision: the forward interval of predicted consequences that the decision takes into account. Parent Temporal specification fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the decision, the horizon start and end relative to the decision time, and the consequences considered. "Next 60 minutes: need for massive transfusion and operative control" is one.
- Outcome horizon BCSO:0232: when the outcome will be judged; a decision horizon is what the decision-maker considers, and can be shorter (resuscitation decisions for the next hour, outcome at 30 days).
- Observation window BCSO:0230: looks back; decision horizon looks ahead.
- Recovery horizon BCSO:0167: interval for judging recovery persistence.
- Prognosis BCSO:0128: the prediction itself; the horizon is the interval it covers.

## 4. Necessary conditions
- A decision.
- A future interval with stated start and end.
- Predicted consequences assessed over that interval.

## 5. Required attributes
- `decision_ref`, `start` (usually decision time), `end` or `length`, `consequences[]`, `discounting` (if any), `reassessment_time`.

## 6. Connections
- is_a Temporal specification (release parent, upper level).
- part of (BCSOR:001) BCSO:0011 System context: A01 requires a relevant time horizon in every context; this is the reverse reading of the context's has part link.
- part of (BCSOR:001) BCSO:0273 Decision rule: "activate massive transfusion if predicted need within the next hour exceeds threshold".
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: predictions for the next 10 minutes are firmer than for the next 6 hours.
- Incoming: System context BCSO:0011 has it as part; Observation window BCSO:0230 precedes it.

## 7. Domain profile bindings
Not warranted: decision horizons are set by each decision rule or protocol and have no neutral external code.

## 8. Physiological exemplar
In the emergency department, resuscitation decisions for a bleeding patient are framed over the next minutes to hour: whether reserve will hold until operative control, whether to activate a massive transfusion protocol, and whether tranexamic acid remains within its three-hour window from injury [S1, high] [S2, moderate]. The popular "golden hour" is a horizon concept whose evidence base is weak [S3, moderate].

## 9. Failure and pathophysiology
Reasoning fails when the horizon is too short (a pressor that holds pressure now while ischaemic burden accrues) or unstated (a recommendation whose consequences beyond the shift are ignored) [authoring judgment]. Reserve is horizon-dependent (A06): adequate for 10 minutes is not adequate for transport lasting an hour. [authoring judgment]

## 10. Observables and measurement
Not measured; declared. Its adequacy is judged by comparing it with the latencies and time constants of the consequences that matter. [authoring judgment]

## 11. Temporal behaviour
Rolls forward: a receding horizon is re-anchored at each reassessment, which is the logic of repeated primary surveys and model-predictive control. [authoring judgment]

## 12. Clinical reasoning use
Question: over what future period are we weighing the consequences of this choice? Making it explicit exposes trade-offs between short-term stabilisation and longer-term harm [S1, high]. The error from ignoring it is optimising the next reading at the cost of the next hour.

## 13. Intervention and pharmacological evidence
Not warranted: a horizon frames which consequences are weighed, and no intervention evidence attaches to the horizon itself rather than to the interventions compared.

## 14. Non-biological realization
Prediction horizon in model-predictive control, re-solved each control step over a receding window. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Choose action a to optimise J(a) = E[ ∫_{t₀}^{t₀+H} g(x(τ), a) dτ + Φ(x(t₀+H)) ], with horizon H, running cost g and terminal term Φ standing for consequences beyond H. [authoring judgment]

## 16. Parameters and ranges
- tranexamic acid window from injury that bounds the treatment decision | T_txa | 3 | h | [S2, moderate]

## 17. Computational realization
A `DecisionHorizon` {decision_ref, start, length, consequences, reassessment_time}. RT08 uses it to scope predictions; RT09 refuses recommendations whose horizon is undeclared (A51); RT04 evaluates reserve adequacy against it (P005's horizon argument H). [authoring judgment]

## 18. Predicate roles
- P005 ReserveAdequate(Z_t, H, Profile): input. Decision horizon fills the H argument: it supplies the declared forward interval, with its anchor and length, over which the profile-defined accessible reserve function must meet its magnitude, accessibility, mobilization-time, replenishment and horizon constraints, so the same reserve can be adequate for a short horizon and inadequate for a longer one [S4, high]. P005 names this class in its source basis, added by RC-3.0 C005. The predicate implies no universal scalar reserve equation, so this class contributes only the interval, not the reserve measure [S4, high].

## 19. Executable check
`validate_decision_horizon(h)` requires a decision, a start, a length with unit, and a reassessment time. It refuses a normative recommendation with no declared horizon, refuses a horizon shorter than the latency of the main consequence being optimised, and refuses reserve-adequacy claims whose horizon differs from the decision's without stating it.

## 20. Falsifier
If decisions made with an explicit horizon showed no difference in omissions of delayed consequences compared with decisions without one, on a preregistered case set, the record's claim that the horizon must be explicit would lose its practical basis.

## 21. Competency questions
- Over what future interval are consequences considered?
- Is the reserve adequate for that horizon?
- When is the horizon re-anchored?

## 22. Axiom bindings
- A01 Contextualized identity: every system context includes a relevant time horizon.
- A06 Reserve contextuality: reserve is defined relative to a time horizon.
- A51 Decision objective explicitness: a recommendation must state objectives, benefits and harms over a stated period.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; initial assessment and shock chapters (chapter/page not verified); verified 2026-12-18.
- S2: CRASH-2 collaborators, 2011, The importance of early treatment with tranexamic acid in bleeding trauma patients: an exploratory analysis of the CRASH-2 randomised controlled trial, Lancet 377(9771), 1096 to 1101.
- S3: Lerner EB and Moscati RM, 2001, The golden hour: scientific fact or medical "urban legend"?, Academic Emergency Medicine 8(7), 758 to 760.
- S4: BCSO-UBSRL RC-3.0 release, UBSRL_predicates_v3.0.csv, P005.

## 24. Known gaps and limitations
RC-3.0 C005 added BCSO:0231 to P005's source basis, so the horizon argument that A06 requires is now formally bound to this class. There is no "has horizon" relation; part of is used instead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
