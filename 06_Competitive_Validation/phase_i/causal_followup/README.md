# Civilian service controls for D28 and D30

The [protocol](protocol.json) was committed alone at `b13dcc18492265b4926d31251a78a75ed7deaaa2` before collecting these outcomes. The source rerun reproduced both compressed records byte for byte after decompression. The original reference and contrast matched all 22 D28 and 37 D30 numeric fields in each arm. [Conditional contrasts and checks](findings.json)

## D28 local service pathways

The original switch controlled both immediate service at an installed tower and eligibility for routed cache targets. The diagnostic supplied independent Boolean answers at the four original checks. It crossed both factors at three ordinary-service seeds and two offered-load settings. The joint settings matched 12 unmodified Boolean runs. Offered traffic, admissions, radio capacity and installed network matched within each four-case block.

| Direct eligibility | Routed eligibility | Latency at original load and seed | Peak transport utilization |
|---|---|---:|---:|
| Enabled | Enabled | 17.83015 ms | 62.35% |
| Enabled | Disabled | 17.89457 ms | 72.32% |
| Disabled | Enabled | 17.83015 ms | 62.35% |
| Disabled | Disabled | 17.98259 ms | 76.04% |

All four delivered 9.29775 Gbit/s. With direct credit disabled, the routing solver could still serve colocated demand without traversing a link. At the original operating point this accounted for 0.4366 Gbit/s. The lower bound is sink receipts less all physical inbound traffic, floored at zero. The upper bound is the smaller of locally sourced flow and sink receipts. Both bounds agreed within floating precision throughout the panel.

Across six blocks, disabling direct service changed latency by at most 0.0000091 ms with routing enabled and raised it by 0.07436–0.09151 ms with routing disabled. Disabling routing raised latency by 0.06443–0.10547 ms with direct credit and 0.15152–0.18201 ms without it. The latency interaction was positive in all six blocks. The largest delivery difference was under 0.000062 Gbit/s, smaller than one routing increment. The highest combined site load was 1.00565 Gbit/s against a 1.2 Gbit/s site allowance. These 24 snapshots include eight critical percentages above 100% and eight aggregate clipping events above 10⁻⁷ Gbit/s. The largest clip was 0.000234 Gbit/s. Native quantization and clipping remain visible in the [source measurements](D28.json.gz).

## D30 ordinary settlement

All 16 runs used the same 8,671 payment instructions and original processing rules. At the original $17 million per bank with $12 million immediately usable, raising the reserve delay from zero to one interval increased the queue integral from 48 to 49 instruction-intervals. Both queues cleared. Four intervals reduced the integral to 47, and eight produced 60. The response was nonmonotone. At eight intervals the payment queue closed empty while $439,391.64 of treasury transfers remained pending.

| Opening total per bank | Initially ready | Delay in 15-minute intervals | Queue integral | Terminal payment queue | Outstanding value |
|---:|---:|---:|---:|---:|---:|
| $17m | $12m | 0 | 48 | 0 | $0 |
| $17m | $12m | 1 | 49 | 0 | $0 |
| $17m | $2m | 8 | 284 | 1 | $1,163,309.08 |
| $8.5m | $6m | 0 | 222 | 4 | $9,743,510.70 |
| $8.5m | $1m | 8 | 432 | 4 | $9,809,569.43 |

At half total funding all eight runs ended with four queued payments. Lowering the initial ready share at full funding exposed an outstanding payment only at the longest delay. The native minimum-liquidity field takes the minimum across banks at the final tick. For the original immediate-release arm that value is $147,491.70. The minimum across 64 tick closes was $76,244.39. These figures describe simulated payment-ready balances. Pending transfers remain claims on existing treasury balances and contribute zero additional cash.

The [settlement capture](D30.json.gz) records 1,024 ticks with opening, pre-settlement and closing account totals, queue counts, values and oldest ages. The arithmetic checker reconciles cash in integer cents, treasury transfers, settled value and throughput. Operating fees, model fixed costs and estimated total costs appear separately. Final obligations are censored at the native horizon. Single-tape sensitivity does not establish population effects, real liquidity or sustained capacity.

## Verification

Run these commands from this directory. The public arithmetic check needs only the standard library and repository receipts. Six corruption controls exercise queue counts, funding, pending transfers, link utilization, stage flows and site credit.

```powershell
python -B check.py
```

For native replay, set `$bundle` to the authorized source ZIP. The source run used CPython 3.14.3 with the original native environment on the Python path.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
python -B capture.py $bundle D28
python -B capture.py $bundle D30
```
