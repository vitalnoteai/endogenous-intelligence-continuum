# Agricultural control transfer: completed external-model experiment

## Weather-coverage correction added December 10, 2026

The archived results below include a 2002 season whose rainfall input wrapped to 1979 after May 31. The seven complete-coverage years retain the original strongest-reference loss: corrected controller 10.646932 versus reference 10.666161 t/ha, a paired difference of −0.019229 t/ha. See the [additive correction and unchanged-record reanalysis](PHASE2_WEATHER_COVERAGE_ERRATUM.md). The original raw results and frozen selection are preserved.

## Result

The official FAO AquaCrop 7.3 model was obtained and executed. A water-request component extracted from the user's D25 agricultural simulator was ported into it, a measured transfer failure was corrected, and the corrected component was evaluated against independently tuned reference policies on previously unused weather years.

The correction increased mean simulated dry maize yield from **5.8784 to 10.6961 t/ha**, an **81.95% increase**, with the same 175 mm gross seasonal irrigation. This was a successful engineering repair of the transferred component. It did **not** establish an advantage over the strongest tuned reference. That reference achieved 10.7131 t/ha, a 0.0170 t/ha advantage over the corrected component.

These results concern a particular irrigation policy operating in an external crop model. They do not evaluate the whole D25 water-storage network, the complete Recursive Intelligence Agent, or a commercial product such as GrowSphere.

## What ran

