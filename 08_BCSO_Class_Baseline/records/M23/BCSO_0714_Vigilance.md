---
id: BCSO:0714
label: Vigilance
module: M23
parent: BCSO:0048
constraints: A02, A32, A44
predicates: none
links:
  - BCSOR:113 BCSO:0052 | defined against: vigilance is the capacity to meet the demand of detecting rare relevant signals over a stated period
  - BCSOR:111 BCSO:0333 | inhibited by: time on task, fatigue and sleep loss reduce vigilance (vigilance decrement)
  - BCSOR:121 BCSO:0630 | modulated by: arousal state sets the level from which sustained detection can be maintained
  - BCSOR:025 BCSO:0513 | lapses of vigilance contribute to errors (missed signals, slips on extended shifts)
---
# BCSO:0714 Vigilance

## 1. Identity
ID BCSO:0714, label Vigilance, module M23 Cognition & Learning, parent BCSO:0048 Capacity. Tier 2, RC-3.0 draft addition.
Definition: "The capacity to sustain attention and detect infrequent relevant signals over extended periods."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A capacity: the feasible level of a function (sustained detection) under declared conditions and time horizon. Parent Capacity fits; the horizon ("extended periods") is part of the definition. [authoring judgment]

## 3. Scope and distinctions
An instance needs an agent or detector, a signal class with its rate, a period, conditions (time of day, sleep history, load), and a performance measure (hit rate, false alarms, reaction time, lapses). Radar observers detecting rare double jumps of a clock hand over two hours [S1, high]; a night-shift nurse noticing a slowly falling blood pressure on a monitor; a fatigue-monitoring system in a vehicle are instances.
- Attention BCSO:0668: selection at a moment; vigilance is the capacity to sustain it over time for rare signals. Test: does performance depend on time on task with rare signals?
- Arousal state BCSO:0630: a modulatory state; vigilance is a capacity that depends on it.
- Fatigue BCSO:0333: the state that reduces vigilance.
- Monitoring plan BCSO:0406: a specification of what to observe and when; vigilance is the human or machine capacity that carries it out.

## 4. Necessary conditions
- Infrequent relevant signals. With frequent signals the task measures speed or attention, not vigilance.
- Extended duration. Detection over seconds does not test the capacity.
- A performance measure over time. Without one, vigilance is asserted, not shown (A44).

## 5. Required attributes
- `agent_or_detector_ref`, `signal_class` and `signal_rate`, `period` (A02).
- `conditions` (time of day, hours awake, prior sleep, workload), `measure` and `procedure` (A44).
- `performance` (hit rate, lapses, false alarms, reaction time) as a function of time on task.

## 6. Connections
- is_a BCSO:0048 Capacity.
- defined against (BCSOR:113) BCSO:0052 Demand.
- inhibited by (BCSOR:111) BCSO:0333 Fatigue.
- modulated by (BCSOR:121) BCSO:0630 Arousal state.
- contributes to (BCSOR:025) BCSO:0513 Error: through its lapses.
- Incoming: Offline processing state BCSO:0700 replenishes it.

## 7. Domain profile bindings
Not warranted: vigilance is measured with research and occupational tests such as the psychomotor vigilance task, which have no terminology code in any domain profile of this release.

## 8. Physiological exemplar
In the Mackworth clock test, detection of rare signals fell within the first half hour and continued to decline over two hours (vigilance decrement) [S1, high]. Vigilance tasks are effortful and stressful, not under-stimulating, and the decrement reflects depletion of resources [S2, moderate]. The psychomotor vigilance task (PVT) records reaction times to a visual stimulus at random intervals; reaction times of 500 ms or more are counted as lapses [S3, high] [S4, high]. Sleep deprivation increases lapses and their variability, interpreted as wake-state instability [S5, high].

## 9. Failure and pathophysiology
Chronic restriction to 6 hours of sleep a night for two weeks produced PVT lapses comparable to one to two nights without sleep, with little subjective awareness of the deficit [S6, high]. Interns working traditional extended shifts in intensive care made more serious medical errors than on a schedule that limited continuous duty [S7, high]. Automation complacency: operators monitoring reliable automation detect its rare failures poorly [S8, moderate]. Shift-work disorder and obstructive sleep apnoea reduce vigilance [authoring judgment].

## 10. Observables and measurement
PVT (10-minute standard version) lapses, median reaction time and false starts [S4, high]; signal detection measures (hit rate, false alarm rate, d′) over time on task [S2, moderate]; Karolinska Sleepiness Scale as subjective measure [authoring judgment]. For machine detectors: sensitivity over long deployment.

## 11. Temporal behaviour
Decrement begins within the first 15 to 30 minutes of a vigilance task [S1, high] [S2, moderate]. Vigilance follows the circadian rhythm, lowest in the early morning, and falls with hours awake [S5, high]. Recovery requires sleep; one night may not be enough after chronic restriction [S6, moderate].

