---
id: BCSO:0222
label: Duration
module: M14
parent: Temporal specification
constraints: A02, A34, A43
predicates: none
links:
  - BCSOR:069 BCSO:0220 | starts at: a duration is measured from a declared onset
  - BCSOR:069 BCSO:0221 | ends at: a duration is measured to a declared offset or censoring time
  - BCSOR:079 BCSO:0242 | has unit: a duration carries a time unit
---
# BCSO:0222 Duration

## 1. Identity
ID BCSO:0222, label Duration, module M14 Temporal Semantics, RC-3.0 parent Temporal specification.
RC-3.0 definition: "Length of time over which a process, state, or intervention persists."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A temporal specification: a quantity of time attached to a bearer. Parent Temporal specification fits. A duration may be observed (how long hypotension lasted) or specified (an infusion to run for 10 minutes). [authoring judgment]

## 3. Scope and distinctions
An instance names a bearer (process, state or intervention), a length of time with unit, and the onset and offset (or censoring time) that bound it. Cumulative minutes with MAP under 65 mmHg during surgery, or 47 minutes from injury to arrival, are instances.
- Persistence BCSO:0226: a quality (how far something stays present over a defined interval), which can be a fraction; duration is a length.
- Intervention duration BCSO:0142: the specified length of an intervention; a narrower kind in M09.
- Latency BCSO:0227: the interval from an initiating event to a response, not the length of the response.
- Recovery horizon BCSO:0167 and Outcome horizon BCSO:0232: prospective intervals set in advance for evaluation; duration describes how long something lasted or is to last.
- Time constant BCSO:0228: a model parameter, not an observed length.

## 4. Necessary conditions
- A bearer that lasts over time.
- Declared start and end boundaries (or a censoring time).
- A time unit.

## 5. Required attributes
- `of_ref`, `onset_ref`, `offset_ref` or `censored_at`, `value`, `unit`, `cumulative` (contiguous or summed episodes), `threshold` when the bearer is a threshold-defined state.

## 6. Connections
- is_a Temporal specification (release parent, upper level).
- starts at (BCSOR:069) BCSO:0220 Onset: time of injury, start of hypotension.
- ends at (BCSOR:069) BCSO:0221 Offset: haemostasis, end of hypotension, or censoring at transfer.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: seconds, minutes, hours.
- Incoming: Process BCSO:0014, Perturbation BCSO:0061, Adaptation BCSO:0064 and Overload BCSO:0071 persist for it (BCSOR:070).

## 7. Domain profile bindings
Not warranted: duration is a generic quantity whose unit would bind through a units profile such as UCUM, which the unit-of-measure record owns, not this class.

## 8. Physiological exemplar
Duration of hypotension carries risk beyond its depth: in non-cardiac surgery, intraoperative mean arterial pressure under 55 mmHg was associated with acute kidney injury and myocardial injury, with risk rising with the time spent below that level, even for short exposures [S1, moderate]. In haemorrhage, the duration of hypoperfusion is what the oxygen debt and lactate integrate [S2, moderate].

## 9. Failure and pathophysiology
Reasoning fails when depth is judged without duration (a brief dip and a prolonged plateau at the same nadir are not equivalent) and when cumulative and contiguous durations are mixed [S1, moderate] [authoring judgment]. Durations also fail when their ends are censored and the censored value is read as the full value. [authoring judgment]

## 10. Observables and measurement
Computed as offset minus onset on one clock, or summed over episodes for cumulative exposure. With intermittent sampling at interval Δ, a computed duration is uncertain by up to about one Δ at each end; arterial-line data narrow this to seconds. [authoring judgment]

## 11. Temporal behaviour
Grows while the bearer persists; fixed once offset is reached; open (censored) while the bearer continues. [authoring judgment]

## 12. Clinical reasoning use
Question: how long has this lasted, contiguously and in total? Prolonged prehospital time, prolonged hypotension and prolonged vasopressor dependence each change risk [S1, moderate]. The error from ignoring the class is judging a state by its worst value alone.

## 13. Intervention and pharmacological evidence
Not warranted: duration is a measure of exposure; interventions with specified lengths are represented by Intervention duration BCSO:0142, not here.

## 14. Non-biological realization
Service-level outage minutes in an availability calculation, counted as cumulative downtime per month. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Contiguous: d = t_offset − t_onset. Cumulative under threshold θ: d_cum = ∫ 1[x(t) < θ] dt over the window; area under threshold: ∫ max(0, θ − x(t)) dt combines depth and duration. [authoring judgment]

## 16. Parameters and ranges
- MAP threshold below which time-dependent harm was observed in non-cardiac surgery | θ_MAP | 55 | mmHg | [S1, moderate]

## 17. Computational realization
A `Duration` value {of_ref, onset_ref, offset_ref or censored_at, value, unit, cumulative}. RT05 computes it from boundaries and passes it to persistence and burden calculations; RT03 enforces a time unit and refuses unit-less arithmetic (A34, A43). A censored duration is passed as a lower bound, not a value. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Duration in its release source basis; durations reach predicates only indirectly through horizons and persistence tests.

## 19. Executable check
`validate_duration(d)` requires a unit, a start boundary and an end boundary or censoring flag. It refuses negative values, refuses comparison with a threshold in an incompatible unit without conversion (A43), and refuses to report a censored duration as complete.

## 20. Falsifier
If outcome risk in a validated cohort depended only on nadir and not on time below threshold, the record's claim that duration carries independent information for this exemplar would be wrong.

## 21. Competency questions
- How long did this state last, contiguously and cumulatively?
- Is the duration complete or censored?
- Are depth and duration both represented?

## 22. Axiom bindings
- A02 State-time binding: duration is defined from time-indexed boundaries.
- A34 Semantic determinacy: duration needs a declared unit and value domain.
- A43 Unit compatibility: durations in minutes and hours must be converted before comparison.

## 23. Source register
- S1: Walsh M et al., 2013, Relationship between intraoperative mean arterial pressure and clinical outcomes after noncardiac surgery: toward an empirical definition of hypotension, Anesthesiology 119(3), 507 to 515.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; circulatory shock (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
The surgical hypotension evidence is observational and from a different setting than trauma; transfer to haemorrhage is by analogy. Overlap with Intervention duration BCSO:0142 is by design (subclass by meaning) but the RC-2.2 core, carried into RC-3.0 gives it parent Temporal specification rather than Duration, so the subclass link is not formal; reported as a release finding.
Source check 2026-12-18: Guyton and Hall (S2) does not frame lactate as integrating hypoperfusion duration in those terms; grade lowered from high to moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
