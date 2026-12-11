# D05 annual Nile firm-service test

The native model **tied the certified minimum supplemental supply in all three conditions**. Without supplemental water, the native design missed at least one human or ecological obligation in 67 to 69 of 100 years. The independent LP also found the original supply infeasible in each condition. The experiment fixes the original selected installation, uses historical inflows and simulates quality and operating conditions. [Preregistration](protocol.json) · [Results](summary.json)

| Quality condition | Years with a human or ecological shortfall at zero addition | Minimum continuous addition | Minimum annual blocks, native / certified | Closing volume at the integer minimum | Total pumping and treatment, GWh |
|---|---:|---:|---:|---:|---:|
| Native quality stream | 67 | 194.101395 | 195 / 195 | 377.668 | 584,178.66 |
| Reuse unavailable throughout | 69 | 221.275308 | 222 / 222 | 377.151 | 585,404.12 |
| Reuse unavailable in 1921–1940 | 67 | 194.101395 | 195 / 195 | 377.668 | 584,432.75 |

Volumes are in units of 100 million m³. The integer grid is the chosen resolution of the bounded supply problem. A nominal 195 blocks adds **19.5 billion m³ every year**. All qualifying runs must meet annual obligations in each service class, satisfy the quality gate, end with zero deferred service, and restore at least 375 units of initial fresh inventory. Both arms use 6.4 normalized capital units, equal annual inputs and the same endpoint rule. Energy covers the simulated installation. Pricing a new source requires acquisition and delivery costs outside the model. [Frozen input panel](inputs.json) · [R documentation of Aswan observations](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/Nile.html)

## Why the bound is exact

At full service, annual withdrawals and the following year's qualified reuse are determined by the fixed installation. For each of 5,050 contiguous intervals, start with the most water physically possible, discount inflows and withdrawals at annual retention 1979/2000, and require the ending floor. Any unavoidable spill further reduces that upper bound on available stock. The largest resulting lower bound on annual supplemental water applies to every feasible policy. The exact rational reconstruction then carries as much water as possible, spilling only above capacity, and attains the bound. An independent HiGHS dual-simplex solve agreed within the frozen numerical tolerance. [Certificate computation](hydrology.py) · [SciPy HiGHS interface](https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs-ds.html)

The binding interval is **1968–1970**. Even starting that interval full, 194 nominal blocks per year leave the terminal reservoir 0.301003 units short. With permanent loss of reuse, 221 blocks leave a 0.817283-unit shortfall. The first full-service failure with zero added water occurs in 1902. The temporary outage raises cumulative modeled energy at the qualifying boundary by about 254 GWh despite an identical minimum supply. The known 1941–1970 panel previously informed design selection. These findings apply to the fixed annual series and simulated design. The HEC-ResSim Pennsylvania event does not share these annual service constraints. [Separate HEC execution](../d05_ressim/README.md)

## Audit and reproduction

The procedure and input series were committed before the first runs in `46b4585b316abbd6e1407e12896abc51a836e4ef`. The first accounting check found a 45 GWh discrepancy in a year with 25 recovered units. Our reference accounting omitted the native 1.8 GWh treatment term per unit generated. After correcting the term we ran all six workers again. The checker compares both passes and confirms identical native trials, solver decisions and supply certificates. The nominal reference energy total increased by 4,320 GWh, the temporary-outage total by 3,465 GWh and the permanent-outage total by zero. [First pass](first_accounting_pass.json.gz) · [Corrected raw runs](runs.json.gz)

From this directory, `python -B check.py` needs only the standard library. It verifies 39 native trials with 3,900 annual records, full LP decision vectors, the binding cuts and both calculation passes. The model and optimizer ran in separate one-CPU Windows jobs, each capped at 2 GiB and 60 seconds. To regenerate the panel and rerun with the authenticated source bundle and frozen software builds, use the following commands. The executable driver requires the owner archive, while the offline checker works from the published receipts.

```powershell
python -B prepare.py 'C:\path\Thirty_System_Source_Archives(2).zip' "$env:TEMP\nile-inputs.json"
python -B study.py 'C:\path\Thirty_System_Source_Archives(2).zip' --output "$env:TEMP\nile-replay.json.gz"
python -B check.py --runs "$env:TEMP\nile-replay.json.gz"
```
