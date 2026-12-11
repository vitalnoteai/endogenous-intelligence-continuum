# Offline recursive inventor baseline

The archived OCRIR structural inventor proposed and selected an irrigation design with a negative transfer capacity of **−122 m³/day**. All eight held-out evaluations of that selection passed the inventor's native risk check. Six of its 72 proposals had this defect. The original agricultural kernel uses the capacity as a transfer limit, so the sign has physical consequences. This post-run feasibility finding leaves the frozen numerical results intact. [Raw proposals and case scores](results.json) · [Offline recalculation](check_results.py)

All 24 registered source hashes matched the owner's original OCRIR v1.2 archive. The working copy matched 20. The archive's offline structural inventor exposes three domain schemas. Both the field lookup and proposal path rejected the unregistered `beam_sizing` input with `KeyError`. This finding concerns the evaluated component. The D01 Standard AI Agent and Physenic controller have their own source lineages. [Source hashes](source_receipt.json) · [Historical OCRIR protocol](../../results/recursive/upgrade/protocol.json)

The unchanged incumbent search ran four times with 18 proposals per seed. A separate implementation exhaustively scored an 18-design grid of pipe head, feeder capacity and crosslink capacity using the same simulation objective and selection weather. Its exact optimum on that grid used 37 m head, a 1,000 m³/day feeder and zero crosslink capacity. The incumbent could change additional design variables. The grid used 57 unique selection simulations. Incumbent runs used 48, 52, 56 and 56 simulations, including the algorithm's built-in checks on its original held-out split. [Prespecified protocol](protocol.json) · [Protocol and runner hashes](seal.json)

On four additional weather seeds in each of two scenarios, the mean paired incumbent score advantage was 0.632924 native utility points. Mean modeled annual costs were $217,606.49 for the incumbent and $215,804.68 for the grid selection. These cases reuse one simulator, one deterministic grid winner and four selected incumbents. They establish neither unseen-domain transfer nor competitive superiority. An exact second-process rerun reproduced all proposals, selected designs, probe outcomes and case scores.

The offline arithmetic check requires only Python. The full run uses NumPy and the owner archive, supplied by path. The recorded environment was Python 3.14 and NumPy 2.5.4. Both commands print JSON.

```shell
python 06_Competitive_Validation/phase1/recursive/check_results.py
python 06_Competitive_Validation/phase1/recursive/run.py path/to/OCRIR_Frontier_Evaluation_Ready_v1.2.zip
```
