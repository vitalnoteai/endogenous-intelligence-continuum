---
id: BCSO:0834
label: Post-deployment surveillance
module: M27
parent: BCSO:0801
constraints: A05, A13, A21, A29, A56
predicates: P017
links:
  - BCSOR:074 BCSO:0815 | observes: the discrimination and calibration of a deployed model, or the effectiveness of a released intervention, over time
  - BCSOR:074 BCSO:0435 | observes: adverse events occurring in routine use after release
  - BCSOR:074 BCSO:0811 | observes: input and outcome distributions, to detect dataset shift between development and deployment
  - BCSOR:075 BCSO:0816 | has result: safety signals that warrant verification
  - BCSOR:105 BCSO:0831 | triggers: a breach of a prespecified monitoring threshold starts model updating
  - BCSOR:014 BCSO:0813 | feeds back to: monitoring results return to the knowledge update that revises claims about the intervention
  - BCSOR:044 BCSO:0827 | follows: surveillance begins when knowledge implementation releases the intervention or model into routine use
  - BCSOR:059 BCSO:0179 | governed by: pharmacovigilance and post-market surveillance regulations and the deployer's monitoring policy
---
# BCSO:0834 Post-deployment surveillance

## 1. Identity
ID BCSO:0834, label Post-deployment surveillance, module M27 Knowledge Generation & Learning Systems, release parent BCSO:0801 Surveillance (RC-3.0 draft, Tier 2).
Definition: "A process systematically monitoring an intervention's effectiveness and harms after release into routine use."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A continuing process of observation and analysis, made of repeated observation acts and signal-detection analyses. Parent Surveillance fits; this class narrows it to an intervention after release. [authoring judgment]

## 3. Scope and distinctions
Instances: pharmacovigilance of a marketed drug (spontaneous reports, disproportionality analysis, registries); post-market surveillance of a medical device; monthly performance monitoring of a deployed sepsis or deterioration model; Phase IV safety studies; monitoring a new massive transfusion protocol after hospital-wide rollout.
- Surveillance BCSO:0801: the parent; disease surveillance watches a population's health, post-deployment surveillance watches an intervention.
- Evidence surveillance BCSO:0819 (Tier 2): monitors newly published evidence, not outcomes in routine use.
- Observational study BCSO:0832: a bounded inquiry answering a defined question; surveillance is continuing and generates signals that such studies then test.
- Monitoring plan BCSO:0406: the plan for monitoring one patient's treatment; this class monitors an intervention across its users.
- Safety signal BCSO:0816: a result of surveillance, not the process.
- Model validation BCSO:0814: a protocolled snapshot evaluation; surveillance is repeated or continuous after deployment.

## 4. Necessary conditions
- An intervention (drug, device, procedure, protocol or model) released into routine use.
- Systematic, prespecified collection and analysis of effectiveness or harm data from that use (remove systematic collection and it is anecdote).
- A route from findings to action (signal assessment, update, withdrawal).

## 5. Required attributes
- `intervention_ref` and version, `release_date`, `data_sources[]` (spontaneous reports, EHR, registry, model logs), `monitored_metrics[]` (calibration, discrimination, alert rate, adverse event rates, input distributions), `thresholds` and statistical method, `review_cadence`, `responsible_role`, `escalation_route`, `regulatory_basis`, `signals[]`, `period` (A02).

## 6. Connections
- is_a BCSO:0801 Surveillance (release parent).
- observes (BCSOR:074) BCSO:0815 Predictive performance.
- observes (BCSOR:074) BCSO:0435 Adverse event.
- observes (BCSOR:074) BCSO:0811 Dataset shift.
- has result (BCSOR:075) BCSO:0816 Safety signal.
- triggers (BCSOR:105) BCSO:0831 Model updating.
- feeds back to (BCSOR:014) BCSO:0813 Knowledge update.
- follows (BCSOR:044) BCSO:0827 Knowledge implementation.
- governed by (BCSOR:059) BCSO:0179 Policy.

## 7. Domain profile bindings
Not warranted: post-deployment surveillance is defined in regulations and guidance documents rather than by a terminology code that matches this class cleanly.

## 8. Physiological exemplar
Aprotinin, an antifibrinolytic used to reduce bleeding in cardiac surgery, was marketed for years before a large observational study associated it with renal failure, myocardial infarction and stroke [S1, high]; the BART randomized trial was then stopped early with higher mortality for aprotinin than for the lysine analogues (relative risk of death about 1.5) [S2, high], and its marketing was suspended. For models, independent evaluation of a widely deployed proprietary sepsis model found external AUROC 0.63, far below developer-reported values, a gap that routine post-deployment monitoring is meant to detect [S3, high].

## 9. Failure and pathophysiology
Surveillance fails by under-reporting (spontaneous systems capture a small fraction of events), by stimulated reporting and confounding by indication, by monitoring only discrimination while calibration drifts, by having thresholds but no one responsible for acting, and by feedback loops in which the model's own alerts change the outcomes it is monitored against [S4, high] [S5, high]. A silent failure, such as a changed laboratory assay or code mapping upstream, can shift model inputs without any alarm unless input distributions are monitored. [authoring judgment]

## 10. Observables and measurement
For drugs: spontaneous and stimulated reporting, active surveillance and comparative observational studies [S4, moderate]; disproportionality statistics such as the proportional reporting ratio are standard screening measures [authoring judgment]. For models: calibration-in-the-large and slope, AUROC, alert rate, positive predictive value, input-distribution statistics, outcome rate, compared against prespecified control limits [S5, high] [S6, moderate].

