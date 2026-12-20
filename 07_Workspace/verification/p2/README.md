# P2 intervention protocol

After [P1 approval](../p1/README.md), the custody reviewer prepared a fresh [commitment](commitment.json). Each of the 36 paired workloads has a changed optimum under tighter conditions. This deliberately tests whether the system notices a material change. It cannot estimate how frequently such changes occur in practice.

Freeze the old plan, predicted validity and cost under the new constraints, and a revised plan before opening the independent grader. Require exact forecasts on 12 changes per pilot and more correct forecasts than keeping the prior state in each pilot. Require the grader to reproduce the optimal base, revised and measured plan costs, the 36 impossible cases and the 36 missing-observation responses. Use a full finite search for P2. This assesses causal bookkeeping for the specified transition laws, with no claim of greater efficiency than P1.

The independent grading reviewer also checks equivalent units, renamed entities, stale evidence, missing observations, resource balances and recomputation. Rejection of a bad update must leave the previous model intact.

## Decision

Both AI reviewers passed build `e2ab397`. [Custody](author/WITNESS.md) recorded 36/36 correct forecasts against 0/36 for carrying the old state forward. Of the old plans 17 became infeasible and 19 cost more. [Grading](review/README.md) independently replayed the service results and passed 48 additional groups. These two reviewers operated in separate work directories on a shared host. The result covers three defined service contracts.

Run `python -IB 07_Workspace/verification/p2/trial.py` in the workspace environment and `python -IB 07_Workspace/verification/p2/review/verify.py --repo .` at the repository root. The latter also runs four fault controls.
