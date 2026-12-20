# D20 traffic-signal reference

RESCO's published fixed-time controller cleared **all 2,015 scheduled passenger trips** in its Cologne1 simulation in each of four SUMO seeds. The published max-pressure controller cleared **477–479 trips** by the end of a 30-minute post-demand window. The D20 architecture has no verified action adapter for this network. These executions establish public reference values for one passenger-traffic scenario. [RESCO benchmark paper](https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/f0935e4cd5920aa6c7c996a5ee53a70f-Abstract-round1.html) · [Pinned source](https://github.com/Pi-Star-Lab/RESCO/tree/f1ed9a174f8de41fc9d8689373b836bc882570dc)

## Stock environment

Both arms executed the pinned `MultiSignal` constructor, reset, step and close, with the published controller, observation, signal subscription and transition definitions. The stock 1.0× route preprocessor explicitly assigns free departure-lane choice. The runner verifies that every original trip ID, scheduled time, vehicle type, origin and destination survives preprocessing. Each arm used the same four seeds, one-second physical steps, five-second control decisions, phase plan, source demand and clearance horizon. The seed, extended observation horizon and emissions device are explicit changes to the launcher. [Settings](stock_protocol.json) · [Versions and processed route digest](stock/environment.json)

| Observed measure | Fixed-time | Max-pressure |
| --- | ---: | ---: |
| Trips finished at the demand cutoff, range over seeds | 1,978–1,979 | 471–474 |
| Trips finished at final observation | 2,015 | 477–479 |
| Trips still on the road at final observation | 0 | 221 |
| Trips still awaiting insertion at final observation | 0 | 1,315–1,317 |
| Time to clear after the demand cutoff | 88–94 s | Censored at 1,800 s |
| Mean cumulative stopped queue over runs, vehicle-seconds | 76,684 | 1,127,623.5 |
| Mean elapsed time per scheduled trip | 78.84 s | At least 2,804.72 s |
| Mean modeled tailpipe CO₂, kg per observed run | 340.31 | 1,754.44 |
| SUMO teleport starts | 0 | 0 |

The max-pressure mean elapsed time includes unfinished trips through their final observation time. Its mean for completed trips alone was 24.17 s, which omits most demand. Queue totals sum halted counts on all modeled lanes every second. The CO₂ totals include partial trips through the final observation and cover differing amounts of completed service. Vehicles still waiting to enter SUMO contribute zero modeled tailpipe emissions. The weather, emergency-vehicle mix, citywide costs, independent field performance and peak sustainable capacity required for broader D20 comparisons remain unmeasured. [Per-seed results](stock/summary.json) · [Per-trip data](stock/trips.csv.gz) · [Per-second data](stock/seconds.csv.gz) · [SUMO trip and emissions definitions](https://sumo.dlr.de/docs/Simulation/Output/TripInfo.html)

## Control-loop check

At seed 2041, the first 1,500 physical signal-state strings for each stock arm matched those from a separate control loop running the same processed XML. The stricter check of every microscopic state and observation failed. In a fresh prefix replay, both controllers matched 300/300 requested actions, 300/300 selected phase indices and 1,500/1,500 physical signal states. Max-pressure also matched 1,500/1,500 complete per-second records in that replay. Fixed-time matched 825/1,500 complete per-second records and 181/300 input observations. Stock outcomes in the table come directly from the published environment. [Stock prefix check](stock/parity.json) · [Additional action and state comparison](prefix/summary.json)

The earlier distributed-XML experiment executed the files as shipped, before RESCO's default preprocessing assigned free departure-lane choice. It is retained as a diagnostic. It recorded a collision teleport on fixed-time seed 2053. Three captures agreed on per-seed final completion counts, while fine-grained trajectories and emissions differed across captures. [Diagnostic results](results/summary.json) · [Repeatability record](results/repeatability.json) · [SUMO collision record](results/teleport_warning.txt)

## Reproduction

Use a fresh scratch directory for benchmark inputs and a fresh destination for each simulation. The data and upstream code are downloaded from the pinned commit and hash-checked. This runner loads the upstream definitions for its static policies and environment. The learners, training framework and Torch device initialization are unused.

```sh
python -m pip install libsumo==1.29.0 traci==1.29.0 sumolib==1.29.0 sumo-data==1.29.0 gymnasium==1.2.3 PyYAML==6.0.3 numpy==2.5.4
python stock.py /scratch/resco-inputs /scratch/stock-results
python check_prefix.py /scratch/resco-inputs /scratch/prefix-results
python run.py stock
```

The last command recalculates the recorded stock outcomes with the standard library. The stock simulation exits with a failed check after writing the full panel when its independent prefix trajectories differ. A reference value from this case does not establish a D20 advantage, emergency-response effect or market leadership.
