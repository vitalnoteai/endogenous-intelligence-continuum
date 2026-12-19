---
id: BCSO:0110
label: Freshness
module: M07
parent: Quality
constraints: A02, A12
predicates: P006
links:
  - BCSOR:018 BCSO:0231 | freshness is judged against the decision horizon the evidence must serve
  - BCSOR:027 BCSO:0224 | moderated by: the faster the state changes, the sooner evidence about it goes stale
  - BCSOR:025 BCSO:0103 | fresh evidence contributes to an evidence set meeting its requirements
---
# BCSO:0110 Freshness

## 1. Identity
ID BCSO:0110, label Freshness, module M07 Observation & Evidence, RC-3.0 parent Quality.
RC-3.0 definition: "Degree to which evidence remains temporally appropriate for the decision or state being inferred."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of evidence relative to a decision time and a state's rate of change. Parent fits. Freshness is not age: a two-hour-old height is fresh, a two-hour-old haemoglobin in active bleeding is not. [authoring judgment]

## 3. Scope and distinctions
An instance is a graded or Boolean judgement for one item and one use at one time: "lactate from 13:10, at 15:20, for judging resuscitation response: stale".
- Evidence quality BCSO:0102: freshness is one of its dimensions.
- Latency BCSO:0227: delay before a defined response; freshness concerns the gap between observation and use.
- Rate of change BCSO:0224: how fast the state moves; it sets how fast freshness decays.
- Observation window BCSO:0230: the interval over which observations are gathered; freshness is judged at the decision time.
- Missingness BCSO:0105: stale evidence is present but no longer valid; a profile may treat expired evidence as missing for a use.

## 4. Necessary conditions
- An evidence item with an effective time (A02).
- A decision or inference time and use.
- A validity rule relating the item's age to the use, informed by the state's rate of change. Without a rule, freshness cannot be judged.

## 5. Required attributes
- `evidence_ref`, `effective_time`, `evaluation_time`, `use_ref`, `max_age` or decay rule with its basis, `state_rate_ref` (BCSO:0224), `status` (fresh, stale, unknown).

## 6. Connections
- is_a Quality (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0231 Decision horizon: evidence must still be valid over the horizon of the decision it supports.
- moderated by (BCSOR:027) BCSO:0224 Rate of change: in active haemorrhage, pressure and haemoglobin change within minutes, so readings expire quickly.
- contributes to (BCSOR:025) BCSO:0103 Evidence sufficiency: fresh items satisfy sufficiency requirements that stale ones fail.
- Incoming: Evidence quality BCSO:0102 is moderated by it.

## 7. Domain profile bindings
Not warranted: freshness is a computed judgement; FHIR records effective and issued times, but no external code expresses temporal validity.

## 8. Physiological exemplar
In haemorrhage, an early haemoglobin may be near normal because the blood lost is whole blood and dilution has not yet occurred, so even a fresh haemoglobin is weak evidence of the deficit, and an old one is worse [S1, high]. In sepsis, guidelines recommend remeasuring an initially raised lactate (above 2 mmol/L), because a single value goes stale as a guide to resuscitation [S2, moderate] [S3, moderate].

## 9. Failure and pathophysiology
Reasoning fails when the last value is carried forward as current (last observation carried forward), when the documentation time is used instead of the effective time, and when the same age limit is applied to stable and rapidly changing variables [authoring judgment]. Stale normal values are a common route to the silent collapse of "unknown" into "normal" (A12). [authoring judgment]

## 10. Observables and measurement
Age is computed as evaluation time minus effective time (minutes); freshness compares age with a use-specific maximum or decay function [authoring judgment].

## 11. Temporal behaviour
Freshness decays continuously from the effective time; the decay rate scales with the state's rate of change and with the consequence of the decision. A new observation resets it. [authoring judgment]

## 12. Clinical reasoning use
Question: is this value still telling me about the patient now? The error from ignoring the class is deciding on a picture of the patient from an hour ago during rapid deterioration. [authoring judgment]

## 13. Intervention and pharmacological evidence
Remeasuring lactate when the initial value is raised is part of the sepsis bundle, which ensures evidence stays fresh enough to guide resuscitation [Evidence: guideline] [S2, moderate].

## 14. Non-biological realization
Time-to-live on cached data or sensor readings in a control system, after which the value is treated as unavailable. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
Fresh(e, t, U) = TRUE if t − t_eff(e) ≤ τ_max(U, ẋ), FALSE if beyond it, UNKNOWN if t_eff is missing; τ_max decreasing in the state's rate of change |ẋ| and in decision consequence. A graded form F = exp(−(t − t_eff)/τ). [authoring judgment]

## 16. Parameters and ranges
- lactate level above which remeasurement is recommended | Lac_remeasure | above 2 | mmol/L | [S2, moderate]
- suggested window for repeat lactate when raised | τ_lac | about 2 to 4 | hours | [authoring judgment]
- non-invasive blood pressure cycle interval in an unstable trauma patient | τ_NIBP | about 3 to 5 | minutes | [authoring judgment]

## 17. Computational realization
RT05 (semantic validator) computes freshness for every evidence item at evaluation time from its effective time and the profile's decay rule resolved by RT03 (ontology and profile resolver). RT11 (monitor) raises a re-observation obligation when a required item is about to go stale. Stale items are passed to P006 as failing the freshness term. [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient(E, Use, Profile): freshness is a named policy term in the predicate; this class supplies it for each item [S4, high]. The release source basis of P006 names BCSO:0101, so this binding is by role.

## 19. Executable check
`fresh(e, t, use, profile)` refuses to evaluate an item with no effective time (returns UNKNOWN, not TRUE), refuses to use the issued or documentation time in place of the effective time, and refuses to apply an age limit declared for a different variable or use.

## 20. Falsifier
If decisions made on items judged stale were as accurate as decisions made on items judged fresh, for the same variable and use, the decay rule is too strict for that use.

## 21. Competency questions
- How old is this item relative to the decision, and is it still valid?
- Which required items will expire before the decision horizon ends?
- Is the age limit appropriate to how fast this variable changes?

## 22. Axiom bindings
- A02 State-time binding: freshness depends on the effective time of the evidence.
- A12 Uncertainty explicitness: stale evidence is not silently treated as current or normal.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S2: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Levy MM, Evans LE and Rhodes A, 2018, The Surviving Sepsis Campaign bundle: 2018 update, Critical Care Medicine 46(6):997 to 1000, doi:10.1097/CCM.0000000000003119 (an expression of concern about it was published in European Journal of Emergency Medicine 2019;26(4):232 to 233; the repeat-timing window was not verified); verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P006.

## 24. Known gaps and limitations
Source check 2026-12-18: the 2 to 4 hour repeat-lactate window could not be verified in S3 (Levy et al. 2018); the field 16 basis is now authoring judgment and S3 is cited for remeasuring a raised lactate in field 8.
Freshness limits are variable- and setting-specific and are largely authoring judgment here; a domain profile must supply them. The release relation set has no relation from freshness to the evidence item it qualifies; it is held as an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
