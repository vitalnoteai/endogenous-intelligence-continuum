# Crop engineering: completed Phase 3 construction and frozen evaluation

The complete localized-delivery and native-model MPC construction passed the frozen practical improvement criterion against the prespecified refreshed reference: **+0.182705 t/ha**, 95% interval **+0.138655 to +0.226008**, with slightly lower mean gross irrigation. The same-hardware comparison does not establish that MPC alone is superior.

The completed experiment contains 180 final cases across 12 previously unused observed weather years and three soils. All final cases were retained. The original practical qualification requires a one-sided 95% lower bound above **0.1 t/ha** for yield improvement, a one-sided upper bound below **5 mm** for additional gross irrigation, and every recorded water/finite-output guard to pass.

## Executed constructions

The work implemented thermal-phenology triggers, fractional stage-dependent delivery, a localized-wetting hardware configuration, and a native-model predictive controller. The controller uses the unchanged FAO AquaCrop 7.3 engine to evaluate ten scheduling candidates, retains the selected rule between decisions, and replans every 14 days beginning on crop day 35. Counterfactual runs replay the observed weather prefix and actual past irrigation exactly; unknown future weather comes from the frozen four-development-year daily mean climatology.

Development evaluated 284 configurations in 3,408 complete matched model cases, plus 2,270 internal forecast rollouts. Rejected pacing, phenology, and MPC results remain in the record. Development scores were used only for selection. The final weather years were excluded from the climatology and all selection.

## Final model outcomes

| Frozen arm | Surface wetted | Mean dry yield, t/ha | Gross irrigation, mm | Mean forecast rollouts |
|---|---:|---:|---:|---:|
| Phase 2 strongest native reference | 100% | 10.820427 | 175.000 | 0.00 |
| Refreshed strongest native reference | 100% | 10.808219 | 175.000 | 0.00 |
| Phenology controller, original hardware | 100% | 10.850421 | 175.000 | 0.00 |
| Localized delivery with tuned native control | 20% | 10.995835 | 175.000 | 0.00 |
| Localized delivery with native-model MPC | 20% | 10.990924 | 174.652 | 50.28 |

| Prespecified comparison | Mean yield difference, t/ha | Two-sided 95% interval | One-sided 95% lower bound | Original margin passed |
|---|---:|---:|---:|---|
| controller same hardware | -0.004911 | -0.081166 to +0.087494 | -0.070655 | No |
| localized hardware and retuning | +0.187616 | +0.076760 to +0.278853 | +0.098515 | No |
| phenology same hardware | +0.042202 | +0.017060 to +0.068288 | +0.021058 | No |
| mpc complete construction | +0.182705 | +0.138655 to +0.226008 | +0.145471 | Yes |
| localized vs phase2 strongest | +0.175408 | +0.064928 to +0.266392 | +0.085039 | No |

The localized hardware and retuning comparison **does not pass** the original practical margin. The MPC comparison against the strongest tested native controller on the same localized hardware **does not pass** that margin. These are distinct results: the hardware comparison changes the modeled wetted surface and retunes native control, while the controller comparison holds those physical inputs fixed.

## Additional comparison against the unchanged Phase 2 reference

A secondary calculation, requested after the final results, compares the complete MPC construction with the unchanged Phase 2 strongest configuration. That reference has a higher final mean than the refreshed reference. The difference is **+0.170497 t/ha**, 95% interval **+0.134519 to +0.205510**, with a one-sided lower bound of **+0.140359 t/ha**. It also clears the original numerical threshold, but is transparently additional to the five frozen contrasts. No new cases, controller changes or threshold changes were made. Exact arithmetic is in `SECONDARY_PHASE2_COMPARISON.json`.

## Adverse outcomes and computation

- controller same hardware: 9/36 individual cases improved and 27/36 regressed. Worst paired case: 1994, ClayLoam, -0.322344 t/ha.
- localized hardware and retuning: 33/36 individual cases improved and 3/36 regressed. Worst paired case: 1987, SandyLoam, -0.813644 t/ha.
- phenology same hardware: 28/36 individual cases improved and 7/36 regressed. Worst paired case: 1984, ClayLoam, -0.057324 t/ha.
- mpc complete construction: 36/36 individual cases improved and 0/36 regressed. Worst paired case: 1983, Loam, +0.005077 t/ha.
- localized vs phase2 strongest: 33/36 individual cases improved and 3/36 regressed. Worst paired case: 1987, SandyLoam, -0.888239 t/ha.

