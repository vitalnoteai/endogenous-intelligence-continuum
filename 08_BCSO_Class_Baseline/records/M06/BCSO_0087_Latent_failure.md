---
id: BCSO:0087
label: Latent failure
module: M06
parent: Failure mode
constraints: A03, A08, A12
predicates: none
links:
  - BCSOR:027 BCSO:0052 | moderated by: whether a latent failure manifests depends on demand
  - BCSOR:044 BCSO:0088 | precedes: a latent failure can precede an acute failure when demand rises
  - BCSOR:028 BCSO:0095 | manifests as: once demand or observation reaches it, the latent failure manifests
---
# BCSO:0087 Latent failure

## 1. Identity
ID BCSO:0087, label Latent failure, module M06 Dysfunction & Pathology, RC-3.0 parent Failure mode.
RC-3.0 definition: "A failure mode in which the failure condition is present but not yet directly manifested under current demand or observation."
Development record. RC-3.0 definition controls.

## 2. Ontological category
An information content entity, by inheritance from Failure mode BCSO:0079: a defined manner of failing, namely the one in which the failure condition is present but not manifest under current demand or observation. RC-3.0 states this in the definition, so the class is the mode and the hidden condition in a particular patient or item is an occurrence that the mode describes, asserted of that item and not an instance of the information entity. [authoring judgment]

## 3. Scope and distinctions
An instance names the failing item, the condition, why it is not manifest (insufficient demand or insufficient observation) and the demand or test that would expose it. Occult hypoperfusion in a trauma patient with normal vital signs and raised lactate is one; a subcapsular splenic haematoma that later ruptures is another; in engineering, a standby pump that will not start.
- Compensated dysfunction (Compensation BCSO:0065): the dysfunction is present and its observable output is held by active compensation. A latent failure need not be compensated; it may simply not be exercised.
- Acute failure BCSO:0088: manifest, rapid onset. A latent failure often becomes acute when demand rises.
- Missingness BCSO:0105: absent data. Latent failure is a real condition; missingness is a property of the record.
- Hazardous state BCSO:0289: a latent failure is one source of hazardous state.

## 4. Necessary conditions
- A failure condition present now in the item the mode is asserted of.
- No direct manifestation of it under current demand or current observation.
- A named demand or observation that would expose it.

## 5. Required attributes
- `item_ref`, `condition`, `concealment` (demand-limited or observation-limited), `exposing_demand` or `exposing_test`, `detection_interval` for tested items, `time` (A02), `uncertainty` (A12).

## 6. Connections
- is_a Failure mode (release parent, BCSO:0079 in this module).
- moderated by (BCSOR:027) BCSO:0052 Demand: a standby failure shows only when called on; occult hypoperfusion shows when demand rises.
- precedes (BCSOR:044) BCSO:0088 Acute failure: delayed splenic rupture presents as acute haemorrhage.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: the manifestation that appears once the condition is exercised or measured.

## 7. Domain profile bindings
Not warranted: no clean external code exists for a hidden failure condition as a general class.

## 8. Physiological exemplar
Occult hypoperfusion: trauma patients can have normal blood pressure, heart rate and urine output while lactate or base deficit indicates ongoing tissue hypoperfusion; detecting and correcting it within 24 hours was associated with better outcome [S1, moderate]. The heart rate does not reliably rise with early blood loss, especially in older or beta-blocked patients [S2, high].

## 9. Failure and pathophysiology
Latent failures accumulate silently until a demand exposes several at once [S3, high]. Reasoning failure: treating absent manifestation as absent failure, so that normal vital signs close the question (A08, A12) [authoring judgment].

## 10. Observables and measurement
Exposed by tests that raise demand or look beneath the output: lactate and base deficit (mmol/L) despite normal vital signs, repeat imaging, proof tests of standby equipment at a declared interval [S1, moderate] [S4, high].

## 11. Temporal behaviour
Persists hidden for an interval (minutes to years) until demand or observation exposes it; for periodically tested items the time hidden is bounded by the test interval [S4, high].

