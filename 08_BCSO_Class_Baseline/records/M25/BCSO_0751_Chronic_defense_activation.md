---
id: BCSO:0751
label: Chronic defense activation
module: M25
parent: BCSO:0759
constraints: A07, A08, A14, A22
predicates: none
links:
  - BCSOR:024 BCSO:0746 | persistent effector activity causes ongoing defense-induced damage
  - BCSOR:025 BCSO:0764 | sustained activation contributes to structural remodeling of the affected tissue
  - BCSOR:022 BCSO:0070 | chronic low-grade activation adds to allostatic load
  - BCSOR:111 BCSO:0748 | inhibited by: effective resolution is what prevents an acute response from becoming chronic
  - BCSOR:111 BCSO:0762 | inhibits: persistent activation impedes regeneration and favours scar
  - BCSOR:126 BCSO:0524 | counteracted by: anti-cytokine mechanisms of action are chosen to oppose the maintained activation
---
# BCSO:0751 Chronic defense activation

## 1. Identity
ID BCSO:0751, label Chronic defense activation, module M25 Defense, Immunity & Repair, parent BCSO:0759 Inflammatory response (RC-3.0 draft addition, Tier 2).
Definition: "Defense response persisting beyond elimination of its trigger or unable to eliminate it, producing ongoing damage and remodeling."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process, defined by its persistence and its consequences. The parent Inflammatory response BCSO:0759 fits most instances, but the definition says "defense response", which is broader: a persistent adaptive response (for example chronic graft rejection) is chronic defense activation with or without the inflammatory signature (field 24). [authoring judgment]

## 3. Scope and distinctions
Two kinds of instance fall under it: activation that outlasts its trigger (failed resolution after a cleared insult, low-grade "inflammaging") and activation that cannot clear its trigger (tuberculous granuloma, chronic hepatitis B, a retained foreign body, persistent self-antigen).
- Inflammatory response BCSO:0759 (parent): an acute response that resolves on schedule is not an instance; the test is persistence past the declared horizon with ongoing damage.
- Self-directed defense BCSO:0765: chronic by nature, but its differentia is the self target; it is a frequent cause of chronic activation, not the same class.
- Defense-induced damage BCSO:0746: the damage this process produces.
- Chronic failure BCSO:0089: a failure mode at system level; chronic defense activation is one mechanism behind it.
- Persistent inflammation, immunosuppression and catabolism after sepsis or trauma (PICS) is an instance that coexists with Defense deficiency BCSO:0755 [S5, moderate].

## 4. Necessary conditions
- A defense response active beyond the time its trigger was eliminated, or with a trigger it cannot eliminate.
- Ongoing damage or remodeling attributable to it (A14). Remove ongoing harm and the persistence is a harmless standing response (for example a stable memory pool), not this class.

## 5. Required attributes
- `trigger_status` (cleared, persistent, unknown), `site_or_system`, `duration` against a declared acute horizon, `damage_ref`, `remodeling_ref`, `markers` with time series, `time` (A02).

## 6. Connections
- is_a BCSO:0759 Inflammatory response (parent).
- causes (BCSOR:024) BCSO:0746 Defense-induced damage: model is effector-mediated tissue injury sustained over time [S1, high].
- contributes to (BCSOR:025) BCSO:0764 Remodeling: airway remodeling in asthma, vascular remodeling in atherosclerosis.
- increases burden on (BCSOR:022) BCSO:0070 Allostatic load: the cost of a response that never stands down.
- inhibited by (BCSOR:111) BCSO:0748 Resolution: active resolution is the off-switch whose failure this class represents.
- inhibits (BCSOR:111) BCSO:0762 Regeneration: repair under unresolved inflammation tends to substitution and fibrosis [S2, high].
- counteracted by (BCSOR:126) BCSO:0524 Mechanism of action: interleukin-1 beta neutralization, TNF blockade and similar mechanisms are chosen because the maintained activation is the diagnosed mechanism.

## 7. Domain profile bindings
Not warranted: clinical codes name the diseases (rheumatoid arthritis, chronic hepatitis) rather than the shared mechanism of persistent activation this class carries.

## 8. Physiological exemplar
Atherosclerosis is the cleanest instance: lipid retention in the arterial wall sustains macrophage activation that never resolves, producing plaque growth, matrix degradation and remodeling of the vessel wall [S1, high]. In CANTOS, neutralizing interleukin-1 beta with canakinumab 150 mg every three months lowered recurrent cardiovascular events (hazard ratio about 0.85) without lowering lipids, which supports the inflammatory component as causal [S3, high]. In the haemorrhage case the instance is the patient who survives the first week of trauma or sepsis and then enters persistent inflammation, immunosuppression and catabolism, with ongoing protein loss and recurrent infection [S5, moderate].

## 9. Failure and pathophysiology
The class is itself a failure: of resolution, of trigger clearance, or of tolerance. It drives fibrosis, atherosclerosis, some cancers and degenerative disease [S4, moderate]. The reasoning error is reading a stable, moderately raised marker as "settled" when it is the signature of continuing damage, and reading clinical stability as health while remodeling proceeds (A08) [authoring judgment].

## 10. Observables and measurement
High-sensitivity C-reactive protein (mg/L; CANTOS enrolled at 2 mg/L or above), erythrocyte sedimentation rate, cytokine levels, imaging of tissue activity, histology [S3, high]. Markers are nonspecific and confounded by obesity, smoking and intercurrent infection, so persistence must be shown in repeated measures, not one value [S4, moderate].

