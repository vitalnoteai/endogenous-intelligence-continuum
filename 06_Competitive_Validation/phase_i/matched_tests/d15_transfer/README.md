# D15 transfer of deficit dispatch and spare-only recharge

The paired controller restored every module’s opening stock and delivered 200 kW at each of 16 scheduled intervals across all 24 native simulations. **Two protected-bypass cases remain mathematically infeasible under a separate continuous-voltage accounting check.** The 15-minute model's voltage approximation is larger than the narrowest apparent delivery margin. [Per-run results and sensitivity](summary.json)

| Arm | Qualified runs of 24 | First failure |
|---|---:|---|
| Archived controller | 0 | Exceeded 90% state of charge in all cases. Twelve also breached the selected floor. |
| Greedy recharge capped at each string’s charge debt | 12 | A shorter bypassed string crossed its discharge floor before charging opened. |
| Debt divided across remaining recharge intervals | 12 | The same early floor breach persisted. |
| Discharge allocated by sustainable string power, then paced recharge | 24 | All gates passed in the discrete native simulation. |

The native safety counter tolerates small state excursions. We applied the stated 10% to 90% limits, preserving an additional five percentage points of charge where configured, including during bypass. The 43 °C screen is the source objective’s penalty onset, used here as a stricter diagnostic criterion. All arms share four seeds, six operating settings and the source's selected eight-string configuration. Each simulated day includes the 800 kWh delivery, a separate five-hour 200 kW AC charge opportunity and continuously metered AC auxiliary loads. [First protocol](protocol.json) · [Charge probe](probe.py)

## What transferred

A series string’s weakest active module determines usable charge. The first probe accumulates actual ampere-hours removed per string and caps recharge at the remaining debt. The paced probe spreads that debt over the remaining eligible intervals. Both convert target current to AC power through the original resistance, voltage and efficiency and only curtail the available native branch offer.

The follow-up uses the remaining committed delivery slots to compute each string’s maximum constant AC output by bisection under its actual voltage curve, weakest-module capacity, reserve, current and branch limits. It apportions the fixed delivery in proportion to those capabilities. It then uses the same paced repayment. The unmodified native transition applies all power commands and updates module states and heat. The first outcomes informed this follow-up, which was preregistered separately. [Redistribution protocol](redistribution.json) · [Dispatch probe](redistribute.py)

The tightest protected bypass reached SOC 0.1500463 against 0.15 required. Maximum simulated temperature was 40.0415 °C. The paired controller imported 903.53–909.80 kWh including auxiliaries. Its peak combined import stayed below 182.86 kW. The first two controllers could reach 200.90 kW including auxiliaries because the native 200 kW offer covers charging alone. All energy inputs, converter losses, resistive heat and auxiliary use are itemized. [Initial runs](runs.json.gz) · [Follow-up runs](redistributed.json.gz)

## Voltage integration limits

For a string carrying cumulative discharge Q in ampere-hours, the source’s open-circuit voltage is affine, V₀ − kQ. A 15-minute interval of discharge ΔQ priced at its opening voltage credits k(ΔQ)²/2 more watt-hours than the integral. Charging has a corresponding energy discrepancy. The independent ledger explicitly accounts for 2.163–2.202 kWh of this numerical term per paired-controller cycle. Maximum absolute reconciliation error across all 9,216 steps was below 4 × 10⁻¹³ kWh after accounting for it.

For the four-hour window, let R be series resistance, η combined conversion efficiency, and Q the smaller of the admissible charge and the maximizing current integral. The integral-based deliverable-energy upper bound in kWh is η[V₀Q − (k/2 + R/4)Q²]/1000 per string, capped by the port. The resistive term uses the minimum possible squared-current integral for the given charge. The native discrete bound gains ηkQ²/(2 × 16 × 1000) before clipping. Both bounds allow optimistic current allocation.

The additional integral-based sensitivity was derived **after** seeing the discrete results. At the protected-bypass seeds 20261105 and 641502 the upper bounds are 798.884738 and 799.952067 kWh. If conversion efficiency alone changes, the common path efficiency must rise by at least 0.13960% and 0.00599% in relative terms, respectively. These are necessary lower bounds. Remaining voltage, thermal and scheduling constraints still apply. The exercise covers a single modeled day. Hardware performance, repeated-cycle stability and commercial superiority remain unverified.

## Reproduction

The initial and follow-up protocols were committed before their respective runs at `ff8c48269907ec28197f81d15c41507154665e9f` and `ff2b9b2b1299ceaf01fd193fa91afe09ba63b8d8`. Run `python -B check.py` here using the standard library to validate the receipts. The checker reconstructs each module’s thermal and charge trajectory, AC offers, DC terminal power, converter losses, chemical stock and current bounds. Regeneration uses the original owner bundle and the Windows environment specified in the protocol.

```powershell
python -B probe.py 'C:\path\Thirty_System_Source_Archives(2).zip' --output "$env:TEMP\d15-charge.json.gz"
python -B redistribute.py 'C:\path\Thirty_System_Source_Archives(2).zip' --output "$env:TEMP\d15-allocation.json.gz"
python -B check.py --runs "$env:TEMP\d15-charge.json.gz" --followup "$env:TEMP\d15-allocation.json.gz"
```
