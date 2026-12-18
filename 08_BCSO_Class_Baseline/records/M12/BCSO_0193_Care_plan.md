---
id: BCSO:0193
label: Care plan
module: M12
parent: Information content entity
constraints: A16, A19, A24, A38
predicates: P008
links:
  - BCSOR:001 BCSO:0192 | has part: the plan contains its care goals
  - BCSOR:001 BCSO:0143 | has part: the plan contains ordered interventions and their dependencies
  - BCSOR:001 BCSO:0154 | has part: contingencies are carried as escalation criteria
  - BCSOR:040 BCSO:0124 | justified by: the plan rests on the working diagnosis
  - BCSOR:053 BCSO:0174 | authorized by: a plan is adopted under clinical authority
  - BCSOR:060 BCSO:0196 | recorded in: the plan is held in the clinical record
---
# BCSO:0193 Care plan

## 1. Identity
ID BCSO:0193, label Care plan, module M12 Healthcare Lifecycle, RC-3.0 parent Information content entity.
RC-3.0 definition: "Coordinated specification of goals, interventions, responsibilities, monitoring, contingencies, and review over a care interval."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A plan specification, an information content entity. Parent fits. It specifies; it does not occur. [authoring judgment]

## 3. Scope and distinctions
An instance needs goals, interventions, assigned responsibilities, monitoring, contingencies and a review point over a declared interval. A massive haemorrhage plan (control bleeding in theatre, transfuse by ratio, monitor viscoelastic tests, escalate to interventional radiology if bleeding persists, review hourly) is one.
- Care episode BCSO:0185: what happened; the plan is what was intended.
- Order BCSO:0194: one authorized directive; a plan coordinates many and is not itself an executable order.
- Intervention sequence BCSO:0143: the ordering of interventions; a plan adds goals, roles, monitoring and review.
- Policy BCSO:0179: a general rule across patients; a plan is patient-specific.

## 4. Necessary conditions
- At least one goal and at least one intervention linked to it.
- Assigned responsibility for each intervention.
- A monitoring criterion and a review point; without review it is a list, not a plan.

## 5. Required attributes
- `patient_ref`, `episode_ref`, `period`, `goals[]`, `activities[]` with `responsible_role`, `dependencies[]`, `monitoring[]`, `contingencies[]`, `review_at`, `author`, `status`, `version`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has part (BCSOR:001) BCSO:0192 Care goal: haemorrhage control; target pressure until then.
- has part (BCSOR:001) BCSO:0143 Intervention sequence: haemorrhage control before definitive repair; blood products before crystalloid.
- has part (BCSOR:001) BCSO:0154 Escalation criterion: persistent transfusion need beyond a declared volume triggers interventional radiology or return to theatre.
- justified by (BCSOR:040) BCSO:0124 Diagnosis: haemorrhagic shock from splenic and pelvic injury.
- authorized by (BCSOR:053) BCSO:0174 Authority: the trauma team leader.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation.
- Incoming: Care episode BCSO:0185 is governed by it; Order BCSO:0194 is governed by it.

## 7. Domain profile bindings
HL7 FHIR R4 CarePlan is the clean match, with goal, activity, careTeam, period and status [S1, high].

## 8. Physiological exemplar
A major haemorrhage protocol specifies early balanced transfusion (red cells, plasma and platelets), tranexamic acid, calcium monitoring, warming, and goal-directed coagulation management by viscoelastic or laboratory tests, with damage-control surgery for haemorrhage control [S2, high]. ATLS defines massive transfusion as more than 10 units of blood in 24 hours, or more than 4 units in 1 hour [S3, moderate].

## 9. Failure and pathophysiology
Plans fail by omission (no contingency for persistent bleeding), by sequence error (definitive surgery before physiological stabilization), by unassigned responsibility, and by never being reviewed as the state changes. A narrative plan with no explicit dependencies cannot be checked (A19). [authoring judgment]

