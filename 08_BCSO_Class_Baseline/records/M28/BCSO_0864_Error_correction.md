---
id: BCSO:0864
label: Error correction
module: M28
parent: BCSO:0014
constraints: A05, A12, A26, A30
predicates: none
links:
  - BCSOR:126 BCSO:0513 | counteracts: proofreading, mismatch repair and independent double-checking oppose the error-generating process
  - BCSOR:013 BCSO:0281 | error correction acts through redundancy: a complementary DNA strand, parity bits, or a second independent checker
  - BCSOR:015 BCSO:0324 | kinetic proofreading consumes free energy (GTP or ATP hydrolysis) to lower error rates below the equilibrium discrimination limit
  - BCSOR:003 BCSO:0747 | DNA mismatch and excision repair are error correction participating in repair of stored genetic information
  - BCSOR:114 BCSO:0391 | realized by: independent reassessment or double-checking realizes error correction in care workflows
---
# BCSO:0864 Error correction

## 1. Identity
ID BCSO:0864, label Error correction, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0014 Process, tier 2.
Release definition (RC-3.0 draft): "A process that detects and repairs errors in stored or transmitted information using redundancy or proofreading."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process. Parent Process fits. It requires a reference against which an error is defined (a template strand, a code book, an order) and redundancy that lets the reference be recovered. [authoring judgment]

## 3. Scope and distinctions
An instance names the information carrier, the error kind (substitution, deletion, transposition, wrong patient or dose), the redundancy used, the detection and correction steps, residual error rate and cost. DNA polymerase exonucleolytic proofreading, mismatch repair, kinetic proofreading in translation, Hamming and Reed-Solomon codes, and independent double-checking of high-alert infusions are instances.
- Error BCSO:0513 (Tier 1): the process or event that produces a deviation; error correction counteracts it.
- Repair BCSO:0747 (Tier 1, M25): restoration of structure after damage; error correction is the subclass of repair that restores information against a reference. Repair of a wound restores tissue, not information.
- Redundancy BCSO:0281: a system quality; error correction is the process that uses it.
- Component quality control BCSO:0726 (Tier 2, M24): removal of defective components (misfolded proteins); it discards rather than corrects.
- Independent reassessment BCSO:0391 (Tier 2, M08): a clinical realization; it is error correction only if a discrepancy triggers repair.
- Negative feedback BCSO:0035: corrects deviations of a regulated variable from a set point; error correction restores symbols or records against a reference copy.

## 4. Necessary conditions
- A reference that defines correct content.
- Redundancy (extra symbols, a second copy, a second checker, a discrimination step).
- Detection of a discrepancy and an action that restores correct content (or flags it as uncorrectable).