## 12. Clinical reasoning use
Question: could a failure be present that current demand and current measurements cannot show? Ignoring it gives false reassurance in the "normal vital signs" trauma patient and in untested standby systems [S1, moderate] [S3, high].

## 13. Intervention and pharmacological evidence
Not warranted: the intervention is detection by testing, and treatment then targets the specific failure exposed.

## 14. Non-biological realization
A dormant fault in a backup generator found only when mains power fails; IEC 61508 treats such faults through proof testing and diagnostic coverage [S4, high]. Mapping kind: structural; TM1 for the structural parallel with occult hypoperfusion. [authoring judgment]

## 15. Mathematical representation
Latent(i, t) ≡ Fault(i, t) ∧ ¬Manifest(i, t | D(t), O(t)), where D is current demand and O the current observation set; there exists D* > D(t) or O* ⊃ O(t) with Manifest(i, t | D*, O*). For periodically proof-tested items with dangerous undetected failure rate λ_DU and test interval T, mean hidden time is about T/2.

## 16. Parameters and ranges
- mean time a dormant fault stays hidden with periodic proof testing | t_hidden | about half the proof-test interval | time | [S4, moderate]

## 17. Computational realization
A `LatentFailure` hypothesis or catalogue entry with its exposing test. RT11 schedules the exposing test or repeat measurement; RT05 returns UNKNOWN rather than "no failure" when the item has not been exercised or tested within its interval (A12). [authoring judgment]

## 18. Predicate roles
No release predicate names Latent failure. An untested latent failure makes P001 Viable and P009 Recovered UNKNOWN rather than TRUE when it concerns a critical function [S5, high]. [authoring judgment]

## 19. Executable check
A validator refuses "no failure" for an item not exercised or tested within its declared interval, refuses a latent-failure entry with no exposing demand or test, and refuses normal vital signs alone as excluding occult hypoperfusion when lactate is raised or unmeasured.

## 20. Falsifier
If raising demand or applying the exposing test never produces the predicted manifestation in items declared latently failed, the latent-failure claim is wrong.

## 21. Competency questions
- What failures could be present but not yet shown under current demand?
- Which test or demand would expose them, and when was it last applied?
- Does a normal output exclude the failure, or only fail to show it?

## 22. Axiom bindings
- A03 Observation-state separation: no observed failure does not mean no failure state.
- A08 Health beyond output: normal current output does not justify a claim of health.
- A12 Uncertainty explicitness: an untested item is UNKNOWN, not working.

## 23. Source register
- S1: Blow O, Magliore L, Claridge JA, Butler K and Young JS, 1999, The golden hour and the silver day: detection and correction of occult hypoperfusion within 24 hours improves outcome from major trauma, Journal of Trauma 47(5):964 to 969, doi:10.1097/00005373-199911000-00028, PMID 10568731; verified 2026-12-18.
- S2: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; shock chapter (chapter/page not verified); verified 2026-12-18.
- S3: Reason J, 2000, Human error: models and management, BMJ 320(7237).
- S4: IEC 61508-6:2010, Functional safety of electrical/electronic/programmable electronic safety-related systems, Part 6: Guidelines on the application of IEC 61508-2 and IEC 61508-3, edition 2.0, International Electrotechnical Commission, 2010; Annex B, B.3, where the channel equivalent mean down time for dangerous undetected failures is T1/2 + MRT (page not verified; edition 2.0 is current, edition 3 expected about 2027); verified 2026-12-18.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P001 and P009.

## 24. Known gaps and limitations
RC-3.0 C032 reworded this definition as "a failure mode in which" the condition is present, so the class no longer describes an occurring condition under an information-entity parent; the occurrence is now kept separate from the mode and the existing hierarchy stands. Reason's "latent conditions" in organizational safety are broader (design and management decisions) than this class. The T/2 approximation holds for constant failure rate and perfect proof tests.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
