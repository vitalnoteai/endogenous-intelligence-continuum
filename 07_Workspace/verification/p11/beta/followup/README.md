# Beta local follow-up decision

**I veto switching the default automatically.** The learned portfolio completed three additional Alpha cases. On Beta it lost a case that both controls solved, and it lost a synthetic case relative to breadth. The [frozen rule](audit/FOLLOWUP.md) requires a gain on every set without reversals. The previous default should remain available. This separate experiment cannot change the [original P11 verdict](../review/DECISION.md).

## Observations

| Set | Incumbent | Breadth | Portfolio | Portfolio gains and losses versus breadth |
| --- | ---: | ---: | ---: | --- |
| Fresh Alpha | 1/7 | 1/7 | 4/7 | A02, A04 and A05 gained |
| Fresh Beta | 2/7 | 2/7 | 1/7 | B01 lost |
| Synthetic validation | 38/96 | 42/96 | 51/96 | 10 gained and one lost |

On Alpha all three methods succeeded on A01. On Beta all succeeded on B06. All other unmet reviewer assignments were missing programs, with zero complete but incorrect submissions. The synthetic comparison against the incumbent gave 15 gains and two losses. The [machine-readable audit](audit/comparison.json) identifies each gain and loss with zero-based indices on the synthetic batch.

The portfolio and breadth controls used the same inference engine with six rounds, width 56 and at most 80 conditional pairs per problem. The portfolio changes only the ranking mixture. The incumbent used a different procedure and lower search ceiling. Reported vector visits were as follows.

| Set | Incumbent | Breadth | Portfolio |
| --- | ---: | ---: | ---: |
| Alpha | 688,200 | 2,721,870 | 1,861,710 |
| Beta | 726,380 | 2,815,580 | 2,923,100 |
| Synthetic | 6,613,970 | 23,381,900 | 21,743,340 |

Branch pairs and early stopping also differ. The recorded elapsed times of 5.42 seconds on Alpha and 6.54 seconds on Beta cover all three methods together. No per-method time or total cost parity follows. The fresh tests are small targeted examples in a shared integer grammar. They give no evidence about open-ended projects or superiority over humans.

## Attribution and replication

I inspected the frozen learner, curriculum, runner, settings and recorded policy after blind judgments were locked. The engineer supplied the generation process, features, search engine and allocation procedure. The learner selected expressions and the seven-part mixture by measuring retention of its own intermediate computations. No domain IDs or keyed answers appear in the inference path. The 384-case development score measures intermediate steps retained, from 182 to 244 with 87 gains and 25 losses. A single leading expression remained at 195 across all three generations. The mixture improved this separate development metric. The full transfer comparison shows both positive and negative effects of the ranking change. It supplies no basis for an automatic switch.

Both examiners authored cases on a common host after the freeze and independently scored every anonymous slot. Their 42 binary decisions agree. The [independent Alpha reconstruction](audit/peer_reference.py) matched all visible outcomes and 1,120 private probes. I committed those hypotheses before opening Alpha's key or submissions. The [Beta case lock](sealed/LOCK.md) covers all seven of my own tasks and preflight controls.

The first three pairs share related structures. A01/B01 are signed and unsigned second differences. A02/B02 both concern the area of an open tray. A03/B03 concern periodic dispatch with different rules. All were preserved. These overlapping mechanisms limit the number of distinct lineages.

A useful diagnostic emerged after unblinding. The portfolio found a valid tray expression on A02 and withheld its answer on B02. I used my bounded evaluator to test the unchanged submitted A02 expression on B02. It matched all 36 examples, ten queries and 160 private probes. The representation could express the answer. The search did not reliably find it across two sets of examples of the same rule. This later check earns no credit and leaves B02 failed.

## Verification

The separate study was frozen at `d1d5f88e24e0851eed4663575510f2501cd6f4de`. Its [source hashes](audit/frozen.json), [signed preregistration](registration/), [public release](release/), [sealed generation and grading](sealed/), [Alpha cross-grades](blind/A/) and [Beta grades](blind/B/) remain available. The signing key is the one pinned in Beta's original registration. The shared environment creates a digital audit trail without independent human or institutional custody.

Run the following command from the repository root with CPython 3.14.3 and cryptography.

    python -IB 07_Workspace/verification/p11/beta/followup/replay.py

This verifies signatures, reconstructs Beta's data, validates Alpha's references independently, regrades every answer, checks role mapping and resource counters in the two archived runs, and recomputes the decision from the archived results and synthetic case vectors. It reads [the sibling Alpha package](../../alpha/followup/) and [the coordinator's run records](../../runs/). It does not execute the candidate or repeat training. I inspected the frozen sources and audited the supplied synthetic outcomes without invoking the solver. The coordinator's separate verification handles the candidate replay.

**Signed role** — Beta, digital replication examiner. The enclosing manifest binds this decision and all listed evidence.
