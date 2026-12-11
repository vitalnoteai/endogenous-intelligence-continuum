# D25 incumbent and irrigation-reference executions

The pinned owner archive reproduced all **336** original agricultural holdout runs across seven designs, twelve scenarios and four seeds. All 16,128 output fields agreed with the archived rows within the comparison tolerances of 10⁻⁹ relative or 10⁻⁶ absolute. Each pair used the same weather generator, seed, 100 ha land base, 175,000 m³ seasonal source-water ceiling and 18,000 kg nitrogen ceiling. Equipment, stormwater capture, labor and capital differ by design and are charged as specified in the source. All 336 water-balance and input-cap checks passed. [Raw observations](run-01/observations.csv) · [Source hashes and all three reference comparisons](run-01/summary.json)

| Modeled season measure | G4 staged recovery | B2 resilient precision drip | G4 change |
| --- | ---: | ---: | ---: |
| Yield, t/ha | 7.7952 | 7.6489 | +1.91% |
| Annual-equivalent cost, USD | 209,646 | 215,999 | −2.94% |
| Nitrogen leached, kg | 294.81 | 247.45 | +19.14% |
| Labor, hours | 791.18 | 765.46 | +3.36% |
| Electricity, kWh | 38,211 | 37,592 | +1.65% |
| Inaccessible service, days | 50.67 | 48.46 | +2.21 days |

B2 is the archive's authored resilient-drip comparator. The replay also includes B0 pivot irrigation and B1 smart drip. The table reports model-generated outcomes and costs. The reference designs share the original author's simulator.

## External crop-model executions

The public runner executes the published FAO AquaCrop 7.3 Python source with the official Tunis weather, three soil files and thermal-time maize. It verifies the pinned upstream files and applies the same 3.6 mm/day pump limit, 0.93 efficiency and 175 mm seasonal allocation to every controller. The seven eligible evaluation years are 1995–2001. The existing weather-coverage check excludes 2002 because its rain record ends before the simulation ends. [FAO source](https://github.com/un-fao/fao-AquaCrop/tree/227bca87ee9b0e083ee262baf77908e38ba378a0) · [Archive weather correction](../../../results/crop/PHASE2_WEATHER_COVERAGE_ERRATUM.md)

The 84-run comparison re-executed 21 paired weather and soil cases for four policy configurations. Every run passed the budget, actuator and yield checks. The FAO 80% readily available water trigger, the tuned 64.375% trigger, and the tuned zero-horizon reference reproduced all six archived outputs within 10⁻⁶. The zero-horizon reference had the largest mean yield, 10.666161 t/ha. [Measured run records](fao-02/observations.csv) · [Input hashes](fao-02/inputs.json)

The public reconstruction of the four-day reserve controller produced **10.648598 t/ha**, a paired difference of **−0.017563 t/ha** at the same 175 mm mean gross irrigation. Its 95% paired weather-year bootstrap interval was **−0.026622 to −0.009144 t/ha**. Its yield differed from the historical candidate by up to **0.009237 t/ha**. Its exact-reproduction criterion failed. The original transfer adapter has a published hash and remains required to identify the implementation difference. This rerun uses a single soil column per case. It does not exercise the G4 distribution system or a commercial farm controller. [Reconstruction and gate outcomes](fao-02/summary.json) · [Original adapter seal](../../../results/crop/selection_seal.json)

The initial [84-run reconstruction](fao-01/summary.json) used G4's 1.16 adaptive gain. A subsequent review located the transfer adapter's reported 1.06 value in the construction archive. The corrected run used 1.06 and gave the same recorded case outcomes. Both runs retain the candidate discrepancy. These are re-executions on previously used evaluation years. [Recorded controller parameters](../../../construction/crop/final_frozen/rows.jsonl)

## Reproduction

From this directory, place fresh output directories and temporary upstream inputs outside the release tree. The native replay needs Python and NumPy plus an authorized copy of the exact archive. Its SHA-256 is `96c062d9a6b62d44fa2df03e424dd2471660609cd2d6f8664d679547d85b39bc`. The archive is read-only throughout. The FAO panel uses public inputs and runs independently of the owner archive.

```sh
python replay.py --archive /path/to/BCSO_UBSRL_Agricultural_Production_Ecological_Recovery_v1_EXECUTED.zip --output /scratch/native-replay
python fao_inputs.py /scratch/fao-inputs
python fao_panel.py --inputs /scratch/fao-inputs --output /scratch/fao-replay
```

The FAO panel exits with status 1 after writing its complete results when any exact-reproduction check fails. All arms run in isolated processes with one numerical-library thread. The 10,000 bootstrap resamples keep the three soil results for each year together. Neither the local simulation timings nor the historical weather supply measurements of field capacity, capital cost or commercial performance.
