# Dataset and reproducibility dictionary

## Core synthetic outcomes

- **`03_Data/EIC/causal_discovery_validation.json`**: An original experiment record with `summary` and trial-level `trials`; 20 hidden-positive-edge trials and 20 matched complete-graph controls, seeds 300â€“319, 12 observations per trial. Candidate-selection and promotion error fields are in normalized squared-margin units.
- **`03_Data/EIC/trial_values.csv`**: Recorded 40-row tabular rendering with fields `seed`, `hidden`, `promoted`, `correct`, `prediction_loss_before`, and `prediction_loss_after`. Values are experiment ledger outputs, not patient records.
- **`03_Data/EIC/unified_comparison.json`**: Recorded results for 3 severe-profile seeds Ã— 5 policies (15 rows), each of 30 simulated cycles. Fields include policy mode, integrated deficit, decompensation ticks, intervention cost, planning transition counts, interventions, and acquired skills.
- **`03_Data/EIC/controller_summary_original.txt`**: Archived policy mean output, for comparison to the recomputation script.
- **`03_Data/Thirty_Domain_Atlas.csv`**: Source-reported 30-domain Table 5 entries, including endpoint names, values, and comparator/tradeoff text. Because metrics use unrelated physical units and comparators, the CSV is an evidence register, not a pooled effect-size dataset.
- **`03_Data/Domain_Source_Crosswalk.csv`**: Original source release filenames for each D01â€“D30 case. D02â€“D04 early numerical benchmarks are documented in the separate master research synthesis, not claimed as separately reproduced executable ZIPs in this release.

## Reproduction scope

The Python scripts recompute the stored structural proportions, Wilson uncertainty intervals, successful identification-case MSE reduction, and five-policy mean deficit, cycle counts, action costs, and relative reductions. They do not regenerate the synthetic trials without the proprietary executable code, and they do not rerun the 27 domain source simulators. That distinction is intentional and makes this public package interpretable without distributing the source implementation.

## File authenticity

The current public inventory is recorded in the root `FILE_MANIFEST.json` and `SHA256SUMS.txt`; run `python 04_Reproduction/verify_release.py` to verify it. The two inventory files exclude themselves to avoid circular hashes. Historical deposit metadata is preserved under `05_Deposit_Metadata/legacy/` and is not an inventory of this release. Private archive paths in the source crosswalk are provenance labels, not downloadable repository paths.
