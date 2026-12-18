---
id: BCSO:0700
label: Offline processing state
module: M23
parent: BCSO:0016
constraints: A02, A08, A53
predicates: none
links:
  - BCSOR:002 BCSO:0706 | has process: replay of recent activity sequences occurs mainly during the offline state (slow-wave sleep, quiet rest)
  - BCSOR:002 BCSO:0683 | has process: systems-level consolidation of new memory traces proceeds during the offline state
  - BCSOR:009 BCSO:0039 | regulated by: sleep pressure builds during wake and dissipates during sleep under homeostatic regulation (process S)
  - BCSOR:027 BCSO:0465 | moderated by: the circadian rhythm sets when the offline state can be entered and how deep it is (process C)
  - BCSOR:017 BCSO:0714 | replenishes: the offline state restores the vigilance that sustained wakefulness depletes
---
# BCSO:0700 Offline processing state

## 1. Identity
ID BCSO:0700, label Offline processing state, module M23 Cognition & Learning, parent BCSO:0016 System state. Tier 2, RC-3.0 draft addition.
Definition: "A recurring system state of reduced external input and output during which internal maintenance, consolidation and replay occur."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A recurring, time-indexed state of a whole system (organism, network, deployed model). Parent System state fits. The processes the definition names (maintenance, consolidation, replay) are not the state; they occur in it. [authoring judgment]

## 3. Scope and distinctions
An instance needs a bearer, a time interval, reduced external input and output against the active state, recurrence, and at least one internal process (maintenance, consolidation, replay) occurring in it. Human non-REM and REM sleep are the canonical instances [S1, high]; quiet wakeful rest with hippocampal sharp-wave ripples is a partial one [S3, moderate]; a nightly maintenance window in which a deployed model is retrained offline on logged data is a machine one.
- Arousal state BCSO:0630: graded global activation; sleep is a low-arousal state but also has its own internal processes. Test: is the defining feature internal work during disengagement, not just low readiness?
- Unconsciousness from sedation or coma: reduced input and output without the recurring internal processes; general anaesthesia and coma are not sleep [authoring judgment].
- Fatigue BCSO:0333: a state of declining performance that the offline state relieves.
- Endogenous rhythm BCSO:0465: the rhythm that times the state, not the state.

## 4. Necessary conditions
- Reduced coupling to external input and output, against the active state. A system fully engaged with its environment is not offline.
- Recurrence. A one-off shutdown is downtime, not an offline processing state.
- Internal processing that serves maintenance, consolidation or replay. Remove it and the state is merely inactive.

## 5. Required attributes
- `bearer_ref`, `interval` (onset, offset) (A02), `scale` (cortical region, organism, service) (A53).
- `substate` (NREM stage N1 to N3, REM, quiet wake; maintenance window).
- `processes_present[]`, `input_gating` (arousal threshold), `recurrence_period`, `quality` (duration, fragmentation).

## 6. Connections
- is_a BCSO:0016 System state.
- has process (BCSOR:002) BCSO:0706 Replay and BCSO:0683 Consolidation.
- regulated by (BCSOR:009) BCSO:0039 Homeostatic regulation: sleep pressure.
- moderated by (BCSOR:027) BCSO:0465 Endogenous rhythm: circadian timing.
- replenishes (BCSOR:017) BCSO:0714 Vigilance.

## 7. Domain profile bindings
Not warranted: sleep stages are scored under the AASM manual in a sleep-medicine profile, but no domain profile in this release defines that binding, and the class also covers machine maintenance windows.

## 8. Physiological exemplar
Human sleep alternates non-REM (with slow oscillations, spindles and hippocampal sharp-wave ripples) and REM in cycles of about 90 minutes; slow-wave sleep dominates early in the night [S1, high]. Hippocampal place-cell ensembles active during a task are reactivated during subsequent slow-wave sleep [S2, high], and suppressing ripples during post-training sleep impairs spatial memory in rats [S3, high]. In mice, the interstitial space of the cortex increased by about 60% during sleep, with faster clearance of injected beta-amyloid [S4, moderate]. Sleep pressure accumulates with wake and dissipates in sleep (process S), gated by a circadian process (process C) [S5, high].

## 9. Failure and pathophysiology
Restricting sleep to 6 hours a night for 14 days produced cumulative deficits in vigilant attention comparable to one to two nights of total deprivation, while subjects rated themselves only slightly sleepy [S6, high]. Sleep in intensive care is fragmented and short and is associated with delirium [authoring judgment]. Failure of sleep-dependent consolidation is one proposed route from poor sleep to impaired learning [S1, moderate]. Machine analogue: skipping maintenance windows accumulates stale indices and unconsolidated logs [authoring judgment].

## 10. Observables and measurement
Polysomnography (EEG, EOG, EMG) scored in 30-second epochs into wake, N1, N2, N3 and REM; actigraphy for duration and timing; sleep diaries [S1, high]. For machines: logged maintenance-window start and end and jobs completed. [authoring judgment]

## 11. Temporal behaviour
Recurs daily in humans under circadian control, with about 90-minute internal cycles [S1, high] [S5, high]. Sleep debt accumulates across nights of restriction [S6, high]. Recovery of vigilance after restriction can take more than one recovery night [S6, moderate].

