# Provenance and release scope

## Preserved evidence

The manuscript, supplement, JSON experiment records, CSV datasets, and archived text outputs were retained byte-for-byte during the v1.1.0 repository reorganization. Their original filenames remain intact within purpose-specific directories. The confidence-interval script was updated only to locate its input in the shared data directory; the main recalculation script already expected this structure.

## Historical metadata

The `legacy/` directory retains the previous README, manifest, and checksum list unchanged. Those inventories describe a larger, earlier source deposit with 30 entries, including manuscript sources and other files absent from this checkout. They are historical records, not a claim that those missing files are publicly distributed. Relative links in the historical README describe its former layout and are not current navigation.

The current inventory is the root `FILE_MANIFEST.json` and `SHA256SUMS.txt`. Private archive paths in the domain source crosswalk identify author-held provenance; they are not public download locations, and those archives were not inspected during this reorganization.

## Persistent identifiers

The previous README identifies `10.5072/zenodo.642586` as a Zenodo Sandbox record. This release does not use that identifier as a production archival DOI. A production DOI should be added to citation metadata only after the corresponding public deposit is confirmed.

## Research status

This release improves organization and data-level reproducibility. It does not add experimental observations, independent replication, clinical validation, or peer-review certification. Research software lineage (Physenic EIC v0.3) and repository release version (v1.1.0) describe different artifacts.
