---
id: BCSO:0806
label: Detectable preclinical phase
module: M26
parent: BCSO:0229
constraints: A02, A12, A41, A45
predicates: none
links:
  - BCSOR:109 BCSO:0090 | phase of: the interval sits within the progression of the condition, between detectability and manifestation
  - BCSOR:074 BCSO:0797 | observed by: screening is the act that detects a condition within this phase
  - BCSOR:044 BCSO:0220 | precedes: the phase ends at the onset of manifestations
  - BCSOR:018 BCSO:0246 | constrained by: the phase begins only when the condition exceeds the test's detection limit
  - BCSOR:041 BCSO:0798 | requires precondition: secondary prevention needs a detectable preclinical phase to act in
  - BCSOR:102 BCSO:0087 | indicator of: the phase is the population-level counterpart of a latent failure present but not yet manifested
---
# BCSO:0806 Detectable preclinical phase

## 1. Identity
ID BCSO:0806, label Detectable preclinical phase, module M26 Population, Prevention & Functioning, parent BCSO:0229 Phase (RC-3.0 draft addition, Tier 3).
Definition: "A phase during which a condition is detectable by a test but has not yet produced manifestations."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity under the frozen reading of Phase BCSO:0229 ("defined interval or regime within a lifecycle, response, recovery, or progression"): a declared interval of a condition's course. It is test-relative, so it is a property of a condition-and-test pair rather than of the condition alone. [authoring judgment]

## 3. Scope and distinctions
Instances: a 3.2 cm abdominal aortic aneurysm found on screening ultrasound in an asymptomatic man; a screen-detected breast cancer before any lump is felt; raised HbA1c in the diabetic range before symptoms; a latent defect found by a test before any user-visible failure.
- Latency BCSO:0227: delay between an initiating event and a response; this class is an interval of a condition's own course.
- Latent failure BCSO:0087: a failure present but not manifested; the same idea at system level, but without the requirement that a test can detect it.
- Phase BCSO:0229 (parent): the genus.
- Terminal phase BCSO:0802: a different phase of the same lifecycle.
- Overdiagnosis BCSO:0392: the outcome assessment when the phase never would have ended in manifestation.

## 4. Necessary conditions
- A condition present in the system.
- No manifestations yet. If manifestations exist, the phase has ended.
- Detectability by a declared test. Before the test's detection limit is exceeded, the condition is present but the phase has not begun.

## 5. Required attributes
- `condition_ref`, `test_ref` and its detection limit, `phase_start` (first detectability) and `phase_end` (onset of manifestations) where known (A02), `sojourn_time` estimate with uncertainty, `reference_population` (A45).

## 6. Connections
- is_a BCSO:0229 Phase (release parent).
- phase of (BCSOR:109) BCSO:0090 Progression: an interval within the condition's course.
- observed by (BCSOR:074) BCSO:0797 Screening: the reading is that screening observes conditions in this phase.
- precedes (BCSOR:044) BCSO:0220 Onset: the phase ends where manifestations begin.
- constrained by (BCSOR:018) BCSO:0246 Detection limit: the phase's start is test-relative.
- requires precondition (BCSOR:041) BCSO:0798 Secondary prevention: without this phase there is no window to screen in.
- indicator of (BCSOR:102) BCSO:0087 Latent failure: the system-level counterpart.

## 7. Domain profile bindings
Not warranted: the phase is a reasoning construct about timing; clinical systems code the condition and the test result, not the interval, so no clean external code exists.

## 8. Physiological exemplar
Abdominal aortic aneurysm is the clearest case and joins the haemorrhage exemplar: an aneurysm is detectable by ultrasound for years before it ruptures, and rupture is the manifestation that kills. Screening men aged 65 to 74 reduced aneurysm-related mortality in the MASS trial [S2, moderate]. In breast cancer, estimated mean sojourn time in the detectable preclinical phase is of the order of a few years and rises with age, which is why screening intervals are set in years [S3, moderate].

## 9. Failure and pathophysiology
Reasoning failures live here. Lead time is the interval by which detection is advanced; comparing survival from diagnosis between screened and unscreened groups inflates apparent benefit by the lead time, and length bias oversamples slowly progressing conditions with long phases [S1, high] [S4, high]. A condition detected in this phase that would never have manifested is overdiagnosis BCSO:0392 [S4, high]. An interval case (manifesting between screens) shows the phase was shorter than the interval assumed [S1, high].

## 10. Observables and measurement
The phase's start is not observed directly; it is estimated from programme data by fitting sojourn-time distributions to detection rates and interval case rates, or from repeated tests in cohorts [S3, moderate]. Its end is observed as onset of manifestations. Both are interval-censored, so estimates carry wide uncertainty (A12) [authoring judgment].

## 11. Temporal behaviour
Length varies by condition and test, from weeks (acute infectious incubation detectable by PCR) to years (aneurysm, many cancers). Mean sojourn time sets the screening interval; a programme interval longer than the sojourn time produces interval cases [S1, high] [S3, moderate].

