# D25 irrigation timing, growth and resource accounting

## Same well, different timing

All five arms share the 175,000 m³ well, 3,600 m³/day pump, weather and installed plant in each of 20 native synthetic seasons. The paced rule limits day t to the remaining stock times today's weight divided by the sum of remaining weights, subject to physical capacity. Uniform, forward and reversed calendars distinguish stock preservation from the proposed stage preference. [First protocol](protocol.json) · [Daily account](results.json)

Forward pacing raised modeled yield by 0.420 t/ha over the native rule (paired 95% interval 0.302 to 0.538). Mean nitrogen leaching fell from 437.45 to 42.51 kg and electricity from 40,151 to 39,288 kWh. Mean seasonal margin remained negative. Forward minus reverse was −0.019 t/ha (−0.065 to 0.028). No seed protected every endpoint. The original inaccessible-day field counts a shortfall exceeding 1 m³ only when closing well stock exceeds 1 m³. Its mean rose from 53.95 to 149. Counting all such shortfalls, including after depletion, gave 148.25 versus 150 days.

A day-specific lower bound on the simulator's requests in m³ is 1,000 min(17, max(0, 2 ET₀ Kc / 0.94)). One seasonal shortfall bound sums positive daily excess above the four feeders’ combined 4,080 m³/day. Another subtracts opening well stock and even the full eligible rainfall share from the cumulative request floor. Taking their maximum avoids double counting. The resulting floors range from 949,261 to 1,146,271 m³. These are consequences of the source request equation. Interpreting the requests as actual crop needs would require agronomic evidence.

## Which part depends on the assumed grain conversion?

The [stage intervention](stage/protocol.json) crosses five delivery rules with four valuations on 20 previous and 20 fresh seasons. Each of the 200 physical trajectories was repeated with uniform grain weights. All daily physical trajectories and growth matched after that removal. The checker recomputes 800 yields as 10.9 times crop-area fraction times the normalized weighted sum of daily mean growth.

In the fresh panel, calendar minus reverse was −0.013 t/ha with the native grain valuation, +0.014 with equal weights and −0.064 with reversed valuation. The prespecified difference of differences was +0.050 (95% interval 0.027 to 0.073), below the 0.10 t/ha margin. The calendar beat a permutation by 0.154 t/ha on average. It preserved all tested resource endpoints against the original rule in 0/20 fresh cases. The reduction in modeled exposure to stress cannot establish the proposed physiological mechanism. [Paired effects](stage/results.json)

## Transfer to a second simulator

We ran [AquaCrop-OSPy 3.1.2](https://pypi.org/project/aquacrop/3.1.2/) with its Champion weather file for 2003–2018. This is a separate open implementation of AquaCrop-OS. Its two maize parameter sets are model profiles, with no evidence here that they represent two independently validated commercial cultivars. The common 110-day application window limits each 100 ha season to 175 mm and 3.6 mm/day. It changes the native calendar's support. The daily ledger continues through each simulated harvest.

| Paired dry yield difference in t/ha | MaizeGDD | MaizeChampionGDD |
|---|---:|---:|
| Calendar minus uniform | +0.942 | +1.288 |
| Calendar minus reverse | +2.125 | +2.744 |
| Calendar minus shuffled depths | +0.926 | +1.391 |
| Weather feedback minus calendar | −1.022 | −0.848 |

The [registered analysis](transfer/protocol.json) retains all 192 assigned runs. Twelve MaizeGDD starts in 2008 and 2009 failed the simulator's thermal-time requirement. Conditional means use 14 and 16 available weather years respectively. The first run stopped at that assertion. We repeated the full panel, capturing each failed start. Some simulated crops ended before the last application, changing realized water and exposure duration. Across the 180 completed simulations, 25,662 daily balances reconciled within 10⁻⁷ mm. The package emitted invalid or infinite **fresh** weight warnings for the Champion profile. Only dry yield was specified and used. Warnings and daily dry yields remain in the [raw receipt](transfer/seasons.json.gz).

All 12 contrasts failed at least one requirement. Even with the calendar's favorable dry yield, there were losses in terminal water, greater runoff or drainage in some paired seasons. Weather-year bootstrap intervals use 50,000 shared draws and a Bonferroni correction over 12 contrasts. They are conditional on available results and exchangeable years. They do not resolve missing seasons, serial dependence, field water productivity, cultivar performance or soil viability. [Year-level effects and failures](transfer/results.json)

## Reproduction

Run `python -B check.py`, `python -B stage/check.py` and `python -B transfer/check.py` from this directory. Original-source replays use `python -B measure.py $bundle`, `python -B weather.py $bundle` and `python -B stage/run_stage.py $bundle`. Run `python -B transfer/run.py` in an isolated environment with Python 3.14.3, aquacrop 3.1.2, numpy 2.5.5 and pandas 3.1.2. Both stage and second-simulator runs reproduced the same uncompressed payloads on repetition.
