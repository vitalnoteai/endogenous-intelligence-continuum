---
id: BCSO:0406
label: Monitoring plan
module: M09
parent: Plan specification
constraints: A16, A21, A12, A24
predicates: P016, P017
links:
  - BCSOR:103 BCSO:0133 | is about: a monitoring plan is attached to one intervention (or a bundle)
  - BCSOR:118 BCSO:0017 | has member: the plan lists the state variables to be tracked (MAP, lactate, urine output, heart rhythm)
  - BCSOR:001 BCSO:0230 | has part: each variable has an observation window and frequency
  - BCSOR:001 BCSO:0130 | has part: each alert threshold is a decision threshold within the plan
  - BCSOR:105 BCSO:0373 | triggers: crossing a threshold triggers an alert to the responsible role
  - BCSOR:112 BCSO:0147 | tests: the plan is how the expected response (and expected harm) is tested
---
# BCSO:0406 Monitoring plan

## 1. Identity
ID BCSO:0406, label Monitoring plan, module M09 Intervention & Treatment Logic, release parent Plan specification (upper level).
Release definition (RC-3.0 draft, Tier 1): "A plan specifying variables, frequency, windows, alert thresholds and responsible roles for tracking intervention effect and harm."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact of the plan kind. Parent Plan specification fits. [authoring judgment]

## 3. Scope and distinctions
An instance lists variables, frequency, windows, thresholds and roles for one intervention: for a noradrenaline infusion, invasive arterial pressure continuously with an alert below MAP 65 or above 85 mmHg; heart rate and rhythm continuously; lactate every 2 to 4 hours until falling; capillary refill time and urine output hourly; infusion site checked hourly for extravasation; bedside nurse responds, intensivist notified on threshold breach [S2, high] [S3, high] [authoring judgment].
- Measurement procedure BCSO:0244: how one variable is measured. A monitoring plan says which, how often, against what threshold and who acts.
- Expected response BCSO:0147: what should happen; the plan is how it is checked.
- Stopping rule BCSO:0153 and Escalation criterion BCSO:0154: decision rules the plan's alerts may feed.
- Observation window BCSO:0230: one part of the plan.
- Alert BCSO:0373: the product of a threshold crossing, not the plan.

## 4. Necessary conditions
- At least one variable for effect and, where harm is plausible, one for harm (A21).
- A frequency or window for each variable.
- Thresholds and a responsible role for each actionable variable. A list of variables without thresholds or roles is a data collection, not a monitoring plan.

## 5. Required attributes
- `intervention_ref`, `variables[]` each with `procedure`, `frequency`, `window`, `thresholds` (low, high, rate), `unit`, `responsible_role`, `escalation_target`; `harm_variables[]`; `duration`; `version`.

## 6. Connections
- is_a Plan specification (release parent, upper level).
- is about (BCSOR:103) BCSO:0133 Intervention: noradrenaline infusion.
- has member (BCSOR:118) BCSO:0017 State variable: MAP, heart rate, lactate, urine output, capillary refill.
- has part (BCSOR:001) BCSO:0230 Observation window: lactate remeasured within 2 to 4 hours.
- has part (BCSOR:001) BCSO:0130 Decision threshold: MAP below 65 mmHg.
- triggers (BCSOR:105) BCSO:0373 Alert.
- tests (BCSOR:112) BCSO:0147 Expected response: MAP to target within minutes, lactate falling within hours.

## 7. Domain profile bindings
Not warranted: monitoring plans are local protocols assembled from measured variables; the variables carry LOINC codes in a profile, but the plan has no external code.

## 8. Physiological exemplar
The Surviving Sepsis Campaign suggests invasive arterial pressure monitoring in patients on vasopressors as soon as practical, guiding resuscitation by decreasing lactate where it is elevated, and using capillary refill time as an adjunct [S2, high]. In ANDROMEDA-SHOCK, resuscitation targeting capillary refill time normalization was compared with lactate-targeted resuscitation; 28-day mortality did not differ significantly, and capillary refill time was assessed every 30 minutes [S3, high].

## 9. Failure and pathophysiology
A plan fails when it watches only the benefit channel and misses harm (digital ischaemia, extravasation, arrhythmia on vasopressors), when its frequency is too slow for the drug's time constant, when thresholds lack a responsible role, or when it uses a channel that is masked (heart rate under beta-blockade as a compensation signal) [S4, moderate] [authoring judgment].

## 10. Observables and measurement
The plan specifies observables rather than being one: arterial pressure (mmHg) continuously, lactate (mmol/L) intermittently, capillary refill time (seconds), urine output (mL/kg/h) [S2, high] [S3, high]. Its own quality can be audited: proportion of scheduled observations made on time [authoring judgment].

## 11. Temporal behaviour
Frequency follows the time constant of the intervention and the risk: continuous for a vasopressor with a half-life of minutes, hours for lactate, days for drug levels of long half-life agents [S4, moderate]. Glasziou and colleagues describe phases of monitoring: pre-treatment baseline, initial titration (frequent), maintenance (less frequent), and re-establishing control after change [S5, high].

