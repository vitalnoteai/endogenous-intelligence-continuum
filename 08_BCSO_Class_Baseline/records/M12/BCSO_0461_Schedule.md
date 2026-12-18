---
id: BCSO:0461
label: Schedule
module: M12
parent: Information content entity
constraints: A02, A19, A34, A38
predicates: none
links:
  - BCSOR:103 BCSO:0193 | is about: a care plan's activities become executable only once they are placed in time by a schedule
  - BCSOR:018 BCSO:0046 | constrained by: clinicians, rooms, equipment and theatre time are finite, and the constraints are what make scheduling hard
  - BCSOR:118 BCSO:0186 | has member: the scheduled encounters are its members, each with its agent, resource and interval
  - BCSOR:025 BCSO:0457 | contributes to: waiting time and therefore access are produced by the schedule and its policy, not only by capacity
  - BCSOR:103 BCSO:0402 | is about: a dosing regimen is a schedule over a single agent's administrations, and shares its structure
  - BCSOR:044 BCSO:0045 | precedes: a dependency between activities fixes their order, which the schedule must respect
---
# BCSO:0461 Schedule

## 1. Identity
ID BCSO:0461, label Schedule, module M12 Healthcare Lifecycle, release parent Information content entity (upper level), tier 3.
Release definition (RC-3.0 draft): "A time-indexed assignment of planned activities to agents, resources and intervals subject to constraints."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: an assignment, which is a mapping from activities to (agent, resource, interval) triples. It is a plan-like object but not a Plan specification, because it adds no content about how an activity is performed; it says only when, by whom and where. [authoring judgment]

## 3. Scope and distinctions
Instances: an outpatient clinic template with its appointment slots; a theatre list; a nursing roster; a chemotherapy or dialysis calendar; a medication administration schedule; and a job schedule in the computational case. Each names activities, assignees, resources, intervals and the constraints under which the assignment was made.
- Care plan BCSO:0193: what is to be done and why. The schedule is when and by whom; the two are separable, and a plan with no schedule is the ordinary cause of a plan not happening.
- Dosing regimen BCSO:0402: a schedule specialized to the administrations of one agent, with pharmacokinetic rather than resource constraints. The structure is shared, which the link in field 6 records.
- Intervention sequence BCSO:0143: ordering by dependency, which is a constraint the schedule must satisfy rather than the schedule itself.
- Monitoring plan BCSO:0406: what is to be observed and when; its timing component is realized through a schedule.
- Order BCSO:0194: an instruction that something be done. Scheduling is what turns an order into an appointment.
- Queue BCSO:0326: the waiting structure that a schedule and its arrival process together produce. The queue is the state; the schedule is the assignment.
- Observation window BCSO:0230 and Decision horizon BCSO:0231: temporal specifications for a single activity, not assignments across many.

## 4. Necessary conditions
- A set of planned activities, each with a duration or a duration distribution.
- Assignees: agents, resources, or both, each with availability.
- Time intervals assigned to the activities (remove the time index and this is an allocation, not a schedule).
- Constraints the assignment must satisfy: availability, dependency, capacity, and any clinical constraint such as a minimum interval between doses (A19).
- A declared objective or policy, because any non-trivial schedule trades waiting against idle capacity and cannot optimize both (A38).

## 5. Required attributes
- `activities[]` with duration estimates, `assignments[]` of (activity, agent, resource, interval), `constraints[]` with type, `objective` or policy, `slack` and overbooking policy, `revision_history` with reasons, `horizon`, `time_zone` and `granularity` (A02, A34), `no_show_or_cancellation_policy`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0193 Care plan: the schedule places the plan's activities in time, and is about that plan.
- constrained by (BCSOR:018) BCSO:0046 Resource: finite clinicians, rooms, equipment and time are the binding constraints.
- has member (BCSOR:118) BCSO:0186 Encounter: scheduled encounters are its members; a cancelled member leaves a hole whose cost is the class's central practical quantity.
- contributes to (BCSOR:025) BCSO:0457 Access: waiting time is produced jointly by capacity and by scheduling policy, which is why access can be improved without adding capacity.
- is about (BCSOR:103) BCSO:0402 Dosing regimen: a regimen is a schedule over one agent's administrations, so the two share structure and differ in their constraints.
- precedes (BCSOR:044) BCSO:0045 Adaptability: ordering constraints from dependencies, and the schedule's own ability to absorb disruption, are what distinguish a workable schedule from a feasible one.
- Incoming: Order BCSO:0194 generates activities to be scheduled; Continuity of care BCSO:0458 depends on whether the schedule returns a patient to the same clinician; Level of care BCSO:0460 determines which resources are eligible.

