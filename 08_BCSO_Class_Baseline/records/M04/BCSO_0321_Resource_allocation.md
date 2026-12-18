---
id: BCSO:0321
label: Resource allocation
module: M04
parent: BCSO:0014
constraints: A25, A38, A51, A52
predicates: none
links:
  - BCSOR:018 BCSO:0049 | constrained by: allocation distributes only what is currently available
  - BCSOR:020 BCSO:0052 | allocation responds to competing demands from recipients
  - BCSOR:093 BCSO:0273 | the allocation process applies a declared decision rule (the allocation criteria)
  - BCSOR:088 BCSO:0266 | allocation has declared objectives (survival, fairness, throughput)
  - BCSOR:059 BCSO:0179 | allocation is governed by a policy (massive transfusion protocol, crisis standards of care)
  - BCSOR:053 BCSO:0174 | high-consequence allocation is authorized by a declared authority
---
# BCSO:0321 Resource allocation

## 1. Identity
ID BCSO:0321, label Resource allocation, module M04 Resource, Capacity & Reserve, parent BCSO:0014 Process (RC-3.0 Tier 1 addition).
Definition: "A process distributing limited resources among competing demands or recipients according to declared criteria."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A process, often a decision process. Parent Process (BCSO:0014) fits. The definition's "declared criteria" makes it a governed process; physiological redistribution fits only by analogy, see field 24. [authoring judgment]

## 3. Scope and distinctions
Instances: assigning group O blood products among simultaneous trauma patients; ICU bed allocation; ventilator allocation under crisis standards; organ allocation; triage in a mass-casualty incident.
- Consumption BCSO:0055: using a resource; allocation decides who uses it.
- Resource deficit BCSO:0057: shortage; allocation is the response when demand exceeds availability.
- Triage BCSO:0380: a prioritization process for patients, often the first step of allocation.
- Supply-demand matching BCSO:0722: physiological matching of supply to demand by regulation, without declared criteria (blood flow redistribution in shock).

## 4. Necessary conditions
- A limited resource (available capacity below total demand, or at risk of being so).
- Two or more competing demands or recipients.
- Declared criteria. Without them the process is not allocation in this sense but first-come use.

## 5. Required attributes
- `resource_ref`, `available_amount`, `recipients[]` with demands, `criteria` (decision rule), `objectives[]`, `policy_ref`, `authority_ref`, `allocation_result`, `time`, `review_interval`.

## 6. Connections
- is_a BCSO:0014 Process (parent).
- constrained by (BCSOR:018) BCSO:0049 Available capacity: units of blood on the shelf.
- responds to (BCSOR:020) BCSO:0052 Demand: transfusion need of each patient.
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule: triage category, likelihood of benefit.
- has objective (BCSOR:088) BCSO:0266 Objective: maximize lives saved, with fairness constraints.
- governed by (BCSOR:059) BCSO:0179 Policy: massive transfusion protocol, crisis standards of care.
- authorized by (BCSOR:053) BCSO:0174 Authority: the incident commander or triage officer.

## 7. Domain profile bindings
Not warranted: allocation is a generic process; domain artefacts (organ allocation policies, crisis standards) are policies recorded in their own classes.

## 8. Physiological exemplar
Clinical: in a mass-casualty incident with limited group O red cells and plasma, the blood bank and trauma leads allocate products among patients by triage category and bleeding severity under the massive transfusion protocol [S3, moderate]. Physiological analogue: in haemorrhage, sympathetic vasoconstriction redistributes a reduced cardiac output away from skin, splanchnic and renal beds toward brain and heart [S1, high], a regulated allocation without declared criteria (field 24).

## 9. Failure and pathophysiology
Failures: criteria not declared (ad hoc allocation), criteria that encode bias, stale availability data, and allocation that ignores reserve so the next patient finds nothing. Physiologically, prolonged redistribution damages the deprived beds (gut ischaemia, acute kidney injury) [S1, high]. The reasoning failure is collapsing plural objectives into one score without declaring the trade-off (A52). [authoring judgment]

