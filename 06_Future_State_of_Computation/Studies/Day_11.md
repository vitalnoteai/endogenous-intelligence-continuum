[Series index](../README.md) / Reconstructing Computation / 11 of 30

# Computation Through Selective Interaction

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

Two classifiers can agree because both are right or because both inherited the same error. I tested a selective release rule on 597 handwritten digits. On clean inputs, requiring agreement reduced incorrect releases from 21 to 13 while setting aside 61 decisions. I then gave the system a second way to resolve disputed cases and measured how many decisions it recovered on a new noise realization. At equal coverage on five disjoint test folds, a distance-based rule made two errors against ten for agreement.

## Additional test

I divided all 1,797 images into five stratified folds. Each image was evaluated once using the other folds as references. In each test fold I held the number of releases equal to the number approved by agreement. A second rule ranked each case by the ratio of squared distance to the nearest example over squared distance to the nearest differently labeled reference. A low ratio gives the chosen class a large margin.

Both rules released 1,623 predictions. Agreement made ten errors and distance ranking made two. Releasing every nearest-example prediction made eighteen. This comparison uses the whole fold to set a quota, so it describes batch review. An online version would need a threshold chosen without seeing the incoming batch. The result changed my choice of control. When review capacity is fixed, the relevant question is which decisions deserve it.

I also tested a decision that could be made one image at a time. Within each training fold I set aside one fifth of the images to establish the distance cutoff at the agreement rule’s calibration coverage. I froze the cutoff before classifying the test images. Over the five folds the distance rule released 1,657 predictions with four errors. Agreement released 1,628 with eleven errors. The coverages here were allowed to differ. The advantage survived removal of access to the test batch.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

The clean-input trade is easiest to see by accounting for every withheld decision. Of 61 cases the agreement rule set aside, the nearest classifier would have handled 53 correctly and eight incorrectly. If a second review were perfect, those eight corrections would have to pay for all 61 reviews. That calculation gives a team a starting point for valuing a second opinion.

For this collection, I would allocate scarce review time by distance margin. The agreement rule caught errors, but it also released more incorrect predictions at the same workload. Which cases reach a second reader matters as much as the number that reader can handle.

## Comparison scope

Agreement can share correlated errors. The reported digit experiment does not establish clinical diagnostic validity.

## Mechanism and representation

In Bioclinical Source Ontology (BCSO) a quality check has consuming and producing roles. Opening an item occupies a tray. A single inspection turns one open item into one inspected item and a flag. The paired operation consumes two open items and produces two inspected items without adding a flag. Approval returns a tray. These distinct transitions change which sequences the machine can execute. [3, 4]

Universal Bioclinical Systems Reasoning Language (UBSRL) follows the release requirement backward to the inspected items. A full flag queue blocks a single inspection. With two open items the paired operation can still run, subject to output capacity. With only one, the engine must either arrange another opening or find a provider of flag clearance. This distinction changes which missing operation would restore progress. [4]

## Table 1. Precision is the fraction correct among released labels. Correct over all counts deferred cases in the denominator. Each noise condition uses the same 597 images. [7]

| Noise SD | Rule | Accepted | Wrong | Precision | Correct / all |
| --- | --- | --- | --- | --- | --- |
| 0 | Centroid | 597 | 71 | 88.11% | 88.11% |
| 0 | Nearest | 597 | 21 | 96.48% | 96.48% |
| 0 | Agree | 536 | 13 | 97.57% | 87.60% |
| 4 | Centroid | 597 | 88 | 85.26% | 85.26% |
| 4 | Nearest | 597 | 34 | 94.30% | 94.30% |
| 4 | Agree | 513 | 16 | 96.88% | 83.25% |

## Table 2. Staged quality release across three scales and two resource conditions per scale. Attempts include unsuccessful candidate transitions. [4, 8]

| Planner | Optimal plans | Correct refusals | Open cases | Attempts |
| --- | --- | --- | --- | --- |
| A* | 3 | 3 | 0 | 40,036 |
| Optimized planner | 3 | 3 | 0 | 242 |

## Table 3. Expected selections per 10,000 candidates. Useful lost includes losses at both stages. Precision is calculated among accepted candidates.

| Second check | True accepts | False accepts | Precision % | Useful lost |
| --- | --- | --- | --- | --- |
| None | 90 | 99 | 47.62 | 10 |
| Duplicate | 90 | 99 | 47.62 | 10 |
| Independent | 81 | 9.9 | 89.11 | 19 |
| Correlated | 81 | 49.5 | 62.07 | 19 |
| Selective | 72 | 1.98 | 97.32 | 28 |

## Sources

[1] Hopfield (1974). Kinetic proofreading: a new mechanism for reducing errors in biosynthetic processes requiring high specificity. PMID 4530290. https://pubmed.ncbi.nlm.nih.gov/4530290/

[2] McKeithan (1995). Kinetic proofreading in T-cell receptor signal transduction. PMID 7761445. https://pubmed.ncbi.nlm.nih.gov/7761445/

[3] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[4] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[5] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[6] Scikit-learn. Optical recognition of handwritten digits, load_digits. https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html

[7] The Future State of Computation (2026). Experimental Edition, study 11. Methods, paired observations and analysis in Experiments, records/11* and outputs/11.csv.

[8] The Future State of Computation (2026). Architecture comparison 11. Data and calculations in Series_Data/Research, bench.py and Comparisons/11.csv.

[9] W3C (2013). PROV-DM: The PROV Data Model. https://www.w3.org/TR/prov-dm/

[10] Shreffler & Huecker. Diagnostic Testing Accuracy. Sensitivity, Specificity, Predictive Values and Likelihood Ratios. PMID 32491423. https://pubmed.ncbi.nlm.nih.gov/32491423/

[11] The Future State of Computation (2026). Reproducibility supplement, Study 11. Analysis code in studies.py, Tables/11.csv.

[12] Saltzer & Schroeder (1975). The Protection of Information in Computer Systems. https://cs.wellesley.edu/~cs342/fall12/papers/Saltzer_Schroeder_75.pdf#page=1

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
