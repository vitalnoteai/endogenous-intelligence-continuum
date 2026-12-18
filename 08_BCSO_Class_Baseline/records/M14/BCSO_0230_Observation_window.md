---
id: BCSO:0230
label: Observation window
module: M14
parent: Temporal specification
constraints: A12, A42, A54
predicates: none
links:
  - BCSOR:001 BCSO:0101 | part of: an evidence set declares the window its items were drawn from
  - BCSOR:044 BCSO:0231 | precedes: the observation window closes before the decision horizon it informs opens
  - BCSOR:095 BCSO:0277 | aggregated by: observations inside the window are combined by a declared rule
---
# BCSO:0230 Observation window

## 1. Identity
ID BCSO:0230, label Observation window, module M14 Temporal Semantics, RC-3.0 parent Temporal specification.
RC-3.0 definition: "Interval over which observations are collected or aggregated for an inference."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A temporal specification attached to an inference: a declared interval and its aggregation. Parent Temporal specification fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the inference it serves, the start and end (fixed or sliding), the variables included, and the aggregation rule. "Urine output over the last 6 hours, averaged per kg per hour, for an AKI stage" is one.
- Decision horizon BCSO:0231: forward-looking interval of consequences; the observation window looks back.
- Outcome horizon BCSO:0232: when an outcome is evaluated; a window gathers inputs.
- Duration BCSO:0222: length of a bearer's existence; the window is a chosen interval for inference.
- Freshness BCSO:0110: how recent a single datum is; a window bounds which data count at all.

## 4. Necessary conditions
- An inference the window serves.
- A declared interval (fixed, sliding or event-anchored).
- An inclusion and aggregation rule for observations in it.

## 5. Required attributes
- `inference_ref`, `start`, `end` or `length` with `anchor`, `sliding` (boolean), `variables[]`, `aggregation_rule`, `min_observations`, `missing_data_rule`.

## 6. Connections
- is_a Temporal specification (release parent, upper level).
- part of (BCSOR:001) BCSO:0101 Evidence set: an evidence set without a window cannot be checked for staleness.
- precedes (BCSOR:044) BCSO:0231 Decision horizon: observe, then decide over the next interval.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: mean, worst value, last value, or count above threshold.
- Incoming: Utilization BCSO:0054 has its boundary condition here; Trend BCSO:0223, Rate of change BCSO:0224, Acceleration of change BCSO:0225 and Persistence BCSO:0226 are constrained by it.

## 7. Domain profile bindings
Not warranted: windows are defined inside specific criteria and scores, such as the KDIGO stages, and are bound through those criteria rather than as codes for the neutral class.

## 8. Physiological exemplar
KDIGO acute kidney injury criteria are defined by windows: a creatinine rise of at least 0.3 mg/dL within 48 hours, or to 1.5 times baseline within 7 days, or urine output below 0.5 mL/kg/h for 6 hours [S1, high]. In haemorrhage, the same patient can be "oliguric" over 1 hour and not over 6, so the window is part of the finding. [authoring judgment]

## 9. Failure and pathophysiology
Too short a window yields noise; too long a window hides recent deterioration under older normal data; a sliding window and a fixed window yield different alarms [authoring judgment]. Mixed windows (6-hour urine output against a 1-hour lactate) silently combine data of different age [authoring judgment] [S1, high].

## 10. Observables and measurement
Any repeated observation can be windowed. The relevant measurement properties are the window length relative to sampling interval and the number of valid observations inside it. [authoring judgment]

## 11. Temporal behaviour
Fixed windows are evaluated once; sliding windows are re-evaluated with each new datum and drop old data as they age out. [authoring judgment]

## 12. Clinical reasoning use
Question: which observations count for this inference? The error from ignoring the window is applying a criterion defined over 6 hours to 1 hour of data, or calling a state normal from data that have aged out [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: the window is a property of the inference, and interventions act on the patient, not on the interval chosen to observe it.

## 14. Non-biological realization
Sliding-window aggregation in streaming analytics and alerting (for example, error count over the last 5 minutes). Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
W = [t_end − L, t_end] for a sliding window of length L; the inferred quantity is y = A({x_i : t_i ∈ W}), with aggregation A and a minimum count n_min; if |{x_i ∈ W}| < n_min, y is UNKNOWN. [authoring judgment]

## 16. Parameters and ranges
- KDIGO creatinine rise window | W_cr | 48 | h | [S1, high]
- KDIGO creatinine relative rise window | W_cr_rel | 7 | days | [S1, high]
- KDIGO urine output window | W_uo | 6 | h | [S1, high]

## 17. Computational realization
An `ObservationWindow` {inference_ref, anchor, length, sliding, aggregation_rule, min_observations, missing_data_rule}. RT05 applies it before every windowed inference; RT03 records it in the evidence set; an insufficient window yields UNKNOWN (A12), and the aggregation rule is recorded so its loss is visible (A54). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Observation window in its release source basis; P006 checks freshness and scope of evidence, which a window helps define, but the RC-2.2 core, carried into RC-3.0 does not bind it here.

## 19. Executable check
`validate_window(w)` requires an inference, an interval with anchor, an aggregation rule and a minimum observation count. It refuses an inference when fewer than the minimum observations fall in the window, refuses to apply a criterion with a window shorter than the criterion defines, and refuses mixing windows without declaring each.

## 20. Falsifier
If AKI staging using arbitrary windows matched staging under the defined KDIGO windows in a validation cohort, the record's claim that the window is part of the finding would be wrong for that criterion.

## 21. Competency questions
- Which observations, from which interval, support this inference?
- Are there enough valid observations in the window?
- Does the window length match the criterion being applied?

## 22. Axiom bindings
- A12 Uncertainty explicitness: an under-filled window yields UNKNOWN, not normal.
- A42 Measurement determinacy: windowed measurements carry their time and context.
- A54 Aggregation transparency: aggregating within a window loses information and the rule must be declared.

## 23. Source register
- S1: Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group, 2012, KDIGO Clinical Practice Guideline for Acute Kidney Injury, Kidney International Supplements 2(1), 1 to 138.

## 24. Known gaps and limitations
A54 is written for cross-scale aggregation; applying it to temporal aggregation is a reasonable extension but not explicit in the text inherited from RC-2.2. The BCSOR:044 link to Decision horizon expresses typical order for prospective decisions; retrospective reviews may overlap the two.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
