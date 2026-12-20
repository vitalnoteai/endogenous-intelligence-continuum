# D15 upstream battery dispatch

The PySAM 8.0.0 input-power controller missed **38,900.40 kWh of discharge** and **3,595.99 kWh of charge** on the publisher’s one-year, 8,760-hour command. It ended at **15.0001% state of charge after starting at 50%**. Each run used the same 240,000 kWh default bank and 20 °C room-temperature series.

The publisher's example requests selector 3 and calls it custom dispatch. Its header says it was last tested with 7.1.0. The 8.0.0 module documentation identifies selector 3 as manual scheduling and selector 2 as input battery power. We first ran the unmodified example under its frozen protocol. We then froze a separate diagnostic, changed that one selector, and reran the same wheel and meter. Both executions reproduced their full hourly traces in second, fresh processes. Commands, generation and temperature fingerprints matched across settings. [Immutable upstream example](https://raw.githubusercontent.com/NatLabRockies/pysam/4012cab007954dde906b7e8796ab0b329ddecec4/Examples/BatteryWithCustomDispatch.py) · [Dispatch selector documentation](https://nrel-pysam.readthedocs.io/en/latest/modules/Battery.html#PySAM.Battery.Battery.BatteryDispatch.batt_dispatch_choice)

| AC or inventory measure | Published selector 3 | Input-power selector 2 |
| --- | ---: | ---: |
| Requested charge and discharge, each (kWh) | 1,460,000.00 | 1,460,000.00 |
| Actual charge (kWh) | 2,482,000.56 | 1,456,404.01 |
| Actual discharge (kWh) | 2,347,161.40 | 1,421,099.60 |
| Unmet discharge command (kWh) | 1,313,400.00 | 38,900.40 |
| Unmet charge command (kWh) | 0.00 | 3,595.99 |
| Excess discharge across hours (kWh) | 2,200,561.40 | 0.00 |
| Excess charge across hours (kWh) | 1,022,000.56 | < 0.000001 |
| Model-reported average round-trip efficiency (%) | 94.5673 | 97.5759 |
| Terminal state of charge (%) | 15.1141 | 15.0001 |
| Terminal battery charge (Ah) | 69,171.41 | 68,698.46 |

Directional deficits are accumulated at the hourly meter. Excess output in one hour cannot complete a missed command in another. Both settings drew down terminal inventory by more than 34 percentage points. Neither run demonstrates sustainable service with preserved reserves. [Original numerical receipt](measured/result.json) · [Corrected numerical receipt](input_power_measured/result.json)

The registered native D15 reference separately delivered 800.00 of 800.00 kWh and recorded 859.13 kWh AC charge on its one-day, 15-minute schedule, with 890.01 kWh usable energy. Its delivered and charge measures use AC kWh. The native service schedule, energy rating, duration, operating controls and terminal telemetry differ from this annual PySAM run. These measurements establish the two meter boundaries and leave a numerical native-versus-PySAM advantage unverified. [Original native D15 evidence](../../../native_models/central/records/D15.json)

## Reproduction

The original protocol was committed at `f80a59876af419d820042ae5cf09a149089f6f5b` before its first run. The input-power diagnostic was committed at `ec668a1dc670582bb2b1c1abe3bc1636c2e30e15` before its first run. On Windows x64 with Python 3.14.3, the runners fetch the hash-pinned public wheel and example into temporary storage. The simulation runs offline. Fresh output directories preserve previous receipts.

```text
python -B run.py --output PATH_TO_NEW_ORIGINAL_OUTPUT
python -B input_power.py --output PATH_TO_NEW_INPUT_POWER_OUTPUT
python -B check.py
```

The last command independently reconstructs energy, command deficits and terminal inventory from both stored compressed CSVs. Each row contains one hour of generation, requested and realized AC power, ending SOC and ending charge. [Original hourly data](measured/hourly.csv.gz) · [Corrected hourly data](input_power_measured/hourly.csv.gz)
