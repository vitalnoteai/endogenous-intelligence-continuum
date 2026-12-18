# Battery construction and executed results

## Outcome

Two new computational battery constructions close the original 250 kW × 4 h energy, voltage and fault-converter failures. **All 384 fresh 72-hour evaluations pass all eight engineering guards**, with daily state of charge restored. A separately counted four-block, 480 V construction supplies **1,000 kW net for four hours each day**, or **4,000 kWh/day**, in all 48 evaluated assembly conditions.

This is an executed engineering-model result. It establishes service feasibility under the documented cell, component and thermal assumptions. It does **not** establish physical or commercial superiority over every industry product. The measured-component-informed AC efficiency remains below Tesla's published 93.7% target.

## What was constructed

| Item | R400 | Direct480 |
|---|---:|---:|
| Cells | 1,600 | 1,575 |
| Increase over original 1,280 cells | 25.00% | 23.05% |
| Independent strings / PCS channels | 4 | 5 |
| Cells in series per string | 400 | 315 |
| Cells per isolated fault module | 20 | 15 |
| Output voltage | 690 V AC | 480 V AC |
| Conversion component | SC125HX-US class | Star Charge SI125TULT10 |
| Discharge rating used per PCS | 127 kVA | 124.346 kW |
| Controlled charging input per block | 160 kW | 160 kW |
| Thermal equipment | Two independent 16 kW loops | Two independent 16 kW loops |

Each string has a separate PCS AC connection. A shortened string therefore does not need to match a healthy string's DC bus voltage. The former 50 A DC/DC fault path is eliminated. Three isolated module failures in one R400 string leave 340 cells in series; the equivalent Direct480 string retains 270. Healthy modules continue to operate.

The model counts contact resistance, energized coils, DC conductor resistance, AC connection losses, PCS conversion losses, pumps, controls, external cooling, and idle electricity. Charging at 160 kW lowers resistive loss and still restores the initial SOC within the eight-hour recharge window. No battery energy is borrowed from later days.

A 1,500-cell development candidate failed two adverse development service cases. Its raw results are retained. The selected constructions retain at least 0.12 SOC in all adverse development cases. Selection occurred before the new evaluation seeds were run.

## Fresh evaluation

The frozen protocol has SHA256 `fb59c6c837715c5b8f7dd7ceb6d07a2c3d2f9bb83c659dea8090d748a7afc628`. It defines eight fresh service seeds, eight operating conditions, two constructions and three uncertainty envelopes. Every execution covers 72 hours at 7.5-minute resolution.

Conditions include normal operation, 44°C ambient, one isolated module fault, three distributed faults, three faults concentrated in one string, a failed cooling loop, and combined heat/fault/cooling-loop failures. The cooling-loop failure overlaps the full discharge interval.

The eight required guards cover useful-load delivery, SOC bounds, daily charge restoration, component current/voltage/power, cell temperature, available cooling, step energy conservation and whole-run energy conservation. All passed in all 384 executions. The largest whole-run energy residual is approximately **1.1 × 10⁻¹¹ kWh**. This numerical identity verifies bookkeeping; it does not validate the physical cell model.

| Construction and envelope | Net AC RTE across 64 runs | Minimum SOC | Maximum cell temperature |
|---|---:|---:|---:|
| R400, reference | 92.663–92.855% | 0.1444 | 32.21°C |
| R400, upper charging envelope | 93.264–93.457% | 0.1444 | 32.21°C |
| R400, adverse | 88.615–89.354% | 0.1316 | 33.81°C |
| Direct480, reference | 92.596–92.803% | 0.1414 | 32.42°C |
| Direct480, upper charging envelope | 93.196–93.405% | 0.1414 | 32.42°C |
| Direct480, adverse | 88.562–89.284% | 0.1287 | 34.04°C |

Discharge efficiency is interpolated from the official CEC measured six-load, three-DC-voltage surface, rather than replaced by a published peak. Charging efficiency remains an explicitly unmeasured envelope: 98.0% reference, 98.5% upper, and 97.1% adverse. The adverse envelope also uses 0.65 mΩ cell resistance, COP 2.0, 60 W/K enclosure heat ingress, and a 0.5 percentage-point discharge-conversion penalty. Reference values are 0.45 mΩ, COP 3.3 and 15 W/K.

Direct480 stayed between **836.47 and 1,042.59 V DC**, and below **54.95 A**, in the complete service batch. R400 stayed above **1,054.03 V DC**, exceeding its 1,000 V minimum. The smallest thermal headroom in the service batch was **8.19 kW** during a single-loop outage.

## Peak operation

A separate four-seed cohort evaluated sustainable four-hour peak output with daily recharge and all eight guards still mandatory. Ten bisection trials per case produced **480 executions and 48 peak brackets**. Every reported passing endpoint was actually executed. The bracket width is 0.1758 kW; this is a tested local boundary, not a proof of global optimality.

| Construction | Reference passing peak range | Adverse passing peak range |
|---|---:|---:|
| R400 | 265.918–276.465 kW | 261.699–272.246 kW |
| Direct480 | 264.688–272.422 kW | 260.293–268.379 kW |

All 48 passing endpoints were independently replayed to check active thermal capacity. Maximum combined battery and PCS cooling load was **8.218 kW**, below the single active 16 kW loop. Failed higher-power trials remain in `results/peak_runs.jsonl`.

## Whole assembly, with counted resources