## 12. Clinical reasoning use
Questions: is there a window in which this condition can be found before harm, and how long is it? It decides whether screening is possible at all, sets the interval, and frames the interpretation of survival gains as possibly lead time rather than benefit [S1, high] [S4, high].

## 13. Intervention and pharmacological evidence
No intervention acts on the phase itself; interventions exploit it. Single-scan AAA screening in men aged 65 to 74 reduced aneurysm-related mortality [Evidence: RCT] [S2, moderate]. The requirement for a recognizable latent or early symptomatic stage is one of the Wilson and Jungner screening criteria [Evidence: expert consensus] [S5, high].

## 14. Non-biological realization
The window between the introduction of a latent defect and the first user-visible failure, during which tests, canaries or static analysis can find it. Its length sets the useful cadence of scanning, and a scan interval longer than the window lets defects reach users. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With first detectability at t_d and onset of manifestations at t_m, sojourn time S = t_m − t_d, treated as a random variable with distribution f_S (often exponential with mean S̄). Lead time L = t_m − t_screen for a case detected at t_screen ∈ (t_d, t_m); for an exponential sojourn, mean lead time equals S̄ for cases detected at a random time. Programme sensitivity and interval case rate relate to S̄ and the screening interval I: the probability of an interval case rises with I/S̄.

## 16. Parameters and ranges
- mean sojourn time in the detectable preclinical phase for breast cancer | S_bar_breast | a few years, rising with age | years | [S3, moderate]
- relation of lead time to sojourn time under an exponential model | L_mean | equal to mean sojourn time | years | [authoring judgment]
- screening interval relative to mean sojourn time | I_over_S | below 1 to limit interval cases | ratio | [S1, high]

## 17. Computational realization
A `Phase` record of type `detectable_preclinical` on a condition instance, with test reference, bounds and censoring flags. RT05 (semantic validator) refuses the phase on a case with recorded manifestations, and refuses a survival comparison from date of diagnosis between screened and unscreened cohorts without a lead-time adjustment; RT08 (planner) sets screening intervals from the sojourn-time estimate; RT11 (monitor) counts interval cases as evidence that the interval exceeds the phase. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names this class; a positive screen within the phase is evidence that P006 EvidenceSufficient weighs, but the phase itself is not a predicate subject.

## 19. Executable check
`validate_detectable_preclinical_phase(x)` refuses an instance where manifestations are recorded before the stated phase end, refuses one with no test and detection limit, and refuses a lead-time-naive survival benefit claim based on detection within the phase.

## 20. Falsifier
If a condition were detected by a test and never, in any case, went on to produce manifestations or to be detectable earlier than clinical presentation, there would be no phase for that condition and test; a screening programme with no stage shift and no mortality benefit is the observation that shows it.

## 21. Competency questions
- Does this condition have a detectable preclinical phase with this test, and how long is it?
- Is the screening interval shorter than the phase?
- Is an apparent survival gain explained by lead time?

## 22. Axiom bindings
- A02 State-time binding: the phase is an interval with declared bounds.
- A12 Uncertainty explicitness: sojourn estimates are interval-censored and report uncertainty.
- A41 Observation act/result separation: detectability is a property of a test act, not of the condition alone.
- A45 Reference contextuality: phase length is stated for a population and a test.

## 23. Source register
- S1: Raffle AE and Gray JAM, 2007, Screening: Evidence and Practice, Oxford University Press; lead time and length bias chapters; page to confirm.
- S2: Ashton HA et al. (Multicentre Aneurysm Screening Study Group), 2002, The Multicentre Aneurysm Screening Study (MASS) into the effect of abdominal aortic aneurysm screening on mortality in men: a randomised controlled trial, Lancet 360(9345):1531 to 1539.
- S3: Day NE and Walter SD, 1984, Simplified models of screening for chronic disease: estimation procedures from mass screening programmes, Biometrics 40(1):1 to 14.
- S4: Welch HG and Black WC, 2010, Overdiagnosis in cancer, Journal of the National Cancer Institute 102(9):605 to 613.
- S5: Wilson JMG and Jungner G, 1968, Principles and Practice of Screening for Disease, Public Health Papers 34, World Health Organization, Geneva.

## 24. Known gaps and limitations
Release finding: the phase is relative to a test, but the definition names only "a test", so the same condition has as many phases as it has tests, with different start times; the record carries the test reference as a required attribute to keep this explicit. Phase BCSO:0229 is an information content entity in RC-2.2, so an instance is a declared interval rather than a state of the patient, which reads oddly in "the patient is in the detectable preclinical phase". Observed by (BCSOR:074) is used from the phase to Screening with the "observed by" reading, where the relation is written one-way from an observation act; Screening BCSO:0797 asked for this link in its field 24. Wished relation: "window for" (phase to the intervention that exploits it); requires precondition is used from BCSO:0798 in reverse here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0: coherent specification only.
