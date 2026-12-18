---
id: BCSO:0840
label: Study protocol
module: M27
parent: Plan specification
constraints: A13, A25, A26, A35, A49
predicates: none
links:
  - BCSOR:103 BCSO:0817 | is about: the study whose objectives, design and conduct it prescribes
  - BCSOR:101 BCSO:0838 | derived from: the objectives restate the research question the study must answer
  - BCSOR:001 BCSO:0839 | has part: the study design section (selection, allocation, comparison, follow-up, analysis)
  - BCSOR:118 BCSO:0024 | has member: the primary and secondary endpoints as outcome specifications
  - BCSOR:118 BCSO:0482 | has member: the estimands that the statistical analysis plan targets
  - BCSOR:118 BCSO:0153 | has member: stopping rules and interim-analysis boundaries among the conduct rules
  - BCSOR:053 BCSO:0174 | authorized by: research ethics committee and regulatory approval before enrolment
  - BCSOR:031 BCSO:0109 | has provenance: version history, dated amendments and registration record
---
# BCSO:0840 Study protocol

## 1. Identity
ID BCSO:0840, label Study protocol, module M27 Knowledge Generation & Learning Systems, release parent Plan specification (RC-3.0 draft, Tier 2).
Definition: "A plan specification describing a study's objectives, eligibility, design, interventions, endpoints, analysis plan and conduct rules."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A plan specification (an information content entity with prescriptive content) realized by the conduct of a study. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: the PROPPR trial protocol with its co-primary endpoints of 24-hour and 30-day mortality; a cohort study protocol registered before data extraction; a systematic review protocol registered in PROSPERO; an evaluation specification for a model benchmark.
- Study design BCSO:0839: one part of the protocol.
- Study BCSO:0817: the process the protocol prescribes.
- Intervention protocol BCSO:0418 and care protocols: prescribe care for patients, not inquiry. A trial protocol contains an intervention protocol for its arms.
- Monitoring plan BCSO:0406: plans monitoring of one patient's treatment.
- Change control plan BCSO:0449: governs modifications of a deployed system, not a study.
- Preregistration BCSO:0848 (Tier 3): a time-stamped immutable record of hypotheses, design and analysis plan; registration records key protocol content but is not the full protocol.

## 4. Necessary conditions
- Objectives tied to a research question.
- Eligibility, design, interventions or exposures, endpoints and analysis plan.
- Conduct rules (consent, data management, safety reporting, stopping).
- A version fixed before the data it governs are analysed. Remove prespecification and it is a report, not a protocol.

## 5. Required attributes
- `protocol_id`, `version` and `date`, `registration_id`, `objectives`, `question_ref`, `eligibility`, `design_ref`, `interventions`, `endpoints` (primary, secondary), `estimands[]`, `sample_size` and justification, `statistical_analysis_plan` (with version), `interim_analyses` and `stopping_rules`, `consent_procedure`, `safety_reporting`, `data_management`, `approvals[]`, `amendments[]` with dates and reasons, `sponsor`, `reporting_standard` (SPIRIT).

## 6. Connections
- is_a Plan specification (release parent, upper level).
- is about (BCSOR:103) BCSO:0817 Study.
- derived from (BCSOR:101) BCSO:0838 Research question.
- has part (BCSOR:001) BCSO:0839 Study design.
- has member (BCSOR:118) BCSO:0024 Outcome specification.
- has member (BCSOR:118) BCSO:0482 Estimand.
- has member (BCSOR:118) BCSO:0153 Stopping rule.
- authorized by (BCSOR:053) BCSO:0174 Authority.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.

## 7. Domain profile bindings
Not warranted: protocols are identified by sponsor and registry numbers and structured by the SPIRIT checklist, not by a terminology code for the class.

## 8. Physiological exemplar
PROPPR randomized patients with severe trauma and predicted massive transfusion at 12 North American level I trauma centres to plasma, platelets and red cells in a 1:1:1 or 1:1:2 ratio; the protocol fixed co-primary endpoints of 24-hour and 30-day all-cause mortality, and neither differed significantly between arms (30-day mortality 22.4 percent vs 26.1 percent) [S2, high]. Because the endpoints were prespecified, the lower rate of death from exsanguination at 24 hours in the 1:1:1 arm is reported as a secondary finding, not as the primary answer. [authoring judgment]

## 9. Failure and pathophysiology
Protocols fail when they are incomplete (SPIRIT was written because many protocols omitted key items), when they are not registered or not public, when primary outcomes are switched between protocol and publication, and when amendments are undated or made after unblinding [S1, high] [S3, high]. Comparison of protocols with publications found that 62 percent of trials had at least one primary outcome changed, introduced or omitted [S3, high].

