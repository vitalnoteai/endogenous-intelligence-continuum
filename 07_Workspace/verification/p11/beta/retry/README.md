# Beta determination on synthetic retries

**Reject the guard retry. Accept the agreement rule only as an optional synthetic recovery method. Keep the existing P11 veto and workspace default.** Neither experiment is an independent comparison against experts or competing systems.

I reproduced both design records using CPython 3.14.3 and NumPy 2.5.4 from the workspace environment. The guard design reused the retired 96-case validation set. Agreement compared ten rules on the 128 retired guard confirmations. The corresponding 128- and 192-case confirmations used distinct seeds and streams. The code passes examples and unlabeled queries to search. The evaluator sees expected outputs for scoring, and the voting function groups only the proposed output vectors. I found no reviewer data, task-specific dispatch or confirmation labels used for search selection. This is a code-level check on a shared machine.

| Confirmation | Solved | Added correct | Added wrong | Still withheld |
| --- | ---: | ---: | ---: | ---: |
| Guard first search | 46/128 | 0 | 0 | 49 |
| Closeness retry | 52/128 | 6 | 12 | 31 |
| Selected retry | 54/128 | 8 | 15 | 26 |
| Agreement first search | 73/192 | 0 | 0 | 71 |
| Plurality | 84/192 | 11 | 16 | 44 |
| Selected agreement | 76/192 | 3 | 0 | 68 |

The guard preserved all initial successes, but 15 added errors exceeded the allowed 12. Its active schedule correctly reverted to the first search. Agreement required two matching outputs and allowed identical program syntax. Ties abstain. The selected rule gave a net score of +3 against −5 at the same 107,843,870 visits as plurality. It withheld eight correct plurality additions and preserved 48 initial errors. The first search alone cost 49,521,710 visits. Agreement's stored fallback disables retries. I checked the saved rollback states, without changing a deployment.

The [evidence record](evidence.json) pins both freeze trees and reviewed file hashes. I verified the earlier four signed assessments. Git reports both freeze commits **unsigned**. Their ordering and contents are reproducible, with no trusted timestamp. The agreement outcome was a working-tree file at inspection and is pinned here by SHA-256. This signature covers the audit. It cannot retroactively authenticate the freezes.

I audited the confirmation vectors and aggregate error counts against the rules. The archived vectors mark success only. They cannot separately locate every wrong retry. This review repeated the design stages and made no new draws. To verify the audit from the repository root, use the workspace interpreter with cryptography and full Git history.

    python -IB 07_Workspace/verification/p11/beta/retry/audit.py

**Signed role** — Beta, digital replication examiner.
