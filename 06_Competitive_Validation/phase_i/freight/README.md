# D21 freight completion and dispatch order

**Zero end backlog counts trains in yards only.** The original reference had 66 trains still traveling after day 12, including 38 on their final leg and 28 needing a transfer. The higher-demand manifest had 89 in transit, 38 on the final leg and 51 needing a transfer. Both had empty yards. All outstanding trains reached their destinations during the longer flush.

| Original seed 314159 | Reference | Higher demand |
|---|---:|---:|
| Manifest size | 503 | 550 |
| Delivered through day 12 | 437 | 461 |
| Delivered at clearance | 503 | 550 |
| Elapsed day of clearance | 18 | 19 |
| Delivered within six days of creation | 420 | 435 |
| Yard train-days through clearance | 102 | 216 |
| Transit train-days through clearance | 2,060 | 2,293 |
| Native cost through day 12 | $87,312,855 | $91,933,285 |
| Native cost through clearance | $88,939,670 | $95,357,189 |

The source replay reproduced both 12-day historical numerical records, both input commitments and their full daily prefixes in the 38-day runs. The [protocol](protocol.json) was committed at `f9e278e158d1bfc1372a0aaedc66fee4064372c1` before the extended tests. It paired three queue orders on each of ten manifest and seed combinations. All 4,909 train orders reached their destinations under each policy. The checker reconciles every daily identity against its promised arrival, yard or moving state. Receipt days use zero-based indexing.

## Allocation results

Serving older work first met every protected service and resource requirement on three of ten manifests. On the original higher-demand case this increased day-12 deliveries from 461 to 465 and six-day deliveries from 435 to 437. P90 delay fell from eight to seven days. Combined outstanding work fell by nine train-days, including 11 fewer in yards and two more in transit. Modeled fuel fell 51,533.85 gallons and common-horizon cost fell $196,454.04. At the original reference demand, older-first handling reduced day-12 deliveries by two and increased cost.

Prioritizing trains by remaining deadline slack, including an estimate of travel to the destination, brought the final deliveries forward by two days and one day in the respective historical cohorts. It also reduced day-12 deliveries to 434 and 456. The selector met every gate once against native ordering and never against older-first handling. [All conditional outcomes and failure reasons](findings.json)

The native cost model charges capital for the eight admission days. The report also gives a conditional allocation prorated across elapsed days. Maintenance continues after the final delivery under the fixed 38-day clock. These simulations cover finite manifests and do not establish recurring network capacity. [Daily states and measurements](native.json.gz)

## Verification

Run from this directory. The standard-library checker covers both anchors, the 30 longer runs and six injected failures. For native reproduction, set `$bundle` to the authorized owner archive and make the original runtime packages available to CPython 3.14.3. A second execution matched the full decompressed payload.

```powershell
python -B check.py
python -B run.py $bundle
```
