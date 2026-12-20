# P1 service evaluation protocol

This rehearsal checks the evaluator on three offline, five-step simulations. It can establish reproducibility on these workloads. It cannot establish operational value, autonomous discovery or external qualification.

## Freeze and sample

The custodian fixed the private sample before the initial protocol draft and before any scoring. The registered private input has SHA-256 `9a90327fe936dc32cff92115fcaabc3998e9fcfb9705890e500bb6e9702b1190`. Before candidate execution, record the source and environment digests, three methods, allowed observations, budget limits and stop rules. Compare original order, one learned rule and a conditional learned rule on exactly the same inputs. Freeze learned policies before evaluation. Keep the historical study as a public control.

Run **12 public groups per service twice** from clean processes with identical workloads, initial states, training inputs and limits. Require exact agreement on policy, task order, submissions, transition counts, grades and totals. Reconcile any differences in measured resource use. Count repeats once. Then run the **12 precommitted private groups per service once**.

Each group contains a base, a tighter variant, an impossible workload and a separate missing measurement. Allow one follow-up after a correct request. Each public or private run comprises 36 groups, 144 initial cases and 36 permitted follow-ups per method, giving 540 submissions across three methods. Preserve every attempt. No optional extension, replacement, retuning or second submission is allowed.

## Budget and service floors

Allow at most 48 attempted transitions per plan, including rejected moves. Requests and direct proofs consume zero search transitions. No borrowing between tasks. Each method receives at most 5,184 evaluation transitions per public or private run. The separate training allowance is 58,752 transitions per method, covering 24 public development tasks, 51 orderings per task and 48 attempts per ordering. Original order uses no training.

Use at most three disjoint containers per method per run for optional training, initial assessment and measured follow-up. Limit each invocation to 10 CPU seconds, 20 seconds elapsed, 128 MiB of container memory, 96 MiB of child address space and 4 MB of output. Apply the same observation and tool limits. Record actual usage, prior training and human help separately. Declared visits alone cannot verify execution cost.

Require all three plans per group, every correct request and a valid proof for every impossible case, for each method and service. Check all 120 job orders or 3,125 pumping schedules per fully specified task. A proof requires both a verified resource shortfall and zero feasible schedules. Keep unresolved, invalid and interrupted attempts in the denominator.

| Service | Mandatory constraints | Practical mean gain |
| --- | --- | ---: |
| D21 | All five trains, releases, separation, yard and horizon | 0.20 late min/train |
| D04 | Demand, pressure proxy, capacity, exact tank restoration | 1.00 kWh/1,000 m³ |
| D17 | All five orders, releases, setup, energy, scrap and horizon | 0.20 late min/part |

## Decision

Use original minus conditional cost as the primary contrast and single minus conditional as the secondary contrast. Average the three within-group differences first and weight groups equally. Report raw group differences, mean, range, optima and failures by service and split. Do not pool unlike units. The margins describe synthetic effects. A favorable comparison needs full service, the stated gain in the named service and no mean loss in another. The 12 private groups per service support a descriptive check only.

Hold the release on missing evidence, unequal limits, access to answers, duplicate workloads across groups, undetected planted faults, grading discrepancies or failed replay. Record incomplete service as a failed service comparison. A correctly detected method failure can still demonstrate an evaluator check. Stop on a custody breach or broken harness, retain the receipt, retire exposed cases and require a new registration after repair. Shared AI review does not confer third-party custody.
