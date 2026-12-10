# D15 battery revision: conditional conversion and selective isolation

## Completed engineering result

One revised battery topology was implemented, frozen, and evaluated on fresh stress cases. The original research source and archived results remain preserved. The original simulator reproduced the selected architecture's **88.432239% normal round-trip efficiency** exactly.

The revision removes continuous DC/DC conversion from compatible healthy branches and retains a regulated path for shortened or voltage-incompatible branches. Under the original 97.1% one-way PCS assumption, the revised topology increased matched-model normal efficiency from **88.2455% to 91.5615%**, while preserving full 800 kWh delivery in the ordinary single-module-fault test. The mean gain was **3.3161 percentage points**, with a seed-bootstrap 95% interval of **3.3145–3.3177 points**. These intervals describe only the modeled dispersion; they do not cover component or physical-model uncertainty.

The published-component scenarios also exposed limitations. A 98.5% one-way efficiency proxy produced **94.0323% energy-accounted RTE**, but the selected inverter/converter voltage and current limits caused a small normal-duty shortfall. Multiple faults and combined heat/fault conditions also exposed losses relative to the original eight-port design. The revision therefore **does not qualify as superior across all metrics or at all peak operating conditions**. Its efficiency improvement and its failed qualifications are both retained.

## The physical change

The original selected design has eight 160-cell strings, each approximately 512 V nominal, feeding a regulated 1,050 V bus. Healthy strings cannot simply be connected directly to that bus. Such a bypass would violate voltage compatibility.

The revision uses the same 1,280 cells in four 320-cell strings, with sixteen independently isolatable 20-cell modules per string. Compatible healthy strings share a direct bus with an explicit Kirchhoff current-law solution. A shortened string is separately regulated and never hard-paralleled with an intact string. A voltage matching gate precedes direct connection. Two faults within one string isolate that string, retaining the original one-bypass-per-string rule.

The model includes contact resistance and energized holding-coil consumption. Module and main-path contacts open during inactive periods. Cooling pump operation is conditional on actual heat-removal demand, and heat removal is set to zero whenever the pump is off. Original cell resistance, approximate OCV, capacity dispersion, thermal properties, coolant coefficients, and COP assumptions remain visible.

This is a proposed steady-state architecture and executable controller. Switching deadtime, fault interruption, fuse coordination, insulation, precharge transients, and fire behavior require separate hardware validation. The simulator does not assert that a contactor's component rating certifies the assembled pack.

## Actual component evidence

