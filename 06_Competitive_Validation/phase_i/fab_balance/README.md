# D16 equipment sizing and unfinished flow

The 72-stage sequence requires 210 visits. For target nominal rate q, each class i must have at least ceil(q / rᵢ) tools, where rᵢ includes visit multiplicity, scheduled availability, repair and the separate metrology derate. All three budgets increase with each count. At every rational breakpoint the minimum vector therefore certifies feasibility or rules out every allocation reaching that rate. [Sizing operator](sizing.py) · [Protocol](protocol.json)

The nominal equipment ceiling rises from 1,460.302 to 1,541.43 wafers/day. The latter requires 113 tools, $4.3635 billion purchase cost and 19,365 kW versus ceilings of 114, $4.48 billion and 19,680 kW. The next breakpoint requires 115 tools and 19,705 kW. This is a pre-installation scenario with a perfect transport factor in the bound. A working fab would incur other costs.

The historical 120-day close contains 91,446.305 unfinished wafers in both arms. All fit the mandatory 71-day pipeline. The native backlog measure alone cannot establish lateness. The follow-up scored days 175–399 in a 400-day run, using twelve paired seeds per condition. The control omits the metrology penalty during sizing and restores it during simulation.

| Balanced mix minus original | Normal operation | Native disturbances |
|---|---:|---:|
| Good wafers/day | 0 | +4.54 |
| Energy, MWh/day | −4.007 | −3.542 |
| Modeled cost per good wafer, USD | −27.23 | −54.01 |

In normal operation all protected endpoints held, with no productivity gain. Under disruption the paired 95% interval for good wafers per day was −6.55 to +15.63. The lower endpoint missed the 13-wafer margin. Yield fell in seven seeds and the simpler sizing control saved more per good wafer. [Per-seed results](results.json)

Run `python -B check.py` here. With the source archive, `python -B measure.py $bundle` compares fresh observations to the stored payload.
