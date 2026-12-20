# Costs through order clearance

The [protocol](protocol.json) was committed alone at `f474435abbee78112335aed01f95d7a92155a64d` before the extension. It fixes the D23 admission cutoff, D17 finite order cohorts, restoration tests, price grids and time windows. The comparisons below use supplied simulators. The public [findings](findings.json) retain reference, probe and signed differences. The [compressed ledger](ledger.json.gz) includes all daily balances and 544 paired price settings.

## D23 supply chain

Both runs cleared the backlog **58 days after admissions stopped**. The higher-load run’s apparent saving of 625,382.69 native currency units at the cutoff reversed to **3,191,668.80 higher generalized cost** through the common clearance date. The probe served 2,656.07 additional units. Its cost per delivered unit fell from 5,476.57 to 5,101.68. Deliveries include the common opening backlog.

| Probe minus reference | Final ten admission days | Next 58 days | Combined through clearance |
|---|---:|---:|---:|
| Delivered work | +1,190.73 | +1,465.34 | +2,656.07 |
| Direct cash | −1,053,853.54 | +1,760,606.30 | +706,752.76 |
| Shortage valuation | +428,429.35 | +3,678,750.46 | +4,107,179.81 |
| Waste valuation | +41.50 | −1,622,305.27 | −1,622,263.77 |
| Generalized cost | −625,382.69 | +3,817,051.49 | +3,191,668.80 |
| Energy, kWh | −1,336,817.48 | +2,196,187.32 | +859,369.84 |

The two runs reproduced the [previous 60-day panel](../input_matches/remaining/d23/README.md) through its cutoff. The observer then zeroed each new daily order matrix immediately after the native random draw and before admission. Existing backlog, extraction, production, transport and repair continued under the original policy. At 520 per recorded waste unit and zero extra charge for omitted cargo, the cumulative total changes rank at a shortage charge of 12.93 per unit-day. The native rate is 58. The reference cost less through clearance in 24 of 32 price settings. The other eight had lower probe totals.

At clearance both systems still had an unfinished repair. The reference and probe respectively had 8,715.83 and 9,821.09 units waiting or moving. Neither restored all opening inventories in 120 follow-up days. Raw inventory shortfalls at the final close were 3,718.33 and 3,738.96 units across the individual site and item balances. Continued operations after clearance include restocking and production. The full fixed-horizon total therefore contains costs beyond the cleared cohort.

**The preregistered cargo balance failed.** Accounting for small packet remainders still left daily physical residuals above tolerance on nine reference days and five probe days. At the final close the inbound ledger exceeded physical cargo by 28.751 and 9.821 units. A follow-up replay counted a second source of loss. The kernel deducts some attempted transfers below its forwarding minimum without placing them in transit. Those deductions accounted for an additional 27.875 and 8.120 units. The supplemental balance closed within 8 × 10⁻¹² units throughout. Both the failed check and follow-up are retained. The price grid values the combined omitted cargo at zero or 520 per unit. [Original drain measurements](D23.json.gz) · [Follow-up transfer measurements](D23_fractional.json.gz)

## D17 manufacturing

All 16 source replays reproduced the original eight matched [order histories](../diagnostics/manufacturing/README.md) through event exhaustion. Each fleet shipped 815 good units and scrapped 17 across the eight seeds. Equipment was free at clearance, with zero carriers at their starting ingress location. Pricing a parallel, empty return along native shortest paths is a conditional reset scenario. The simulator did not execute return moves. The calculation excludes charging, congestion and handling.

The original model ends labor and station idle charges at minute 480. The follow-up extends its 16% idle-power rule using each stage’s remaining station minutes and adds active process, robot and carrier energy at the native electricity rate. The protocol varies overtime, prorated capital and the price of post-close work in process. These are modeled valuations. For seed 314159, at 1.5× labor, prorated capital and zero additional WIP price, cost through natural clearance was $6,274.46 with three carriers and $6,216.63 with two. Cost per terminal good shipment was $61.51 and $60.95 respectively.

The two-carrier total was lower in all 384 paired valuations. At 1.5× labor with prorated capital, the additional WIP price needed to offset that saving ranged from $4.36 to $6.40 per order-minute across natural-clearance cases. The smaller fleet still increased accumulated waiting. A finite cohort does not establish repeated-shift throughput. [Post-shift equipment observations](D17.json.gz)

## Reproduction

Run from this directory. The first two commands use only Python’s standard library and public receipts. Tests include nine injected accounting or identity faults and two price checks.

```powershell
python -B account.py
python -B test_account.py
```

For the source check, set `$bundle` to the authorized owner ZIP and make the original native packages available to CPython 3.14.3. A fresh replay reproduced both native receipts and the supplemental observations byte for byte after decompression.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
python -B capture.py $bundle D23
python -B capture.py $bundle D17
```