## 10. Observables and measurement
Allocation records (who received what, when, under which criterion), stock levels, unmet demand, time to allocation, and outcomes by recipient group. [authoring judgment]

## 11. Temporal behaviour
From seconds (triage) to months (organ waiting lists); allocation is repeated as availability and demand change, and criteria are reviewed. [authoring judgment]

## 12. Clinical reasoning use
Question: given that not everyone can have it, who gets it, why, and on whose authority? Ignoring it leaves scarce-resource decisions implicit and unreviewable. [authoring judgment]

## 13. Intervention and pharmacological evidence
Published ethical frameworks for scarce-resource allocation recommend explicit criteria (maximizing benefit, priority to the worst off, equal treatment), applied consistently and reviewed [Evidence: expert consensus] [S2, high] [S4, high].

## 14. Non-biological realization
CPU or GPU scheduling across jobs, bandwidth allocation by weighted fair queuing, attention allocation across tasks in an agent. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Choose x_i ≥ 0 for recipients i to optimize objectives f(x) = (f_1(x), ..., f_m(x)) subject to Σ x_i ≤ R_available and x_i ≤ d_i (demand), under declared criteria (priority order, weights or a lexicographic rule). Plural objectives give a Pareto set; the declared rule picks a point.

## 16. Parameters and ranges
- available resource | R_available | context specific (units on hand) | resource unit | [authoring judgment]
- demand of recipient i | d_i | context specific | resource unit | [authoring judgment]
- fraction of total demand that can be met | R_available / Σ d_i | 0 to 1; allocation is needed when below 1 | dimensionless | [authoring judgment]

## 17. Computational realization
An `AllocationDecision` with resource, recipients, criteria, objectives, policy, authority and result. RT08 (planner) proposes allocations under the declared rule; RT09 (assurance kernel) refuses execution without the required authority (A25); RT12 records the criteria and data used so the decision can be replayed and reviewed; RT05 (semantic validator) refuses a single-score allocation with no declared aggregation rule (A52). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Each allocation is an action evaluated by P007 ActionAdmissible (Resources and Authority terms), and abstains under P016 SafeAbstentionRequired when availability or authority is UNKNOWN. [authoring judgment]

## 19. Executable check
`allocate(resource, recipients, rule, authority)` refuses allocation without declared criteria or authority, refuses allocations whose total exceeds availability, and refuses a multi-objective allocation without a declared trade-off rule.

## 20. Falsifier
If allocations recorded under declared criteria could not be reproduced from those criteria and the recorded data, the process was not following its declared criteria and the record's model of it would be wrong.

## 21. Competency questions
- Under which criteria and authority was this scarce resource allocated?
- What demand went unmet, and for whom?
- Which objectives were traded off, and how?

## 22. Axiom bindings
- A25 Authority before mutation: allocation of scarce resources is gated by role and policy.
- A38 Goal plurality: competing objectives are declared with priorities.
- A51 Decision objective explicitness: the allocation names its objective, benefits, harms and authority.
- A52 Value plurality: a single score is not treated as value-neutral.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; circulatory shock and nervous regulation of the circulation (chapter/page to confirm).
- S2: Persad G, Wertheimer A and Emanuel EJ, 2009, Principles for allocation of scarce medical interventions, Lancet 373(9661):423 to 431.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons; shock and disaster appendices (chapter/page to confirm).
- S4: Emanuel EJ et al., 2020, Fair allocation of scarce medical resources in the time of Covid-19, New England Journal of Medicine 382(21):2049 to 2055.

## 24. Known gaps and limitations
Release finding: "according to declared criteria" excludes physiological redistribution of blood flow, which the why_needed draft does not mention but which the haemorrhage exemplar most needs; that case belongs to Supply-demand matching BCSO:0722. The ATLS citation for mass-casualty blood allocation is general, graded moderate. Field 16 has no universal values; allocation parameters are context specific.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
