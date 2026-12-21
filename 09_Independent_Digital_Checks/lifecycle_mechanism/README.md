# Open test of the lifecycle mechanism

The manuscript's controller adds a weighted sum of 19 lifecycle field components, P = Σ ω_k φ_k, to its scalar score (S17), and several of those components also scale the state increments (S7 to S13). A private run on December 18, using the authoritative v0.4 generator, removed the 19 score terms and saw no change (deficit 0.0095 with and without; 89 of 90 decisions identical). That run is unpublished, and the generator is private. This folder makes the question public. [s1sim.py](s1sim.py) implements every published equation in Supplement S1. The parts S1 leaves to private code (dependency graph, baseline demands, action table, demand surges, initial state) are filled with declared random stand-ins drawn per seed, so these numbers do not reproduce the manuscript's. They test the mechanism class.

## The mechanism, from the equations alone

At the published call sites F = ε = g = 0 (S1, lines 62 to 63). Substituting that into the component table:

- Three components are identically zero: φ9 = F, φ11 = ε, φ13 = ε + F.
- Four are the same quantity, mean uncertainty V: φ7 = V, φ8 = V + ε, φ12 = ε + V, φ19 = V + ε + g.
- Most of the rest are sums of quantities S17 already scores directly: D, R, Q, B, S and V. P adds 0.35 to the weight on D, which S17 already weights at 13 (about 2.7 percent more). The components carrying information S17 lacks are U (overload), mean strain exposure ē, the worst-node margin, and the care-system term φ18.

So P mostly re-weights what the score already sees, by a few percent. A finite argmax over candidate courses only changes when that small re-weighting reorders near-tied candidates. This explains the December 18 null without assuming the lifecycle idea is wrong. In the score, these terms are mostly a restatement, not new information.

There is a second, sharper consequence. Any quantity computed once per decision, before the candidates are forecast, adds the same amount to every candidate's score, so it cancels in S19's difference J_h(a) − J_h(∅). Supplying F and ε that way therefore cannot change a single decision. To matter, a lifecycle quantity has to be evaluated separately along each candidate course's own forecast. The clinical analogue is an early-warning score taken before treatment. It is identical for every treatment option, so it tells you to escalate but not which treatment to choose. Only scoring each option's predicted course can do that.

## The experiment

[experiment.py](experiment.py) fixed 13 conditions before any result was read and ran them on 100 seeded worlds in each of two resource regimes: ample (compute balance 40) and scarce (10). The outcome is mean deficit D per cycle over 90 cycles, compared by paired bootstrap. After the first run showed the "closed loop" exactly inert, as predicted above, two conditions were added: F computed per candidate course, with and without the score terms. They are marked as post hoc in the code.

| Contrast (ample regime) | Mean deficit change | 95% CI | Worlds worse / better / same |
| --- | ---: | --- | --- |
| Remove lifecycle score terms | +0.00014 (+11%) | +0.00003 to +0.00029 | 15 / 11 / 74 |
| Remove lifecycle coupling in the dynamics | −0.000001 | ≈ 0 | 0 / 13 / 87 |
| Shuffle the 19 weights | +0.00004 | 0.00000 to +0.00008 | 6 / 3 / 91 |
| Remove score terms when the forecast model is stripped of propagation and reserve | +0.00021 (+16%) | +0.00008 to +0.00040 | 18 / 10 / 72 |
| Feed F and ε as at the published call sites | 0 exactly | 0 | 0 / 0 / 100 |
| F per candidate course, versus the open controller | −0.00013 (−10%) | −0.00024 to −0.00004 | 7 / 16 / 77 |
| Remove score terms when F is per course | +0.00027 (+23%) | +0.00013 to +0.00044 | 28 / 16 / 56 |
| Horizon 4 versus 1 | +0.00194 for horizon 1 | +0.00154 to +0.00240 | 92 / 5 / 3 |
| Predictive versus reactive | +0.00589 for reactive | +0.00522 to +0.00660 | 100 / 0 / 0 |

In the scarce regime none of the lifecycle contrasts is distinguishable from zero, except F per course, which raised deficit by 0.00182 (CI +0.00023 to +0.00438). There, earlier action burned the compute balance before the surge arrived. Horizon and predictive control also stop helping in that regime.

## What it means

The lifecycle terms do measurable work only under three conditions: the controller has resources to act on an early warning, the warning carries information the base score lacks (most of all when the forecast model is wrong), and the warning is evaluated per candidate course rather than once per decision. Under those conditions, wiring F into each course's forecast and keeping the score terms produced the largest effect in the matrix, about 19 percent lower deficit than the same controller without them. Under scarcity, the same early warning can hurt, much as early escalation drains a resource-limited system in a mass-casualty response.

For the real generator, the next decisive test is the same matrix on v0.4: dynamics-coupling ablation, F per course, and a deliberately stripped forecast model, across many more than three seeds. This open simulator gives the predictions that run should confirm or refute. Removing the score terms with an exact model and ample resources should change little, as December 18 found. Removing them with a stripped model, or with F per course, should hurt.
