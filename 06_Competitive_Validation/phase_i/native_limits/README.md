# Numerical limits in the historical implementations

The source audit recovers **one configuration-specific numerical rule or resource assumption for each of 30 systems**. The frozen values describe the historical model behavior. Seven predicates or variable bounds and six clamps constrain a native calculation. Five further limits define finite scheduler pools. Five thresholds classify an observation or activate a branch, four budgets allocate resources, two quantities specify installed resources, and one headcount enters a cost calculation. The original hardware and field evidence needed to validate each is recorded per domain. Competitive margins remain undetermined for all 30.

| Domain | Numerical witness | Scope of the verified operation |
|---|---|---|
| D01 | 6 actions | Policy refuses further actions at exhaustion |
| D02 | 4 requests/hour | Nominal service reserve rate, also stock-limited |
| D03 | 7 MWh/hour | Nominal microgrid reserve rate, also stock-limited |
| D04 | 35 m³/hour | Nominal distribution reserve rate, also stock-limited |
| D05 | 500 × 10⁸ m³ | Base storage ceiling before additions, with surplus spilled |
| D06 | Target + 3 MPa | Historical recipe strength screen, alongside physical eligibility |
| D07 | 122 ward beds | Available beds capped by staffing and ward size |
| D08 | 3 offload slots | First modeled destination only |
| D09 | 1.4 review-work units per region-day | Administrative backlog depletion with zero floor |
| D10 | 4 courier slots | Synthetic order scheduling pool |
| D11 | 32 productive hours/FTE-week | 192 nurse-hours at six FTE and unit capacity multiplier |
| D12 | 2 rooms/center | Fixed room booking lists |
| D13 | 10 GW | Individual directional intertie variable upper bound |
| D14 | 325 kW | UPS discharge, subject to shortfall and available energy |
| D15 | 0.10 state-of-charge fraction | Numerical violation below 0.098 after tolerance |
| D16 | 6 EUV tools | 33,120 nominal wafer-passes/day at the assumed per-tool rate |
| D17 | 2 station instances per stage | Scheduler ready-time pool |
| D18 | 6.1 kW | Nominal electrical power budget before base load |
| D19 | 2 maintenance bays per site | Baseline bay-occupancy exclusion |
| D20 | 4 lanes per edge | Widening candidate filter before separate budget check |
| D21 | 265 dispatch starts/day | Crew-start ceiling with trainset availability |
| D22 | Reserve state > 0.15 | Activation condition within the stressed branch |
| D23 | 95 TEU per packet | Default proposal cap, subject to need and excess |
| D24 | 15 mg/L | One conjunct in the modeled hourly TSS check |
| D25 | 175,000 m³ | Default seasonal well stock before withdrawals |
| D26 | 140 paid people | Passive cost basis at $62 per paid person-hour |
| D27 | 768 normalized capacity-km | Regional corridor allocation before adjustments |
| D28 | 150 L at 3 L/hour | Time condition holds through hour 50 inclusive |
| D29 | 100 native service units per available node | Ordinary demand coverage with no incidents |
| D30 | 0 cents | Lower bound for each post-netting account balance |

## How to read the evidence

[results.json](results.json) records each member path, archived source digest, one-based lines, zero-based UTF-8 byte columns, exact source-line byte hashes and the operation tested. The inspector verifies the owner ZIP, registered child archive and source kernel before locating the declared quantity and the expression that uses it. Further witnesses cover linked definitions or control flow. Full source remains with the owner. The [historical source inventory](../source_inventory/inventory.json) provides the independent root mappings.

The evaluator translates an allowlist of comparisons, arithmetic, ranges, extrema and interval bounds. It substitutes explicit synthetic inputs for indicated subexpressions and never imports the historical modules. In the resulting scalar expressions, `n` denotes the identified native quantity and `x` the synthetic input. Inputs and outputs carry a separate interpretation per test, since a true predicate can mean refusal, qualification or a numerical warning. The controls isolate single conditions, including zero-based pool-index membership. They establish the behavior of those expressions given the specified inputs. Whole-run path coverage, contention, sustainable service rate, field equivalence and actual hardware qualification require additional evidence.

The 106 synthetic input checks include the 1e-8 reserve rate tolerance and both D06 strength targets. A separate D16 objective term yields 0, 0.025 and 0.05 score units at 0, 100,000 and 200,000 backlog wafers. This distinguishes a continuous penalty from a rejection condition. The checker also rejects changed quantities, units, classifications and unsupported claims of external validation. [Case definitions and remaining field evidence](rules.py)

Two public rules apply to distinct facility scopes. D05 uses annual Nile storage volume. The Lake Mead operating decision used a specific dated forecast of water elevation. D24 computes an hourly model flag. Blue Plains requires monthly TSS averages from daily composite sampling and has a 6.1 mg/L ceiling. The different time windows, site configuration and units or sampling basis prevent transferring those decisions to the native probes. [Official observations and operating-rule checks](../field_anchors/README.md)

## Reproduction

The default command uses repository-relative files and verifies all synthetic arithmetic, classifications, public source-map references, the field anchors and the canonical receipt digest. Python 3.11 or later is required for the optional full source pass.

```powershell
python -B 06_Competitive_Validation/phase_i/native_limits/check.py
python -B 06_Competitive_Validation/phase_i/native_limits/check.py --archive <owner-zip-path>
```

The explicit archive command also locates and hashes the original source bytes, reconstructs the limited numeric expressions and compares the resulting receipt exactly. The registered owner ZIP has SHA-256 `74b1c9c19e1a2265e4ca54453982bb721131d1413297cdd6d581332a8c2890f3`. The canonical receipt SHA-256 is `f10f47498ecb9178dc6de7f971b21bb5436a82aa1a53a8741b4f6422875922f5`.
