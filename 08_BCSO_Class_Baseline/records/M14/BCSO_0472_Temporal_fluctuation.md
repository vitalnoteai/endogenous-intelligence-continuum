---
id: BCSO:0472
label: Temporal fluctuation
module: M14
parent: BCSO:0224
constraints: A02, A41, A44, A45
predicates: none
links:
  - BCSOR:117 BCSO:0017 | quality of: fluctuation inheres in a declared state variable or finding (level of consciousness, attention, motor function, oxygen saturation) over a stated interval
  - BCSOR:106 BCSO:0384 | satisfies: a fluctuating course over hours satisfies the fluctuation criterion in the case definition of delirium (Confusion Assessment Method feature 1, DSM-5 criterion B)
  - BCSOR:105 BCSO:0456 | triggers: a fluctuating variable triggers repeated reassessment at stated intervals, because one reading does not represent the interval
  - BCSOR:018 BCSO:0230 | constrained by: fluctuation can be established only over an observation window that contains several observations; it is a property of a series, not of a value
  - BCSOR:066 BCSO:0213 | has boundary condition: fluctuation is claimed only when the variation exceeds measurement uncertainty and is not explained by measurement artifact, posture, activity or a known periodic rhythm
  - BCSOR:025 BCSO:0388 | repeated variation contributes to diagnostic error when a single normal observation of a fluctuating variable is taken to exclude the condition
---
# BCSO:0472 Temporal fluctuation

