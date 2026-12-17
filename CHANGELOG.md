# Changelog

## 1.1.1 — 2026-12-17

- Designate the inventory now on main as version 1.1.1. `FILE_MANIFEST.json` and `SHA256SUMS.txt` cover the Series II reports and the later README.
- Stamp future inventory writes from `verify_release.py --write` as 1.1.1.

This is a records release. It does not add scientific results. Original PDFs, datasets, and study reports are unchanged. Historical deposit manifests under `05_Deposit_Metadata/legacy/` are unchanged.

## 1.1.0 — 2026-11-13

- Organize manuscripts, data, reproduction tools, and metadata into dedicated directories.
- Add a standard GitHub README with reading paths, evidence summaries, and study limitations.
- Make the confidence-interval script read the canonical dataset without manual copying.
- Replace stale public inventories with a current manifest and checksum verification tool.
- Preserve prior deposit metadata separately for provenance.
- Document citation, rights, contribution practices, and the boundary of public reproducibility.

Original PDFs, datasets, and archived numerical outputs are unchanged. This is a repository and reproducibility maintenance release, not a new experimental study.
