# Independent code review within this execution session

Reviewed `run_mechanism_benchmark.py`, `external_oracle.py`, the admission patch and regression checks, the patched learner/search implementation, source-change receipt, frozen artifact hashes, and recorded results. No experiment was rerun and no sealed source was modified. The six source/test/oracle artifact hashes match the prospective seal.

## Admission and holdout separation

No critical failure found in the repaired admission path. Structural promotion now depends on development and gate verification. Fallback search returns a body only after those checks and the patch no longer conditions admission on its final-report accuracy. The retained procedure examples contain development/gate examples. Final accuracy remains logged but does not affect the subsequent proposal path exercised by this benchmark.

Each lineage constructs its 128-input holdout per domain before learning, then replaces every source input draw with a filter excluding those values. This filter also covers initial skill construction and internal final-report inputs. The code checks zero overlap, seals candidate bodies and states, then invokes the separate scorer. Thus the external holdout is excluded from learning within each independently initialized lineage. It is not an adversarially isolated external testing service or a test of new mechanism families.

## Budget and result interpretation

All arms receive the same per-task ceilings: 2,500 search primitive calls and 120,000 total construction primitive calls. Actual use differs and is reported. Dynamic-program bookkeeping is excluded from the primitive metric, as the protocol states; local wall times are separate. Common initial skill construction is shared and outside the reported per-task construction figures. The supported cost claim concerns marginal task construction, not an equal expenditure of every kind of computation.

The 100% versus 60% result supports the compositional procedure method over the bounded enumerator on these fixed three families and five repeat targets. Compositional retention and compositional frozen both achieve 100%, with identical mean primitive-call totals. This experiment therefore establishes no added inheritance benefit in the strong compositional arm. Enumerative retention improves from 20% to 60% relative to its frozen control. The enumerator's three-token depth limit is a material comparator restriction and is already disclosed.

The degenerate bootstrap intervals reflect identical task-pass fractions across input-seed lineages. They do not capture uncertainty across new grammars, task families or commercial systems. No commercial competitor was executed.

## Accounting correction required in reporting

`external_oracle.py` executes both candidate and truth only when `selected_body` exists. Its output nevertheless assigns truth primitive calls to tasks with no body. The construction measurements and pass rates are unaffected, but `external_evaluator_calls` overstates actually executed scoring work for failed enumerator tasks.

| Arm | Recorded evaluator-call total | Actual total implied by executed code path | No-body tasks |
|---|---:|---:|---:|
| Compositional retention | 2,138,112 | 2,138,112 | 0 |
| Compositional frozen | 2,138,112 | 2,138,112 | 0 |
| Enumerative retention | 1,474,560 | 811,008 | 96 |
| Enumerative frozen | 1,155,072 | 172,032 | 192 |

Preserve the sealed oracle and original records. Reconcile these values in a separately labeled reporting correction, or explicitly label the original fields as scheduled scoring workload. This accounting issue does not overturn the accuracy comparisons, admission repair, or equal budget ceilings.
