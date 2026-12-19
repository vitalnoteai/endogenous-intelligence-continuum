---
id: BCSO:0249
label: Sampling process
module: M15
parent: Process
constraints: A12, A13, A37
predicates: none
links:
  - BCSOR:025 BCSO:0108 | a non-representative sampling process contributes to bias
  - BCSOR:069 BCSO:0230 | starts at: sampling is bounded by a declared observation window
  - BCSOR:054 BCSO:0172 | sampling is performed by an agent, a person or an automated system
---
# BCSO:0249 Sampling process

## 1. Identity
ID BCSO:0249, label Sampling process, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Process.
RC-3.0 definition: "A process that selects observations, entities, cases, time points, or signals from a larger target population or stream."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process. Parent fits. It selects what will be observed or retained; it does not observe a property itself. [authoring judgment]

## 3. Scope and distinctions
An instance is drawing an arterial blood specimen, setting a cuff to cycle every 5 minutes, digitizing an arterial waveform at a fixed rate, charting hourly vital signs, or enrolling patients into a trauma registry.
- Observation act BCSO:0236 and Measurement act BCSO:0237: observe a property; sampling chooses the feature, specimen or time point first.
- Selection mechanism BCSO:0258: the causal mechanism by which units enter data (in M16); a sampling process is one realization of it, and the causal consequences are analysed there.
- Data-generating process BCSO:0112: the whole process producing data, including sampling, measurement and recording.
- Missingness BCSO:0105: often a consequence of sampling decisions (values not taken), which may be informative.

## 4. Necessary conditions
- A declared target population or stream from which selection is made. Remove it and representativeness cannot be judged.
- A selection rule (random, systematic, convenience, triggered, clinician-driven).
- A time window or schedule.

## 5. Required attributes
- `target_population_or_stream`, `selection_rule`, `sampling_interval` or `rate`, `window_ref`, `performer_ref`, `specimen_type` where relevant, `known_selection_dependencies` (for example, sampled because the patient looked unwell).

## 6. Connections
- is_a Process (release parent, BCSO:0014).
- contributes to (BCSOR:025) BCSO:0108 Bias: clinician-triggered sampling, survivor-only registries and sparse cuff cycles all bias what the data show.
- starts at (BCSOR:069) BCSO:0230 Observation window: sampling occurs within a declared window (first hour of resuscitation, every 5 minutes for 2 hours).
- performed by (BCSOR:054) BCSO:0172 Agent: the nurse drawing blood, the monitor scheduling cuff cycles, the registry's data abstractor.
- Incoming: Measurement act BCSO:0237 follows it (BCSOR:044).

## 7. Domain profile bindings
ISO 19156 models sampling and samples (specimens, sampling features) explicitly, and SOSA has a Sampling class for the act of producing a sample [S1, high] [S2, high]. FHIR Specimen.collection carries specimen sampling [S3, high].

## 8. Physiological exemplar
In a haemorrhaging patient, an automated cuff cycling every 5 minutes can miss short hypotensive episodes that an arterial line sampling beat to beat would show [authoring judgment]. To reconstruct a signal without aliasing, it must be sampled at more than twice its highest frequency component [S4, high]. A trauma registry samples only patients who reach hospital, so prehospital deaths from exsanguination are absent from it, which shapes any statistic derived from it [S5, moderate].

## 9. Failure and pathophysiology
Sampling fails by undersampling (missed events, aliasing), by non-representative selection (sicker patients measured more often, so frequency itself carries information) [S6, moderate], by specimen handling errors (delay in analysis, venous rather than arterial), and by projection from sample to population without a model (A37). Missing samples must not be read as normal values (A12). [authoring judgment]

## 10. Observables and measurement
Sampling interval or rate (per minute, Hz), number of samples, specimen collection time, and inclusion criteria [S2, high]. The pattern and frequency of measurement in health records can be measured and analysed as data in its own right [S6, moderate].

## 11. Temporal behaviour
Defined by the schedule: continuous (waveform), periodic (cuff, hourly charting), event-triggered (lab draws when deterioration is suspected) [authoring judgment]. The interval must be short relative to the time scale of the change being tracked. [authoring judgment]

