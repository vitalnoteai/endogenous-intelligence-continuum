# Physenic severe-profile controller replay

The manuscript's original v0.3 comparison runs five controllers against the same severe stressor, shared verified learner, action library, and observation contract. Seeds 1024, 31415, and 20261112 each run for 30 cycles per controller. The experimental unit is one seed. The 15 controller runs contain three matched seed blocks.

The manuscript archive's manifest authenticates the source ZIP and an archived audit output. The audit output has the same SHA-256 as the [public per-case reference](../../../03_Data/EIC/unified_comparison.json). The [corrected manuscript](../../../01_Manuscript/Endogenous_Intelligence_Continuum_Corrected_2026.pdf) describes the measures on pages 10 and 13 and reports the controller results on pages 18–19. The [supplement](../../../02_Supplement/Supplement_S1.pdf) maps the shared-state equations to their source.

| Input | SHA-256 |
| --- | --- |
| Manuscript package | `9f32ecdd114efdc9d96211e395c802f626aa74a5435b2bd91cda8c8b4f26e877` |
| Manuscript package manifest | `b3f2a6f367fe3a6ff3f17ddac89e977a3cf34d5dfd8dbb35efe2c0b89ab04c8a` |
| Source archive | `f6677cdbe9b520a5828c759f2d3e72ca09763085e74ded238b2ecc052b849be6` |
| Frozen learner asset | `051ac6241ddcd1d2c9af6ee501559d6359a2b85743fe991bdea4aaac42e4952f` |
| Public reference and manuscript audit copy | `d3d8d5f8c115fd6ae9c705f04406a3580316c57f3b083d514a9e903d07829fcd` |

## Replay

From the repository root, supply the original source ZIP or the manuscript package containing it. The runner verifies the source against the historical SHA-256 before extraction. It stages the controller code and frozen learner asset in temporary storage, excludes the archived reports and result directories, and executes the original entry point on local CPU with the Python standard library.

```text
python 06_Competitive_Validation/phase1/physenic_control/run.py PATH_TO_ARCHIVE --output PATH_TO_NEW_RESULT_DIRECTORY
```

The runner checks every native per-case metric by seed and mode, including its numerical type. It also checks the complete JSON document and its five summaries. The receipt preserves raw-file hashes and a separate normalized-line-ending hash to distinguish serialization from numerical differences. The wall time covers the local controller process, with all five policies combined.

## Results

The first fresh execution used the complete, manifest-matched source package. All 135 per-case numerical values, the five controller summaries and the full JSON document exactly equal the reference. Python 3.14.3 on Windows wrote CRLF record endings. Replacing those with LF produced byte-for-byte equality with the public reference. [First execution receipt](result/receipt.json)

The second execution physically excluded the source package's archived reports and result directories. The original controller and frozen learner produced the same native bytes as the first execution. Both independently launched local processes compared exactly against every public trial cell and summary. They took 247.81 and 253.26 seconds of elapsed time under shared host load. [Recorded source-only replay](source_only/receipt.json) · [Second native output](source_only/native.json)

| Controller | Mean integrated deficit | Mean decompensation cycles | Mean intervention cost | Mean counted planning transitions |
| --- | ---: | ---: | ---: | ---: |
| Integrated | 0.009537 | 1.000 | 6.720 | 5,676.00 |
| Recursive global | 0.026070 | 1.333 | 7.010 | 5,673.33 |
| Reactive | 0.315514 | 8.333 | 5.423 | 2,300.00 |
| Current only | 0.950247 | 11.000 | 4.650 | 1,194.67 |
| Observation only | 10.569869 | 11.000 | 0.000 | 0.00 |

The integrated controller had lower deficit than recursive global on seed 1024 (0.018162 versus 0.067759). They tied on seeds 31415 and 20261112. All 15 trials recorded 9 verified new skills, 0 failed learning events and 43,680 primitive learning-work units each. [Per-case measurements](result/native.json)

## Measures and interpretation

Integrated deficit sums the negative part of the normalized functional margin over functions and cycles. Decompensation counts cycles with total deficit above 10⁻⁷. Intervention cost uses abstract model units. Counterfactual transitions count evaluated candidate-course planning transitions. Learning work counts primitive program-search operations. Skill and intervention counts are events per controller run. Course-response MAE is an internal prediction-error diagnostic. Observation-only makes zero interventions and its reported zero MAE is uninformative about predictive accuracy.

The archived comparison uses an internally authored simulator and three published seeds. It provides a test of numerical reproducibility for this controller panel. External controller leadership, peak sustainable capacity, economic cost, and transfer to unseen engineering problems require separate experiments.
