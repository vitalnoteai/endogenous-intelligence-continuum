# Exact microgrid revision: executed results

The revision closes the measured model-construction overhead with persistent HiGHS reuse and a proved analytic certificate for eligible full-reserve states. On eight new stochastic seeds it retained the original exact controller's realized objective and service outcomes to numerical precision while reducing mean process CPU by **68.60%**. At the common 24 MW sustained physical capacity, all controllers supplied the same demand and retained all reserve; the revision required less decision CPU. At extreme critical overload the revision retained the exact controller's quality but did not reduce its CPU.

All eight stochastic cases and four 72-hour sustained cases completed with no failures. Source and protocol hashes remained unchanged after their freeze. Protocol SHA-256: `6848b4dca0f7eca3e6a59f451e7763931120a57b05bbb5588a7e5aff2f42ad02`. The freeze preceded case execution.

## Fresh stochastic comparison

Means per 36-hour realization:

| Metric | Source beam | Original direct HiGHS | Revised exact controller |
|---|---:|---:|---:|
| Composite stage-penalty sum | 10.347658791 | 10.342395219 | 10.342395219 |
| Critical unserved energy, MWh | 1.294401837 | 1.294401837 | 1.294401837 |
| Routine unserved energy, MWh | 49.854564292 | 49.048379649 | 49.048379649 |
| Decision process CPU, seconds | 0.092059 | 0.232381 | 0.072958 |
| Decision wall time, seconds | 0.092145 | 0.232695 | 0.073000 |
| Final reserve, MWh | 28.000000 | 28.000000 | 28.000000 |

Relative to the original exact implementation, the paired CPU reduction was 0.159422078 seconds (95% seed bootstrap interval 0.137668086 to 0.187027249). Every seed used less CPU. Realized quality differences were at roundoff scale. The revision is an implementation improvement to the same five-hour optimal-control model.

Relative to the source beam, mean CPU fell 20.75%, but the paired reduction interval was −0.005075450 to 0.041030453 seconds; two seeds used more CPU. Routine unserved energy fell 0.806184643 MWh, or 1.617% (0.183616755 to 1.513517208 MWh). Composite penalty fell only 0.005263572 points, or 0.0509%, with interval −0.017271319 to 0.023393779; one seed favored the source, four favored the revision and three tied numerically. These intervals do not support a robust all-metric superiority claim over the beam controller.

Among the 288 revised decisions, 176 used the analytic certificate. Mean model-build/preparation time was 0.0500 ms, bound-update time 0.0160 ms, solver invocation time 1.8691 ms, and full controller call 2.0015 ms. Whole-case CPU also includes the shared trajectory accounting. All setup and solver costs during a case were counted; independent validation after the timed run was excluded equally from the method timing.

## Sustained capacity and overload

All cases used the same 24 MW source, 28 MWh initial reserve, 7 MW discharge, 4.5 MW charging limit and 90% charging efficiency. Only demand changed. Five-hour forecasts disclosed constant nominal demand equally. Full service required critical and routine shortfalls at most 1e-6 MWh over the complete case and final reserve depletion no greater than 1e-6 MWh. Conservation residuals also had to be at most 1e-6.

| Offered MW | Controller | Critical unserved MWh | Routine unserved MWh | Final reserve MWh | Decision CPU seconds | Full-service capacity guard |
|---|---|---:|---:|---:|---:|---|
| 20.4 | native_beam | 0.000000 | 0.000000 | 28.000000 | 0.242500 | pass |
| 20.4 | direct_original | 0.000000 | 0.000000 | 28.000000 | 0.539078 | pass |
| 20.4 | exact_revision | 0.000000 | 0.000000 | 28.000000 | 0.005874 | pass |
| 24.0 | native_beam | 0.000000 | 0.000000 | 28.000000 | 0.183342 | pass |
| 24.0 | direct_original | 0.000000 | 0.000000 | 28.000000 | 0.500372 | pass |
| 24.0 | exact_revision | 0.000000 | 0.000000 | 28.000000 | 0.006296 | pass |
| 27.2 | native_beam | 0.000000 | 230.400000 | 28.000000 | 0.210621 | fail |
| 27.2 | direct_original | 0.000000 | 230.400000 | 28.000000 | 0.344730 | fail |
| 27.2 | exact_revision | 0.000000 | 230.400000 | 28.000000 | 0.003839 | fail |
| 37.4 | native_beam | 112.576650 | 871.200000 | 4.221187 | 0.113895 | fail |
| 37.4 | direct_original | 110.041896 | 871.200000 | 7.011853 | 0.954663 | fail |
| 37.4 | exact_revision | 110.041896 | 871.200000 | 7.011853 | 0.978082 | fail |