## 12. Clinical reasoning use
Question: what was not sampled, and would sampling have caught the change that matters? Ignoring it leads to "no hypotension recorded" read as "no hypotension", and to registry-derived survival figures applied to patients still in the field. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: sampling is an epistemic selection process; therapies act on the patient, and sampling choices are covered under monitoring obligations.

## 14. Non-biological realization
Telemetry downsampling in a monitoring system, or survey sampling of users of a service [S7, high]. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
A sampling design assigns inclusion probabilities π_i to units i of a population U (or sampling times t_k = t_0 + kΔ for a stream). Design-based estimators weight by 1/π_i [S7, high]. For a band-limited signal of maximum frequency f_max, sampling interval Δ must satisfy Δ < 1/(2·f_max) [S4, high].

## 16. Parameters and ranges
- Nyquist minimum sampling rate relative to highest signal frequency | f_s/f_max | more than 2 | ratio | [S4, high]
- automated cuff cycling interval during resuscitation | Δ_NIBP | about 1 to 5 | min | [authoring judgment]

## 17. Computational realization
A `SamplingProcess` descriptor attached to each series in RT06 (event-sourced state store), recording schedule and selection rule. RT05 (semantic validator) refuses population-level conclusions from a sample without a declared design or aggregation rule (A37), and refuses to fill gaps between samples with normal values. RT11 (monitor) can raise an obligation when the sampling interval is too long for the risk state. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes a sampling process as an argument; its effects reach predicates through missingness and evidence quality.

## 19. Executable check
`validate_sampling(series)` refuses a series with no declared selection rule or schedule, refuses an "absence of event" conclusion when the sampling interval is longer than the event duration the profile cares about, and refuses interpolation that inserts normal values across gaps.

## 20. Falsifier
If series with declared sampling designs led to no different conclusions than series without them, including in cases of clinician-triggered measurement, recording the sampling process would not earn its place.

## 21. Competency questions
- How often was blood pressure sampled, and could a hypotensive episode have been missed?
- Which population does this registry sample, and who is missing from it?
- Was the specimen arterial and analysed promptly?

## 22. Axiom bindings
- A12 Uncertainty explicitness: unsampled intervals are not normal values.
- A13 Provenance requirement: high-consequence evidence records how its sample was obtained.
- A37 Multi-scale consistency: sample statistics are projected to populations only through a declared design or model.

## 23. Source register
- S1: ISO 19156:2023, Geographic information, Observations, measurements and samples, 2nd edition, ISO/TC 211, sampling clauses (clause numbers not verified). Verified 2026-12-18.
- S2: W3C and OGC, 2017, Semantic Sensor Network Ontology (SOSA/SSN), Sampling and Sample classes, W3C Recommendation 19 October 2017.
- S3: HL7 International, FHIR Release 4 (v4.0.1, 2019), Specimen resource, Specimen.collection element. Verified 2026-12-18.
- S4: Shannon CE, 1949, Communication in the presence of noise, Proceedings of the IRE 37(1):10 to 21.
- S5: Hernán MA, Hernández-Díaz S and Robins JM, 2004, A structural approach to selection bias, Epidemiology 15(5):615 to 625.
- S6: Agniel D, Kohane IS and Weber GM, 2018, Biases in electronic health record data due to processes within the healthcare system: retrospective observational study, BMJ 361:k1479.
- S7: Cochran WG, 1977, Sampling Techniques, 3rd edition, New York, John Wiley and Sons (ISBN 0-471-16240-X); chapter/page not verified. Verified 2026-12-18.

## 24. Known gaps and limitations
The release definition joins two senses: physical sampling (a specimen) and statistical or signal sampling (cases, time points). Profiles may need to type them. The causal consequences of sampling belong to Selection mechanism BCSO:0258, but no relation joins a process to the mechanism it realizes; "realized in" (BCSOR:005) is for functions. Field 8's claim about cuff intervals missing events is authoring judgment, not a cited finding.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
