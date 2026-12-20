# Independent P2 grading decision

**PASS for the tested service-1 World contract at `e2ab397bf6dff38f54c30a8df8d5854cf6942e95`.** The owner-designated AI grading reviewer worked in a separate directory on shared infrastructure. The candidate received only JSON API calls in a separate interpreter. The grader used the independent P1 service equations. This is an internal engineering judgment on synthetic workloads, with no human or institutional certification.

## Frozen grading draw

The generation seed, generator, fixture bytes and test program were fixed before candidate access. All 48 groups passed, 16 each for D21, D04 and D17. Every check was required. The groups are the units of evaluation. Multiple calls within each group measure different behaviors.

- All 1,008 predicted feasibility and cost pairs agreed with independent calculation. Every group included a plan crossing a feasibility boundary and another retaining service at changed cost.
- All 480 plan outputs were feasible with the stated canonical costs. Changes to opaque names and equivalent units preserved objectives. The harness uses canonical m³ for pump actions and integer native total costs.
- The API requested all 48 missing fields and supplied valid shortfall certificates for all 48 impossible workloads.
- All 192 invalid inputs raised ValueError. All 6,624 revision checks agreed, including unrelated scopes, replacement, restoration and failed writes.
- The harness accepted its independent reference and rejected four planted fault types in each service. Replayed API calls exercise the implementation. The archived grading summary contains check counts and group verdicts only.

## Separate retired custody draw

The grading reviewer also reconstructed the 36 shifted outcomes from the published custody receipt. All 36 matched the forecast and the observation. Carrying forward the original outcome matched none. Nineteen plans remained feasible at a different cost and 17 became infeasible. Checks covered 108 plans, 36 measurement requests, 36 impossibility proofs, 36 withheld-service outcomes and the recorded rollback links for 36 groups. The direct regrade enumerated 161,520 schedules. The file seal verifies consistency. Execution order is an independent custody question.

## Reproduce

Use the repository Python environment, local Git history and this directory as the working directory. The original execution used CPython 3.14.3. These commands accept a path to a local repository root. The custody check expects the retired files under `07_Workspace/verification/p2`.

```sh
python -I -B verify.py --repo <repository-root>
python -I -B verify.py --repo <repository-root> --replay
```

The first command validates the manifest, regenerates the fixed fixtures, exercises the grading controls and reconstructs the custody outcomes. The second also runs the frozen implementation from a temporary Git archive. Use a new draw for future blind tests. Independent access control, real-world validity, optimal plan selection and general reasoning beyond these tasks remain outside this verdict.
