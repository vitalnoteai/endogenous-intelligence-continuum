---
id: BCSO:0848
label: Preregistration
module: M27
parent: Information content entity
constraints: A13, A26, A30, A35, A40
predicates: none
links:
  - BCSOR:101 BCSO:0840 | derived from: the registration records key items of the study protocol (question, design, primary outcome, analysis plan)
  - BCSOR:103 BCSO:0842 | is about: the hypotheses and testable predictions fixed before outcome data are seen
  - BCSOR:118 BCSO:0024 | has member: the registered primary and secondary outcome specifications
  - BCSOR:031 BCSO:0109 | has provenance: registry, registration time stamp and version history that make it immutable
  - BCSOR:044 BCSO:0821 | precedes: registration is fixed before predictions are compared with observations in a falsification test
  - BCSOR:111 BCSO:0371 | inhibits: a public registration of every study makes non-publication and outcome switching detectable
---
# BCSO:0848 Preregistration

## 1. Identity
ID BCSO:0848, label Preregistration, module M27 Knowledge Generation & Learning Systems, release parent Information content entity (RC-3.0 draft, Tier 3).
Definition: "A time-stamped, immutable record of hypotheses, design and analysis plan made before outcome data are observed."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity with an evidentiary role: its value lies in its time stamp relative to data. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: a ClinicalTrials.gov or WHO ICTRP registration before first enrolment; a PROSPERO record for a systematic review; an OSF preregistration of an observational analysis; a Registered Report accepted in principle before data collection [S1, high] [S2, high].
- Study protocol BCSO:0840: the full plan; a registration records key items and may link to the protocol.
- Endpoint hierarchy BCSO:0845: one part of what is registered.
- Provenance record BCSO:0109: the time stamp is provenance; the preregistration is the content plus that provenance.
- A record made after data are observed but before analysis (a "pre-analysis plan" for existing data) meets the definition only if outcome data were not yet observed by the analysts; the record treats that as an attribute to declare. [authoring judgment]

## 4. Necessary conditions
- Hypotheses or questions, design and analysis plan stated.
- A time stamp from a party other than the authors (a registry) that proves the record predates outcome data.
- Immutability: later changes are new versions, with the original preserved. Remove immutability and the time stamp proves nothing.

## 5. Required attributes
- `registry` and `registration_id`, `timestamp`, `versions[]` with dates and reasons, `hypotheses[]`, `design_summary`, `primary_outcomes[]`, `secondary_outcomes[]`, `analysis_plan` (or link), `data_status_at_registration` (not collected, collected not observed, observed), `protocol_ref`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- derived from (BCSOR:101) BCSO:0840 Study protocol.
- is about (BCSOR:103) BCSO:0842 Testable prediction.
- has member (BCSOR:118) BCSO:0024 Outcome specification.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- precedes (BCSOR:044) BCSO:0821 Falsification test.
- inhibits (BCSOR:111) BCSO:0371 Dissemination bias.

## 7. Domain profile bindings
Not warranted: registrations are identified by registry numbers (NCT, ISRCTN, CRD) rather than by a terminology code for the class.

## 8. Physiological exemplar
Not a physiological entity. Clinical case: among large NHLBI-funded trials of drugs and dietary supplements for cardiovascular outcomes, the share reporting benefit on the primary outcome fell from 17 of 30 (57 percent) published before 2000 to 2 of 25 (8 percent) after; the authors associated the change with prospective registration of primary outcomes on ClinicalTrials.gov from 2000 [S3, high]. ICMJE journals later made registration before enrolment a condition of publication for trials starting from July 2005 [S4, high].

## 9. Failure and pathophysiology
Failures: retrospective registration (after enrolment began); vague registered outcomes ("cardiovascular events") that permit later choice; registered and published outcomes that differ without explanation [S5, high]; undated or overwritten versions; hypothesizing after results are known (HARKing) presented as a priori [S6, high].

## 10. Observables and measurement
Registration date versus first enrolment date; specificity of registered outcomes (measure, metric, time point); agreement between registered and reported outcomes; version history [S5, high]. In psychology, 96 percent of standard reports versus 44 percent of Registered Reports supported their first hypothesis [S7, moderate].

## 11. Temporal behaviour
Made once before outcome data are observed; amended by dated versions; consulted at publication, review and synthesis, indefinitely. [authoring judgment]

## 12. Clinical reasoning use
Question: was this result predicted before the data were seen, or found after? The error from ignoring it is treating an exploratory or switched finding as a confirmatory test [S2, high].

