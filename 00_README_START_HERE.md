Endogenous Intelligence Continuum (EIC)
DOI supporting evidence and reproducibility repository
Research author: Cody Baine Burgamy
Affiliation: Vitalnote AI LLC, Troy, Alabama, USA
ORCID: 0009-0004-7854-1832
DOI: 10.5072/zenodo.642586 (Zenodo Sandbox record)
Repository date: 2026-11-13
Research software lineage: Physenic EIC v0.3
Study type: Synthetic computational experiments and domain-specific simulation studies
Subject: Healthcare-lifecycle-derived globally coupled intelligence architecture and quantitative evidence across 30 computational domains
Overview
This repository accompanies Endogenous Intelligence Continuum: From the Full Healthcare Lifecycle to a Globally Coupled Intelligence Architecture, by Cody Baine Burgamy. It provides the corrected 45-page manuscript, Supplement S1, recorded structural-discovery and controller-comparison outputs, a 30-domain research atlas, source provenance, statistical recalculation scripts, citation information, and file-verification records.

The deposited evidence includes 40 structural-identification trials (20 hidden-dependency cases and 20 matched no-omission controls) and 15 controller-comparison records (five policies across three matched seeds, with 30 simulated cycles per seed). The 30-domain atlas preserves the distinct modeled endpoints and comparators reported in the manuscript. These are synthetic computational results, not independent replications of one common model.

The repository files are stored at the repository root in both the GitHub and Zenodo uploads. The file links below are relative links so the README works with the same filenames in either location. This curated evidence release does not include the proprietary Physenic executable source code or the 27 full domain simulator archives.
Repository files
Manuscript and supplement
File	Contents
[Endogenous_Intelligence_Continuum_Corrected_2026.pdf](Endogenous_Intelligence_Continuum_Corrected_2026.pdf)	Corrected 45-page scientific manuscript.
[Supplement_S1.pdf](Supplement_S1.pdf)	Supporting scientific and methodological supplement.


Experimental data and domain evidence
File	Contents
[causal_discovery_validation.json](causal_discovery_validation.json)	Recorded observations and outcomes for 40 structural-identification trials.
[trial_values.csv](trial_values.csv)	Trial-level values supporting the structural-discovery analysis.
[unified_comparison.json](unified_comparison.json)	Fifteen policy-by-seed results for the five-policy severe-profile comparison.
[controller_summary_original.txt](controller_summary_original.txt)	Original recorded controller-comparison summary.
[Thirty_Domain_Atlas.csv](Thirty_Domain_Atlas.csv)	Thirty-domain reported endpoints, baselines, and comparator qualifications.
[Domain_Source_Crosswalk.csv](Domain_Source_Crosswalk.csv)	Mapping from each of the 30 domains to its originating research archive or synthesis.


Statistical reproduction and verification
File	Contents
[reproduce_reported_eic_results.py](reproduce_reported_eic_results.py)	Recalculates structural-discovery and controller statistics from the stored JSON outputs.
[calculate_statistics.py](calculate_statistics.py)	Recalculates Wilson confidence intervals and structural-discovery error summaries.
[RECALCULATION_OUTPUT.txt](RECALCULATION_OUTPUT.txt)	Recorded output from the data-level recalculation.
[ORIGINAL_STATS_OUTPUT.txt](ORIGINAL_STATS_OUTPUT.txt)	Original archived statistical output.
[Data_Dictionary_and_Methods.md](Data_Dictionary_and_Methods.md)	Definitions, experimental units, and analytical interpretation.
[FILE_MANIFEST.json](FILE_MANIFEST.json)	Research-deposit file inventory and provenance.
[SHA256SUMS.txt](SHA256SUMS.txt)	SHA-256 checksums for the source deposit's organized files.


Citation and rights
File	Contents
[CITATION.cff](CITATION.cff)	Machine-readable research citation metadata.
[Rights_and_Access.md](Rights_and_Access.md)	Scope of disclosed files and copyright, software, and access considerations.


Reproduce the reported EIC statistics
The archived scripts were written for the original structured source deposit, while this GitHub/Zenodo upload places the same files at the root. To run those unmodified scripts, first recreate the expected input directories locally. The following commands use Python 3.9+ and work in a terminal with Python installed:
python -c "from pathlib import Path; import shutil; r=Path('.'); d=r/'03_Data/EIC'; s=r/'04_Reproduction'; d.mkdir(parents=True,exist_ok=True); s.mkdir(parents=True,exist_ok=True); [shutil.copy2(r/n,d/n) for n in ('causal_discovery_validation.json','unified_comparison.json')]; [shutil.copy2(r/n,s/n) for n in ('reproduce_reported_eic_results.py','calculate_statistics.py','causal_discovery_validation.json')]"
python 04_Reproduction/reproduce_reported_eic_results.py
python 04_Reproduction/calculate_statistics.py
Run the commands from the repository root after downloading or cloning the files. The calculations check the recorded study results, including 19/20 (95.0%) hidden-dependency recoveries, 0/20 false promotions, and the reported 96.98% and 99.00% integrated-controller deficit reductions relative to the reactive and current-only policies. These scripts recalculate archived outputs; they do not rerun the complete Physenic implementation or every domain simulator.
Interpretation and provenance
Each of the 30 domain studies has its own model, physical assumptions, evaluation unit, stressors, and comparator. Values in Thirty_Domain_Atlas.csv are source-reported, and Domain_Source_Crosswalk.csv documents their provenance. The original simulator releases are held separately by the research author. The manuscript describes the architectural derivation, mathematical formulations, experimental designs, and limits of each comparison.

No human-subject clinical records are included in this curated synthetic research deposit. The full Physenic EIC v0.3 executable archive and complete domain simulator archives are not part of this public release. Public visibility and any applicable license are governed by the repository's selected license and [Rights_and_Access.md](Rights_and_Access.md).
Citation and DOI
Author: Cody Baine Burgamy
Title: Endogenous Intelligence Continuum: Computational Evidence, Thirty-Domain Research Atlas, and Supporting Materials
Year: 2026
DOI: 10.5072/zenodo.642586
ORCID: https://orcid.org/0009-0004-7854-1832

DOI environment: The identifier 10.5072/zenodo.642586 belongs to Zenodo Sandbox, the testing environment. It should be replaced in this README and the citation metadata with a production Zenodo DOI (10.5281/zenodo...) if the record is subsequently deposited on the public production service. The Sandbox identifier is not a production archival DOI.
