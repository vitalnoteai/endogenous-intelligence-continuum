[Series index](../README.md) / The Architecture of Superior Systems / 18 of 30

# The Science of Computational Reconstruction

Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

## Finding

A service can lose its record of completion after another system has already performed the work. I interrupted a local transaction protocol at four commitment boundaries and sent three concurrent retries after reopening the database. A receiver that recognized a durable request identifier produced 48 effects for 48 requests. The same schedule without that uniqueness constraint produced 132 effects. A second receiver distinguished forty identical retries from forty conflicting uses of the same identifier.

## Additional test

A request identifier can stop a duplicate and still conceal an error. A second message can carry the same identifier and a different quantity. I built a separate SQLite receiver that stored both pieces of information and reopened the database for every attempt. I submitted forty groups of four messages, with an original, an unacknowledged retry, a changed quantity under the original key and a missing key.

The receiver committed forty effects, recognized forty identical retries, rejected forty conflicting quantities and refused forty requests without an identity. I used a single durable store. When an external system performs the actual effect, that system also needs a way to recognize the original obligation. Local bookkeeping cannot establish what happened on the other side of an unreachable connection.

[Methods, recorded observations and independent calculations](../Verification/README.md)

## Interpretation

The largest discrepancy came after the effect had occurred but before the receipt was durable. Twelve requests produced 48 effects in that group, one original and three retries per request. A receiver that could recognize the original obligation reduced those 48 effects to twelve. This is where I would place the first interruption test for a service that charges an account or dispatches a shipment.

Reconstruction needs an account of what has already become true outside the interrupted procedure. Restoring that knowledge lets the system finish an obligation once, preserve its resources and avoid creating a second obligation while attempting to repair the first.

## Comparison scope

The result is local to the tested transaction protocol. It does not establish exactly-once behavior across arbitrary distributed systems.

## Mechanism and representation

Bioclinical Source Ontology (BCSO) records a shipment, the location of its cradle and the power available for dispatch separately. A dispatch increases delivered quantity and moves a cradle away. The goal includes the return of both cradles and restoration of power. Evidence of delivery establishes only one of those conditions. [5, 6]

Universal Bioclinical Systems Reasoning Language (UBSRL) follows the remaining obligations to the actions that can satisfy them. A single return costs two units. Returning two together costs three. The second operation is useful only when both cradles are away and the intervening shipments remain feasible. The resulting plan coordinates outbound work with reconstruction of the starting capability. [6]

## Table 1. Total committed effects by interruption point. Each row represents twelve requests per arm. One effect per request is the required outcome. [7]

| Last commit | Requests per arm | Plain effects | Keyed effects |
| --- | --- | --- | --- |
| None | 12 | 36 | 12 |
| Intent | 12 | 36 | 12 |
| Effect | 12 | 48 | 12 |
| Receipt | 12 | 12 | 12 |

## Table 2. Returnable transport, with the terminal equipment and power requirements included in both planners’ goals. [6, 8]

| Planner | Optimal plans | Correct refusals | Open cases | Attempts |
| --- | --- | --- | --- | --- |
| A* | 3 | 3 | 0 | 48,580 |
| Optimized planner | 3 | 3 | 0 | 478 |

## Table 3. Decision table for a restored order. Check key means inspect the durable request identifier before considering a new payment request. Verify only excludes another dispatch.

| Receipt | Paid | Sent | Retry payment? | Dispatch action |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | Review | Hold |
| 0 | 0 | 1 | Review | Verify only |
| 0 | 1 | 0 | No | Hold |
| 0 | 1 | 1 | No | Verify only |
| 1 | 0 | 0 | Check key | Hold |
| 1 | 0 | 1 | Review | Verify only |
| 1 | 1 | 0 | No | Release |
| 1 | 1 | 1 | No | Verify only |

## Sources

[1] Gurtner et al. (2008). Wound repair and regeneration. PMID 18480812. https://pubmed.ncbi.nlm.nih.gov/18480812/

[2] World Health Organization. Rehabilitation. https://www.who.int/news-room/fact-sheets/detail/rehabilitation

[3] Elnozahy et al. (2002). A Survey of Rollback-Recovery Protocols in Message-Passing Systems. https://www.cs.rice.edu/~dbj/pubs/csur-rollback.pdf#page=1

[4] Helland. Life Beyond Distributed Transactions. An Apostate’s Opinion. DOI 10.1145/3012426.3025012. https://doi.org/10.1145/3012426.3025012

[5] C. B. Burgamy (2026). Bioclinical Systems Research Core v2.2, External Scientific Review Edition. BCSO-UBSRL-RC-2.2, §§2–5. Author specification.

[6] C. B. Burgamy (11 December 2026). BCSO and UBSRL. Optimized Scientific Engineering Engine, research release 2. Research report.

[7] The Future State of Computation (2026). Experimental Edition, study 18. Methods, paired observations and analysis in Experiments, records/18* and outputs/18.csv.

[8] The Future State of Computation (2026). Architecture comparison 18. Data and calculations in Series_Data/Research, bench.py and Comparisons/18.csv.

[9] W3C (2013). PROV-DM: The PROV Data Model. https://www.w3.org/TR/prov-dm/

[10] The Future State of Computation (2026). Reproducibility supplement, Study 18. Analysis code in studies.py, Tables/18.csv.

[11] Lamport (1978). Time, Clocks, and the Ordering of Events in a Distributed System. https://apice.unibo.it/bin/view/Publication/LamportAcmcomm21

Local paths in the citations refer to the author’s research archive. See the [data guide](../README.md) for the public record checks.
