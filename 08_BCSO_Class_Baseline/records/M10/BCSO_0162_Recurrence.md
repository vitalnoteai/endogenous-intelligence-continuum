---
id: BCSO:0162
label: Recurrence
module: M10
parent: Event
constraints: A02, A22, A12
predicates: P011
links:
  - BCSOR:051 BCSO:0235 | recurs after: recurrence follows a period that met declared recovery criteria
  - BCSOR:051 BCSO:0158 | recurs after: recurrence can follow a period that met declared remission criteria
  - BCSOR:066 BCSO:0230 | has boundary condition: recurrence is only declared within a defined surveillance window
  - BCSOR:028 BCSO:0095 | manifests as: recurrence shows through the reappearance of defined manifestations
---
# BCSO:0162 Recurrence

## 1. Identity
ID BCSO:0162, label Recurrence, module M10 Response, Recovery & Prevention, RC-3.0 parent Event.
RC-3.0 definition: "Reappearance of a defined dysfunction or failure after a period meeting declared recovery or remission criteria."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An event: a reappearance at a time, after a qualifying period. Parent Event fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a defined dysfunction or failure, a prior period meeting declared recovery or remission criteria, and the reappearance: rebleeding from a peptic ulcer after endoscopic haemostasis, once the patient had been haemodynamically stable with stable haemoglobin.
- Relapse BCSO:0168: a subclass in which the same modeled condition persists or reactivates. Test: is it the same condition coming back?
- Reinjury or repeat failure BCSO:0169: a subclass in which a new failure event hits a previously recovered structure, without presuming the same mechanism.
- Deterioration BCSO:0155: worsening without a prior recovered or remission period. Test: was the qualifying period met?
- Complication BCSO:0170: a new, different adverse condition; recurrence is the same defined dysfunction reappearing.

## 4. Necessary conditions
- A defined dysfunction or failure.
- A prior period meeting declared recovery or remission criteria. Without it, the event is persistence or progression, not recurrence.
- Reappearance meeting the dysfunction's definition, within the surveillance horizon.

## 5. Required attributes
- `dysfunction_ref`, `prior_period_ref` (recovered or remission state, with criteria), `event_time` (A02), `surveillance_horizon`, `evidence_refs[]`, `subtype` (relapse, repeat failure, undetermined).

## 6. Connections
- is_a Event (release parent, upper level).
- recurs after (BCSOR:051) BCSO:0235 Recovered state.
- recurs after (BCSOR:051) BCSO:0158 Remission.
- has boundary condition (BCSOR:066) BCSO:0230 Observation window: the surveillance horizon.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: haematemesis, melaena, falling haemoglobin, tachycardia.
- Incoming: subclasses Relapse BCSO:0168 and Reinjury or repeat failure BCSO:0169.

## 7. Domain profile bindings
Not warranted: recurrence is a neutral event type and each condition profile defines its own recurrence criteria and codes, so no single binding applies.

## 8. Physiological exemplar
In peptic ulcer bleeding, the risk of rebleeding without endoscopic therapy depends on the endoscopic stigmata, from about 55 percent for active bleeding and about 43 percent for a non-bleeding visible vessel down to about 5 percent for a clean base, in a widely cited review [S1, moderate]. Rebleeding after haemostasis is a recurrence of haemorrhage after a period of stabilization or recovery.

## 9. Failure and pathophysiology
Recurrence arises from persistence of the cause (unhealed ulcer, untreated Helicobacter pylori), failure of the repair (clot dislodgement), or a new exposure [S2, high]. The reasoning failure is calling a continuous unresolved process "recurrence", which credits a recovery that never met its criteria; the qualifying period protects against this (A22).

## 10. Observables and measurement
The defined manifestations of the dysfunction, measured during surveillance: haemoglobin (g/dL), haemodynamics, endoscopic findings; plus documented evidence that the prior period met criteria [S2, high].

## 11. Temporal behaviour
Occurs within a surveillance horizon after the qualifying period; for peptic ulcer rebleeding most events occur within the first days after haemostasis [S2, high]. Events outside the horizon are not recurrence under the profile.

## 12. Clinical reasoning use
Question: has the problem come back after it was genuinely resolved? Recognizing recurrence redirects attention to causes, maintaining factors and the adequacy of the earlier recovery criteria [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: recurrence is the event that prevention targets, and the intervention evidence is recorded in Recurrence-prevention BCSO:0164.

## 14. Non-biological realization
A production incident that reappears three days after it was closed with all service-level objectives met for 48 hours [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Recurrence(e, S_prior, H) = Def(e) ∧ Met(C_rec ∨ C_rem, S_prior, [t_a, t_b]) ∧ t_e > t_b ∧ t_e ≤ t_b + H, with Def the dysfunction definition, C_rec and C_rem the recovery and remission criteria, and H the surveillance horizon. [authoring judgment]

## 16. Parameters and ranges
- rebleeding risk without endoscopic therapy, active ulcer bleeding | p_rebleed_active | about 55 | percent | [S1, moderate]
- rebleeding risk without endoscopic therapy, non-bleeding visible vessel | p_rebleed_NBVV | about 43 | percent | [S1, moderate]
- rebleeding risk, clean-based ulcer | p_rebleed_clean | about 5 | percent | [S1, moderate]

## 17. Computational realization
A `Recurrence` event created by RT05 (semantic validator) when a defined dysfunction is detected by RT11 (monitor) during a surveillance window that follows a state meeting recovery or remission criteria. RT05 refuses the event if the prior state did not meet criteria and records it as persistence instead [S3, high]. [authoring judgment]

## 18. Predicate roles
- P011 Recurrence(event, prior_state, H, Profile): this class is the event the predicate tests, and P011 names BCSO:0162 in its release source [S4, high]. P011 takes the event, the prior recovered or remission state and the surveillance horizon as inputs.

## 19. Executable check
`recurrence(event, prior_state, horizon)` refuses to return TRUE when the prior state did not meet declared recovery or remission criteria, when the event falls outside the horizon, or when the event does not meet the dysfunction's definition; with an unknown prior state it returns UNKNOWN (A12).

## 20. Falsifier
If events labelled recurrence under this rule were no different, in cause or course, from continuous unresolved dysfunction, the qualifying-period requirement is not separating anything real.

## 21. Competency questions
- Did the dysfunction reappear after a period that met recovery or remission criteria?
- Is it within the surveillance horizon?
- Is it relapse of the same condition or a new failure?

## 22. Axiom bindings
- A02 State-time binding: recurrence is timed relative to the prior period.
- A12 Uncertainty explicitness: an undocumented prior period gives UNKNOWN, not recurrence.
- A22 Recovery persistence: the prior period must meet explicit criteria and a horizon.

## 23. Source register
- S1: Laine L and Peterson WL, 1994, Bleeding peptic ulcer, New England Journal of Medicine 331(11):717 to 727.
- S2: Laine L, Barkun AN, Saltzman JR, Martel M and Leontiadis GI, 2021, ACG Clinical Guideline: Upper Gastrointestinal and Ulcer Bleeding, American Journal of Gastroenterology 116(5):899 to 917.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P011.

## 24. Known gaps and limitations
The ulcer rebleeding figures are pooled estimates from older series without modern endoscopic therapy and are graded moderate. The definition does not say how long the qualifying period must last; profiles must set it. Recovery or remission criteria are both admitted, but only recovery has a frozen criterion class.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
