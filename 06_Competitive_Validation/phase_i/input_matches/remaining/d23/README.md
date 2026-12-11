# When the D23 overload changes demand

The [original 18-day fixture](../records/D23.json) changed the requested multiplier from 1.0 to 1.2. Every daily offered-work matrix matched. The [60-day diagnostic](protocol.json) retained the same seed, routine design, policy and five-day reporting warmup. Its protocol was committed at `e76a7a06cdafef56ff0186c3ade6e90b72bf2d26` before either 60-day arm ran.

**The first demand difference occurred on day 51**, zero-based index 50. Both arms reproduced all 18 archived input commitments. Their daily matrices matched throughout the first 50 days because the native model fixes the effective demand multiplier at 1.0 during that period. Afterward the probe used 1.2 and the reference used 1.0. All 240 matrix elements over the final ten days matched the predicted 1.2 ratio within an absolute error of 2.85 × 10⁻¹⁴.

## Results over the ten exposed days

| Measure | Reference | Probe | Probe minus reference |
|---|---:|---:|---:|
| Offered work | 13,280.37 | 15,936.44 | +2,656.07 |
| Work served | 10,098.92 | 11,289.65 | +1,190.73 |
| Closing backlog | 17,532.50 | 18,997.84 | +1,465.34 |
| Fill fraction | 76.04% | 70.84% | −5.20 percentage points |
| On-time fraction | 50.25% | 47.77% | −2.48 percentage points |
| Direct cash cost | 11,498,206.14 | 10,444,352.60 | −1,053,853.54 |
| Shortage cost | 9,265,669.42 | 9,694,098.77 | +428,429.35 |
| Generalized cost | 23,152,937.64 | 22,527,554.95 | −625,382.69 |
| Cash per served unit | 1,138.56 | 925.13 | −213.43 |
| Generalized cost per served unit | 2,292.61 | 1,995.42 | −297.20 |
| Energy, kWh | 7,664,655.89 | 6,327,838.40 | −1,336,817.48 |

Both arms entered the exposure window with 14,351.06 units waiting. The additional offered work reconciles to additional service plus additional closing backlog. The largest daily backlog accounting residual was 3.64 × 10⁻¹² units. The model records divisible work and native currency. Generalized cost includes cash, a valuation of waste and a daily charge on backlog. Future clearance costs are unknown. Service and costs reflect one seed and ten days of increased demand. This run cannot establish sustained capacity or comparative advantage.

[The compressed native record](native.json.gz) retains 120 daily matrices, the corresponding daily service and backlog observations, 110 native post-warmup accounting rows and both native numeric summaries. [The checked contrasts](findings.json) include daily differences, maximum elementwise error, source digests and four reporting windows. Accounting starts on zero-based day 5. The full 60-day window therefore covers offers, service and backlog only.

## Verification

The offline checker reconstructs the short-run commitments, reconciles daily balances and cost components, verifies native reported means and denominators, and tests altered backlog, cash, total demand and a sum-preserving cell permutation. Run from the repository root.

```powershell
python -B 06_Competitive_Validation/phase_i/input_matches/remaining/d23/check.py
```

For native replay, set `$bundle` to the owner ZIP and make the original native panel dependencies available to Python. The tested runtime used CPython 3.14.3, with each arm in its own process. The runner authenticates the nested archive and kernel, then checks the full decompressed receipt against a fresh execution. The source replay reproduced the original payload byte for byte.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
python -B 06_Competitive_Validation/phase_i/input_matches/remaining/d23/run.py $bundle
```
