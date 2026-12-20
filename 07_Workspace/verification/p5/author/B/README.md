# P5 set B

This is an independently written synthetic instrument and service test. The custodian supplies 64 ASCII hex digits and one LF in entropy.hex. Python 3.14 and its standard library suffice.

```
python -I -B author.py --entropy entropy.hex --groups 96 --out .
python -I -B validate.py . --groups 96
```

For the public pilot use a different entropy file and 16 groups per domain. Only input.json is learner-visible. Keep key.json, service.json and assessment entropy separate through retirement. Every group uses separate random streams for the source pair and polarity, calibration for each stage, observations and costs. Two clusters with local rings and cross-cluster hubs produce P4-compatible graphs. Calibrate each stage on twelve balanced examples and validate with four fresh balanced examples. Four new three-graph observations and their reversals give eight decisions. Two pairs reverse the selector alone and two reverse both banks. Each reversal changes the world. The loss table is indexed by world and action. World order is shuffled independently of the permitted actions.

| Domain | Primary loss per decision | Feasibility checks |
| --- | --- | --- |
| D06 | Kilograms CO2e per cubic metre, rounded up from binder, aggregate, water and transport emissions in grams | Batch mass, blend ratio, stock, strength, durability and price |
| D18 | Kilograms of sealed resupply packages per simulated crew-day for two stores | Minimum reserve after demand, quality, energy and mass |
| D20 | Passenger-weighted minutes per trip, using baseline delay plus cycle time divided by assigned buses | Service on both routes, vehicle capacity, priority delay, emissions and zero spill |
| D28 | Larger nearest-rank p99 latency of two classes of 100 requests in milliseconds. Each uncovered working-set slot slows one request per class | Network reserve, no losses, cache slots, energy and jitter |

The validator recomputes losses, constraints, orientations, identities, fit uniqueness and separation of graph lineages. The simulations test composition and choice under fixed equations. They provide no operational or field validation.
