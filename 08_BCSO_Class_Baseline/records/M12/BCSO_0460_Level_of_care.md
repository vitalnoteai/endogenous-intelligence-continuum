---
id: BCSO:0460
label: Level of care
module: M12
parent: BCSO:0001
constraints: A01, A25, A55
predicates: none
links:
  - BCSOR:117 BCSO:0048 | has quality: each tier has a declared intervention and monitoring capacity
  - BCSOR:001 BCSO:0172 | has part: the staff whose number, skill and authority define the tier
  - BCSOR:002 BCSO:0236 | has process: monitoring observations at the tier's declared frequency
  - BCSOR:059 BCSO:0179 | governed by: admission, discharge and triage policies define who belongs at the tier
  - BCSOR:018 BCSO:0459 | constrained by: a principal's intervention ceiling may cap the tier offered
---
# BCSO:0460 Level of care

## 1. Identity
ID BCSO:0460, label Level of care, module M12 Healthcare Lifecycle, parent BCSO:0001 System.
Definition: "A graded tier of service defined by intensity of monitoring, intervention capability, staffing and authority available to manage a subject's state."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
The definition says "graded tier", a position in a classification; the parent BCSO:0001 System makes it the service unit that delivers the tier. The record treats an instance as a service system classified at a tier, see field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names the tier within a declared scheme, its monitoring intensity, intervention capabilities, staffing ratio and authority. UK adult critical care levels: level 0 (ward), level 1 (ward with outreach support), level 2 (single organ support, higher monitoring), level 3 (advanced respiratory support or multi-organ support) [S1, moderate]. US trauma centres are verified at levels I to IV by resources and capability [S2, high]. ICU admission, discharge and triage criteria map patients to tiers [S3, high].
- Care episode BCSO:0185: the patient's course; level of care is the service tier at which part of it happens.
- Escalation BCSO:0177: movement to a higher tier; the class supplies the target tier that Escalation criterion BCSO:0154 refers to.
- Triage BCSO:0380: the assessment that assigns a tier.
- Acuity BCSO:0381: the patient's need; level of care is the service's capability.

## 4. Necessary conditions
- A declared scheme of ordered tiers.
- Each tier defined by monitoring, intervention capability, staffing and authority.
- A service unit classified at a tier.

## 5. Required attributes
- `scheme`, `tier`, `monitoring` (parameters and frequency), `interventions_available`, `staffing` (ratio and competence), `authority` (who may start which intervention), `unit_ref`, `capacity` (beds), `time` (A02).

## 6. Connections
- is_a BCSO:0001 System (parent).
- has quality (BCSOR:117) BCSO:0048 Capacity.
- has part (BCSOR:001) BCSO:0172 Agent: staff.
- has process (BCSOR:002) BCSO:0236 Observation act: monitoring.
- governed by (BCSOR:059) BCSO:0179 Policy: admission and discharge criteria [S3, high].
- constrained by (BCSOR:018) BCSO:0459 Intervention ceiling.

## 7. Domain profile bindings
Not warranted: level schemes are national or institutional (ICS levels, ACS trauma levels) and are not coded in any named terminology profile.

## 8. Physiological exemplar
A haemorrhaging trauma patient is triaged to a level I trauma centre; after damage-control surgery and on noradrenaline with mechanical ventilation, the patient needs level 3 critical care; on stepping down to single-organ support the patient moves to level 2 [S1, moderate] [S2, high]. Each move changes the monitoring available to detect the next deterioration [authoring judgment].

## 9. Failure and pathophysiology
Under-triage: a patient at a tier below need, so deterioration is detected late. Over-triage: scarce capacity used by patients who could be managed lower. Delayed transfer when the target tier is full [S3, high].

## 10. Observables and measurement
Unit designation, staffing ratios, monitoring logs, time from escalation decision to arrival at the target tier, bed occupancy [S1, moderate] [S3, high].

## 11. Temporal behaviour
A patient's level can change within hours (escalation, step-down); unit capacity varies by shift and occupancy [authoring judgment].

