[Series index](../README.md) / Reconstructing Computation / 13 of 30

# What Pharmacology Reveals About Computational Control

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

A controller can overcorrect even when every individual command points in the right direction. I tested three policies on 500 matched schedules with variable delay and lost commands. Retaining pending work until its scheduled receipt reduced mean orders from 23.93 to 8.77. All 500 runs settled after demand fell, compared with 92 for a controller responding only to visible capacity. Under heavier losses, tracking outstanding work reduced surplus at the cost of 548 additional unit-ticks of shortage.

## Additional test

I reconstructed every command in the 1,500 original traces from delivery events. I then generated 1,000 new schedules with delays from one to twelve ticks and a 25% loss probability. I kept the demand change, thirty-tick horizon and one-unit order limit. All policies received the same sequence of delivery opportunities.

A controller crediting orders through their scheduled resolution issued 9,702 commands against 27,791 for direct reaction. Excess capacity fell from 68,856 to 32,444 unit-ticks. Unmet demand rose from 34,264 to 34,812. If each unit-tick of shortage costs more than about 66.4 times a unit-tick of excess, reaction wins on those two costs alone. The application must supply the relative price and the cost of issuing a command.

To separate delay from loss, I repeated all four combinations of maximum delay (six or twelve ticks) and loss probability (8% or 25%) on the same 1,000 random schedules. At six ticks the ledger reduced shortages by 5,376 and 3,934 unit-ticks respectively. At twelve ticks it saved 944 at low loss and added 766 at high loss. Only the combined stress reversed the direction of the shortage comparison.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

In the simulated schedules, keeping pending orders visible eliminated an average of 15.16 orders per run compared with immediate reaction. A receipt and an expiration rule gave the machine a way to distinguish work that was still traveling from work it would have to order again. Under longer delays and more frequent losses, I would also charge for the time the controller spent waiting for work that would never arrive.

Clinical reasoning made me sensitive to how much of a response remains in progress. In software I can make that question executable by keeping a signed ledger of pending effects, assigning each a time for reassessment and returning failed contributions to the demand calculation.

## Comparison scope

The evidence concerns simulated delay and loss, not drug dosing or superiority over all predictive controllers.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) connects the input, the amount present, its distribution volume, a response function and the available operations. The response curve gives each concentration a local sensitivity. It becomes possible to ask how much the input needs to change to produce a specified rate of response at the current operating point. [5, 6]

Universal Bioclinical Systems Reasoning Language (UBSRL) differentiates the response relationship, supplies the balances and solves for a feasible command. In the model, increasing response used addition. Decreasing it while preserving volume required paired flows. Retaining the conditions for choosing a branch lets the next request use the same mathematical procedure with new values. [6]

## Table 1. Mean cumulative shortfall, surplus and orders per run. Settled means an order-free final interval at demand with no unresolved commands. Time covers the thirty-step simulation. [7]

| Rule | Short | Surplus | Orders | Settled | Median µs |
| --- | --- | --- | --- | --- | --- |
| react | 26.52 | 30.31 | 23.93 | 92 | 32.57 |
| expire | 24.78 | 25.44 | 17.74 | 248 | 31.69 |
| pending | 21.4 | 21.19 | 8.77 | 500 | 25.73 |

## Table 2. Twenty-four construction calls. Binding means assigning the current quantities to an existing procedure. Times aggregate the indicated phases. [8, 9]

| Method | Later bindings (s) | Build and bind (s) | Bytes retained |
| --- | --- | --- | --- |
| Learning allocator | 0.1001 | 0.7734 | 17,755 |
| Compact procedure | 0.0338 | 0.5460 | 9,353 |

## Table 3. Ten-slot trajectories under reliable delivery and loss of the first order. A missing order in the permanent-credit policy remains indefinitely in its internal account.

| Rule | First order | Orders | End active | Shortfall | Excess |
| --- | --- | --- | --- | --- | --- |
| reactive | Arrives | 3 | 180 | 120 | 440 |
| permanent | Arrives | 1 | 100 | 120 | 0 |
| expiry | Arrives | 1 | 100 | 120 | 0 |
| reactive | Fails | 4 | 180 | 160 | 360 |
| permanent | Fails | 1 | 60 | 400 | 0 |
| expiry | Fails | 2 | 100 | 240 | 0 |

## Sources

[1] Holford & Sheiner (1981). Understanding the dose-effect relationship: clinical application of pharmacokinetic-pharmacodynamic models. PMID 7032803. https://pubmed.ncbi.nlm.nih.gov/7032803/

[2] Tennekes & Sánchez-Bayo (2013). The molecular basis of simple relationships between exposure concentration and toxic effects with time. PMID 23603429. https://pubmed.ncbi.nlm.nih.gov/23603429/

[3] Dumont & Ansermino (2013). Closed-loop control of anesthesia: a primer for anesthesiologists. PMID 23835456. https://pubmed.ncbi.nlm.nih.gov/23835456/

[4] Åström & Murray. Feedback Systems. An Introduction for Scientists and Engineers, 2nd edition. https://www.cds.caltech.edu/~murray/FBS/Second_Edition.html

[5] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[6] C. B. Burgamy (11 December 2026). BCSO / UBSRL 3.5. Generating Scientific Construction Procedures from Functional Goals. Research report.

[7] The Future State of Computation (2026). Experimental Edition, study 13. Methods, paired observations and analysis in Experiments, records/13* and outputs/13.csv.

[8] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[9] The Future State of Computation (2026). Architecture comparison 13. Data and calculations in Series_Data/Research, bench.py and Comparisons/13.csv.

[10] The Future State of Computation (2026). Reproducibility supplement, Study 13. Analysis code in studies.py, Tables/13.csv.

[11] Helland. Life Beyond Distributed Transactions. An Apostate’s Opinion. DOI 10.1145/3012426.3025012. https://doi.org/10.1145/3012426.3025012

[12] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
