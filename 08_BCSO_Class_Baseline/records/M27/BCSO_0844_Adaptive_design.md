---
id: BCSO:0844
label: Adaptive design
module: M27
parent: BCSO:0839
constraints: A12, A13, A26, A35, A60
predicates: none
links:
  - BCSOR:001 BCSO:0840 | part of: the adaptive design, with its adaptation rules and simulation report, is a section of the study protocol
  - BCSOR:103 BCSO:0820 | is about: adaptations change allocation, sample size, arms or population in an experimental study
  - BCSOR:118 BCSO:0484 | has member: randomization, which in a response-adaptive design changes its allocation ratio as data accrue
  - BCSOR:118 BCSO:0273 | has member: the prespecified adaptation rules that map interim data to a modification
  - BCSOR:118 BCSO:0153 | has member: interim stopping rules for efficacy, harm or futility
  - BCSOR:118 BCSO:0490 | has member: interim futility assessments that can drop an arm or stop the study
  - BCSOR:117 BCSO:0489 | has quality: response-adaptive allocation trades information gain against assigning more units to the arm currently estimated best
---
# BCSO:0844 Adaptive design

## 1. Identity
ID BCSO:0844, label Adaptive design, module M27 Knowledge Generation & Learning Systems, release parent BCSO:0839 Study design (RC-3.0 draft, Tier 3).
Definition: "A study design permitting prespecified modifications (allocation, sample size, arms, population) based on accumulating data while controlling error rates."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a study design whose specification contains decision rules that are executed during the study. Parent Study design fits; adaptivity is a property of the plan, not of the conduct. [authoring judgment]

## 3. Scope and distinctions
Instances: group-sequential designs with early stopping; sample-size re-estimation; response-adaptive randomization; adaptive enrichment (restricting enrolment to a responsive subpopulation); multi-arm multi-stage designs that drop arms; adaptive platform trials such as REMAP-CAP, which add and drop interventions under a master protocol [S1, high] [S2, high] [S4, moderate].
- Study design BCSO:0839: the parent; a fixed design specifies everything before enrolment and changes only by amendment.
- Protocol amendment: an unplanned change made in response to data is not an adaptive design; the definition requires prespecification [S1, high].
- Stopping rule BCSO:0153: one kind of adaptation rule; a design with only a safety stopping rule is not usually called adaptive. [authoring judgment]
- Single-unit trial design BCSO:0850: also sequential, but the unit is one individual; adaptive designs adapt across a population of units.
- Exploration-exploitation balance BCSO:0489: a quality the allocation rule has, not the design itself.

## 4. Necessary conditions
- One or more interim analyses of accumulating data.
- Modification rules fixed before the data that trigger them are seen. Remove prespecification and the change is a post hoc amendment.
- An analysis that controls the error rates (type I error, or the Bayesian operating characteristics shown by simulation) given the adaptations [S1, high].

## 5. Required attributes
- `adaptation_types[]` (allocation, sample size, arms, population, stopping), `interim_schedule` (by information fraction or calendar), `adaptation_rules[]`, `decision_criteria` (boundaries or posterior-probability triggers), `error_control` (alpha spending, closed testing, simulation), `operating_characteristics` (type I error, power, expected sample size under scenarios), `simulation_report_ref`, `data_monitoring_committee`, `firewall` (who sees interim results), `reporting_standard` (ACE).

## 6. Connections
- is_a BCSO:0839 Study design (release parent).
- part of (BCSOR:001) BCSO:0840 Study protocol.
- is about (BCSOR:103) BCSO:0820 Experimental study.
- has member (BCSOR:118) BCSO:0484 Randomization.
- has member (BCSOR:118) BCSO:0273 Decision rule: the adaptation rules.
- has member (BCSOR:118) BCSO:0153 Stopping rule.
- has member (BCSOR:118) BCSO:0490 Futility assessment.
- has quality (BCSOR:117) BCSO:0489 Exploration-exploitation balance.

## 7. Domain profile bindings
Not warranted: adaptive designs are described by regulatory guidance and the ACE reporting extension, not identified by a terminology code for the class.

## 8. Physiological exemplar
REMAP-CAP, an adaptive platform trial in community-acquired pneumonia and COVID-19, randomized critically ill patients within domains (for example immune modulation), used response-adaptive randomization and Bayesian analysis, and stopped arms when prespecified posterior-probability triggers were met; interleukin-6 receptor antagonists were declared effective on organ-support-free days and survival [S4, moderate]. For the shock case, an adaptive design could compare vasopressor strategies with a futility stop, but a design that adapts on short-term haemodynamic response (MAP reached) rather than on the outcome specification risks adapting toward the proxy. [authoring judgment]

## 9. Failure and pathophysiology
Failures: unplanned adaptations presented as planned; leakage of interim results to investigators, which can change enrolment or assessment; inflated type I error when repeated looks are not accounted for; time trends combined with response-adaptive allocation, which bias comparisons with non-concurrent controls; operating characteristics never simulated [S1, high] [S2, high]. Reporting often omits the adaptation rules and what was changed [S3, high].

## 10. Observables and measurement
Operating characteristics by simulation (type I error, power, expected sample size), the interim schedule and decisions taken, allocation proportions over time, and adherence to the prespecified rules; reported under the ACE extension to CONSORT [S1, high] [S3, high].

