# P1 feasibility review at 8ea8243

**Verdict.** The shared completion check preserved every feasible plan and native cost on the public and retired schedules. The AI examiner used a separate workspace on the same machine. This internal check covered the fixed P1 revision `8ea824340ad26cb218ca88fdcdf3cee9f4931d8c`.

| Workloads | Complete tasks | Schedules enumerated | Feasible | Retained | Extra or changed |
|---|---:|---:|---:|---:|---:|
| Public evaluation | 144 | 161,520 | 16,732 | 16,732 | 0 |
| Retired first draw | 144 | 161,520 | 12,482 | 12,482 | 0 |
| Public development | 24 | 26,920 | 4,056 | 4,056 | 0 |

Each evaluation set includes 36 measured follow-ups and 36 impossible tasks. I matched the requested measurements to their follow-ups and counted identical public repeats once. A separate enumerator tested every order or sequence of pump settings. I compared the complete plan-to-cost map with the map reached by exhaustive traversal of the bundled worker. Every retained transition also matched the original state, features and replay output. The check removed 400 additional prefixes in public evaluation and 516 in the retired draw. None belonged to a viable completion.

For rail, every pending train requires another separation interval after the current train. For manufacturing, every distinct remaining batch different from the current batch requires at least one setup. The resulting lower bounds on time, energy and scrap cannot exceed what any completing schedule must use. For any release time, every pending job released then or later must fit after that time. This includes the separations between those trains. The shared filter leaves water transitions unchanged.

## Runner and repeat checks

- The child loads the complete registered worker and bound as a named module. The wrapper is active before training or application. All three policies share it. The replay uses the same bound around the original transition function.
- A separate local child run on the six previously unresolved original-order cases returned six plans. It charged 48 transitions on each, including 26 rejections by the shared filter. This exercises counting and execution on retired cases only. Prior results remain unchanged.
- The isolated runner specifies a pinned image, separate frames for candidate and grader, no candidate mounts, a read-only root, disabled network, an unprivileged user, and limits on process count, memory, CPU, elapsed time and output. This review inspected source and used the local Python child. It did not launch Docker or remeasure containment.
- All 16 files listed in `second-freeze.json` matched. Its first-draw file entries were unchanged. The input commitment matched `second-commitment.json`. No second-draw tasks were accessed.
- The repeat tool imports `verify.py` outside that freeze. The review separately checks its SHA-256 against `4eb9bac32991043d9905e8984d8592f3ea982ca7fec7f217bb679535558af289`. The custodian must verify prior public completion and enforce one authorized private submission across output directories. The runner refuses to recreate an existing split log in the same directory.

## Reproduce

Run the [portable review](p1_filter_review.py) from the frozen revision's `07_Workspace` with a standard Python 3.11 or later interpreter. A copied script reproduced the [JSON evidence](p1_filter_review.json) byte for byte.

```text
python -I -S -B path/to/p1_filter_review.py --out review.json
```
