# P3 independent grading plan

## Question and decision

The designated AI grading reviewer will test whether a deterministic policy uses up to three binary observations to choose a feasible service plan with less loss than every registered practical control. The candidate must also attain the exact minimum attainable by an adaptive three-test policy. This registration precedes access to candidate and custody files. It covers offline service-1 examples on shared infrastructure. It cannot certify real operations or independent institutional custody.

Use exactly 32 groups per service, numbered 0 through 31, with 12 equiprobable worlds per group. Evaluate all D21, D04 and D17 groups once. Each group supplies 10 to 14 distinct five-action plans feasible in every world and eight binary sensors. The group is the unit of comparison. Related worlds, alternative policies and repeated executions do not increase the sample. No replacement, refitting, optional extension or pooling across services.

## Evidence

The task file is a JSON list. Each row contains `domain`, `group`, `worlds`, `plans` and `sensors`. Sensor rows each contain 12 outcomes in world order. The candidate file is another JSON list keyed by `domain` and `group`, with 12 ordered `decisions`. Each decision supplies `tests`, the realized sequence of sensor indices, and `plan`, a supplied plan index. Indices start at zero.

All arms receive the same hypothesis set, common plans and sensor model. Only requested sensor outcomes identify the active world. No path may test a sensor twice or exceed three tests. All tests cost zero in this benchmark. At every history, including the empty history, two worlds with the same prior observations must induce the same next test or terminal decision. Reject malformed evidence, duplicate or missing groups, infeasible plans and histories inconsistent with this information rule. Retain failures. A consistency check on traces alone cannot prove absence of unrecorded access.

## Scoring

Reconstruct costs with the independent service-1 equations. D21 and D17 use total late minutes over five jobs. D04 uses total kWh. At a terminal observation history choose the supplied plan with lowest sum over surviving worlds. Break plan ties by the lowest index. The candidate receives the cost of its submitted plan. Do not substitute a better one.

For each group sum loss over all 12 worlds. Full information gives the sum of the per-world minimum over the supplied plans. Subtract it from the policy total for group regret. Report the arithmetic mean of these totals and regrets over 32 groups per service. Also report expected regret per world by dividing by 12.

| Control | Decision rule |
| --- | --- |
| No test | Choose one plan from the prior. |
| Fixed | Test sensors 0, 1 and 2. |
| Uniform random | Take the exact mean of the 56 unordered triples. |
| Greedy entropy | At each step choose the most balanced available split. |
| Greedy one-step loss | Minimize the sum of the best immediate terminal costs in the two branches. |
| Strongest fixed triple | Optimize over all 56 nonadaptive triples before any outcomes. |
| Adaptive optimum | Recursively minimize the sum of optimal branch losses with one fewer test left. |

Adaptive controls skip constant splits, use the lowest informative index on a tie and continue through zero immediate gain. They stop after three tests, when a common best plan attains full information on the surviving worlds or when no informative split remains. Tied fixed triples use lexicographic order. The exact adaptive comparator bounds attainable performance. An alternative optimal probe sequence can attain the same score.

**PASS requires all checks.** The candidate must observe the information and budget rules, break plan ties by lowest index, improve the mean loss strictly against each of the six practical controls separately in each service, and match the exact adaptive optimum on every group. Calculate differences as control minus candidate using exact rational arithmetic. Report each group difference, including ties and losses, and the favorable, tied and unfavorable counts. No statistical or general intelligence claim follows from a positive empirical difference.
