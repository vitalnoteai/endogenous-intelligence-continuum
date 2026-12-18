[Series index](../README.md) / Reconstructing Computation / 12 of 30

# Beyond Static Instructions: The Science of Contextual Computation

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

A controller that sees three consecutive waits can still need to remember a signal that came before all three. I enumerated 1,080 histories and gave every short-window competitor the best answer available for each suffix. A three-event window made 22 errors. The generated three-state controller made none. Its advantage comes from retaining the last relevant event through an arbitrary number of neutral observations. Making permission expire after three waits turned perfect persistent memory into 2,186 errors across 59,049 histories.

## Additional test

I enumerated all 59,049 ten-event histories and applied the stored three-state transitions. When the most recent signal remained valid indefinitely, the machine reproduced the required output throughout. Even a rule allowed to choose the most frequent correct answer for each three-event suffix made 1,094 errors.

I then changed the operating rule. After three waits, an old signal no longer authorized action. The unchanged machine made 2,186 errors. A three-event window was now sufficient by construction. The state that matters is determined by the lifetime of an obligation. The system needs to learn or receive that lifetime before deciding what information it can compress.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

A short window forgets a fact because it has grown old. The three-state controller forgets it when another relevant event replaces it. That distinction matters in any service where a permission, cancellation or outstanding request can remain in force through an arbitrary number of uneventful updates.

I want context to have an explicit computational meaning. Two histories can share a state when every permitted continuation calls for the same response. Here that principle replaces a growing log with the smallest state machine that can make the required distinctions.

## Comparison scope

The result is specific to the finite history grammar. Standard finite-state machines can implement the same memory.

## Mechanism and representation

I use Bioclinical Source Ontology (BCSO) to keep an observation separate from the condition it changes. A transient signal may initiate a persistent condition. Another signal can end it. These distinctions matter in biology whenever exposure history changes a later response, and in software whenever a permission or restriction persists between events. [6]

Universal Bioclinical Systems Reasoning Language (UBSRL) can express the resulting operation as a mapping from current state and incoming event to next state and response. The missing input becomes visible when two examples require different responses to an identical current event. In my construction experiment the engine tried to reconcile the examples first with one state and then with two. Both assignments produced conflicts. [7]

## Table 1. Best attainable answers for each information restriction on the finite set. The generated controller uses the same three states at every length. [8]

| Information | Correct | Errors |
| --- | --- | --- |
| Best constant | 538 | 542 |
| Suffix 1 | 898 | 182 |
| Suffix 2 | 1018 | 62 |
| Suffix 3 | 1058 | 22 |
| Three states | 1080 | 0 |

## Table 2. Longer histories evaluated with the generated state machine, with memory disabled and a defer response, and with the machine reinstated. [7, 9]

| Configuration | Correct histories | Histories tested | Accuracy (%) |
| --- | --- | --- | --- |
| Generated memory | 1,080 | 1,080 | 100.00 |
| Memory off, defer | 4 | 1,080 | 0.37 |
| Memory restored | 1,080 | 1,080 | 100.00 |

## Table 3. Errors across 243 histories. The restricted column is the reference count. A zero-length suffix is the empty observation.

| Window events | Restricted | Missed restrictions | Wrongly held | Ambiguous suffixes |
| --- | --- | --- | --- | --- |
| 0 | 121 | 121 | 0 | 1 |
| 1 | 121 | 40 | 0 | 1 |
| 2 | 121 | 13 | 0 | 1 |
| 3 | 121 | 4 | 0 | 1 |
| 4 | 121 | 1 | 0 | 1 |
| 5 | 121 | 0 | 0 | 0 |

## Sources

[1] Jacob & Monod (1961). Genetic regulatory mechanisms in the synthesis of proteins. PMID 13718526. https://pubmed.ncbi.nlm.nih.gov/13718526/

[2] Cooper, The Cell. Transcription in Prokaryotes - The Cell - NCBI Bookshelf. https://www.ncbi.nlm.nih.gov/books/NBK9850/

[3] Holoch et al. (2021). A cis-acting mechanism mediates transcriptional memory at Polycomb target genes in mammals. PMID 34782763. https://pubmed.ncbi.nlm.nih.gov/34782763/

[4] Huang. The molecular and mathematical basis of Waddington's epigenetic landscape: a framework for post-Darwinian biology? PMID 22102361. https://pubmed.ncbi.nlm.nih.gov/22102361/

[5] Hochreiter & Schmidhuber (1997). Long short-term memory. PMID 9377276. https://pubmed.ncbi.nlm.nih.gov/9377276/

[6] C. B. Burgamy (11 December 2026). BCSO / UBSRL. Constructive Scientific Revision. Research report.

[7] C. B. Burgamy (11 December 2026). Engineering the Capacity for Invention. BCSO and UBSRL research execution. Research report.

[8] The Future State of Computation (2026). Experimental Edition, study 12. Methods, paired observations and analysis in Experiments, records/12* and outputs/12.csv.

[9] The Future State of Computation (2026). Architecture comparison 12. Data and calculations in Series_Data/Research, bench.py and Comparisons/12.csv.

[10] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[11] The Future State of Computation (2026). Reproducibility supplement, Study 12. Analysis code in studies.py, Tables/12.csv.

[12] Lamport (1978). Time, Clocks, and the Ordering of Events in a Distributed System. https://apice.unibo.it/bin/view/Publication/LamportAcmcomm21

[13] W3C (2013). PROV-DM: The PROV Data Model. https://www.w3.org/TR/prov-dm/

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
