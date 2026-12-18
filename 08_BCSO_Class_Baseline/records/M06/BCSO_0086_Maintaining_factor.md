---
id: BCSO:0086
label: Maintaining factor
module: M06
parent: BCSO:0173
constraints: A14, A20, A23
predicates: none
links:
  - BCSOR:025 BCSO:0080 | contributes to: a maintaining factor sustains a pathological state after initiation
  - BCSOR:025 BCSO:0090 | contributes to: a maintaining factor can drive progression when it worsens
  - BCSOR:025 BCSO:0094 | contributes to: an unremoved maintaining factor leaves residual dysfunction
---
# BCSO:0086 Maintaining factor

## 1. Identity
ID BCSO:0086, label Maintaining factor, module M06 Dysfunction & Pathology, RC-3.0 parent Role BCSO:0173.
RC-3.0 definition: "A factor that sustains a pathological state or impedes recovery after initiation."
Development record. RC-3.0 definition controls.

## 2. Ontological category
A role (a specifically dependent continuant), as the RC-3.0 parent Role BCSO:0173 declares: the status applies after onset and only relative to a particular pathological state, so the same item is a maintaining factor in one case and not in another. The bearer, often itself a process, is attached to the role by bears role (BCSOR:110). [authoring judgment]

## 3. Scope and distinctions
An instance names the factor, the pathological state it sustains or the recovery it impedes, and evidence that it acts after initiation. In haemorrhagic shock, hypothermia, acidosis and coagulopathy sustain bleeding after the original injury; an unrecognized second bleeding source sustains shock despite control of the first.
- Etiologic factor BCSO:0083: acts at initiation. The same factor can be both (ongoing bleeding started and maintains shock).
- Predisposing factor BCSO:0084: sets susceptibility before onset.
- Pathological process BCSO:0081: the bearer of a maintaining-factor role is often an occurring process, but this class is the role (sustaining after onset), not the occurrence, so the two are related by bears role (BCSOR:110) and not by is_a.
- Cascade BCSO:0091: a maintaining factor produced by the dysfunction itself closes a loop, as in the lethal triad.

## 4. Necessary conditions
- An existing pathological state, already initiated.
- A named factor acting after initiation.
- A causal contribution to persistence or to impeded recovery under a declared model (A14).

## 5. Required attributes
- `factor_ref`, `state_ref`, `effect` (sustains or impedes recovery), `onset_relative_time`, `modifiable` (yes or no), `evidence_refs`.

## 6. Connections
- is_a Role BCSO:0173 (RC-3.0 parent, M11); the bearer of the role, such as the hypothermia or the second bleeding source, is attached to it by bears role (BCSOR:110) rather than by is_a. No link is written for that here because the bearer is whatever the case names, not a fixed BCSO class.
- contributes to (BCSOR:025) BCSO:0080 Pathological state: hypothermia, acidosis and coagulopathy sustain haemorrhagic shock.
- contributes to (BCSOR:025) BCSO:0090 Progression: worsening coagulopathy accelerates the bleeding.
- contributes to (BCSOR:025) BCSO:0094 Residual dysfunction: a persisting maintaining factor keeps dysfunction after stabilization.

## 7. Domain profile bindings
Not warranted: maintaining factors are coded by their own kind (hypothermia, coagulopathy), not as a role class.

## 8. Physiological exemplar
In trauma, hypothermia slows coagulation enzyme activity and platelet function, acidosis impairs coagulation factor complexes, and coagulopathy sustains bleeding, which deepens hypoperfusion and acidosis [S1, moderate] [S2, high].

## 9. Failure and pathophysiology
Reasoning failures: treating the initiating cause and declaring the problem solved while a maintaining factor persists [authoring judgment]; on nonresponse, re-examining the diagnosis without looking for a maintaining factor (A20) [S2, high].

## 10. Observables and measurement
Core temperature (°C), arterial pH and base deficit (mmol/L), standard coagulation tests and viscoelastic tests, ionized calcium (mmol/L) [S2, high].

## 11. Temporal behaviour
Appears after onset, often minutes to hours into the episode, and persists until removed; when produced by the dysfunction itself it grows with it. [authoring judgment]

## 12. Clinical reasoning use
Question: why is this state not resolving after the initiating cause was addressed? Ignoring the class leaves bleeding sustained by hypothermia or coagulopathy after surgical control [S2, high].

## 13. Intervention and pharmacological evidence
Damage-control resuscitation targets maintaining factors: active warming, correction of acidosis by restoring perfusion, haemostatic resuscitation with plasma, platelets and fibrinogen, and calcium replacement [Evidence: guideline] [S2, high].

## 14. Non-biological realization
A retry storm that keeps a service overloaded after the original fault has been fixed. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
For pathological state S with persistence P(S at t + Δ | S at t), factor F is maintaining if P(S at t + Δ | S at t, F present) > P(S at t + Δ | S at t, F removed), with F acting at times after onset t_0.

## 16. Parameters and ranges
- hypothermia threshold used in trauma | T_core | below 35 | degrees Celsius | [S2, moderate]

## 17. Computational realization
A `MaintainingFactor` role binding attached to an active pathological state. RT11 keeps a "look for maintaining factor" obligation open when a corrective intervention has been delivered and the state has not resolved (A20); RT05 blocks a recovered status while a declared modifiable maintaining factor is active. [authoring judgment]

## 18. Predicate roles
No release predicate names Maintaining factor. An active one is a reason for P017 ReassessmentRequired after nonresponse and blocks P009 Recovered [S3, high]. [authoring judgment]

## 19. Executable check
A validator refuses a maintaining factor declared before the state's onset, refuses one with no state reference, and refuses a recovered status while a declared maintaining factor is still active without an explicit judgement.

## 20. Falsifier
If removing the declared maintaining factor (for example rewarming to normothermia) leaves the persistence of the pathological state unchanged, the factor was not maintaining it.

## 21. Competency questions
- What is keeping this state going now that the initiating cause is addressed?
- Which maintaining factors are modifiable now?
- Did the factor arise from the dysfunction itself, closing a loop?

## 22. Axiom bindings
- A14 Causal-claim burden: "sustains" is causal and needs a declared model.
- A20 Nonresponse reassessment: nonresponse should trigger a search for maintaining factors.
- A23 Recovery burden test: recovery is not inferred while output depends on burden from an active maintaining factor.

## 23. Source register
- S1: Kashuk JL, Moore EE et al., 1982, Major abdominal vascular trauma: a unified approach, Journal of Trauma 22(8):672 to 679, doi:10.1097/00005373-198208000-00004, PMID 6980992; verified 2026-12-18.
- S2: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P009 and P017.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the definition's "impedes recovery" has no matching relation; a relation such as "impedes" or "sustains" would let the record say this directly instead of using contributes to (BCSOR:025). The hypothermia threshold varies across trauma sources (35 °C is common; some grading schemes use 32 °C for severe).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