## 1. Identity
ID BCSO:0472, label Temporal fluctuation, module M14 Temporal Semantics, release parent BCSO:0224 Rate of change, tier 3.
Release definition (RC-3.0 draft): "A quality of a variable or state that varies repeatedly in level or presence over a stated interval without a consistent trend."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality of a variable or state over an interval, carried by a series of observations rather than by any one of them. The release parent Rate of change BCSO:0224 is a poor fit: fluctuation is not a rate, and its defining feature is the absence of a consistent first-order direction; a quality parent alongside Trend BCSO:0223 and Persistence BCSO:0226 would be cleaner (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the variable or finding, the interval, the number and timing of observations, the magnitude of swing, and whether the variation is in level (severity) or in presence (the finding comes and goes). The fluctuating level of consciousness and attention of delirium, the fluctuating cognition of dementia with Lewy bodies, wearing-off motor fluctuations in Parkinson's disease, and fatigable weakness in myasthenia gravis are instances.
- Trend BCSO:0223: a consistent direction over the interval; fluctuation is its complement at the same scale, and the two can coexist at different scales (a fluctuating variable on a downward trend).
- Persistence BCSO:0226: the extent to which a state stays present; a fluctuating finding is intermittently present, so it has low persistence at fine time scales and may still be present across the interval.
- Endogenous rhythm BCSO:0465, Circadian rhythm BCSO:0471 and Ultradian rhythm BCSO:0473: periodic variation with a period; fluctuation has no consistent period, and a rhythm misread as fluctuation (or the reverse) is a common error.
- Regulated variability BCSO:0319: structured variation that reflects intact regulation; clinical fluctuation is usually the opposite, a sign of instability, so the two must not be conflated.
- Noise BCSO:0107: unstructured variation that obscures the signal; noise is a property of the measurement or of irrelevant variation, whereas fluctuation here is a property of the patient's state.
- Measurement artifact BCSO:0364: apparent variation created by the measurement process; excluded before fluctuation is asserted.
- Relapse BCSO:0168 and Recurrence BCSO:0162: discrete returns of a condition after recovery, with defined criteria; fluctuation is variation within an episode.

## 4. Necessary conditions
- A declared variable or finding and a declared interval.
- At least three observations in the interval showing repeated change of direction in level or presence.
- No consistent trend over the interval at the declared scale.
- Variation larger than the measurement uncertainty and not attributable to artifact or to a known periodic rhythm.

## 5. Required attributes
- `variable_ref` or `finding_ref`, `interval` with start and end (A02), `observations` (values with times), `observer` and `procedure` (A44; fluctuation detected by nursing observation differs from that detected by continuous monitoring), `swing_magnitude`, `kind` (level or presence), `periodicity_excluded` (yes/no, with method), `measurement_uncertainty` (A41 separates the observation act from the state it reports), `reference_context` (A45).

## 6. Connections
- is_a BCSO:0224 Rate of change (release parent; poor fit, see field 2).
- quality of (BCSOR:117) BCSO:0017 State variable.
- satisfies (BCSOR:106) BCSO:0384 Case definition: the delirium fluctuation criterion.
- triggers (BCSOR:105) BCSO:0456 Reassessment.
- constrained by (BCSOR:018) BCSO:0230 Observation window.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: artifact, posture, activity and rhythm excluded.
- contributes to (BCSOR:025) BCSO:0388 Diagnostic error: the single-normal-reading trap.
- Related, not linked: Trend BCSO:0223 and Persistence BCSO:0226 are the sibling temporal qualities; Regulated variability BCSO:0319 is the physiological, non-pathological case.

## 7. Domain profile bindings
Not warranted: fluctuation as a temporal quality has no code of its own; the conditions defined partly by it (delirium, dementia with Lewy bodies) are coded as conditions in clinical terminologies within a clinical profile.

## 8. Physiological exemplar
Delirium: acute onset and a fluctuating course is the first feature of the Confusion Assessment Method diagnostic algorithm, which requires it together with inattention, plus either disorganized thinking or an altered level of consciousness [S1, high]; fluctuation over the course of a day is also part of the DSM-5 criteria for delirium [S2, high]. Because the patient can be lucid when assessed, guidelines recommend repeated structured screening rather than a single assessment, and recommend asking those who have observed the patient over time [S3, moderate]. Dementia with Lewy bodies: fluctuating cognition with pronounced variation in attention and alertness is a core clinical feature of the consensus criteria [S4, high]. Parkinson's disease: motor fluctuations (wearing-off, on-off) emerge after years of levodopa treatment as the duration of benefit from each dose shortens [S5, moderate]. Myasthenia gravis: weakness fluctuates with activity and improves with rest, so examination findings differ between morning and evening [S6, moderate]. In the haemorrhage and shock exemplar, intermittent episodes of hypotension between normal readings are a fluctuation in presence, and a single normal blood pressure between episodes does not exclude ongoing bleeding [authoring judgment].

## 9. Failure and pathophysiology
The characteristic reasoning failure is interpreting a single observation of a fluctuating variable as representative, so a lucid interval leads to "not delirious", a normal blood pressure between episodes to "stable", and a good morning examination to "no myasthenia" [S1, high] [S3, moderate] [authoring judgment]. The opposite failure is calling rhythmic or artefactual variation "fluctuation", which produces spurious instability. Documentation failure: fluctuation is lost when only the latest value is carried forward in a summary or handoff, which is why the series, not the value, must travel [authoring judgment].

## 10. Observables and measurement
Repeated structured observation over the interval: serial screening instruments (for example the Confusion Assessment Method or its intensive care version, applied at least once per shift), continuous monitoring series, patient or carer diaries for motor and symptom fluctuations, and fatigability testing on examination [S1, high] [S3, moderate] [S5, moderate] [S6, moderate]. Quantitatively, swing magnitude (range or interquartile range over the interval), number of direction changes, and proportion of the interval in which the finding is present; variation is compared against the measurement uncertainty before being called fluctuation [authoring judgment].

## 11. Temporal behaviour
Clinically important fluctuation runs on time scales from minutes (level of consciousness, blood pressure between episodes) through hours (delirium over a day, wearing-off between doses) to days. The scale must be declared, because a series that fluctuates hour by hour can carry a consistent trend over a week [authoring judgment].

## 12. Clinical reasoning use
Question: does this variable vary within the interval, and is one observation enough? Fluctuation decides observation frequency, who must be asked (the people who watched the patient over the interval, not only the examiner), and the weight a single normal result carries. It is also a positive diagnostic criterion in delirium and dementia with Lewy bodies, so its absence counts against those diagnoses. Ignoring it produces both missed delirium and false reassurance. [authoring judgment]

## 13. Intervention and pharmacological evidence
Repeated, structured screening for delirium (rather than a single assessment) in patients at risk is recommended in guidance on the recognition and management of delirium in hospital, on the grounds that the course fluctuates [Evidence: guideline] [S3, moderate]. Adjusting dose frequency or formulation for wearing-off motor fluctuations in Parkinson's disease targets the fluctuation itself rather than the mean effect [Evidence: expert consensus] [S5, moderate].

## 14. Non-biological realization
Intermittently failing (flapping) service health checks and unstable model outputs on near-identical inputs: a single successful probe does not establish health, so monitoring uses repeated probes over a window and counts state changes [authoring judgment]. Mapping kind: functional (same inferential structure: a property of a series, where one sample is uninformative); no claim about mechanism, TM0.

## 15. Mathematical representation
Let x(t_1), …, x(t_n) be observations in the interval [T0, T1]. Fluctuation is asserted when the number of sign changes of the first differences, S = #{i: sign(x_{i+1} − x_i) ≠ sign(x_i − x_{i−1})}, is substantial relative to n, while the fitted linear slope over the interval is not significantly different from zero (no consistent trend) [authoring judgment]. Magnitude: range R = max x − min x, compared against the measurement uncertainty u (fluctuation requires R ≫ u) [authoring judgment]. For a binary finding, fluctuation in presence is the number of transitions between present and absent and the duty fraction p = (time present)/(T1 − T0) [authoring judgment]. Periodicity is excluded by showing no dominant peak in the periodogram of the series at the relevant band [authoring judgment].

## 16. Parameters and ranges
- minimum observations in the interval to assert fluctuation | n_min_obs | at least 3 | observations | [authoring judgment]
- recommended delirium screening frequency in at-risk inpatients | f_screen_delirium | at least once per shift (about every 8 to 12 h) | per shift | [S3, moderate]
- swing magnitude relative to measurement uncertainty | R_over_u | above 3 (recommended threshold) | dimensionless | [authoring judgment]
- duty fraction of an intermittently present finding | p_present | (time present)/(interval length) | dimensionless | [authoring judgment]

## 17. Computational realization
A `Fluctuation` quality computed over a series `{variable_ref, interval, observations, swing, direction_changes, kind, periodicity_excluded, uncertainty, procedure}`, attached to the variable rather than to any value. RT06 (event-sourced state store) keeps the series so the quality can be recomputed; RT05 (semantic validator) refuses a fluctuation claim from fewer than the declared minimum observations and refuses a "condition excluded" conclusion based on one observation of a variable marked fluctuating; RT11 (monitor) counts direction changes and raises fluctuation as a finding; RT12 (provenance and replay) keeps the series with its observers and times so a handoff carries the course, not only the latest value. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Temporal fluctuation in its source basis; its main effect is to require reassessment, which is expressed through P017 ReassessmentRequired on the state, not through this class as an argument.

## 19. Executable check
`check_fluctuation(f)` refuses an assertion made from fewer than three observations or from a single value, refuses one whose swing does not exceed the declared measurement uncertainty, refuses one where a periodic rhythm of the relevant period has not been excluded, and refuses a conclusion that a condition is absent when it rests on one observation of a variable declared fluctuating.

## 20. Falsifier
If dense observation over the declared interval showed a consistent monotone trend, a dominant period, or variation no larger than the measurement uncertainty, the fluctuation claim for that variable and interval would be wrong.

## 21. Competency questions
- Does this variable fluctuate over the interval, and how large are the swings?
- Is one normal observation enough to exclude the condition here?
- Is this variation fluctuation, a rhythm, a trend, or measurement artifact?

## 22. Axiom bindings
- A02 State-time binding: every observation in the series carries its time, and the quality carries its interval.
- A41 Observation act/result separation: variation in results is separated from variation in the state, so artifact is excluded before fluctuation is asserted.
- A44 Procedure dependence: who observed, how often and with what instrument determines what fluctuation can be detected.
- A45 Reference contextuality: a value within the reference interval at one moment does not characterise a fluctuating variable.

## 23. Source register
- S1: Inouye SK, van Dyck CH, Alessi CA, Balkin S, Siegal AP and Horwitz RI, 1990, Clarifying confusion: the Confusion Assessment Method, Annals of Internal Medicine 113(12):941 to 948.
- S2: American Psychiatric Association, 2013, Diagnostic and Statistical Manual of Mental Disorders, 5th edition, American Psychiatric Publishing; delirium criteria; page to confirm.
- S3: National Institute for Health and Care Excellence, 2010 (updated 2023), Delirium: prevention, diagnosis and management in hospital and long-term care (CG103), NICE; recommendations on assessment; recommendation numbers to confirm.
- S4: McKeith IG, Boeve BF, Dickson DW et al., 2017, Diagnosis and management of dementia with Lewy bodies: fourth consensus report of the DLB Consortium, Neurology 89(1):88 to 100.
- S5: Fox SH, Katzenschlager R, Lim SY et al., 2018, International Parkinson and Movement Disorder Society evidence-based medicine review: update on treatments for the motor symptoms of Parkinson's disease, Movement Disorders 33(8):1248 to 1266.
- S6: Gilhus NE, 2016, Myasthenia gravis, New England Journal of Medicine 375(26):2570 to 2581.

## 24. Known gaps and limitations
Release finding: the parent Rate of change BCSO:0224 does not fit. Fluctuation is defined by repeated change of direction and the absence of a consistent trend, so it is a sibling of Trend BCSO:0223 and Persistence BCSO:0226 (both qualities of a series), not a kind of rate. A plain Quality parent, with the temporal qualities grouped, would be better; this is the clearest parent problem found in the Tier 3 M14 set. The definition also leaves the scale implicit: "without a consistent trend" is true only at a declared scale, and the record adds that requirement. The quantitative criteria in fields 15 and 16 (three observations, swing above three times the measurement uncertainty) are authoring judgment, not sourced thresholds; a profile should set them per variable. The NICE recommendation numbers and the DSM-5 page were not checked in this session. Wanted relation: "course of / has course" from a condition to the temporal quality of its presentation; BCSOR:106 satisfies a case definition is used instead, which captures only the diagnostic-criterion use.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 3. CM0: coherent specification only, not independently reviewed or tested.
