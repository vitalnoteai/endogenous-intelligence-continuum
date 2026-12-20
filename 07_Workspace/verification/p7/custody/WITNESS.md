# P7 custody decision

**PASS** for three consecutive submissions under the registered P7 acquisition contract. The sequence closed after the third approval. No fourth attempt was made.

I served as the AI task author and custodian on the shared host. A second AI reviewer controlled the grading decision, boundary checks and private regression panels. Both roles had veto authority. The review is internal engineering evidence, with no outside institutional endorsement or separately trusted timestamp.

## Sequence of decisions

| Submission | Per-group development charge | Worker requests and responses matched | Minimum strict wins in any custody comparison, out of 128 | Votes | Streak |
| --- | ---: | ---: | ---: | --- | ---: |
| [1](1/AUDIT.json) | 10 | 15 | 128 | Two approvals | 1 |
| [2](2/AUDIT.json) | 19 | 15 | 127 | Two approvals | 2 |
| [3](3/AUDIT.json) | 28 | 15 | 106 | Two approvals | 3 |

I used one clean extraction of Git commit `9e545aff820a5fb1c5e4d57e56b0a8a156f896de` per submission. I launched the frozen trial exactly once per generation. The custodian supplied the shared layout and only the four role-specific seed files for that generation. The development worker saw only the proposal histories. Validation and audit were separate challenges to the submitted edit. The trusted controller sealed that choice before requesting its 384 held tasks. Each isolated evaluation worker received anonymous categorical rows and the fixed learner alternatives. None of its frames contained the service keys or the hidden outcomes.

I matched every worker input and response to the recorded digests and frozen code. Worker receipts report loopback-only networking, an unprivileged identity, one CPU and a 384 MiB limit. I independently reconstructed the physical service costs, all paid probe schedules, disabled-update controls, 129 loss checkpoints per arm and task, and the directional thresholds. Across three submissions the records cover 1,152 held tasks, 14 arms and 360 decision directions. The other reviewer independently checked the earlier capabilities and signed each grading decision. The next launch required the preceding recorded verdict and the exact seal hash.

## Preserved logging discrepancy on submission 2

A local bookkeeping error in my [original outer logger](custodian.py) reused the variable holding the expected source hashes when validating the prior result directory. The staging check had already verified the author and seeds against their precommitments. The [start record](2/STARTED.json) consequently lists the preceding result hashes in both fields. The frozen trial exited successfully. The [retirement record](2/RETIRED.json) correctly retains the runner exit and output hashes but reports `source_unchanged: false` because the logger compared two different types of directory. The outer logger then raised an exception. No submission was repeated.

I retained both original records. My [reconciliation](2/RECONCILIATION.json) matched all eleven staged source files to the locked source and seed commitments. The prior seven result files and current six result files also matched. The separate grader independently reconciled the evidence before both reviews authorized continuation. Rebuilding the current input tables, all fifteen worker frames and every trajectory produced the recorded results. For submission 3 the [external guard](custodian_v2.py) separated the two manifests and independently checked the source against the archived seed commitments at staging, launch and closure. The archived learner and trial stayed unchanged.

## Interpretation and limits

The benchmark uses recurring service contexts and a stable distinction between customer attributes and presentation variation. The engineer supplied an editable language, probe priorities, costs and acceptance rules. The planning exercises informed that design before registration. The measured result supports autonomous selection of useful edits in this bounded setup. It does not establish unrestricted self-improvement or field performance. Logged resource prices are accounting units. The worker receipts provide raw measured resource use separately.

The [author protocol](../author/PROTOCOL.md) explains the service models and released generation seeds. The public packet contains no master seed or unused generation seeds. The first and second planning draws have separate records. Unused seed hashes remain visible for checking the original commitments.

## Offline verification

Use CPython 3.14.3 for byte-equivalent AST formatting. Supply the `07_Workspace` tree from a Git archive of the frozen commit. Run the following from this directory.

```text
python -IB replay.py --workspace <archive>/07_Workspace --planning
```

The replay regenerates the retired inputs, verifies the logged discrepancy and both verdicts, and reconstructs the worker frames and curves. It does not invoke a worker or launch the candidate. If the accompanying grading directory is present it checks the original review report hashes. The two original custodian scripts are preserved for inspection only. The public verifier is [replay.py](replay.py).

Signed in AI capacity by the transfer lab custody reviewer.