## 7. Domain profile bindings
A profile can bind appointment and roster structures to the scheduling resources of an interoperability standard, which is where schedules are actually exchanged between systems; this record names no specific resource identifiers because the author could not verify their current form in this session [authoring judgment].

## 8. Physiological exemplar
Not warranted: a schedule is an operational information artifact with no physiological instance; the clinical content of the class is in fields 9 and 12.

## 9. Failure and pathophysiology
Schedules fail in characteristic, well-studied ways. Variability failure: appointment slots are fixed while service times are variable, so a schedule built on mean durations accumulates delay through a session, which is why slot patterns that front-load or that vary slot length exist [S2, moderate] [S3, moderate]. No-shows and late cancellations leave capacity unused, and overbooking to compensate converts unused capacity into waiting and overtime; the trade-off is a policy choice and not an optimization with one answer [S2, moderate] [S3, moderate]. Dependency violation: an activity scheduled before the one it requires, which in clinical work is a safety matter and not only an inefficiency (A19). Fragmentation: a schedule that satisfies every constraint while returning the patient to a different clinician each time, which degrades continuity and is invisible to a throughput objective [authoring judgment]. In the running exemplar the relevant failure is different again: a resuscitation is not scheduled, it pre-empts, and a theatre list that cannot absorb an emergency laparotomy is a schedule with no slack, which is a design failure rather than a bad day [authoring judgment].

## 10. Observables and measurement
Waiting time to the appointment (days) and in the clinic (minutes), slot utilization, idle time, overtime, no-show and cancellation rates, schedule adherence, and the number of emergency pre-emptions absorbed. These are the standard measures in the scheduling literature, and the first two move in opposite directions under most policy changes, which is why both must be reported [S2, moderate] [S3, moderate].

## 11. Temporal behaviour
A schedule has a horizon and a granularity, and it is revised continuously: the assignment is a living object whose history matters, since a patient's appointment moved three times is a different experience from one appointment. Delay propagates forward within a session and resets between sessions, which is why within-session delay and between-day waiting are separate quantities [S2, moderate] [S3, moderate].

## 12. Clinical reasoning use
Question: when will this happen, who will do it, and what does the timing do to the clinical question? Timing is clinical, not administrative: a test scheduled after the decision it was meant to inform is useless, a dose given outside its interval changes the exposure, and an appointment beyond the safety-netting interval leaves a gap. The error from ignoring the class is treating scheduling as logistics, which hides the clinical cost of delay; the release row's why_needed, naming appointments, rostering, operating room booking and dose timing, holds [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: a schedule is an information artifact rather than an intervention, and the evidence bearing on it is operational research rather than clinical trials; it is cited in fields 9 and 10.

## 14. Non-biological realization
Job scheduling, compute reservation and agent task calendars, as the release row's translation note has it. The correspondence is unusually exact, because the clinical scheduling literature borrowed its formalism from operations research in the first place: activities with durations, resources with availability, constraints, an objective that trades utilization against waiting, and the same pathologies of variability and of overbooking [S1, high] [S2, moderate]. Mapping kind: mechanism-preserving for the queueing and optimization structure, functional for the rest; TM0. [authoring judgment]

## 15. Mathematical representation
An assignment x_{a,r,t} in {0, 1} for activity a, resource or agent r and interval t, subject to availability (Σ_a x_{a,r,t} ≤ 1 for each r, t), capacity, and precedence constraints (start(a_2) ≥ end(a_1) for a_1 before a_2), minimizing a weighted objective such as w_w·E[patient waiting] + w_i·E[resource idle time] + w_o·E[overtime], which makes the trade-off explicit rather than implicit (A38) [S2, moderate] [S3, moderate]. The stochastic layer is what distinguishes clinical scheduling from a deterministic assignment problem: service times are random variables and attendance is a Bernoulli outcome, so the schedule is evaluated in expectation over both, and the optimal slot pattern under variability is not uniform [S2, moderate]. For a dosing regimen the same formalism holds with the resource constraints replaced by exposure constraints on the interval.

