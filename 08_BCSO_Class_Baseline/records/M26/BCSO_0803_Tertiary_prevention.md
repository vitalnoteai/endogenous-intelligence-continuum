---
id: BCSO:0803
label: Tertiary prevention
module: M26
parent: BCSO:0134
constraints: A16, A21, A22, A23
predicates: none
links:
  - BCSOR:039 BCSO:0170 | tertiary prevention targets complications of the established condition
  - BCSOR:039 BCSO:0785 | it targets disability arising from the condition and its context
  - BCSOR:111 BCSO:0090 | inhibits: it slows or halts progression of the established condition
  - BCSOR:126 BCSO:0081 | counteracts: it opposes the maintained pathological process that drives progression and complications
  - BCSOR:044 BCSO:0095 | follows: it is applied after the condition is established and manifest
  - BCSOR:002 BCSO:0159 | has process: rehabilitation is a main process through which tertiary prevention limits disability
---
# BCSO:0803 Tertiary prevention

## 1. Identity
ID BCSO:0803, label Tertiary prevention, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0134 Preventive intervention. Tier 2.
Definition (RC-3.0 additions): "A preventive intervention applied after a condition is established that reduces complications, disability or progression."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process (an intervention) defined by timing (after establishment) and aim (fewer complications, less disability, slower progression). Parent Preventive intervention fits: it reduces the probability or impact of future dysfunction arising from an existing condition. [authoring judgment]

## 3. Scope and distinctions
An instance names the established condition, the complication, disability or progression targeted, and the intervention. Examples: cardiac rehabilitation after myocardial infarction; foot care and retinal screening in diabetes; early mobilization and thromboprophylaxis after major trauma.
- Secondary prevention BCSO:0798: before manifestation. Test: is the condition already manifest?
- Corrective intervention BCSO:0135: reverses the primary mechanism; tertiary prevention limits its consequences, though a single act (a statin) can be both.
- Recurrence-prevention BCSO:0164: after recovery from an episode; tertiary prevention applies while the condition persists.
- Rehabilitation BCSO:0159: one process within tertiary prevention, aimed at function and participation.
- Palliative intervention BCSO:0138: reduces burden without aiming at progression.

## 4. Necessary conditions
- The condition is established (diagnosed or manifest).
- The intervention aims at complications, disability or progression, not at onset.
- A named consequence that is expected to be reduced.

## 5. Required attributes
- `condition_ref`, `target` (complication, disability or progression) with ref, `intervention_ref`, `expected_reduction` with horizon, `monitoring`, `time` (A02).

## 6. Connections
- is_a BCSO:0134 Preventive intervention (RC-3.0 parent).
- targets (BCSOR:039) BCSO:0170 Complication: venous thromboembolism after major trauma.
- targets (BCSOR:039) BCSO:0785 Disability: loss of independence after limb injury.
- inhibits (BCSOR:111) BCSO:0090 Progression: progression of coronary disease after infarction.
- counteracts (BCSOR:126) BCSO:0081 Pathological process: atherosclerotic progression opposed by risk-factor treatment and exercise.
- follows (BCSOR:044) BCSO:0095 Manifestation: applied after the condition presents.
- has process (BCSOR:002) BCSO:0159 Rehabilitation: exercise-based cardiac rehabilitation.

## 7. Domain profile bindings
Not warranted: tertiary prevention is a timing-defined level of prevention, and terminologies code its component procedures (rehabilitation, prophylaxis) rather than the level.

## 8. Physiological exemplar
After a myocardial infarction, exercise-based cardiac rehabilitation reduced cardiovascular mortality (relative risk about 0.74) and hospital admissions (about 0.82) in a Cochrane meta-analysis of trials [S2, moderate]. In the haemorrhage exemplar, a survivor of haemorrhagic shock with pelvic and limb fractures receives thromboprophylaxis once bleeding is controlled and early rehabilitation to limit complications and disability. [authoring judgment]

## 9. Failure and pathophysiology
Failures: late or no referral (low uptake of rehabilitation), interventions that address the condition but not the disability, and preventive measures that themselves cause complications (thromboprophylaxis started before haemostasis is secure risks rebleeding) [S1, moderate]. [authoring judgment]

