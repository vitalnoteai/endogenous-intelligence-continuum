# D24 simulated electricity, service and hourly overhead bounds

A 20% reduction in modeled blower nameplate alone saved **zero electricity in all 27 nominal, storm and ramp comparisons**. In the nine equipment-loss comparisons it reduced total modeled energy by 9,655.8 kWh and caused **76 additional hours to miss the joint model goal**. The tests isolate two quantities the installed rating alone cannot determine, the actual transfer duty and electricity per unit of duty.

The separate reciprocal control held modeled transfer capacity constant by assuming **25% higher transfer efficiency**. All seven archived designs set that coefficient to 2.0 kg/kWh. The test deliberately uses 2.5 kg/kWh as an identification control. The original capital model assigns no extra cost for that increase. These results leave hardware feasibility, additional costs, field performance and competitive advantage unresolved.

## What the source computes

Let B be the installed power rating and η the transfer coefficient. The supply and load calculations depend on the product Bη. Holding this product fixed leaves their equipment-loss factors and additive terms intact. Each hour the gross electricity expression charges transfer duty O divided by η, base demand proportional to treated volume V, and the selected technology’s additional power. The base coefficient alone is 0.135 kWh/m³, which exceeds the declared 0.09 kWh/m³ minimum. Consequently that minimum contributes zero additional standby energy for nonnegative flow and component loads. The replay checks this dominance on every reported hour.

Under the transformation B′ = B/λ and η′ = λη, the expected conditional saving at unchanged duty is

```text
D(t) = O(t) / η × (1 − 1/λ)   kWh in hour t
```

The test sets λ = 1.25 from the reciprocal of the existing 0.8 nameplate probe. The largest discrepancy between predicted and simulated hourly savings was 4.84 × 10⁻¹³ kWh or less. Across all emitted protected numeric columns, including effluent, throughput, overflow, equipment state, reserves and recovered resources, the largest absolute difference was 4.55 × 10⁻¹³ in the corresponding native unit. Zero joint-goal flags changed. **The reference and reciprocal control both missed the joint goal in 4,333 of the 12,096 hours.** The identity preserves those failures.

| Matched intervention | Pooled simulated gross kWh reduction | Change from reference | New joint-goal misses |
|---|---:|---:|---:|
| Nameplate only, 0.8× | 9,655.8 | 0.0924% | 76 |
| Transfer coefficient only, 1.25× | 675,423.9 | 6.4621% | 0 |
| Reciprocal control | 675,737.5 | 6.4651% | 0 |

The percentage divides summed reductions by summed reference energy for these fixed fixtures. The reciprocal control alone also matches all protected scalar trajectories within tolerance. The native hourly purchase bill applies $0.13/kWh to positive net purchases after on-site generation. The conditional reciprocal operating-cost reduction totals $87,845.87 in model dollars across the pooled fixtures. Its maximum hourly bill-equation residual was below $2.07 × 10⁻¹³. The code prices nameplate separately at $1,750 per kW times the capital multiplier. The resulting reductions of $311,500 to $337,303 in the native capital surrogate receive zero credit in the overhead test. The 2022 field accounts report a different facility and cost basis. [Field records and unresolved energy-accounting difference](../README.md)

## Two hours determine the conditional overhead envelope

Suppose an unpriced implementation adds fixed electricity a per hour and an additional b kWh/m³ of throughput. Preserving the reference energy bound at every hour requires a + bV(t) ≤ D(t) simultaneously for all 12,096 paired observations. Sorting the lines by volume and removing dominated intersections gives the exact lower envelope on the nonnegative quadrant for this finite panel. The independent checker exhaustively tests every line at each segment endpoint and midpoint.

| Range of b in kWh/m³ | Largest allowed a in kWh per hour | Binding native observation |
|---|---|---|
| 0 through 0.00947403 | 31.95159 − 1,301.56372 b | Generated G2, load ramp, seed 2022, hour 21 |
| 0.00947403 through 0.01566843 | 49.62919 − 3,167.46387 b | Generated G2, storm, seed 42, hour 81 |

The first hour limits fixed overhead, while the storm hour limits throughput-dependent overhead. At their intersection, a is approximately 19.62054 kWh per hour. The standalone intercepts cannot be combined independently. Doing so raises energy use in 11,258 hours.

An average-only calculation would permit 55.86454 kWh per hour of constant overhead. The preregistered midpoint between that and the worst-hour allowance is 43.90807 kWh per hour. This retains 144,625.5 kWh of modeled total savings yet increases demand for **514 hours**, by up to 11.95647 kWh in one hour. A joint control using one quarter of each standalone intercept produces zero increases. The envelope quantifies the overhead a hypothetical device could absorb under the stated conservation and service conditions. No such performance has been measured on a device.

## Evidence and replay

The [fixed protocol](protocol.json) was committed in `46dcd50cc3b57aa17f52455e0c75538449974510` before these executions. Three historical plants, four predefined scenarios and three seeds provide 36 matched contexts with 336 hours each. Four arms per context produce 144 simulations. Each arm's complete native input stream is hashed during execution. Cases use the two author-supplied baseline plants and the existing generated probe plant. They are paired engineering diagnostics with common random inputs. Their sums describe this constructed panel, with no inference to independent years or a competing field operator.

The [original-model receipt](native.json.gz) stores run summaries, protected-field residuals and the paired hourly duty, volume, gross electricity, net electricity and cost differences. The [derived results](results.json) retain every case, binding-hour evidence, miss counts, monetary terms and the controls. The ordinary replay uses Python’s standard library. The by-path replay hashes all three source layers and uses the original historical simulator. The recorded environment was Python 3.14.3, NumPy 2.5.4, pandas 3.1.1 and SciPy 1.18.1. Byte-for-byte replay includes these version strings.

```powershell
python -B 06_Competitive_Validation/phase_i/field_costs/d24_mechanism/check.py
python -B 06_Competitive_Validation/phase_i/field_costs/d24_mechanism/run.py --archive <owner-zip-path>
```

The original simulator independently reproduced the uncompressed receipt SHA-256 `cd12251b79666247bace8d6ce4af9b28a13c839ee6f7cdbf1c4f0785f50aa630`. The offline derivation reproduced the LF-normalized result SHA-256 `e004fa8958fab07006b00fd787c9f0b58b247b2784b6deb2e831958ed4c291c5`.
