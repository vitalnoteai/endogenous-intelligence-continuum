# Service pilot protocol

This is a public P1 rehearsal for offline simulations. The task specifications are small independent development models of the [three operational assignments](../../DOMAIN_PLAN.md). They use synthetic workloads. There is no connection to live infrastructure.

## Before a new run

**Test service plans** (`eic.pilots`) uses a new random key for every run. The first recorded rehearsal will use 12 workload groups per service. Each group contains a base case, a tighter version of the same task, a separate impossible workload and a separate workload missing a measurement. A correct measurement request permits one follow-up. Count related variants together when assessing independence.

The [generator](../../bridge/continuum/pilots/problems.py) supplies a different development set of 24 workloads. The [worker](../../bridge/continuum/pilots/worker.py) tries 51 rankings of actions by relative features, including the original order. The same search and 48 attempted transitions apply to each. It ranks rules within each task by total cost, penalizes unresolved work and learns a single rule. It can split on a feature of the first available moves when each branch has at least four training tasks and the summed rank loss decreases by more than 51. The branch uses no service identifier. Publish all learned rules before opening evaluation inputs in the run log.

The [runner](../../bridge/continuum/pilots/__init__.py) compares the original order, learned single rule and learned conditional rule. The primary descriptive comparison is the conditional rule against original order. The second comparison removes the condition. Record per-service valid plans, optimum matches, unresolved attempts, costs in native units, measurement requests and justified impossibility. Lower costs are preferable only where both arms served the full workload. Report all failures alongside paired comparisons. No promotion decision follows from this rehearsal.

## What counts as a valid plan

* **D21** uses one track and five trains. Each train starts as soon as its release and separation from the previous departure permit. Enforce yard occupancy at dispatch and the horizon. Score late minutes per delivered train.
* **D04** uses five periods with simultaneous pumping and demand. Maintain minimum pressure using a toy head proxy of one unit per 100 m³ at each period boundary. Enforce storage capacity and restore the initial tank. The rate gives kWh per 100 m³ pumped. Score kWh per 1,000 m³ served.
* **D17** uses five one-part orders on one machine. Enforce releases, setup time when the batch changes, horizon, energy and scrap limits. Score late minutes per accepted part.

The [separate checker](judge.py) reconstructs every action, verifies all required work and recomputes costs. For a complete task it independently tries all 120 orderings or 3,125 pumping schedules. An impossibility claim needs both zero feasible plans and a valid lower bound on service requirements. A failed search can report unresolved. It cannot claim impossibility merely because its budget ran out.

The fixed local worker and verifier run under separate Python processes with temporary directories, a reduced environment, JSON messages and process timeouts. This setup assumes trusted executables. The same machine and repository remain accessible. Output size is checked after collection. Transition counts are verified by deterministic replay of the worker. The verifier checks declared limits. Host-enforced isolation, external custody, full CPU and memory accounting, independent domain validation and a witnessed qualification remain open.
