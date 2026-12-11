# Six bounded native operating-point comparisons

All twelve original-kernel executions used seed 314159 and the [fixed normal-case protocol](protocol.json). A second process for each domain repeated its reference and contrast, reproducing all 162 numeric fields per arm across the six systems. This count includes numeric identifiers and configuration fields. The [replay receipts](replay) also preserve null scalar summaries and hashes for the traces returned by the original source.

| Domain | Matched input change | Observed response |
| --- | --- | --- |
| [D13 grid](records/D13.json) | Increase requested load 5% on the same network and routine dispatch | Demand and served load rose from 638.0 to 669.9 GW. Both runs were feasible with zero reported shedding. Native balance residuals were 0.000042 and 0.000066 GW. |
| [D14 data center](records/D14.json) | Raise dry bulb by 2 °C at fixed demand, wet bulb and fault-free conditions | All 19 numeric fields and all 24 trace samples were identical. The historical operating kernel receives wet bulb, demand and events. Dry bulb is absent from that calculation once wet bulb is fixed. |
| [D15 battery](records/D15.json) | Protect 10% of state of charge instead of 0% over a normal 24-hour cycle | At 800 kWh demand, unmet energy rose from 0 to 28.809610 kWh. Peak temperature fell from 32.97925 to 32.80340 °C. |
| [D16 semiconductor fab](records/D16.json) | Reduce the EUV tool count from 6 to 5, preserving per-tool characteristics, other tools and recipe | Output remained 781.411203 good wafers per scored day. Energy fell from 2,184.184481 to 2,167.979541 MWh/day. This is a 75-day scoring window following 45 days of warm-up. |
| [D17 manufacturing](records/D17.json) | Reduce mobile carriers from 3 to 2 on the reference layout | Both shifts received 104 jobs. Good shipments fell from 73 to 72 and unshipped work rose from 30 to 31. |
| [D18 life support](records/D18.json) | Reduce initial water inventory from 350 to 315 kg | Final water fell from 349.402 to 314.402 kg after two days. Neither case logged unmet water demand. |

These are within-simulator responses from one seed and one finite operating condition per domain. The D15 reserve control affects both usable energy and temperatures. The D16 tool control changes installed capacity, energy and associated modeled capital together. Each value retains the native model units and rounding. No external comparison or sustainable operating boundary was evaluated here.

The source bundle used for these runs has SHA-256 `74b1c9c19e1a2265e4ca54453982bb721131d1413297cdd6d581332a8c2890f3`. The runner checks each embedded archive and kernel against the historical registry before executing it in temporary storage. The archived products were all run in Windows Python 3.14.3 with NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, NetworkX 3.7 and Numba 0.68.1. Use one process per domain. The example replays D15. The five other accepted identifiers are D13, D14, D16, D17 and D18.

```text
python -B sample.py PATH_TO_BUNDLE D15 records/D15.json --verify
python -B test_contrasts.py
```
