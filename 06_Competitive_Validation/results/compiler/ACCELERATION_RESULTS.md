# G5 compiler acceleration: completed validation

**Result:** the optimized implementation reproduced the complete scientific outputs in all 192 paired searches across 16 new seeds and four profile families. The compiler-enabled arm required **16.78% less measured search CPU time**, with identical candidate histories, fitted predictions, selected configurations and held-out trajectories.

## Measured search cost

| Search arm | Paired searches | Original CPU seconds | Optimized CPU seconds | CPU reduction | Speedup | Seed-cluster bootstrap 95% interval for speedup |
|---|---:|---:|---:|---:|---:|---:|
| Compiler, 32 evaluations | 64 | 44.213264 | 36.794985 | 16.78% | 1.202× | 1.154–1.250× |
| Control, 32 evaluations | 64 | 31.211882 | 28.229613 | 9.55% | 1.106× | 1.069–1.141× |
| Control, 64 evaluations | 64 | 61.471489 | 56.516480 | 8.06% | 1.088× | 1.056–1.120× |

CPU totals are search-execution measurements. They do not include validation-time serialization, equality hashing or bootstrap analysis. The run used one shared host and alternating original/optimized order, so these are environment-specific paired measurements.

## What changed

One-step queue and burden probes were previously calculated for all 48 steps even though only the final six entered the persistence features. Earlier probes did not feed any subsequent state. Computing them only when consumed reduced each probe count from **12,743,808 to 1,592,976**, an **87.5% reduction**, across the compiler-enabled validation searches. All reserve and repair balance updates were retained.

Candidate-invariant arrays and target-column checks were also moved outside repeated loops. Stack arrays were built once per relevant group. Catalogue membership and temporary prediction-vector construction were simplified. The shared improvements were applied to both control arms as well, as reflected in their measured CPU reductions.

## Equality and provenance

Canonical equality included complete search histories, every candidate training record, feature vectors, surrogate predictions, diagnoses, budgets, selected configurations and evaluation on withheld forcing stream 202. Only measured timing and the two explicitly reduced executed-probe counters were excluded. No approximate tolerance was used for equality. Every pair matched.

The source and protocol were sealed before seeds 73001–73016 were executed. The 16 seeds were the resampling units, with their four families kept together in each of 20,000 bootstrap replicates. The nine original instrument tests passed. Original and optimized source trees, source hashes, protocol, patch, per-candidate hashes and paired timing records are retained.

## Interpretation

This is a demonstrated implementation improvement: the same G5 searches and outputs required less CPU time. It does not alter the original study's scientific effect estimate, qualification threshold or generalization limits. It also does not constitute a benchmark against a named commercial product. An additional-search arm using the saved computation would be a separate experiment.

## Public and private evidence

This public subset contains `ACCELERATION_PROTOCOL.json`, `ACCELERATION_SEAL.json`, `instrument_test_result.json`, and the completed `validation/summary.json` and `validation/paired_timings.csv`. The source trees, implementation patch, complete per-candidate equality records and replay runner remain in the owner's private execution package under the existing source-distribution policy. Frozen source hashes document what ran; public arithmetic does not regenerate the omitted source execution.
