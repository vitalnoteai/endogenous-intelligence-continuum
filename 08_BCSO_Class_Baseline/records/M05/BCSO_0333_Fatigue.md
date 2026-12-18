---
id: BCSO:0333
label: Fatigue
module: M05
parent: BCSO:0016
constraints: A02, A03, A08, A45
predicates: none
links:
  - BCSOR:044 BCSO:0053 | follows: fatigue follows a period of sustained load on the system
  - BCSOR:044 BCSO:0073 | precedes: fatigue precedes exhaustion if the load continues without recovery
  - BCSOR:111 BCSO:0025 | inhibits: fatigue impedes achieved functional performance at unchanged capability
  - BCSOR:022 BCSO:0042 | increases burden on: holding output constant while fatigued costs more control effort
  - BCSOR:111 BCSO:0668 | inhibits: sustained attention declines first and furthest under fatigue
  - BCSOR:028 BCSO:0513 | manifests as: in operators, fatigue manifests as a rising rate of error
---
# BCSO:0333 Fatigue

## 1. Identity
ID BCSO:0333, label Fatigue, module M05 Stress, Adaptation & Compensation, release parent BCSO:0016 System state, tier 2.
Release definition (RC-3.0 draft): "A recoverable state of declining performance capacity or rising effort cost resulting from sustained activity, distinct from exhaustion."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A system state, time-indexed, consistent with the parent System state BCSO:0016. It is not the activity that produced it, not the symptom reported, and not the performance decrement, which is its manifestation; the definition's "or" makes it a state that can be declared either on reduced capacity or on raised effort cost, which are different observables of one state. [authoring judgment]

## 3. Scope and distinctions
An instance names the system (a muscle, a person, a team), the sustained activity, the performance measure or effort measure that moved, and the recovery that returns it. Instances: skeletal-muscle fatigue during sustained contraction; vigilance decrement in a long monitoring task; a clinician at the end of a night shift; subjective fatigue as a symptom of anaemia or heart failure.
- Exhaustion BCSO:0073: reserve consumed, with function no longer maintainable. Fatigue is recoverable with rest at the same resource level; exhaustion is the end of the resource, which is the separating test the definition names explicitly.
- Overload BCSO:0071: demand exceeding capacity now. Fatigue is the accumulated consequence of having met demand for a long time, and can be present while current demand is low.
- Adaptive burden BCSO:0069 and Allostatic load BCSO:0070: long-run cost of repeated adaptation, over weeks to years. Fatigue is the hours-to-days state.
- Symptom BCSO:0190: "fatigue" as a reported complaint is an observation; the state is distinct (A03), which matters because the complaint and the measured decrement dissociate in both directions.
- Refractory state BCSO:0508 (M18): a short post-excursion window with a raised threshold, mechanistically specific and lasting milliseconds; fatigue is a graded state over minutes to days.
- Sleep deprivation is a cause and a recovery-debt mechanism, not this class; the resulting state is an instance of it.

## 4. Necessary conditions
- Sustained or repeated activity preceding the state: without it, reduced performance is some other state.
- A decline in performance capacity or a rise in effort cost for the same output, measured rather than assumed.
- Recoverability with rest over a declared horizon; if the decrement does not recover, the state is exhaustion or a deficit, not fatigue.
- A declared baseline for the same system (A45), since "declining" is a comparison.

## 5. Required attributes
- `system_ref`, `activity_description` with duration and intensity, `measure` (performance, effort or both) with baseline and current values, `recovery_horizon` and observed recovery, `modifiers` (sleep history, circadian phase, illness), `scale` (muscle, person, team), `time` (A02).

## 6. Connections
- is_a BCSO:0016 System state (release parent).
- follows (BCSOR:044) BCSO:0053 Load: the state arises from a period of sustained load.
- precedes (BCSOR:044) BCSO:0073 Exhaustion: without recovery, continued load carries fatigue into exhaustion.
- inhibits (BCSOR:111) BCSO:0025 Functional performance: achieved performance falls while the underlying capability is unchanged.
- increases burden on (BCSOR:022) BCSO:0042 Control effort: maintaining output under fatigue costs more effort, which is the second observable in the definition.
- inhibits (BCSOR:111) BCSO:0668 Attention: sustained attention is the function that degrades earliest and most measurably.
- manifests as (BCSOR:028) BCSO:0513 Error: at the operator level, the state shows up as errors and slowed responses.
- Incoming: Cognitive function BCSO:0308 is moderated by this class; Reserve mobilization BCSO:0068 and Recovery debt BCSO:0171 describe what rest has to repay.