## 12. Clinical reasoning use
Question: has this patient (or this clinician) had enough offline time for maintenance and consolidation? It flags sleep disruption as a modifiable delirium risk in hospital, a cause of impaired learning in rehabilitation and of errors in staff on extended shifts. Ignoring it treats sleep as idle time to be cut, or treats sedation as sleep. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Cognitive behavioural therapy for insomnia is recommended as initial treatment for chronic insomnia disorder in adults [Evidence: guideline] [S7, high].
- A multicomponent hospital programme including a non-pharmacological sleep protocol reduced incident delirium in older inpatients (9.9% versus 15.0%) [Evidence: RCT] [S8, high].
- Adults are recommended to sleep at least 7 hours per night on a regular basis [Evidence: expert consensus] [S9, high].

## 14. Non-biological realization
Scheduled maintenance windows; offline training phases and batch consolidation of logged experience into model weights; generative replay of past tasks during offline updates to reduce forgetting in continual learning [S10, moderate]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Two-process model: during wake S(t) = S_max − (S_max − S_0)·e^{−t/τ_w}; during sleep S(t) = S_0·e^{−t/τ_s}; sleep is entered when S exceeds an upper threshold that oscillates with circadian process C(t) and ended when S falls below a lower one [S5, high]. A machine offline state is a scheduled interval [t_on, t_off] with input gate g_in = 0 and a queue of maintenance jobs. [authoring judgment]

## 16. Parameters and ranges
- human NREM-REM cycle length | T_cycle_sleep | about 90 | min | [S1, high]
- recommended minimum adult sleep per night | T_sleep_min | 7 | h | [S9, high]
- sleep restriction dose that produced cumulative vigilance deficits over 14 days | T_sleep_restricted | 6 | h per night | [S6, high]
- increase in cortical interstitial space during sleep in mice | ΔV_isf_sleep | about 60 | % | [S4, moderate]
- homeostatic sleep pressure | S | form: saturating rise in wake, exponential decay in sleep | dimensionless | [S5, high]

## 17. Computational realization
An `OfflineState` interval on a system timeline with substate, input gating and processes run. RT06 (event-sourced state store) records the intervals so offline time can be summed over a window; RT11 (monitor) flags insufficient or fragmented offline time (patient sleep, staff duty hours, skipped maintenance windows); RT09 (assurance kernel) treats offline model updates as model changes requiring version and validation. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P014 VersionClosed applies when offline consolidation changes a deployed model; the offline window must end with a closed version.

## 19. Executable check
Given an instance, verify interval, reduced input and output relative to an active reference, recurrence and at least one internal process. It refuses to classify sedation or coma as an offline processing state without evidence of the internal processes, refuses an interval with no recurrence, and refuses overlapping offline and fully active states for the same bearer and scale.

## 20. Falsifier
If memory retention after sleep were no better than after equal wake time across tasks and studies, and ripple suppression did not impair memory, the consolidation and replay functions attributed to this state would be wrong [S1, high] [S3, high].

## 21. Competency questions
- How much offline time has this system had in the last 24 hours, and how fragmented was it?
- Which internal processes are expected to run in this state?
- Is reduced vigilance or learning explained by insufficient offline time?

## 22. Axiom bindings
- A02 State-time binding: the state is an interval with onset and offset.
- A08 Health beyond output: a system producing no external output can be doing necessary internal work.
- A53 Scale binding: local sleep-like cortical states, whole-organism sleep and service maintenance windows are different claims.

## 23. Source register
- S1: Rasch B and Born J, 2013, About sleep's role in memory, Physiological Reviews 93(2):681 to 766.
- S2: Wilson MA and McNaughton BL, 1994, Reactivation of hippocampal ensemble memories during sleep, Science 265(5172):676 to 679.
- S3: Girardeau G, Benchenane K, Wiener SI, Buzsáki G and Zugaro MB, 2009, Selective suppression of hippocampal ripples impairs spatial memory, Nature Neuroscience 12(10):1222 to 1223.
- S4: Xie L et al., 2013, Sleep drives metabolite clearance from the adult brain, Science 342(6156):373 to 377.
- S5: Borbély AA, 1982, A two process model of sleep regulation, Human Neurobiology 1(3):195 to 204.
- S6: Van Dongen HPA, Maislin G, Mullington JM and Dinges DF, 2003, The cumulative cost of additional wakefulness: dose-response effects on neurobehavioral functions and sleep physiology from chronic sleep restriction and total sleep deprivation, Sleep 26(2):117 to 126.
- S7: Qaseem A et al., 2016, Management of chronic insomnia disorder in adults: a clinical practice guideline from the American College of Physicians, Annals of Internal Medicine 165(2):125 to 133.
- S8: Inouye SK et al., 1999, A multicomponent intervention to prevent delirium in hospitalized older patients, New England Journal of Medicine 340(9):669 to 676.
- S9: Watson NF et al., 2015, Recommended amount of sleep for a healthy adult: a joint consensus statement of the American Academy of Sleep Medicine and Sleep Research Society, Sleep 38(6):843 to 844.
- S10: Shin H, Lee JK, Kim J and Kim J, 2017, Continual learning with deep generative replay, Advances in Neural Information Processing Systems 30.

## 24. Known gaps and limitations
- The ICU sleep and delirium association in field 9 is marked authoring judgment; a specific source (for example the SCCM PADIS guideline, Devlin JW et al. 2018) could be added after checking.
- Release finding: the definition requires that consolidation and replay "occur"; whether they occur is an empirical question for a given substate (REM's role in consolidation is debated). Field 19 requires evidence of at least one internal process rather than all three.
- Wanted class: Sleep as a named subclass (clinical profiles need it); currently only this neutral class exists.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