Four Direct480 blocks were assembled at the final AC meter. Each block delivers 250.1375688 kW so that a separately counted 0.05 kW site controller and 99.95% site-bus transfer budget leave exactly 1,000 kW useful output. Site-controller demand during charging and idle periods is also counted. No thermal resource-sharing credit is taken.

The assembly contains **6,300 cells, 20 PCS channels, 1,320 installed contactors, eight 16 kW thermal loops**, four block controllers and one site controller. A 2,000 A site AC bus is an engineering requirement. The source-cell mass alone is **34,146 kg**, before PCS, cooling, enclosure, protection and structure.

All 48 assemblies deliver 4,000 kWh/day with restored SOC. Auxiliary-inclusive site RTE is **92.478–92.684%** in the reference envelope, **93.077–93.285%** in the upper charging envelope, and **88.449–89.170%** in the adverse envelope.

## Comparison with preserved research and public targets

The unmodified phase2 constructions were replayed on the same eight fresh seed numbers at 250 kW, using their favorable symmetric 98.5% conversion assumption and gross-AC delivery boundary. The best previous revised construction delivered an average **2,667.45 kWh over 72 hours**, leaving **332.55 kWh unmet**. The new constructions meet the complete net-load requirement. Because the auxiliary boundaries differ, no cross-version RTE advantage is claimed from that comparison.

| Public reference | Published target | Finding |
|---|---|---|
| [Tesla Megapack, 4 h](https://www.tesla.com/megapack/design) | 979 kW, 3,916 kWh, 480 V AC, 93.7% RTE | The executed 1 MW/4 MWh assembly exceeds the stated power/energy figures by 2.15% in this model, but falls short of the RTE target. Its total cost, mass and footprint are unknown. |
| [Sungrow PowerTitan 3.0 US](https://www.sungrowpower.com/au/en/newsdetail/6668) | 6.9 MWh; 4 h RTE 93.6% excluding auxiliaries, 92% including them | Reference modeled auxiliary-inclusive RTE exceeds 92%; adverse RTE does not. Candidate whole-unit energy is smaller. |
| [Peak Grid Storage 1](https://peakenergy.com/product/grid-storage-1) | 775 kW DC at 4 h, 3.1 MWh, 96% DC RTE | DC and AC boundaries must remain separate. Candidate battery-terminal DC RTE is reported in raw results, but excludes its auxiliary electricity and is not a matched product benchmark. |
| [CATL TENER H](https://www.catl.com/en/news/6977.html) | 9.008 MWh/container; up to 96% RTE at 4/8 h | The article does not establish an AC/DC or auxiliary boundary. It is retained as a target, not treated as a matched result. |

## Physical evidence and procurement limits

The [CEC export](https://solarequipment.energy.ca.gov/Home/DownloadtoExcel?filename=InvertersList) is archived with its checksum and extracted curves. Its DC values identify efficiency-test voltages. For Direct480 they are **not represented as a verified absolute operating range**, and the current budget is below the input current implied by the lowest-voltage full-power test. Exact StarCharge charge curves, absolute ratings, temperature derating and procurement configuration still need confirmation.

The 16 kW cooling loops, their COP/flow behavior at 44°C, insulation, DC wiring and site-bus losses are explicitly specified engineering requirements, not falsely attributed manufacturer measurements. Cell aging, dynamic fault interruption, thermal runaway, BMS integration, EMC, protection coordination, grid-forming behavior, certification and long-term reliability were not established by these lumped simulations. All unquoted component costs remain `null`; monetary or density superiority is not claimed.

An air-cooled Growatt WIT50K-A-US alternative was investigated but **not executed or selected**. The exact manufacturer manual supports air cooling, 75.6 A, 750–1,000 V DC for three-wire operation and derating above 50°C. It also specifies 20 W nighttime versus 250 W standby demand and a 98.2% maximum efficiency, which conflicts with higher CEC discharge points. No air-cooled performance gain is included here. Removing PCS heat from the existing liquid-cooling requirement without a supported replacement would be unjustified.

## Files and reproduction

This public directory contains curated protocols, inputs and numerical outputs. Complete implementation files and detailed trajectories named below are supplied in the owner evidence package; they are excluded here under the repository’s existing source-distribution policy. Public arithmetic is available through `../recalculate_construction.py`.

- `model_v2.py`, `selected_designs.json`, `frozen_protocol.json`: complete frozen constructions and protocol.
- `run_validation.py`: executed service, peak and assembly evaluation.
- `results/raw_runs.jsonl`, `results/peak_runs.jsonl`, `results/assembly_runs.json`: all primary outcomes, including failed high-power trials.
- `results/representative_traces.json`: full 576-step reference/adverse trajectories.
- `results/peak_witnesses.json`: independent thermal replay of all passing peak endpoints.
- `development_results.json`: retained development candidates, including the rejected 1,500-cell option.
- `phase2_service_replay.json`: unmodified older constructions at the stated duty.
- `cec_inverter_export.xlsx`, `cec_curves.json`, `component_and_cost_evidence.json`, `competitor_targets.json`: component and comparison evidence.
- `test_model.py`: five meaningful conservation, fault and infeasibility checks, all passed.

Install `requirements.txt`, then run `python -m unittest -v test_model`. To repeat the frozen experiment without overwriting its archive, use `python reproduce.py --output-dir /absolute/path/to/new-battery-replay`. Existing results can be summarized with `python run_validation.py summarize`.
