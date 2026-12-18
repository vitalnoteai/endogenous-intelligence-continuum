# Endogenous Intelligence Continuum

**Computational evidence, thirty-domain research atlas, and supporting materials**

Cody Baine Burgamy · Vitalnote AI LLC · Troy, Alabama, USA

Research software lineage: Physenic EIC v0.3 · Synthetic computational research

This repository accompanies *Endogenous Intelligence Continuum: From the Full Healthcare Lifecycle to a Globally Coupled Intelligence Architecture*. It brings together the manuscript, supplement, recorded experimental outputs, domain provenance, and scripts for checking the reported statistics.

## Start here

| Resource | Purpose |
| --- | --- |
| [Research manuscript](01_Manuscript/Endogenous_Intelligence_Continuum_Corrected_2026.pdf) | Architectural derivation, study design, results, and limitations |
| [Supplement S1](02_Supplement/Supplement_S1.pdf) | Supporting scientific and methodological material |
| [Thirty-domain atlas](03_Data/Thirty_Domain_Atlas.csv) | Domain-specific endpoints and comparator qualifications |
| [Data dictionary and methods](05_Deposit_Metadata/Data_Dictionary_and_Methods.md) | Experimental units, file definitions, and interpretation |
| [Reproduction guide](04_Reproduction/README.md) | Commands and expected results |
| [The Future State of Computation](06_Future_State_of_Computation/README.md) | Thirty companion studies, 90 tables, recorded observations and a missing-equation experiment |
| [Source crosswalk](03_Data/Domain_Source_Crosswalk.csv) | Provenance of the domain studies |

## Evidence at a glance

| Analysis | Available evidence | Recorded result |
| --- | --- | --- |
| Structural identification | 20 hidden-dependency trials and 20 matched controls | 19/20 correct identifications; 0/20 false promotions |
| Controller comparison | Five policies across three matched seeds; 30 simulated cycles per run | Integrated-controller mean deficit reductions of 96.98% versus reactive and 99.00% versus current-only control |
| Domain atlas | 30 source-reported domain cases | Distinct endpoints and comparators; no pooled effect estimate |

The structural identification Wilson 95% interval is 76.39–99.11%; the false-promotion interval is 0–16.11%. Zero observed false promotions does not establish a zero underlying rate. Controller reductions describe the stored severe-profile simulation runs, with only three seeds per policy.

## Scope and limitations

These are synthetic, internally authored computational studies. The controller experiments were not blinded or preregistered and do not benchmark frontier intelligence systems. Counterfactual planning uses more simulated work than reactive control. Equal skill counts do not establish increased skill acquisition.

The public scripts **recalculate stored results**. The proprietary Physenic executable and full domain simulator archives are not included, so this release does not support end-to-end regeneration or independent replication of all 30 domain models. The domain atlas is a research evidence register, not 30 replications of a shared model. No clinical validation or peer-review status is asserted by this repository.

## Recalculate and verify

Use Python 3.9 or later; no third-party packages are required. From the repository root:

```sh
python 04_Reproduction/reproduce_reported_eic_results.py
python 04_Reproduction/calculate_statistics.py
python 04_Reproduction/verify_release.py
```

See the [reproduction guide](04_Reproduction/README.md) for expected outputs and integrity maintenance.

## Development program

The [architecture development program](07_Development_Program/README.md) is an executable workflow over this public record. It sources one recorded relationship, tests candidate readings against the archived evidence, and abstains when that evidence does not support the claim. It is the development program. It is not a new scientific result and it is not a claim of superintelligence.

```sh
python 07_Development_Program/workflow.py
```

## Repository organization

```text
01_Manuscript/       Research manuscript
02_Supplement/      Supplement S1
03_Data/            Domain atlas and source crosswalk
  EIC/              Recorded trial and controller evidence
04_Reproduction/    Recalculation scripts and archived outputs
05_Deposit_Metadata/ Methods, rights, and provenance
  legacy/           Historical deposit metadata (reference only)
06_Future_State_of_Computation/  Scientific Research Series II
07_Development_Program/  Executable development program
CITATION.cff        Machine-readable citation
FILE_MANIFEST.json  Current release inventory
SHA256SUMS.txt      Current release checksums
```

## Citation and access

Burgamy, Cody Baine (2026). *Endogenous Intelligence Continuum: Computational Evidence, Thirty-Domain Research Atlas, and Supporting Materials*. Version 1.1.0. Vitalnote AI LLC. [GitHub repository](https://github.com/vitalnoteai/endogenous-intelligence-continuum).

Use [CITATION.cff](CITATION.cff) and identify the release tag when citing these materials. Author ORCID: `0009-0004-7854-1832` (as supplied in the original deposit metadata). The earlier deposit documentation lists a Sandbox identifier; no production archival DOI is asserted here. See [provenance](05_Deposit_Metadata/PROVENANCE.md).

Public access does not grant a new reuse or software license. See [rights and access](05_Deposit_Metadata/Rights_and_Access.md). To report a reproducibility problem or request clarification, [open an issue](https://github.com/vitalnoteai/endogenous-intelligence-continuum/issues) with the file, release, command, and observed result. See [contribution guidance](CONTRIBUTING.md).
