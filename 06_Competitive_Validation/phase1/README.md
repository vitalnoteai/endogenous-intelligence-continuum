# Phase 1 competitive baselines

All thirty domains have a registered archive, kernel hash and historical invocation. This checkout recovered and ran seven native kernels. Six came from exact archive matches. D24's primary kernel matched inside a differently packaged wastewater release. The source search covered both public Git branches, the release asset, the historical Sandbox deposit and nested owner research packages. The remaining 23 domains correspond to 21 distinct missing source archives because D02–D04 share one implementation. [Domain-by-domain checkpoint](checkpoint.json) · [Source recovery and search coverage](source/README.md) · [Research and mathematical provenance](research_basis.json)

**Phase 1 remains open.** The inherited register names 31 product or program candidates. None has a frozen, matched whole-system contract and a demonstrated win at sustainable peak. The inherited quality criterion also has a ceiling. With empty starting queues, conserved work and full qualification of offered work, two qualifying systems both score 1 on the fraction qualified. A strict improvement over 1 is impossible. The original criterion and all failures remain in the record. [Contract audit and domain reviews](competition/README.md)

## Native executions

| Domain | Measured comparison and consequence |
| --- | --- |
| D06 materials | BCSO and the matched conventional objective made identical selections in all 120 held-out recipe-pool episodes. Both met the strength target in 100. The pools reuse laboratory observations. [Raw panel](source/runs/D06.csv) |
| D07 hospital operations | The source assigns the same capabilities to BCSO and its matched conventional optimizer. Their operating and financial outputs tied across 12 paired seed/scenario cases. [Designs and provenance](source/runs/D07.json) |
| D24 wastewater | Under compound stress, modeled compliance averaged 65.38% for G3 and 29.37% for the authored BNR reference. Annualized modeled cost rose from $0.553 to $0.644 per m³. The external BSM1 run uses a different plant and influent. [Native results](source/runs/summary.json) · [External plant](source/runs/D24_bsm1.json) |
| D25 agriculture | All 336 original holdout executions reproduced. Against B2, G4 increased yield 1.91% and nitrogen leaching 19.14%. In a separate FAO AquaCrop replay, three reference arms reproduced to roundoff. The reconstructed candidate differed from its archived yield by up to 0.00924 t/ha. [Native and FAO results](experiments/d25/README.md) |
| D28 telecommunications | Across 432 snapshots, the independent HiGHS calculation agreed with all 1,728 native routing stages on maximum flow and minimum cost. A separate check found that local and routed traffic used the same cache capacity twice. Two snapshots exceeded the installed 1.2 Gb/s limit by at least 0.15585 and 0.14965 Gb/s. These snapshots cannot support a physically feasible end-to-end capacity claim. [Solver replay](telecom/results/summary.json) · [Shared-capacity audit](telecom/results/site_capacity.json) |
| D29 essential services | At nominal benign demand with hardware outages, R12 met the availability, queue and restoration gates in 8/8 simulated operating periods. B2 met them in 0/8. R12 averaged 99.176% weighted service availability against 97.810% for B2, with higher modeled operating cost. At 1.3× demand both failed in all eight periods. The load multiplier measures offered demand. [Protocol](service_availability/protocol.json) · [All 160 operating periods](service_availability/results/runs.csv) |
| D30 payments | In eight fraud-stress seeds, G3 averaged $3.105 million less modeled fraud loss under the original unequal signals. With the same signal, losses tied in every pair, and G3 averaged $9,398 more in total modeled cost under the consortium signal. Across all 13 scenarios the experiment preserved 416 arm runs. A separate trace showed the hybrid's hub-outage branch excluded a node absent from its topology. [Paired outcomes and intervals](settlement/results/summary.json) · [Outage trace](settlement/outage.json) |

The D28–D30 native runs reproduced byte-for-byte in fresh processes on the recorded host. D30 intervals are descriptive, scenario-specific paired intervals over eight seeds. Repeated model periods and solver calls do not count as independent sites. Monetary outcomes in these panels use model prices.

