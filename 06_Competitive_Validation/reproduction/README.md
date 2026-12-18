# Reproduce the public arithmetic

`recalculate_competitive_results.py` recomputes the published grid, crop and microgrid statistics using only the curated public CSV/JSON inputs. It does not import proprietary simulators, execute commercial products, download data or rerun the experiments.

## Run from the repository root

Python 3.10 or newer and NumPy are required. The checked environment used Python 3.12.16 and NumPy 2.3.5.

```bash
python -m venv .venv
.venv/bin/python -m pip install -r 06_Competitive_Validation/reproduction/requirements.txt
.venv/bin/python 06_Competitive_Validation/reproduction/recalculate_competitive_results.py --output /tmp/eic_arithmetic_check.json
```

The command writes a complete JSON receipt and exits with code 0 on agreement. Missing files, changed input hashes, inconsistent arithmetic, missing cases or incorrect evidence classifications produce a receipt with `FAIL` and exit code 1. A lost comparison or a tied physical capacity is a valid reproduced outcome and does not cause failure.

The `--data-root` and `--repository-root` options support checking a copied public evaluation directory against the original repository baseline. Output is written only to the requested `--output` location.

## What is reproduced

- **Provenance:** immutable arithmetic-input SHA-256 values, copied protocol seals, and the original manuscript/data hashes recorded in `provenance/repository_baseline.json`.
- **Public register:** all 30 atlas result/tradeoff/evidence strings, pinned atlas hash and commit, 38 reference records, retained nested qualifiers, and unmatched-input/peak-superiority classifications. The script does not independently validate vendor web claims or market leadership.
- **Grid:** 768 paired timing rows representing 256 distinct cases and 16 seed clusters; summed CPU reduction, 10,000-draw seed-cluster percentile interval, model-construction counts, correctness flags, ten static peak cases, the distinction between fully served and partially shed loads, and post-loss physical balance residuals versus LP residuals.
- **Crop:** 120 arm-runs representing five methods on 24 environments and eight weather-year clusters; all paired yield/water contrasts, confidence intervals, one-sided joint qualification gates and preserved negative comparisons. Gross irrigation is kept separate from delivered irrigation and total crop water use.
- **Microgrid:** exported per-seed/per-load summaries, aggregate means, paired seed intervals and win/loss counts, all four 72-hour sustained-load cases, terminal-reserve/shortfall/conservation gates, and the shared 24 MW full-service capacity. These summaries were exported from the completed execution records; they contain no private model implementation.

Grid and crop bootstrap seeds, draw counts and success margins are read from their frozen protocols. NumPy's `default_rng` and linear percentile interpolation reproduce their recorded statistics. Microgrid uses Python's `random.Random`, the recorded metric-specific seed offsets, and the original indexed percentile convention. The same arithmetic conventions are retained to reproduce the historical reported numbers.

## Included files

`INPUTS.sha256.json` identifies the immutable public arithmetic inputs. The added microgrid files are `results/microgrid/stochastic_cases.csv` and `results/microgrid/sustained_cases.csv`. The completed clean-data receipt is `provenance/ARITHMETIC_REPRODUCTION.json`; the bounded modified-input rejection check is documented separately in `provenance/ARITHMETIC_NEGATIVE_CHECK.json`.

The cross-review report and its independent arithmetic calculations are in `provenance/PUBLIC_EVIDENCE_REVIEW.md` and `provenance/PUBLIC_EVIDENCE_REVIEW_CALCULATIONS.json`. That report explicitly identifies D03 as self-review and the grid/crop arithmetic checks as collaborator cross-review, not independent institutional or field replication. Its pending-work statements describe its review-time snapshot.

Arithmetic agreement establishes consistency of the public numbers. It does not establish commercial or field performance, and it preserves all reported ties, failed superiority tests and overload tradeoffs.