## 11. Temporal behaviour
Continuous or periodic (weekly to quarterly reviews) for the life of the intervention. Rare harms take years to appear (aprotinin was in use for over a decade before the signals were acted on) [S1, high] [authoring judgment]. Outcome labels for models arrive with delay, so performance monitoring lags behind deployment by at least the outcome horizon.

## 12. Clinical reasoning use
Question: is the intervention still working and still safe in the people now receiving it? The error from ignoring the class is assuming that pre-release evidence holds indefinitely, so a harmful drug or a drifted model stays in use [S2, high] [S3, high].

## 13. Intervention and pharmacological evidence
Pharmacovigilance planning for a new medicine, with a safety specification and plan for post-authorization study, is required under ICH E2E [Evidence: guideline] [S4, high]. Manufacturers of medical devices in the EU must run a post-market surveillance system proportionate to risk [Evidence: guideline] [S7, high]. Clinicians and deployers should expect AI performance to change with dataset shift and monitor for it [Evidence: expert consensus] [S5, high].

## 14. Non-biological realization
Production model monitoring for performance and harms: dashboards of input drift, prediction drift, delayed-label performance, fairness metrics and incident reports, with alerting and on-call responsibility. Mapping kind: identity/reuse for deployed ML models; functional for other engineered systems; TM1. [authoring judgment]

## 15. Mathematical representation
A monitoring process over time t: metrics m_k(t) computed on windows W_t of post-release data; alarm_k(t) = 1 if m_k(t) leaves control limits [L_k, U_k] (Shewhart, CUSUM or EWMA charts) [S6, moderate]; for adverse events, disproportionality statistic PRR = (a/(a+b)) / (c/(c+d)) from a 2x2 report table. [authoring judgment] Alarms produce signals; signals route to assessment. [authoring judgment]

## 16. Parameters and ranges
- BART relative risk of death, aprotinin vs lysine analogues | RR_BART | about 1.5 | ratio | [S2, high]
- Epic Sepsis Model external AUROC at independent evaluation | AUC_ext | 0.63 | dimensionless | [S3, high]
- disproportionality ratio for reports | PRR | form (a/(a+b))/(c/(c+d)) | ratio | [authoring judgment]

## 17. Computational realization
A `SurveillanceStream` per released intervention or model version with metrics, windows, control limits and owners. RT11 (monitor) computes metrics and raises alarms; RT05 (semantic validator) refuses a deployment record with no linked surveillance plan; RT07 (reasoning engine) turns alarms into candidate safety signals; P017 reopens reassessment of the intervention; RT06 (event-sourced state store) keeps the monitoring history. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired: an adverse-response signal or material new evidence from post-deployment surveillance is one of the conditions that reopen reassessment of an intervention. P017 does not name BCSO:0834 in its source basis; the binding is by role. [authoring judgment]

## 19. Executable check
`validate_surveillance(s)` requires an intervention version, data sources, metrics with thresholds, review cadence and a responsible role. It refuses a surveillance plan that monitors only discrimination for a model whose decisions depend on calibrated risk, refuses an alarm with no escalation route, and refuses to mark an intervention "monitored" when no data have been reviewed within the declared cadence.

## 20. Falsifier
If pre-release trials and validations reliably predicted effectiveness and harm in routine use, so that systematic post-release monitoring never changed practice, the class would add cost without epistemic value.

## 21. Competency questions
- Who monitors this deployed model or drug, on which metrics, and when were they last reviewed?
- Has any monitoring threshold been breached since release?
- Which signals has surveillance raised, and what action followed?

## 22. Axiom bindings
- A05 Action is not success: release of an intervention does not show that it works in routine use.
- A13 Provenance requirement: signals trace to the reports, data and analyses that raised them.
- A21 Adverse response monitoring: harms after release must be watched for.
- A29 Target-domain validation: performance in the deployment setting is checked there, not assumed.
- A56 Regime awareness: changes of population or practice can move a model out of its valid regime.

## 23. Source register
- S1: Mangano DT, Tudor IC, Dietzel C, 2006, The risk associated with aprotinin in cardiac surgery, New England Journal of Medicine 354(4):353 to 365.
- S2: Fergusson DA et al. (BART Investigators), 2008, A comparison of aprotinin and lysine analogues in high-risk cardiac surgery, New England Journal of Medicine 358(22):2319 to 2331.
- S3: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.
- S4: International Council for Harmonisation, 2004, ICH E2E Pharmacovigilance planning, step 4 guideline.
- S5: Finlayson SG et al., 2021, The clinician and dataset shift in artificial intelligence, New England Journal of Medicine 385(3):283 to 286.
- S6: Davis SE, Lasko TA, Chen G, Siew ED, Matheny ME, 2017, Calibration drift in regression and machine learning models for acute kidney injury, Journal of the American Medical Informatics Association 24(6):1052 to 1061; monitoring methods; page to confirm.
- S7: European Parliament and Council, 2017, Regulation (EU) 2017/745 on medical devices, Articles 83 to 86 (post-market surveillance).

## 24. Known gaps and limitations
Release finding: definition and parent fit. BCSOR:074 observes is defined for an observation act; surveillance is an aggregate of such acts, so the use is slightly stretched, and observing a process (dataset shift) rather than a property is a further stretch. No relation links a monitoring process to the intervention it monitors (wanted relation "monitors / monitored by"; Intervention BCSO:0133 is linked only in text). The proportional reporting ratio in fields 10, 15 and 16 is marked authoring judgment; a pharmacovigilance methods source should be added.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
