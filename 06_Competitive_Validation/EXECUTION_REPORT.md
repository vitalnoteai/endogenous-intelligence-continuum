# Engineering execution and peak-capacity evaluation

**Research attribution:** Cody B. Burgamy MSN, M.Sc., RN, NREMT-P
**Evaluation date:** December 10, 2026
**Original repository:** `9c0fbe073ce3776a873c9656208eeb924b6a8042`

## Subsequent construction and data correction

New construction results are recorded in [the construction supplement](construction/README.md). The original crop evaluation also has an [additive weather-coverage correction](results/crop/PHASE2_WEATHER_COVERAGE_ERRATUM.md): its 2002 rainfall season wraps to 1979 after May 31. Complete-coverage reanalysis uses the seven unchanged 1995–2001 cases per soil and still finds a loss to the strongest tuned reference. The eight-year figures below remain archived executed-input aggregates, not eight complete observed growing seasons.

## Outcome

The research sources were recovered, executable components were tested across all thirty domains, public quantitative references were assembled for every atlas category, and targeted engineering revisions were executed on newly frozen evaluations. The work produced real implementation improvements and an agricultural transfer repair. It also identified capacity ties, performance losses and component limits that prevent an all-system commercial-superiority conclusion.

The completed evidence does **not** establish that all thirty systems beat current industry leaders at peak operating capacity. That claim remains an open engineering target. It is not inferred from larger percentages measured against different starting points, from static simulations described as sustained operation, or from future proposed changes.

The original manuscript, supplement, atlas and archived data remain unchanged. This addition records new work separately, including unsuccessful approaches.

## What was executed

| Area | Completed work | Supported conclusion |
|---|---|---|
| Thirty-domain source execution | Bounded native kernel execution in all 30 domains; 489 original Python files checked unchanged | Source components execute in this environment; this is not a full-scale or commercial qualification |
| Recursive agricultural development | Two frozen studies, 15,516 simulator executions, 8,640 final candidate evaluations | Retention and search performance depend on starting design, proposal method and environmental model |
| Bounded program construction | 960 attempts; 672 executable procedures; 86,016 external input evaluations | Retention helps the enumerator; the stronger compositional constructor ties its frozen-library control |
| Compiler implementation | 192 paired searches across 16 new seeds and four profiles | Complete scientific outputs preserved; compiler-enabled search CPU reduced 16.78% |
| Grid dispatch | 768 accepted paired runs on 256 distinct cases, plus 10 high-demand snapshots | 13.84% less CPU with identical recorded solutions; no physical-capacity increase |
| Microgrid control | Eight fresh stochastic cases and four 72-hour load cases; actual PyPSA/HiGHS replay | 68.60% lower mean CPU than the earlier exact implementation; common sustained capacity tied at 24 MW |
| Agricultural model transfer | Official FAO AquaCrop: 900 calibration runs and 120 final runs | Irrigation repair improves its own transferred rule by 81.95%; strongest tuned reference remains slightly better |
| Battery revision | 1,440 matched cases, 1,440 peak probes, 144 sensitivity cases; six original-source reproductions | Normal modeled efficiency improves, but component limits and fault cases prevent a general promotion |

These counts have different experimental units and are not pooled into a single sample size or success rate. Repeated timing, weather years, development lineages, deterministic load points and hardware-model scenarios serve different purposes.

## Peak operating capacity was made explicit

The target is sustained, qualified useful output at the competitor's strongest applicable operating point. The evidence contract records workload, exact system build, resources, information available to each arm, duration, service quality, cost, reserve accounting and uncertainty. A product's offered load or daily transaction total does not supply a measured peak rate.

The thirty-domain contract register maps 31 named comparison targets separately from the 38 public reference records. Several references describe the same product, a field intervention, a clinical study or an operational system. They are not counted as 38 executed competitors. The product comparisons remain unexecuted or unmatched unless actual product identity and native outcomes are available.

The executable evidence checker recomputes qualified throughput from chronological observations, checks input and resource manifests, verifies file hashes, and rejects depleted reserves, growing queues, changed protocols and missing versions. A finite load sweep provides an interval between a successful load and a higher failed load. It does not, by itself, locate an exact continuous maximum. The checker keeps strict metric ceilings visible; a system cannot improve a bounded success rate beyond 100%.

These tools check evidence consistency. They do not authenticate a vendor, create experimental independence or turn an authored model into a field measurement.

## Grid dispatch: a retained computation improvement