## 13. Intervention and pharmacological evidence
ICMJE journals require registration of clinical trials before enrolment as a condition of publication [Evidence: expert consensus] [S4, high]. The decline in positive results after mandatory prospective registration is observational evidence that registration reduces selective reporting [Evidence: observational] [S3, high].

## 14. Non-biological realization
Commit-before-evaluate: hashing an evaluation plan (datasets, metrics, thresholds, analyses) into a time-stamped commit before the test set is touched, so later claims can be checked against it and test-set overfitting is detectable. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Record R = ⟨content C (hypotheses, design, outcomes, analysis), τ_R, hash h(C)⟩ in an append-only registry. A result r is confirmatory with respect to R if its hypothesis, outcome and analysis ∈ C and τ_R < τ_data_observed. Deviation set Δ(r, R) = elements of r not in C. [authoring judgment]

## 16. Parameters and ranges
- large NHLBI trials reporting benefit, before 2000 | p_benefit_pre2000 | 0.57 | proportion | [S3, high]
- large NHLBI trials reporting benefit, after 2000 | p_benefit_post2000 | 0.08 | proportion | [S3, high]
- trials with at least one primary outcome changed, introduced or omitted | p_outcome_switch | 0.62 | proportion | [S5, high]

## 17. Computational realization
A `Preregistration` entry in an append-only store (RT06 event-sourced state store) with content hash and external time stamp. RT05 (semantic validator) refuses a confirmatory label on a result whose hypothesis or primary outcome is not in a registration dated before outcome data; RT12 (provenance and replay) diffs reported against registered items. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Preregistration in its source basis; its role in P006 freshness and provenance checks passes through the evidence items it supports.

## 19. Executable check
`check_prereg(result, R)` requires registry id, time stamp and content hash. It refuses a registration dated after first enrolment or after outcome data were available, refuses a modified registration whose earlier version is not preserved, and refuses to mark a result confirmatory when its outcome is absent from the registration.

## 20. Falsifier
If preregistered and non-preregistered studies in the same field showed the same rate of positive results and the same replication rate, preregistration would not be reducing selective reporting or hindsight bias.

## 21. Competency questions
- Was this study registered before outcome data were observed?
- Do the reported primary outcomes match the registered ones?
- Which analyses are deviations from the registration?

## 22. Axiom bindings
- A13 Provenance requirement: the external time stamp is the provenance that gives the record its force.
- A26 Audit reconstructability: what was planned can be reconstructed against what was done.
- A30 Counterexample obligation: registered predictions state in advance what would count against the hypothesis.
- A35 Version provenance: each registration version is identified and preserved.
- A40 Falsifiability: a prediction fixed before data is a test capable of failing.

## 23. Source register
- S1: Nosek BA, Ebersole CR, DeHaven AC, Mellor DT, 2018, The preregistration revolution, Proceedings of the National Academy of Sciences 115(11):2600 to 2606.
- S2: Chan AW et al., 2013, SPIRIT 2013 statement: defining standard protocol items for clinical trials, Annals of Internal Medicine 158(3):200 to 207.
- S3: Kaplan RM, Irvin VL, 2015, Likelihood of null effects of large NHLBI clinical trials has increased over time, PLoS ONE 10(8):e0132382.
- S4: De Angelis C et al., 2004, Clinical trial registration: a statement from the International Committee of Medical Journal Editors, New England Journal of Medicine 351(12):1250 to 1251.
- S5: Chan AW, Hróbjartsson A, Haahr MT, Gøtzsche PC, Altman DG, 2004, Empirical evidence for selective reporting of outcomes in randomized trials: comparison of protocols to published articles, JAMA 291(20):2457 to 2465.
- S6: Kerr NL, 1998, HARKing: hypothesizing after the results are known, Personality and Social Psychology Review 2(3):196 to 217.
- S7: Scheel AM, Schijen MRMJ, Lakens D, 2021, An excess of positive results: comparing the standard psychology literature with Registered Reports, Advances in Methods and Practices in Psychological Science 4(2); pages to confirm.

## 24. Known gaps and limitations
Release finding: definition and parent fit. "Before outcome data are observed" is ambiguous for secondary analyses of existing data; the record adds a data-status attribute. Study protocol BCSO:0840 and Testable prediction BCSO:0842 asked for "recorded in BCSO:0848" (BCSOR:060); its range is documentation or audit record, which fits, but only from their side. Falsification test BCSO:0821 asked for "requires precondition BCSO:0848"; this record uses precedes. BCSOR:111 inhibits BCSO:0371 strains the range (Dissemination bias is a quality). Wanted relation: "registered as / registration of" between a study and its registration. Sources cited from knowledge, not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
