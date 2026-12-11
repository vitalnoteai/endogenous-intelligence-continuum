# D14 cooling and dispatch diagnostic

All numbers below are **digital twin simulations**. Protocol [2e0f900](protocol.json) was committed before these fresh runs. The native hardware, demand, cooling, reserve, power and recovery equations are unchanged. The new rule changes only a proposed distribution of work across eight racks. There is no deployment, field efficiency estimate or competitive qualification.

## What caused the temperature null?

The previous [24-step result](../native_models/central/replay/D14.json) replayed exactly. The read-only observation tap produced the same trace digest, and the historical interpreted and compiled paths had zero maximum absolute difference. Two mechanisms explain the null.

1. The engine receives wet bulb directly. Adding 2 °C to dry bulb alone leaves both inputs to the thermal calculation and all outputs unchanged, across all 48 fresh paired controller and workload comparisons.
2. Even a wet-bulb perturbation left the original six-hour result at 2,137.297 kWh. Free-cooling capacity stayed saturated at 690 kW. The same demand with a fixed 22 °C then 24 °C wet bulb reduced available free cooling from 345 to 230 kW and increased consumption by 64.538 kWh. These are artificial sensor controls.

Over each fresh 48-hour horizon both wet-only and linked warming changed total energy for every controller and schedule. Under equal sharing, a two-degree wet increment moved 248 intervals from maximum to interior cooling capacity with **zero** power changes in those intervals. The chiller was idle in both arms. Conversely, 448 of 454 intervals with zero free capacity in both arms changed power, consistent with the separate wet-bulb dependence of chiller efficiency. The state counts in [results.json](results.json) distinguish capacity, utilization and power response.

## An online bound on unnecessary activation

In this twin a powered rack has fixed idle power, a linear term in assigned work and a 1 kW cost per integer active server slot. Holding all powered racks and total work fixed removes the first two terms from the optimization. Equal sharing can pay for several partly occupied slots.

[dispatch.py](dispatch.py) remembers the largest **eligible equal share observed so far** including the current step. Call that per-rack cap p. Only homogeneous, fully powered, event-free states with no material queue, full battery and a feasible unsupported equal proposal qualify. On other steps the original dispatch stands.

For aggregate work d, start every rack at k = floor(d/8). The remaining work r = d − 8k fits on m = ceil(r / min(1, p − k)) racks for nonzero r. Divide r equally over those m racks and rotate their indices by step. This minimizes activation subject to p. To see why, let b = floor(p). Up to 8b slots can each carry one unit. Each additional slot can carry at most p − b, once per rack. The maximum work at N slots is bounded by

    min(N, 8b) + min(8, max(0, N − 8b)) × (p − b) + 8 × 10⁻¹⁰

The last term allows for native ceiling roundoff. The verifier enumerates 0 through 64 slots and checks the first sufficient count against the realized allocation. For example 34 units with p = 4.5 require at least 36 slots. Equal sharing uses 40. The proof is per eligible interval under that prefix cap. It gives no global optimum over other caps, nonuniform hardware or an entire workload.

The projection met this minimum in **11,582 of 11,582 eligible intervals** across all 64 contexts. Of 12,288 candidate steps, 9,390 changed, 2,192 already used the minimum and 706 retained native dispatch during events, backlog or recharge. In the original weather, 9,106 avoided slot-intervals at 0.25 hours explain all 2,276.5 kWh of lower IT consumption. Variable cooling and facility losses account for the remaining 225.695 kWh of facility savings.

## Paired energy and service

Eight fresh seeds each supply a 48-hour schedule in each fault stratum. Positive differences mean the reference consumed more. Brackets give the first and last of the eight paired differences, used as median intervals under the registered assumptions. The gate requires lower facility energy and energy per completed node-hour beyond numerical tolerance with the protected conditions met.

| Reference | Native events | Facility kWh saved, median [range] | kWh saved per completed node-hour, median [range] | Pairs meeting gate |
|---|---|---:|---:|---:|
| Equal water-fill | Off | 168.050 [153.310, 185.331] | 0.08121 [0.07438, 0.08962] | 8/8 |
| Equal water-fill | On | 147.971 [94.775, 166.531] | 0.07160 [0.04588, 0.08053] | 8/8 |
| Native packing | Off | −27.022 [−40.298, −23.064] | −0.01307 [−0.01945, −0.01115] | 0/8 |
| Native packing | On | −35.888 [−87.065, −31.587] | −0.01695 [−0.04180, −0.01531] | 0/8 |

Relative to equal water-fill, aggregate facility consumption fell 0.826% without faults and 0.711% with faults. No interval increased facility power or running maximum return temperature beyond 10⁻⁷ in native units. Delivered work, queue, battery, thermal inventory, bad intervals and recovery episodes matched. All original-weather arms stayed at or below 42.35 °C. Maximum modeled thermal and electrical residuals were each below 10⁻⁹ kW. The faulted schedules retained **26 bad intervals and 10.603 unmet node-hours** under both equal water-fill and the projection. All 16 event episodes recovered within the horizon.

**Limits of the gain.** The instantaneous maximum rack return rose in 2,349 of 3,072 original-weather intervals, by up to 0.884 °C. Mean across-rack load standard deviation increased from 0.012 to 0.262 node equivalents. PUE worsened in 13 of 16 pairs, by up to 0.000318, because IT energy also fell. Native packing consumed less than the projection in every original-weather pair. It exceeded projected peak return by 0.668–1.526 °C in the no-event stratum. In the faulted stratum, service trajectories differed in three pairs and two of those completed less work under packing. These comparisons do not establish dominance. Migration overhead, response latency, wear, per-rack history and real equipment behavior remain unpriced and unvalidated.

Under independent continuous paired effects, each min–max interval covers the population median with probability 99.21875%. Bonferroni gives at least 96.875% jointly over the four comparisons **per endpoint**, or 93.75% over all eight intervals together. The latter does not give a 95% joint guarantee. Weather and fault variations reuse seeds. Ties are retained. There is no supplied practical superiority margin or external comparator.

## Replay and audit

From this directory, Python with the standard library suffices for the offline audit.

    python -B check.py

The checker verifies the raw trace hashes, inputs and weather interventions, work and energy balances, recovery, slot bounds, guarded effects and complete receipt. A synthetic power excursion must fail even with apparent total energy savings. The raw [native.json.gz](native.json.gz) contains the 192 simulated traces and proposal observations, including all fault windows. Each row uses the column order stored in its header. [results.json](results.json) stores every paired change, controller summary and failed constraint. File digests inside the receipt normalize CRLF to LF for code and registration.

For a source replay use CPython 3.14.3, NumPy 2.5.4 and Numba 0.68.1 with JIT enabled and the authorized original archive.

    python -B run.py --archive "<path to Thirty_System_Source_Archives(2).zip>"
    python -B check.py

The runner checks the registered outer, nested, wrapper and physics digests before loading the two source files in a temporary directory. It observes the interpreted solver at lines 129 and 173. Only the candidate modifies the proposed in-memory vector at line 129, before the original bounded solve. No owner files are edited. Replaying without flags compares all uncompressed bytes, including version metadata. Use the optional --write flag on run.py and then check.py only to regenerate both receipts deliberately. The full source replay reproduced SHA-256 415fba1f7440e561dd1efccac713feeb48a112e253c6945af6217f51679aa6af.