The independent D06 predictor comparison evaluated four configurations per family on the validation data, then scored the selected models on identical test recipes. LightGBM 4.7.0 reduced mean absolute prediction error from 4.778 to 4.433 MPa. The paired 95% recipe-group interval for the difference was −0.835 to +0.136 MPa. Under the identical downstream selection rule, LightGBM met the realized strength target in 95/120 pools and the native estimator in 100/120. Both full executions reproduced exactly. [Observations and uncertainty](materials/results.json) · [Concrete measurement dataset](https://archive.ics.uci.edu/dataset/165/concrete+compressive+strength)

The D28 transport result illustrates the difference between routing and infrastructure. Across the eight paired seeds and three observation hours, the G4 design delivered 4.48 percentage points less offered traffic under compound stress and 4.46 points less under the two-hit scenario. Its modeled capital cost was $131.56 million versus $125.13 million for the reference. Both stress profiles include one snapshot with the shared-cache overage. [Native service and cost measurements](telecom/results/snapshots.csv)

## Recursive inventor

The archived OCRIR structural inventor accepted a design with **−122 m³/day transfer capacity**. All eight held-out evaluations of that design passed its internal risk check. The component also rejected a previously unregistered beam-sizing domain. The offline comparison records the incumbent's larger design space and the exact reference's 18-design search space. This is an incumbent capability measurement. The D01 Standard AI Agent and the manuscript's Physenic controller have separate source identities. [Recursive experiment and replay](recursive/README.md)

## Original Physenic engine

The manuscript's original Physenic EIC v0.3 engine was recovered from its owner-held manuscript package. Its release manifest verified all 80 payload members. A related v0.4 package retained 37 of the 42 original Python files byte-for-byte. Both packages are separate from the 30 registered domain archives. The related repository search covered 233 branch heads. [Source and manifests](research_basis.json) · [Search scope](source/related_search.json)

Two fresh native executions reproduced all 40 archived structural-discovery trials. The incumbent identified 19/20 hidden edges and produced zero false positives in 20 controls. The committed replay protocol mislabeled loop indices 0–19 as trial seeds. The archived seeds were 300–319. A separate literal-seed run is preserved in the replay notes. All 48 deterministic grounding cases also reproduced, including the full observations after removing the creation timestamp. [Causal replay and seed correction](physenic/causal/README.md) · [Grounding observations](physenic/grounding.json)

All 135 numerical measurements and five summaries in the original severe-profile controller comparison reproduced from v0.3. Each policy acquired nine skills per seed. The integrated controller's mean deficit was lower than the recursive-global controller's across the three published seeds. Two of those seeds gave equal deficits. The three-seed panel measures behavior within this simulator. [Controller replay](physenic_control/README.md)

On 64 additional synthetic cases, the native algorithm correctly classified 63 and a calibrated exhaustive one-edge search correctly classified 64. Both abstained in all 32 no-edge cases. The reference advantage was 1.56 percentage points, with a paired seed-bootstrap 95% interval of 0 to 4.69 points. A post-run count on identical inputs found 3,328 forward predictions for the native decisions and 1,499,904 for exhaustive search, excluding calibration. These counts describe calls to the same model function. [Prospective comparison](physenic/comparison/README.md) · [Per-case work](physenic/comparison/prediction_counts.json)

## Domain reference benchmarks

| Domain | Evidence |
| --- | --- |
| D02 compute service | The MLPerf extraction covers 119 eligible submissions, groups by model, and checks the five selected performance logs. Matching the BCSO autoscaling service also requires request traces, a common fleet, startup behavior, accuracy, latency and cost. [MLPerf extraction](competition/d02_mlperf_frontier.json) |
| D04 water | Official EPANET ran Net3 for 24 modeled hours. Delivery was 59,675.65 m³ with 3,003.03 kWh of pumping. Tank stock increased by 1,757.11 m³. Terminal storage matters to any comparison on this workload. [Hydraulic results](competition/d04_epanet_net3.json) |
| D05 reservoir | The HEC-ResSim 4.1.2 package contains three completed Sayers Pool release-rule simulations. Reading 759 hourly outflow values reproduced mean outflow of 561.07 ft³/s in all three alternatives and maxima ranging from 2,559.57 to 5,999.66 ft³/s. Two local attempts to run the 4.1.2 engine produced no fresh hydrograph. The D05 energy and evaporation endpoints require different observations. [USACE reference evidence](reservoir/README.md) |
| D13 grid dispatch | Independent solvers found the same 259.53309 MW static no-shedding limit on a public 30-bus network. Fresh trials exercised the published D13 adapter, warm HiGHS, GLPK and a separately disclosed retry. The experiment preserves eight unknown statuses from warm HiGHS. [Dispatch results](experiments/d13/README.md) |
| D17 manufacturing | Recalculation verified 79 schedules across all 80 Taillard instances. For 27, the verified schedule reached a separately computed machine/job workload lower bound. Three supplied schedules missed the best published upper bound and one had no witness in the pinned catalogue. A fresh HiGHS MILP proved the FT06 makespan of 55. These targets address finite-batch scheduling. [Per-instance bounds, witnesses and source](manufacturing/reference.json) |
| D20 urban traffic | In the stock RESCO Cologne1 environment, fixed-time control cleared all 2,015 scheduled passenger trips under each of four SUMO seeds. The published max-pressure configuration completed 477–479 trips by the end of the 30-minute drain period. Uninserted trips count as unfinished. A separate replay matched all 1,500 displayed signal states per controller. Fixed-time vehicle records matched in 825 of those seconds. [Stock-environment outcomes](traffic/stock/summary.json) · [Replay and limitations](traffic/README.md) |
| D21 rail freight | DISPLIB's official validator accepted the published schedules and independently recomputed the listed objective on all 21 Siemens freight-network instances. The targets quantify dispatch delay for those trains and timetables. Optimizer runtime and sustained national freight service require separate measurements. [Schedules, scores and hashes](rail/reference.json) |
| D24 wastewater | Two 128-day feedback runs on the same BSM1 plant exposed an aeration tradeoff. Changing the fixed aeration rate to the IWA setting reduced mean effluent-quality index from 6,500.23 to 6,196.76 kg pollution units/day and increased energy from 0.2070 to 0.2293 kWh/m³. Both runs use the Python package's sensor model. [Default feedback and open loop](source/runs/D24_bsm1_stabilized.json) · [IWA aeration setting](source/runs/D24_bsm1_stabilized_iwa_aeration.json) |

## Reproduce and resume

From the repository root, run the following public checks. The Phase 1 checker uses NumPy and SciPy for the paired intervals and flow optimization. A passed check confirms the stored evidence and coverage, including failed comparisons.

```sh
python 06_Competitive_Validation/phase1/checkpoint.py
python -m unittest discover -s 06_Competitive_Validation/phase1 -p "test_*.py"
python 04_Reproduction/reproduce_reported_eic_results.py
python 04_Reproduction/verify_release.py
```

To regenerate the public scheduling targets, supply a new output path to each command. The rail verifier also uses lxml. Both fetch an immutable upstream revision.

```sh
python 06_Competitive_Validation/phase1/manufacturing/bench.py manufacturing-replay.json
python 06_Competitive_Validation/phase1/rail/verify_dispatch.py rail-replay.json
```

For fresh D28–D30 executions, use the matching owner archives and the versions in each results directory's environment record. Each main run creates a new output directory. Paths below are placeholders for those inputs and outputs.

```sh
python 06_Competitive_Validation/phase1/telecom/compare.py NEW_TELECOM_DIR --archive TELECOM_ZIP
python 06_Competitive_Validation/phase1/service_availability/run.py SERVICE_ZIP NEW_SERVICE_DIR
python 06_Competitive_Validation/phase1/settlement/run.py NEW_SETTLEMENT_DIR --archive FINANCIAL_ZIP --workers 3
python 06_Competitive_Validation/phase1/settlement/check_outage.py FINANCIAL_ZIP NEW_OUTAGE_JSON
```

Use `materials/compare.py MATERIALS_ZIP NEW_MATERIALS_JSON` for the D06 predictive benchmark from the Phase 1 directory. It requires LightGBM 4.7.0 and the native scientific Python packages identified in the source and materials receipts. Add `--ontology-root FOLDER` to `checkpoint.py` to verify the separately held semantic payload and its readable rendering.

From the Phase 1 directory, use `python physenic/verify_grounding.py MANUSCRIPT_ZIP NEW_JSON` to replay the native grounding fixture with HTTPX 0.28.1. The fixture calls the local deterministic answer routine. Use `python physenic/comparison/count_predictions.py MANUSCRIPT_ZIP NEW_JSON` to reproduce the post-run work counts.

Resumption starts with the missing native source bytes and a common evaluation workload for each claim. Each row in the checkpoint identifies the candidate, measured endpoint, proposed operating horizon and outstanding match. Vendor case studies, source smoke tests and exact subproblem optima carry different evidentiary weight. Product qualification requires corresponding whole-system evidence, including costs, reserves, failures and recovery. [Machine-readable checkpoint](checkpoint.json) · [Historical contracts](../peak_validation/domain_contracts.json)