## 12. Clinical reasoning use
Question: at which tier can this patient's state be safely managed, and is there capacity there? Ignoring level of care leaves escalation without a target and step-down without a criterion [S3, high].

## 13. Intervention and pharmacological evidence
Society of Critical Care Medicine guidelines recommend admission, discharge and triage criteria matched to institutional tiers of care [Evidence: guideline] [S3, high]. Care at level I trauma centres was associated with lower mortality for severe injury [Evidence: observational] [S4, moderate].

## 14. Non-biological realization
A tiered inference cascade (small model, large model, human expert) or edge versus cloud service tiers, with routing by difficulty and escalation when the lower tier's confidence is insufficient. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
An ordered set of tiers L_0 < L_1 < ... < L_n, each a tuple (M, I, S, Auth, Cap) of monitoring, interventions, staffing, authority and capacity; placement maps patient need to the lowest tier with I ⊇ required interventions, M sufficient for risk and Cap > 0, subject to the ceiling [authoring judgment].

## 16. Parameters and ranges
- nurse-to-patient ratio, UK level 3 critical care | NPR_L3 | 1:1 | nurses per patient | [S5, moderate]
- nurse-to-patient ratio, UK level 2 critical care | NPR_L2 | 1:2 | nurses per patient | [S5, moderate]

## 17. Computational realization
A `LevelOfCare` record for each unit: tier, capabilities, staffing, authority and live capacity. RT08 uses it as the target of escalation and step-down; RT09 checks that an intervention is available and authorized at the patient's current tier; RT11 raises an obligation when need exceeds the current tier. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It supplies Resources(a, Z_t) and Authority(a, G_t) to P007 ActionAdmissible: an intervention unavailable at the current tier is not admissible there. [authoring judgment]

## 19. Executable check
`place(patient, scheme)` returns a tier. It refuses a placement below the tier the required interventions need, refuses one above a valid intervention ceiling, and refuses a tier with no declared capacity.

## 20. Falsifier
If patients placed by the tier scheme had no better detection of deterioration or outcomes than patients placed regardless of it, the scheme's tiers would not mark real differences in capability.

## 21. Competency questions
- At which tier can this patient be safely managed?
- Is the target tier available, and is it within the patient's ceiling?
- Which interventions can be started at the current tier, and by whom?

## 22. Axiom bindings
- A01 Contextualized identity: a tier is defined only within a declared scheme.
- A25 Authority before mutation: tiers differ in who may start which intervention.
- A55 Network reserve semantics: tier capacity is networked; access depends on transfer and routing.

## 23. Source register
- S1: Intensive Care Society, 2021, Levels of adult critical care, second edition, Intensive Care Society, London; edition and page to confirm.
- S2: American College of Surgeons Committee on Trauma, 2022, Resources for Optimal Care of the Injured Patient, American College of Surgeons, Chicago; edition and page to confirm.
- S3: Nates JL, Nunnally M, Kleinpell R et al., 2016, ICU admission, discharge, and triage guidelines: a framework to enhance clinical operations, development of institutional policies, and further research, Critical Care Medicine 44(8):1553 to 1602, doi:10.1097/CCM.0000000000001856.
- S4: MacKenzie EJ, Rivara FP, Jurkovich GJ et al., 2006, A national evaluation of the effect of trauma-center care on mortality, New England Journal of Medicine 354(4):366 to 378, doi:10.1056/NEJMsa052049.
- S5: Faculty of Intensive Care Medicine and Intensive Care Society, 2019, Guidelines for the Provision of Intensive Care Services (GPICS), edition 2, London; staffing standards; page to confirm.

## 24. Known gaps and limitations
Release finding: the definition describes a tier (a classification position), while the parent BCSO:0001 System describes a service unit; one should be adjusted, or the class split into a tier specification (information content entity) and the unit that bears it. Schemes differ by country and by specialty (critical care, trauma, neonatal), so the tier is meaningful only within its scheme. Relation wished for: "placed at" from a subject or care episode to a level of care.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
