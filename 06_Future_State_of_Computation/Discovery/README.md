# Recovering a missing balance from observations

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

**Question.** Can the controller construct the inverse operation when no finished balance equation or inverse is registered? In the earlier maintenance trial an engineer supplied an inventory adapter. This extension withholds its coefficients and its inverse. It tests identification within a specified model class.

## Design

The simulator adds and removes indivisible units. Its measurements have supplied roles for opening capacity, replenishment, demand and closing capacity. The demand is always satisfied because opening stock exceeds the draw. For each of 40 panels, eight observations link a random opening balance to equal additions and removals from one through eight. The candidate generator searches 27 signed linear rules using three coefficients from {−1, 0, 1}. There is no intercept. Only three candidates survive in each panel.

An equal addition and removal costs one unit to observe. Adding four and removing one costs two. Adding one and removing four costs three. S10 is asked to distinguish the three law identities. At budget one no probe separates them. At budget three the chosen experiment starts at 20 and predicts 17, 20 or 23. The observed 23 identifies the rule. The engine takes no observations from the held-out cases for selection.

For an identity Σ cᵢxᵢ = 0 and nonzero cⱼ, the adapter generator constructs xⱼ = −Σᵢ≠ⱼ cᵢxᵢ / cⱼ. The compiler receives the resulting providers along with three available raw channels, their known scale decoders and a target. It must select and order the providers. Each panel tests four masked roles with three sensor encodings and 25 new states per combination. Held-out openings range from 40 to 80, above the training range 12 to 32. Scale conversion is exact by construction. The same balance governs all three encodings. These are representation changes, not three independent physical domains.

## Recorded predictions

| Hidden role | Cases | Passive minimum-norm fit | Same probe plus least squares | Compiled signed rule |
|---|---:|---:|---:|---:|
| Opening | 3,000 | 211 | 3,000 | 3,000 |
| Replenishment | 3,000 | 0 | 3,000 | 3,000 |
| Demand | 3,000 | 0 | 3,000 | 3,000 |
| Closing | 3,000 | 219 | 3,000 | 3,000 |
| Total | 12,000 | 430 | 12,000 | 12,000 |

A result counts if absolute error is below 10⁻⁸. For least squares a missing variable with fitted coefficient magnitude below 10⁻⁹ is unresolved and receives no credit. All methods have the same role assignments and scale information. The passive fit cannot separate opposing influences. The two active methods have the same information and tie on prediction. The intervention identifies the missing relationship. These counts describe exact constructed cases sharing a single generating law.

The system compiled 12 role and scale combinations and reused them on 468 subsequent requests. Hiding both addition and demand left only their difference identifiable. The compiler returned no plan on all 120 such requests. This is a check on underdetermination, not a learned uncertainty estimate.

## Implementation and verification

The native run used BCSO records 0049, 0056 and 0052 as typed roles, UBSRL S10 for probe selection, and the native obligation compiler and executor. The surrounding code supplies the hypothesis family, probes, inverse construction, decoders, reuse key and test process. Native and reference runs used the same seed, simulator and hypothesis generator. The reference path replaces S10 and the proprietary compiler with a direct separating-test check and arithmetic implementation.

Run the following in a writable copy of this directory using Python 3.12 and NumPy.

~~~sh
python transfer.py
python -c "from pathlib import Path as P; assert P('reference.csv').read_bytes() == P('native.csv').read_bytes()"
~~~

[Recorded predictions](native.csv) · [Experiment source](transfer.py) · [Series](../README.md)

The --native option additionally requires the private engine. The reference comparison is a software cross-check. It does not constitute independent field replication.