## 12. Clinical reasoning use
Question: what will we watch, how often, against what limits, and who acts, so that both the expected effect and the expected harms are caught in time? Ignoring the class leaves the expected response untestable and harm unwatched (A16, A21) [authoring judgment].

## 13. Intervention and pharmacological evidence
Invasive arterial monitoring for patients on vasopressors and lactate-guided resuscitation are suggested [Evidence: guideline] [S2, high]. Capillary refill-targeted resuscitation did not give significantly different 28-day mortality from lactate-targeted resuscitation in one large trial [Evidence: RCT] [S3, high]. A phased approach to monitoring in chronic disease is argued from signal-to-noise considerations [Evidence: expert consensus] [S5, high].

## 14. Non-biological realization
The telemetry, service-level objective and alerting specification attached to a production change: which metrics, at what resolution, with what thresholds, routed to which on-call role. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
M = {(v_i, π_i, Δ_i, W_i, θ_i, ρ_i)}: variable v_i, procedure π_i, sampling interval Δ_i, window W_i, threshold set θ_i, responsible role ρ_i. Adequacy condition for a variable with time constant τ_i: Δ_i ≤ τ_i / k for a profile-declared k, so that a threshold crossing is observed before it becomes irreversible [authoring judgment].

## 16. Parameters and ranges
- initial MAP target for vasopressor titration in septic shock | MAP_low | 65 | mmHg | [S2, high]
- capillary refill time assessment interval in ANDROMEDA-SHOCK | Δ_CRT | 30 | min | [S3, moderate]
- noradrenaline half-life, setting the need for continuous pressure monitoring | t_half | about 2.4 | min | [S4, moderate]

## 17. Computational realization
A `MonitoringPlan` attached to each intervention at proposal time; RT05 (semantic validator) refuses an intervention without one when A16 applies. RT11 (monitor) schedules observations, evaluates thresholds and raises alerts to the named role; missing or overdue observations are reported as UNKNOWN, not normal (A12). RT10 (executor) records acknowledgement; RT09 (assurance kernel) reads monitoring status into P016. [authoring judgment]

## 18. Predicate roles
- P016 SafeAbstentionRequired(Z_t, action, Profile): a consequence-bearing action must abstain or escalate when monitoring is UNKNOWN or insufficient; the monitoring plan defines what "sufficient monitoring" is for the action [S6, high].
- P017 ReassessmentRequired(response, window, Profile): the plan's windows are the "expected temporal window" against which P017 detects late or absent response [S6, high]. Neither predicate names this class; binding by authoring judgment.

## 19. Executable check
`validate_monitoring_plan(m, intervention)` refuses a plan with no harm variable when the intervention has a declared hazard, refuses a variable without frequency, threshold or responsible role, refuses a sampling interval longer than the profile allows for the drug's time constant, and refuses a heart-rate-only channel as the compensation signal.

## 20. Falsifier
If interventions with a monitoring plan meeting these conditions had no fewer missed or late detections of harm and nonresponse than interventions without one, the plan structure would add nothing.

## 21. Competency questions
- Which variables are watched for effect and for harm, how often, and against what thresholds?
- Who responds when a threshold is crossed?
- Is the sampling fast enough for the drug's time constant?

## 22. Axiom bindings
- A12 Uncertainty explicitness: a missed observation is UNKNOWN, not normal.
- A16 Intervention rationale: a mechanism-targeted intervention references a monitoring criterion.
- A21 Adverse response monitoring: benefit and harm are monitored concurrently.
- A24 Handoff sufficiency: the monitoring plan is part of what a handoff must transfer.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/source/class_additions.csv, row BCSO:0406.
- S2: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Hernández G, Ospina-Tascón GA, Damiani LP et al., 2019, Effect of a resuscitation strategy targeting peripheral perfusion status vs serum lactate levels on 28-day mortality among patients with septic shock: the ANDROMEDA-SHOCK randomized clinical trial, JAMA 321(7):654 to 664.
- S4: Smith MD and Maani CV, Norepinephrine, StatPearls, NCBI Bookshelf NBK537259, Treasure Island (FL): StatPearls Publishing; update year to confirm.
- S5: Glasziou P, Irwig L and Mant D, 2005, Monitoring in chronic disease: a rational approach, BMJ 330(7492):644 to 648.
- S6: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P016 and P017.

## 24. Known gaps and limitations
Release finding: the definition includes "responsible roles", but no relation links a plan item to the role responsible for it; BCSOR:054 performed by and BCSOR:053 authorized by are for actions. A relation "assigns responsibility to" would help. The why_needed draft [S1, high] cites Glasziou's monitoring phases, which field 11 uses. Wanted link: Exposure monitoring BCSO:0599 (Tier 2) as a member of plans for drugs with level monitoring (BCSOR:118 has member BCSO:0599, Tier 2).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