## 10. Observables and measurement
Plan completeness (goals, activities, roles, monitoring, review present), adherence (activities done on time), and goal achievement at review [S1, high]. These measure the plan and its execution, not the patient. [authoring judgment]

## 11. Temporal behaviour
Resuscitation plans are revised every few minutes to hours; chronic disease plans every few months. Each revision is a new version; old versions must stay reconstructable. [authoring judgment]

## 12. Clinical reasoning use
Question: what are we doing, why, who does it, what are we watching, and what do we do if it fails? Ignoring the class leaves contingencies unstated, so persistent bleeding is noticed late. [authoring judgment]

## 13. Intervention and pharmacological evidence
Use of a predefined massive transfusion protocol and early balanced product ratios is guideline-recommended [Evidence: guideline] [S2, high]. In the PROPPR trial, 1:1:1 versus 1:1:2 plasma:platelet:red cell ratios did not differ in 24-hour or 30-day mortality, but more 1:1:1 patients achieved haemostasis and fewer died of exsanguination by 24 hours [Evidence: RCT] [S4, high].

## 14. Non-biological realization
An incident response runbook instantiated for one outage, with goals, assigned actions, monitoring and rollback contingencies. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Plan = ⟨G, A, R, D, M, C, review⟩ where G is goals, A activities, R: A → roles, D ⊆ A × A a precedence DAG, M monitoring criteria, C contingency rules (condition → action). Valid iff every a ∈ A links to some g ∈ G, R is total, and D is acyclic.

## 16. Parameters and ranges
- ATLS definition of massive transfusion | MT_def | more than 10 | units of blood in 24 h | [S3, moderate]
- PROPPR high-ratio arm plasma:platelets:red cells | ratio_1 | 1:1:1 | units ratio | [S4, high]

## 17. Computational realization
A versioned plan graph in RT06 (event-sourced state store); RT08 (planner) proposes and revises it; RT05 (semantic validator) checks goal links, roles and acyclic dependencies (A19); RT11 (monitor) turns monitoring criteria and contingencies into obligations and escalation events that must be resolved (P008). [authoring judgment]

## 18. Predicate roles
- P008 ObligationsResolved(O_t, Profile): the plan's monitoring, review and contingency items generate obligations O_t; P008 is evaluated over them. P008's release source basis names Validation obligation BCSO:0211, not this class; the binding is by role, not by source [authoring judgment].

## 19. Executable check
`plan_valid(p)` refuses a plan with an intervention linked to no goal, an activity with no responsible role, a cyclic dependency, or no review point.

## 20. Falsifier
If plans with explicit contingencies and dependencies produced no faster escalation for persistent bleeding than narrative plans, the structural requirements of this record would be unsupported.

## 21. Competency questions
- Who is responsible for checking fibrinogen, and what happens if it is low?
- What is the escalation if transfusion need persists after surgery?

## 22. Axiom bindings
- A16 Intervention rationale: each planned intervention carries a target, rationale, expected response and monitoring criterion.
- A19 Sequence semantics: required order is represented as dependencies.
- A24 Handoff sufficiency: the plan is the core content of a handoff.
- A38 Goal plurality: conflicting goals within the plan carry declared priority.

## 23. Source register
- S1: HL7 International, FHIR Release 4 (4.0.1), 2019, CarePlan resource definition.
- S2: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; chapter 3, Shock, massive transfusion (page not verified); definition as summarized in American College of Surgeons Committee on Trauma, 2018, ATLS 10th edition offers new insights into managing trauma patients, Bulletin of the American College of Surgeons, June 2018; verified 2026-12-18.
- S4: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5):471 to 482.

## 24. Known gaps and limitations
The release definition lists six components but does not say which are necessary; this record requires goals, roles, monitoring and review. No predicate names this class although plan contingencies are a main source of obligations for P008. The massive transfusion definition varies (alternatives use units per hour), so it is graded moderate.
S3 corrected 2026-12-18: massive transfusion definition changed from "10 or more red cell units in 24 h" to the ATLS 10th edition definition, more than 10 units in 24 h or more than 4 units in 1 h.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
