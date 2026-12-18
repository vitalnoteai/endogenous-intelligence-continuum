# Executed peak-evidence reanalysis

This report reanalyzes native files already produced by the research. It performs no additional experiment and creates no commercial-product result.

## D03: sustained source-model capacity

| Method | Highest tested sustained service | First higher failed offered load | Result |
|---|---:|---:|---|
| native_beam | 24.000000 MW | 27.200000 MW | Observed tie; 24 MW bound conditional on declared model |
| direct_original | 24.000000 MW | 27.200000 MW | Observed tie; 24 MW bound conditional on declared model |
| exact_revision | 24.000000 MW | 27.200000 MW | Observed tie; 24 MW bound conditional on declared model |

Each method completed the 24 MW case over 72 one-hour intervals, supplying 1,728 MWh and ending with the original 28 MWh reserve. The 27.2 MW case was not fully served. The 37.4 MW case was not fully served and depleted reserve. Those higher offered loads are not sustainable completed throughput.

The public CAPACITY_ASSUMPTIONS.json records the author-reported conservation identity: served energy + idle energy + charge loss = available source energy + starting reserve − ending reserve. Conditional on that identity, nonnegative losses, at most 24 MW source and no net reserve depletion, sustained average service cannot exceed 24 MW. The released records show all three methods at that bound. Strict capacity superiority is impossible under these stated fixed-resource assumptions. Original simulator source remains author-held; its implementation is not independently verified by this public reanalysis.

This is an authored single-bus component model. It supplies no result for EcoStruxure Microgrid Advisor or for physical voltage/frequency performance.

## D13: static grid component snapshots

| Architecture | Offered load at 2× | Actually served at 2× | Highest tested no-shed snapshot |
|---|---:|---:|---:|
| BCSO_selected | 1276.000000 GW | 973.868865 GW | 957.000000 GW |
| authored_matched_reference | 1276.000000 GW | 974.085054 GW | 957.000000 GW |

All ten cases retain identical recorded cold/matrix-reset physical outputs and carry passing LP primal-check records. Public reanalysis checks those released values and flags; it does not reconstruct or reexecute the excluded grid simulator. The duration parameter is not an observed trajectory duration. No sustained peak, terminal storage or Siemens whole-product claim follows.

## All-domain gate

The 30-domain register names 31 comparator targets. 0 meet the whole-product peak evidence contract. Status: **ALL_DOMAIN_PEAK_SUPERIORITY_NOT_ESTABLISHED**.

The JSON report retains individual failed gates, native provenance, trace summaries and all 22 model-derived receipts. Two excluded original simulator hashes remain explicitly author-held provenance. Publicly available files are verified separately. Fixture-based software tests are stored separately and never counted as experimental evidence.