## 11. Temporal behaviour
Weeks to decades. The acute inflammatory response normally resolves in days; persistence beyond the declared acute horizon with ongoing damage defines the class [S1, high]. Damage and remodeling accumulate slowly and may be irreversible by the time they are seen (A22).

## 12. Clinical reasoning use
Question: is the trigger still present, and if not, why has the response not stopped? The answer chooses between clearing the trigger (drain the abscess, treat the virus, remove the implant) and suppressing the response (anti-cytokine therapy), which carry opposite risks when chosen wrongly [authoring judgment].

## 13. Intervention and pharmacological evidence
Interleukin-1 beta neutralization reduced recurrent cardiovascular events in patients with prior myocardial infarction and raised hs-CRP, with more fatal infections in the treated group [Evidence: RCT] [S3, high]. Anti-TNF therapy controls chronic inflammation in rheumatoid arthritis but reactivates latent tuberculosis, so screening is required before starting [Evidence: observational] [S6, high]. Where the trigger persists, removing it outranks suppression [Evidence: expert consensus] [S1, moderate].

## 14. Non-biological realization
An alarm or remediation loop that never stands down: an incident left in "active" state after the fault is fixed, still throttling traffic and paging staff, or an intrusion-prevention rule left in blocking mode long after the campaign ended, slowly degrading service [authoring judgment]. Mapping kind: functional; TM0. The counterpart carries persistence, cost and the missing off-switch; it does not carry tissue remodeling, though accreted workarounds are a loose structural analogue.

## 15. Mathematical representation
Activation A with trigger T: dA/dt = k·T + g·A·(1 − A/A_max) − r_res·A. When r_res > g the response decays after T reaches 0; when resolution fails (r_res < g) a second stable state A* > 0 exists with T = 0, which is the bistable formal statement of "persisting beyond elimination of its trigger". Damage accrues as dD/dt = k_D·A.

## 16. Parameters and ranges
- hs-CRP entry threshold used to define residual inflammatory risk in CANTOS | CRP_hs_CANTOS | 2 or above | mg/L | [S3, high]
- hazard ratio for major cardiovascular events with canakinumab 150 mg | HR_canakinumab150 | about 0.85 | dimensionless | [S3, high]
- resolution-to-self-amplification ratio separating resolving from persisting response | r_res/g | below 1 means persistence | dimensionless | [authoring judgment]

## 17. Computational realization
A `ChronicDefenseActivation` state record `{trigger_status, site, onset, markers_series, damage_ref, remodeling_ref}`. RT05 refuses the label without a declared acute horizon and repeated markers past it; RT11 flags anti-inflammatory escalation when trigger_status is "persistent" and unaddressed; RT06 keeps the marker series so a "stable" value can be read as persistent rather than settled. [authoring judgment]

## 18. Predicate roles
No predicate names Chronic defense activation in its source basis. It is a standard reason P010 ApparentRecovery holds (output normal, damage accumulating) and, when it is the maintained mechanism, an input to P018 MechanismMatched for anti-inflammatory therapy [authoring judgment].

## 19. Executable check
`validate_chronic_activation(x)` refuses an instance with no declared acute horizon, refuses one supported by a single marker value, refuses one with no damage or remodeling reference, and refuses an anti-inflammatory action plan that does not state the trigger status.

## 20. Falsifier
If removing the putative persistent trigger, or blocking the named mediator, left damage progression unchanged over the declared horizon, the activation was not the maintaining mechanism and the attribution would be wrong for that case.

## 21. Competency questions
- Is the trigger still present?
- What damage or remodeling is the persistent response causing?
- Which intervention opposes it, and what does suppression cost in infection risk?

## 22. Axiom bindings
- A07 Compensation distinction: function may be preserved while damage proceeds.
- A08 Health beyond output: stable output is not health while the response persists.
- A14 Causal-claim burden: attributing damage to the response names the causal model.
- A22 Recovery persistence: the acute horizon against which persistence is judged must be declared.

## 23. Source register
- S1: Medzhitov R, 2008, Origin and physiological roles of inflammation, Nature 454(7203):428 to 435.
- S2: Wynn TA and Ramalingam TR, 2012, Mechanisms of fibrosis: therapeutic translation for fibrotic disease, Nature Medicine 18(7):1028 to 1040.
- S3: Ridker PM et al., 2017, Antiinflammatory therapy with canakinumab for atherosclerotic disease, New England Journal of Medicine 377(12):1119 to 1131.
- S4: Furman D et al., 2019, Chronic inflammation in the etiology of disease across the life span, Nature Medicine 25(12):1822 to 1832.
- S5: Gentile LF et al., 2012, Persistent inflammation and immunosuppression: a common syndrome and new horizon for surgical intensive care, Journal of Trauma and Acute Care Surgery 72(6):1491 to 1501.
- S6: Keane J et al., 2001, Tuberculosis associated with infliximab, a tumor necrosis factor alpha-neutralizing agent, New England Journal of Medicine 345(15):1098 to 1104.

## 24. Known gaps and limitations
Release finding: the parent Inflammatory response BCSO:0759 is narrower than the definition's "defense response"; chronic graft rejection or a persistent adaptive response without classical inflammation fits the definition but not the parent. Defense mechanism BCSO:0295 or Pathological process BCSO:0081 would hold every instance. The definition joins two different situations (trigger cleared versus trigger uneliminable) whose treatment is opposite; an attribute separates them but the class does not. No relation expresses "failure of X permits Y", so the resolution link reads as inhibited by. Wanted link (Tier 3): contributes to BCSO:0773 Fibrosis.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
