[Series index](../README.md) / From Science to Mathematics / 10 of 30

# A Computational Language for the Mechanisms of Science

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

A request arrives in pieces. Its purpose can be known before its authorization, and a late signature can complete an otherwise valid record. I compared two implementations of a six-field decision rule across 729 complete and partial states and 30,240 incremental updates. The implementations agreed on the disposition and the outstanding evidence at every update. Neither permitted an incomplete request. The incremental rule also matched complete evaluation on 8,748 changes that included corrections and withdrawals.

## Additional test

I extended the test from accumulating evidence to changing it. From each of 729 states I selected one of six fields and replaced it with either of its other two values. That produced 8,748 directed changes, including corrections, new failures and withdrawals. After each change I removed the old field from the outstanding and failed sets before adding its new contribution.

The revised sets agreed with the full decision table on every transition. A rule that remembered a block permanently would have made 384 errors. Carrying forward a previous permit would have authorized twelve invalid transitions from the single fully approved state. Those are distinct failure modes. One prevents a repaired request from proceeding. The other allows an obsolete permission to survive a change in evidence.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

For a six-field authorization, there are 720 orders in which complete evidence can arrive. The difficult part of carrying the rule forward is preserving the obligations outstanding at each intermediate step. A later controller can use that information to request the one missing signature without asking the sender to submit the entire record again.

A reasoning language earns its place in a working system by preserving meaning through execution. The observable result here is agreement on what may happen now and what information must arrive next. That gives the engineer a testable contract for another implementation.

## Comparison scope

The equivalent conventional implementation is a strong control: identical outcomes establish semantic fidelity rather than a performance advantage.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) supplies the distinctions. Universal Bioclinical Systems Reasoning Language (UBSRL) specifies questions a runtime must be able to answer about a particular state, proposed action and body of evidence. [1, 2]

## Table 1. All 720 orders of arrival for a valid request and all 4,320 orders with exactly one failed field. The update count includes partial states. [5]

| Sequence | Orders | Updates | Differences | Early permits | Final permits |
| --- | --- | --- | --- | --- | --- |
| All pass | 720 | 4320 | 0 | 0 | 720 |
| One fails | 4320 | 25920 | 0 | 0 | 0 |

## Table 2. Fresh-process replay on one pinned CPU with a two-second request ceiling. HiGHS solved the time-indexed mixed-integer linear program through SciPy. [4, 6]

| Method | Exact decisions | Plan cost | Median request (ms) | Total (s) |
| --- | --- | --- | --- | --- |
| HiGHS MILP | 48 | 301 | 41.919 | 24.227 |
| Optimized planner | 48 | 301 | 0.914 | 2.186 |

## Table 3. Reference dispositions by number of unknown fields. Combinations are test inputs without assigned operating frequencies.

| Unknown fields | Cases | Allow | Block | Defer |
| --- | --- | --- | --- | --- |
| 0 | 64 | 1 | 63 | 0 |
| 1 | 192 | 0 | 186 | 6 |
| 2 | 240 | 0 | 225 | 15 |
| 3 | 160 | 0 | 140 | 20 |
| 4 | 60 | 0 | 45 | 15 |
| 5 | 12 | 0 | 6 | 6 |
| 6 | 1 | 0 | 0 | 1 |

## Sources

[1] Stanford Encyclopedia of Philosophy. Many-Valued Logic. https://plato.stanford.edu/entries/logic-manyvalued/

[2] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[3] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[4] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[5] The Future State of Computation (2026). Experimental Edition, study 10. Methods, paired observations and analysis in Experiments, records/10* and outputs/10.csv.

[6] The Future State of Computation (2026). Architecture comparison 10. Data and calculations in Series_Data/Research, bench.py and Comparisons/10.csv.

[7] W3C (2013). PROV-DM: The PROV Data Model. https://www.w3.org/TR/prov-dm/

[8] Lamport (1978). Time, Clocks, and the Ordering of Events in a Distributed System. https://apice.unibo.it/bin/view/Publication/LamportAcmcomm21

[9] The Future State of Computation (2026). Reproducibility supplement, Study 10. Analysis code in studies.py, Tables/10.csv.

[10] Saltzer & Schroeder (1975). The Protection of Information in Computer Systems. https://cs.wellesley.edu/~cs342/fall12/papers/Saltzer_Schroeder_75.pdf#page=1

Companion experiment on identifying and compiling a missing balance law
https://github.com/vitalnoteai/endogenous-intelligence-continuum/tree/main/06_Future_State_of_Computation/Discovery

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
