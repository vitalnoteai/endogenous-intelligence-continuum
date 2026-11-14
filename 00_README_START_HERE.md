# Endogenous Intelligence Continuum (EIC)
## DOI supporting evidence and reproducibility deposit, 2026-11-13

**Research author:** Cody Baine Burgamy  
**Affiliation:** Vitalnote AI LLC, Troy, Alabama, USA  
**Subject:** Healthcare-lifecycle-derived globally coupled intelligence architecture and thirty-domain computational research evidence  
**Research software lineage:** Physenic EIC v0.3  
**Study type:** Synthetic computational experiments and domain-specific simulation studies

This structured repository provides the publication-formatted EIC manuscript, editable LaTeX source, Supplement S1, recorded trial-level causal-discovery observations, the three-seed/five-policy severe-profile controller comparison, the original controller-summary output, and a thirty-domain evidence/source crosswalk. It also includes a standard-library reproduction script, file checksums, and deposition metadata. This release is a curated evidence deposit; it is **not** the entire proprietary executable Physenic source or the 27 full domain simulator archives.

### Directory map

- `01_Manuscript/`: 45-page corrected manuscript PDF, editable LaTeX, figures, change log.
- `02_Supplement/`: Supplement S1, PDF and Markdown.
- `03_Data/EIC/`: Recorded synthetic experiment outputs, 40 structural trials and 15 controller rows.
- `03_Data/Thirty_Domain_Atlas.csv`: Table 5's 30 domain endpoints and comparators, preserved as source-reported values.
- `03_Data/Domain_Source_Crosswalk.csv`: 30-domain mapping to original archived research releases.
- `04_Reproduction/`: Recompute selected published statistics with Python standard library.
- `05_Deposit_Metadata/`: Suggested Zenodo metadata, citation, data dictionary, access and rights information.
- `SHA256SUMS.txt`: Checksums of all included files.

### Verify reported EIC statistics

From the root of this extracted ZIP, run:

```bash
python 04_Reproduction/reproduce_reported_eic_results.py
python 04_Reproduction/calculate_statistics.py
```

The `calculate_statistics.py` script expects `causal_discovery_validation.json` in its own directory. A copy of that input has been placed alongside it so that the archived script runs unchanged. Both scripts require only Python 3.9+ and the Python standard library.

### Research scope and data interpretation

Values are modeled or simulated outputs. Thirty domain studies have distinct physical models, evaluation units, and comparators; the rows are not independent replications of the complete EIC runtime. Structural identification used 20 hidden-edge and 20 matched no-hidden-edge cases. The severe-profile controller experiment used three seeds, 30 cycles per seed, and five policies. The four-observation structural promotion partition was also used for the displayed fit improvements. These details define interpretation of the deposited results.

### Data and software access

No human-subject records or protected clinical data are included. The source executable and the original domain archives are retained in an owner-controlled private archive, deliberately separate from this public deposit because the Physenic v0.3 package explicitly includes a proprietary research notice. The accompanying numerical records support inspection and recalculation of published tables, not a full independent re-execution of every simulator.

### DOI status

A DOI has **not** been assigned by assembling this ZIP. Zenodo will assign one upon publication of the record. The depositor must select visibility and license terms before publishing. See `05_Deposit_Metadata/Zenodo_Upload_Fields.md`.