## 10. Observables and measurement
Complication rates, disability and function scores, progression markers, readmissions and mortality in treated versus untreated or usual-care groups [S2, moderate].

## 11. Temporal behaviour
Starts after diagnosis or acute treatment and often continues for months or life; benefits in complications may appear within weeks (thrombosis) or years (mortality) [S2, moderate]. [authoring judgment]

## 12. Clinical reasoning use
Question: now that the condition is established, what can reduce its complications, disability and progression? Ignoring the class stops care at acute correction, leaving preventable complications and disability [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Exercise-based cardiac rehabilitation for coronary heart disease reduced cardiovascular mortality and hospital admissions [Evidence: RCT] [S2, moderate]. Leavell and Clark place disability limitation and rehabilitation at the last level of prevention [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
Limiting blast radius and degradation once a fault is persistent: a service with a known memory leak is restarted on schedule and isolated from critical paths while the fix is developed. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For an established condition with complication hazard h_c(t) and progression rate ρ: tertiary prevention changes h_c(t) → h_c(t) × HR_c and ρ → ρ' < ρ; expected disability D(H) = ∫_0^H d(t) dt is reduced. Benefit is judged against the condition's untreated course, not against health.

## 16. Parameters and ranges
- relative risk of cardiovascular mortality with exercise-based cardiac rehabilitation | RR_CVmort_CR | about 0.74 | ratio | [S2, moderate]
- relative risk of hospital admission with exercise-based cardiac rehabilitation | RR_admit_CR | about 0.82 | ratio | [S2, moderate]

## 17. Computational realization
A `TertiaryPrevention` intervention linked to an established condition and a target consequence. RT08 (planner) adds tertiary measures to the plan after acute correction; RT05 (semantic validator) refuses the label when the condition is not established; RT09 (assurance kernel) checks preconditions such as haemostasis before thromboprophylaxis (A17 spirit). [authoring judgment]

## 18. Predicate roles
No predicate names Tertiary prevention. It is an action evaluated by P007 ActionAdmissible and by P018 MechanismMatched (it must target the process driving complications or progression); its effect contributes to whether P009 Recovered can hold over the persistence horizon [S3, high]. [authoring judgment]

## 19. Executable check
`validate_tertiary_prevention(x)` refuses an instance on a member without an established condition, refuses one with no named complication, disability or progression target, and refuses thromboprophylaxis-type measures flagged as conflicting with an active bleeding precondition.

## 20. Falsifier
If people with an established condition who received tertiary prevention had the same complication, disability and progression rates as those who did not, the class's effect claim would fail for that condition.

## 21. Competency questions
- Which complications and disabilities of this established condition are preventable?
- Is the intervention aimed at consequences rather than onset?
- Are its preconditions (for example secure haemostasis) satisfied?

## 22. Axiom bindings
- A16 Intervention rationale: each measure names its target consequence and expected response.
- A21 Adverse response monitoring: preventive measures can cause complications and are monitored.
- A22 Recovery persistence: reduction in complications is judged over a declared horizon.
- A23 Recovery burden test: function preserved only by unsustainable compensation is not counted as success.

## 23. Source register
- S1: Leavell HR and Clark EG, 1965, Preventive Medicine for the Doctor in His Community: An Epidemiologic Approach, 3rd edition, McGraw-Hill (levels of prevention; page to confirm).
- S2: Anderson L, Oldridge N, Thompson DR et al., 2016, Exercise-based cardiac rehabilitation for coronary heart disease: Cochrane systematic review and meta-analysis, Journal of the American College of Cardiology 67(1):1 to 12.
- S3: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P009, P018.

## 24. Known gaps and limitations
Release finding: the boundary with Corrective intervention BCSO:0135 and Recurrence-prevention BCSO:0164 is not crisp; a statin after infarction is corrective (lowers LDL), recurrence-preventing and tertiary at once. The release should state that prevention level is a role of an intervention relative to a condition, not a disjoint subclass. Clinical usage calls post-infarction measures "secondary prevention" (see Secondary prevention BCSO:0798, field 24). The trauma thromboprophylaxis example is authoring judgment; its timing relative to haemostasis is guideline-dependent and not cited here. Relative risks in field 16 are given to two decimals from memory of the abstract; confidence intervals omitted, grade moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