The source grid solver rebuilt the same optimization matrix during successive flow-loss updates. The accepted revision reuses that matrix while resetting all solver state before the next solve. This removes repeated construction without preserving a basis that could select a different equally optimal dispatch.

Across sixteen fresh seeds, two archived designs, eight scenarios and three balanced timing repetitions, all 768 paired outputs matched exactly. Native model construction fell from 2,304 to 768 while the number of LP solves and simplex iterations stayed identical. Total process CPU fell from **13.0864 to 11.2754 seconds**, a **13.84% reduction** with a **95% seed-cluster interval of 10.22%–17.35%**. [Grid evidence](results/grid/RESULTS.md)

Two failed predecessors remain visible. Reusing the simplex basis changed physical outputs in six of 256 distinct cases. An exact-result cache preserved correctness but had no hits and increased CPU by 14.51%. Neither was promoted.

The separate high-demand sweep fully served **957 GW** in both archived designs. At 1,276 GW offered, the designs served approximately 973.869 and 974.085 GW while shedding the remaining demand. Those overloaded values are not fully served capacity. These are static dispatch snapshots with a duration-dependent storage bound, not a continuous grid demonstration. The largest recomputed post-loss balance discrepancy was approximately 1.065 MW; the much smaller LP residual describes a different numerical quantity.

## Microgrid: sustained capacity and an exact decision shortcut

The revised exact controller keeps the optimization model in memory and applies a proved zero-action certificate only when its conditions hold. The model, physical assets, five-hour forecast and objective remain the same. On eight fresh stochastic cases, the revision preserves the earlier exact controller's operating outcomes to numerical precision while reducing mean CPU by **68.60%**. Independent action replay through the actual PyPSA implementation recorded a maximum state difference of 4.44 × 10⁻¹⁴. [Method and results](results/microgrid/RESULTS.md)

The full-capacity test used a 24 MW source, 28 MWh reserve and unchanged charge/discharge constraints for 72 simulated hours. All three controllers supplied **24 MW continuously, totaling 1,728 MWh**, and finished with the original reserve. This reaches the common model's conservation limit. At that operating point, revised decision CPU was 0.006296 seconds versus 0.500372 for the earlier exact implementation and 0.183342 for the source beam controller. The respective computation reductions were **98.74% and 96.57%**; physical capacity tied.

Extreme overload is an explicit counterexample to an all-condition speed claim. At 37.4 MW offered, the exact methods reduced critical shortfall relative to the source beam but took more computation. The revised implementation was 2.45% slower than the earlier exact implementation in that deterministic case. All methods failed full-service qualification at that load. The test does not establish a commercial microgrid product's voltage, frequency, field reliability or peak control performance.

## Agricultural repair: external equations and a preserved loss

The irrigation-request component was transferred to the unchanged official FAO AquaCrop 7.3 model. The direct transfer consumed a finite seasonal allocation too early. The repair subtracts accessible root-zone water before requesting reserve replenishment. All arms share the same weather, crop, soil, water allocation and daily delivery limit. [Agricultural evidence](results/crop/RESULTS.md)

Three policy families received equal calibration budgets. Final evaluation used eight unused weather years and three soils, with five policies on the same 24 environments. Mean simulated dry yield rose from **5.8784 to 10.6961 t/ha**, an **81.95% increase** over the direct transfer, at the same 175 mm gross irrigation.

The strongest tuned reference achieved **10.7131 t/ha**. The repaired policy's difference was **−0.017041 t/ha**, with a 95% weather-year-cluster interval of **−0.025695 to −0.008576**. The small loss remains in the result. This is an irrigation-component evaluation; it does not test the full original pond network, disease-response system, recursive generator or Netafim commercial platform.

## Battery: a physical topology change with remaining failures

The new conditional-conversion topology puts compatible healthy branches on a direct path and uses regulated paths for incompatible or shortened branches. It preserves the 1,280-cell inventory and 250 kW system rating, explicitly accounting for shared-bus currents, contact resistance, holding-coil consumption, conversion limits and stored energy. The original simulator is separately preserved and reproduced. [Battery evidence](results/battery/RESULTS.md)

Under the original conversion-efficiency assumptions, normal round-trip efficiency improved from **88.2455% to 91.5615%**. Single-fault service at 200 kW for four hours remained complete. At normal operation, maximum sustained four-hour output increased from **216.07 to 219.46 kW** in that model. Under a single fault, however, the revised envelope was **210.49 kW**, below the retained design's **212.65 kW**. Multiple faults and combined heat/fault conditions also exposed regressions.

