# D05 reservoir headroom diagnostic

Increasing capacity from 500 to 600 native volume units reduced total spill over the 100-year inflow record at both evaporation settings. Lowering the evaporation factor also increased modeled human and ecological service at both capacities. The marginal response to lower evaporation depended on headroom and when water arrived. Of the additional 6.103435 units of evaporation avoided at expanded capacity, the spill interaction was +6.532601 and the gross-withdrawal interaction was −0.429166. Terminal storage was within numerical tolerance of zero in all four arms. One native volume unit represents 100 million cubic metres.

| Modeled 1871–1970 endpoint | Reference | Lower evaporation | Expanded storage | Both controls |
|---|---:|---:|---:|---:|
| Installed storage | 500 | 500 | 600 | 600 |
| Starting water | 375 | 375 | 375 | 375 |
| Evaporation | 148.451 | 119.461 | 182.544 | 147.451 |
| Spill | 840.413 | 860.397 | 684.198 | 710.715 |
| Gross fresh withdrawal | 91,321.137 | 91,330.142 | 91,443.258 | 91,451.834 |
| Human service delivered | 57,936.874 | 57,944.673 | 58,042.631 | 58,050.058 |
| Ecological service delivered | 8,778.339 | 8,778.482 | 8,780.282 | 8,780.419 |
| Flexible service delivered | 14,366.679 | 14,366.679 | 14,366.679 | 14,366.679 |
| Years with human or ecological deficit | 74 | 74 | 71 | 71 |
| Years with spill | 8 | 8 | 6 | 6 |
| Energy, GWh | 657,072.436 | 657,146.739 | 658,080.086 | 658,150.848 |
| Design cost, native budget units | 0.0 | 0.4 | 1.5 | 1.9 |
| Remaining design budget out of 8 | 8.0 | 7.6 | 6.5 | 6.1 |

At base capacity, lowering the evaporation factor from 1.0 to 0.8 saved 28.989696 volume units. Additional spill accounted for 19.984574 and additional withdrawal for 9.005122. At expanded capacity, the corresponding amounts were 35.093131 saved, 26.517175 additional spill and 8.575956 additional withdrawal. Human service increased by 7.798407 at base capacity and 7.426751 at expanded capacity. Physical service and withdrawal have separate endpoints because the model includes distribution loss. Every design passed its native feasibility and menu checks. The common budget ceiling permits different amounts of actual spending.

The spill interaction exceeded the frozen numerical-null band in two decades, 1871–1880 (+1.681008) and 1891–1900 (+4.851593). Eight decades showed numerically null spill interactions. The withdrawal interaction ranged from −4.532026 to +6.179392 across the ten contiguous decades. The source model ended with a flexible backlog of approximately 633.321343 in every arm, despite the common flexible-service total. These results identify a dependency on the modeled trajectory. They do not establish a general ordering across new hydrologic sequences, real construction costs or competing reservoir controllers.

## Verification and replay

The [fixed protocol](protocol.json) was committed at `0745c6d230645af7b746a88cf87b4c0b060fc626` before outcome execution. It defines the four interventions, cost and service endpoints, decadal contrasts, conservation bounds and common input policy. The native simulator normally initializes to 75% of installed capacity, which would give the expanded arms an additional 75 units of water. The runner calls the unmodified native annual transition with an identical initial state across the four arms and preserves each trajectory continuously across decade boundaries.

All 400 intervention transitions passed the balance and feasibility gates. The largest native annual mass residual was 2.274 × 10⁻¹³ volume units and the largest independently recomputed fresh-water residual was 2.301 × 10⁻¹³. On the two base-capacity arms, 4,200 annual numeric values across 200 transitions matched the native high-level simulator exactly. The paired year, inflow and quality vector has SHA-256 `f1daae8c83d9a780a1bd2139bcb6670cb425c277993ceaaed14040ea216be34d`. An independent process reproduced the [full result](results.json) byte for byte, SHA-256 `592aeabcf88cb7d6e3b10e92b80495c0e004f0264f22de4e090a3d11ab7c6136`.

Run from this directory using Python 3.14.3 and NumPy 2.5.4 to match the recorded environment. The default mode verifies the saved receipt. Add `--write` to regenerate it.

```powershell
python -B run.py --archive 'PATH/Thirty_System_Source_Archives(2).zip'
```