## 10. Observables and measurement
Completeness against the SPIRIT checklist [S1, high]; registration before enrolment of the first participant, as required by ICMJE journals since 2005 [S4, high]; agreement between registered, protocol and reported outcomes; amendment log. [authoring judgment]

## 11. Temporal behaviour
Written and approved before enrolment, versioned through amendments during conduct, and closed when the statistical analysis plan is locked before unblinding. [authoring judgment]

## 12. Clinical reasoning use
Question: was this result the one the study set out to measure, analysed the way it was planned? The error from ignoring the class is accepting a highlighted outcome that was switched or chosen after the data were seen [S3, high].

## 13. Intervention and pharmacological evidence
Not warranted: a protocol prescribes how a study is run and is not acted on by drugs or interventions; it contains intervention protocols, whose content belongs to the interventions themselves.

## 14. Non-biological realization
An experiment configuration or evaluation specification committed before a run: datasets and splits, metrics, baselines, seeds, stopping criteria and analysis, versioned in source control. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Protocol Π_v = ⟨objectives, eligibility E, design D, interventions I, endpoints O = (O_primary, O_secondary), estimands θ, analysis plan A, conduct rules R, timestamp τ_v⟩, with versions v ordered by τ and amendment reasons. Confirmatory status of a result r requires A and O_primary to be in a version with τ_v < τ_unblind. [authoring judgment]

## 16. Parameters and ranges
- trials with at least one primary outcome changed, introduced or omitted | p_outcome_switch | 0.62 | proportion | [S3, high]
- PROPPR 30-day mortality, 1:1:1 vs 1:1:2 | m30_PROPPR | 0.224 vs 0.261 | proportion | [S2, high]
- SPIRIT 2013 checklist items | n_SPIRIT | 33 | items | [S1, high]

## 17. Computational realization
A versioned `Protocol` document in RT06 (event-sourced state store) with hash-stamped versions and an amendment log. RT05 (semantic validator) refuses results labelled confirmatory whose endpoint or analysis is not in a protocol version dated before unblinding; RT12 replays analyses against the locked plan; RT09 (assurance kernel) refuses enrolment events before approval is recorded (A25). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0840 in its source basis; protocol versions are among the versions P014 must resolve for audit, but they enter through the audit trail, not directly.

## 19. Executable check
`validate_protocol(p)` requires objectives, eligibility, design, interventions, primary endpoint, analysis plan, approvals and version date. It refuses an enrolment record dated before approval, refuses a confirmatory result whose primary endpoint differs from the registered one without a dated amendment made before unblinding, and refuses an amendment with no reason.

## 20. Falsifier
If studies conducted without prespecified protocols produced results that replicated as often and showed no more selective outcome reporting than protocolled studies, the protocol's role as an epistemic safeguard would be unsupported.

## 21. Competency questions
- Which protocol version governed this analysis, and was it fixed before unblinding?
- Were the reported primary outcomes the registered ones?
- Who approved the protocol and its amendments?

## 22. Axiom bindings
- A13 Provenance requirement: protocol versions and amendments are traceable.
- A25 Authority before mutation: no enrolment or amendment takes effect before approval.
- A26 Audit reconstructability: the conduct of the study can be reconstructed against the protocol.
- A35 Version provenance: each protocol version is identified and dated.
- A49 Estimand declaration: the protocol declares its estimands.

## 23. Source register
- S1: Chan AW et al., 2013, SPIRIT 2013 statement: defining standard protocol items for clinical trials, Annals of Internal Medicine 158(3):200 to 207.
- S2: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5):471 to 482.
- S3: Chan AW, Hróbjartsson A, Haahr MT, Gøtzsche PC, Altman DG, 2004, Empirical evidence for selective reporting of outcomes in randomized trials: comparison of protocols to published articles, JAMA 291(20):2457 to 2465.
- S4: De Angelis C et al., 2004, Clinical trial registration: a statement from the International Committee of Medical Journal Editors, New England Journal of Medicine 351(12):1250 to 1251.

## 24. Known gaps and limitations
Release finding: definition and parent fit. Preregistration BCSO:0848 is Tier 3 (wanted link: BCSOR:060 recorded in BCSO:0848, Tier 3); Endpoint hierarchy BCSO:0845 is Tier 3 (wanted link: BCSOR:001 has part BCSO:0845, Tier 3). BCSOR:118 has member is used for list-like protocol contents; BCSOR:001 has part is used for the design section. Approval under exception from informed consent (as in emergency trials such as PROPPR) is a conduct rule with no class.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