The MPC used a mean of 50.28 additional complete FAO forecast executions per final case. Its recorded wall time averaged 23.491 seconds versus 0.270 seconds for the matched native controller. Runs shared a host and used concurrent workers; these timings document this execution and are not dedicated-hardware latency benchmarks.

## Physical and information boundaries

Every arm has a 175 mm gross seasonal allocation, a 3.6 mm/day gross delivery ceiling, 0.93 application efficiency, identical crop and soil parameters, the same planting dates, and the same current-day model observations. The recorded guards check seasonal water, daily water, agreement between applied irrigation and the native simulator, and nonnegative finite yield. All final guards passed.

Localized delivery changes the official irrigation method to drip and the wetted surface to 20%, retaining the same water and throughput limits. It is a modeled delivery-geometry redesign. Capital cost, manufacturing, energy consumption, maintenance and field performance have not been measured by this experiment. The protocol therefore makes no cost-superiority claim.

The planning information is current-day realized model weather plus prior observations. It does not represent a demonstrated intraday weather-forecast capability. Future final-season weather is unavailable to the planner. The four-year daily mean climatology smooths storms and is a limited forecast model; development scores are in-sample forecast assessments. The final weather panel supplies the untouched generalization test.

The 12 independent weather-year clusters are 1981–1985, 1987–1989 and 1991–1994. Each cluster retains Loam, SandyLoam and ClayLoam. Paired differences are averaged within year before 10,000 year-cluster bootstrap draws, using PCG64 seed 918221 reset per contrast. Individual soils are not treated as independent weather replicates.

## Verification and prior correction

An independent review re-executed a recorded forecast replay and compared the complete 48-day observed prefix with the parent run. Rain, ETo, temperature, irrigation, thermal development, canopy, root water and potential evaporation/transpiration matched exactly. The review also verified that forecast files did not mutate hard-linked canonical weather inputs. Its receipt is in `independent_review/replay_prefix_comparison.json`.

The new input gate rejects a requested season unless every day has an observed temperature, ETo and rainfall record. It correctly rejected the incomplete 2002 Tunis season. Phase 2 had requested rainfall beyond 2002-05-31; the official engine wrapped to the start of the 1979 rainfall record. Its original results are retained. The additive seven-complete-year reanalysis leaves the earlier repaired controller below the strongest reference by 0.019229 t/ha, with a 95% interval of −0.028234 to −0.010659. Exact reproduction, per-year contrasts, seed and source hashes are in the erratum files.

## Scope of the evidence

This is an executed comparison in FAO AquaCrop with official crop, soil and weather inputs, at the specified water and daily-delivery limits. The commercial Netafim/GrowSphere product was not executed. The modeled results do not establish superiority over every commercial agricultural system, universal optimal control, a completed field installation, or every operating capacity. Public manufacturer and field-trial figures remain contextual references unless their inputs and outcome denominators can be matched.

## Reproduction

This public directory contains the curated result tables, frozen protocol, all180 final records, statistical scripts and newly authored MPC/coverage components. The complete executable adapters, canonical FAO source/data and full native trajectories described below are in the owner reproducibility package.

The portable archive preserves the source adapters, unchanged official model source and license, official input data, frozen protocol, all 3,408 development records, every final result and controller trace, native final outputs, planning input/selection receipts, and the independent review. Repeated per-case input copies can be regenerated from the retained canonical data.

After extracting the archive, the working directory is `competitive_validation/phase3/crop`. Python and NumPy versions are recorded in `EXECUTION_ENVIRONMENT.json`.

```bash
python analyze_final.py
python reproduce_phase2_erratum.py
python replay_case.py --arm localized_native_construction --year 1981 --soil Loam --out /tmp/crop_replay_1981
```

The first two commands reproduce the archived arithmetic. The third performs a new physics replay in a new directory and writes a direct comparison with its frozen numerical result. `run_final.py` refuses to replace an existing final evaluation. Protocol, code, weather and result hashes are included.

Primary model source: https://github.com/un-fao/fao-AquaCrop, pinned to the commit in the frozen protocol. The separate observed-budget-trigger and additional hardware-throughput prototypes were prepared but never executed; they are excluded from the results.
