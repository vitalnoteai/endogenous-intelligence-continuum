[Series index](../README.md) / From Science to Mathematics / 07 of 30

# The Mathematical Relationships Hidden Within Scientific Knowledge

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

An exact design search can spend most of its effort confirming things its equations already imply. I ran exhaustive and bounded selection on 128 fresh profiles with 2,433 candidates each. The two procedures selected identical designs throughout. The bounded search performed 48,640 of 311,424 possible candidate evaluations. The accompanying records identify why each omitted candidate could be excluded. Increasing the utility ceiling by 0.05 invalidated 14,957 of the fresh exclusion certificates.

## Additional test

I independently recomputed the capital cost of every candidate, the network cuts, the two-dimensional stability condition and the recovery deadline. For stability I checked the signs of the diagonal margins and the determinant at 0.995. This tests the same eigenvalue limit by a different calculation. The resulting exclusions agreed with both panels.

A certificate depends on the bound used to issue it. I relaxed the utility ceiling by 0.05 while holding the incumbent fixed. Of the 173,458 fresh exclusions justified by utility, 14,957 lost their proof. I have no basis to call those candidates better. The result identifies the precise work that needs to be reopened when the model permits a greater benefit.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

On the fresh panel, the search left 262,784 candidates unevaluated. That is exactly 2,053 omitted evaluations per profile on average. What I would retain for the next design is the inequality that justified each exclusion, together with the assumptions on which it depended. Changing a price or constraint can reopen a whole region of the search.

The mathematical contribution is a way to decide which calculations a machine can omit while preserving the meaning of its objective. The strongest evidence is the combination of the bound, the cases in which the program declines to use it and the complete agreement of the two selection records.

## Comparison scope

The comparison establishes exactness against enumeration on the tested candidate space, not superiority to every branch-and-bound solver.

## Mechanism and representation

I use Bioclinical Source Ontology (BCSO) to assign an identity to each process that moves a quantity across a boundary. A job entering a queue creates an interval. Completion and cancellation both close it, with different consequences for delivered service. Biology supplies many examples of this distinction. Two routes can remove a substance from one compartment while delivering it to entirely different destinations. [5]

Universal Bioclinical Systems Reasoning Language (UBSRL) can reconcile the initial stock, additions, removals and closing stock. A discrepancy defines a missing term with a magnitude and a sign. To discover its source I would ask for the event records that distinguish an unrecorded departure from a duplicated arrival. Once identified, a cancellation stream becomes a separate term and the equality becomes an executable check for every subsequent trace. [6]

## Table 1. Candidate evaluations on the original and fresh panels. Fallback means the algorithm returned to the full grid to preserve the ranking of infeasible alternatives. [8]

| Panel | Profiles | Same | Exhaustive | Bounded | Fallback |
| --- | --- | --- | --- | --- | --- |
| Initial | 128 | 128 | 311424 | 44519 | 12 |
| Fresh | 128 | 128 | 311424 | 48640 | 15 |

## Table 2. Design selection with identical candidate sets across 128 profiles. CPU time includes checking the preliminary conditions. [7, 9]

| Search | Profiles | Dynamic evaluations | CPU time (s) |
| --- | --- | --- | --- |
| Exhaustive | 128 | 311,424 | 10.4726 |
| Necessary conditions | 128 | 44,519 | 3.1849 |

## Table 3. Individual contributions to occupancy during the interval from 0 to 10. Later denotes an exit beyond the observation window.

| Job | Entry | Exit | Disposition by 10 | Observed time |
| --- | --- | --- | --- | --- |
| 1 | -3 | 2 | done | 2 |
| 2 | -2 | 12 | later | 10 |
| 3 | 1 | 4 | done | 3 |
| 4 | 3 | 6 | cancel | 3 |
| 5 | 5 | 9 | done | 4 |
| 6 | 8 | 13 | later | 2 |

## Sources

[1] Little (1961). A Proof for the Queuing Formula: L = λ W. https://ideas.repec.org/a/inm/oropre/v9y1961i3p383-387.html

[2] Harchol-Balter (2013). Performance Modeling and Design of Computer Systems. https://www.cambridge.org/core/books/performance-modeling-and-design-of-computer-systems/743BEBB137B781EDBAFD807D8F7965DF

[3] Chaudhry, Miao & Rehman. Physiology, Cardiovascular. StatPearls. PMID 29630249. https://pubmed.ncbi.nlm.nih.gov/29630249/

[4] Modell et al. (2015). A physiologist's view of homeostasis. PMID 26628646. https://pubmed.ncbi.nlm.nih.gov/26628646/

[5] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[6] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[7] C. B. Burgamy (11 December 2026). Engineering Systems That Advance the Best Attainable Performance. Research report.

[8] The Future State of Computation (2026). Experimental Edition, study 07. Methods, paired observations and analysis in Experiments, records/07* and outputs/07.csv.

[9] The Future State of Computation (2026). Architecture comparison 07. Data and calculations in Series_Data/Research, bench.py and Comparisons/07.csv.

[10] The Future State of Computation (2026). Reproducibility supplement, Study 07. Analysis code in studies.py, Tables/07.csv.

[11] Lamport (1978). Time, Clocks, and the Ordering of Events in a Distributed System. https://apice.unibo.it/bin/view/Publication/LamportAcmcomm21

[12] W3C (2013). PROV-DM: The PROV Data Model. https://www.w3.org/TR/prov-dm/

[13] Dean & Barroso (2013). The Tail at Scale. https://research.google/pubs/the-tail-at-scale/

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