## 5. Required attributes
- `carrier` (DNA, mRNA, message, record, order), `error_model` (kinds and rates), `redundancy` (code, template, independent checker), `detect_capability` and `correct_capability` (for codes, minimum distance), `input_error_rate`, `residual_error_rate`, `cost` (energy, time, staff), `failure_mode` when overwhelmed, `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- counteracts (BCSOR:126) BCSO:0513 Error.
- acts through (BCSOR:013) BCSO:0281 Redundancy.
- consumes (BCSOR:015) BCSO:0324 Energy currency: proofreading cost.
- participates in (BCSOR:003) BCSO:0747 Repair: DNA repair pathways.
- realized by (BCSOR:114) BCSO:0391 Independent reassessment: clinical double checks.

## 7. Domain profile bindings
Not warranted: error correction is a domain-neutral process; specific DNA repair pathways and coding schemes are named in molecular biology and engineering vocabularies, not as codes at this class.

## 8. Physiological exemplar
DNA replication fidelity is layered: base selection by the polymerase, exonucleolytic proofreading, and post-replicative mismatch repair, each lowering errors by orders of magnitude to an overall rate of roughly 10⁻⁹ to 10⁻¹⁰ per base pair per replication [S1, moderate]. Hopfield's kinetic proofreading explains how an energy-consuming intermediate step lets discrimination exceed the equilibrium limit, roughly squaring the error fraction [S2, high]. Loss of mismatch repair (Lynch syndrome) raises mutation rates and causes microsatellite instability [S3, high].

## 9. Failure and pathophysiology
Error correction fails by loss of the mechanism (mismatch repair deficiency, BRCA-related homologous recombination deficiency), by overload (error rate beyond correction capacity), and by common-mode error (both copies or both checkers share the error) [S3, high] [authoring judgment]. In care workflows, double checks fail when they are not independent (the second checker reads the first checker's calculation), which converts redundancy into confirmation [S4, moderate].

## 10. Observables and measurement
Mutation rate (per base pair per generation), microsatellite instability testing and mismatch repair protein immunohistochemistry in tumours [S3, high]; residual bit or symbol error rate for codes; detected and missed errors per checked order in workflows [S4, moderate].

## 11. Temporal behaviour
Proofreading acts during synthesis (milliseconds per nucleotide); mismatch repair within minutes after replication; codes at decoding time; double checks before administration [S1, moderate]. Accumulated uncorrected errors grow over time (somatic mutation with age). [authoring judgment]

## 12. Clinical reasoning use
Question: what redundancy protects this information, and what error rate survives it? It explains hypermutated tumours, why immune checkpoint inhibitors work in mismatch-repair deficient cancers, and why independent rather than sequential checks are needed for high-alert drugs. Ignoring it leads to trusting a double check that is not independent. [authoring judgment]

## 13. Intervention and pharmacological evidence
Pembrolizumab is approved for unresectable or metastatic microsatellite instability-high or mismatch repair deficient solid tumours, the first tissue-agnostic approval, based on the hypermutation that loss of error correction produces [Evidence: guideline] [S5, high]. Independent double-checking of medication administration has limited direct evidence of reducing errors or harm in a systematic review [Evidence: observational] [S4, moderate].

## 14. Non-biological realization
Error-correcting codes (Hamming, Reed-Solomon, LDPC), RAID storage, checksums with retransmission, and verification or self-consistency checks in AI agents (majority voting over samples, tool-based verification) [S6, high] [authoring judgment]. Mapping kind: functional for DNA repair to codes (same role, different mechanism), TM0 for agent self-checks until their independence is shown; identity/reuse for coding theory itself.

## 15. Mathematical representation
Block code (n, k, d): k information symbols in n code symbols with minimum Hamming distance d; detects up to d − 1 errors and corrects up to ⌊(d − 1)/2⌋ [S6, high]. Hamming (7,4) code has d = 3 and corrects one error per block [S6, high]. Noisy-channel coding theorem: for rate R < C, error probability can be made arbitrarily small [S7, high]. Kinetic proofreading: error fraction f_0 = exp(−ΔΔG/RT) for one discrimination step; with one irreversible proofreading step f ≈ f_0² at the cost of hydrolysis free energy [S2, high]. Layered fidelity: f_total ≈ Π f_i for independent stages; common-mode error breaks the product. [authoring judgment]

## 16. Parameters and ranges
- overall DNA replication error rate after all fidelity layers | f_DNA | about 10⁻⁹ to 10⁻¹⁰ | per base pair per replication | [S1, moderate]
- errors correctable by a code of minimum distance d | t_corr | ⌊(d − 1)/2⌋ | symbols per block | [S6, high]
- minimum distance of the Hamming (7,4) code | d_H74 | 3 | symbols | [S6, high]
- error fraction with one kinetic proofreading step | f_KP | about f_0² | dimensionless | [S2, high]

## 17. Computational realization
An `ErrorCorrection` process `{carrier, error_model, redundancy, detect_capability, correct_capability, residual_rate, cost, independence}`. RT09 (assurance kernel) enforces independent checks before high-consequence actions and refuses to count a non-independent second check as redundancy; RT06 (event-sourced state store) keeps checksums and versions so corrupted records are detected; RT05 (semantic validator) flags uncorrectable discrepancies as UNKNOWN rather than silently choosing one copy (A12); every correction is logged for audit (A26). [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Error correction in its source basis; integrity checks feed P006 EvidenceSufficient and P013 ReplayValid through the evidence and trace they protect, not as arguments.

## 19. Executable check
`check_error_correction(ec)` refuses an instance with no reference copy or redundancy, a claimed correction capability above the code's ⌊(d − 1)/2⌋, or a double check whose second checker had access to the first checker's result (not independent); it refuses to mark a record corrected without a logged reference.

## 20. Falsifier
If removing the declared redundancy or proofreading step did not raise the residual error rate (beyond measurement error), the process is not doing the error correction attributed to it; and if a code corrected more errors per block than its minimum distance allows, the code description would be wrong.

## 21. Competency questions
- What residual error rate does this layer of checks leave, and are the layers independent?
- Is this tumour mismatch-repair deficient, and does that change treatment?
- Did the second check actually detect and repair the discrepancy, or only confirm the first?

## 22. Axiom bindings
- A05 Action is not success: performing a check does not entail that errors were corrected.
- A12 Uncertainty explicitness: uncorrectable discrepancies are flagged, not silently resolved.
- A26 Audit reconstructability: detections and corrections are recorded.
- A30 Counterexample obligation: the claimed fidelity gain specifies the observation that would refute it (field 20).

## 23. Source register
- S1: Kunkel TA, 2004, DNA replication fidelity, Journal of Biological Chemistry 279(17):16895 to 16898.
- S2: Hopfield JJ, 1974, Kinetic proofreading: a new mechanism for reducing errors in biosynthetic processes requiring high specificity, Proceedings of the National Academy of Sciences USA 71(10):4135 to 4139.
- S3: Kunkel TA and Erie DA, 2005, DNA mismatch repair, Annual Review of Biochemistry 74:681 to 710.
- S4: Koyama AK, Maddox CS, Li L, Bucknall T and Westbrook JI, 2020, Effectiveness of double checking to reduce medication administration errors: a systematic review, BMJ Quality and Safety 29(7):595 to 603.
- S5: Keytruda (pembrolizumab) injection, US prescribing information (DailyMed); indication for MSI-H or dMMR solid tumours; wording to confirm against current label.
- S6: Hamming RW, 1950, Error detecting and error correcting codes, Bell System Technical Journal 29(2):147 to 160.
- S7: Shannon CE, 1948, A mathematical theory of communication, Bell System Technical Journal 27:379 to 423 and 623 to 656.

## 24. Known gaps and limitations
Release finding: the definition covers detection and repair; detection without repair (a checksum that only rejects) and repair by discard (quality control) sit at its edges and need declared handling. "Proofreading" in kinetic proofreading prevents errors at incorporation rather than detecting and repairing stored errors; it fits only if "repairs" includes rejecting a wrong intermediate. Field 13 tags the pembrolizumab indication as guideline; strictly it is a regulatory label, and the evidence tag set has no "label" value. Wanted relation: "protects / protected by" from an error-correction process to the information it protects; BCSOR:126 counteracts is used against the error process. The Kunkel fidelity figures are given as orders of magnitude and should be checked against the source.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
