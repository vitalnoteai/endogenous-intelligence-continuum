# Beta replication and adjudication

Read the [decision](DECISION.md), [original registration](private/registration/PROTOCOL.md) and [case lock](private/LOCK.md). The folder named `private` preserves the pre-release structure of the now public questions, targets, committed seed openings, controls and graders. The signing secret is excluded. The [release](release/) file set is the public challenge and commitment distributed before attempts. Raw questions and responses were compared to the signed packages. The coordinator's [original run receipts](../../runs/) include unblinded roles and timing.

## Replay from the packaged tree

With CPython 3.14.3 and cryptography available, run this from the repository root.

    python -IB 07_Workspace/verification/p11/beta/review/replay.py

This verifies the signed Beta evidence, Alpha's original lock and score files, reproducible Beta generation, 14 independently reconstructed Alpha references, both blind assessments, the comparison of all 196 decisions, and the linked raw timing and response audit. It reads the sibling [Alpha review](../../alpha/review/) and the two original run folders. It makes no model calls. Signed files must preserve their original bytes. The first registration's raw public-key SHA-256 is `3884d375e430eb10abf0b7c4d0fef8231cd206fdd4e1e82bc4c27f41e64914ee`.

The separate coordinator replay uses NumPy 2.5.4, Git history and the same interpreter. I also ran both of these checks after unblinding.

    python -IB 07_Workspace/verification/p11/train.py
    python -IB 07_Workspace/verification/p11/receipts.py 07_Workspace/verification/p11/runs/A 07_Workspace/verification/p11/runs/B

## Evidence order

1. The signed registration and seed commitments precede candidate freeze. The final case lock covers inputs, reference answers, permitted alternatives and preflight controls. See [generation record](private/LOCK.md).
2. [Alpha reconstruction](audit/alpha_reference.py) derives references from public Alpha prompts. Its [separate commitment](audit/before_alpha.json) precedes access to the oracle and submitted answers. The [independent assessor](audit/cross_alpha.py) checks the withheld probes and valid alternative submissions.
3. [A](blind/A/) and [B](blind/B/) hold immutable answer-only records, receipts for the complete run files and signed blinded grades. Each grader retains failed obligations. The [cross-comparison](audit/compare.json) pins both Alpha score hashes. See [its commitment](audit/comparison.json).
4. After unblinding, [the raw run audit](audit/trial.json) recorded each accepted ID, local work, timing, tool counts, model usage and change from the proposal. The [replay](replay.py) checks that a local execution of each unedited draft program alone gives exactly the assisted structured output. No arbitrary participant code is executed.
5. The top [manifest](manifest.json) and detached signature bind the full published package. Signatures record a local digital role with a shared-host limitation.