The unchanged crop, soil, and water equations came from [FAO's official repository](https://github.com/un-fao/fao-AquaCrop), pinned to commit `227bca87ee9b0e083ee262baf77908e38ba378a0`. The Python engine and official public examples were used. Only the irrigation request was supplied through a policy adapter, followed by a common finite-water actuator.

The experiment used the supplied thermal-time maize file, Tunis daily weather observations, and the supplied Loam, SandyLoam, and ClayLoam soil files. Every case began May 1 and ran 150 days. All policies had the same initial soil-water setting, 175 mm seasonal gross-water allocation, 3.6 mm/day gross supply cap, and 0.93 delivery efficiency. The allocation and pump capacity correspond to the source design's 175,000 m³/season and 3,600 m³/day over 100 hectares.

Each of three controller families received 25 parameter configurations and the same 12 development cases: four weather years, 1979, 1980, 1986, and 1990, crossed with three soils. Selection used mean dry yield, then lower water use, then the original grid order. There were **900 calibration runs**.

The selected policies were sealed before final evaluation began. Final evaluation crossed eight previously unused weather years, 1995 through 2002, with three soils: **24 paired cases per policy and 120 final runs**. All 1,020 planned runs completed successfully and satisfied the recorded seasonal-water, daily-water, actuator-accounting, and finite-yield guards. No policy was changed after the held-out evaluation.

## Final results

| Policy | Mean dry yield, t/ha | Mean gross irrigation, mm | Frozen parameters |
|---|---:|---:|---|
| Directly transferred source request | 5.878421 | 175.000 | Original two-day demand term |
| Corrected reserve controller | 10.696067 | 175.000 | Four-day persistence demand; 0.50 available-water reserve fraction |
| Official RAW trigger, supplied 80% setting | 10.624122 | 172.775 | 80% readily available water depletion |
| Tuned official RAW trigger | 10.691541 | 175.000 | 64.375% RAW depletion |
| Tuned RAW horizon extension | 10.713108 | 175.000 | Zero-day demand projection; 60% RAW depletion |

The RAW horizon extension is a transparent extension implemented for this experiment, not a separately marketed FAO controller. Its one-day configuration reproduces the official native trigger exactly. Calibration was allowed to select zero-day, one-day, two-day, four-day, or seven-day demand projection; it selected zero-day.

| Prespecified comparison | Mean paired yield difference, t/ha | 95% interval | Cases with higher / equal / lower yield | Interpretation |
|---|---:|---:|---:|---|
| Corrected reserve minus tuned RAW horizon extension | −0.017041 | −0.025695 to −0.008576 | 4 / 0 / 20 | Small measured loss; about 0.159% lower mean yield |
| Corrected reserve minus tuned official RAW | +0.004526 | −0.012821 to +0.023294 | 4 / 0 / 20 | Mean difference unresolved; no superiority established |
| Direct source transfer minus supplied RAW80 | −4.745701 | −5.859738 to −3.261723 | 2 / 0 / 22 | Transfer failure preserved in the evidence |
| Corrected reserve minus direct source transfer | +4.817646 | +3.325251 to +5.933917 | 22 / 0 / 2 | Positive engineering repair at equal water |

Intervals use 10,000 paired bootstrap resamples of **weather years**, keeping the three soils together in each year. The sample contains eight independent weather-year blocks, not 24 independent climates. The prespecified practical success criterion required a lower one-sided 95% yield bound above 0.1 t/ha and an upper water-difference bound below 5 mm. The corrected controller passed this criterion against its uncorrected transfer, but failed it against both tuned references. Secondary comparisons are descriptive and have no multiplicity adjustment.

## The engineered correction

The source request rule contains an unconditional two-day evapotranspiration demand term. In the external model, that term requests irrigation even when accessible root water can already meet near-term demand. Under the finite seasonal allocation, the direct transfer spends its water early. In the held-out 1995 Loam case, it irrigated from day 1 through day 49; the corrected controller irrigated from day 46 through day 97. The tuned native controller irrigated from day 47 through day 97.

The correction computes the shortfall after subtracting available root-zone water:

`requested net depth = max(0, horizon × current estimated crop demand + reserve fraction × available-water capacity − available root water)`

It retains the source's calendar crop-coefficient schedule and adaptive gain. The common actuator enforces the remaining seasonal allocation and daily capacity. Available water is mapped to native root-zone water above the wilting point. The correction therefore changes when the finite allocation is spent; it introduces no additional water.

All policies may use the same current model state and same-day forcing. The extended references can project current demand across the same allowed horizons. No policy receives observed weather from future days. Native crop demand and the transferred calendar coefficient are different demand estimators, which is part of the comparison. The simulator supplies exact current states; sensor noise and operational forecasting errors are not evaluated.

## Compatibility and upstream diagnostics

The transferred request rule is shared across design configurations in the original `agri.py`. This experiment extracts that component and its efficiency/adaptive constants. It does not port ponds, crosslinks, unequal field distribution, pathogen responses, nutrient dynamics, cost accounting, or the recursive proposal generator. The reference and proposed policies share one soil column per simulated case. Consequently, this experiment cannot establish or refute the performance of the full retained D25 architecture.

The original calendar-day maize path failed in both the official Python implementation and the official Linux executable: `RequiredTimeNew` was called without the required `VirtualTimeCC` argument. The failure logs are preserved. The official thermal-time maize path ran successfully and was used without editing the upstream model. An unrestricted Davis 1996 smoke run produced 14.122829 t/ha dry yield and 592.121559 mm native net irrigation. A one-day RAW extension parity check reproduced native yield, irrigation, biomass, and transpiration exactly.

The experiment uses historical climate, default crop/soil parameters, perfect state observability, and three soil types at one location. Its uncertainty interval describes these weather cases under these model assumptions. It is neither field validation nor evidence that the policy exceeds a commercial platform's measured performance.

## Best public-facing comparison figures located

The public benchmarks below are useful external targets. Their denominators differ from this simulator experiment. They must retain their original crop, place, comparator, water basis, and evidence type.

| Source and evidence | Public number | Comparison basis |
|---|---|---|
| [Netafim official corn page](https://www.netafim.com/en/crop-knowledge/corn/), undated manufacturer summary accessed December 10, 2026 | Up to 20% higher corn yield at the same water; up to 40% higher yield with up to 50% less water and 30% less nutrients/labor | First claim compares drip with center pivots; second compares drip with furrow irrigation. These are upper-bound manufacturer claims, not GrowSphere-only randomized results. |
| [Netafim Todd Rokey case study](https://www.netafimusa.com/contentassets/0bf10e1ee79a4ec4ba60889ecf35cfdc/todd-rokey---corn-case-study_netafim.pdf?v=4a7774), named commercial farm in Sabetha, Kansas | Corn 160 → 241 bu/acre; fertilizer program $56 → $32 per corn acre | 127 acres using subsurface drip with swine effluent and associated management changes. Arithmetic changes are +50.625% yield and −42.857% fertilizer cost. The case does not isolate a controller effect or give a matched water-use denominator. |
| [NutraDrip / PTI 2025 summary](https://nutradrip.com/wp-content/uploads/Jason-Webster-2025-SDI-Data-Case-Study.pdf), named field-trial program in Pontiac, Illinois | Seven-year average +55.7 bu/acre; annual gains +28.8 to +105.2 bu/acre; subsurface versus surface drip +7.4 bu/acre in 2025 | The one-page installer summary covers 2019–2025 and labels $245.30/acre as ROI. It does not reproduce the full control, costs, or uncertainty, so that financial label is not treated as audited net profit. |
| [Precision Planting's own multi-year study page](https://www.precisionplanting.com/resources/research/high-management-corn-study), trial operator | 2019–2023 mean +57.6 bu/acre and +$259.70/acre additional gross income | Netafim drip with NutraDrip design in an intensive management and water-recycling program. The financial measure is explicitly gross income. |
| [USDA ARS peer-reviewed study, 2019](https://www.ars.usda.gov/research/publications/publication/?seqNo115=360588) | Corn water use 17–18% lower, yield 0–20% higher, and water-use efficiency 18–46% higher | Four large weighing lysimeters at Bushland, Texas; two SDI and two mid-elevation spray, corn in 2013 and 2016. The water quantity is total crop water use, not simply applied irrigation. This tests application methods, not GrowSphere software. |

[Netafim's August 13, 2026 GrowSphere FLEX announcement](https://www.netafim.com/en/news-and-events/announcements/orbia-netafim-launches-growsphere-flex-to-scale-digital-farming/) reports adoption on more than 100,000 hectares. The official GrowSphere pages examined describe operational benefits without a common crop/yield/water trial denominator that would let this model establish a direct performance ratio against the software.

It would be invalid to place the repaired component's 81.95% improvement over its own failed transfer above Netafim's 20% pivot comparison and call the difference a competitive advantage. The baseline treatments are different. The executed matched result is the table above; the public figures supply independently sourced targets and context.

## Public reproduction and private execution evidence

The public subset includes [final_results.csv](final_results.csv), [summary.json](summary.json), [protocol.json](protocol.json), [protocol_seal.json](protocol_seal.json) and [selection_seal.json](selection_seal.json). The public arithmetic script reconstructs the policy means and weather-year-clustered comparisons. The separately supplied private crop execution package retains adapters, generated inputs and outputs, actual process logs, policy traces and a replay command that retrieves the unchanged official upstream release.

FAO's repository license reserves reproduction and dissemination rights. Official FAO source, executables and example data are therefore not redistributed in this repository or the evidence archive. The private replay tool obtains the pinned upstream distribution. This boundary does not change which engine was actually executed or the preserved primary comparison loss.
