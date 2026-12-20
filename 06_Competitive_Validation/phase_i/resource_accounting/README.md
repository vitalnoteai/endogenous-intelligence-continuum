# Resource accounts for the 30 original systems

The 30 native replays produced 194 domain-specific resource readings in each arm and reproduced every numeric endpoint from the registered cases. A second execution reproduced the reading files. Across the two arms, all 98 accounting checks met their declared tolerances. Each entry in the [ledger](ledger.json) gives the operating boundary, original readings, reconstructed quantities, units, residuals and the field measurements still needed to price or verify service.

| Account | Scope and result |
|---|---|
| Program state | CPython return events capture native scalars, fields and aggregates in the original source. D03 records reserve stock and dispatched and recharged energy. D12 records preparation, staff, operating-room and perfusion-machine hours. D25 records water, energy, labor and crop receipts. [Meter definitions](meters.py) · [Thirty readings](readings/) |
| Arithmetic | The 49 equations applied to each arm include cost sums, water and stock balances, rate conversions and energy accounting. Some quantities are defined by the same native representation. Agreement establishes internal consistency within that boundary. [Equations and tolerances](balances.py) |
| Source dependencies | All 194 meter bindings have a path to a native definition. In 177 cases, the analysis also identifies an opaque or runtime-dependent step. Static possible dependencies require controlled execution to establish their material effect. [Dependency index](../resource_dependencies/README.md) |
| Host electricity | A Windows energy counter for CPU package 0 advanced by **0.603542762497 Wh** across the 30 serial replay windows. These windows include startup and concurrent host activity. Adjacent background intervals are reported separately. Whole-machine electricity and deployed-system electricity require other meters. [Raw counter observations](package_energy.json) · [Sampling script](measure_energy.ps1) |
| Field costs and obligations | Each domain identifies outstanding observations such as staff time after the reporting cutoff, site energy, failed or incomplete work, initial and restored reserves, and shared capital or operating charges. Units and reporting periods vary by system. [Domain boundaries](boundaries.py) |

## Two economic controls

In the D12 six-day transplant fixture, the native accounting path charged **$81,041.10** of fixed overhead. It applied 120 days of a $246,500 annual charge. Applying six days of that rate gives $4,052.05, a **$76,989.04** difference. Changing the price of eligible variable expenses left physical completions and staff hours unchanged within each cohort. Local accounting records are required to select the billing period and the treatment of shared clinical capacity. [Frozen protocol](price_controls/protocol.json) · [Measured results](price_controls/results.json)

In D22, raising the electricity tariff from $0.16 to $0.20/kWh raised modeled cost by **$767,307.71** on 19,182,692.69 kWh. Raising the labor rate independently changed the price of 327,622.59 hours. All four cells handled 914,224 boxes. This isolates two prices on the same native work and preserves the physical resource quantities for checking against a terminal's own meters. [Eight price-control cells](price_controls/results.json)

## Reproduction

From this directory, the first two commands verify the public readings and price experiments offline. With the registered source bundle and the packages in the [native environment](../models/metered/environment.json), the next two commands re-execute the original systems. Choose a fresh output directory for native captures.

```powershell
python -B check.py
python -B price_controls/run.py
python -B capture.py run $bundle all $newReadingDirectory
python -B price_controls/run.py --bundle $bundle
```

On a Windows host exposing the same energy counter, `./measure_energy.ps1 -Bundle $bundle -Destination $newEnergyJsonFile` records a fresh physical observation. Background activity, power management and elapsed time affect the readings. The script records its own hash, the capture program hashes, the per-counter unit descriptions and counter values around each replay.