## 12. Clinical reasoning use
Question: can this person (or this monitor) be relied on to detect a rare deterioration now? It drives duty-hour limits, staffing of night shifts, alarm design and the need for automated early-warning scores that do not fatigue. Ignoring it assumes that a clinician who is awake and present is vigilant, and that the absence of an alarm means the absence of deterioration. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Limiting continuous duty hours for interns reduced serious medical errors compared with traditional extended shifts [Evidence: RCT] [S7, high].
- Modafinil 200 mg taken before a night shift improved PVT performance in shift-work sleep disorder compared with placebo, though sleepiness remained [Evidence: RCT] [S9, high].
- Adequate sleep (at least 7 hours) is the primary countermeasure to vigilance loss [Evidence: expert consensus] [S6, moderate].

## 14. Non-biological realization
Detectors and monitors that run continuously; machine detectors do not show a human-type decrement but do degrade through drift, sensor fouling and alert fatigue in their human recipients. Monitoring with escalation timers that compensate for human lapses [S10, moderate]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Hit rate over time on task: H(t) = H_0·e^{−t/τ_v} + H_∞ as a descriptive fit [authoring judgment]. Signal detection: d′ = z(H) − z(FA), criterion c = −½·[z(H) + z(FA)] [S2, moderate]. PVT lapse count L = #{RT ≥ 500 ms} per test [S4, high].

## 16. Parameters and ranges
- PVT lapse threshold | RT_lapse | 500 | ms | [S4, high]
- standard PVT duration | T_PVT | 10 | min | [S4, high]
- time on task by which vigilance decrement is usually evident | T_decrement | about 15 to 30 | min | [S2, moderate]
- modafinil dose in the shift-work sleep disorder trial | D_modafinil_SWD | 200 | mg before shift | [S9, high]

## 17. Computational realization
A `VigilanceCapacity` estimate for an agent over a period: conditions (hours awake, time of day, recent sleep), task demand, measured or predicted performance. RT11 (monitor) adjusts reliance on human detection when predicted vigilance is low (night shift, extended duty) and raises automated checks; RT09 (assurance kernel) does not count a human monitor as an adequate safety control when predicted vigilance is below profile thresholds (A32). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P016 SafeAbstentionRequired depends on monitoring being adequate; monitoring that relies on a fatigued human after the decrement may be insufficient.

## 19. Executable check
Given an instance, verify a signal rate, a period, conditions and a performance measure. It refuses a vigilance claim from a task with frequent signals or short duration, refuses to count an operator's presence as evidence of vigilance, and refuses a safety argument that relies on human detection without stating hours awake and time of day.

## 20. Falsifier
If detection of rare signals did not decline with time on task or with sleep loss across studies, vigilance as a limited capacity would not hold [S1, high] [S6, high].

## 21. Competency questions
- How reliable is detection by this person or monitor at this hour and time on task?
- Is a missed deterioration explained by vigilance decrement or sleep loss?
- Does the safety design depend on human vigilance beyond its known limits?

## 22. Axiom bindings
- A02 State-time binding: vigilance depends on time on task, time of day and hours awake.
- A32 Safety priority: safety controls must not rely on vigilance beyond its known limits.
- A44 Procedure dependence: vigilance results depend on the task (signal rate, duration) and measure.

## 23. Source register
- S1: Mackworth NH, 1948, The breakdown of vigilance during prolonged visual search, Quarterly Journal of Experimental Psychology 1(1):6 to 21.
- S2: Warm JS, Parasuraman R and Matthews G, 2008, Vigilance requires hard mental work and is stressful, Human Factors 50(3):433 to 441.
- S3: Dinges DF and Powell JW, 1985, Microcomputer analyses of performance on a portable, simple visual RT task during sustained operations, Behavior Research Methods, Instruments, and Computers 17(6):652 to 655.
- S4: Basner M and Dinges DF, 2011, Maximizing sensitivity of the psychomotor vigilance test (PVT) to sleep loss, Sleep 34(5):581 to 591.
- S5: Lim J and Dinges DF, 2008, Sleep deprivation and vigilant attention, Annals of the New York Academy of Sciences 1129:305 to 322.
- S6: Van Dongen HPA, Maislin G, Mullington JM and Dinges DF, 2003, The cumulative cost of additional wakefulness: dose-response effects on neurobehavioral functions and sleep physiology from chronic sleep restriction and total sleep deprivation, Sleep 26(2):117 to 126.
- S7: Landrigan CP et al., 2004, Effect of reducing interns' work hours on serious medical errors in intensive care units, New England Journal of Medicine 351(18):1838 to 1848.
- S8: Parasuraman R and Manzey DH, 2010, Complacency and bias in human use of automation: an attentional integration, Human Factors 52(3):381 to 410.
- S9: Czeisler CA et al., 2005, Modafinil for excessive sleepiness associated with shift-work sleep disorder, New England Journal of Medicine 353(5):476 to 486.
- S10: Bainbridge L, 1983, Ironies of automation, Automatica 19(6):775 to 779.

## 24. Known gaps and limitations
- Release finding: Capacity is defined as a maximum or feasible rate of function; vigilance is better described as sustainability of a function over time, a time-dependent capacity. The parent fits only if the horizon is always declared, which field 5 requires.
- The S6 citation in field 13 grounds the effect of sleep restriction, not the 7-hour recommendation itself (see Offline processing state BCSO:0700, which cites the AASM-SRS statement).
- Wanted relation: "depleted by" from a capacity to the activity that wears it down (time on task); BCSOR:111 inhibited by was used.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
