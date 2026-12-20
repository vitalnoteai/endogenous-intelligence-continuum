# P1 examination 02

**Scope.** Qualification of the testing system only. No later phase is authorized. This is an internal AI examination in distinct working directories on a shared computer. It cannot establish independent human custody.

| Role | Responsibility and right to stop |
| --- | --- |
| Transfer lab | Custodian. Creates the private exam, keeps inputs out of the development tree until the candidate is frozen, checks hashes and controls the one reserved attempt. Can refuse mismatched software. |
| Shift lab | Writes a separate service grader and comparison protocol. Can reject any inconsistent score or missing measurement. |
| Audit lab | Freezes deliberately bad inputs against the starting build and repeats them after fixes. Can reject a false win. |
| Builder | Supplies fixes, metered runner, registry and release. Cannot approve its own external qualification. |

The first exam is retired to regression use. The second exam was generated against service-1 at `efc8cda6e1228ba0ef246a00e2ae038323d99eb1`. It has 12 independent groups per service, four design patterns per service and 36 groups in total. Each has base and changed workloads, an impossible case and a missing measurement. A permitted request opens the measured follow-up. This gives 144 initial cases and 36 follow-ups, with 108 feasible tasks, 36 proofs and 36 requests per method. All methods receive the same public inputs, with 48 transition checks per solve. A generation check found at least four valid plans per feasible task. A changed constraint reduces the feasible set or raises the optimum.

## Custodian commitments received before candidate execution

| Item | SHA-256 |
| --- | --- |
| Manifest | `94e48fb90726388f397edcbe6bfad7ef5fccccca14501fcbb4f18803e8494fb7` |
| Private input | `9a90327fe936dc32cff92115fcaabc3998e9fcfb9705890e500bb6e9702b1190` |
| Generator | `46799209c5f4042cfc1d87c097d07120417328aad7d905bf2a230557dcdc9c0f` |
| Private seeds | `c6e7566652e403ed633d95127dbe77e975a70cf7fa2d181e634e5250f3270019` |
| Custodian program | `7a16ae29b3c4318831dd87cd31036e8ffe0a5bc48ba18fd3bb4cefdc5caff50e` |

The actual test inputs are retired once released. Any replacement trial requires fresh custody and a new commitment. Replaying a submitted result is a verification step with no power to overwrite the attempt.
