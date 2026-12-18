# Executed construction-engine revision

The new execution path evaluates every one of the 154 configurations in the
existing six-gene grammar. It batches independent nonlinear trajectories and
uses the existing exact cut expression for the four-node flow network, the
analytic eigenvalue of the two-state feedback matrix, and the original chain
reachability bound. The model equations, design variables, capital limit,
qualification criteria and development scenarios remain unchanged.

## Verified result

Before final evaluation, 4,928 paired trajectories across eight development
profiles matched the original scalar implementation on every discrete outcome
and selected configuration. The largest numerical discrepancy was
1.0303 × 10⁻¹³ against the declared 10⁻⁹ tolerance.

Final evaluation used 32 fresh seed clusters and four problem families, giving
128 independently selected configurations per method. Every method's selected
configuration was sealed before generating its held-out forcing. All final
outcomes were evaluated through the original scalar implementation.

| Method | Candidates per problem | Total search CPU, seconds | Mean held-out utility | Feasible held-out cases |
|---|---:|---:|---:|---:|
| Revised batched exhaustive construction | 154 | 1.343497 | 5.538470 | 104/128 |
| Scalar exhaustive construction | 154 | 213.748861 | 5.538470 | 104/128 |
| Earlier construction with compiler | 32 | 76.437191 | 5.529932 | 105/128 |
| Stronger earlier search without compiler | 64 | 113.366124 | 5.527337 | 104/128 |

The revised implementation selected the same configuration as scalar exhaustive
enumeration in **128 of 128 cases**. It used **99.3715% less search CPU**, with
a seed-cluster 95% interval of **99.3374% to 99.4035%**. This is an execution
improvement with identical selected designs and outcomes within this grammar.
The enumeration covers the complete finite set under the original
lexicographic selection rule, so the selected development rank is optimal in
that set. This does not imply that every selected design satisfies every
constraint or generalizes successfully to unseen forcing.

The utility difference against the earlier 32-candidate compiler was
**+0.008538**, with a 95% interval of **−0.046244 to +0.059436**. Against the
64-candidate comparator it was **+0.011133**, with a 95% interval of
**+0.008187 to +0.014257**. Neither establishes the predeclared meaningful
improvement of 0.02 utility units. No general capability superiority is claimed.

The 32- and 64-candidate comparisons have different proposal counts from the
exhaustive methods. CPU, proposal counts and physical rollout counts must not
be substituted for one another. Each candidate uses four 48-step development
trajectories. The exhaustive method therefore performs 616 trajectories per
problem, even though they share vector operations.

## Offered-load stress evaluation

Already selected designs were evaluated at 1.0, 1.25, 1.5 and 2.0 times the
original offered arrivals with unchanged assets and shocks. The 2,048 results
are in `offered_load_stress.csv`. These are offered-load stress tests. They are
not a certification of peak operating capacity: the inherited feasibility
definition allows a terminal recovery window, and its static flow criterion
still uses nominal need. Failures, queues and all lower service rates remain
in the records.

## Provenance and reproduction

`cases.csv` contains the 512 method/problem records. `summary.json` contains
the seed-cluster comparisons. `parity.json` records the independent scalar
checks. `PREEXECUTION.json` and `source_manifest.json` identify the frozen
implementation and source hashes.

All experiment records and selection receipts were written before the final
summary encountered a full disk. Cache removal and byte-identical input
deduplication restored space. The summary was recalculated from the intact
128 records, without rerunning selection or changing source; the recovery
receipt records this explicitly.

Complete executable construction code and raw nested trajectories remain in
the owner evidence archive under the repository's existing source-distribution
policy. This public addition contains curated results and independently
recalculable comparisons. No commercial AI agent was executed in this study.
