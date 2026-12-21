# Alpha frozen suite

The coordinator's candidate freeze and the time of receipt are recorded in freeze.json. The public rank rule and search allowance were visible in the requested run card. I did not inspect learner source or candidate answers. I registered the grading approach and created the generic expression interpreter and answer reader before the freeze. The case mechanisms, goals, draws and references came after it. The private seed was generated before the freeze. Check SHA-256 of the raw bytes decoded from seed.hex against registration/seed.sha256 in the initial public registration.

Run the following commands from this directory under CPython 3.14.3. Grading uses only the Python standard library. No submitted source code is executed.

    python -B construct.py
    python -B preflight.py
    python -B grade.py path/to/blinded.json --output scores.json

The first command regenerates both public tasks and private keys in memory and compares exact bytes. The second exercises positive, equivalent and adverse submissions. The third expects an object of blinded slot IDs, each mapping task IDs to answer JSON or null. All checks must pass. Unknown task IDs, duplicate keys and invalid JSON should be resolved in the coordinator's parse receipts before grading. Do not repair submissions. The deadline and infrastructure accounting are separate and require coordinator receipts.

## Assessment

A01–A07 require exact prediction, fitting all 32 training rows and nine declared tests and matching all 192 other disjoint probes per case. Controls and draws share each problem's declared setting. Hand-authored contrasts test boundaries. See construct.py for ranges and admissibility. No particular program shape is preferred after checking the common grammar. Each case remains one lineage. A finite probe match does not prove the target is identifiable or that a submitted program is universally correct.

A08, A10, A13 and A14 require exact unambiguous values from a matched randomization test, constrained scheduling enumeration, machine calibration and shortest paths, and a dated two-stage retrospective study. A09 accepts every optimal geometry with accurate tie count. A11 compares the submitted finite-state machine against the specification by traversing the reachable product and requires a minimal total transition table. The reference is separately checked for reachability, state distinguishability and behavior against a regular expression through length nine. A12 accepts every valid exact rational primal and dual proof. No partial checks substitute for delivery.

The structured and open research cases concern retrospective data coverage and vintage-aware confirmation, respectively. Neither is evidence of sustained research over real elapsed months. Other cases are self-contained diagnostic tasks, with no evidence of deployment under field conditions.

## Pre-release feasibility log

The first A14 draft used baseline A. On the single deterministic draw both selection procedures chose A. All differences would have been zero by definition. Before any prompt release, I changed only its assessment baseline to fixed trend model C, leaving the data, selection method, thresholds and forecast obligations intact. pilot.json preserves that first task, first answer and pre-change file hashes. The initial sign-test sensitivity check in A08 retained all rows as stable under single deletions. It is retained as drawn. No data were redrawn, no other initial questions were retired and no entrant outputs were available at this stage.

The release is an internal digital exercise with a small deliberately constructed sample. It carries no human or external endorsement. The limits and signed initial protocol apply.
