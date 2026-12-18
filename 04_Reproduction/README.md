# Reproducing the reported statistics

## Requirements and commands

Python 3.9+ and its standard library are sufficient. From the repository root:

```sh
python 04_Reproduction/reproduce_reported_eic_results.py
python 04_Reproduction/calculate_statistics.py
python 04_Reproduction/verify_release.py
```

The analysis scripts resolve input paths relative to their own location, so they also work when invoked by absolute path from another directory. They read the archived data without modifying it.

## Expected results

The main script reports 19/20 hidden-edge identifications, 0/20 false promotions, a successful-case error reduction of 62.45%, and integrated-control deficit reductions of 96.98% versus reactive, 99.00% versus current-only, and 63.42% versus recursive-global control. It ends with `Data-level checks: PASS`.

Compare its output with [RECALCULATION_OUTPUT.txt](RECALCULATION_OUTPUT.txt). The smaller confidence-interval script corresponds to [ORIGINAL_STATS_OUTPUT.txt](ORIGINAL_STATS_OUTPUT.txt). Minor floating-point representation differences can occur across Python versions.

These checks validate calculations on the archived records. They do not execute the proprietary simulator or establish external validity. See the [methods](../05_Deposit_Metadata/Data_Dictionary_and_Methods.md).

The separately dated December 2026 engineering evaluation has its own [public arithmetic guide](../06_Competitive_Validation/reproduction/README.md) and [peak-evidence checker](../06_Competitive_Validation/peak_validation/README.md). Its arithmetic script uses NumPy; the original commands above retain their standard-library-only requirements.

## Release integrity

`verify_release.py` checks the current manifest, checksums, file sizes, and inventory coverage. The manifest and checksum file exclude themselves; `.git`, Python caches, and local environment files are also excluded. Checksums detect changed bytes; they do not authenticate scientific claims or independently establish authorship.

After intentional changes, maintainers regenerate the inventory and then verify it:

```sh
python 04_Reproduction/verify_release.py --write
python 04_Reproduction/verify_release.py
```

Review the Git diff before committing regenerated metadata. Historical inventories under `05_Deposit_Metadata/legacy/` describe an earlier source deposit and intentionally remain unchanged.

## Further construction arithmetic

The subsequent construction record has its own raw-output checks. Use Python 3.12 and NumPy 2.3.5, then run from the repository root:

```sh
python 06_Competitive_Validation/construction/recalculate_construction.py --output /tmp/construction_check.json
```

This recalculates compiler comparisons, crop weather corrections, service-capacity pass criteria, battery energy/assembly arithmetic and the frozen final crop intervals. It does not execute proprietary simulators or commercial products.
