# Independent digital checks

The [December 21 external evaluation](https://claude.ai/artifact/QAyB8JAHj8ofuskMqFqcYQ) graded independence D, baselines D+ and lifecycle-mechanism evidence D-. Its central objection was that every examiner, rival and replicator in P1 to P11 was an AI session on one account and one machine. This folder replaces each missing outside party with a digital equivalent whose independence comes from somewhere other than this project: code maintained by other organisations, answer keys published by other people years ago, and hardware and clocks the author does not control.

None of this is human or institutional sign-off. It removes the dependence on the project's own sessions wherever a machine can stand in, and it says plainly where a machine cannot.

| Missing outside party | Digital equivalent here | Where its independence comes from |
| --- | --- | --- |
| A standard rival for P11 | [Clean-room solver](p11_rival/cleanroom.py): exact tensor-network counting (opt_einsum) plus Google OR-Tools CP-SAT | Written from `CONTRACT.md` alone; imports nothing from this repository; the solving is done by externally maintained libraries |
| Outside task authors and answer keys | [23 contract-format projects](outside_key/projects.py) whose feasible counts were published in the OEIS or as textbook formulas (and the all-different repair they exposed) | The keys were written by mathematicians outside the project, decades before it existed, and cannot have been fitted to EIC |
| An outside replication lab | [GitHub-hosted runners](../.github/workflows/independent-digital-checks.yml) on Ubuntu, Windows and macOS replay the whole record on every push | Third-party machines, fresh images, public logs |
| A trusted clock and custodian | Sigstore build-provenance attestations of every result file | A public transparency log; no key held by the author or any AI session |
| A portable record | [P8 receipt binding](portability/p8_receipts.py) and [frozen P10 inputs](portability/p10_inputs.py), both produced on GitHub's Windows runner | The original bytes were reproduced there before any binding was written |
| A public test of the lifecycle mechanism | [Open simulator](lifecycle_mechanism/s1sim.py) implementing published equations S1 to S19, with a [pre-declared ablation matrix](lifecycle_mechanism/experiment.py) over 200 worlds | Anyone can run it; it does not depend on the private v0.4 generator |

## Results

**P11 standard rival.** On all 30 registered projects (60 stages: the 14 retired competition projects, 14 fresh variants and 2 stress problems) the clean-room solver matched every sealed reference answer, 60 of 60, in 35 seconds on a 4-core container. Two programs that share no code now agree with the reviewers' answer key, which independently confirms the key. It also means an off-the-shelf solver completes this problem class at least as well as standalone EIC (13/14 originally, 14/14 after the capacity repair). P11's comparison is therefore a tie with a standard tool at best, not a win. See [rival_results.json](p11_rival/rival_results.json).

**Outside answer key, and the repair it led to.** There are 23 projects keyed to published counts (n-queens, derangements, ménage numbers, independent sets in grids, ring colourings, Langford pairings, magic and Latin squares, compositions). The frozen EIC entrant matched 16, declined 7 and gave no wrong count. All 7 refusals had the same cause. A group of 9 to 12 choices that must all differ links every pair of choices, so variable elimination has to build one joint table over all but one of them. For 12 seats that is 12^11 rows, against a 3.2-million-row workspace.

The engineered repair, [frontier.py](../07_Workspace/bridge/continuum/finite/frontier.py), assigns choices one at a time. For each partial assignment it remembers only which values the all-different group has used and the values a still-unfinished sentence needs, and it merges partial assignments that agree on both. Twelve seats then need at most 924 used-value sets. It runs only when the dense and sparse methods both decline, so every earlier answer stands. It keeps the same workspace limits and still refuses when they are exceeded. The repaired entrant matched all 23 published counts with none wrong; most finish in under half a second and the slowest, 12-queens, in 2.4 seconds. It also solved twelve-seat derangements (176,214,841 arrangements), which the rival declined; that case's optimum count was confirmed by inclusion–exclusion. The rival matched 22. On the 22 projects both answered, the two programs agreed on every optimum and optimal count. The repaired entrant is still 60/60 on the P11 stages ([check_structured.py](p11_rival/check_structured.py)). Run on its own, the new method answered 55 of those 60, got none wrong and declined the other 5. See [outside_results.json](outside_key/outside_results.json). This is an engineer-written repair, so under the plan's working rule it counts as platform engineering, not as EIC improving itself.

**Portability.** With Python 3.14.3 (the interpreter on the run cards, which bundles zlib-ng 2.2.4), GitHub's Windows runner reproduced all 64 compressed P8 receipt hashes byte for byte. Its binding of each receipt to its uncompressed content now lets the P8 custody replay pass on Linux, where gzip output differs. The same runner regenerated every P10 input packet with the identity sealed in the ledgers. With those frozen inputs, every P10 check passes on Linux and all seven searches regenerate their sealed winners, with fitted constants within 7e-8 relative. Six searches also regenerate exactly the same sets of searched structures and finalists. The adaptive A2 search branches differently at a near tie (89 to 91 percent of searched structures shared, depending on the machine), yet it still lands on the same winner. On GitHub's Ubuntu runner, the B-screen winner swapped with a sealed finalist whose development error ties it to within 1.5e-10 relative. The check accepts only that kind of rounding-level tie.

**Lifecycle mechanism.** See [lifecycle_mechanism/README.md](lifecycle_mechanism/README.md). In short, the lifecycle terms change about 1 to 2 percent of decisions. When the controller has resources to act, they lower deficit by about 10 percent (19 percent when the forecast deficit F is computed for each candidate course). Under scarcity, they show no detectable benefit. Feeding F and ε in as the published call sites would supply them changes nothing at all, for a structural reason the README explains.

## What this cannot close

P11's own criterion is a useful advantage over expert human teams and leading systems at matched time and cost. No digital stand-in can supply a human expert's deadline result, and this folder does not claim to. The open simulator tests the mechanism class from the published equations; the manuscript's own numbers still come from the private generator, which these checks cannot reach.

## Reproduce

From the repository root with Python 3.14.3:

```sh
python -m pip install -r 09_Independent_Digital_Checks/requirements.txt
cd 09_Independent_Digital_Checks/p11_rival && python -I run_rival.py /tmp/rival.json && cd -
cd 09_Independent_Digital_Checks/outside_key && python -I run_outside.py /tmp/outside.json && cd -
cd 09_Independent_Digital_Checks/lifecycle_mechanism && python -I experiment.py /tmp/mechanism.json && cd -
python -I 09_Independent_Digital_Checks/portability/p8_receipts.py
python -I 09_Independent_Digital_Checks/portability/p10_inputs.py
python -I 09_Independent_Digital_Checks/compare.py /tmp
```

Timeouts make coverage in the outside-key run machine-dependent, so `compare.py` fails on any wrong answer or changed conclusion but only reports coverage differences.
