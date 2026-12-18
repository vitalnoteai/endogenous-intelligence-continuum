# The Future State of Computation
## Reconstructing 30 computational mechanisms

Scientific Research Series II  
Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

I asked how often a second implementation could recover a result when the workload, machine or competing method changed. The programs below were written from the study descriptions. They test individual scientific mechanisms, including when an observation becomes indispensable and when the same decision remains possible after information is lost. The original BCSO and UBSRL work informed the questions. These new runs execute separate algorithms, with no private model dependency.

All 30 fixed-input outcome tables had identical SHA-256 digests locally on Node 24 and on two GitHub-hosted Ubuntu machines using Node 22. Each run performed 21,305,602 program checks. A check can be one entry of a matrix or one inequality. These checks do not represent independent samples. We excluded timing from the digests. Different machines also acquired fresh inputs for twelve studies. A shared library version can yield identical structure on different hosts while measurements of service times vary.

### Evidence and execution

* [Programs, data and verification instructions](https://github.com/vitalnoteai/endogenous-intelligence-continuum/tree/fb3bdf984ac186e575d5bb3e432cf8037bead271/06_Future_State_of_Computation/Reproduction)
* [All 30 studies, two architectures and the public catalog test](https://github.com/vitalnoteai/endogenous-intelligence-continuum/actions/runs/49450996608)
* [New host recordings for Days 01 through 10, 13 and 20](https://github.com/vitalnoteai/endogenous-intelligence-continuum/actions/runs/49451383899)
* [Day 03, vary how often the matrix must be delivered](https://github.com/vitalnoteai/endogenous-intelligence-continuum/actions/runs/49451853759)
* [Day 26, test accuracy and speed against the general transform](https://github.com/vitalnoteai/endogenous-intelligence-continuum/actions/runs/49451785156)
* [Days 01 and 30, competing exact methods](https://github.com/vitalnoteai/endogenous-intelligence-continuum/actions/runs/49452461211)

The experiments were organized and evaluated within this project. External computing infrastructure provides an observable execution record. An independent research institution has not certified the results. The linked [earlier comparisons](Comparative_Research.md) retain their original scope. The new measurements below represent a further test for each day. Reported CPU and elapsed times describe those implementations with the indicated inputs. Unless specified otherwise, the comparative time for a method is the sum of the within-panel medians in milliseconds, with each panel counted once. Compare only methods answering the same question on the same panels. Data acquisition is separate from the timed calculation.

* [Replay of the archived measurements on both architectures](https://github.com/vitalnoteai/endogenous-intelligence-continuum/actions/runs/49453182217). Both runners reproduced 30 fixed studies, 12 x86 input tables and 12 ARM input tables per pass, including the additional checks for acquisition and matrix delivery.

### Read by chapter

[01 · Scientific inheritance](#day-01) · [06 · Mathematics](#day-06) · [11 · Computation](#day-11) · [16 · Architecture](#day-16) · [21 · Comparative testing](#day-21) · [26 · Discovery](#day-26)

## Day 01

### The Accumulated Science Behind the Next Evolution of Computation

Of 7,320 decisions about a single instrument, 682 had no feasible substitute and 60 had equally cheap alternatives. The complete inventory took 7.10 ms against 11.00 for path updates on x86. A single inquiry favored path updates on both machines.

An error bound at a directly measured parent resets the allowance for its children. Sending the remaining allowance and its price in both directions gives the break-even price for every instrument. Tree messages have a long history. The contribution here is the reset rule and its sensitivity calculation.

Two implementations and a separate dense check agreed on all forced and forbidden costs. Across 96 assigned price and error settings on measured trees, buying before a violation reduced the bill from 12,478 to 10,688. Twelve alternating runs included construction and output for the sensitivity comparison.

A buyer can tell which reading can disappear, which is required at any price and how far an offer can move before the design should change. The calculation covers one change at a time.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 328 program checks. Both external hosts also collected fresh inputs.

The frontier calculation took 12.91 milliseconds against 32.73 for the dense table on x86. The ARM times were 17.83 and 43.67. Both calculations returned the same purchase cost.

I asked the two external machines to make their own recordings. Both returned the same new bill, 10,550 against 12,154 for a rule that waits until it runs out of tolerance. They chose a less expensive arrangement in 73 of 96 settings. The prices and measurement errors were assigned by the experiment. The call relationships came from running the programs. This distinction matters if I want to take the rule into a service where I actually pay for each reading.

I priced each supplemental reading twice. Let A be the cheapest design that omits it, B the cheapest design that includes it at today’s fee f. Every design belongs to one of these two classes. If only this fee changes to p, the minimum bill is min(A, B − f + p). When A is finite, f + A − B is the exact break-even quote. An infinite A identifies a reading the precision guarantee requires at any price.

I reused the four call recordings and reconstructed the maximum-traffic trees by Prim’s algorithm. At eight missing roots and three error ceilings per recording, I obtained 7,320 instrument decisions. Every optimum required the reading in 1,325 cases, both choices tied in 60, and every optimum omitted it in 5,935. In 682 of the 1,325 cases, no design without the instrument was feasible. Replacing each fee separately by zero, one, twenty and one hundred changed the optimum bill on 7,233 of 29,280 quotes.

My comparison reused unaffected branches and cached combinations of siblings. It propagated each forced choice only toward the root, stopping when all surviving radii were unchanged and every price moved by the same amount. That common difference shifts every continuation equally. I also sent information in the opposite direction. A downward message records how much error allowance the rest of the tree consumes and what it costs. When the parent is inferred I add its local radius and the contributions of the siblings. When the parent is read directly, its own instrument error must fit the outside allowance, but its children can each use their full limit. This reset makes both directions compatible with the same operation on undominated radius and price pairs.

For all instruments, downward messages combined 184,618 admissible pairs against 345,131 for path updates. Querying only the last vertex in breadth-first order reversed the comparison, 61,280 against 40,726. I count feasible pairs entering a profile merge, excluding final lookups. Twelve alternating rounds from each raw recording include graph construction, indexing, all lookups and output. A separate dense calculation verified every forced and forbidden cost, plus a systematic sample of changed quotes. These are conditional sensitivity results for one price at a time. Reusing them for simultaneous changes would require a new argument.

For the entire inventory, message passing took 7.10 milliseconds against 11.00 for path updates on x86. On ARM the times were 8.08 and 12.31. Asking about one instrument reversed the order on both machines. On x86 the path procedure took 4.25 against 4.75 milliseconds. On ARM it took 3.33 against 3.76. The method I would choose now depends on whether a technician has asked for the price of a particular replacement or a planner has asked for a complete inventory of dependencies.

| record | tolerance | trees | unit_reads | weighted_greedy | weighted_optimum | strict_savings | dense_joins | frontier_joins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| archive | 4 | 8 | 47 | 1359 | 1267 | 5 | 267 | 367 |
| archive | 16 | 8 | 16 | 378 | 218 | 8 | 2612 | 1247 |
| archive | 64 | 8 | 0 | 89 | 58 | 4 | 17524 | 2278 |
| diff | 4 | 8 | 22 | 596 | 527 | 5 | 118 | 163 |
| diff | 16 | 8 | 6 | 164 | 87 | 6 | 1026 | 539 |
| diff | 64 | 8 | 0 | 0 | 0 | 0 | 3327 | 757 |
| message | 4 | 8 | 190 | 6041 | 5590 | 8 | 1062 | 1582 |
| message | 16 | 8 | 71 | 1453 | 1072 | 8 | 12705 | 7816 |
| message | 64 | 8 | 16 | 504 | 267 | 8 | 117890 | 18600 |
| calendar_grid | 4 | 8 | 40 | 1441 | 1310 | 8 | 267 | 382 |
| calendar_grid | 16 | 8 | 16 | 379 | 268 | 8 | 1993 | 1150 |
| calendar_grid | 64 | 8 | 0 | 74 | 24 | 4 | 14090 | 1702 |

[Previous experiment](Comparative_Research.md#day-01) · [Kschischang, Frey and Loeliger. Factor Graphs and the Sum-Product Algorithm](https://doi.org/10.1109/18.910572) · [Bagajewicz and Sánchez, Cost-optimal design of reliable sensor networks](https://doi.org/10.1016/S0098-1354(99)00324-5) · [Lukes, Efficient Algorithm for the Partitioning of Trees](https://www.bitsavers.org/pdf/ibm/IBM_Journal_of_Research_and_Development/183/ibmrd1803D.pdf#page=1) · [NetworkX, Optimal partitioning of a weighted tree using the Lukes algorithm](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.lukes.lukes_partitioning.html) · [Python Software Foundation, Python 3.12 profiling events](https://docs.python.org/3.12/library/sys.html#sys.setprofile)

## Day 02

### Humanity Has Already Decoded Much of the Science of Complexity

Against a search retaining two offers per identical dependency set, the subset test reduced explicit pair prices from 3,540 to 1,083 while adding 2,302 subset checks. All 2,064 outcomes agreed with enumeration. Pair work tied on two catalogs and elapsed time could reverse.

The proof adapts dominance filtering from database queries to two distinct purchases with a partner-dependent shared charge. Two substitutes protect the decision even when one candidate already occupies the other slot. The argument covers simultaneous failures and preserves the original tie rule.

Four fresh recordings each yield three catalogs of disjoint call windows. For every catalog I ask about normal operation, all 18 individual outages and all 153 two-resource outages. Both searches reuse surviving winners, group equal survivor sets and bound prices using common exposure. Exhaustive pair pricing on the full catalog independently checks identities, fees and infeasibility. Six alternating rounds each time three runs from recorded calls through every answer, including preparation and dominance checks.

A planner can reduce the catalog before learning which resources fail. The size of the retained catalog also reveals when computing this reduction may cost more than the later searches save.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 4,272 program checks. Both external hosts also collected fresh inputs.

On identical inputs, filtering before pricing took 5.84 milliseconds against 6.23 for class grouping on x86 and 6.43 against 7.54 on ARM. The time difference was much smaller than the reduction in explicit price comparisons.

The software recordings generated on the external machines gave me a second catalog. Its two descriptions agreed on both machines. Dominance reduced the pairs requiring a price from 3,371 to 806 and required 2,305 subset checks. A system that already keeps two offers from each class therefore has a concrete way of deciding whether further filtering earns its cost. It can measure these two operations separately on the equipment it uses.

| record | width | queries | unavailable | winners_changed | class_offers | subset_offers | class_pair_prices | subset_pair_prices | subset_checks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| archive | 16 | 172 | 1 | 125 | 17 | 14 | 402 | 289 | 99 |
| archive | 32 | 172 | 48 | 123 | 9 | 7 | 34 | 24 | 27 |
| archive | 80 | 172 | 95 | 76 | 5 | 4 | 5 | 5 | 8 |
| diff | 16 | 172 | 0 | 51 | 76 | 7 | 271 | 25 | 290 |
| diff | 32 | 172 | 0 | 93 | 53 | 11 | 1048 | 70 | 191 |
| diff | 80 | 172 | 35 | 16 | 30 | 3 | 8 | 3 | 62 |
| message | 16 | 172 | 0 | 0 | 127 | 2 | 1 | 1 | 251 |
| message | 32 | 172 | 0 | 51 | 94 | 14 | 266 | 116 | 537 |
| message | 80 | 172 | 18 | 132 | 48 | 16 | 1002 | 335 | 332 |
| calendar_grid | 16 | 172 | 0 | 80 | 43 | 16 | 298 | 88 | 322 |
| calendar_grid | 32 | 172 | 0 | 80 | 22 | 10 | 91 | 42 | 89 |
| calendar_grid | 80 | 172 | 0 | 150 | 17 | 13 | 114 | 85 | 94 |

[Previous experiment](Comparative_Research.md#day-02) · [Papadias et al., Progressive Skyline Computation in Database Systems](https://cse.hkust.edu.hk/~raywong/comp5331/References/ProgressiveSkylineComputationInDatabaseSystems.pdf) · [Luo and Wang, Multi-Constrained Routing in Networks with Shared Risk Link Groups](https://eudl.eu/doi/10.1109/sarnof.2006.4534716) · [Python Software Foundation, Python 3.12 profiling events](https://docs.python.org/3.12/library/sys.html#sys.setprofile)

## Day 03

### What Chemistry Reveals About the Architecture of Transformation

Deferral used 58,051 accumulations against 284,471 for immediate maintenance when only the final matrix was requested. With a request at every step, deferral used 758,482 and lost on both processors.

Incremental matrix maintenance already exploits low-rank differences and sparse supports. Reducing each changed count ratio to lowest terms identifies reciprocal partners. This gives an exact count of entries whose values change and an independent check on an implementation that suppresses zero differences.

I varied only the requested outputs across sixteen recordings and window settings. Five implementations matched direct multiplication on 14,780,232 upper-triangle cells per method. Timings include the output copy. The immediate arithmetic counts include initialization.

The calculation sets a ceiling on the extra matrix writes a more elaborate test could save. It also identifies recordings for which improving the regular sparse loop deserves more attention.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 559,392 program checks. Both external hosts also collected fresh inputs.

The ordinary sparse loop finished the original workload in 4.77 milliseconds on x86 and 5.98 on ARM. Testing for every remaining zero raised these figures to 6.58 and 7.00.

I then changed when a reader could ask for the full matrix. On the sixteen recorded panels, the original interface needed every trace and the accumulated diagonal, but only the last matrix. I maintained the diagonal as the window moved and calculated the other entries directly from the rows in the window whenever a reader asked.

Counting initialization as well as replacements, this procedure needed 58,051 scalar accumulations against 284,471 for immediate updates with zero differences suppressed. Asking after every eighth replacement and at the end raised the deferred count to 141,129. Asking at initialization and after every replacement reversed the result. Deferred calculation needed 758,482 accumulations while immediate updates still needed 284,471.

I checked every requested upper-triangle entry by direct multiplication. Each method also copied every requested triangle into a reusable output buffer. Those copies are included in the separate timing trials and excluded from the arithmetic counts. The reciprocal calculation predicts the minimum number of entries that change in an explicitly maintained matrix. The reader’s needs determine whether I have to maintain it at all.

With only the final matrix requested, the median times on x86 and ARM were 2.21 and 2.50 milliseconds for deferral against 4.57 and 4.14 for zero suppression. When I asked after every change, deferral took 25.45 and 19.31 against 20.74 and 16.56. The underlying measurements were identical. Changing what I asked the computer to deliver changed which implementation I would choose. On fresh inputs from each external machine, the immediate method still avoided 2,676 further accumulations across sixteen recorded panels by suppressing the remaining zero differences.

| record | width | window | replacements | sparse | partition | nonzero | extra_cancellations |
| --- | --- | --- | --- | --- | --- | --- | --- |
| archive | 16 | 1 | 319 | 36386 | 26285 | 26285 | 0 |
| archive | 32 | 9 | 151 | 34446 | 2973 | 2967 | 6 |
| archive | 80 | 5 | 59 | 16457 | 8766 | 7814 | 952 |
| archive | 128 | 1 | 39 | 10977 | 5160 | 4507 | 653 |
| diff | 16 | 1 | 319 | 8889 | 7677 | 7677 | 0 |
| diff | 32 | 9 | 151 | 9350 | 6800 | 6788 | 12 |
| diff | 80 | 5 | 59 | 9583 | 5472 | 5465 | 7 |
| diff | 128 | 1 | 39 | 9874 | 3922 | 3905 | 17 |
| message | 16 | 1 | 319 | 32459 | 29722 | 29688 | 34 |
| message | 32 | 9 | 151 | 43360 | 40729 | 40712 | 17 |
| message | 80 | 5 | 59 | 65033 | 56488 | 56415 | 73 |
| message | 128 | 1 | 39 | 78198 | 59233 | 59026 | 207 |
| calendar_grid | 16 | 1 | 319 | 18976 | 9307 | 9006 | 301 |
| calendar_grid | 32 | 9 | 151 | 11574 | 7144 | 6870 | 274 |
| calendar_grid | 80 | 5 | 59 | 7671 | 3309 | 3286 | 23 |
| calendar_grid | 128 | 1 | 39 | 7726 | 4809 | 4770 | 39 |
| swaps | 64 | 1 | 127 | 134112 | 67056 | 34544 | 32512 |
| disjoint | 64 | 1 | 127 | 9144 | 9144 | 9144 | 0 |

[Previous experiment](Comparative_Research.md#day-03) · [Nikolic, ElSeidy and Koch, LINVIEW, Incremental View Maintenance for Complex Analytical Queries](https://www.cs.ox.ac.uk/files/9131/sigmod2014-linview.pdf) · [Netlib, BLAS DSYR symmetric rank-one operation](https://netlib.org/blas/dsyr.f) · [Python Software Foundation, Python 3.12 profiling events](https://docs.python.org/3.12/library/sys.html#sys.setprofile)

## Day 04

### The Science of How Complex Systems Construct Themselves

All four constructions agreed on the levels of 20,729 requests and required 68 workers summed over twelve schedules. The threshold index took 77,687 search comparisons and exit checks against 157,368 Fenwick node visits, operations of different cost. On the small schedules 33 were feasible and 63 were impossible even with an unlimited supply of workers.

The antichain construction combines an established order theorem with asymmetric bounds on feasible paths. Closing a common operating band under those same rate limits gives an exact test of whether it can be imposed without introducing additional worker levels. Separate orderings expose the contribution of sorting to runtime.

Four new call records generate twelve schedules. Both a Fenwick tree and one threshold per level run with comparison sorting and stable integer buckets. Four rotating rounds cover event decoding, authorization ranges, level assignment, paths and a witness chain. Separate checks inspect every trajectory and chain. On 96 smaller cases an independent search propagates reachable integer states for all nonempty subsets and minimizes over all partitions.

The test distinguishes a capacity shortage that an extra worker could solve from a physically impossible request. The resulting paths and a chain of incompatible requests jointly certify the staffing decision.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 135,936 program checks. Both external hosts also collected fresh inputs.

With bucketing, the threshold index took 7.16 milliseconds against 8.65 for the Fenwick tree on x86 and 9.01 against 9.97 on ARM.

The two remote captures each produced 20,679 requests under the same rules. The threshold index used 77,736 search steps against 158,164 visits in the Fenwick tree. With the original inputs, sorting requests into buckets before applying the threshold test was faster than the corresponding bucketed tree on both machines. Without that preparation the two were close enough to exchange places. A scheduler needs to know how its requests arrive before it chooses the index.

| record | width | tolerance | jobs | roles | event_span | fenwick_steps | threshold_steps |
| --- | --- | --- | --- | --- | --- | --- | --- |
| archive | 16 | 0 | 3109 | 5 | 550 | 24616 | 12145 |
| archive | 32 | 1 | 2332 | 4 | 316 | 18024 | 8595 |
| archive | 80 | 2 | 1022 | 4 | 141 | 6746 | 3302 |
| diff | 16 | 0 | 1238 | 7 | 549 | 11078 | 4923 |
| diff | 32 | 1 | 961 | 6 | 265 | 7631 | 3707 |
| diff | 80 | 2 | 722 | 6 | 98 | 4827 | 2426 |
| message | 16 | 0 | 2861 | 8 | 545 | 24959 | 11638 |
| message | 32 | 1 | 2457 | 6 | 240 | 18658 | 9312 |
| message | 80 | 2 | 2032 | 5 | 106 | 13645 | 7073 |
| calendar_grid | 16 | 0 | 2111 | 6 | 532 | 15431 | 8369 |
| calendar_grid | 32 | 1 | 1231 | 4 | 252 | 8010 | 3938 |
| calendar_grid | 80 | 2 | 653 | 7 | 120 | 3743 | 2259 |

[Previous experiment](Comparative_Research.md#day-04) · [Mirsky, A Dual of Dilworth’s Decomposition Theorem](https://daiwz.net/course/disc_math/2023/Mirsky.pdf) · [Aldous and Diaconis, Longest Increasing Subsequences from Patience Sorting to the Baik-Deift-Johansson Theorem](https://www.stat.berkeley.edu/~aldous/Papers/me86.pdf) · [Fenwick, A new data structure for cumulative frequency tables](https://doi.org/10.1002/spe.4380240306) · [Extensions of semi-Lipschitz functions on quasi-metric spaces](https://ictp.acad.ro/jnaat/journal/article/view/2001-vol30-no1-art8/1581) · [Python Software Foundation, Python 3.12 profiling events](https://docs.python.org/3.12/library/sys.html#sys.setprofile)

## Day 05

### Medicine as a Science of Deliberate System Transformation

The pair bound reduced trial probes from 25,255 to 7,207 against the existing error-aware bound and visited 4,288 states against 9,395. Both methods returned the same 24 worst-case optima, totaling 302 units, and replayed 668 possible terminal histories apiece. The extra bound could cost more time than the recursion it prevented.

Error-tolerant search and decision regions address related questions. Here a pair of hypotheses supplies its own test-price floor, weighted by their remaining allowances for wrong answers and capped by the cost of their cheapest shared action. The resulting certificate can end an exact minimax search without resolving either hypothesis.

Each of four new recordings supplied six simulated catalogs. Two of five routines fail, probes can repeat and at most one answer can be wrong. Both exact solvers use the same minimax recurrence, probe order, repair choices, perfect-information floor and bound for states with an unused error. Four interleaved rounds include catalog preparation, bound construction, search and worst-case policy replay. An independent feasibility search checks the optimum and one unit below it on every catalog.

A planner can identify which unresolved pair makes continued investigation expensive. The bound can also justify stopping when a single action that covers both possibilities costs less than the questions required to separate them.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 152 program checks. Both external hosts also collected fresh inputs.

The two-explanation bound returned the same bills and cut the search. Its extra work per branch makes the timing evidence especially useful.

The new catalogs generated on the two external machines agreed. The stronger bound needed 5,912 probes against 25,301. The cost of establishing the bound was particularly important here. For the original inputs, adding the medians of the individual recorded workloads gave 6.43 milliseconds against 10.37 on x86 and 8.61 against 10.46 on ARM. A smaller search alone would have told me nothing about the price of the test that made it smaller.

| record | catalog | tests | direct | optimum | single_bound_probes | pair_bound_probes | single_states | pair_states | replay_paths |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| archive | 0 | 8 | 1 | 1 | 0 | 0 | 1 | 1 | 10 |
| archive | 1 | 8 | 20 | 12 | 2740 | 90 | 871 | 89 | 35 |
| archive | 2 | 8 | 20 | 14 | 2469 | 1693 | 993 | 871 | 50 |
| archive | 3 | 8 | 20 | 10 | 2197 | 339 | 874 | 265 | 38 |
| archive | 4 | 8 | 20 | 11 | 361 | 55 | 163 | 65 | 38 |
| archive | 5 | 8 | 20 | 20 | 0 | 0 | 1 | 1 | 10 |
| diff | 0 | 8 | 1 | 1 | 0 | 0 | 1 | 1 | 10 |
| diff | 1 | 8 | 20 | 11 | 1814 | 280 | 739 | 219 | 39 |
| diff | 2 | 8 | 20 | 18 | 2615 | 692 | 854 | 445 | 35 |
| diff | 3 | 8 | 20 | 10 | 1876 | 307 | 745 | 236 | 38 |
| diff | 4 | 8 | 20 | 15 | 1804 | 95 | 632 | 92 | 35 |
| diff | 5 | 8 | 20 | 20 | 0 | 0 | 1 | 1 | 10 |
| message | 0 | 8 | 1 | 1 | 0 | 0 | 1 | 1 | 10 |
| message | 1 | 8 | 20 | 20 | 0 | 0 | 1 | 1 | 10 |
| message | 2 | 8 | 20 | 14 | 3079 | 2282 | 1155 | 1057 | 50 |
| message | 3 | 8 | 20 | 10 | 158 | 36 | 106 | 36 | 48 |
| message | 4 | 8 | 20 | 15 | 3098 | 114 | 893 | 114 | 35 |
| message | 5 | 8 | 20 | 20 | 0 | 0 | 1 | 1 | 10 |
| calendar_grid | 0 | 8 | 1 | 1 | 0 | 0 | 1 | 1 | 10 |
| calendar_grid | 1 | 8 | 20 | 20 | 0 | 0 | 1 | 1 | 10 |
| calendar_grid | 2 | 8 | 20 | 14 | 1711 | 1100 | 738 | 647 | 45 |
| calendar_grid | 3 | 8 | 20 | 10 | 134 | 39 | 109 | 45 | 44 |
| calendar_grid | 4 | 8 | 20 | 14 | 1199 | 85 | 513 | 97 | 38 |
| calendar_grid | 5 | 8 | 20 | 20 | 0 | 0 | 1 | 1 | 10 |

[Previous experiment](Comparative_Research.md#day-05) · [Pelc, Searching games with errors, fifty years of coping with liars](https://doi.org/10.1016/S0304-3975(01)00303-6) · [Javdani et al., Near Optimal Bayesian Active Learning for Decision Making](https://proceedings.mlr.press/v33/javdani14.html) · [Python Software Foundation, Python 3.12 profiling events](https://docs.python.org/3.12/library/sys.html#sys.setprofile)

## Day 06

### The Difference Between Knowing a Mechanism and Being Able to Execute It

All four searches matched exhaustive selection on 48 tests. With measured pairs, adding exchange to the five-direction search reduced 1,818 visited nodes to 1,157. With opposed ranks, the extra directions saved zero nodes beyond exchange alone, which visited 15,382 against 21,697 for port bounds alone.

I combined separate port ceilings and three weighted ceilings with a conditional exchange rule. A dominated part remains available when the superior part was installed. Excluding the superior part permits a search restriction. This specializes established dominance arguments to a pair of sums after adversarial losses.

Seven of sixteen parts in twelve disjoint catalogs, each tested at two and three removals, first with measured rating pairs and then with opposed ranks. Four interleaved searches share the initial design, ordering and loss accounting. Timers cover normalization through returning the selection. Exhaustive subset optimization and explicit deletion checks run separately.

The installation decision survives any specified pair or triple of failures. The test also isolates a regime in which computing three additional capacity ceilings bought no reduction in search.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 384 program checks. Both external hosts also collected fresh inputs.

Exchange alone took 2.18 milliseconds on x86 and 2.48 on ARM. Combining it with all the ceilings raised the totals to 3.79 and 4.49. Fewer visited nodes did not cover the cost of the extra tests.

With strictly opposed ratings no part dominates another. Equal ratings on one port still allow the exchange test to work. This is one place where rounding an observed quantity can affect the search even when the hardware stays the same.

Fresh measurements changed the ranking of two bounds. In the original opposed catalogs, adding the extra directions to exchange eliminated no further nodes. Across the corresponding two fresh panels it trimmed 31,531 to 29,896 on x86 and 23,666 to 17,177 on ARM. The same condition that eliminated the marginal gain in one set of ratings left room for a substantial gain in another. That is a reason to measure the overlap of two tests before paying to run both.

| panel | losses | catalogs | guarantee_sum | greedy_misses | port_nodes | mixed_nodes | exchange_nodes | both_nodes | tried_subsets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| paired2 | 2 | 12 | 6258 | 7 | 1328 | 744 | 700 | 525 | 137280 |
| paired3 | 3 | 12 | 4860 | 6 | 1696 | 1074 | 793 | 632 | 137280 |
| opposed2 | 2 | 12 | 5728 | 12 | 14654 | 14654 | 10066 | 10066 | 137280 |
| opposed3 | 3 | 12 | 4511 | 12 | 7043 | 7043 | 5316 | 5316 | 137280 |

[Previous experiment](Comparative_Research.md#day-06) · [Ogryczak and Tamir. Minimizing the sum of the k largest functions in linear time](https://www.ia.pw.edu.pl/~wogrycza/publikacje/artykuly/myipl03.pdf) · [Dell’Amico et al. Mathematical models and decomposition methods for the multiple knapsack problem](https://www.pure.ed.ac.uk/ws/files/77495340/MKP_v39.pdf) · [Bertsimas and Sim. The Price of Robustness](https://www.mit.edu/~dbertsim/papers/Robust%20Optimization/The%20price%20of%20Robustness.pdf) · [Python Software Foundation. The Python Standard Library, version 3.12](https://docs.python.org/3.12/library/index.html)

## Day 07

### The Mathematical Relationships Hidden Within Scientific Knowledge

On the outage calendar, average-rate sizing labeled all 3,084 batch contracts feasible. Exact inversion and binary replay found 406 impossible, and another 737 needed a higher finite rate. The envelope retained 69 of 185 positive-service constraints across histories, with setup costs most evident on individual queries.

I extended interval inversion to varying service multipliers by separating intervals with zero service before constructing an upper envelope. Ranking finite minima alongside an impossibility marker gives a single exact test for every permitted failure count. The calculation builds on time-varying network calculus and standard line envelopes.

I applied three calendars to twelve histories of sixteen measured compression workloads. For each calendar I compared one query and a batch of 257, each with twelve failure tolerances. Timed methods include input conversion, indexing, solving, sorting and output. A direct pass over every window also competes on single queries. Outside the timer I replayed every threshold and its positive predecessor, or tested a sufficient finite ceiling.

A rate increase cannot repair a backlog violation inside a period with no service. A planner can instead move service, add buffering or reconsider the tolerated number of failing histories.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 23,885 program checks. Both external hosts also collected fresh inputs.

Across the single and batch tests the interval envelope took 1.31 milliseconds against 9.30 for replay on x86 and 1.43 against 9.67 on ARM. The direct window calculation ran on the single requests only. Its times cannot be compared with these totals.

I repeated the outage test with fresh service measurements on two external machines. The same 3,084 contracts produced 399 impossible cases on x86 and 407 on ARM. A further 734 and 796, respectively, needed higher finite capacity than average-rate sizing allowed. The finite corrections and the refusals call for different engineering decisions. Only the first group can be repaired by increasing the rate in the periods the contract already permits.

| panel | queries | contracts | impossible | positive | capacity_sum_finite | max_zero_capacity_burst | scan_constraints | hull_lines | hull_transitions | uniform_false_feasible | uniform_shortfall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| steady1 | 1 | 12 | 0 | 12 | 9765 | 0 | 192 | 74 | 18 | 0 | 0 |
| steady257 | 257 | 3084 | 0 | 1882 | 965006 | 0 | 192 | 74 | 62 | 0 | 0 |
| variable1 | 1 | 12 | 0 | 12 | 8063 | 0 | 284 | 71 | 16 | 0 | 0 |
| variable257 | 257 | 3084 | 0 | 1882 | 787532 | 0 | 284 | 71 | 59 | 0 | 0 |
| outage1 | 1 | 12 | 3 | 9 | 7464 | 2783 | 185 | 69 | 17 | 3 | 7 |
| outage257 | 257 | 3084 | 406 | 1476 | 520987 | 2783 | 185 | 69 | 57 | 406 | 737 |

[Previous experiment](Comparative_Research.md#day-07) · [Le Boudec and Thiran. Network Calculus](https://leboudec.github.io/netcal/) · [Falk, Dürr and Rothermel. Modeling Time-Triggered Service Intermittence in Network Calculus](https://www2.informatik.uni-stuttgart.de/bibliothek/ftp/ncstrl.ustuttgart_fi/INPROC-2019-22/INPROC-2019-22.pdf) · [Algorithms for Competitive Programming. Convex hull trick and Li Chao tree](https://cp-algorithms.com/geometry/convex_hull_trick.html) · [Python Software Foundation. The Python Standard Library, version 3.12](https://docs.python.org/3.12/library/index.html)

## Day 08

### Can Scientific Function Survive a Change of Substrate?

Across 116,224 curve positions all four implementations agreed with the grouped control, including 768 unreachable positions. With two moving exceptions the tree used 250,700 score updates against 323,902 for four-quote blocks and 587,104 for global reuse. With dense changes all three and direct reconstruction used the same number of updates.

I applied an offline interval decomposition to prices after subtracting the common charge per service unit. Each job enters a curve once on a path from the root to a quotation. The decomposition handles changing sets of exceptions while preserving exact minimum costs, including unattainable scores.

Three disjoint batches of 64 measured file sizes and compressed lengths received 32 quotes in each of four fee patterns. I timed direct reconstruction, a batch-wide residual test, a second test in groups of four quotes and recursive bisection. Timers include constructing prices, sorting jobs, identifying stable charges, copying curves, updates and scoring every entry. An independent recurrence over groups of equal value checked each output.

A long list of affected jobs can conceal extensive reuse. The relevant planning information includes how long each price persists and whether the quotes are available together.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 466,432 program checks. Both external hosts also collected fresh inputs.

The tree took 3.75 milliseconds against 3.85 for four-quote blocks on x86. On ARM both totals rounded to 5.02 milliseconds.

The freshly collected file sizes gave 1,520,150 tree score updates and 2,615,424 direct updates across the four change patterns on either host. Their arithmetic difference overstates the practical distinction between two well-chosen implementations. On the fixed inputs, the tree and four-quote blocks both took about 5.02 milliseconds on ARM when I added the panel medians. The next decision is whether maintaining the tree is worth its complexity for the changes that actually occur.

| panel | batches | quotes | curve_cells | impossible | mean_union | direct_updates | global_updates | block4_updates | tree_updates | tree_insertions | direct_insertions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fixed | 3 | 96 | 29056 | 192 | 2 | 587104 | 74025 | 74025 | 74025 | 378 | 6144 |
| rolling | 3 | 96 | 29056 | 192 | 64 | 587104 | 587104 | 323902 | 250700 | 1152 | 6144 |
| steps | 3 | 96 | 29056 | 192 | 64 | 587104 | 587104 | 466018 | 426194 | 1920 | 6144 |
| dense | 3 | 96 | 29056 | 192 | 64 | 587104 | 587104 | 587104 | 587104 | 6144 | 6144 |

[Previous experiment](Comparative_Research.md#day-08) · [Axiotis and Tzamos. Capacitated Dynamic Programming, Faster Knapsack and Graph Algorithms](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ICALP.2019.19) · [Fully Dynamic Algorithms for Knapsack Problems with Polylogarithmic Update Time](https://arxiv.org/abs/2007.08415) · [Algorithms for Competitive Programming. Deleting from a data structure in O(T(n) log n)](https://cp-algorithms.com/data_structures/deleting_in_log_n.html) · [Python Software Foundation. The Python Standard Library, version 3.12](https://docs.python.org/3.12/library/index.html)

## Day 09

### Constructing an Ontology of Functional Complexity

All three valid methods agreed with direct reconstruction at 28,100 event-policy pairs. A single first-in, first-out queue disagreed at zero events for fixed delay and 8,055 of 14,050 events for mixed delays. In the mixed case 50,436 affected-record visits required only 18,204 extensions of the latest known deadline.

I derived a containment rule for the active call stack and combined it with union by absolute expiration. I tested the calendar against separate queues for each delay and a latest-deadline rule for each affected record. Timing wheels and aggregate queues are established structures. The proof identifies when the dependence relation makes the current top frame sufficient.

Four Python workloads supplied complete nested call and return traces. I evaluated a 17-return policy and deterministic delays of 1, 4, 17 or 32 returns. I rebuilt caller closure, derived deadlines, generated every output mask and accumulated its checksum inside each timing. Separate Boolean matrix closure, explicit review scans and a deliberately invalid single queue checked the results.

A clearance policy that expires reviews in the wrong order can withhold already available records. The test locates this error even when a different outstanding review masks some expired reasons.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 126,458 program checks. Both external hosts also collected fresh inputs.

The tree took 1.45 milliseconds on x86 and 1.98 on ARM. Deadline tracking took 2.10 and 3.39 respectively. Avoiding an extension and avoiding the work required to decide on it have different costs.

A second collection of event histories on the external hosts changed the failure count for the simple queue from 8,055 to 7,572 in the mixed-delay experiment. The fixed-delay controls still produced no discrepancies. This is the practical value of writing down the assumption on which a simpler structure depends. When the release order is guaranteed, I can choose it deliberately. When that guarantee expires, I know which decision has to be reopened.

| trace | policy | functions | events | versus_immediate | naive_fifo_disagrees | top_ancestor_covered | queue_merges | tree_merges | deadline_record_touches | deadline_extensions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fractions | fixed | 6 | 1092 | 1089 | 0 | 817 | 1087 | 3471 | 1635 | 1635 |
| paths | fixed | 30 | 8982 | 8978 | 0 | 8902 | 8974 | 33641 | 40090 | 40090 |
| archive | fixed | 45 | 1552 | 1549 | 0 | 1507 | 1551 | 5994 | 4628 | 4628 |
| csv | fixed | 10 | 2424 | 2133 | 0 | 2117 | 2419 | 6302 | 4083 | 4083 |
| fractions | mixed | 6 | 1092 | 1089 | 936 | 817 | 1091 | 5763 | 1635 | 690 |
| paths | mixed | 30 | 8982 | 8978 | 5795 | 8902 | 8977 | 29088 | 40090 | 14638 |
| archive | mixed | 45 | 1552 | 1537 | 1270 | 1507 | 1547 | 5680 | 4628 | 1844 |
| csv | mixed | 10 | 2424 | 2142 | 54 | 2117 | 2416 | 5602 | 4083 | 1032 |

[Previous experiment](Comparative_Research.md#day-09) · [Tangwongsan, Hirzel and Schneider. In-Order Sliding-Window Aggregation in Worst-Case Constant Time](https://arxiv.org/abs/2009.13768) · [Tangwongsan, Hirzel and Schneider. Sub-O(log n) Out-of-Order Sliding-Window Aggregation](https://arxiv.org/abs/1810.11308) · [Varghese and Lauck. Hashed and Hierarchical Timing Wheels](https://www.cs.columbia.edu/~nahum/w6998/papers/ton97-timing-wheels.pdf) · [Python Software Foundation. The Python Standard Library, version 3.12](https://docs.python.org/3.12/library/index.html)

## Day 10

### A Computational Language for the Mechanisms of Science

All methods attained the six exact optima. Conditional averaging cut visited nodes from 1,660 with full repricing to 848, including a drop from 1,277 to 577 across the three two-loss tests. On the leading fields the robust floor rose from 53 to 58 after two losses at a cost of four possible releases, while ordinary plans matched the optimum on both lower-ranked windows.

I treated outstanding requests as weighted hyperedges and conditioned the average over adversarial losses on failures already specified in a partial plan. The resulting coefficients account for the entire size of each requirement set before awarding fractional credit to its unfinished fields. This extends the one-loss deduction to complementary checks and multiple missing responses.

From 609 standard library files I ranked distinct import expressions by file incidence and used three windows of sixteen fields starting at ranks 1, 9 and 25. Six checks could be purchased and one or two answers withheld. Three searches and a guarded subset transform include field projection, grouping where needed, solution and mask return. A separate unguarded transform assessed all plans and both directions of tie breaking. Each returned plan faced explicit removal checks.

A planner can quantify the cost of protecting the minimum release count and detect when ordinary selection already provides that protection. Only the count is guaranteed. The identities of released requests may change.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 324 program checks. Both external hosts also collected fresh inputs.

Conditional bounds took 5.88 milliseconds on x86 and 5.54 on ARM. The subset transform took 7.66 and 8.12.

A fresh catalog drawn from the library on each external host required 1,366 nodes with repricing and 1,042 with conditional bounds. Both hosts agreed. The difference narrowed considerably from the first comparison. A valid lower bound can survive a change in the organization of the evidence while losing much of its ability to stop the search early.

| panel | fields | deferred | eligible_for_search | missing | guarantee | ordinary_plan_guarantee | best_ordinary | robust_all_present | plans_examined | matched_nodes | reprice_nodes | conditional_nodes | matched_bounds | reprice_bounds | conditional_bounds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| head1 | 16 | 517 | 497 | 1 | 109 | 108 | 232 | 228 | 8008 | 55 | 39 | 39 | 185 | 139 | 138 |
| head2 | 16 | 517 | 472 | 2 | 58 | 53 | 232 | 228 | 8008 | 1031 | 603 | 219 | 6163 | 3612 | 1437 |
| middle1 | 16 | 301 | 297 | 1 | 89 | 89 | 120 | 120 | 8008 | 273 | 201 | 93 | 816 | 621 | 253 |
| middle2 | 16 | 301 | 288 | 2 | 65 | 65 | 120 | 120 | 8008 | 641 | 357 | 193 | 3649 | 2204 | 1226 |
| tail1 | 16 | 202 | 202 | 1 | 60 | 60 | 78 | 78 | 8008 | 153 | 143 | 139 | 533 | 510 | 495 |
| tail2 | 16 | 202 | 201 | 2 | 46 | 46 | 78 | 78 | 8008 | 417 | 317 | 165 | 2257 | 1681 | 1088 |

[Previous experiment](Comparative_Research.md#day-10) · [Chlamtáč et al. The Densest k-Subhypergraph Problem](https://arxiv.org/abs/1605.04284) · [Orlin, Schulz and Udwani. Robust Monotone Submodular Function Maximization](https://arxiv.org/abs/1507.06616) · [Björklund, Husfeldt and Koivisto. Set Partitioning via Inclusion-Exclusion](https://www.cs.helsinki.fi/u/mkhkoivi/publications/sicomp-2009.pdf) · [Python Software Foundation. The Python Standard Library, version 3.12](https://docs.python.org/3.12/library/index.html)

## Day 11

### Computation Through Selective Interaction

Across 1,235 releases, the training-to-query variance contrast made 120 errors, permanent projection 130, the paired estimator 134 and uncorrected averaging 145. A persistent offset accounted for 13 of the 14 additional errors of the paired estimator relative to the training contrast. Alternating offsets with the correct axis favored both estimators over averaging by 12 errors.

I applied the variance contrast to within-item differences and used the result to rank an existing first-reading decision. Replicate error analysis and distance-based confidence are established. Here the dependence between readings determines which part of a disturbance can be identified at a fixed review quota.

I used fixed seeded splits of three UCI collections, two simulated readings and six perturbation panels. Every method kept the first label and released the 80% with the smallest distance ratios, rounded down by panel. Three interleaved timings per method include splitting, scaling, noise generation, distances, sorting and release. Separate checks compare distances with an orthogonal decomposition.

The calculation separates the value of a second reading from the value of a differently calibrated instrument. A persistent shift can vanish from the estimate while it still affects the answer.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 14,652 program checks.

The variance contrast took 7.03 milliseconds on x86 and 9.21 on ARM. Ordinary averaging took 7.03 and 8.75. I would evaluate the reduction in mistaken releases against this additional cost.

| input | disturbance | test | unfilteredErrors | released | first | mean | gap | paired | project | known | gapV | pairV | truthV | meanOnlyErrors | pairedOnlyErrors |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Iris | quiet | 77 | 6 | 61 | 2 | 2 | 2 | 2 | 4 | 2 | 0 | 0.00212 | 0 | 0 | 0 |
| Iris | offset | 77 | 23 | 61 | 15 | 12 | 15 | 16 | 16 | 15 | 0.88358 | 1.11393 | 0.8281 | 1 | 5 |
| Iris | reversed | 77 | 12 | 61 | 5 | 6 | 3 | 3 | 3 | 3 | 0.77966 | 1.12162 | 0.8281 | 3 | 0 |
| Iris | composition | 40 | 5 | 32 | 1 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| Iris | persistent | 77 | 23 | 61 | 15 | 17 | 15 | 17 | 16 | 15 | 0.88358 | 0.00212 | 0.8281 | 0 | 0 |
| Iris | wrongAxis | 77 | 12 | 61 | 5 | 6 | 6 | 6 | 8 | 7 | 0 | 0 | 0.8281 | 0 | 0 |
| Wine | quiet | 95 | 7 | 76 | 1 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| Wine | offset | 95 | 15 | 76 | 8 | 4 | 3 | 3 | 2 | 3 | 0.95266 | 0.85619 | 0.8281 | 3 | 2 |
| Wine | reversed | 95 | 18 | 76 | 11 | 9 | 3 | 3 | 3 | 3 | 0.9126 | 0.86741 | 0.8281 | 6 | 0 |
| Wine | composition | 45 | 1 | 36 | 0 | 0 | 0 | 0 | 0 | 0 | 0.01666 | 0 | 0 | 0 | 0 |
| Wine | persistent | 95 | 15 | 76 | 8 | 8 | 3 | 8 | 2 | 3 | 0.95266 | 0 | 0.8281 | 0 | 0 |
| Wine | wrongAxis | 95 | 18 | 76 | 11 | 9 | 9 | 9 | 8 | 8 | 0 | 0 | 0.8281 | 0 | 0 |
| WDBC10 | quiet | 109 | 13 | 87 | 8 | 8 | 8 | 8 | 9 | 8 | 0 | 0.00088 | 0 | 0 | 0 |
| WDBC10 | offset | 109 | 33 | 87 | 22 | 20 | 18 | 18 | 18 | 18 | 0.61465 | 0.6977 | 0.8281 | 6 | 4 |
| WDBC10 | reversed | 109 | 15 | 87 | 7 | 8 | 5 | 5 | 6 | 5 | 0.86768 | 0.74962 | 0.8281 | 3 | 0 |
| WDBC10 | composition | 59 | 5 | 47 | 4 | 3 | 3 | 3 | 3 | 3 | 0 | 0.00088 | 0 | 0 | 0 |
| WDBC10 | persistent | 109 | 33 | 87 | 22 | 24 | 18 | 24 | 18 | 18 | 0.61465 | 0.00088 | 0.8281 | 0 | 0 |
| WDBC10 | wrongAxis | 109 | 15 | 87 | 7 | 8 | 8 | 8 | 11 | 11 | 0 | 0 | 0.8281 | 0 | 0 |

[Previous experiment](Comparative_Research.md#day-11) · [Jiang et al. (2018). To Trust Or Not To Trust A Classifier](https://papers.nips.cc/paper_files/paper/2018/hash/7180cffd6a8e829dacfc2a31b3f72ece-Abstract.html) · [Bland and Altman (1996). Statistics notes. Measurement error](https://www.bmj.com/content/312/7047/1654) · [Fisher (1936). Iris. UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/53/iris) · [Aeberhard and Forina (1992). Wine. UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/109/wine) · [Wolberg et al. (1993). Breast Cancer Wisconsin (Diagnostic). UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic)

## Day 12

### Beyond Static Instructions: The Science of Contextual Computation

Across the two unequal, stationary lifetime panels the two-counter union made zero errors, the last eligible event with separate durations made 349 and the common duration made 395. On a measured target four rows away the corresponding counts were 1,866, 1,985 and 2,087. When the duration assignment changed at the split, the newest-event rule beat the two-counter union by 604 errors.

I combined a bounded temporal condition with a signed two-dimensional table of event ages. A suffix sum gives every pair of expiry costs at each delay. This extends common-duration fitting to unequal lifetimes and exposes the cost of erasing an older event of a different type.

I split 32 terrain transects into 20 fitting and 12 test rows. I fitted four rules in six panels, checked all candidate costs by an independent forward replay on short records, and replayed each fitted rule on the full training and test data. Each of three interleaved repetitions includes event decoding, target generation, fitting and test replay.

A short permission can end while an earlier one remains valid. Two age counters suffice after the common delay, so a controller can keep the distinction without preserving its entire history.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 4,106 program checks.

The separate counters took 12.66 milliseconds on x86 and 12.50 on ARM. The version retaining the last eligible event took 12.51 and 12.80. The decisive difference in the stationary experiment was the error count.

| target | rule | delay | moderate | high | trainingErrors | testN | testPositive | testErrors | disagreementsWithMarked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| constant | latest | 0 | 12 | 12 | 1358 | 4824 | 3704 | 747 | 747 |
| constant | common | 7 | 5 | 5 | 0 | 4824 | 3704 | 0 | 0 |
| constant | marked | 7 | 5 | 5 | 0 | 4824 | 3704 | 0 | 0 |
| constant | eligibleLatest | 7 | 5 | 5 | 0 | 4824 | 3704 | 0 | 0 |
| heterogeneous | latest | 0 | 9 | 9 | 2198 | 4824 | 3094 | 1312 | 1312 |
| heterogeneous | common | 7 | 2 | 2 | 491 | 4824 | 3094 | 387 | 387 |
| heterogeneous | marked | 7 | 2 | 11 | 0 | 4824 | 3094 | 0 | 0 |
| heterogeneous | eligibleLatest | 7 | 2 | 11 | 437 | 4824 | 3094 | 338 | 338 |
| reversed | latest | 0 | 12 | 12 | 1165 | 4824 | 4345 | 484 | 484 |
| reversed | common | 7 | 11 | 11 | 19 | 4824 | 4345 | 8 | 8 |
| reversed | marked | 7 | 11 | 2 | 0 | 4824 | 4345 | 0 | 0 |
| reversed | eligibleLatest | 7 | 11 | 7 | 13 | 4824 | 4345 | 11 | 11 |
| neighbour | latest | 0 | 1 | 1 | 1444 | 4824 | 2090 | 924 | 0 |
| neighbour | common | 0 | 1 | 1 | 1444 | 4824 | 2090 | 924 | 0 |
| neighbour | marked | 0 | 1 | 1 | 1444 | 4824 | 2090 | 924 | 0 |
| neighbour | eligibleLatest | 0 | 1 | 1 | 1444 | 4824 | 2090 | 924 | 0 |
| distant | latest | 0 | 0 | 0 | 2683 | 4824 | 2087 | 2087 | 873 |
| distant | common | 0 | 0 | 0 | 2683 | 4824 | 2087 | 2087 | 873 |
| distant | marked | 0 | 0 | 5 | 2524 | 4824 | 2087 | 1866 | 0 |
| distant | eligibleLatest | 2 | 0 | 1 | 2607 | 4824 | 2087 | 1985 | 589 |
| drift | latest | 0 | 9 | 9 | 2198 | 4824 | 4345 | 663 | 1312 |
| drift | common | 7 | 2 | 2 | 491 | 4824 | 4345 | 1638 | 387 |
| drift | marked | 7 | 2 | 11 | 0 | 4824 | 4345 | 1267 | 0 |
| drift | eligibleLatest | 7 | 2 | 11 | 437 | 4824 | 4345 | 1605 | 338 |

[Previous experiment](Comparative_Research.md#day-12) · [Basin, Klaedtke and Zălinescu (2018). Algorithms for monitoring real-time properties](https://people.inf.ethz.ch/basin/pubs/acta18.pdf) · [Crow (1984). Summed-area tables for texture mapping](https://doi.org/10.1145/800031.808600) · [Matplotlib. Jacksboro fault digital elevation grid](https://github.com/matplotlib/matplotlib/blob/main/lib/matplotlib/mpl-data/sample_data/jacksboro_fault_dem.npz) · [Matplotlib. License and attribution terms](https://matplotlib.org/stable/project/license.html)

## Day 13

### What Pharmacology Reveals About Computational Control

Adaptive joint fitting saved 38 units over optimized fixed inquiries under the tight cap. Fresh x86 recordings raised the saving to 66. On fresh ARM recordings the fixed policy won by eight. The service histories also differed.

I retained the joint distribution of early status, late status and final supply separately for each possible pair of inquiries. These overlapping tables suffice for an adaptive two-stage policy even when the underlying tasks are dependent. The feasible order floor makes it possible to isolate how a guarantee changes the value of the data.

I collected 3,072 new batches of six tasks, split chronologically within each workload. At two training-derived deadlines I varied only the shortage limit. I charged all policies for backup, excess, shortage and each inquiry, verified every terminal choice by enumeration, and replayed held-out outcomes. Three interleaved timings include trace decoding, quantile estimation, fitting and replay. Acquisition and physical query latency are excluded.

A service can use its own deadline records to price a second inquiry and to determine whether additional modeling effort is justified under the applicable shortage limit.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 85,648 program checks. Both external hosts also collected fresh inputs.

Adaptive fitting and replay took 5.22 milliseconds against 5.30 for fixed inquiries on x86. On ARM the corresponding times were 5.07 and 5.04.

In the fresh compression and sorting measurements the smallest margin changed sign. At the two-unit cap, the adaptive and fixed procedures cost 19,687.4 and 19,753.4 units on the x86 recording. On the ARM recording they cost 19,404.4 and 19,396.4. The second question saved 66 units in one comparison and cost eight in the other. Independent fitting cost 19,931.4 and 19,568.4 respectively. The two machines supplied different service histories, so the contrast does not identify a processor effect. It does identify a practical decision. I can use the dependence between tasks while reserving the extra complexity of adaptive questioning for conditions where its incremental value is measurable.

| jobs | quantile | deadline_us | shortfallCap | policy | early | lateNo | lateYes | heldOut | loss | shortUnits | shortBatches | receipts | trainingLoss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| deflate | 0.6 | 1783 | 2 | one | 6 | 2 | 6 | 768 | 7297.8 | 75 | 54 | 768 | 7384.8 |
| deflate | 0.6 | 1783 | 2 | fixed | 1 | 2 | 2 | 768 | 6866.6 | 91 | 68 | 1536 | 6997.6 |
| deflate | 0.6 | 1783 | 2 | adaptive | 1 | 2 | 2 | 768 | 6866.6 | 91 | 68 | 1536 | 6997.6 |
| deflate | 0.6 | 1783 | 2 | independent | 1 | 2 | 2 | 768 | 6866.6 | 91 | 68 | 1536 | 6383.08659 |
| deflate | 0.8 | 2181 | 2 | one | 6 | 2 | 6 | 768 | 7767.8 | 32 | 21 | 768 | 7619.8 |
| deflate | 0.8 | 2181 | 2 | fixed | 1 | 2 | 2 | 768 | 6750.6 | 41 | 27 | 1536 | 6682.6 |
| deflate | 0.8 | 2181 | 2 | adaptive | 1 | 2 | 2 | 768 | 6750.6 | 41 | 27 | 1536 | 6682.6 |
| deflate | 0.8 | 2181 | 2 | independent | 1 | 2 | 2 | 768 | 6750.6 | 41 | 27 | 1536 | 6322.63687 |
| deflate | 0.6 | 1783 | 8 | one | 6 | 2 | 6 | 768 | 6859.8 | 109 | 73 | 768 | 7010.8 |
| deflate | 0.6 | 1783 | 8 | fixed | 1 | 2 | 2 | 768 | 6542.6 | 150 | 98 | 1536 | 6725.6 |
| deflate | 0.6 | 1783 | 8 | adaptive | 1 | 2 | 4 | 768 | 6562.6 | 158 | 94 | 1536 | 6667.6 |
| deflate | 0.6 | 1783 | 8 | independent | 2 | 2 | 5 | 768 | 6800.6 | 271 | 138 | 1536 | 5767.04914 |
| deflate | 0.8 | 2181 | 8 | one | 6 | 2 | 6 | 768 | 4915.8 | 165 | 72 | 768 | 5229.8 |
| deflate | 0.8 | 2181 | 8 | fixed | 1 | 2 | 2 | 768 | 4916.6 | 149 | 69 | 1536 | 5132.6 |
| deflate | 0.8 | 2181 | 8 | adaptive | 1 | 2 | 2 | 768 | 4916.6 | 149 | 69 | 1536 | 5132.6 |
| deflate | 0.8 | 2181 | 8 | independent | 6 | 2 | 6 | 768 | 5013.8 | 260 | 94 | 768 | 3615.82671 |
| sort | 0.6 | 2497 | 2 | one | 6 | 2 | 6 | 768 | 5998.8 | 49 | 41 | 768 | 6010.8 |
| sort | 0.6 | 2497 | 2 | fixed | 0 | 2 | 2 | 768 | 4661.6 | 42 | 25 | 1536 | 4621.6 |
| sort | 0.6 | 2497 | 2 | adaptive | 0 | 1 | 2 | 768 | 4635.6 | 34 | 17 | 1536 | 4573.6 |
| sort | 0.6 | 2497 | 2 | independent | 0 | 2 | 2 | 768 | 4807.6 | 66 | 41 | 1536 | 4463.37255 |
| sort | 0.8 | 3534 | 2 | one | 6 | 2 | 6 | 768 | 6097.8 | 19 | 13 | 768 | 6176.8 |
| sort | 0.8 | 3534 | 2 | fixed | 1 | 2 | 2 | 768 | 4014.6 | 42 | 42 | 1536 | 3871.6 |
| sort | 0.8 | 3534 | 2 | adaptive | 1 | 1 | 2 | 768 | 4002.6 | 36 | 36 | 1536 | 3843.6 |
| sort | 0.8 | 3534 | 2 | independent | 1 | 2 | 2 | 768 | 4002.6 | 57 | 51 | 1536 | 3642.04412 |
| sort | 0.6 | 2497 | 8 | one | 6 | 2 | 6 | 768 | 4872.8 | 90 | 41 | 768 | 4894.8 |
| sort | 0.6 | 2497 | 8 | fixed | 2 | 2 | 2 | 768 | 4553.6 | 104 | 55 | 1536 | 4501.6 |
| sort | 0.6 | 2497 | 8 | adaptive | 1 | 1 | 3 | 768 | 4405.6 | 62 | 54 | 1536 | 4433.6 |
| sort | 0.6 | 2497 | 8 | independent | 2 | 2 | 4 | 768 | 5865.6 | 287 | 197 | 1536 | 4305.15346 |
| sort | 0.8 | 3534 | 8 | one | 6 | 2 | 6 | 768 | 3907.8 | 91 | 72 | 768 | 3820.8 |
| sort | 0.8 | 3534 | 8 | fixed | 2 | 2 | 2 | 768 | 3432.6 | 106 | 86 | 1536 | 3281.6 |
| sort | 0.8 | 3534 | 8 | adaptive | 1 | 2 | 4 | 768 | 3340.6 | 55 | 49 | 1536 | 3179.6 |
| sort | 0.8 | 3534 | 8 | independent | 6 | 4 | 6 | 768 | 4709.8 | 300 | 139 | 768 | 2739.54307 |

[Previous experiment](Comparative_Research.md#day-13) · [Krause and Guestrin. Optimal Value of Information in Graphical Models](https://arxiv.org/abs/1401.3474) · [Mohammadivojdan, Merzifonluoglu and Geunes (2022). Procurement portfolio planning for a newsvendor with supplier delivery uncertainty](https://doi.org/10.1016/j.ejor.2021.05.026) · [Python. Time access and conversions, including perf_counter_ns](https://docs.python.org/3/library/time.html)

## Day 14

### Engineering Computation That Understands Its Own Condition

Every strategy used 290 clean questions across the 16 panels. Across 1,367 state and schedule pairs, minimizing the equal mixture used 7,194 questions, tying uniform-schedule optimization and improving on 7,223 for feasible balancing and 8,669 for clean optimization with the first minimizing split. Only two panels improved on balancing.

I used the remaining answer volume as a charge for each question, in addition to its familiar role as a feasibility bound. Combining that charge with the clean-path count yields an exact objective for a mixture of two disturbance models. Separate optimizations test whether a single tree reaches both minima.

I tested 12 constructed question menus in 16 menu and error-budget combinations. For each I solved the shortest deadline, replayed every admissible schedule, compared three exact objectives with a feasible volume-balancing strategy and repeated one menu without pruning at both error limits. Each interleaved timing includes finding the deadline, planning and replay. The uniform policy tied the mixture optimum and balancing tied its clean cost. No advantage is assigned for either tie.

The operator can distinguish a genuine tradeoff between routine and disturbed operation from an arbitrary choice among equally good clean policies.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 5,804 program checks.

Balancing took 5.26 milliseconds on x86 and 5.85 on ARM. The mixture calculation took 13.82 and 15.37. I would need enough decisions under the same menu to justify paying for that preparation.

| menu | states | lieCap | deadline | policy | cleanQuestions | scheduleQuestions | schedules | mixtureNumerator | mixtureDenominator | worst | statesSolved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 4 | 1 | 7 | balanced | 13 | 125 | 32 | 229 | 64 | 7 | 83 |
| 0 | 4 | 1 | 7 | clean | 13 | 141 | 32 | 245 | 64 | 7 | 215 |
| 0 | 4 | 1 | 7 | uniform | 13 | 125 | 32 | 229 | 64 | 7 | 215 |
| 0 | 4 | 1 | 7 | mixture | 13 | 125 | 32 | 229 | 64 | 7 | 215 |
| 0 | 4 | 2 | 11 | balanced | 17 | 1455 | 268 | 2594 | 536 | 11 | 465 |
| 0 | 4 | 2 | 11 | clean | 17 | 1888 | 268 | 3027 | 536 | 11 | 1109 |
| 0 | 4 | 2 | 11 | uniform | 17 | 1455 | 268 | 2594 | 536 | 11 | 1109 |
| 0 | 4 | 2 | 11 | mixture | 17 | 1455 | 268 | 2594 | 536 | 11 | 1109 |
| 1 | 4 | 1 | 5 | balanced | 15 | 101 | 24 | 191 | 48 | 5 | 89 |
| 1 | 4 | 1 | 5 | clean | 15 | 105 | 24 | 195 | 48 | 5 | 147 |
| 1 | 4 | 1 | 5 | uniform | 15 | 101 | 24 | 191 | 48 | 5 | 147 |
| 1 | 4 | 1 | 5 | mixture | 15 | 101 | 24 | 191 | 48 | 5 | 147 |
| 1 | 4 | 2 | 8 | balanced | 22 | 919 | 148 | 1733 | 296 | 8 | 317 |
| 1 | 4 | 2 | 8 | clean | 22 | 1042 | 148 | 1856 | 296 | 8 | 579 |
| 1 | 4 | 2 | 8 | uniform | 22 | 912 | 148 | 1726 | 296 | 8 | 579 |
| 1 | 4 | 2 | 8 | mixture | 22 | 912 | 148 | 1726 | 296 | 8 | 579 |
| 2 | 4 | 1 | 5 | balanced | 12 | 92 | 24 | 164 | 48 | 5 | 64 |
| 2 | 4 | 1 | 5 | clean | 12 | 94 | 24 | 166 | 48 | 5 | 85 |
| 2 | 4 | 1 | 5 | uniform | 12 | 92 | 24 | 164 | 48 | 5 | 85 |
| 2 | 4 | 1 | 5 | mixture | 12 | 92 | 24 | 164 | 48 | 5 | 85 |
| 2 | 4 | 2 | 8 | balanced | 16 | 820 | 148 | 1412 | 296 | 8 | 399 |
| 2 | 4 | 2 | 8 | clean | 16 | 885 | 148 | 1477 | 296 | 8 | 532 |
| 2 | 4 | 2 | 8 | uniform | 16 | 820 | 148 | 1412 | 296 | 8 | 532 |
| 2 | 4 | 2 | 8 | mixture | 16 | 820 | 148 | 1412 | 296 | 8 | 532 |
| 3 | 5 | 1 | 9 | balanced | 19 | 224 | 50 | 414 | 100 | 9 | 364 |
| 3 | 5 | 1 | 9 | clean | 19 | 263 | 50 | 453 | 100 | 9 | 955 |
| 3 | 5 | 1 | 9 | uniform | 19 | 224 | 50 | 414 | 100 | 9 | 955 |
| 3 | 5 | 1 | 9 | mixture | 19 | 224 | 50 | 414 | 100 | 9 | 955 |
| 4 | 5 | 1 | 6 | balanced | 20 | 159 | 35 | 299 | 70 | 6 | 114 |
| 4 | 5 | 1 | 6 | clean | 20 | 167 | 35 | 307 | 70 | 6 | 175 |
| 4 | 5 | 1 | 6 | uniform | 20 | 159 | 35 | 299 | 70 | 6 | 175 |
| 4 | 5 | 1 | 6 | mixture | 20 | 159 | 35 | 299 | 70 | 6 | 175 |
| 5 | 5 | 1 | 7 | balanced | 19 | 176 | 40 | 328 | 80 | 7 | 122 |
| 5 | 5 | 1 | 7 | clean | 19 | 196 | 40 | 348 | 80 | 7 | 317 |
| 5 | 5 | 1 | 7 | uniform | 19 | 176 | 40 | 328 | 80 | 7 | 317 |
| 5 | 5 | 1 | 7 | mixture | 19 | 176 | 40 | 328 | 80 | 7 | 317 |
| 5 | 5 | 2 | 11 | balanced | 24 | 2013 | 335 | 3621 | 670 | 11 | 735 |
| 5 | 5 | 2 | 11 | clean | 24 | 2649 | 335 | 4257 | 670 | 11 | 1757 |
| 5 | 5 | 2 | 11 | uniform | 24 | 1991 | 335 | 3599 | 670 | 11 | 1757 |
| 5 | 5 | 2 | 11 | mixture | 24 | 1991 | 335 | 3599 | 670 | 11 | 1757 |
| 6 | 5 | 1 | 7 | balanced | 17 | 168 | 40 | 304 | 80 | 7 | 301 |
| 6 | 5 | 1 | 7 | clean | 17 | 181 | 40 | 317 | 80 | 7 | 500 |
| 6 | 5 | 1 | 7 | uniform | 17 | 168 | 40 | 304 | 80 | 7 | 500 |
| 6 | 5 | 1 | 7 | mixture | 17 | 168 | 40 | 304 | 80 | 7 | 500 |
| 7 | 5 | 1 | 7 | balanced | 17 | 166 | 40 | 302 | 80 | 7 | 292 |
| 7 | 5 | 1 | 7 | clean | 17 | 181 | 40 | 317 | 80 | 7 | 572 |
| 7 | 5 | 1 | 7 | uniform | 17 | 166 | 40 | 302 | 80 | 7 | 572 |
| 7 | 5 | 1 | 7 | mixture | 17 | 166 | 40 | 302 | 80 | 7 | 572 |
| 8 | 5 | 1 | 7 | balanced | 17 | 166 | 40 | 302 | 80 | 7 | 345 |
| 8 | 5 | 1 | 7 | clean | 17 | 181 | 40 | 317 | 80 | 7 | 648 |
| 8 | 5 | 1 | 7 | uniform | 17 | 166 | 40 | 302 | 80 | 7 | 648 |
| 8 | 5 | 1 | 7 | mixture | 17 | 166 | 40 | 302 | 80 | 7 | 648 |
| 9 | 5 | 1 | 6 | balanced | 17 | 148 | 35 | 267 | 70 | 6 | 109 |
| 9 | 5 | 1 | 6 | clean | 17 | 154 | 35 | 273 | 70 | 6 | 352 |
| 9 | 5 | 1 | 6 | uniform | 17 | 148 | 35 | 267 | 70 | 6 | 352 |
| 9 | 5 | 1 | 6 | mixture | 17 | 148 | 35 | 267 | 70 | 6 | 352 |
| 10 | 6 | 1 | 9 | balanced | 23 | 273 | 60 | 503 | 120 | 9 | 1413 |
| 10 | 6 | 1 | 9 | clean | 23 | 314 | 60 | 544 | 120 | 9 | 2540 |
| 10 | 6 | 1 | 9 | uniform | 23 | 273 | 60 | 503 | 120 | 9 | 2540 |
| 10 | 6 | 1 | 9 | mixture | 23 | 273 | 60 | 503 | 120 | 9 | 2540 |
| 11 | 6 | 1 | 7 | balanced | 22 | 218 | 48 | 394 | 96 | 7 | 264 |
| 11 | 6 | 1 | 7 | clean | 22 | 228 | 48 | 404 | 96 | 7 | 691 |
| 11 | 6 | 1 | 7 | uniform | 22 | 218 | 48 | 394 | 96 | 7 | 691 |
| 11 | 6 | 1 | 7 | mixture | 22 | 218 | 48 | 394 | 96 | 7 | 691 |

[Previous experiment](Comparative_Research.md#day-14) · [Searching with lies. Surveys in Combinatorics (1995)](https://www.cambridge.org/core/books/abs/surveys-in-combinatorics-1995/searching-with-lies/405DD0E070F1B77D0DD9EE82ED257147) · [Cicalese, Laber and Saettler (2014). Diagnosis determination. Decision trees optimizing simultaneously worst and expected testing cost](https://proceedings.mlr.press/v32/cicalese14.html) · [Strategies for the Rényi–Ulam game with fixed number of lies](https://www.sciencedirect.com/science/article/pii/S0304397503005814)

## Day 15

### The Mathematics of Coordinated Computational Function

Across 600 edits, extending on the request side took 521 searches against 674 for the retained-cover control and 1,040 for warm repair alone. It examined 762,400 edge entries against 993,631 for the cover control at identical counts. Extending on the provider side cost one additional search, and the timing order varied.

I turned a cover that fails on an added edge into a valid, possibly loose bound by inserting either endpoint. Equality with the repaired matching makes the enlarged cover exact. The experiment separates the value of a retained proof before search from its value during successful repair.

I built directed import relationships from three public Python distributions, assigned separate requester and provider roles, and made two sequences of 100 paired edits per graph. All four methods used the same starting rule and breadth-first repair. I checked every retained cover and used an independent reverse-order depth-first solve at 30 checkpoints. Three interleaved timings include graph copying, initial matching, edit generation, updates and count recording. Extraction and independent audits are separate.

An allocation engine can finish a successful update as soon as it delivers the count certified by the current cover. The specific endpoint chosen can affect the cost of future changes.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 3,946,015 program checks.

The two extensions changed places. The request-side calculation took 4.13 milliseconds against 4.42 on x86 and 5.04 against 4.86 on ARM. Both beat the retained-cover totals of 5.13 and 6.28.

| graph | edits | strategy | requests | providers | edges | updates | sumGrants | changedGrants | searches | augmentations | edgeVisits | skipped | earlyStops |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pandas | firstImport | warm | 270 | 289 | 2582 | 100 | 21215 | 19 | 157 | 56 | 97927 | 0 | 0 |
| pandas | firstImport | cover | 270 | 289 | 2582 | 100 | 21215 | 19 | 86 | 56 | 52459 | 71 | 0 |
| pandas | firstImport | extendLeft | 270 | 289 | 2582 | 100 | 21215 | 19 | 67 | 56 | 40282 | 71 | 19 |
| pandas | firstImport | extendRight | 270 | 289 | 2582 | 100 | 21215 | 19 | 68 | 56 | 40915 | 70 | 19 |
| pandas | uniform | warm | 270 | 289 | 2582 | 100 | 21922 | 26 | 171 | 70 | 103493 | 0 | 0 |
| pandas | uniform | cover | 270 | 289 | 2582 | 100 | 21922 | 26 | 117 | 70 | 67694 | 54 | 0 |
| pandas | uniform | extendLeft | 270 | 289 | 2582 | 100 | 21922 | 26 | 89 | 70 | 48961 | 54 | 28 |
| pandas | uniform | extendRight | 270 | 289 | 2582 | 100 | 21922 | 26 | 89 | 70 | 48961 | 54 | 28 |
| scipy | firstImport | warm | 512 | 552 | 1931 | 100 | 27855 | 13 | 144 | 43 | 104868 | 0 | 0 |
| scipy | firstImport | cover | 512 | 552 | 1931 | 100 | 27855 | 13 | 75 | 43 | 47382 | 69 | 0 |
| scipy | firstImport | extendLeft | 512 | 552 | 1931 | 100 | 27855 | 13 | 56 | 43 | 31569 | 69 | 19 |
| scipy | firstImport | extendRight | 512 | 552 | 1931 | 100 | 27855 | 13 | 56 | 43 | 31569 | 69 | 19 |
| scipy | uniform | warm | 512 | 552 | 1931 | 100 | 29314 | 46 | 180 | 79 | 108733 | 0 | 0 |
| scipy | uniform | cover | 512 | 552 | 1931 | 100 | 29314 | 46 | 139 | 79 | 76734 | 41 | 0 |
| scipy | uniform | extendLeft | 512 | 552 | 1931 | 100 | 29314 | 46 | 93 | 79 | 40963 | 41 | 46 |
| scipy | uniform | extendRight | 512 | 552 | 1931 | 100 | 29314 | 46 | 93 | 79 | 40963 | 41 | 46 |
| sympy | firstImport | warm | 783 | 698 | 7074 | 100 | 56237 | 11 | 185 | 84 | 581636 | 0 | 0 |
| sympy | firstImport | cover | 783 | 698 | 7074 | 100 | 56237 | 11 | 107 | 84 | 307713 | 78 | 0 |
| sympy | firstImport | extendLeft | 783 | 698 | 7074 | 100 | 56237 | 11 | 94 | 84 | 262343 | 78 | 13 |
| sympy | firstImport | extendRight | 783 | 698 | 7074 | 100 | 56237 | 11 | 94 | 84 | 262343 | 78 | 13 |
| sympy | uniform | warm | 783 | 698 | 7074 | 100 | 57365 | 25 | 203 | 102 | 637304 | 0 | 0 |
| sympy | uniform | cover | 783 | 698 | 7074 | 100 | 57365 | 25 | 150 | 102 | 441649 | 53 | 0 |
| sympy | uniform | extendLeft | 783 | 698 | 7074 | 100 | 57365 | 25 | 122 | 102 | 338282 | 53 | 28 |
| sympy | uniform | extendRight | 783 | 698 | 7074 | 100 | 57365 | 25 | 122 | 102 | 338282 | 53 | 28 |

[Previous experiment](Comparative_Research.md#day-15) · [Dynamic Matching Algorithms in Practice (2020)](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESA.2020.58) · [SciPy. Maximum bipartite matching and the minimum vertex cover relation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csgraph.maximum_bipartite_matching.html) · [pandas 2.2.3 release](https://pypi.org/project/pandas/2.2.3/) · [SciPy 1.17.0 release](https://pypi.org/project/scipy/1.17.0/) · [SymPy 1.14.0 release](https://pypi.org/project/sympy/1.14.0/)

## Day 16

### The Architecture of Computational Self-Preservation

Both methods agreed on 36 refusals and 220 minimum bills. At width five the large panel used 71,340 balanced evaluations against 467,576 boundary evaluations. At width two the comparison reversed to 4,731 against 397.

Integer programming already exploits small supports, discrepancy and convolution. I specialize balanced splitting to the exact number of available compression groups, account for the two initial hot entries and prove that only the last K totals need examination when the cheapest width overfills the inventory.

The 256 new instances combine four width limits, two inventory ranges and 32 price and deadline draws per cell. I alternate method order across four passes from numeric inputs through feasibility and minimum bill. A full table checks all 128 smaller cases and 300 extra cases, with action-level replay for the latter below seven cold entries. Counts measure boundary bills or balanced split evaluations and direct cases, which differ in cost.

The same planner can choose a calculation based on scratch width. The evidence favors keeping the short boundary scan for narrow menus and testing the balanced calculation when more widths are available.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 1,340 program checks.

Balancing took 9.72 milliseconds against 16.88 for the boundary search on x86 and 10.28 against 14.94 on ARM. The reversal at narrow widths remains visible in the individual trials.

| widths | inventory | problems | infeasible | deadline_raises_bill | boundary_evaluations | balanced_evaluations | max_balanced | feasible_cost_sum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | small | 32 | 3 | 14 | 393 | 860 | 158 | 8785 |
| 2 | large | 32 | 6 | 6 | 397 | 4731 | 836 | 1847559379 |
| 3 | small | 32 | 4 | 12 | 2393 | 2413 | 301 | 7337 |
| 3 | large | 32 | 3 | 10 | 3184 | 20020 | 1794 | 2604158626 |
| 4 | small | 32 | 5 | 6 | 18421 | 3641 | 498 | 5358 |
| 4 | large | 32 | 7 | 10 | 31860 | 23060 | 3070 | 2331597462 |
| 5 | small | 32 | 4 | 6 | 185765 | 4353 | 451 | 5562 |
| 5 | large | 32 | 4 | 3 | 467576 | 71340 | 4765 | 2592410860 |

[Previous experiment](Comparative_Research.md#day-16) · [Axiotis and Tzamos. Capacitated Dynamic Programming. Faster Knapsack and Graph Algorithms](https://drops.dagstuhl.de/storage/00lipics/lipics-vol132-icalp2019/LIPIcs.ICALP.2019.19/LIPIcs.ICALP.2019.19.pdf) · [Jansen and Rohwedder. On Integer Programming, Discrepancy, and Convolution](https://arxiv.org/abs/1803.04744) · [Aliev and colleagues. The Support of Integer Optimal Solutions](https://arxiv.org/abs/1712.08923)

## Day 17

### When Performance Conceals the Progressive Loss of Capability

Pruning reduced attempted starts from 148,425 to 49,126 at the same weighted optima as the full table. On the one-page digits panel the weighted layout decoded 184 row equivalents against 264 with unweighted planning. Moving the heavy reads to the other end changed those numbers to 232 and 184.

Resource-constrained path algorithms already discard dominated labels. I apply that rule to page-aligned compressed layouts under row-specific demand, then price the same installed layout after the frequent reads migrate.

In six panels I compare the best feasible fixed width, an unweighted variable plan, the full weighted table and the weighted table with dominance pruning. Each starts from the same reduced sample and pays for compression, lookup preparation, layout, in-memory writing and checked recovery over four rotated passes. A further check permits every integer sector offset up to the next page. Reversed demand is rescored from the installed block map.

An operator can separate two choices. The search can safely discard entire layout histories, while the selected layout can still lose its advantage if the wrong rows become popular.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 96 program checks.

The pruned planner took 7.62 milliseconds against 9.70 for the full table on x86 and 9.98 against 12.00 on ARM. These measurements include one use of the layout.

| sample | page_cap | workload | planner | budget_pages | stored_pages | transfers | decoded_rows | max_read_pages | reversed_transfers | reversed_decoded | tried_starts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| portrait | 1 | tail | fixed | 14 | 14 | 152 | 304 | 1 | 152 | 304 | 336 |
| portrait | 1 | tail | uniform | 14 | 14 | 152 | 304 | 1 | 152 | 304 | 8890 |
| portrait | 1 | tail | dense | 14 | 14 | 152 | 304 | 1 | 152 | 320 | 23579 |
| portrait | 1 | tail | frontier | 14 | 14 | 152 | 304 | 1 | 152 | 320 | 8766 |
| portrait | 2 | flat | fixed | 12 | 12 | 110 | 328 | 2 | 110 | 328 | 753 |
| portrait | 2 | flat | uniform | 12 | 12 | 56 | 232 | 1 | 56 | 232 | 8828 |
| portrait | 2 | flat | dense | 12 | 12 | 56 | 232 | 1 | 56 | 232 | 26202 |
| portrait | 2 | flat | frontier | 12 | 12 | 56 | 232 | 1 | 56 | 232 | 8828 |
| portrait | 2 | tail | fixed | 12 | 12 | 286 | 840 | 2 | 302 | 904 | 747 |
| portrait | 2 | tail | uniform | 12 | 12 | 152 | 712 | 1 | 152 | 424 | 8828 |
| portrait | 2 | tail | dense | 12 | 12 | 152 | 616 | 1 | 152 | 424 | 26202 |
| portrait | 2 | tail | frontier | 12 | 12 | 152 | 616 | 1 | 152 | 424 | 8756 |
| digits | 1 | tail | fixed | 12 | 12 | 152 | 724 | 1 | 152 | 756 | 368 |
| digits | 1 | tail | uniform | 12 | 12 | 152 | 264 | 1 | 152 | 184 | 7057 |
| digits | 1 | tail | dense | 12 | 12 | 152 | 184 | 1 | 152 | 232 | 23826 |
| digits | 1 | tail | frontier | 12 | 12 | 152 | 184 | 1 | 152 | 232 | 6712 |
| digits | 2 | flat | fixed | 11 | 11 | 68 | 112 | 2 | 68 | 112 | 694 |
| digits | 2 | flat | uniform | 11 | 11 | 58 | 106 | 2 | 58 | 106 | 8108 |
| digits | 2 | flat | dense | 11 | 11 | 58 | 106 | 2 | 58 | 106 | 24308 |
| digits | 2 | flat | frontier | 11 | 11 | 58 | 106 | 2 | 58 | 106 | 8108 |
| digits | 2 | tail | fixed | 11 | 11 | 164 | 304 | 2 | 196 | 304 | 693 |
| digits | 2 | tail | uniform | 11 | 11 | 154 | 282 | 2 | 154 | 274 | 8108 |
| digits | 2 | tail | dense | 11 | 11 | 154 | 274 | 2 | 154 | 274 | 24308 |
| digits | 2 | tail | frontier | 11 | 11 | 154 | 274 | 2 | 154 | 274 | 7956 |

[Previous experiment](Comparative_Research.md#day-17) · [h5py. Datasets, chunked storage and compression](https://docs.h5py.org/en/stable/high/dataset.html) · [A parallel pull labelling algorithm for the resource constrained shortest path problem](https://arxiv.org/abs/2511.01397) · [Matplotlib. Clipping images with patches. The sample file grace_hopper.jpg supplies the portrait, converted to grayscale and quantized here](https://matplotlib.org/stable/gallery/images_contours_and_fields/image_clip_path.html) · [Alpaydin and Kaynak. Optical Recognition of Handwritten Digits, UCI Machine Learning Repository. Label-free subsets via scikit-learn, CC BY 4.0](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits)

## Day 18

### The Science of Computational Reconstruction

With a change in the very last byte of the digits receipt, subdivision inspected 24,448 word pairs and the cursor inspected 8,192. A change at the first byte required 8,184 and 8,177. The direct row scan tied the cursor on word comparisons in every main panel.

Completion records and first-mismatch primitives are established. I combine them to derive an exact comparison count for every mismatch position under ordered access and expose a nearly threefold reread penalty hidden by the count of individually classified records.

Two 32,768-byte receipts each undergo seven perturbation patterns, compared by a linear row scan, 64-row blocks, recursive subdivision to eight rows, and a first-mismatch cursor. Each of eight rotated passes includes three independent preparations, receipt copies, perturbations and complete output arrays. A byte-level oracle checks every disposition. Another 71 lengths exercise multiple differences and uneven splits.

The receiver can use the position already discovered while comparing a region. A small number of individual record checks alone gives a poor basis for choosing a recovery procedure.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 3,980 program checks.

The cursor and direct scan took 2.57 and 2.60 milliseconds on x86. The order reversed on ARM at 3.35 and 3.27. I see little reason to distinguish these two on speed in this sample.

| sample | difference | method | rows | words_per_row | conflicts | individual_row_tests | region_tests | word_pairs_compared | optimum_word_pairs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| portrait | clean | linear | 128 | 64 | 0 | 128 | 0 | 8192 | 8192 |
| portrait | clean | split | 128 | 64 | 0 | 0 | 1 | 8192 | 8192 |
| portrait | clean | blocks | 128 | 64 | 0 | 0 | 2 | 8192 | 8192 |
| portrait | clean | cursor | 128 | 64 | 0 | 0 | 1 | 8192 | 8192 |
| portrait | first | linear | 128 | 64 | 1 | 128 | 0 | 8129 | 8129 |
| portrait | first | split | 128 | 64 | 1 | 8 | 9 | 8134 | 8129 |
| portrait | first | blocks | 128 | 64 | 1 | 64 | 2 | 8130 | 8129 |
| portrait | first | cursor | 128 | 64 | 1 | 0 | 2 | 8129 | 8129 |
| portrait | last | linear | 128 | 64 | 1 | 128 | 0 | 8192 | 8192 |
| portrait | last | split | 128 | 64 | 1 | 8 | 9 | 24064 | 8192 |
| portrait | last | blocks | 128 | 64 | 1 | 64 | 2 | 12288 | 8192 |
| portrait | last | cursor | 128 | 64 | 1 | 0 | 1 | 8192 | 8192 |
| portrait | spread | linear | 128 | 64 | 8 | 128 | 0 | 8040 | 8040 |
| portrait | spread | split | 128 | 64 | 8 | 64 | 31 | 19345 | 8040 |
| portrait | spread | blocks | 128 | 64 | 8 | 128 | 2 | 9014 | 8040 |
| portrait | spread | cursor | 128 | 64 | 8 | 0 | 9 | 8040 | 8040 |
| portrait | cluster | linear | 128 | 64 | 8 | 128 | 0 | 7938 | 7938 |
| portrait | cluster | split | 128 | 64 | 8 | 8 | 9 | 12119 | 7938 |
| portrait | cluster | blocks | 128 | 64 | 8 | 64 | 2 | 7955 | 7938 |
| portrait | cluster | cursor | 128 | 64 | 8 | 0 | 9 | 7938 | 7938 |
| portrait | all-first | linear | 128 | 64 | 128 | 128 | 0 | 128 | 128 |
| portrait | all-first | split | 128 | 64 | 128 | 128 | 31 | 159 | 128 |
| portrait | all-first | blocks | 128 | 64 | 128 | 128 | 2 | 130 | 128 |
| portrait | all-first | cursor | 128 | 64 | 128 | 0 | 128 | 128 | 128 |
| portrait | all-last | linear | 128 | 64 | 128 | 128 | 0 | 8192 | 8192 |
| portrait | all-last | split | 128 | 64 | 128 | 128 | 31 | 10176 | 8192 |
| portrait | all-last | blocks | 128 | 64 | 128 | 128 | 2 | 8320 | 8192 |
| portrait | all-last | cursor | 128 | 64 | 128 | 0 | 128 | 8192 | 8192 |
| digits | clean | linear | 512 | 16 | 0 | 512 | 0 | 8192 | 8192 |
| digits | clean | split | 512 | 16 | 0 | 0 | 1 | 8192 | 8192 |
| digits | clean | blocks | 512 | 16 | 0 | 0 | 8 | 8192 | 8192 |
| digits | clean | cursor | 512 | 16 | 0 | 0 | 1 | 8192 | 8192 |
| digits | first | linear | 512 | 16 | 1 | 512 | 0 | 8177 | 8177 |
| digits | first | split | 512 | 16 | 1 | 8 | 13 | 8184 | 8177 |
| digits | first | blocks | 512 | 16 | 1 | 64 | 8 | 8178 | 8177 |
| digits | first | cursor | 512 | 16 | 1 | 0 | 2 | 8177 | 8177 |
| digits | last | linear | 512 | 16 | 1 | 512 | 0 | 8192 | 8192 |
| digits | last | split | 512 | 16 | 1 | 8 | 13 | 24448 | 8192 |
| digits | last | blocks | 512 | 16 | 1 | 64 | 8 | 9216 | 8192 |
| digits | last | cursor | 512 | 16 | 1 | 0 | 1 | 8192 | 8192 |
| digits | spread | linear | 512 | 16 | 32 | 512 | 0 | 7968 | 7968 |
| digits | spread | split | 512 | 16 | 32 | 256 | 127 | 19585 | 7968 |
| digits | spread | blocks | 512 | 16 | 32 | 512 | 8 | 8984 | 7968 |
| digits | spread | cursor | 512 | 16 | 32 | 0 | 33 | 7968 | 7968 |
| digits | cluster | linear | 512 | 16 | 32 | 512 | 0 | 7944 | 7944 |
| digits | cluster | split | 512 | 16 | 32 | 32 | 15 | 12067 | 7944 |
| digits | cluster | blocks | 512 | 16 | 32 | 64 | 8 | 7945 | 7944 |
| digits | cluster | cursor | 512 | 16 | 32 | 0 | 33 | 7944 | 7944 |
| digits | all-first | linear | 512 | 16 | 512 | 512 | 0 | 512 | 512 |
| digits | all-first | split | 512 | 16 | 512 | 512 | 127 | 639 | 512 |
| digits | all-first | blocks | 512 | 16 | 512 | 512 | 8 | 520 | 512 |
| digits | all-first | cursor | 512 | 16 | 512 | 0 | 512 | 512 | 512 |
| digits | all-last | linear | 512 | 16 | 512 | 512 | 0 | 8192 | 8192 |
| digits | all-last | split | 512 | 16 | 512 | 512 | 127 | 10224 | 8192 |
| digits | all-last | blocks | 512 | 16 | 512 | 512 | 8 | 8320 | 8192 |
| digits | all-last | cursor | 512 | 16 | 512 | 0 | 512 | 8192 | 8192 |

[Previous experiment](Comparative_Research.md#day-18) · [Lee and colleagues. Implementing Linearizability at Large Scale and Low Latency](https://web.eecs.umich.edu/~manosk/assets/papers/rifl.pdf) · [Oracle. Java Arrays.mismatch, first differing position](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/Arrays.html) · [Matplotlib. Clipping images with patches. The sample file grace_hopper.jpg supplies the portrait, converted to grayscale and quantized here](https://matplotlib.org/stable/gallery/images_contours_and_fields/image_clip_path.html) · [Alpaydin and Kaynak. Optical Recognition of Handwritten Digits, UCI Machine Learning Repository. Label-free subsets via scikit-learn, CC BY 4.0](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits)

## Day 19

### Intelligence in the Distribution of Finite Resources

The single-path test certified 275 of 640 proposals. The equality graph recovered 146 more, and all 219 failures had a strictly positive gap under full optimization. In rounded four-change Iris matching the extra test recovered 52 of 64 proposals, against zero on both unrounded digit panels.

The Hungarian equality graph is classical. My additional step lifts prices from the small assignment between revised jobs and vacancies to all original slots through the reverse distance tables. This gives a necessary and sufficient test for the relaxed bound, including alternative paths and alternative vacancy pairings.

Ten batches of 64 revisions and ten single-revision controls use forty jobs with two or four changed rows. I compare direct incremental Hungarian repair, the single-path certificate with repair, and the lifted equality test with repair over three rotating passes. Timing includes cost construction, the original assignment, reverse searches where needed, all revisions, fallbacks and outcome checks. Fresh optimizations and 180 small subset-based optima provide separate controls. The groups used different proposal draws. The comparison between cost types cannot isolate a rounding effect.

A planner can distinguish a poor choice among tied paths from a genuine need to exceed the announced lower price. The test can also be skipped where ties seldom save an assignment.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 6,210 program checks.

The extra equality check raised the time from 8.13 to 8.18 milliseconds on x86 and from 9.00 to 9.44 on ARM. Full repair took 8.63 and 9.58. The extra information was a proof that the price really had to rise.

| data | cost | n | changed | proposals | disjoint | rerouted | positive_gap | sum_gap | max_gap | sum_optima | direct_relaxations | bound_relaxations | tight_tests | fallback_relaxations |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| iris | queue | 40 | 2 | 64 | 16 | 7 | 41 | 726 | 98 | 2363396 | 91450 | 12028 | 27747 | 65473 |
| iris | queue | 40 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 35963 | 931 | 1646 | 0 | 0 |
| iris | queue | 40 | 4 | 64 | 27 | 2 | 35 | 1070 | 190 | 2343495 | 108388 | 45209 | 24140 | 69324 |
| iris | queue | 40 | 4 | 1 | 0 | 0 | 1 | 4 | 4 | 38411 | 1998 | 3331 | 572 | 1998 |
| iris | square | 40 | 2 | 64 | 46 | 1 | 17 | 394 | 72 | 347035 | 79056 | 12015 | 7938 | 25946 |
| iris | square | 40 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 4095 | 119 | 1646 | 0 | 0 |
| iris | square | 40 | 4 | 64 | 38 | 2 | 24 | 1000 | 148 | 300386 | 94755 | 45156 | 11585 | 38754 |
| iris | square | 40 | 4 | 1 | 0 | 1 | 0 | 0 | 0 | 4751 | 850 | 3329 | 572 | 0 |
| iris | rounded | 40 | 2 | 64 | 28 | 36 | 0 | 0 | 0 | 3307 | 61731 | 11978 | 20371 | 0 |
| iris | rounded | 40 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 49 | 782 | 1646 | 0 | 0 |
| iris | rounded | 40 | 4 | 64 | 3 | 52 | 9 | 14 | 3 | 2958 | 66556 | 44911 | 56402 | 13639 |
| iris | rounded | 40 | 4 | 1 | 0 | 1 | 0 | 0 | 0 | 27 | 544 | 3323 | 966 | 0 |
| digits | square | 40 | 2 | 64 | 53 | 0 | 11 | 1114 | 260 | 2342254 | 47950 | 12011 | 2537 | 8970 |
| digits | square | 40 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 36949 | 757 | 1646 | 0 | 0 |
| digits | square | 40 | 4 | 64 | 29 | 0 | 35 | 3856 | 574 | 2351809 | 99247 | 45122 | 12595 | 59638 |
| digits | square | 40 | 4 | 1 | 1 | 0 | 0 | 0 | 0 | 37014 | 1406 | 3325 | 0 | 0 |
| digits | rounded | 40 | 2 | 64 | 30 | 20 | 14 | 14 | 1 | 3627 | 46573 | 11978 | 14471 | 11286 |
| digits | rounded | 40 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 55 | 371 | 1646 | 0 | 0 |
| digits | rounded | 40 | 4 | 64 | 5 | 26 | 33 | 45 | 4 | 3629 | 91624 | 44923 | 46252 | 50705 |
| digits | rounded | 40 | 4 | 1 | 0 | 0 | 1 | 1 | 1 | 53 | 1198 | 3325 | 296 | 1198 |

[Previous experiment](Comparative_Research.md#day-19) · [Mills-Tettey, Stentz and Dias. The Dynamic Hungarian Algorithm for the Assignment Problem with Changing Costs](https://publications.ri.cmu.edu/the-dynamic-hungarian-algorithm-for-the-assignment-problem-with-changing-costs) · [Dynamic Hungarian technical report. Feasible labels and the equality subgraph](https://www.cs.cmu.edu/~gertrude/dyn_assign_techreport.pdf) · [Fisher. Iris, UCI Machine Learning Repository. Label-free measurements rescaled to tenths via scikit-learn, CC BY 4.0](https://archive.ics.uci.edu/dataset/53/iris) · [Alpaydin and Kaynak. Optical Recognition of Handwritten Digits, UCI Machine Learning Repository. Label-free subsets via scikit-learn, CC BY 4.0](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits)

## Day 20

### How Integrated Mechanisms Generate New Capabilities

Across 22,541 requests grouped expansions fell from 27,275 to 10,614 after peeling and 10,210 after merging equivalent neighborhoods. Bidirectional expansions fell from 25,368 to 12,236 and 12,056. At lag 83 in the algebra trace the interaction from peeling was negative by 3,580 expansions, even though both methods benefited.

Degree-one removal and equivalent-neighborhood compression have precedents in centrality work. I preserve the distinction between an original branch attachment and its compressed representative, then measure how the interaction of search grouping and reduction changes on observed event sequences.

I captured calls during a warmed symbolic factorization and workbook write. Distances between terminal events at three lags were answered by smaller-frontier bidirectional search and greedy grouped search on the full graph, the peeled graph and a graph also merging equal open neighborhoods. Six rotated passes include construction, compression, request deduplication, search and ordered output. All-pairs breadth-first search provides a separate reference. Every four-vertex simple graph supplies additional controls.

An architect can track expansion counts by the requested separation. Aggregation hides a reversal even within one application, and the number of launched searches can favor the method that visits more vertices.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 344 program checks. Both external hosts also collected fresh inputs.

For grouped search the peeled graph took 2.79 milliseconds against 3.85 on x86 and 3.60 against 4.83 on ARM. Adding the neighborhood test raised the peeled figures to 3.27 and 4.24.

The fresh algebra and spreadsheet traces agreed across the two external hosts. For grouped search, the unmodified graph required 36,671 expansions. Peeling reduced that figure to 14,771 and merging equivalent neighborhoods brought it to 14,055. The last reduction was the smaller purchase. On the fixed recordings, the time to identify and process those neighborhoods outweighed the additional saving on both machines.

| trace | lag | requests | reduction | search | vertices | peeled | twins | bysamebranch | bytwin | searches | expansions | neighbor_probes | distance_sum |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| algebra | 1 | 5499 | raw | pair | 226 | 0 | 0 | 1233 | 0 | 171 | 593 | 2549 | 9829 |
| algebra | 1 | 5499 | raw | group | 226 | 0 | 0 | 1233 | 0 | 37 | 1615 | 6108 | 9829 |
| algebra | 1 | 5499 | peel | pair | 226 | 89 | 0 | 2114 | 0 | 126 | 340 | 1591 | 9829 |
| algebra | 1 | 5499 | peel | group | 226 | 89 | 0 | 2114 | 0 | 25 | 595 | 2534 | 9829 |
| algebra | 1 | 5499 | twins | pair | 226 | 89 | 4 | 2114 | 0 | 126 | 340 | 1534 | 9829 |
| algebra | 1 | 5499 | twins | group | 226 | 89 | 4 | 2114 | 0 | 25 | 572 | 2435 | 9829 |
| algebra | 11 | 5489 | raw | pair | 226 | 0 | 0 | 945 | 0 | 329 | 2249 | 9122 | 13790 |
| algebra | 11 | 5489 | raw | group | 226 | 0 | 0 | 945 | 0 | 42 | 4014 | 14409 | 13790 |
| algebra | 11 | 5489 | peel | pair | 226 | 89 | 0 | 1162 | 0 | 215 | 1097 | 4798 | 13790 |
| algebra | 11 | 5489 | peel | group | 226 | 89 | 0 | 1162 | 0 | 29 | 1367 | 5588 | 13790 |
| algebra | 11 | 5489 | twins | pair | 226 | 89 | 4 | 1162 | 0 | 215 | 1095 | 4685 | 13790 |
| algebra | 11 | 5489 | twins | group | 226 | 89 | 4 | 1162 | 0 | 29 | 1324 | 5387 | 13790 |
| algebra | 83 | 5417 | raw | pair | 226 | 0 | 0 | 906 | 0 | 602 | 13803 | 53111 | 19136 |
| algebra | 83 | 5417 | raw | group | 226 | 0 | 0 | 906 | 0 | 44 | 6820 | 23287 | 19136 |
| algebra | 83 | 5417 | peel | pair | 226 | 89 | 0 | 1034 | 0 | 358 | 5415 | 23203 | 19136 |
| algebra | 83 | 5417 | peel | group | 226 | 89 | 0 | 1034 | 0 | 29 | 2012 | 8305 | 19136 |
| algebra | 83 | 5417 | twins | pair | 226 | 89 | 4 | 1034 | 0 | 358 | 5371 | 22616 | 19136 |
| algebra | 83 | 5417 | twins | group | 226 | 89 | 4 | 1034 | 0 | 29 | 1953 | 8027 | 19136 |
| workbook | 1 | 2076 | raw | pair | 317 | 0 | 0 | 785 | 0 | 218 | 994 | 4725 | 3551 |
| workbook | 1 | 2076 | raw | group | 317 | 0 | 0 | 785 | 0 | 51 | 2217 | 9812 | 3551 |
| workbook | 1 | 2076 | peel | pair | 317 | 106 | 0 | 922 | 0 | 168 | 657 | 3455 | 3551 |
| workbook | 1 | 2076 | peel | group | 317 | 106 | 0 | 922 | 0 | 33 | 849 | 4258 | 3551 |
| workbook | 1 | 2076 | twins | pair | 317 | 106 | 6 | 922 | 0 | 166 | 649 | 3336 | 3551 |
| workbook | 1 | 2076 | twins | group | 317 | 106 | 6 | 922 | 0 | 32 | 822 | 4079 | 3551 |
| workbook | 11 | 2066 | raw | pair | 317 | 0 | 0 | 692 | 0 | 342 | 3007 | 15031 | 4991 |
| workbook | 11 | 2066 | raw | group | 317 | 0 | 0 | 692 | 0 | 43 | 5915 | 22978 | 4991 |
| workbook | 11 | 2066 | peel | pair | 317 | 106 | 0 | 757 | 0 | 280 | 2003 | 10527 | 4991 |
| workbook | 11 | 2066 | peel | group | 317 | 106 | 0 | 757 | 0 | 32 | 2786 | 12581 | 4991 |
| workbook | 11 | 2066 | twins | pair | 317 | 106 | 6 | 757 | 0 | 274 | 1946 | 9928 | 4991 |
| workbook | 11 | 2066 | twins | group | 317 | 106 | 6 | 757 | 0 | 31 | 2655 | 11848 | 4991 |
| workbook | 83 | 1994 | raw | pair | 317 | 0 | 0 | 369 | 0 | 393 | 4722 | 22414 | 7725 |
| workbook | 83 | 1994 | raw | group | 317 | 0 | 0 | 369 | 0 | 31 | 6694 | 24663 | 7725 |
| workbook | 83 | 1994 | peel | pair | 317 | 106 | 0 | 383 | 0 | 306 | 2724 | 14097 | 7725 |
| workbook | 83 | 1994 | peel | group | 317 | 106 | 0 | 383 | 0 | 25 | 3005 | 13568 | 7725 |
| workbook | 83 | 1994 | twins | pair | 317 | 106 | 6 | 383 | 0 | 300 | 2655 | 13318 | 7725 |
| workbook | 83 | 1994 | twins | group | 317 | 106 | 6 | 383 | 0 | 24 | 2884 | 12887 | 7725 |

[Previous experiment](Comparative_Research.md#day-20) · [BADIOS. Graph manipulation for fast centrality computation, degree-one and identical vertex compression](https://research.sabanciuniv.edu/id/eprint/25266/1/paper.pdf) · [NetworkX. Bidirectional shortest path](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.shortest_paths.unweighted.bidirectional_shortest_path.html) · [Python. Profiling calls and returns with sys.setprofile](https://docs.python.org/3/library/sys.html#sys.setprofile) · [SymPy. Simplification and polynomial factorization](https://docs.sympy.org/latest/tutorials/intro-tutorial/simplification.html) · [openpyxl. Creating and saving a workbook](https://openpyxl.readthedocs.io/en/stable/tutorial.html)

## Day 21

### What Does It Actually Mean for Computation to Be Superior?

Across 1,296 decisions, four cuts reduced residual searches from 5,910 with one cut to 2,857, compared with 6,997 for warm repair. Four cuts avoided 507 repairs but required 22,868 link inspections. At the lower floor, neither light nor diffuse outages saved any searches.

Dynamic flow repair and cut bounds are established. I combined a signed flow repair with a bounded history of failed cuts and measured how often an earlier obstruction regains decision value after another one intervenes.

I used the 78 undirected adjacencies of Zachary’s 34-node graph, assigned cyclic integer capacities from one to five and tested three paired streams of 216 snapshots at each of two floors. I compared warm repair alone with the same repair retaining one or four cuts. The clock includes adjacency construction, disruption generation, maintenance and all decisions in three rotating rounds after warmup. A separate fresh matrix solver checked every answer.

A controller can use the frequency of repeated bottlenecks to decide whether storage and boundary scans are justified for its service floor.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 15,552 program checks.

Keeping four cuts took 4.11 milliseconds against 7.77 for one on x86 and 4.91 against 8.73 on ARM. Repeated losses at the same two boundaries favor a small collection of previous certificates.

| loss pattern | floor | reports | pass | warm searches | one cut searches | four cut searches | one cut skips | four cut skips | new cut records | four cut link reads |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| alternating hubs | 12 | 216 | 52 | 1501 | 1379 | 764 | 21 | 107 | 57 | 5431 |
| alternating hubs | 25 | 216 | 0 | 1733 | 1577 | 99 | 19 | 205 | 11 | 4795 |
| light | 12 | 216 | 216 | 102 | 102 | 102 | 0 | 0 | 0 | 0 |
| light | 25 | 216 | 192 | 242 | 220 | 170 | 8 | 20 | 4 | 6841 |
| diffuse | 12 | 216 | 214 | 1300 | 1300 | 1300 | 0 | 0 | 2 | 340 |
| diffuse | 25 | 216 | 3 | 2119 | 1332 | 422 | 78 | 175 | 38 | 5461 |

[Previous experiment](Comparative_Research.md#day-21) · [Zachary’s karate club graph and original study, NetworkX documentation](https://networkx.org/documentation/stable/reference/generated/networkx.generators.social.karate_club_graph.html) · [Kohli and Torr. Dynamic graph cuts for efficient inference in Markov Random Fields](https://pubmed.ncbi.nlm.nih.gov/17934219/) · [Maximum-Flow and Minimum-Cut Sensitivity Oracles for Directed Graphs](https://drops.dagstuhl.de/storage/00lipics/lipics-vol362-itcs2026/html/LIPIcs.ITCS.2026.5/LIPIcs.ITCS.2026.5.html) · [Threshold reliability of networks with small failure sets](https://onlinelibrary.wiley.com/doi/10.1002/net.3230250304)

## Day 22

### From a Scientific Mechanism to a Working Computational Architecture

Grouping reduced 155,251 feasible option evaluations after fixing to 71,148, against 1,501,767 in unrestricted optimization. All nine modeled optima agreed. The grouped policy beat uncertainty in one panel, tied in three and lost in five, with the same assessment records reused throughout.

Knapsack reductions and grouped choices are established. A finite reliability table makes many estimated gains identical. I turn each group into a list of cheapest prefixes, apply this transformation after exact fixing and compare the selected outcomes to an attainable hindsight ceiling.

I reduced the first 960 scikit-learn digit images to sixteen block sums and assigned 480 to centroid fitting, 240 to calibration and 240 to assessment in file order. I crossed three observed feature counts with three byte allowances. Full, fixed and grouped dynamic programs each pay for fitting, calibration, deriving lengths, planning, reconstruction, acquired predictions and scoring in three rotating timed rounds after warmup. A separate exact-weight recurrence checks every optimum.

The calculation separates the value of faster optimization from the value of improving the predictor that prices observations.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 198 program checks.

Fixing alone took 16.45 milliseconds on x86 and 19.22 on ARM. Grouping equal gains raised these totals to 17.13 and 19.91. The reduced count of options therefore answers only part of the engineering question.

| base pixels | budget % | available bytes | eligible | baseline errors | uncertainty errors | selected errors | gain | spent | fixed | core | full transitions | core transitions | class transitions | best possible corrections |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | 10 | 263 | 240 | 141 | 132 | 134 | 117812 | 263 | 56 | 184 | 60730 | 46597 | 17856 | 27 |
| 4 | 35 | 920 | 240 | 141 | 111 | 110 | 345723 | 920 | 145 | 95 | 218410 | 38769 | 17706 | 84 |
| 4 | 75 | 1972 | 240 | 141 | 77 | 79 | 595160 | 1972 | 145 | 95 | 470890 | 37789 | 21204 | 98 |
| 8 | 10 | 191 | 240 | 97 | 86 | 95 | 101929 | 191 | 228 | 12 | 44168 | 12 | 1 | 25 |
| 8 | 35 | 669 | 240 | 97 | 67 | 75 | 305436 | 669 | 168 | 72 | 158888 | 16977 | 7337 | 45 |
| 8 | 75 | 1434 | 240 | 97 | 60 | 60 | 497907 | 1433 | 199 | 41 | 342488 | 7488 | 4438 | 45 |
| 12 | 10 | 119 | 145 | 80 | 71 | 73 | 88700 | 117 | 94 | 51 | 16676 | 5870 | 2363 | 24 |
| 12 | 35 | 418 | 145 | 80 | 66 | 66 | 208457 | 418 | 85 | 60 | 60031 | 1749 | 243 | 28 |
| 12 | 75 | 897 | 145 | 80 | 61 | 61 | 238181 | 724 | 145 | 0 | 129486 | 0 | 0 | 28 |

[Previous experiment](Comparative_Research.md#day-22) · [Alpaydin and Kaynak. Optical Recognition of Handwritten Digits, UCI, adapted by aggregation and reordering](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) · [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) · [Scikit-learn. Handwritten digits subset](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) · [Pisinger. Core Problems in Knapsack Algorithms](https://pubsonline.informs.org/doi/10.1287/opre.47.4.570) · [Pisinger. A minimal algorithm for the multiple-choice knapsack problem](https://www.sciencedirect.com/science/article/pii/037722179500015I)

## Day 23

### The Computational Cost of Intelligence

The scalar and row procedure needed 441 augmentations across 3,120 changes, compared with 3,120 for unconditional repair. Caching preserved those 441 calls and lowered visits to competing prices from 353,097 to 341,495. It avoided no scans in any uniformly sampled stream.

I used the direction of Hungarian column-price updates to retain a conservative outside price across repairs in other rows. The cache is invalidated on reassignment and weakened in constant time by an adverse edit to an unselected offer. Its value can be measured separately from ordinary dual checks.

I constructed paired triples from consecutive NIST resistor measurements, used squared distances as initial costs, then generated three permanent quote streams at orders 8, 48 and 88. Three rotating timed rounds after warmup include construction, initial matching, updates, maintenance and summing the assigned costs after each revision. Controls are unconditional repair and a scalar check with row scanning. A separate pass checks all dual constraints, assigned equalities and ownership after every edit. At order eight a subset recurrence verifies each minimum independently.

A dispatcher can distinguish the savings from skipping an augmenting search from the smaller savings available by avoiding a scan of competing offers.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 14,522,160 program checks.

The scalar and row test took 7.28 milliseconds against 9.57 for unconditional repair on x86, and 7.62 against 10.22 on ARM. Caching a competing price saved a further 0.08 and 0.03 milliseconds, respectively.

| order | quote stream | updates | optimum sum | always augment | scan augment | cached augment | cached scans | cached direct | scan entries | cached entries | cached reassignments |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 8 | initially held | 80 | 68422842 | 80 | 10 | 10 | 19 | 19 | 435 | 302 | 0 |
| 8 | uniform | 80 | 68466926 | 80 | 5 | 5 | 2 | 0 | 149 | 149 | 0 |
| 8 | local shocks | 80 | 57825684 | 80 | 15 | 15 | 7 | 0 | 403 | 403 | 30 |
| 48 | initially held | 480 | 1109308230 | 480 | 77 | 77 | 119 | 120 | 29290 | 23650 | 4 |
| 48 | uniform | 480 | 1110272084 | 480 | 8 | 8 | 4 | 0 | 2443 | 2443 | 0 |
| 48 | local shocks | 480 | 84317020 | 480 | 87 | 87 | 31 | 0 | 39321 | 39321 | 203 |
| 88 | initially held | 480 | 1148195558 | 480 | 126 | 126 | 171 | 66 | 130999 | 125257 | 29 |
| 88 | uniform | 480 | 1149348885 | 480 | 4 | 4 | 3 | 0 | 1984 | 1984 | 3 |
| 88 | local shocks | 480 | -492162209 | 480 | 109 | 109 | 32 | 1 | 148073 | 147986 | 400 |

[Previous experiment](Comparative_Research.md#day-23) · [Mills-Tettey, Stentz and Dias. The Dynamic Hungarian Algorithm for the Assignment Problem with Changing Costs](https://www.ri.cmu.edu/publications/the-dynamic-hungarian-algorithm-for-the-assignment-problem-with-changing-costs/) · [Michael and colleagues. Global Sensitivity Analysis for the Linear Assignment Problem](https://arxiv.org/abs/2005.11792) · [NIST. Dziuba standard resistor measurements, DZIUBA1](https://www.itl.nist.gov/div898/handbook/datasets/DZIUBA1.DAT)

## Day 24

### When the Same Scientific Principles Solve Fundamentally Different Problems

The shared path required 2,910 operations for each recorded date sequence, against 6,215 with width sixteen, 7,031 with width one and 9,000 for full updates. Scattered changes reversed the ranking at 81,653 against 43,200 for full updates. Over all eight panels the full tree used fewer operations in aggregate.

Finger trees and aggregate trees exploit locality. For a fixed horizon I retain the exterior map at each level around the last revised leaf. A new edit needs only the path below the shared ancestor. This gives an exact per-edit work formula and makes a fixed block size unnecessary.

I compared full tree updates, deferral at widths one and sixteen, and the shared-path implementation on two integer input series of 512 periods. Each had three 4,800-edit streams and a replay of 1,000 weekly positions derived from NIST measurement dates. Four rotating timed rounds after warmup include input mapping, index construction, edits and answers. A separate direct recurrence checks all 30,800 reserves exactly.

An operator can estimate whether keeping exterior summaries is worthwhile directly from recorded correction positions, before choosing an implementation for the actual processor.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 616,000 program checks.

Across both clustered and scattered corrections, the shared path took 4.79 milliseconds against 3.56 for the tree on x86. The corresponding ARM figures were 7.19 and 2.99. I would use the address calculation to decide where a change in procedure is justified.

| source | run length | edits | tree merges | block16 work | block1 work | path work | path merges | path evaluations | path writes | tree total | peak reserve |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lew | 1 | 4800 | 43200 | 75355 | 95865 | 81653 | 52733 | 28920 | 33626 | 8030275 | 186321 |
| Lew | 8 | 4800 | 43200 | 37395 | 77289 | 31287 | 15277 | 16010 | 8959 | 369958 | 2475 |
| Lew | 64 | 4800 | 43200 | 33965 | 74409 | 25575 | 11127 | 14448 | 6183 | 3733 | 235 |
| Lew | week order | 1000 | 9000 | 6215 | 7031 | 2910 | 610 | 2300 | 311 | 0 | 0 |
| Dziuba | 1 | 4800 | 43200 | 75355 | 95865 | 81653 | 52733 | 28920 | 33626 | 11961657331 | 150945750 |
| Dziuba | 8 | 4800 | 43200 | 37395 | 77289 | 31287 | 15277 | 16010 | 8959 | 77120121822 | 151361626 |
| Dziuba | 64 | 4800 | 43200 | 33965 | 74409 | 25575 | 11127 | 14448 | 6183 | 116467360547 | 151371734 |
| Dziuba | week order | 1000 | 9000 | 6215 | 7031 | 2910 | 610 | 2300 | 311 | 113126636744 | 151146150 |

[Previous experiment](Comparative_Research.md#day-24) · [Blelloch. Prefix Sums and Their Applications](https://www.cs.cmu.edu/afs/cs/academic/class/15750-s09/www/Handouts/PrefixSumBlelloch.pdf) · [Yorgey. You could have invented Fenwick trees](https://www.cambridge.org/core/journals/journal-of-functional-programming/article/you-could-have-invented-fenwick-trees/B4628279D4E54229CED97249E96F721D) · [Optimal and general out-of-order sliding-window aggregation](https://research.ibm.com/publications/optimal-and-general-out-of-order-sliding-window-aggregation) · [NIST. Dziuba standard resistor measurements and dates, DZIUBA1](https://www.itl.nist.gov/div898/handbook/datasets/DZIUBA1.DAT) · [NIST. Lew beam deflections, LEW](https://www.itl.nist.gov/div898/handbook/datasets/LEW.DAT)

## Day 25

### Beyond Optimization: Engineering the Capacity for Architectural Advancement

All screens preserved the same 334 qualifying entries across four panels. Suffix checks cut simulation steps from 183,031 with whole-horizon checks to 141,547, against 338,864 with early stopping alone. At a budget of 24, all 25 selected changes across panels retained a gain on later inputs, while one breached protection after an extra four arrivals per step.

I applied the resource-window reasoning used in scheduling to a coupled model of service, storage and repair. For each tested suffix I give the candidate the best permissible starting state, then charge only the work that remains unavoidable. This extends whole-horizon screening without estimating the trajectory at the start of that interval.

I used 16 installed designs, a 720-entry catalog, three 40-step loads, two disturbance timings and two demand patterns derived from NIST measurements. I compared early stopping, whole-horizon bounds and suffix bounds. Six rotating timed rounds after warmup include workload construction, screening, simulation, portfolio selection and later evaluations. Unscreened simulation checks all qualifying designs. A second recurrence verifies all 25 allowable spending levels.

A late interruption leaves little time to restore reserve and clear debt. An engineer can identify such a violation before simulating a design, then check whether the selected portfolio still protects service when the load rises.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 22,990 program checks.

The suffix check took 6.88 milliseconds against 7.09 for the total test on x86 and 4.32 against 4.42 on ARM. Even with a large change in simulated steps, this comparison leaves only a small time margin.

| source | shocks | budget | candidates | valid | early steps | total steps | suffix steps | total rejects | extra rejects | local gain | global gain | changes | later breaches | later strict gains | stress breaches |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lew | middle | 4 | 3575 | 141 | 82687 | 45658 | 45266 | 3076 | 13 | 3260 | 3260 | 2 | 0 | 2 | 0 |
| Lew | middle | 12 | 3575 | 141 | 82687 | 45658 | 45266 | 3076 | 13 | 8424 | 8806 | 5 | 0 | 5 | 0 |
| Lew | middle | 24 | 3575 | 141 | 82687 | 45658 | 45266 | 3076 | 13 | 11450 | 14063 | 8 | 0 | 8 | 0 |
| Lew | late | 4 | 3575 | 25 | 70994 | 36115 | 20368 | 2782 | 534 | 1377 | 1377 | 2 | 0 | 2 | 0 |
| Lew | late | 12 | 3575 | 25 | 70994 | 36115 | 20368 | 2782 | 534 | 1640 | 1640 | 4 | 0 | 4 | 0 |
| Lew | late | 24 | 3575 | 25 | 70994 | 36115 | 20368 | 2782 | 534 | 1640 | 1640 | 4 | 0 | 4 | 0 |
| Dziuba | middle | 4 | 3575 | 141 | 87563 | 50012 | 47512 | 2718 | 177 | 2747 | 2747 | 2 | 0 | 2 | 0 |
| Dziuba | middle | 12 | 3575 | 141 | 87563 | 50012 | 47512 | 2718 | 177 | 6498 | 6610 | 5 | 0 | 5 | 0 |
| Dziuba | middle | 24 | 3575 | 141 | 87563 | 50012 | 47512 | 2718 | 177 | 8334 | 10588 | 8 | 0 | 8 | 0 |
| Dziuba | late | 4 | 3575 | 27 | 97620 | 51246 | 28401 | 2614 | 702 | 1244 | 1244 | 2 | 0 | 2 | 0 |
| Dziuba | late | 12 | 3575 | 27 | 97620 | 51246 | 28401 | 2614 | 702 | 1490 | 1524 | 5 | 0 | 5 | 1 |
| Dziuba | late | 24 | 3575 | 27 | 97620 | 51246 | 28401 | 2614 | 702 | 1490 | 1524 | 5 | 0 | 5 | 1 |

[Previous experiment](Comparative_Research.md#day-25) · [A faster checker of the energetic reasoning for the cumulative scheduling problem](https://www.tandfonline.com/doi/abs/10.1080/00207543.2021.1923853) · [Pisinger. A minimal algorithm for the multiple-choice knapsack problem](https://www.sciencedirect.com/science/article/pii/037722179500015I) · [Bertsimas and Sim. The Price of Robustness](https://www.mit.edu/~dbertsim/papers/Robust%20Optimization/The%20price%20of%20Robustness.pdf) · [NIST. Dziuba standard resistor measurements, DZIUBA1](https://www.itl.nist.gov/div898/handbook/datasets/DZIUBA1.DAT) · [NIST. Lew beam deflections, LEW](https://www.itl.nist.gov/div898/handbook/datasets/LEW.DAT)

## Day 26

### The Difference Between Learning and Discovering

For five integer-clock records, the real transform method used 0.718 ms on x86 and 0.791 ms on ARM. High-precision nifty-ls took 4.638 and 4.557 ms. Peak indices agreed with direct fits. Fractional ticks sent both paths to the same general solver.

The observation clock determines when counts and responses can be folded into two real transforms. The centered Gram determinant also identifies a degenerate fit. The numerical ingredients are established. The article connects their conditions of use to sampling, error and dispatch.

Five methods, 20 rotated repetitions, one numerical thread. I summed median in-memory CPU times across the five series. The faster NUFFT setting failed the power tolerance on two. An analytic window lost on all four complete grids. The comparison includes checking the grid, centering and returning the spectrum.

A service computing these spectra can exploit its recorded sampling grid. The high rating applies to the 1,023-frequency integer-grid test at the specified error tolerance. No timing credit extends to the off-grid fallback.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 21,900 program checks.

Across the six channel and mask combinations, packing took 2.60 milliseconds against 2.79 for the shared real transform on x86 and 2.39 against 2.70 on ARM.

I then rewrote the original 2,048-tick test in Python using real transforms. The independent calculation expresses the centered Gram matrix through its trace s and one complex difference g. If b is the transform of observation counts at k, c the same transform at 2k and n the number of records, then s = n − |b|²/n and g = c − b²/n. Its determinant is (s² − |g|²)/4. I require a positive determinant and nonzero response variance. For a complete consecutive record I can also sum the geometric series for the sampling window explicitly. That gives me a competing calculation that needs only the response transform.

I repeated the three earlier series and added annual Nile flows and weekly Mauna Loa carbon dioxide measurements, retaining clock gaps for missing weeks. I compared 1,023 frequencies per series with a direct floating-mean fit. All peak indices agreed. The largest absolute difference for the two-transform calculation was below 5 × 10⁻¹³ on both external machines. With the nonuniform transform tolerance set to 10⁻⁹, the largest power error exceeded the 10⁻⁷ requirement on the GDP and Nile series. I included those measurements and ran the higher precision setting on every series.

I rotated five routines through twenty passes per series, with one numerical thread and the in-memory observations as the starting point. Summing the five median CPU times, the two-transform calculation required 0.718 milliseconds on x86 and 0.791 on ARM. The high-precision nifty-ls implementation using FINUFFT required 4.638 and 4.557 milliseconds. The explicit geometric sum was slower on each of the four complete grids. The incomplete record used the same two transforms in both specialized routines.

Shifting every eleventh carbon dioxide timestamp, starting with the second observation, by one eighth of a week disabled that calculation. The guarded routine took the nonuniform path. Identical mathematics on that path gives no reason to expect a systematic advantage. The property that makes the faster calculation available belongs to the measurement clock.

| Panel | Channels | Samples per channel | Powers | Separate transforms | Shared transforms | Packed transforms | Peak disagreements | Zero variance channels | Max error x 10^14 | Packed butterflies | Real FFT butterflies |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 full | 1 | 912 | 511 | 2 | 2 | 2 | 0 | 0 | 1 | 10240 | 4608 |
| 1 thinned | 1 | 729 | 511 | 2 | 2 | 2 | 0 | 0 | 1 | 10240 | 4608 |
| 4 full | 4 | 912 | 2044 | 8 | 5 | 3 | 0 | 0 | 1 | 15360 | 11520 |
| 4 thinned | 4 | 729 | 2044 | 8 | 5 | 3 | 0 | 0 | 1 | 15360 | 11520 |
| 16 full | 16 | 912 | 8176 | 32 | 17 | 9 | 0 | 0 | 1 | 46080 | 39168 |
| 16 thinned | 16 | 729 | 8176 | 32 | 17 | 9 | 0 | 0 | 1 | 46080 | 39168 |

[Previous experiment](Comparative_Research.md#day-26) · [Zechmeister and Kürster. The generalised Lomb–Scargle periodogram](https://arxiv.org/abs/0901.2573) · [Statsmodels. Mauna Loa weekly atmospheric carbon dioxide](https://www.statsmodels.org/stable/datasets/generated/co2.html) · [Statsmodels. Annual Nile river discharge](https://www.statsmodels.org/stable/datasets/generated/nile.html) · [Lyons. Simultaneously Computing a Forward FFT and an Inverse FFT Using a Single FFT](https://mail.dsprelated.com/showarticle/74.php?design=3) · [FFTW. One-dimensional DFTs of real data](https://www.fftw.org/fftw3_doc/One_002dDimensional-DFTs-of-Real-Data.html) · [IANA. Time zone and daylight saving time data](https://www.iana.org/time-zones/tz-link)

## Day 27

### Can Computation Invent Better Computation?

Across 674 updates the hub test accepted 624, compared with 231 for the all-label test. All 275,528 distances agreed with independent relaxation. At 96 characters and batches of 1,024 the hub test required 781 projection or validation visits against 480 for immediate rebuilding.

Graph contraction and incremental repair both have substantial precedent. I combine a four-hub projection with a local test of attainable hub distances under simultaneous changes in either direction. A failed test triggers fresh projection.

Build graphs on four typefaces and 96 or 704 characters. Seeded streams toggle measured regular and bold widths in batches of 1, 16, 256 or 1,024. Compare fresh projection, reuse requiring unchanged distances everywhere and reuse requiring unchanged hub distances. Six rotating passes include graph construction, edits and all distance outputs. An independent relaxation over original edges checks each snapshot.

The result identifies when a system can issue a complete revised answer after examining only the changed peripheral vertices and copying the output.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 551,200 program checks.

The hub test took 1.87 milliseconds on x86 and 1.92 on ARM. Checking all labels took 6.09 and 6.52. These timings include the peripheral work after the test has accepted a change.

| Symbols | Batch | Actual changes | Snapshots | Distances | Tree certificates | Hub certificates | Projection scans | Certified scans | Changed hub snapshots |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 96 | 1 | 129 | 161 | 16100 | 116 | 156 | 15456 | 609 | 4 |
| 96 | 16 | 2119 | 161 | 16100 | 1 | 128 | 15456 | 5114 | 32 |
| 96 | 256 | 2761 | 14 | 1400 | 0 | 3 | 1344 | 1948 | 10 |
| 96 | 1024 | 3393 | 5 | 500 | 0 | 0 | 480 | 781 | 4 |
| 704 | 1 | 134 | 161 | 113988 | 112 | 160 | 113344 | 838 | 0 |
| 704 | 16 | 2128 | 161 | 113988 | 2 | 160 | 113344 | 2809 | 0 |
| 704 | 256 | 2758 | 14 | 9912 | 0 | 13 | 9856 | 2981 | 0 |
| 704 | 1024 | 3398 | 5 | 3540 | 0 | 4 | 3520 | 2401 | 0 |

[Previous experiment](Comparative_Research.md#day-27) · [Ramalingam and Reps. An incremental algorithm for a generalization of the shortest-path problem](https://www.microsoft.com/en-us/research/publication/incremental-algorithm-generalization-shortest-path-problem/) · [Geisberger et al. Contraction hierarchies. Faster and simpler hierarchical routing in road networks](https://ai.dmi.unibas.ch/research/reading_group/geisberger-et-al-wea2008.pdf) · [Microsoft OpenType. Horizontal metrics table](https://learn.microsoft.com/en-us/typography/opentype/spec/hmtx) · [DejaVu Fonts. Distribution files](https://dejavu-fonts.github.io/Download.html) · [Noto fonts. Font sources and distributions](https://github.com/notofonts/noto-fonts)

## Day 28

### What Happens When an Intelligent System Can Engineer Other Systems?

All 49,152 purchase and budget entries agreed. At budget eight the recurrence used 172,032 predecessor comparisons per catalog against 298,880 for direct enumeration, a 42.44% reduction. At budget one both used 8,192 and timing could favor enumeration.

Starting from Hall’s condition and a subset maximum, I propagate the largest deficit over smaller purchases and declining integer budgets. Each entry preserves a feasible loss set and a supplier cut certifying the shortage. A second procedure directly enumerates the same affordable disruptions.

Use four sets of 24 character requests with recorded coverage in twelve fonts, modeled capacities of four to seven and losses costing one to three. Evaluate every purchase and budgets 1, 4 and 8. Both methods include construction, certificates and pricing in six rotating passes. Check certificates independently and verify the full purchase by explicit slot matching under every affordable loss.

The buyer learns whether the whole catalog is inadequate, the minimum viable quote if any, and which restricted group would face the shortage. Different disruptions can consume different portions of a common allowance.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 149,956 program checks.

The recurrence and enumeration took 5.61 and 5.65 milliseconds on x86. ARM reversed the order at 4.74 and 4.28. At budget eight every catalog in the font experiment was infeasible. The saving there concerns the calculation of a refusal.

| Catalog | Budget | Eligible designs | Best quote | Worst deficit at full purchase | Direct probes | Recurrence probes | Saved probes | Witness checks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | 140 | 84 | 0 | 8192 | 8192 | 0 | 8192 |
| 1 | 4 | 0 | -1 | 3 | 84224 | 73728 | 10496 | 8192 |
| 1 | 8 | 0 | -1 | 9 | 298880 | 172032 | 126848 | 8192 |
| 2 | 1 | 1604 | 55 | 0 | 8192 | 8192 | 0 | 8192 |
| 2 | 4 | 134 | 101 | 0 | 84224 | 73728 | 10496 | 8192 |
| 2 | 8 | 0 | -1 | 2 | 298880 | 172032 | 126848 | 8192 |
| 3 | 1 | 371 | 86 | 0 | 8192 | 8192 | 0 | 8192 |
| 3 | 4 | 0 | -1 | 3 | 84224 | 73728 | 10496 | 8192 |
| 3 | 8 | 0 | -1 | 10 | 298880 | 172032 | 126848 | 8192 |
| 4 | 1 | 0 | -1 | 3 | 8192 | 8192 | 0 | 8192 |
| 4 | 4 | 0 | -1 | 9 | 84224 | 73728 | 10496 | 8192 |
| 4 | 8 | 0 | -1 | 12 | 298880 | 172032 | 126848 | 8192 |

[Previous experiment](Comparative_Research.md#day-28) · [Hall. On Representatives of Subsets](https://londmathsoc.onlinelibrary.wiley.com/doi/10.1112/jlms/s1-10.37.26) · [Adjiashvili, Bindewald and Michaels. Robust Assignments via Ear Decompositions and Randomized Rounding](https://arxiv.org/abs/1607.02437) · [Kaski, Kohonen and Westerbäck. Fast Möbius inversion in semimodular lattices and U-labelable posets](https://arxiv.org/abs/1603.03889) · [Microsoft OpenType. Character to glyph index mapping table](https://learn.microsoft.com/en-us/typography/opentype/spec/cmap) · [DejaVu Fonts. Distribution files](https://dejavu-fonts.github.io/Download.html) · [Noto fonts. Font sources and distributions](https://github.com/notofonts/noto-fonts) · [Liberation Fonts. Releases](https://github.com/liberationfonts/liberation-fonts/releases) · [Open Sans. Font project](https://github.com/googlefonts/opensans)

## Day 29

### The Scientific Conditions Necessary for Superintelligence

The odd-cycle screen retained 2,127 of 8,928 measured-data edges against 2,575 for the assignment dual alone, a 17.40% reduction in the retained set. It preserved all 672 optimal edges and all 372 edges on the tied controls. Its added computation did not yield a consistent screening-time advantage.

The assignment relaxation and odd-set inequalities are established. I use the disjoint odd cycles of one minimizing permutation to allocate extra lower-bound charges from its remaining slacks. The resulting edge screen provably dominates the original assignment screen for a fixed feasible pairing.

Generate 96 complete graphs of orders 12 and 16 from Iris and Optical Digits and four equal-cost controls. Six rotating passes include sample selection, distances, greedy pairing with two-pair exchanges, bound construction and screening. Outside timing, solve the complete minimum matching problem and the residual problem for every possible forced edge by exact subset recursion.

The procedure can rule out additional links or certify the current pairing before invoking an exact general matching solver. It remains conservative under ties.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 18,808 program checks.

Adding the odd-cycle test increased the screening time from 3.83 to 4.42 milliseconds on x86 and from 3.63 to 3.89 on ARM. To recover those costs, the final matching calculation would have to benefit from the links that disappeared.

| Source | Order | Tasks | Edges | Incident retained | Dual retained | Cut retained | Odd cycles | Tighter floors | Optimal edges | Optima certified | Extra cuts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Iris | 12 | 24 | 1584 | 817 | 559 | 441 | 40 | 20 | 144 | 12 | 118 |
| Iris | 16 | 24 | 2880 | 1569 | 1082 | 922 | 40 | 19 | 192 | 8 | 160 |
| Digits | 12 | 24 | 1584 | 841 | 307 | 284 | 18 | 9 | 144 | 19 | 23 |
| Digits | 16 | 24 | 2880 | 1820 | 627 | 480 | 28 | 13 | 192 | 11 | 147 |
| Equal costs | 12 | 2 | 132 | 132 | 132 | 132 | 0 | 0 | 132 | 2 | 0 |
| Equal costs | 16 | 2 | 240 | 240 | 240 | 240 | 0 | 0 | 240 | 2 | 0 |

[Previous experiment](Comparative_Research.md#day-29) · [Kuhn. The Hungarian method for the assignment problem](https://onlinelibrary.wiley.com/doi/pdf/10.1002/nav.3800020109) · [Edmonds. Maximum matching and a polyhedron with 0,1-vertices](https://nvlpubs.nist.gov/nistpubs/jres/69B/jresv69Bn1-2p125_A1b.pdf) · [Fisher. Iris, UCI Machine Learning Repository. CC BY 4.0. Measurements converted to tenths via scikit-learn](https://archive.ics.uci.edu/dataset/53/iris) · [Alpaydin and Kaynak. Optical Recognition of Handwritten Digits, UCI Machine Learning Repository. CC BY 4.0. First 256 scikit-learn test vectors, labels removed](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits)

## Day 30

### The System for All Systems

Four methods agreed on all 42,112 cases per host. The bounded search cut 116,954 states to 42,681. With Boolean output it reduced total median CPU time from 943 to 467 ms on x86 and 1,269 to 579 ms on ARM.

Indistinguishable histories with conflicting labels impose an unavoidable direct charge. Combining that bound with the union of tied optimal strategies separates fast search from a reusable description of the fields that must remain available.

Two optimizers crossed with two representations. Each includes preparation and full truth-vector output. Five rotating trials on time-zone and UCI records. A separate restricted optimizer checked every minimum. The bound, branch order and partition merging changed together.

The retained alternatives preserved the minimum bill in 1,499 patterns against 1,107 with one smallest set. Nine conditions improved and five tied. The held-out decision test separately showed that paying for the answer can beat inference.

Fixed-input results matched on local Node, GitHub x86 and ARM. Each pass completed 1,080 program checks.

Deleting observations by group took 9.95 milliseconds against 10.33 for individual deletion on x86 and 7.10 against 8.46 on ARM. Selecting the extra support threshold raised the group totals to 10.63 and 7.54.

I also returned to the decision an operator faces after an instrument disappears. Which previously optimal decisions remain possible? A separate program obtained time-zone records from each host and three public catalogs from the UCI Machine Learning Repository. I used all six Car Evaluation attributes, the first twelve descriptive fields after the animal name in Zoo, and all nine positions from Tic-Tac-Toe Endgame. Every question cost one unit. The direct answer cost three or seven. These are costs I set for the experiment.

I computed minimal sets of fields sufficient to execute some least-cost decision tree. I also independently solved every restricted problem with the records in reverse order. The answers agreed on all 42,112 combinations of source, target, fee and available fields per host. Keeping one smallest optimal set preserved the original bill in 1,107 combinations. Keeping the alternatives preserved it in 1,499. Nine target and fee combinations improved and five tied. Among the new UCI catalogs only Zoo gained, from 16 to 24 availability patterns at each fee. Almost all of the total improvement came from the time-zone records.

It is also possible to buy less protection deliberately. If at most two fields can disappear, I need to cover only the surviving combinations within that distance. An exact covering calculation reduced the sum of the fourteen separate collections from 35 to 31 sets, preserving every attainable minimum within that limit. The entire reduction came from two tests with six possible sets apiece. Four were sufficient in each. The unit I can carry into a different system is a conditional promise about what information will still be enough.

Reoptimizing every reduced problem answers a more expensive question than testing whether the original minimum is still attainable. I wanted a comparison that paid for the same answer. I built two optimizers and paired each with two ways of representing the answer. One keeps the minimal field sets. The other computes a truth table by intersecting the acceptable patterns for all the children of a question and taking the union over optimal questions. Each method returns the same complete vector.

There is a lower bound hiding in the unresolved records. In a mixed group of s records, suppose m belong to sets with identical complete observations but conflicting labels. Even after every question is answered, each of those m records must pay the direct fee f. Each other record costs at least one unit. The group therefore costs at least s + (f − 1)m. A group with one label costs zero. I can rank a question by its immediate cost plus these bounds for its children, refine the price only as needed, and keep ties whenever the choice of fields could matter. I also removed already resolved children and combined equivalent remaining partitions.

The full calculation visited 116,954 states across the fourteen conditions. The bounded calculation visited 42,681. All four combinations agreed with a separate exhaustive check. With the Boolean table, the sum of five-pass median CPU times fell from 943.09 to 466.93 milliseconds on x86 and from 1,268.84 to 578.69 on ARM. With minimal field sets and the same bounded search it took 471.72 and 582.22. The large improvement came from deciding which questions still needed evaluation. The field sets bought me something else. They told me exactly which combinations of lost information I could afford.

| Year | Error charge | Policy | Held out | Historical reads | Direct | Inferred | Errors | Bill | Bill plus errors | Wins vs support or LOO | Losses vs support or LOO |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1962 | 32 | Catalog | 312 | 1186 | 168 | 144 | 17 | 3874 | 4418 | 3 | 2 |
| 1962 | 32 | Leave one out | 312 | 811 | 184 | 128 | 18 | 3755 | 4331 | 0 | 0 |
| 1962 | 32 | Select support | 312 | 811 | 184 | 128 | 18 | 3755 | 4331 | 0 | 0 |
| 1962 | 64 | Catalog | 312 | 1186 | 168 | 144 | 17 | 3874 | 4962 | 2 | 3 |
| 1962 | 64 | Leave one out | 312 | 874 | 185 | 127 | 15 | 3834 | 4794 | 3 | 2 |
| 1962 | 64 | Select support | 312 | 312 | 255 | 57 | 4 | 4392 | 4648 | 2 | 3 |
| 1962 | 128 | Catalog | 312 | 1186 | 168 | 144 | 17 | 3874 | 6050 | 0 | 5 |
| 1962 | 128 | Leave one out | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 1 | 4 |
| 1962 | 128 | Select support | 312 | 312 | 272 | 40 | 1 | 4664 | 4792 | 4 | 1 |
| 1962 | 256 | Catalog | 312 | 1186 | 168 | 144 | 17 | 3874 | 8226 | 0 | 5 |
| 1962 | 256 | Leave one out | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 1 | 4 |
| 1962 | 256 | Select support | 312 | 312 | 279 | 33 | 0 | 4776 | 4776 | 4 | 1 |
| 1977 | 32 | Catalog | 312 | 1186 | 144 | 168 | 24 | 3490 | 4258 | 3 | 2 |
| 1977 | 32 | Leave one out | 312 | 936 | 157 | 155 | 25 | 3448 | 4248 | 0 | 0 |
| 1977 | 32 | Select support | 312 | 936 | 157 | 155 | 25 | 3448 | 4248 | 0 | 0 |
| 1977 | 64 | Catalog | 312 | 1186 | 144 | 168 | 24 | 3490 | 5026 | 3 | 1 |
| 1977 | 64 | Leave one out | 312 | 811 | 171 | 141 | 27 | 3547 | 5275 | 0 | 1 |
| 1977 | 64 | Select support | 312 | 748 | 182 | 130 | 25 | 3660 | 5260 | 1 | 0 |
| 1977 | 128 | Catalog | 312 | 1186 | 144 | 168 | 24 | 3490 | 6562 | 0 | 5 |
| 1977 | 128 | Leave one out | 312 | 625 | 200 | 112 | 24 | 3825 | 6897 | 0 | 5 |
| 1977 | 128 | Select support | 312 | 562 | 246 | 66 | 6 | 4498 | 5266 | 5 | 0 |
| 1977 | 256 | Catalog | 312 | 1186 | 144 | 168 | 24 | 3490 | 9634 | 0 | 5 |
| 1977 | 256 | Leave one out | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 4 | 0 |
| 1977 | 256 | Select support | 312 | 438 | 257 | 55 | 6 | 4550 | 6086 | 0 | 4 |
| 1992 | 32 | Catalog | 312 | 1247 | 182 | 130 | 27 | 4159 | 5023 | 2 | 3 |
| 1992 | 32 | Leave one out | 312 | 812 | 198 | 114 | 25 | 3980 | 4780 | 1 | 0 |
| 1992 | 32 | Select support | 312 | 749 | 214 | 98 | 21 | 4173 | 4845 | 0 | 1 |
| 1992 | 64 | Catalog | 312 | 1247 | 182 | 130 | 27 | 4159 | 5887 | 0 | 5 |
| 1992 | 64 | Leave one out | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 1 | 1 |
| 1992 | 64 | Select support | 312 | 250 | 286 | 26 | 3 | 4826 | 5018 | 1 | 1 |
| 1992 | 128 | Catalog | 312 | 1247 | 182 | 130 | 27 | 4159 | 7615 | 0 | 5 |
| 1992 | 128 | Leave one out | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 0 | 0 |
| 1992 | 128 | Select support | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 0 | 0 |
| 1992 | 256 | Catalog | 312 | 1247 | 182 | 130 | 27 | 4159 | 11071 | 0 | 5 |
| 1992 | 256 | Leave one out | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 0 | 0 |
| 1992 | 256 | Select support | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 0 | 0 |
| 2007 | 32 | Catalog | 312 | 1248 | 206 | 106 | 25 | 4544 | 5344 | 1 | 4 |
| 2007 | 32 | Leave one out | 312 | 372 | 275 | 37 | 11 | 4772 | 5124 | 0 | 0 |
| 2007 | 32 | Select support | 312 | 372 | 275 | 37 | 11 | 4772 | 5124 | 0 | 0 |
| 2007 | 64 | Catalog | 312 | 1248 | 206 | 106 | 25 | 4544 | 6144 | 1 | 4 |
| 2007 | 64 | Leave one out | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 1 | 0 |
| 2007 | 64 | Select support | 312 | 186 | 296 | 16 | 5 | 4922 | 5242 | 0 | 1 |
| 2007 | 128 | Catalog | 312 | 1248 | 206 | 106 | 25 | 4544 | 7744 | 0 | 5 |
| 2007 | 128 | Leave one out | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 0 | 0 |
| 2007 | 128 | Select support | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 0 | 0 |
| 2007 | 256 | Catalog | 312 | 1248 | 206 | 106 | 25 | 4544 | 10944 | 0 | 5 |
| 2007 | 256 | Leave one out | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 0 | 0 |
| 2007 | 256 | Select support | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 0 | 0 |
| 2022 | 32 | Catalog | 312 | 998 | 179 | 133 | 23 | 3862 | 4598 | 1 | 4 |
| 2022 | 32 | Leave one out | 312 | 812 | 180 | 132 | 24 | 3692 | 4460 | 1 | 0 |
| 2022 | 32 | Select support | 312 | 749 | 191 | 121 | 21 | 3805 | 4477 | 0 | 1 |
| 2022 | 64 | Catalog | 312 | 998 | 179 | 133 | 23 | 3862 | 5334 | 2 | 3 |
| 2022 | 64 | Leave one out | 312 | 189 | 277 | 35 | 7 | 4621 | 5069 | 4 | 1 |
| 2022 | 64 | Select support | 312 | 500 | 260 | 52 | 8 | 4660 | 5172 | 1 | 4 |
| 2022 | 128 | Catalog | 312 | 998 | 179 | 133 | 23 | 3862 | 6806 | 0 | 5 |
| 2022 | 128 | Leave one out | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 2 | 0 |
| 2022 | 128 | Select support | 312 | 188 | 289 | 23 | 5 | 4812 | 5452 | 0 | 2 |
| 2022 | 256 | Catalog | 312 | 998 | 179 | 133 | 23 | 3862 | 9750 | 0 | 5 |
| 2022 | 256 | Leave one out | 312 | 0 | 312 | 0 | 0 | 4992 | 4992 | 2 | 0 |
| 2022 | 256 | Select support | 312 | 188 | 295 | 17 | 3 | 4908 | 5676 | 0 | 2 |

[Previous experiment](Comparative_Research.md#day-30) · [UCI Machine Learning Repository. Car Evaluation](https://archive.ics.uci.edu/dataset/19/car+evaluation) · [UCI Machine Learning Repository. Zoo](https://archive.ics.uci.edu/dataset/111/zoo) · [UCI Machine Learning Repository. Tic-Tac-Toe Endgame](https://archive.ics.uci.edu/dataset/101/tic+tac+toe+endgame) · [Stone. Cross-Validatory Choice and Assessment of Statistical Predictions](https://academic.oup.com/jrsssb/article/36/2/111/7027414) · [Franc, Průša and Voráček. Optimal strategies for reject option classifiers](https://arxiv.org/abs/2101.12523) · [IANA. Time zone and daylight saving time data](https://www.iana.org/time-zones/tz-link) · [IANA. Theory and pragmatics of the tz code and data](https://data.iana.org/time-zones/tzdb-2024b/theory.html)

## Which gains transfer?

The result for a single price change on Day 01 says precisely when a supplemental instrument enters an optimal design. The Day 03 comparison depends on when a consumer needs the full matrix. The Day 13 reversal came from new service observations. The Day 26 improvement needs a particular clock. On Day 30 the compiler can discard alternatives only after the permitted losses are specified. Across the series, the most useful object to reuse is often a decision together with the conditions that let a later calculation keep it.

The public scripts are available for a separate laboratory to examine and extend. The privately supplied rerun kit for the original studies remains separate. Timing observations from this report should be cited with their hardware, scope and accuracy thresholds.
