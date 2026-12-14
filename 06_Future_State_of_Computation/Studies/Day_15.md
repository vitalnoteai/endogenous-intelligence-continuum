[Series index](../README.md) / Reconstructing Computation / 15 of 30

# The Mathematics of Coordinated Computational Function

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

A rule can be sound on paper and fail when two workers apply it simultaneously. I forced two threads to contend for one remaining unit in a thousand rounds per protocol. Checking before entering the commitment lock produced two grants in every round. Moving the check inside the lock issued exactly one. I measured elapsed cost under the same imposed synchronization schedule. With four workers and two units, 2,304 of the 2,520 permitted read and commit orders produced excess grants under the separated check.

## Additional test

I gave four workers two available units. Each worker read the inventory once and then attempted to commit. The read had to come before its own commit. These constraints leave 8! divided by 2⁴, or 2,520, labeled event orders. A recursion counted each possible next event and multiplied by the number of workers eligible to produce it.

The separated check admitted too many workers in 2,304 orders. That count describes possible schedules, not their frequency on a production machine. I also forced all four reads to finish before any commit in fifty new threaded rounds. The separated check issued 200 grants. Rechecking inside the lock issued 100, using all available capacity without overselling it.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

The losing implementation could print two perfectly accurate statements about the last available unit. Both workers had seen it. The missing operation was to make the observation and the change of ownership indivisible to the competing worker. The experiment locates exactly where a valid observation ceased to authorize an action.

An executable representation of coordinated function has to include the interval in which its premises remain valid. In the planner that means evaluating all products and resource changes together. In a concurrent service it means committing the decision before another worker can invalidate the evidence on which it rests.

## Comparison scope

Atomic commitment is a conventional concurrency technique. This study verifies its necessity under the imposed contention schedule.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) can represent one event with several outputs. A roll can supply a face, a back or a paired cut with trim. A finished panel needs both a face and a back. Two trim units can be reclaimed together, and the store can hold three. Representing the paired cut as a single event preserves the connection between production and the new storage burden. [5, 6]

Universal Bioclinical Systems Reasoning Language (UBSRL) starts with the joint requirement for panels and reclaimed material. It can trace both goals to the same cutting operation, check the available trim space and introduce reclamation before another cut fills the store. The missing information in a count of panels is the intermediate inventory that determines whether the sequence can actually run. [6]

## Table 1. Two requests competed for a single unit per round. Timing is the median block cost per round including barriers and thread startup. [7]

| Protocol | Rounds | Granted | Excess | µs / round |
| --- | --- | --- | --- | --- |
| split | 1000 | 2000 | 1000 | 91.83 |
| atomic | 1000 | 1000 | 0 | 85.94 |

## Table 2. Joint-production planning with three demand scales, each paired with a restricted resource budget. [6, 8]

| Planner | Optimal plans | Correct refusals | Open cases | Attempts |
| --- | --- | --- | --- | --- |
| A* | 3 | 3 | 0 | 63,461 |
| Optimized planner | 3 | 3 | 0 | 458 |

## Table 3. Legal orders of checks and commitments. The last column measures the overload produced by the split protocol. Capital letters denote attempts, including those refused.

| Event order | Split check draw | Atomic draw | Over budget by |
| --- | --- | --- | --- |
| a A b B | 7 | 7 | 0 |
| a b A B | 14 | 7 | 4 |
| a b B A | 14 | 7 | 4 |
| b a A B | 14 | 7 | 4 |
| b a B A | 14 | 7 | 4 |
| b B a A | 7 | 7 | 0 |

## Sources

[1] Strogatz (2000). From Kuramoto to Crawford: exploring the onset of synchronization in populations of coupled oscillators. https://www.sciencedirect.com/science/article/pii/S0167278900000944

[2] Dumont & Ansermino (2013). Closed-loop control of anesthesia: a primer for anesthesiologists. PMID 23835456. https://pubmed.ncbi.nlm.nih.gov/23835456/

[3] Csete & Doyle (2002). Reverse engineering of biological complexity. PMID 11872830. https://pubmed.ncbi.nlm.nih.gov/11872830/

[4] Lamport (1978). Time, Clocks, and the Ordering of Events in a Distributed System. https://apice.unibo.it/bin/view/Publication/LamportAcmcomm21

[5] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[6] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[7] The Future State of Computation (2026). Experimental Edition, study 15. Methods, paired observations and analysis in Experiments, records/15* and outputs/15.csv.

[8] The Future State of Computation (2026). Architecture comparison 15. Data and calculations in Series_Data/Research, bench.py and Comparisons/15.csv.

[9] The Future State of Computation (2026). Reproducibility supplement, Study 15. Analysis code in studies.py, Tables/15.csv.

[10] Gray & Cheriton (1989). Leases. An Efficient Fault-Tolerant Mechanism for Distributed File Cache Consistency. https://web.stanford.edu/class/cs240/WWW/readings/89-leases.pdf#page=1

[11] Lamport (1998). The Part-Time Parliament. https://www.microsoft.com/en-us/research/publication/part-time-parliament/

[12] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[13] Ghodsi et al. (2011). Dominant Resource Fairness: Fair Allocation of Multiple Resource Types. https://www.usenix.org/conference/nsdi11/dominant-resource-fairness-fair-allocation-multiple-resource-types

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
