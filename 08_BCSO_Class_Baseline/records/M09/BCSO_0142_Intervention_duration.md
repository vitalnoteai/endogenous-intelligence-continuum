---
id: BCSO:0142
label: Intervention duration
module: M09
parent: BCSO:0222
constraints: A02, A34
predicates: none
links:
  - BCSOR:069 BCSO:0220 | starts at: the duration is anchored at the intervention's onset
  - BCSOR:069 BCSO:0221 | ends at: and closed at its offset
  - BCSOR:079 BCSO:0242 | has unit: the span carries a time unit
  - BCSOR:018 BCSO:0153 | constrained by: a stopping rule can end the intervention before the specified span
---
# BCSO:0142 Intervention duration

## 1. Identity
ID BCSO:0142, label Intervention duration, module M09 Intervention & Treatment Logic, RC-3.0 parent Duration (BCSO:0222).
RC-3.0 definition: "Specified time span for which an intervention is applied or maintained."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact specifying a time span. The RC-3.0 parent Duration (BCSO:0222) is a registered class and is what an intervention duration is a kind of. [authoring judgment]

## 3. Scope and distinctions
An instance specifies how long one intervention is applied: tranexamic acid maintenance infusion over 8 hours; thromboprophylaxis until mobile; a passive leg raise held for about one minute.
- Duration BCSO:0222: the parent, any time span. This class is a duration specified for one intervention.
- Latency BCSO:0227: delay from intervention to effect, not the span of application.
- Recovery horizon BCSO:0167 and Observation window BCSO:0230: spans for judging outcome or observing, not for applying the action.
- Stopping rule BCSO:0153: a condition that may end the intervention earlier; the duration is the planned span.

## 4. Necessary conditions
- Attached to one intervention.
- A specified span, either fixed or a declared end condition.

## 5. Required attributes
- `intervention_ref`, `start_anchor`, `span` with unit, or `end_condition`, `planned` versus `actual` flag, `time`.

## 6. Connections
- is_a BCSO:0222 Duration (RC-3.0 parent).
- starts at (BCSOR:069) BCSO:0220 Onset: the start of the maintenance infusion.
- ends at (BCSOR:069) BCSO:0221 Offset: the end of the infusion at 8 hours.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: minutes, hours, days.
- constrained by (BCSOR:018) BCSO:0153 Stopping rule: a transfusion is stopped early when an acute reaction is suspected.

## 7. Domain profile bindings
Not warranted: intervention duration is a neutral time span, and units are bound through the time unit rather than a separate code.

## 8. Physiological exemplar
In CRASH-2 the tranexamic acid maintenance dose was given over 8 hours after a 10-minute loading dose [S1, high]. In a passive leg raise, the effect on cardiac output is read within about one minute and the manoeuvre is short and reversible [S2, moderate].

## 9. Failure and pathophysiology
Too short a duration leaves the effect incomplete; too long adds exposure and harm. An unspecified duration leaves the intervention running by default, which is a common source of harm (a vasopressor infusion continued after the need has passed). [authoring judgment]

## 10. Observables and measurement
Planned duration is read from the order; actual duration from administration timestamps [S1, high] [authoring judgment].

## 11. Temporal behaviour
The class is itself temporal: a span anchored at onset; actual duration can be shorter than planned when a stopping rule fires. [authoring judgment]

## 12. Clinical reasoning use
Question: how long should this run, and what ends it? The error from ignoring the class is open-ended treatment with no planned review point. [authoring judgment]

## 13. Intervention and pharmacological evidence
The 8-hour maintenance infusion of tranexamic acid is the regimen tested in CRASH-2 [Evidence: RCT] [S1, high].

## 14. Non-biological realization
A time-boxed feature flag or a temporary firewall rule with an expiry. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A span D = t_end − t_start ≥ 0 in a time unit, or an end condition t_end = inf{t > t_start : C(x(t))}; actual duration D_actual = min(D_planned, t_stop − t_start) where t_stop is the first time a stopping rule fires.

## 16. Parameters and ranges
- tranexamic acid maintenance infusion | D_TXA | 8 | h | [S1, high]

## 17. Computational realization
A `Duration` attached to each intervention, with planned span or end condition. RT04 (type and unit checker) refuses spans without units; RT11 (monitor) raises a review obligation when a planned duration elapses or when an intervention has no end and no review point. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes intervention duration as an argument; it enters only through the monitoring and obligation terms of other predicates.

## 19. Executable check
`validate_duration(d)` refuses a span with no unit, refuses a negative span, and refuses an intervention with neither a span nor an end condition nor a review point.

## 20. Falsifier
If interventions with declared durations or review points ran past their need no less often than those without, the class would not be preventing open-ended exposure.

## 21. Competency questions
- How long is this intervention planned to run, and what ends it?
- Did it end as planned or because a stopping rule fired?

## 22. Axiom bindings
- A02 State-time binding: interventions are bound to time spans.
- A34 Semantic determinacy: spans declare units for deterministic validation.

## 23. Source register
- S1: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.
- S2: Monnet X et al., 2006, Passive leg raising predicts fluid responsiveness in the critically ill, Critical Care Medicine 34(5):1402 to 1407.

## 24. Known gaps and limitations
RC-3.0 C021 repointed the parent from "Temporal specification", which is not a registered class, to Duration (BCSO:0222), so the is_a link this record wanted now exists in the table; no BCSOR relation expresses subclass, so it is still carried in the front matter rather than as a link. BCSOR:069 is typed for states and processes, and is used here from a specification.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
