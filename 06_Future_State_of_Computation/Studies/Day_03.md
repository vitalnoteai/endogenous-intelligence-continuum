[Series index](../README.md) / The Scientific Inheritance / 03 of 30

# What Chemistry Reveals About the Architecture of Transformation

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

A batch of sixteen rows took 66.64 microseconds on the test processor. A model fitted on smaller batches predicted 40.90. I measured how the discrepancy changed with batch size and built a second estimator that records operating cost at each supported size. In a fresh timing series the second estimator reduced mean absolute percentage error from 28.34% to 3.27% on later blocks. The result gives a scheduler a measured basis for deciding how much work to release together. With the calibration budget matched, the per-size method won at familiar sizes across four widths. Its advantage disappeared at some unseen sizes.

## Additional test

I repeated the timing study at matrix widths of 128, 256, 384 and 512. Each machine configuration contributed twelve calibration blocks and twenty later test blocks. Both methods saw the same timings at six batch sizes from four to 128 rows. I compared their estimates with the later median at each size. At width 256, per-size medians gave 4.00% mean absolute percentage error and the affine fit gave 22.07%. The median method won at the six familiar sizes on average at every width.

An installation will also see unfamiliar requests. I held out batches of 6, 12, 24, 48 and 96 rows. At width 256, straight-line interpolation between the stored medians produced 18.17% error, against 7.55% for the single fitted line. Interpolation won at two of four widths. I would keep separate error estimates for repeat work and new batch sizes. One is a test of calibration and the other of generalization.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

For a scheduler with a 50-microsecond window, the difference between 40.90 and 66.64 microseconds changes which batch it can admit. I would attach the processor, batch size and measurement conditions to the cost estimate so a change of hardware reopens that question. A retained equation can remain perfectly executable long after its measurements have ceased to describe the machine.

I would give a transformation two descriptions in a computing system. Its scientific description specifies how inputs become outputs. Its measured cost describes what the current machine must commit to realize the transformation. The scheduler needs both to choose a batch it can actually finish.

## Comparison scope

The measurements are hardware-specific. A conventional lookup table can reproduce the estimator, and no universal speedup follows.

## Mechanism and representation

In the Bioclinical Source Ontology (BCSO) description of a transformation I give the inputs, reusable machinery, products and residual material separate identities. A product can occupy storage, become a future input or require a clearing operation. The scientific relationship I want to transfer is the dependence of the next transformation on the state left by the previous one. [3]

Universal Bioclinical Systems Reasoning Language (UBSRL) can follow that dependence backward from a required quantity of finished product. The byproduct benchmark begins with a full two-unit residual store. The economical production step adds one residual unit. To make that step possible, something must consume existing residue. A search that follows only actions producing the final item could discard the very step that enables production. [4]

## Table 1. Observed and predicted time. Signed error is prediction minus observation divided by observation. The interquartile range describes block variation. [5]

| Rows | Median µs | IQR µs | Predicted µs | Error % |
| --- | --- | --- | --- | --- |
| 1 | 12.1 | 2.6 | 10.33 | -14.7 |
| 2 | 12.65 | 2.51 | 12.36 | -2.3 |
| 4 | 12.89 | 4.08 | 16.44 | 27.5 |
| 8 | 26.07 | 6.38 | 24.59 | -5.7 |
| 16 | 66.64 | 8.26 | 40.9 | -38.6 |
| 32 | 99.75 | 13.2 | 73.5 | -26.3 |
| 64 | 177.69 | 34.81 | 138.72 | -21.9 |
| 128 | 318.02 | 60.33 | 269.16 | -15.4 |

## Table 2. Byproduct-recovery tasks from the bounded planning study. Both methods achieved an aggregate price of 37 action units on the three solvable requests. [4, 6]

| Planner | Optimal plans | Correct refusals | Open cases | Attempts |
| --- | --- | --- | --- | --- |
| A* | 3 | 3 | 0 | 13,737 |
| Optimized planner | 3 | 3 | 0 | 230 |

## Table 3. Calculated capacity and item residence times. Maximum refers to the first item in a stable batch. Unstable rows have no finite steady-state mean under the specified arrival process.

| Batch | Run ms | Capacity per s | Mean ms at 1/ms | Maximum ms |
| --- | --- | --- | --- | --- |
| 2 | 2.5 | 800.0 | Unstable | Unstable |
| 4 | 3.0 | 1333.33 | 4.5 | 6.0 |
| 8 | 4.0 | 2000.0 | 7.5 | 11.0 |
| 16 | 6.0 | 2666.67 | 13.5 | 21.0 |
| 32 | 17.68 | 1809.95 | 33.18 | 48.68 |
| 64 | 87.12 | 734.62 | Unstable | Unstable |

## Sources

[1] Cooper, The Cell. The Central Role of Enzymes as Biological Catalysts - The Cell - NCBI Bookshelf. https://www.ncbi.nlm.nih.gov/sites/books/NBK9921/

[2] Schnell (2014). Validity of the Michaelis-Menten equation--steady-state or reactant stationary assumption: that is the question. PMID 24245583. https://pubmed.ncbi.nlm.nih.gov/24245583/

[3] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[4] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[5] The Future State of Computation (2026). Experimental Edition, study 03. Methods, paired observations and analysis in Experiments, records/03* and outputs/03.csv.

[6] The Future State of Computation (2026). Architecture comparison 03. Data and calculations in Series_Data/Research, bench.py and Comparisons/03.csv.

[7] Machamer, Darden & Craver (2000). Thinking about Mechanisms. https://www.cambridge.org/core/journals/philosophy-of-science/article/thinking-about-mechanisms/CF5B6D178B59809DBED15FF80D22A1EF

[8] Harchol-Balter (2013). Performance Modeling and Design of Computer Systems. https://www.cambridge.org/core/books/performance-modeling-and-design-of-computer-systems/743BEBB137B781EDBAFD807D8F7965DF

[9] The Future State of Computation (2026). Reproducibility supplement, Study 03. Analysis code in studies.py, Tables/03.csv.

[10] Dean & Barroso (2013). The Tail at Scale. https://research.google/pubs/the-tail-at-scale/

[11] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