A conditional scenario using a published 98.5% weighted inverter efficiency as a symmetric charge/discharge proxy produced **94.0323%** round-trip efficiency, but also a **2.6488 kWh normal-duty shortfall**. The real inverter's voltage floor and support-converter current limits matter. A number above Tesla's published 93.7% four-hour specification is insufficient when service qualification fails and full-cycle loss maps remain unverified.

The peak-energy constraint is decisive: at nominal cell capacity, the inventory contains about **920.4 kWh** of ideal usable chemical energy within the retained SOC window. Even the model's upper capacity allowance stays below 928 kWh before losses. A 250 kW, four-hour duty requires **1,000 kWh AC** before any recharge. The tested revision delivered roughly **878–895 kWh**, depending on the conversion scenario. Efficiency alone cannot close that inventory deficit.

The separately documented sizing proposal doubles regulated-path current capacity using two published 50 A converters per branch. Necessary current/voltage calculations remain below 81 A even with three isolated modules at the high resistance assumption. This is an algebraic proposal, not a completed V2 performance test. It does not resolve the stored-energy deficit, thermal design, transient protection or procurement cost. No unmeasured budget pass is assigned.

## Recursive intelligence: what the fresh controls establish

The new agricultural search comparisons preserve equal proposal and simulation budgets and evaluate final configurations on unused seeds. Retention improved the original model relative to a frozen-parent ablation. Against differential evolution, results depended on the starting design and environmental model. A separately developed DE integration improved one condition and worsened others; it was not made the unconditional default. [Recursive search results](results/recursive/RESULTS.md) and [separate upgrade evaluation](results/recursive/upgrade/RESULTS.md)

In the bounded program experiment, compositional construction passed 240/240 tasks both with retention and with a frozen library. The source enumerator passed 144/240 with retention and 48/240 frozen. The experiment supports a retention effect for the enumerator, while leaving the compositional advantage unexplained by retention. These finite-grammar scores do not compare with a coding-agent leaderboard. A reporting-only evaluation field was removed from procedure admission, and evaluator work accounting was corrected to count actual executions. [Mechanism and accounting evidence](results/intelligence/README.md)

The compiler optimization is a separate implementation gain. All 192 paired searches retained their complete scientific outputs, and the compiler-enabled arm used 16.78% less search CPU. That speedup does not retrospectively change any earlier utility effect or qualification result. [Compiler evidence](results/compiler/ACCELERATION_RESULTS.md)

## Public reference coverage and commercial access

The [public comparison register](PUBLIC_BENCHMARK_COMPARISON.md) covers all thirty atlas categories. Every entry retains the original repository result, a named quantitative source, its denominator and conditions, and whether the figure is an upper bound, customer case, modeled prediction, field study or measured benchmark. Current task-specific leadership and exact deployed versions remain unverified for many entries. The register does not claim an exhaustive ranking of every product on the market.

Examples include Tesla's configuration-specific efficiency, Netafim's irrigation-method comparisons, GE Vernova's customer interruption reduction, IBM's customer cloud-cost outcomes and FICO's fraud-scoring results. These are meaningful targets with different endpoints. Their relative percentages cannot be ranked against the atlas's unrelated baseline improvements.

Actual commercial-access checks reached product authentication or license barriers for IBM, Nokia and DHI. Read-only adapters and fixture checks were implemented, but fixture success is not product execution. A genuine Gurobi evaluation ran locally; its included license prohibits publication of product benchmarks, so those numerical results are excluded from this public release. The separately published HiGHS and PyPSA experiments used actual upstream packages. No vendor outreach, account purchase or paid API execution is represented as completed.

## Reproducibility and the remaining conclusion

The public addition provides original-source hashes, frozen protocols, result tables, arithmetic reproduction, peak-evidence checks and the unfavorable cases needed to assess the findings. Full private execution evidence retains the source snapshots, new adapters, decisions and logs without redistributing restricted vendor or FAO material. The work used automated engineering assistance; local cross-review is distinct from independent institutional replication.

The completed work supports implementation efficiency improvements, a successful transfer repair, a normal battery-efficiency gain under stated assumptions, and precise identification of physical capacity limits. It does not close all thirty domains as commercial peak-capacity wins. Closing that stronger claim requires measured matches against the applicable products and resolution of the documented service, cost, model and physical constraints. This report preserves that distinction so the demonstrated accomplishments can be cited without overstating what was tested.
