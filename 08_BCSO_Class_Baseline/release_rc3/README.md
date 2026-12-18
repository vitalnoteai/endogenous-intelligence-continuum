# BCSO-UBSRL RC-3.0 draft release layer

Status: draft, non-normative. RC-2.2 in `../frozen_core/` is frozen and is never edited;
`tests/test_frozen_core.py` fails if a single byte changes. Everything RC-3.0 adds or corrects
lives in this folder and is merged on top of RC-2.2 by `tools/bcso_records.py` when the tools run.

## Files

| File | What it holds | Origin |
|---|---|---|
| `BCSO_classes_rc3_additions.csv` | 580 new classes, BCSO:0301 to BCSO:0880, with definition, parent, module, tier, why each is needed, its non-biological translation note and the source areas it came from | The expansion inventory (578 candidates from 12 domain walks after de-duplication and homonym splitting) plus Obligation (BCSO:0446) and Implementation failure (BCSO:0437) from the RC-2.3 proposal |
| `BCSOR_relations_rc3_additions.csv` | 25 new relations, BCSOR:101 to BCSOR:125 | 101 to 119 from RC-2.3 changes C089 to C106 (relations record authors asked for); 120 to 125 the modulation chain (binds, modulates, acts at, administered by route, transformed into, has exposure) |
| `UBSRL_predicates_rc3.csv` | The 18 predicates with RC-2.3 corrections to P002, P003, P008, P017 and P018 | `../reports/RC-2.3_CHANGE_PROPOSAL.md` |
| `class_overrides.csv` | Field changes to RC-2.2 classes (currently one: BCSO:0211 parent becomes Obligation) | RC-2.3 change C051 |
| `scope.json` | `in_scope_through_tier`: the highest tier whose records all exist and pass | Raised by the graph owner after each wave |

New modules: M20 Pharmacodynamics & Modulation, M21 Pharmacokinetics & Exposure,
M22 Signalling & Neuromodulation, M23 Cognition & Learning, M24 Biological Organization & Function,
M25 Defense, Immunity & Repair, M26 Population, Prevention & Functioning,
M27 Knowledge Generation & Learning Systems, M28 Physical, Chemical & Information Foundations.
The other new classes extend M01 to M19.

## Tiers and scope

Tier 1 (122 classes) holds the hubs other classes hang from and the modulation chain
(target, ligand, binding, efficacy, exposure, clearance, dose, response). Tier 2 (353) and
Tier 3 (105) add breadth. Parent links never point to a higher tier than the child.

`BCSO_MAX_TIER` sets which tiers are in scope for one command; its default is the value in
`scope.json`. An override that points at a new class applies only once that class is in scope.
`BCSO_RELEASE=2.2` switches the layer off and reads RC-2.2 alone; under 2.2 the checker
reports one expected difference (BCSO:0092 is no longer bound to P002, an RC-2.3 fix).

## What this layer does not do

It does not change runtime code. Classes, relations and predicate texts are vocabulary
and rules that the records and checker enforce; RT01 to RT14 use them only when code is written
that reads them. See `../reports/RC3_RUNTIME_IMPACT.md` once Tier 1 is complete.
