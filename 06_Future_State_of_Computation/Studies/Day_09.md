[Series index](../README.md) / From Science to Mathematics / 09 of 30

# Constructing an Ontology of Functional Complexity

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

A machine that remembers a conclusion also needs to know when to stop using it. I introduced ten separate source conflicts into a graph of 1,380 active records. Retaining the cache left 784 stale decisions across 13,800 lookups. Withdrawing only direct dependents left 225. Following dependencies to closure agreed with a complete reconstruction in every case. A complete sweep found that 1,249 of 1,380 single-record withdrawals affected only the starting record.

## Additional test

The original ten records were deliberately chosen for their many direct dependents. I repeated the withdrawal from every one of the 1,380 records, using reverse traversal and counting each affected record once per starting point. For 1,249 starting points, the only affected record was the one withdrawn. The largest withdrawal reached 139 records including its starting point.

Across all starting points there were 3,850 affected record pairs, an average of 2.79 per correction under uniform selection. The original ten averaged 78.4. An ontology can therefore need a complete dependency calculation for a small minority of changes even when most edits are local. An operational workload would determine how often those expensive corrections occur.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

Of the 784 stale answers, 225 survived a correction applied only to direct dependents. Nearly three in ten errors were therefore hidden at least one relationship farther away. An operational knowledge base needs a way to walk those relationships in reverse, from a disputed source to every decision that still relies on it.

The feature I would retain in an operational ontology is the ability to withdraw a conclusion for a specific reason and reconstruct it from the remaining evidence. Query speed is useful. Knowing which answers a source change has invalidated is what permits a system to keep reasoning through revision.

## Comparison scope

Transitive invalidation is established in dependency systems. The experiment validates the implementation, not novelty of graph traversal.

## Mechanism and representation

A Bioclinical Source Ontology (BCSO) record assigns a role to a quantity, connects it to providers and consumers, and carries the evidence for those links. A reserve estimate can depend on a measurement, a conversion and a route. Keeping their identities lets a program ask which conclusions still depend on a particular measurement. [5]

The v2.2 Bioclinical Source Ontology research core specifies 300 classes, 100 relations and 60 normative constraints alongside 18 Universal Bioclinical Systems Reasoning Language (UBSRL) predicates. The counts describe the scope of that version. The engineering question is whether the representation prevents a consequential mistake. [1, 2, 3]

## Table 1. Withheld entries include the disputed records. Each source conflict is a separate test. Repeated records across tests count separately. [8]

| Invalidation | Lookups | Stale answers | Withheld |
| --- | --- | --- | --- |
| Retain cache | 13800 | 784 | 0 |
| First generation | 13800 | 225 | 559 |
| Transitive | 13800 | 0 | 784 |
| Full rebuild | 13800 | 0 | 784 |

## Table 2. Eager construction and indexed retrieval of the same knowledge graph. The full reconstruction includes materializing all records. [7, 9]

| Construction | Startup (s) | First query (s) | Full graph (s) |
| --- | --- | --- | --- |
| Eager | 2.52605 | 0.00015 | 2.52957 |
| On demand | 0.43424 | 0.26740 | 2.66725 |

## Table 3. Numbers of ambiguous record groups. Each entry counts groups with conflicting answers.

| Fields retained | Groups | Open investigation | Withdraw support | Close incident |
| --- | --- | --- | --- | --- |
| 0 | 1 | 1 | 1 | 1 |
| 1 | 2 | 0 | 1 | 1 |
| 2 | 4 | 0 | 0 | 1 |
| 3 | 8 | 0 | 0 | 1 |
| 4 | 16 | 0 | 0 | 0 |

## Sources

[1] Ashburner et al. (2000). Gene ontology: tool for the unification of biology. The Gene Ontology Consortium. PMID 10802651. https://pubmed.ncbi.nlm.nih.gov/10802651/

[2] Smith & Ceusters (2010). Ontological realism: A methodology for coordinated evolution of scientific ontologies. PMID 21637730. https://pubmed.ncbi.nlm.nih.gov/21637730/

[3] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[4] W3C (2013). PROV-DM: The PROV Data Model. https://www.w3.org/TR/prov-dm/

[5] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[6] C. B. Burgamy (11 December 2026). Engineering the Capacity for Invention. BCSO and UBSRL research execution. Research report.

[7] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[8] The Future State of Computation (2026). Experimental Edition, study 09. Methods, paired observations and analysis in Experiments, records/09* and outputs/09.csv.

[9] The Future State of Computation (2026). Architecture comparison 09. Data and calculations in Series_Data/Research, bench.py and Comparisons/09.csv.

[10] The Future State of Computation (2026). Reproducibility supplement, Study 09. Analysis code in studies.py, Tables/09.csv.

[11] W3C (2017). Shapes Constraint Language (SHACL). https://www.w3.org/TR/shacl/

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