## 7. Domain profile bindings
A clinical profile can bind the symptom: SNOMED CT and ICD-10 carry fatigue and malaise as findings (ICD-10 R53), which code the complaint rather than the measured state [S1, moderate]. Patient-reported instruments (for example FACIT-Fatigue) have their own identifiers and bind to Self-reported outcome BCSO:0369, which keeps the report separate from the state (A03).

## 8. Physiological exemplar
Skeletal muscle: during sustained maximal contraction, force falls while motor drive rises, with peripheral contributions (impaired excitation-contraction coupling, accumulation of inorganic phosphate, altered calcium handling) and a central contribution (reduced voluntary drive), and both recover over minutes to hours after the contraction stops [S2, high]. In the operator case, cumulative sleep restriction produces a near-linear, dose-dependent accumulation of lapses on a psychomotor vigilance task, and after about two weeks of 6 hours in bed per night performance approached the level seen after a night of total sleep deprivation, while subjective sleepiness ratings plateaued far below the objective decrement [S3, high]. In clinical work, interns on a schedule eliminating extended shifts made significantly fewer serious medical errors than on the traditional schedule [S4, high]. This is the honest exemplar for this class: the haemorrhage case touches it only through the fatigue of the team managing the patient.

## 9. Failure and pathophysiology
The state itself is physiological; the failures are in how it is handled. Self-assessment is unreliable: subjective sleepiness underestimates objective impairment, so a fatigued operator judges themselves fit [S3, high]. Compensation hides it: effort rises to hold output, so the output measure stays flat until effort reserve runs out and performance falls sharply, which is the compensation pattern of A07 in a cognitive setting [S2, high] [authoring judgment]. Clinically, persistent fatigue is dismissed as non-specific when it is the presenting feature of anaemia, heart failure, hypothyroidism or malignancy.

## 10. Observables and measurement
Performance side: psychomotor vigilance task lapses (reaction times above 500 ms) per 10-minute test, reaction-time distribution, error rate on the real task [S3, high]. Effort side: force or drive required for a fixed output, rated perceived exertion, pupillometric and heart-rate variability indices [S2, high]. Subjective side: validated scales, which must not be substituted for the performance measure (A03). Limits: practice effects, ceiling effects on easy tasks, and large between-person differences in vulnerability that are stable within a person [S3, high].

## 11. Temporal behaviour
Muscle fatigue develops over seconds to minutes of sustained contraction and recovers over minutes to hours [S2, high]. Cognitive fatigue within a shift develops over hours, interacts with circadian phase so that the decrement is worst in the early-morning trough, and accumulates across consecutive restricted nights without full recovery from a single night of extended sleep [S3, high]. Recoverability over a stated horizon is definitional and is the test against exhaustion.

## 12. Clinical reasoning use
Two questions. For the patient: is this fatigue a non-specific complaint or the manifestation of a specific deficit, and does it recover? For the system: is the person making this decision in a state where their error rate is elevated, and does the plan depend on vigilance that is not available? The error from ignoring the class is a safety-critical handoff or a high-stakes decision made at the bottom of the circadian trough with no recognition that error probability has risen [S3, high] [S4, high].

## 13. Intervention and pharmacological evidence
Scheduling is the intervention with the best evidence: eliminating extended work shifts reduced serious medical errors in intensive care interns [Evidence: RCT] [S4, high]. Strategic napping and recovery sleep restore vigilance performance, with recovery incomplete after a single night following chronic restriction [Evidence: RCT] [S3, high]. Caffeine transiently restores alertness and vigilance performance without restoring the underlying sleep need [Evidence: RCT] [S5, moderate]. Treating fatigue as a symptom means treating its cause (for example transfusion or iron for anaemia), and no general pharmacological treatment of fatigue is established [Evidence: expert consensus] [authoring judgment].

## 14. Non-biological realization
Performance drift over a long session that recovers after a reset: a service whose latency climbs with uncollected garbage or fragmented caches, a model session whose quality falls as the context fills and which is restored by starting a new one. The diagnostic signature is the same: output is held while an internal cost rises, until the cost cannot be paid. Mapping kind: analogy; TM0. [authoring judgment]

## 15. Mathematical representation
A two-process state model. Let F(t) be fatigue, accumulating with activity and decaying with rest: dF/dt = a * L(t) - b * F, where L(t) is load intensity and 1/b the recovery time constant. Achieved performance is P(t) = P_max * (1 - k * F(t)) + c * U(t), where U is compensatory effort and c its yield, which is why performance can stay flat while F rises: the effort term masks the capacity term until U reaches its ceiling. The distinction from exhaustion is a resource constraint: fatigue holds while integral of load minus recovery stays below the reserve, and exhaustion is the boundary where it does not. Recoverability is the statement that with L = 0, F decays to baseline with time constant 1/b.

