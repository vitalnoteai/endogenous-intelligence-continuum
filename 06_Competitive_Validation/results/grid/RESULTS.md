# Accepted revision: native matrix reuse with deterministic solver reset

**The revised dispatch implementation reduced local full-dispatch CPU time by 13.84% while producing exactly the same solution vectors and objective values as cold HiGHS in every held-out comparison.** All 768 main paired dispatches and all ten separately frozen high-demand cases passed the physical and LP constraints checks.

This is a completed optimization of the archived D13 dispatch implementation. It establishes a computational improvement on unchanged source equations and equipment. It does not establish a new grid capacity, a production deployment result, or superiority over a commercial grid-management platform.

## The engineering change

The original dispatcher solves the same matrix three times while updating the nodal balance RHS for successive flow-loss estimates. Rebuilding the native LP each time repeats matrix conversion and model construction.

The first experimental revision retained both the matrix and simplex basis. That reduced CPU time, but different equally optimal second-iteration solutions changed the next physical loss estimate in six cases. Its unfavorable outcome remains in [rejected_basis_reuse_summary.json](rejected_basis_reuse_summary.json). A subsequent exact-result cache preserved every output but produced no cache hits and increased CPU by 14.51%; its outcome remains in [rejected_exact_cache_summary.json](rejected_exact_cache_summary.json).

This revision retains **only the native model matrix**. After updating the equality row bounds, it calls the upstream HiGHS `clearSolver()` API. The basis and other solver state are discarded before the next solve. The program checks that the native basis is invalid after the reset. Thus each LP starts with cold solver state while avoiding repeated matrix construction.

Content hashes cover the objective, both constraint matrices, inequality bounds and variable bounds on every call. Any changed invariant forces a rebuild. Only equality RHS values can use the existing native matrix. Each dispatch creates a fresh adapter, so no cross-scenario state or solution is reused.

The archived grid source remains byte-for-byte identical to the source supplied by the parent study. No public or private Gurobi benchmark result was used.

## Verification design

Four small independent cache tests passed, including in-place mutations of every invariant category. Then **42 development cases** passed the complete physical-equivalence gate: two seeds across both designs and eight scenarios, plus ten high-demand cases. No implementation settings were changed in response to a held-out outcome.

The subsequent frozen main panel used seeds **884301–884316**, both archived designs, and eight source scenarios per seed, giving **256 distinct cases**. Three balanced-order timing repetitions produced **768 paired comparisons**. Both arms used public upstream **HiGHS 1.16.1**, simplex, one thread, a six-second per-LP limit, and identical feasibility settings. Complete-dispatch process CPU includes source preparation, content checks, solving, physical-output calculation and the same recording instrumentation in both arms.

Protocol SHA256: `153236a4a34169cf6a871580adc17e2ba31df4ea4b3cf4b9c3591e7f34d5b048`.

## Held-out computational results

| Measurement | Cold model construction | Matrix reuse with solver reset |
|---|---:|---:|
| Main dispatch executions | 768 | 768 |
| LP solve calls | 2,304 | 2,304 |
| Native model constructions | 2,304 | 768 |
| Explicit solver-state resets | 0 | 1,536 |
| Retained simplex-basis uses | 0 | 0 |
| Total simplex iterations | 145,581 | 145,581 |
| Total full-dispatch process CPU | 13.0864 s | 11.2754 s |
| Total full-dispatch wall time | 13.1359 s | 11.3020 s |

Native model constructions fell **66.67%**. Process CPU fell **13.84%**, with a **95% seed-cluster bootstrap interval of 10.22%–17.35%**. The bootstrap resampled the 16 seeds, preserving all scenarios and timing repeats within each seed. Timing remains a diagnostic measurement on this local, instrumented workload.

All **768 of 768** paired comparisons passed. Maximum observed solution-vector difference was **0.0** and maximum relative objective difference was **0.0**. The maximum independent full-LP constraint residual was **5.70 × 10⁻¹²**, below the frozen `1e-5` feasibility gate. Static LP content checks and reported physical outputs agreed throughout. Identical simplex iteration counts support the interpretation that the improvement removed model-construction work without changing the optimization decisions.

## High-demand and thermal-limit checks

Before evaluation, a separate ten-case panel was frozen: both designs at demand multipliers **0.75, 1.0, 1.25, 1.5 and 2.0**, with the source's **24-hour duration parameter** used in its existing battery-energy bound. No capacity, thermal, angle, generation, or storage constraint was relaxed. These cases were excluded from the main timing statistic and included in the correctness gate.

All **ten of ten** cold-versus-reuse comparisons passed. Both implementations fully served the highest no-shedding load tested, **957 GW** at 1.5 times the 638-GW nominal demand. At the 1,276-GW overload, generation and at least one protected thermal constraint saturated, and the source optimizer reported load shedding rather than exceeding its physical limits.

| Archived design | Requested demand at 2× | Served demand | Unserved demand | Generation utilization | Maximum thermal utilization |
|---|---:|---:|---:|---:|---:|
| BCSO-selected | 1,276.000 GW | 973.8689 GW | 302.1311 GW | 100% | 100% of protected limit |
| Authored matched reference | 1,276.000 GW | 974.0851 GW | 301.9149 GW | 100% | 100% of protected limit |

The protected thermal limit is the source's 95% margin on the nominal line rating. At overload, battery discharge was **5.45 GW** in each design, respecting the source's existing 24-hour energy-duration bound. The largest peak-panel primal residual was approximately **3.09 × 10⁻¹²**.

That residual measures feasibility of each linear program. The source's finite loss-update loop leaves a maximum recomputed post-loss energy-balance discrepancy of **0.001064856 GW, approximately 1.065 MW**, in the peak panel. It would be incorrect to describe the full physical balance as exact from the much smaller LP residual. Both implementation arms preserve the same source outputs.

These values describe the **highest served load in the frozen static sweep**, not a continuous 24-hour field demonstration or a globally certified maximum. The source model uses static available generation and approximate DC flow with a finite loss-update loop; it does not establish transient stability or a full chronological mission simulation. The optimization preserves both architectures' capacity results. It does not claim that the BCSO grid has a higher peak served load than the authored reference.

## Implementation and public evidence

The private execution bundle contains the new `DispatchHighs` adapter, frozen inputs, raw LP comparisons, source snapshots, independent mutation tests and integrity receipts. The archived domain simulator remains author-held under the repository's existing distribution policy.

This public subset includes [paired_dispatches.csv](paired_dispatches.csv), [peak_capacity.csv](peak_capacity.csv), [matrix_reuse_summary.json](matrix_reuse_summary.json), [protocol.json](protocol.json) and [seal.json](seal.json). Both rejected predecessor summaries remain adjacent to these files. [external_highs_agreement.json](external_highs_agreement.json) records the separate actual upstream HiGHS comparison. The public reproduction script recomputes the aggregate timing, clustered interval and capacity classifications from these stored observations; it does not claim to rerun the omitted proprietary simulator.

The accepted outcome is a local computational efficiency improvement with unchanged measured decisions. Earlier failed optimization studies are not incorporated into its successful outcome count.
