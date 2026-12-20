# Phase I matched causal controls

The original single-factor probes showed competing endpoint changes in ten domains. These experiments cover the seven beyond the D05, D06 and D17 diagnostics. The factorial grids, seeds, falsifiers and accounting tolerances were committed in [the protocol](protocol.json) at `deaf5fdb98f89c5b69c81679f524cf6ac6ee214f` before generating these outcomes. Seed 314159’s original two endpoint vectors were already public. All 14 anchor vectors reproduce exactly on every shared numeric field. A second fresh execution reproduced the complete summary bytes and decompressed trace bytes for every domain.

| Domain | Native runs | Trace rows | What the matched experiment found |
|---|---:|---:|---|
| D03 microgrid reserve | 18 | 648 intervals | With mobilization burden disabled, halving the delivery cap still added 7.63–12.15 missed critical service units per run. Each seed had 3–6 intervals of critical misses with the half-cap fully used and opening stock left over. With normal burden, the same cap change reduced accumulated burden and increased misses. |
| D04 water reserve | 18 | 648 intervals | With burden disabled, halving the cap added 23.99–40.96 missed critical service units per run. Two to five intervals per seed combined critical misses, saturated delivery and residual stock. The direct rate limit operated in both reserve profiles. The traces leave room for policy-mediated effects on other intervals. |
| D07 administrative claims | 18 | 540 shifts | Enabling the documentation module cost $19,200 over 30 shifts in every cell. Modeled irrecoverable denials fell $25,904–$26,427 at full prevention effectiveness. At zero effectiveness they rose $1,019–$1,035. Each matched pair had identical recorded arrivals, admissions, discharges, occupancy, waits and safety exposure. Claim composition can change while patient flow remains fixed. |
| D13 power dispatch | 18 | 2,988 nodes and links | Serving 638→669.9 GW at full renewable availability raised the AC loss component by 0.00534 GW and lowered converter loss by 0.11063 GW. At 90% availability the AC component fell 0.13747 GW and converter loss rose 0.10495 GW. Absolute AC flow fell on 48/109 and 61/109 corridors respectively. Final-flow recomputation preserved both aggregate declines. At 90% availability, the middle load first *increased* loss by 0.02134 GW. All three seed labels gave identical deterministic hour-zero dispatch. |
| D15 battery | 18 | 1,728 quarter-hours | Raising the protected floor from 0% to 10% under the 800 kWh schedule reduced delivery by 25.67–28.81 kWh and auxiliaries by 0.122–0.134 kWh. Auxiliary kWh per delivered kWh rose in each seed. Under the 600 kWh schedule, every floor delivered the full request and auxiliary use was identical within each seed. The schedule scales charging and discharging together. |
| D19 commercial fleet maintenance | 9 | 3,240 shifts | Extending overhaul from three to four shifts added 373, 806 and 386 missed flights on the same 17,280 scheduled flights. Non-delay costs fell $1.79m–$2.50m. Break-even delay prices were $4,796, $2,655 and $6,477 per marginal miss. At the native $6,800 tariff the total rose $747,449, $3,341,196 and $124,548 respectively. Terminal grounded aircraft changed by +2, −3 and +4. Clearance costs after the 360-shift window are unknown. |
| D25 crop water allocation | 18 | 2,700 days | At fixed seasonal stock, reducing daily pump capacity by 25% raised simulated yield by 0.011–0.281 t/ha across nine seed–stock pairs. It delayed well exhaustion by 9–15 days and reduced unfilled water requests during days 55–117 in all nine pairs, despite more days of unfilled requests with stock in hand. At each pump setting, cutting starting stock by 25% reduced yield and total energy. Energy per delivered volume stayed between 0.1676923067 and 0.1676923095 kWh/m³ across all cells. Weather, soils and policy constrain these simulated outcomes. Allocation, demand feedback and timing change together, so this panel cannot isolate the share mediated by crop timing. |

[Findings](findings.json) contains each seed’s within-factor contrasts, magnitudes and endpoint residuals. [Results](results/) contains the 117 case records and 12,492 trace rows. Each compressed JSON contains observed rows with numeric deltas against the same seed’s original reference. Cross-factor comparisons in the table use matched secondary-factor levels. D19’s four delay prices are arithmetic evaluations of the same outcomes. Its native shift traces expose fleet counts and terminal queue summaries. The random-input tape was held identical within seed, and the resource hash covers the native layout. Full initial per-aircraft records and a post-window drain are outside the recorded evidence.

The D07 shift field named `revenue` represents recognized collections. The runner reads gross supported contract value from the unaltered shift return before aggregation. This distinction reconciles both totals independently. The D13 operating-condition fingerprint records the declared exogenous fixture and the topology hash covers the native nodes and links. D15 fingerprints seeded opening temperatures and charge. D25 fingerprints weather separately from the prescribed opening stock and initial soil. These controls describe mechanisms in the supplied simulators. The evidence covers selected scenarios and does not estimate real-world effects, peak sustainable capacity or competitive performance.

## Reproduction

Run from this directory. The public arithmetic check needs only Python's standard library and the repository’s historical source and anchor records.

```powershell
python -B check.py
python -B test_check.py
```

For an authorized copy of the original source bundle, set `$bundle` to its path. The tested runtime used CPython 3.14.3 with NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and NetworkX 3.7 available. The runner authenticates each nested archive and kernel against the registered SHA-256 before temporary extraction. The original outer bundle digest is `74b1c9c19e1a2265e4ca54453982bb721131d1413297cdd6d581332a8c2890f3`. The following commands verify without replacing any receipt.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
foreach ($domain in 'D03','D04','D07','D13','D15','D19','D25') {
    python -B run.py $bundle $domain results --verify
    if ($LASTEXITCODE -ne 0) { throw "Replay failed for $domain" }
}
```
