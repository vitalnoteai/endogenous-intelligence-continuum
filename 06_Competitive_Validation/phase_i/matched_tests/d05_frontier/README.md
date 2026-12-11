# D05 water and capital feasibility

**The installed design cannot meet all annual obligations without added water under its modeled capital ceiling.** An exact bound on the last three years shows how far the available upgrades can go. The strongest permitted combination for that constraint reduces the nominal make-up requirement from 195 to 98 annual blocks. With zero added water it reduces years with human or ecological shortfall from 67 to 17. The source model still fails full service and closes with 23.902 units of fresh stock against a floor of 375. [Numerical results](summary.json) · [Unmodified model runs](runs.json.gz)

One block is 100 million m³ per year. These are simulations of the 1871–1970 Aswan inflow sequence with synthetic quality. The probe holds all three annual service targets, initial stock, quality rule, repair, recovery, cover and gravity settings fixed. It changes the model’s raw water per unit of flexible service from 1 to 0.5 and per unit of human service from 1 to 0.98. These process parameters describe required efficiencies. Demonstrating them on equipment remains an open engineering task.

| Reuse condition | Human or ecological shortfall years, original → probe at zero addition | Exact minimum annual addition with upgrades | Minimum integer blocks, original → probe | Closing stock one block below the probe minimum |
|---|---:|---:|---:|---:|
| Nominal | 67 → 17 | 97.9963 | 195 → 98 | 372.042 |
| Unavailable throughout | 69 → 28 | 125.1702 | 222 → 126 | 374.495 |
| Unavailable in 1921–1940 | 67 → 19 | 97.9963 | 195 → 98 | 372.042 |

All three predecessor runs served the annual demands but failed the terminal inventory rule. The physical gap at the continuous optimum is about **9.80 billion m³ of additional water per year** nominally and 12.52 billion m³ under permanent reuse outage. The investment cost rises from 6.4 to 8 normalized model units. Each scenario retains separate energy, losses, evaporation, spills, recovery, ending inventory and service deficits. [Initial comparison](../d05_nile/README.md)

## Proof of the incremental limit

Consider upgrades that preserve installed capabilities under the source’s cost formula. The original nominal 1968–1970 constraint already credits a full 500-unit reservoir at the start, with at least 375 required at the end. Write retention as `r = 1979/2000` and the three-year factor as `W = 1 + r + r²`. An annual unit of lower fresh withdrawal improves that cut by `W`. The proof divides every other upgrade’s maximum impact by the same factor to express each benefit in annual units.

| Upgrade | Maximum annual units saved per additional capital unit | Basis of the bound |
|---|---:|---|
| Flexible-service intensity | 61.1413 | (150 / 0.92) × (0.15 / 0.4) |
| Human-service intensity | 54.6875 | (700 / 0.96) × (0.06 / 0.8) |
| Human distribution repair | 25.3183 | 700 / (30 × 0.96²) |
| Larger storage | 21.7572 | r³ / (0.015 × W), even allowing the original absolute terminal floor |
| Recovery and capture | 18.1159 | 1 / (0.06 × 0.92), allowing free extra capture up to the treatment limit |
| Flexible distribution repair | 17.7221 | 150 / (10 × 0.92²) |
| Evaporation cover | 5.7500 | 0.015 × (500 + 4 / 0.015) / 2 |

The repair bounds use initial efficiencies and maximum gross service. Increasing efficiency lowers subsequent repair gains. Each extra treated unit can displace at most 1/0.92 units of fresh draw. The original design already saturates the 25-unit recovery limit in qualifying full-service years. Gravity changes energy, and enhanced treatment is already installed. For cover, the proof allows the entire enlarged four-unit analytical budget to expand storage while also bounding the best evaporation saving at that larger stock. This deliberately overestimates joint savings. [Exact bounds and witness construction](frontier.py)

The available 1.6 units therefore buy at most 4/3 units of flexible-intensity improvement up to its physical model limit, with the other 4/15 units applied to human-service intensity. Together these can save **96.10507246 annual units**. The proposed settings attain that amount in every year at full service, saturate qualified recovery and satisfy the exact 100-year storage equations at the resulting minimum supplement. This matches the lower bound. The result covers incremental installations that retain the original capabilities. Retirement, resale, alternative service definitions and unmodeled technologies require their own evidence.

## How much earlier storage and reuse can help

With the original process, ideal unlimited storage and zero evaporation still leave a century-wide nominal deficit of 3,704.493 volume units. Even moving all possible water earlier requires 37.045 extra units per year. Separately, keeping capacity at 500 and providing **all** flexible service for free and instantly, even with zero evaporation, leaves a minimum 53.5-unit annual addition. This optimistic relaxation exceeds the installed recovery technology.

After the intensity changes, lossless timing alone could close the gap **if** capacity rose from 500 to 1,334.736 nominally, 2,976.565 under permanent outage or 1,851.040 under temporary outage. These are exact lower bounds for the idealized zero-evaporation facility with absolute opening and closing stocks fixed at 375. The calculation checks every prefix for water availability and every interior interval for required carryover. It then reconstructs the entire feasible path at the smallest capacity. The actual installation has evaporation, the native 75% fill convention and a capital constraint.

## Process cost required to avoid new supply

At the original storage capacity, a theoretical zero-supplement solution requires flexible intensity 0.5 and human intensity at most 0.845605 nominally, or 0.808338 with permanent outage. The source prices would put total capital at 9.792 or 10.289 respectively. Fitting these process changes into the available 1.6 incremental units requires a common incremental process-cost reduction of **52.83% nominally or 58.86% with permanent outage**. The rational calculation validates service, return-water saturation and final stock across all years. These figures are model-based engineering targets. Price changes and ideal capacity extensions were only tested analytically.

## Reproduction

This follow-up used the prior known limiting interval. The protocol was frozen at `c9b30d7d888cdd8b021db97313c6f92a24958ef0` before new native or feasibility outcomes. [Preregistration](protocol.json)

Run `python -B check.py` here to verify the upper bounds, the attaining witnesses and all 3,900 annual observations using the standard library. The three native probes used separate one-CPU, 2 GiB Windows workers with a 60-second limit each. Reproduction requires the original source bundle and the build specified in the sibling study.

```powershell
python -B probe.py 'C:\path\Thirty_System_Source_Archives(2).zip' --output "$env:TEMP\frontier-runs.json.gz"
python -B check.py --runs "$env:TEMP\frontier-runs.json.gz"
```