The [Sungrow SC125HX product page](https://www.sungrowpower.com/kr/en/products/c-i-energy-storage-system/b-sc125hx-sc210hx) specifies 99% maximum efficiency. A manufacturer datasheet reproduced in a [government project appendix, page 149](https://www.caib.es/sites/energiaicanviclimatic/f/576067) supplies its 1,000–1,500 V DC range, 143 A input limit, and 127 kVA rating. The [California Energy Commission equipment listing](https://solarequipment.energy.ca.gov/Home/InvertersList?ManufacturerID=-1&ModelNameID=-1&Rows=9999&Submit=Search&sort=ModelName&sortdir=DESC) lists SC125HX-US weighted efficiency of 98.5%. Two units are capped at the original 250 kW total system output.

The [EPC 50A 1400 manufacturer datasheet, revision 1v11](https://epicpowerconverters.com/wp-content/uploads/2023/06/EPC-bidirectional-dc-dc-converters-buck-boost-series-rev1.11.pdf) supplies a 50 A low-side limit, 57.7 kW maximum, operating voltage windows, and directional voltage-headroom rules. Four regulated paths obey those constraints. Its published 99.54% efficiency is a peak value. Because the document does not quantify derating above 40°C, the conservative stress model disables those paths above 40°C; this is a conservative admission rule, not a measurement of the device's actual hot-weather output.

The [Sensata HX24 datasheet](https://www.sensata.com/sites/default/files/a/sensata-gigavac-hx24-series-open-epoxy-contactors-datasheet.pdf) supplies 1,500 V / 400 A ratings, 0.4 milliohm maximum contact resistance at rated carry current, and 2.3 W holding power for the 24 V coil. Those loss terms are included. Resistance at the proposed operating current remains an application assumption to validate.

Three efficiency cases were frozen before evaluation:

| Case | PCS efficiency used | Regulated-path efficiency | Interpretation |
|---|---:|---:|---|
| Original assumption | 97.1% | 98.6% | Isolates the topology and control change under original conversion assumptions |
| CEC symmetric proxy | 98.5% | 98.6% | Conditional scenario based on a published weighted discharge figure; charge symmetry and load-point values remain unverified |
| Published peak ceiling | 99.0% | 99.54% | Optimistic constant-peak bound; not a measured full-cycle efficiency curve |

The retained architecture keeps its original DC/DC and switching-loss model. All designs receive the same PCS-efficiency case within each matched comparison. The actual 1,000 V inverter floor applies in the published-component cases.

## Frozen experiment and results

Sixteen fresh seeds were crossed with three designs, three efficiency cases, five disturbances, and two duties, producing **1,440 matched cases**. Disturbances were normal operation, one module fault, heat plus coolant-loop loss, combined heat and module fault, and three module faults. Duties were 200 kW and the full 250 kW nameplate, each requested for four hours.

An additional **1,440 prespecified bisection probes** measured maximum sustained four-hour output on eight fresh seeds under normal and one-fault conditions. **144 resistance-sensitivity cases** tested the original 0.35 and 0.65 milliohm bounds. Total new-model executions were **3,024**, plus six original-source reproduction runs.

All recorded electrical and thermal proxy guards passed in the matched cases; output-service qualifications are separate. The maximum step energy residual was **2.50 × 10⁻⁹ kWh**. There were no sealed source changes after evaluation began.

### Normal 200 kW × four-hour duty

| Efficiency case | Four-rack reference RTE | Retained eight-port RTE | Revised RTE | Revised unmet energy |
|---|---:|---:|---:|---:|
| Original assumption | 91.4766% | 88.2455% | **91.5615%** | 0.0000 kWh |
| CEC symmetric proxy | 94.1004% | 90.7820% | **94.0323%** | 2.6488 kWh |
| Published peak ceiling | 95.0482% | 91.6914% | **95.0908%** | 1.2015 kWh |

The original-assumption efficiency gain has an identifiable loss mechanism: the retained design incurred **32.3229 kWh of modeled DC/DC and switching-stage conversion loss** during the daily cycle. The revised healthy direct path incurred zero DC/DC conversion loss and **1.0924 kWh of explicit contact heat**. Auxiliary energy fell from 12.9418 to 12.5357 kWh; cell heat was almost unchanged.

### Disturbance performance at 200 kW

| Case and disturbance | Retained unmet energy | Revised unmet energy | Outcome |
|---|---:|---:|---|
| Original assumption, one fault | 0.000 kWh | 0.000 kWh | Single-fault service retained |
| Original assumption, three faults | 26.861 kWh | 138.205 kWh | Four larger branches lose more service when faults collide in a branch |
| Original assumption, hot fault | 0.000 kWh | 141.357 kWh | Conservative real-converter thermal admission reduces available service |
| CEC proxy, one fault | 0.000 kWh | 6.151 kWh | Voltage/current support limits prevent complete service |
| CEC proxy, three faults | 20.212 kWh | 111.558 kWh | Multi-fault disadvantage remains |
| CEC proxy, hot fault | 0.000 kWh | 300.000 kWh | Converter thermal admission and bus voltage limit dominate |

The retained converter ratings remain hypothetical source assumptions, while the revision's support paths use actual published limits. The hot-fault comparison therefore includes a difference in component evidence and conservative admission policy; it is not proof that the original hypothetical converters would physically outperform the selected components.

## Peak operating capacity

Full output power and sustained four-hour energy are different requirements. The common cell inventory has 1,146.88 kWh nominal energy; its 10–90% SOC window contains about 917.5 kWh at nominal voltage before electrical and auxiliary losses. Requesting 250 kW continuously for four hours requires 1,000 kWh of AC output. No topology can satisfy that demand from this inventory and SOC window without additional energy or a changed duty.

The retained approximate OCV curve gives a slightly different ideal chemical-energy integral, about 920.4 kWh at an exact 0.9-to-0.1 swing. This is still below the requested 1,000 kWh before losses. The executable model uses that energy integral consistently.

### Maximum constant four-hour output, mean across eight fresh seeds

| Efficiency case | State | Reference | Retained | Revised |
|---|---|---:|---:|---:|
| Original assumption | Normal | 219.37 kW | 216.07 kW | **219.46 kW** |
| Original assumption | One fault | 164.60 kW | **212.65 kW** | 210.49 kW |
| CEC symmetric proxy | Normal | 199.98 kW | **219.20 kW** | 194.63 kW |
| CEC symmetric proxy | One fault | 149.99 kW | **215.63 kW** | 191.55 kW |
| Published peak ceiling | Normal | 201.00 kW | **220.30 kW** | 197.41 kW |
| Published peak ceiling | One fault | 150.72 kW | **216.66 kW** | 194.19 kW |

Power-envelope resolution is approximately 0.1465 kW. The normal original-assumption difference between the revised design and the four-rack reference is only 0.0916 kW, below that resolution; it does not establish a resolved capacity improvement over that reference. The eight peak seeds are a subset of the sixteen main evaluation seeds, not an additional independent cohort. The revised published-component cases are limited by the 50 A support paths when direct operation reaches the inverter's DC floor. Higher component efficiency alone does not remove that current limit.

At the full 250 kW request, the revised design delivered mean four-hour totals of **877.97 kWh** under original assumptions, **888.26 kWh** under the CEC proxy, and **895.32 kWh** under the constant-peak ceiling. None completed the requested 1,000 kWh.

## Public target and uncertainty

[Tesla's public Megapack design page](https://www.tesla.com/megapack/design) lists its four-hour configuration at **979 kW / 3,916 kWh**, **93.7% round-trip efficiency**, and **480 V AC**. This is the public target used here. The revised system has a different cell inventory, output voltage, scale, thermal boundary, and maturity; the public page does not supply a complete matching test protocol.

The 94.03% conditional model result exceeds the number 93.7%, but it fails complete normal-duty service and uses an unverified symmetric efficiency proxy. It therefore does not establish that the design beats Megapack. At the upper source resistance bound, the revised CEC-proxy result falls to **93.1379%** and unmet energy increases to **5.3772 kWh**. At the lower bound, it reaches 94.4374% with 2.4874 kWh unmet. The uncertainty spans the public target.

## Budget and remaining construction requirements

The source's $370,304 retained-design capital cost was an assumed model total. The real-part revision requires priced PCS units, regulated paths, isolation/shunt contacts, protection, precharge circuits, and integration. No quotation is invented and no common-budget pass is assigned. The symbolic bill of materials and budget test are included in `construction_requirements.json`.

The completed experiment identifies concrete requirements for a subsequent construction revision:

- Increase regulated-path current capacity, or select a compatible lower-minimum-voltage PCS, to remove the support-path bottleneck near the lower SOC boundary. The present 50 A units cannot be assumed to supply a 62.5 kW branch at approximately 1,000 V.
- Preserve the finer fault partitioning or qualify more than one isolated module per branch to recover the original multi-fault service advantage.
- Obtain an operating derating curve or design and model a cooling enclosure that maintains converter inlet conditions within its rated envelope, including its energy cost.
- Add stored energy if the required contract is 250 kW for four hours at the unchanged SOC limits. Converter efficiency cannot create the missing energy.
- Obtain both-direction loss maps, switch/protection validation, and an integration quotation before assigning product-performance or budget qualification.

These are requirements derived from the completed frozen comparison. They are not untested claims that the remaining changes have already succeeded. No additional revision was tuned on the evaluation seeds.

## Public records and reproduction scope

This public subset includes `comparison_rows.csv`, `comparison_summary.json`, `peak_envelope_summary.csv`, `resistance_sensitivity.json`, `protocol.json` and `seal.json`. `component_evidence.json` preserves the source URLs and whether each parameter is a specification, an original assumption or a conditional proxy. The necessary current/voltage checks for the separately proposed V2 can be recomputed with `python proposed_sizing.py`; that script is not an execution of a revised full battery design.

The owner's private evidence archive contains the original source snapshot, new matched circuit model, all 3,024 execution records, complete time series, original-source reproductions and a replay script. The proprietary original source is not redistributed in this public subset. The new energy accounting explains small differences from the separately preserved archived original result.
