# RC-2.2 recovery and evidence bindings

Across 80 native D29 hardware-service simulations, 32 regained at least 0.99 availability for six consecutive hours within 24 hours of hardware restoration. The completed windows ended 6, 8, 12 or 15 hours after restoration. Each of these 32 cases also sustained that service level before the interruption and fell below it during the interruption. The remaining 48 missed the post-restoration criterion and already lacked a sustained qualifying window before the interruption. These observations alone cannot attribute those 48 failures to the interruption.

[service_assessment.json](service_assessment.json) records every design, load and seed combination, its observed window and its predicate results. [assess.py](assess.py) recomputed the windows from 26,880 native hourly observations and matched all 80 elapsed-time results to the historical summary. Each pair of records comes from the same simulation and protocol. The scope covers ordinary modeled demand, hardware availability and passive service observation.

| RC-2.2 predicate and proposed use | True | False | Unknown | Interpretation |
|---|---:|---:|---:|---|
| P005 ReserveAdequate | 0 | 0 | 80 | Service observations do not establish the amount, accessibility, mobilization, replenishment and horizon of usable reserve. |
| P006 EvidenceSufficient for immutable-fixture arithmetic | 80 | 0 | 0 | Pinned, complete, finite hourly traces reproduced the recorded windows. Dependence on the same source is permitted for this use. |
| P006 EvidenceSufficient for independent physical validation | 0 | 80 | 0 | The evidence consists of modeled observations from one source. The proposed external use requires independent physical evidence. |
| P008 ObligationsResolved | 0 | 0 | 80 | The available aggregate queues lack a complete critical-obligation ledger and its disposition, deadline and escalation records. |
| P009 Recovered under the local recovery profile | 0 | 48 | 32 | The post-restoration service criterion is mandatory for this scoped conjunction. The other predicates and safety, viability, burden and robustness still require evidence. |
| P010 ApparentRecovery under the local recovery profile | 32 | 48 | 0 | This requires observed visible normalization and a false or unknown P009, as specified by RC-2.2. |

[predicates.py](predicates.py) implements these five predicates with explicit `TRUE`, `FALSE` and `UNKNOWN`. Missing evidence gives unknown unless an observed counterexample already establishes false. For P008, an incomplete ledger prevents all-obligations closure. A certified complete empty ledger closes vacuously. Authorized cancellation, supersession provenance and escalation after deadline breaches are distinct checks.

[domain_obligations.json](domain_obligations.json) associates each of the 30 authenticated domains with one exact native identifier and its source-line witnesses. Each row names reserve, safety and critical-obligation evidence needed for a proposed whole-system use. These are engineering questions. Code or schema evidence alone cannot decide those whole-system predicates.

[canonical_coverage.json](canonical_coverage.json) lists every RC-2.2 relation, constraint and predicate, including ID, label, record digest, local status and basis. This application witnesses seven of 100 relations, partially exercises 12 of 60 constraints and gives bounded executable bindings for five of 18 predicates. All remaining entries are explicitly unassessed. The private canonical payload SHA-256 is `97a7d2e6c281f72383aee5110b48cb4c1f207703a03b1a3471217f84c1b465f1`.

## Native ontology lineage

The exact RC-2.2 payload and four canonical CSV exports occur in 27 registered domain packages. The exact readable rendering and complete canonical release ZIP occur in 25. D17 and D24 carry the payload and exports without the exact readable rendering or release ZIP. All 30 remain unknown for native execution of the five predicates. Package presence, including through an archive nested within another release, establishes availability of bytes. Showing which bytes a kernel loaded and which predicates it evaluated requires separate runtime evidence. [Domain-by-domain lineage and digest chains](native_lineage.json)

D05 carries a 21-record projection that names the canonical semantic SHA-256. Nineteen ID, label and definition triples match canonical records. The other two IDs are absent from the canonical classes, relations, constraints and predicate tables. D18 and D22 each contain the exact V3 ontology record file and three exact DEV0040 integration exports. Across these three domains, all 19 packaged JSON documents parsed, and none represented the entire canonical object under a different JSON serialization. The receipt distinguishes partial records and packaged legacy evidence from full canonical identity.

## Reproduce

Run from this directory using Python 3.11 or newer and the standard library.

```powershell
python -B test_predicates.py
python -B assess.py
python -B assess.py --ontology 'PATH/frozen_rc22.zip'
python -B lineage.py
python -B lineage.py --owner 'PATH/Thirty_System_Source_Archives(2).zip' --ontology 'PATH/frozen_rc22.zip'
```

The first command runs eight competency tests with positive, negative and missing-evidence cases. They include a magnitude-only reserve, empty incomplete ledger, unauthorized cancellation, retrospective closure, missing escalation, one missing hour, an out-of-window observation and an invalid unit interval. The second command verifies the public observations and reproduces the service assessment and domain map. The third also regenerates the complete coverage index in memory from the hash-pinned canonical payload. Add `--write` with the canonical payload to regenerate all three receipts.

The last two commands replay lineage from the registered public package catalog, then verify named artifact identities, the D05 projection and the three domains' JSON documents directly from the supplied source archives. Lineage regeneration uses `--write` with both private files.
