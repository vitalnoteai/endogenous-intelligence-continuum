# Fixed-funding settlement timing

**The primary hypothesis failed.** At $17 million per bank, $12 million ready and a one-interval reserve delay, both alternative scheduling rules increased queue exposure from 49 to 55 instruction-intervals. Peak queue size stayed at seven. All three runs settled the same 8,655 instructions with the same terminal treasury balance and native operating fees. The lowest tick-close ready balance fell from $76,244.39 to $9,790.42 under both alternatives.

The [protocol](protocol.json) was committed alone at `9ba9991bf705b6d3cd8f8281b2dc3a4f03c25b49` before the first timing comparison. All three arms use the same original tape, 16 matched resource settings and unchanged settlement feasibility checks. Only the choice among eligible payments to defer changes. The incumbent defers the largest amount. The amount-only ablation defers the smallest sufficient amount when possible. The receiver-aware rule evaluates the downstream shortfalls caused by removing payments from a current settlement batch. It explores up to 128 additional states per batch and keeps the original choice on equal scores.

## Conditions where the result changed

Both alternatives met every registered queue and secondary gate in **one of 16** paired settings. The qualifying case had $17 million per bank, $2 million ready and four intervals of transfer delay. The gates covered terminal reserves, pending transfers, settlement identity, money, critical timeliness, p95 latency and costs. Intraday payment-ready headroom was a separately recorded exposure.

| Measure in that case | Native | Amount only | Receiver aware |
|---|---:|---:|---:|
| Queue integral, instruction-intervals | 104 | 100 | 100 |
| Peak queue, instructions | 8 | 7 | 7 |
| Terminal outstanding instructions | 0 | 0 | 0 |
| Terminal treasury, USD | 139,830,940.30 | 140,177,632.81 | 140,177,632.81 |
| Minimum tick-close ready balance, USD | 37,266.97 | 326.33 | 326.33 |
| Queued principal, USD-intervals | 196,450,077.74 | 167,542,840.20 | 172,991,252.41 |

The ablation matched the queue improvement. The receiver-aware rule beat the amount-only rule on the registered gates only in the eight-interval version of this resource mix. There the original scheduler performed better than both alternatives, with a queue integral of 284 versus 320 and 319 respectively. No setting demonstrates a qualifying receiver-aware gain over both comparators.

Across 16 cases the receiver-aware selector examined 66,418 states and reached the search limit 439 times. Time sampled within the selection callbacks totaled 0.625 process CPU seconds for receiver-aware and 0.03125 seconds each for the native observer and amount-only selector. These short measurements are coarse. They exclude most simulation and observation work. Native service charges omit the added scheduling computation. The first-run CPU receipts are separate from deterministic results.

## Evidence and verification

[Findings](findings.json) retains all 48 cases, paired differences and failed gates. The [native](native.json.gz), [amount-only](amount_only.json.gz) and [receiver-aware](receiver_aware.json.gz) receipts include the 3,072 tick ledgers and committed settlement sets. A second run reproduced all three decompressed receipt payloads exactly. All 16 native arms also matched the [original liquidity panel](../README.md). One tape does not establish out-of-sample performance.

Run the offline checker from this directory. The controls include an invented four-bank example, an already solvent batch, a protected-payment case, a valid synthetic gain and corrupted funding, settlement, cost and queue values.

```powershell
python -B check.py
```

For source replay, set `$bundle` to the authorized owner ZIP and make the original native packages available to CPython 3.14.3.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
foreach ($policy in 'native','amount_only','receiver_aware') {
    python -B run.py $bundle $policy
    if ($LASTEXITCODE -ne 0) { throw "Replay failed for $policy" }
}
```