The maximum tested sustainable, fully served load was **24 MW for all three methods**. Each delivered 1,728 MWh across 72 simulated hours and finished with 28 MWh reserve. This reaches the model's conservation-based sustained supply ceiling. No controller can supply a greater indefinite average load from those assets without another energy source or net reserve depletion.

At the 24 MW point, revised decision CPU was 0.006296 seconds versus 0.500372 for the original exact controller and 0.183342 for source beam, reductions of 98.74% and 96.57%. This is computation for a simulated 72-step constant-load trajectory. Physical capacity and service were tied. It is not a measurement of a commercial microgrid system, electrical hardware response or a universal CPU speedup.

At 27.2 MW offered demand, all controllers delivered the physical 24 MW while shedding routine demand. At 37.4 MW offered demand, the exact controllers had a 5.046% lower composite penalty and approximately 2.252% less critical unserved energy than source beam, preserving more reserve, but used more CPU. The revision took 0.978082 seconds versus 0.954663 for the original exact controller, about 2.45% more, and 0.113895 for source beam. Both high-load cases failed the declared full-service capacity criterion. The extreme overload result is retained as a counterexample to universal runtime superiority.

These deterministic points have no statistical confidence intervals. They are distinct operating conditions, not independent field samples. The stochastic confidence intervals use the eight seed clusters, never the 36 hourly observations as independent trials.

## Model preservation and verification

The full burden dynamics and all source constraints remain present. The implementation changes model reuse and invokes a mathematically proved shortcut only when its conditions hold. The proof and exact contract are in [METHOD.md](METHOD.md). Forty-two development states matched original exact objectives within 3.56e-14 before freeze.

Every revised realized trajectory was independently replayed through actual PyPSA using fixed actions. Across all twelve cases the maximum state error was 4.441e-14. Prespecified optimum spot checks against a separately rebuilt original exact model differed by at most 2.021e-14. All native resource checks passed. Every unfavorable case, tie, solver receipt and code hash is retained.

The coefficients still describe the author's synthetic single-bus model. These executions do not establish voltage/frequency stability, equipment degradation, field reliability or superiority over Schneider Electric or another commercial controller. Public PyPSA/HiGHS were actually executed, and the implementation improvement is measurable within that stated scope.

## Article-ready wording

“To reduce control overhead, I integrated a persistent optimization model with an analytically verified decision rule. Across eight newly frozen microgrid simulations, the revised implementation preserved the original exact controller’s operating outcomes while reducing mean CPU use by 68.6%. In a separate 72-hour full-capacity test, all compared controllers sustained the same 24 MW load without drawing down reserve; the revision reduced decision CPU by 98.7% relative to the original exact implementation. Extreme overload exposed a remaining tradeoff: the exact controllers reduced critical-service shortfall but required more computation than the original beam search. These findings apply to the tested computational model.”

## Public files and reproduction scope

The public subset includes [summary.json](summary.json), [protocol.json](protocol.json), [seal.json](seal.json) and the method derivation. Its per-seed and per-load CSV tables support the public arithmetic reproduction command. The owner's private execution bundle retains all raw actions, states, inputs, solver receipts, source snapshots, the revised controller and the complete replay runner.

Public recalculation checks the stored results and their arithmetic. It does not execute the omitted proprietary model or establish field replication. The full replay uses the frozen Python/PyPSA/HiGHS environment and creates a new output directory, preserving the completed evidence.