## 16. Parameters and ranges
- psychomotor vigilance lapse threshold | RT_lapse | above 500 | ms | [S3, high]
- sleep restriction producing a vigilance decrement comparable to a night of total sleep deprivation after about two weeks | T_sleep | 6 (hours in bed per night) | h/night | [S3, high]
- recovery time constant of peripheral muscle fatigue after sustained contraction | tau_muscle | minutes to hours | min | [S2, high]
- circadian phase of worst vigilance performance | phi_trough | about 04:00 to 06:00 local biological time | clock hour | [S3, high]
- fatigue accumulation and recovery form | F(t) | dF/dt = a * L(t) - b * F | arbitrary units | [authoring judgment]

## 17. Computational realization
A `FatigueState` record `{system, activity_window, performance_measure with baseline, effort_measure, recovery_horizon, modifiers, time}`. RT11 (monitor) tracks performance and effort together and flags a rising effort at flat output as the early pattern rather than waiting for output to fall; RT07 (reasoning engine) carries operator fatigue as a context variable that raises the threshold for unsupervised action; RT05 (semantic validator) refuses to treat a subjective fatigue rating as a performance measurement. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It supplies a term to P003 StrainedCompensation, which is exactly the pattern of held output with elevated effort, and it belongs in the context read by P016 SafeAbstentionRequired, since operator fatigue raises the chance that a consequence-bearing action is taken on degraded evidence. [authoring judgment]

## 19. Executable check
`validate_fatigue(state)` refuses a fatigue claim with no baseline for the same system, refuses one whose only evidence is a self-report when a performance measure was available, and refuses to classify as fatigue a decrement that did not recover over the declared horizon, returning exhaustion or deficit as candidates instead. It returns UNKNOWN when activity duration is undocumented.

## 20. Falsifier
If a declared fatigue state did not recover towards baseline after the stated rest, with load removed and no new disease, the state was not fatigue in this class's sense. If performance and effort cost were both unchanged from baseline on measurement, a fatigue attribution based on report alone is unsupported for that system.

## 21. Competency questions
- Has performance fallen, has effort risen, or both, and against what baseline?
- Will rest of the stated duration return the system to baseline, and is that rest available?
- Should this decision wait, be checked by a second person, or be deferred because the operator is in this state?

## 22. Axiom bindings
- A02 State-time binding: fatigue is a state over an interval, meaningless without the activity and rest history that bracket it.
- A03 Observation-state separation: the reported symptom and the measured decrement are separate, and they dissociate in both directions.
- A08 Health beyond output: unchanged output does not mean the system is unaffected, because effort cost is the other observable.
- A45 Reference contextuality: the baseline is the same system's own prior performance, with circadian phase and sleep history declared.

## 23. Source register
- S1: World Health Organization, International Statistical Classification of Diseases and Related Health Problems, 10th revision, code R53 malaise and fatigue; version and page to confirm.
- S2: Gandevia SC, 2001, Spinal and supraspinal factors in human muscle fatigue, Physiological Reviews 81(4):1725 to 1789.
- S3: Van Dongen HPA, Maislin G, Mullington JM and Dinges DF, 2003, The cumulative cost of additional wakefulness: dose-response effects on neurobehavioral functions and sleep physiology from chronic sleep restriction and total sleep deprivation, Sleep 26(2):117 to 126.
- S4: Landrigan CP, Rothschild JM, Cronin JW et al., 2004, Effect of reducing interns' work hours on serious medical errors in intensive care units, New England Journal of Medicine 351(18):1838 to 1848.
- S5: Ker K, Edwards PJ, Felix LM, Blackhall K and Roberts I, 2010, Caffeine for the prevention of injuries and errors in shift workers, Cochrane Database of Systematic Reviews, CD008508.

## 24. Known gaps and limitations
Release finding: the parent System state BCSO:0016 is right, but the definition folds together two observables (falling capacity and rising effort cost) that dissociate in time, with effort rising first; a record cannot say which one an instance was declared on unless the required attributes force it, so the attribute list in field 5 does that work and the definition does not. The class also spans scales from a single muscle to a clinical team with no scale term in the definition, so A53-style scale binding is carried as a required attribute. The clinical symptom "fatigue" and this state class share a name and will be confused in any profile that does not bind the symptom to Symptom BCSO:0190; that is a naming risk the release should note. Wanted link: to Vigilance BCSO:0714 and Working memory BCSO:0715 in M23, which are the functions most clearly degraded; both are Tier 2 and in scope, but the honest relation ("degrades") does not exist, so BCSOR:111 inhibits was used for Attention BCSO:0668 only.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
