# D01 transfer evaluation design

The evaluation asks whether capabilities acquired on a released curriculum improve verified engineering outcomes in an independently held-back technical domain. It separates improvements from reusable learning, the contribution of two proposed mechanisms and performance against actual competing systems. The [protocol](protocol.json) defines the paired comparisons and the evidence needed to qualify them. No production evaluation is sealed or executed.

| Comparison | What it can identify if independently validated |
|---|---|
| Persistent D01 vs reset D01 | Benefit of retaining acquired state after identical training opportunities |
| Persistent vs retrieval-disabled | Contribution of reading the reusable capability store during assessment, with the same trained checkpoint |
| Persistent vs promotion-disabled | Contribution of promoting verified capabilities during the matched curriculum |
| Persistent vs each strongest eligible external system | Comparative engineering gain under equivalent task access, compute, tools and human assistance |

The historical D01 package exposes an agent API, persistence and recall interfaces, and an ontology index. Its offline arithmetic fixture and reported 15 tests provide no observed transfer effect. The separate OCRIR and Physenic mechanisms have different source identities. A genuine reusable promotion mechanism and its isolated ablation have to be demonstrated in the selected D01 build before the corresponding comparison can run. [Native source inventory](../../source_inventory/inventory.json) · [Registered D01 scope](../domains.json)

**Custody precedes learning and scoring.** Independent authors select the benign target problems and their provenance. An independent custodian checks disjoint problem and mechanism lineages, holds private salts and encrypted task/verifier contents, and signs blinded task and scoring commitments. Each assessment block starts from its assigned frozen state and receives the same allowable information. Arm identities stay hidden from adjudicators until completion. No development-side task generator or benchmark file substitutes for that custody chain.

**Scores stay in task-native units.** Within a family, the scorer pairs independent problem blocks and reports the oriented median difference, an exact directional sign test and a distribution-free two-sided interval for the median. The intervals have at least 95% simultaneous familywise coverage across the entire prespecified roster. With M planned comparisons, each interval receives an error allowance of 0.05/M, divided equally between its two tails. An endpoint passes only when the lower end strictly exceeds the practical margin and the directional sign test passes at 0.05/M. Small samples can produce an interval unbounded in both directions, and touching the margin cannot qualify. Repeated seeds and variants within a lineage contribute one block under a precommitted aggregation rule.

The domain sponsor still needs to justify each practical margin from engineering consequences and measurement repeatability and then freeze sample size, comparison roster, failure handling, competence criteria and budgets. Failed, missing, late or invalid runs stay visible. Capacity, cost and critical failures have separate endpoints. Further external prerequisites include a verified train/persist/reset implementation, actual family-specific leading eligible builds, authorized access, independently auditable resource equality, trusted custody signatures and blinded adjudication. Native GitHub Copilot eligibility and exact version remain unresolved in the existing access record. [Comparator access record](../access/access_matrix.json)

## Software checks

Run from this directory using Python 3.11 or newer and the standard library.

```powershell
python -B check.py
```

The [synthetic verification receipt](synthetic_verification.json) covers 24 checks. The software checks the exact central order-statistic ranks for sample sizes 1–30, both metric directions, small samples, ties and the simultaneous coverage allocation. In an illustrative roster of eight contrasts, eight unanimous gains pass the directional test but leave the two-sided interval unbounded. In a separate 18-block fixture, three ties leave its finite lower end exactly at the margin despite a passing directional test. Neither fixture qualifies. Other controls cover absent margins, missing records, protected failures, resource asymmetry, altered checkpoints and unequal information. All task gains and practical margins in these fixtures are synthetic.

The [scorer](score.py) accepts a deidentified JSON object with `profile` and `records`. [check.py](check.py) supplies a working synthetic schema in `fixture()`. A correctly structured independent receipt has one adjudicated native endpoint per arm and prespecified block, protected outcomes, actual meter values, frozen checkpoint/mode identifiers, and task, resource-policy and adjudication commitments. The score command consumes these receipts only.

```powershell
python -B score.py --receipts 'PATH/deidentified_block_receipts.json'
```

The output always leaves production qualification unassessed. Trusted signatures, task independence, real build behavior, original scoring of submitted engineering artifacts, comparator selection and practical-margin authority require independent verification outside this arithmetic checker.
