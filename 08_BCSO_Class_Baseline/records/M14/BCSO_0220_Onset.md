---
id: BCSO:0220
label: Onset
module: M14
parent: Temporal boundary
constraints: A02, A12, A13
predicates: none
links:
  - BCSOR:044 BCSO:0221 | precedes: the onset of an episode precedes its offset
  - BCSOR:032 BCSO:0104 | has uncertainty: many onsets are known only as an interval
  - BCSOR:060 BCSO:0196 | recorded in: the onset time and its criterion are documented
---
# BCSO:0220 Onset

## 1. Identity
ID BCSO:0220, label Onset, module M14 Temporal Semantics, RC-3.0 parent Temporal boundary.
RC-3.0 definition: "Time or interval at which a state, process, manifestation, or condition begins under stated criteria."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A temporal boundary: a time point or interval attached to something that begins. Parent Temporal boundary fits. The "under stated criteria" clause makes every onset partly a declaration: the same bleed has a different onset if the criterion is injury, first hypotension or first transfusion. [authoring judgment]

## 3. Scope and distinctions
An instance names what begins, the criterion for "has begun", and a time or interval. Time of injury as the onset of haemorrhage, first systolic pressure under 90 mmHg as the onset of hypotension, and "last known well" as the bounded onset of a stroke are instances.
- Offset BCSO:0221: the ending boundary under stated criteria.
- Temporal order BCSO:0219: ordinal comparison between two occurrents; onset is one boundary on one timeline.
- Latency BCSO:0227: interval from an initiating event to a response; the onset of the response is its end point.
- Precipitating event BCSO:0085: the event that triggers a condition; its time may coincide with, but is not, the onset of the condition.
- Phase BCSO:0229: an interval with its own onset and offset.

## 4. Necessary conditions
- Something that begins (state, process, manifestation, condition).
- A stated criterion for its beginning. Without it the time is uninterpretable.
- A time, or an interval bracketing the beginning when the exact time is unknown.

## 5. Required attributes
- `of_ref`, `criterion`, `time` or `interval[earliest, latest]`, `clock_source`, `basis` (observed, reported, inferred), `uncertainty`.

## 6. Connections
- is_a Temporal boundary (release parent, upper level).
- precedes (BCSOR:044) BCSO:0221 Offset: within one episode, under compatible criteria.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: an unwitnessed onset is an interval from last known well to first found abnormal.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation: time of injury in the prehospital record, symptom onset in the triage note.
- Incoming: Process BCSO:0014 and Decompensation BCSO:0074 start at it (BCSOR:069).

## 7. Domain profile bindings
Not warranted: onset time is recorded through many profile-specific fields (time of injury, symptom onset, last known well) and no single external code cleanly matches the neutral class.

## 8. Physiological exemplar
For a trauma patient the time of injury is the operational onset of haemorrhage. It anchors tranexamic acid timing: in the CRASH-2 trial, benefit on death due to bleeding was largest when the drug was given within one hour of injury, smaller between one and three hours, and treatment after three hours was associated with increased risk of death due to bleeding [S1, moderate].

## 9. Failure and pathophysiology
Onset is often unknown or wrongly anchored. Patients found down, intoxicated or with head injury cannot report it; prehospital times are estimated [authoring judgment]. In stroke, an unwitnessed onset must be taken as the time last known well rather than the time found, because the time found is a lower bound on elapsed time, not the onset [S2, high]. Anchoring to arrival time instead of injury time under-reports elapsed time and can place a time-limited treatment outside its window without anyone noticing. [authoring judgment]

## 10. Observables and measurement
Observed from witness report, emergency call time, device logs (first alarm), or the first record meeting the criterion. For criterion-based onsets (for example first SBP under 90 mmHg), the observed onset lags the true onset by up to one sampling interval: 3 to 5 minutes for intermittent cuff pressures, seconds for an arterial line. [authoring judgment]

## 11. Temporal behaviour
A boundary, so it has no duration of its own, but its uncertainty interval can shrink as evidence accrues (a later-found witness narrows a last-known-well interval). [authoring judgment]

## 12. Clinical reasoning use
Question: how long has this been going on, measured from what? Elapsed time since onset gates time-limited treatments (tranexamic acid, thrombolysis) and frames expected lactate and haemoglobin trajectories [S1, moderate] [S2, high]. The error from ignoring the class is using door time as onset.

## 13. Intervention and pharmacological evidence
Tranexamic acid in bleeding trauma patients should be given early; the CRASH-2 exploratory analysis supports giving it within three hours of injury and not starting it after three hours [Evidence: RCT] [S1, moderate]. Intravenous alteplase for ischaemic stroke is recommended within 4.5 hours of last known well, which makes the onset criterion decisive for eligibility [Evidence: guideline] [S2, high].

## 14. Non-biological realization
Incident start time in site reliability engineering, defined by a stated alert criterion and separate from the time of detection. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
onset(x, c) = inf { t : c(x, t) = true }, the first time criterion c holds for x. Under censoring, onset ∈ [t_last_negative, t_first_positive]. [authoring judgment]

## 16. Parameters and ranges
- tranexamic acid window from injury supported by CRASH-2 | T_txa | 3 | h | [S1, moderate]
- alteplase window from last known well | T_tpa | 4.5 | h | [S2, high]

## 17. Computational realization
An `Onset` boundary {of_ref, criterion, interval, basis, clock_source}. RT05 computes elapsed time from it for time-gated predicates; RT09 uses the latest-possible onset (the conservative end) when it gates a time-limited action; RT03 records which criterion produced it. A missing onset is UNKNOWN and blocks onset-gated actions rather than defaulting to arrival time (A12). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class in its release source basis; onset reaches predicates only as the start of the windows used by P009 and P011.

## 19. Executable check
`validate_onset(o)` requires a named criterion and either a time or an interval with a clock source. It refuses an onset with no criterion, refuses a point onset whose basis is "inferred" without an interval, and, when gating a time-limited action, refuses to use arrival time as a substitute for an unknown onset.

## 20. Falsifier
If, in a cohort with device-verified injury times, elapsed time computed from the recorded onset criterion did not predict the time-dependent effect seen in CRASH-2 any better than time from hospital arrival, the record's claim that onset must be anchored to the stated criterion would be unsupported for that use.

## 21. Competency questions
- What began, by what criterion, and when (or between when and when)?
- Is the patient still within the window for a time-limited treatment, using the conservative onset?
- Is the documented onset observed, reported or inferred?

## 22. Axiom bindings
- A02 State-time binding: the beginning of a state is a time index; this class supplies it.
- A12 Uncertainty explicitness: an unknown onset stays an interval or UNKNOWN, not a guessed point.
- A13 Provenance requirement: onsets gating high-consequence actions must record their source.

## 23. Source register
- S1: CRASH-2 collaborators, 2011, The importance of early treatment with tranexamic acid in bleeding trauma patients: an exploratory analysis of the CRASH-2 randomised controlled trial, Lancet 377(9771), 1096 to 1101.
- S2: Powers WJ et al., 2019, Guidelines for the early management of patients with acute ischemic stroke: 2019 update, American Heart Association/American Stroke Association, Stroke 50(12), e344 to e418.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the parent Temporal boundary is not itself a BCSO class in the 300-class registry, so onset and offset cannot be reasoned about through a shared parent record. The CRASH-2 timing result comes from an exploratory subgroup analysis and is graded moderate. Criterion choice (injury, first hypotension) is left to profiles.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
