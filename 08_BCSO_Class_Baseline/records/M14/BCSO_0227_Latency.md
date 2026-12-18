---
id: BCSO:0227
label: Latency
module: M14
parent: Temporal specification
constraints: A15, A20, A34
predicates: P017
links:
  - BCSOR:069 BCSO:0220 | ends at: latency ends at the onset of the defined response
  - BCSOR:001 BCSO:0147 | part of: an expected response includes its expected latency window
  - BCSOR:079 BCSO:0242 | has unit: latency carries a time unit
---
# BCSO:0227 Latency

## 1. Identity
ID BCSO:0227, label Latency, module M14 Temporal Semantics, RC-3.0 parent Temporal specification.
RC-3.0 definition: "Delay between an initiating event/action and a defined manifestation or response."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A temporal specification: an interval with a defined start event and a defined end manifestation. Parent Temporal specification fits. It may be expected (specified in advance) or observed. [authoring judgment]

## 3. Scope and distinctions
An instance names the initiating event or action, the response and its onset criterion, and the delay with unit. Baroreflex heart-rate response within about a second of a pressure change, or a lactate result about 20 minutes after sampling, are instances.
- Duration BCSO:0222: how long something lasts; latency is the delay before it starts.
- Time constant BCSO:0228: a model parameter for how fast a response unfolds once started; a pure delay and a first-order lag are different (dead time versus τ).
- Onset BCSO:0220: the end boundary of a latency.
- Temporal order BCSO:0219: ordinal only; latency is metric.

## 4. Necessary conditions
- An initiating event or action.
- A defined response with an onset criterion.
- A measured or specified delay with unit.

## 5. Required attributes
- `initiator_ref`, `response_ref`, `response_onset_criterion`, `value` or `range`, `unit`, `expected` or `observed`, `basis`.

## 6. Connections
- is_a Temporal specification (release parent, upper level).
- ends at (BCSOR:069) BCSO:0220 Onset: the onset of the response, under its stated criterion.
- part of (BCSOR:001) BCSO:0147 Expected response: an expected response needs a time window to be judged (P017).
- has unit (BCSOR:079) BCSO:0242 Unit of measure: seconds, minutes, hours.
- Incoming: Connection BCSO:0007, Control action BCSO:0033, Feedback BCSO:0034, Reserve capacity BCSO:0050, Replenishment BCSO:0056 and Reserve mobilization BCSO:0068 have latency (BCSOR:071); Stability BCSO:0043 is moderated by it.

## 7. Domain profile bindings
Not warranted: latencies are attributes of specific responses and have no neutral external code apart from those responses.

## 8. Physiological exemplar
The vagal limb of the arterial baroreflex changes heart rate within about one cardiac cycle of a pressure change, while sympathetic vasoconstrictor responses take several seconds to begin and longer to reach their peak [S1, moderate]. Hormonal responses (vasopressin, renin-angiotensin) act over minutes and transcapillary refill over hours, so each compensatory route has its own latency [S2, high].

## 9. Failure and pathophysiology
Long loop latency destabilises regulation and can cause oscillation [S2, high]. The reasoning failure is judging nonresponse before the expected latency has passed, or crediting an intervention for a change that began before its latency allowed [authoring judgment]. Early tranexamic acid illustrates time-dependence of effect: given after three hours from injury, it was associated with harm in CRASH-2 [S3, moderate].

## 10. Observables and measurement
Measured from time-stamped initiator to the first observation meeting the response criterion; sampling interval adds up to one interval of error. Laboratory turnaround time is the latency of an information response. [authoring judgment]

## 11. Temporal behaviour
A fixed property of a given pathway in a given state, but it changes with state: autonomic neuropathy, beta-blockade and hypothermia lengthen or abolish reflex responses. [authoring judgment]

## 12. Clinical reasoning use
Question: has enough time passed to expect a response? Judging a vasopressor, a fluid bolus or a transfusion requires its expected latency; reassessment of nonresponse becomes mandatory only once adequate exposure, including latency, has elapsed (A20) [authoring judgment].

## 13. Intervention and pharmacological evidence
Tranexamic acid in bleeding trauma should be started within three hours of injury, because the CRASH-2 exploratory analysis found benefit early and possible harm late [Evidence: RCT] [S3, moderate].

## 14. Non-biological realization
Network round-trip time and actuator dead time in a control loop; long dead time limits achievable controller gain. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Observed: L = t_response_onset − t_initiator. Model: pure delay y(t) = u(t − L), transfer function e^(−sL); combined with a first-order lag, G(s) = K e^(−sL) / (τs + 1). [authoring judgment]

## 16. Parameters and ranges
- vagal baroreflex heart-rate latency | L_vagal | about 1 | s | [S1, moderate]

## 17. Computational realization
A `Latency` value {initiator_ref, response_ref, criterion, value or range, unit, expected or observed}. RT05 uses expected latency to open and close the response window for P017; RT07 holds the differential open until the window closes; RT11 schedules reassessment obligations at window end. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): a response "outside the expected temporal window" reopens the differential; this class supplies that window's opening delay. P017's release source basis does not name Latency; bound by the author.

## 19. Executable check
`validate_latency(l)` requires an initiator, a response with onset criterion, and a unit. It refuses a negative latency (response before initiator) as an attribution to that initiator, and refuses to declare nonresponse before the expected latency window has closed.

## 20. Falsifier
If nonresponse declared before the expected latency predicted true nonresponse as well as nonresponse declared after it, across a validated set of interventions, the record's latency gating would be unnecessary.

## 21. Competency questions
- How long after this action should the response appear?
- Did the observed change begin before the intervention's latency allowed?
- Has the window for declaring nonresponse closed?

## 22. Axiom bindings
- A15 Association non-equivalence: a response after the expected latency is temporally associated, not proven caused.
- A20 Nonresponse reassessment: adequate exposure includes elapsed latency.
- A34 Semantic determinacy: latency needs a declared unit.

## 23. Source register
- S1: Eckberg DL and Sleight P, 1992, Human Baroreflexes in Health and Disease, Monographs of the Physiological Society, Oxford University Press, doi:10.1093/oso/9780198576938.001.0001 (chapter/page not verified); verified 2026-12-18.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; nervous regulation of the circulation and circulatory shock (chapter/page not verified); verified 2026-12-18.
- S3: CRASH-2 collaborators, 2011, The importance of early treatment with tranexamic acid in bleeding trauma patients: an exploratory analysis of the CRASH-2 randomised controlled trial, Lancet 377(9771), 1096 to 1101.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): BCSOR:071 has latency is used by six other records with this class as target, but there is no relation for the window of expected response, so P017's "expected temporal window" is represented here by authorial binding. The tranexamic acid window is a time-from-onset limit rather than a latency in the strict sense; it is cited in fields 9 and 13 only, not as a latency parameter.
Source check 2026-12-18: the reassessment rule in field 12 is not a Guyton and Hall (S2) statement; the S2 citation there was dropped.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
