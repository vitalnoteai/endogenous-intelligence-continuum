---
id: BCSO:0221
label: Offset
module: M14
parent: Temporal boundary
constraints: A02, A12, A22, A47
predicates: none
links:
  - BCSOR:044 BCSO:0220 | follows: an offset follows the onset of the same episode
  - BCSOR:044 BCSO:0162 | precedes: an offset precedes any recurrence of the same condition
  - BCSOR:032 BCSO:0104 | has uncertainty: offsets are often right-censored or bracketed
---
# BCSO:0221 Offset

## 1. Identity
ID BCSO:0221, label Offset, module M14 Temporal Semantics, RC-3.0 parent Temporal boundary.
RC-3.0 definition: "Time or interval at which a state, process, manifestation, or condition ends under stated criteria."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A temporal boundary at the end of something, fixed by a stated criterion. Parent Temporal boundary fits. As with Onset, the criterion is part of the meaning: the offset of bleeding by surgical haemostasis differs from the offset by "no further transfusion needed". [authoring judgment]

## 3. Scope and distinctions
An instance names what ends, the criterion for "has ended", and a time or interval. Surgical control of a bleeding vessel, the last time systolic pressure was under 90 mmHg, and the end of a vasopressor infusion are instances.
- Onset BCSO:0220: the beginning boundary.
- Recovered state BCSO:0235 and Recovery criterion BCSO:0165: the end of a manifestation is not recovery; recovery needs criteria and a persistence horizon (A22, A47).
- Remission BCSO:0158: a state after offset of disease activity, with its own criteria.
- Persistence BCSO:0226: whether something stays present over an interval; an offset is where it stops.
- Duration BCSO:0222: the length between onset and offset.

## 4. Necessary conditions
- Something that ends.
- A stated end criterion, including any confirmation period (for example "no hypotension for 30 minutes").
- A time or an interval; an offset not yet observed is censored, not absent.

## 5. Required attributes
- `of_ref`, `criterion`, `confirmation_period`, `time` or `interval`, `censored` (boolean), `clock_source`, `basis`.

## 6. Connections
- is_a Temporal boundary (release parent, upper level).
- follows (BCSOR:044) BCSO:0220 Onset: an offset without a matching onset under a compatible criterion is malformed.
- precedes (BCSOR:044) BCSO:0162 Recurrence: a recurrence is defined only after a prior offset and a recovery or remission period.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: haemostasis is often inferred from stabilising haemoglobin, not seen.

## 7. Domain profile bindings
Not warranted: end times are recorded in profile-specific fields such as procedure end or infusion stop, and no single external code matches the neutral boundary.

## 8. Physiological exemplar
In haemorrhagic shock the clinically decisive offset is the end of active bleeding, achieved by surgical, endoscopic or angiographic control; the offset of hypotension can come earlier, from fluid and blood, while bleeding continues [S1, high]. A transient responder to a fluid bolus shows exactly this: hypotension ends, then returns, because the bleeding has not ended [S1, high].

## 9. Failure and pathophysiology
The main reasoning failure is reading the offset of a manifestation as the offset of the condition: blood pressure normalising after transfusion is not haemostasis, and the end of tachycardia during phase II sympathoinhibition is not recovery [S1, high] [S2, moderate]. Offsets are also often right-censored: the episode ends after the observation window closes or the patient is transferred. [authoring judgment]

## 10. Observables and measurement
Observed as the last record meeting the condition, or the first record meeting the end criterion after a confirmation period. Intermittent sampling places the true offset somewhere between the last positive and first negative sample. [authoring judgment]

## 11. Temporal behaviour
A boundary with an uncertainty interval. Confirmed offsets often need a waiting period, so an offset is known only after the fact, by the length of that period. [authoring judgment]

## 12. Clinical reasoning use
Question: has the thing actually stopped, by what criterion, and how do we know? The error from ignoring the class is declaring haemostasis or recovery when only a manifestation has ended [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: interventions act on the bleeding or the condition, not on its end boundary; the evidence belongs to those intervention records.

## 14. Non-biological realization
Incident resolution time in operations, distinguished from the time the alert cleared, with a confirmation period before closure. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
offset(x, c, w) = inf { t > onset : c_end(x, s) = true for all s ∈ [t, t + w] }, with confirmation period w; if no such t is observed before the window closes, offset is right-censored at the window end. [authoring judgment]

## 16. Parameters and ranges
Not warranted: confirmation periods for an offset depend on the condition and the profile, and no single value is supported for the neutral class.

## 17. Computational realization
An `Offset` boundary {of_ref, criterion, confirmation_period, interval, censored}. RT05 uses it to close episodes and compute durations; it is never sufficient input to the recovery evaluator, which needs P009's criteria over a horizon. RT11 keeps obligations open while the offset is censored. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Offset in its release source basis; P009 and P011 use horizons and criteria that an offset may start but cannot satisfy.

## 19. Executable check
`validate_offset(o)` requires a criterion, a matching earlier onset, and a time, interval or censored flag. It refuses an offset earlier than its onset, refuses a missing offset recorded as "ended" rather than censored, and refuses to emit a recovered status from an offset alone (A22).

## 20. Falsifier
If offsets of hypotension recorded under the stated criterion predicted haemostasis as well as direct confirmation did, across transient and sustained responders, the record's claim that manifestation offset and condition offset must be kept apart would be unnecessary in that profile.

## 21. Competency questions
- What ended, by what criterion, and when?
- Is the offset confirmed, inferred, or censored?
- Is this the offset of the condition or only of one manifestation?

## 22. Axiom bindings
- A02 State-time binding: the end of a state is a time index.
- A12 Uncertainty explicitness: a censored offset is not an ended episode.
- A22 Recovery persistence: offset of a manifestation does not satisfy recovery without criteria and horizon.
- A47 Recovery process/state distinction: the end of a deficit-producing process differs from a recovered state.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, response to initial fluid resuscitation (chapter/page not verified); verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): as for Onset, the parent Temporal boundary has no record in the 300-class registry. There is no relation from an offset to the criterion it meets other than BCSOR:050 meets recovery criterion, which would wrongly suggest recovery; a neutral "meets end criterion" relation would help.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
