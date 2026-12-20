# Independent P4 review kit

[Grading decision](P4_DECISION.md) · [Locked scoring plan](GRADING_PLAN.md)

Run these commands from this folder using the repository Python environment and local Git history containing the frozen revision. The scripts use only the Python standard library. The full replay expects the retired study directory to contain `author/A` with input and keys, `results/A` with parents, decisions and worker receipts, and equivalent directories for B and C.

```sh
python -I -B verify_controls.py --repo <repository-root> --study <retired-study-directory>
```

This command replays independent synthetic checks, the candidate's public API from a temporary Git archive, frozen input commitments, all pooled scoring and the supplemental receipt audit. Omitting `--study` runs the controls alone. Use `--skip-controls` with `--study` for a receipt-only review. None of these commands reruns training or opens a private trial.

## Standalone service scoring

The statistical grader takes only the four files for each partition and never imports candidate code. If each partition has all four files in the same directory, use the following command.

```sh
python -I -B p4_grade.py --root <directory-containing-A-B-C> --out replay.json
```

For separate paths use the following form, replacing the example relative directories with their actual locations.

```sh
python -I -B p4_grade.py --partition A author/A/input.json author/A/keys.json results/A/parents.json results/A/decisions.json --partition B author/B/input.json author/B/keys.json results/B/parents.json results/B/decisions.json --partition C author/C/input.json author/C/keys.json results/C/parents.json results/C/decisions.json --out replay.json
```

The [pooled report](pooled.json) gives each group's total native costs over 24 decisions. Divide the stored difference numerators by 24 for paired differences. Each comparison includes exact binomial tails and median intervals. A nonzero exit signals failed checks or malformed evidence.

## Review files

- `p4_interpreter.py` and `regrade.py` implement the independent graph and service semantics.
- `test_interpreter.py` checks a second vectorized reference and the frozen candidate. See the [reference](reference-self-check.json) and [candidate](candidate-interpreter.json) results.
- `diagnostic_checks.py` runs the [T41 and T42 cases](candidate-diagnostics.json).
- `test_grading.py` checks the critical sample ranks, strict signs, intervention controls, cost accounting and malformed decision records using synthetic cases.
- `receipt_checks.py` inspects the recorded source and target searches, production bindings, application traces and worker meters. It is a supplementary audit, separate from the locked comparative scorer. Its enumeration follows the recorded hop-first order for the same 540 programs.
