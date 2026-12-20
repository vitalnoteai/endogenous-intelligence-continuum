# Reusing mechanisms under explicit physical limits

The [registry](registry.json) links each operator to an implementation, arguments, dependencies, resource or conservation rule, scope, evidence and known failure conditions. Evidence is classified as development only. Registration retains falsifiers as well as candidates. The resolver refuses unknown scopes or a request for final evaluation. `python -B registry.py --verify projection D03` rechecks dispatch, capacity and transfer in dependency order. These are analyst mappings to the project's RC-2.2 replay and mechanism-matching concepts. The [D01 evaluation protocol](../protocols/transfer/protocol.json) remains separate.

## Historical identities and equation coverage

The [lineage record](lineage.json) identifies exact byte spans and hashes for 172 numbered E definitions and all 24 HNS definitions in the supplied system bundle. The nested v2 agent package supplies E01–E48. The v3 extension supplies E49–E80, including the flow and reserve equations E51–E62 used below. The reservoir, materials and hospital documents supply E119–E210. **E81–E118 remain unlocated.** The count concerns identifiable source definitions, with no inference about completeness or empirical validity. A separate experiment protocol reuses E01–E07 and an aviation report instantiates E49. Neither changes the numbering.

The handoff's frozen C1.0 document and canonical RC-2.2 identifier are recorded separately. All 24 pinned OCRIR v1.2 runtime source files matched their registrations. The prospective hospital archive contains the same legacy kernel as D07 and three byte-identical mathematics files. This establishes shared ancestry. The full prospective hospital model has a separate scope. Run `python -B lineage.py` against the public catalog or `python -B lineage.py --sources $bundle $handoff $hospital` against the original thirty-system ZIP, November 6 OCRIR handoff and prospective hospital v4 ZIP.

## When can a reserve restore service?

The [C1.0 study](reachability/protocol.json) implements separate structural accessibility and finite-time recovery questions from sections 3.1 and 3.3 of the November 5 master synthesis. At original onset, with no wear and full reserves, 69/72 synthetic traces cannot provide even immediate critical service throughout. **Three water traces can serve all critical offers, yet none of those three can restore the reserve by the deadline.** Adding routine work makes every original trace infeasible. Routine shortfalls are never forgiven for qualification.

For any specified starting wear and suffix, propagate the minimum-release wear path forward. Let m be required release, h the useful recharge available from spare supply before storage clipping and L the least stock required at the next close. The inverse of the [stock transition](../matched_tests/reserve_dispatch/README.md) requires at least max(0,L + m − h) before the step. Work backward from zero, imposing L = K on each protected close for restoration. Exceeding storage K or the release rating makes the section empty. On a protected close, excessive minimum wear also makes it empty. Otherwise this recursion constructs the least qualifying initial stock. The forward test checks that exact rational threshold and a strictly smaller stock when positive. An empty section is checked from full stock.

The [14,256 sections](reachability/results.json) vary start time, initial burden, service class and profile. They are dependent counterfactual slices of 72 traces, with no pending queue at the new start. Positive feasibility refers to continuous controls. Failure even in this relaxation also excludes the discrete grid. The clipped discrete wear recursion does not identify the continuous equilibrium derivative in C1.0 section 3.2. The stability gate remains unknown. Run `python -B reachability/section.py` to recompute [all thresholds](reachability/sections.json.gz).

## Original demand and cumulative recovery

The [architecture study](protocol.json) retains all 36 original offers on every trace, repeats them five times without resetting wear or stock, and asks for full immediate service, full stock and bounded burden at each of the last four closes of each repetition. The 24 traces per profile are development cases. Repetitions carry state and do not increase sample size. The three profiles share one program.

The [dispatch proof](../matched_tests/reserve_dispatch/README.md) permits an exact feasibility test. Let g multiply usable production and keep each offer, opening stock and absolute burden limit fixed. Available source is max(0,gCf − λB). We searched 72 combinations of source availability, burden, conversion loss, release and charge rates per profile. Each table entry gives the **required** multiplier g to pass all 24 traces, rounded to four decimals. One unit denotes unchanged conversion.

| Profile | Original plant | Double recharge rating | Double release rating | Double both rates, perfect access and conversion, zero wear |
|---|---:|---:|---:|---:|
| AI service | 2.1268 | 2.1268 | 1.7613 | 1.6479 |
| Microgrid | 2.0001 | 2.0001 | 1.6629 | 1.5943 |
| Water | 1.9664 | 1.9664 | 1.6020 | 1.5119 |

None of the 5,184 design–trace pairs qualified at g = 1. Even the optimistic column requires additional production. The multiplier documents a missing resource. No device, free input, energy creation or economic feasibility is assumed. This immediate-service bound is stricter than eventual queue clearance in D02. Real networks also require different transport and conversion equations.

[Complete search](search.json.gz) · [Rational witnesses](results.json). For each of 36 groups, the least favorable charging equipment meets the upper endpoint on all 24 traces, including exact flow and stock reconciliation. The most favorable charging equipment fails at the release rating on the lower endpoint for at least one trace. Monotonicity brackets all six combinations between those extremes to less than 10⁻⁷. The conservative interval frontier keeps overlapping points because it cannot prove a strict ordering below that resolution. There are 12 distinct bracket groups per profile. No weighted score cancels a violated limit.

## A learned shortcut that checks where it fails

The [reuse experiment](reuse/protocol.json) searched subsets of the five design axes for equality of the D02 upper endpoints within each group. After 25 proposals the largest removable subset comprised charging efficiency and recharge rate. An external learning routine saved this result to the native D01 agent's temporary SQLite memory. A fresh offline instance retrieved it with one recall action. The temporary database occupied 20,480 bytes. The program then tested 12 new seeds per target profile, with and without a 90% reduction in recharge rating. The historical D01 agent, OCRIR search engine and Physenic are distinct programs. Only D01 memory and recall were exercised in this experiment.

Each group is ordered componentwise. If both corners need the same gain on the bisection grid, every interior design has that answer. Otherwise the program evaluates the entire group, reusing the two computed corners. The [complete results](reuse/results.json) include both resets, every predicted value and the unguarded ablation.

| Target | Full search calls | Generic all-axis test calls | Learned grouping with checks | Incorrect answers without checks, of 72 |
|---|---:|---:|---:|---:|
| Microgrid | 17,538 | 17,538 | 8,670 | 15 |
| Water | 18,171 | 18,171 | 13,607 | 40 |
| Microgrid, limited charge | 19,058 | 19,058 | 19,058 | 60 |
| Water, limited charge | 18,732 | 18,732 | 18,732 | 60 |

Checked reuse agreed with all 288 exhaustive answers. An evaluation call may terminate early. Counts do not measure time, energy, amortization of the original 72-design training search or total implementation costs. The operator and tests were designed after observing related profiles. These cases cannot establish generalization to concealed problem families. [DreamCoder](https://arxiv.org/abs/2006.08381) motivates retaining executable abstractions and [FunSearch](https://www.nature.com/articles/s41586-023-06924-6) motivates executable evaluation. Neither was executed as a comparator.

Run `python -B check.py` and `python -B reuse/study.py` here. For fresh native inputs add `--archive $bundle` to the second command. To regenerate the large design search run `search.py` in a clean copy of this directory with its output absent. It opens the output exclusively. The [original protocols](../protocols/README.md) retain jurisdiction over competitive claims.
