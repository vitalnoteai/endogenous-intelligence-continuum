---
id: BCSO:0326
label: Queue
module: M04
parent: BCSO:0047
constraints: A02, A34, A55
predicates: none
links:
  - BCSOR:118 BCSO:0052 | has member: each waiting demand (patient, request, task) is a member of the queue
  - BCSOR:018 BCSO:0058 | constrained by: the service rate at the bottleneck sets how fast the queue drains
  - BCSOR:117 BCSO:0327 | has quality: departure rate (throughput) is a quality of the queueing system
  - BCSOR:007 BCSO:0017 | queue length (work in process) and waiting time are its state variables
  - BCSOR:059 BCSO:0179 | the service discipline (first come first served, triage priority) is set by policy
---
# BCSO:0326 Queue

## 1. Identity
ID BCSO:0326, label Queue, module M04 Resource, Capacity & Reserve, RC-3.0 parent BCSO:0047 Resource pool. Tier 2.
Definition (RC-3.0 additions): "An ordered set of demands awaiting service by a capacity-limited resource, characterized by arrival rate, service rate, discipline and work in process."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An aggregate of demands with an ordering, plus the parameters of the service process. Parent Resource pool (BCSO:0047) fits poorly: the members are demands waiting for a resource, not available resource (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: patients waiting to be seen or for an inpatient bed in an emergency department [S2, high]; samples awaiting analysis in a laboratory; requests in a server's run queue.
- Demand BCSO:0052: the queue's members.
- Bottleneck BCSO:0058: the capacity-limited step; queues form in front of it.
- Buffer BCSO:0320: absorbs perturbation of a variable; a queue is waiting demand, though it buffers variability between arrival and service.
- Triage BCSO:0380: a process that sets priority order; a priority queue is its result.

## 4. Necessary conditions
- Demands that cannot all be served at once.
- A capacity-limited server.
- An ordering (discipline). Without waiting demands, there is capacity but no queue.

## 5. Required attributes
- `server_ref`, `arrival_rate` λ, `service_rate` μ per server, `servers` c, `discipline`, `members[]` with arrival times, `work_in_process` L, `mean_wait` W, `interval` (A02).

## 6. Connections
- is_a BCSO:0047 Resource pool (RC-3.0 parent; poor fit).
- has member (BCSOR:118) BCSO:0052 Demand: each waiting patient or request.
- constrained by (BCSOR:018) BCSO:0058 Bottleneck: inpatient bed availability drains the ED boarding queue.
- has quality (BCSOR:117) BCSO:0327 Throughput: departure rate.
- has state variable (BCSOR:007) BCSO:0017 State variable: queue length, waiting time.
- governed by (BCSOR:059) BCSO:0179 Policy: discipline (triage priority).

## 7. Domain profile bindings
Not warranted: queues lack clinical terminology codes; ED crowding metrics are operational measures without a standard code binding.

## 8. Physiological exemplar
Emergency department crowding: in the input-throughput-output model, crowding arises when arrivals and boarding of admitted patients awaiting inpatient beds exceed the department's capacity to process patients [S2, high]. Little's law, L = λW, links average number in the department L, arrival rate λ and average time in system W for any stable queue [S1, high]: at 10 arrivals per hour and a 4-hour average stay, about 40 patients are in the department. [authoring judgment]

## 9. Failure and pathophysiology
As utilization approaches 1, waiting time rises steeply and nonlinearly; above 1 the queue grows without bound [S3, high]. ED crowding is associated with delays to treatment and worse outcomes, including higher mortality in several studies [S4, moderate]. A haemorrhaging patient waiting in a crowded department may decompensate before being seen. [authoring judgment]

## 10. Observables and measurement
Queue length (count), waiting time (minutes, from timestamps), arrival and departure counts per hour, boarding time; read from tracking-system timestamps [S4, moderate].

## 11. Temporal behaviour
Queues fluctuate with arrival patterns (daily and weekly cycles in EDs) over hours; transient build-up and drain after surges; long waits when utilization stays near 1. [authoring judgment]

## 12. Clinical reasoning use
Question: how long will this patient wait, and is the waiting itself a hazard? Ignoring queue structure leads to adding capacity at the wrong step or to blaming the ED for a downstream bed bottleneck [S2, high].

## 13. Intervention and pharmacological evidence
Interventions targeting ED crowding include adding inpatient capacity, streaming and fast-track pathways and improved hospital flow; evidence is mostly observational and heterogeneous [Evidence: observational] [S4, moderate].

## 14. Non-biological realization
Request queues in a web service, scheduler run queues, inference batching queues; Little's law holds identically. Mapping kind: identity (same mathematics); TM0. [authoring judgment]

## 15. Mathematical representation
Little's law L = λW for a stable system [S1, high]. For a single-server M/M/1 queue, utilization ρ = λ/μ < 1 and mean wait in queue W_q = ρ / (μ − λ) [S3, high]; for c servers ρ = λ/(cμ).

## 16. Parameters and ranges
- arrival rate | lambda_q | context specific | demands per hour | [authoring judgment]
- service rate per server | mu_q | context specific | demands per hour | [authoring judgment]
- work in process | L_q | form: lambda_q × W (Little's law) | count | [S1, high]
- utilization at which the queue is unstable | rho_crit | 1 | dimensionless | [S3, high]

## 17. Computational realization
A `Queue` object with members, discipline, arrival and service statistics. RT11 (monitor) tracks length and wait against thresholds and raises alerts; RT08 (planner) uses Little's law to predict wait; RT05 (semantic validator) refuses a steady-state prediction when ρ ≥ 1. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Waiting time of a member can enter P007 ActionAdmissible (Resources) and P016 SafeAbstentionRequired when the server needed is unavailable. [authoring judgment]

## 19. Executable check
`queue_state(arrivals, departures, interval)` refuses a Little's-law estimate when the interval does not cover a stable period or ρ ≥ 1, refuses members without arrival time, and refuses a priority order without a declared discipline.

## 20. Falsifier
If, over a long stable interval, measured average work in process differed materially from arrival rate times average time in system, the counts or timestamps would be wrong or the system not stable.

## 21. Competency questions
- How many demands are waiting, for how long, and at which step?
- Is utilization near or above 1, so waiting will grow?

## 22. Axiom bindings
- A02 State-time binding: queue length and wait are time-indexed.
- A34 Semantic determinacy: rates, units and discipline must be declared for deterministic validation.
- A55 Network reserve semantics: queues in a network of servers depend on routing and topology.

## 23. Source register
- S1: Little JDC, 1961, A proof for the queuing formula L = λW, Operations Research 9(3):383 to 387.
- S2: Asplin BR et al., 2003, A conceptual model of emergency department crowding, Annals of Emergency Medicine 42(2):173 to 180.
- S3: Gross D, Shortle JF, Thompson JM and Harris CM, 2008, Fundamentals of Queueing Theory, 4th edition, Wiley (chapter/page to confirm).
- S4: Hoot NR and Aronsky D, 2008, Systematic review of emergency department crowding: causes, effects, and solutions, Annals of Emergency Medicine 52(2):126 to 136.

## 24. Known gaps and limitations
Release finding: the parent Resource pool ("a bounded collection of a resource available") does not fit a set of waiting demands; Entity aggregate or a new "demand aggregate" parent would fit. No relation means "served by"; constrained by is the nearest. Wished relation: "served by / serves".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