## 16. Parameters and ranges
- weights trading patient waiting against idle capacity and overtime | w_w, w_i, w_o | declared per service, no universal value | dimensionless | [S2, moderate]
- availability constraint per resource and interval | cap_rt | at most 1 activity per resource per interval unless capacity is declared higher | count | [authoring judgment]
- outpatient no-show rate reported across settings, the quantity overbooking policies respond to | r_noshow | widely variable between services and populations | percent of booked appointments | [S3, moderate]
- slack reserved for emergency pre-emption on an operating list | s_emergency | service-specific, declared in the policy | minutes per list | [authoring judgment]

## 17. Computational realization
A `Schedule` object: activities, assignments, constraints, objective, revision history. RT01 (state store) holds it as a current assignment plus a revision log; RT04 (type and unit checker) refuses intervals without granularity and time zone (A34); RT05 (semantic validator) refuses an assignment that violates a declared precedence or a minimum dose interval, and refuses an overbooking policy with no declared objective weights; RT07 raises an obligation when a scheduled monitoring activity passes its window unperformed; RT08 (planner) proposes reassignments under the declared objective rather than silently; RT12 keeps the revision history, so that a delay can later be attributed (A26). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, although an unscheduled required activity is a common reason P008 ObligationsResolved is FALSE.

## 19. Executable check
`schedule_valid(schedule)` refuses an assignment that double-books a resource or agent in one interval, refuses an assignment violating a declared precedence or minimum-interval constraint, refuses intervals lacking granularity or time zone, refuses an overbooking or slot policy whose objective weights are undeclared, and refuses to report utilization without also reporting waiting.

## 20. Falsifier
If, in a service with variable service times and non-trivial non-attendance, a uniform slot pattern built on mean durations produced no accumulating within-session delay and no idle time relative to a variability-aware pattern, the stochastic account in field 15 would be wrong for that service and scheduling could be treated as a deterministic assignment problem.

## 21. Competency questions
- When will this activity happen, who will perform it, and with what resource?
- Which constraint is binding, and what would have to give to bring the activity forward?
- What does the chosen policy trade: whose waiting against whose idle time?

## 22. Axiom bindings
- A02 State-time binding: every assignment is indexed to an interval, with granularity and time zone declared.
- A19 Sequence semantics: dependencies between activities are represented as constraints, not as the order in which they happen to be listed.
- A34 Semantic determinacy: intervals, durations, capacities and constraint types are typed well enough for feasibility to be decidable.
- A38 Goal plurality: waiting, utilization and overtime conflict, so the profile declares the priorities rather than assuming a single score.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0461.
- S2: Cayirli T and Veral E, 2003, Outpatient scheduling in health care: a review of literature, Production and Operations Management 12(4):519 to 549.
- S3: Gupta D and Denton B, 2008, Appointment scheduling in health care: challenges and opportunities, IIE Transactions 40(9):800 to 819.

## 24. Known gaps and limitations
Release finding: the definition says "subject to constraints" but does not require a declared objective, and without one a schedule cannot be assessed at all, since every feasible schedule trades waiting against idle capacity; field 4 adds the objective as a necessary condition. Release finding: the release parent is the upper-level label Information content entity although Plan specification would arguably fit better; the record accepts the release parent and notes in field 2 why a schedule is not quite a plan, namely that it carries no content about how an activity is performed. Release finding: Schedule at tier 3 in M12 and Dosing regimen BCSO:0402 at tier 1 in M09 share a structure with no release relation recording it, so a runtime that validates dose intervals and one that validates appointments will not share code; BCSOR:103 is about is used here as the nearest fit. Release finding: nothing in the release expresses pre-emption, which is how emergency work actually enters a clinical schedule, and the slack that makes it possible is carried here as an attribute. The no-show row in field 16 gives no number deliberately: the reported rates vary too widely between services for a single value to be honest, and the author did not have a specific sourced figure.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