## 11. Temporal behaviour
Decisions happen at interim analyses spaced by information fraction or calendar time; outcome delay limits how quickly adaptation can respond, since only patients with completed outcomes inform the update [S2, high]. Platform trials may run for years with arms entering and leaving. [authoring judgment]

## 12. Clinical reasoning use
Question: did this study change course on its own data, and if so, under rules fixed in advance and with error control? The error from ignoring the class is reading an arm dropped or a sample size increased as an unplanned decision, or reading a non-concurrent comparison as randomized [S1, high].

## 13. Intervention and pharmacological evidence
Regulatory guidance accepts adaptive designs for confirmatory trials when adaptations are prespecified, type I error is controlled and interim information is confined to a firewall [Evidence: guideline] [S1, high]. Platform trials such as REMAP-CAP have produced practice-changing randomized evidence for critical-care therapies [Evidence: RCT] [S4, moderate].

## 14. Non-biological realization
Sequential experimentation in software: multi-armed bandit allocation (for example Thompson sampling, which draws allocation in proportion to the posterior probability that each arm is best [S5, high]) and A/B tests with sequential stopping boundaries, with error control by alpha spending or always-valid inference. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Design D = ⟨fixed elements, interim times t_1 < … < t_K, adaptation rule g_k: data_{≤t_k} → modification m_k ∈ M, final test φ⟩ with operating characteristics P_H0(reject) ≤ α under the declared null scenarios, computed analytically (alpha spending α(t)) or by simulation [S1, high]. Response-adaptive allocation: π_{k+1}(arm j) = f(P(arm j best | data_{≤t_k})) [S5, high].

## 16. Parameters and ranges
- conventional two-sided type I error for confirmatory trials | alpha_conf | 0.05 | probability | [S6, high]
- REMAP-CAP superiority trigger | P_sup_REMAPCAP | above 0.99 | posterior probability | [S4, moderate]
- interim analyses | K_interim | design-specific | count | [authoring judgment]

## 17. Computational realization
An `AdaptiveDesign` object nested in a versioned protocol: interim schedule, rules as executable functions, error-control method and a simulation report pinned by hash. RT05 (semantic validator) refuses an adaptation whose rule is not in a protocol version dated before the triggering data were unblinded; RT06 (event-sourced state store) records each interim decision; RT12 (provenance and replay) replays interim decisions from the frozen data cut. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Adaptive design in its source basis; its interim decisions are decision records audited through P013 and P014 like any other, not arguments of a predicate.

## 19. Executable check
`validate_adaptive_design(d)` requires an interim schedule, each adaptation rule, an error-control method and operating characteristics. It refuses an adaptation not traceable to a prespecified rule, refuses a design with response-adaptive allocation but no simulated type I error, and refuses a comparison with non-concurrent controls labelled randomized.

## 20. Falsifier
If adaptive designs with prespecified rules and simulated error control produced false-positive confirmatory findings substantially more often than their stated type I error in later replication, the claim that they control error rates would be wrong.

## 21. Competency questions
- Which modifications did the design allow, and were they prespecified?
- How was the type I error controlled across interim looks?
- Which arms or populations changed during the study, and when?

## 22. Axiom bindings
- A12 Uncertainty explicitness: interim estimates are uncertain and decisions on them state their operating characteristics.
- A13 Provenance requirement: each adaptation traces to the data cut and rule that produced it.
- A26 Audit reconstructability: interim decisions can be reconstructed after the trial.
- A35 Version provenance: the adaptation rules are a dated, versioned part of the protocol.
- A60 Executable validation: rules and error control are machine-testable by simulation.

## 23. Source register
- S1: US Food and Drug Administration, 2019, Adaptive Designs for Clinical Trials of Drugs and Biologics: Guidance for Industry (final, November 2019).
- S2: Pallmann P, Bedding AW, Choodari-Oskooei B et al., 2018, Adaptive designs in clinical trials: why use them, and how to run and report them, BMC Medicine 16:29.
- S3: Dimairo M, Pallmann P, Wason J et al., 2020, The Adaptive designs CONSORT Extension (ACE) statement, BMJ 369:m115.
- S4: REMAP-CAP Investigators, 2021, Interleukin-6 receptor antagonists in critically ill patients with Covid-19, New England Journal of Medicine 384(16):1491 to 1502; trigger threshold to confirm in the trial protocol.
- S5: Thompson WR, 1933, On the likelihood that one unknown probability exceeds another in view of the evidence of two samples, Biometrika 25(3/4):285 to 294.
- S6: International Council for Harmonisation, 1998, E9 Statistical Principles for Clinical Trials.

## 24. Known gaps and limitations
Release finding: definition and parent fit. The definition requires "controlling error rates", which is a frequentist framing; Bayesian adaptive designs control operating characteristics by simulation, which the record treats as satisfying it. No relation says a design or analysis "controls" a quality such as Multiplicity BCSO:0365 (wanted relation: "controls / controlled by"). Adaptive platform designs have no class (the why_needed column calls Adaptive design their parent). BCSOR:117 has quality to BCSO:0489, defined as a quality of a decision policy, is a stretch: strictly the allocation rule bears it. Sources cited from knowledge, not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
