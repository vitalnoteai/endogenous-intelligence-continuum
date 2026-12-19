---
id: BCSO:0801
label: Surveillance
module: M26
parent: BCSO:0014
constraints: A12, A13, A26, A42, A45
predicates: none
links:
  - BCSOR:002 BCSO:0236 | has process: repeated, systematic observation acts collect case and event data
  - BCSOR:002 BCSO:0363 | has process: analysis and interpretation turn collected records into findings about trends and clusters
  - BCSOR:060 BCSO:0474 | surveillance data are recorded in datasets with declared case definitions, population and provenance
  - BCSOR:014 BCSO:0792 | surveillance feeds back to population-level control measures, closing the loop to action
  - BCSOR:094 BCSO:0276 | surveillance findings hold at population scale and do not diagnose individuals
  - BCSOR:103 BCSO:0777 | is about: surveillance is about the health events of a declared population
---
# BCSO:0801 Surveillance

## 1. Identity
ID BCSO:0801, label Surveillance, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0014 Process. Tier 2.
Definition (RC-3.0 additions): "The ongoing systematic collection, analysis, interpretation and dissemination of data on a population's health events, linked to action."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process: a continuing loop of collection, analysis, interpretation and dissemination, defined by its link to action. Parent Process fits; it is a population-level monitoring loop, distinct from a single observation act. [authoring judgment]

## 3. Scope and distinctions
An instance names the population, the health events and case definitions, data sources, analysis and thresholds, recipients, and the actions it informs. Examples: notifiable disease surveillance; a national trauma registry monitoring injury outcomes; pharmacovigilance of a marketed drug.
- Observation act BCSO:0236: a single act; surveillance is the ongoing system of many acts plus analysis and action.
- Monitoring plan BCSO:0406 and patient monitoring: track one patient's response; surveillance tracks population events.
- Screening BCSO:0797: classifies individuals for their own follow-up.
- Evidence surveillance BCSO:0819 and Post-deployment surveillance BCSO:0834 (Tier 2 subclasses in M27): surveillance of evidence and of interventions after release.
- Research study BCSO:0817: time-limited and question-driven; surveillance is continuing and action-driven.

## 4. Necessary conditions
- Ongoing and systematic: one survey is not surveillance.
- Data on health events of a declared population.
- Analysis and dissemination to those who can act. Data collection with no route to action is not surveillance under this definition.

## 5. Required attributes
- `population_ref`, `events[]` with case definitions, `data_sources[]`, `reporting_delay`, `analysis_method` and thresholds, `recipients[]`, `linked_actions[]`, `evaluation` (sensitivity, PPV, timeliness, representativeness, completeness), `version`, `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process (RC-3.0 parent).
- has process (BCSOR:002) BCSO:0236 Observation act: each case notification or registry entry.
- has process (BCSOR:002) BCSO:0363 Interpretation act: weekly analysis showing incidence above baseline.
- recorded in (BCSOR:060) BCSO:0474 Dataset: the notifiable disease database or trauma registry.
- feeds back to (BCSOR:014) BCSO:0792 Population-level intervention: a vaccination campaign or a safety communication.
- valid at scale (BCSOR:094) BCSO:0276 Scale: population.
- is about (BCSOR:103) BCSO:0777 Population: residents of a region, or all patients exposed to a drug.

## 7. Domain profile bindings
Not warranted: surveillance systems are described by programme, not by a clinical code; individual notifications use condition codes, but the surveillance process itself has no clean terminology match.

## 8. Physiological exemplar
A trauma registry such as the TraumaRegister DGU continuously collects injury, physiology (heart rate, blood pressure, shock index), treatment and outcome data across hospitals; analysis of these data yields quality indicators and the shock index transfusion classes used in the haemorrhage exemplar [S5, moderate]. Its use for benchmarking and quality improvement is the link to action. [authoring judgment]

## 9. Failure and pathophysiology
Failures: under-reporting and reporting delay, changing case definitions or testing intensity that produce artefactual trends, unrepresentative data sources, and data collected without being analysed or acted on [S1, high] [S2, high]. Reasoning failure: reading surveillance counts as true incidence without accounting for ascertainment. [authoring judgment]

## 10. Observables and measurement
System attributes evaluated by CDC guidelines: simplicity, flexibility, data quality, acceptability, sensitivity, positive predictive value, representativeness, timeliness and stability [S2, high]. Outputs: counts, rates, trends and clusters with thresholds.

## 11. Temporal behaviour
Continuous, with reporting cycles (daily, weekly); timeliness is the delay from event to action. Under the International Health Regulations, a State Party notifies WHO within 24 hours of assessing an event that may constitute a public health emergency of international concern [S3, high].

## 12. Clinical reasoning use
Question: is the frequency of this event in this population changing, and does it require action? Ignoring the class leaves outbreaks, drug harms and quality failures undetected until they are large, or treats a single report as a trend [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Surveillance is the basis of public health action: detection of outbreaks, targeting of vaccination and evaluation of control measures [Evidence: expert consensus] [S1, high]. Post-marketing pharmacovigilance detects adverse drug reactions too rare for pre-approval trials [Evidence: expert consensus] [S2, moderate].

## 14. Non-biological realization
Continuous fleet telemetry with anomaly detection that feeds incident response: error rates and latencies collected across deployed instances, analysed against baselines, with alerts routed to the on-call team and change freezes as the action. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A loop over time windows k: collect counts y_k (with reporting delay d), estimate expected baseline μ_k (for example from previous years, seasonal model), compute exceedance z_k = (y_k − μ_k) / σ_k or a cumulative sum S_k = max(0, S_(k−1) + y_k − μ_k − δ), and signal when z_k or S_k exceeds threshold h; the signal is disseminated to a declared action owner.

## 16. Parameters and ranges
- IHR notification deadline after assessing a potential PHEIC | t_IHR_notify | 24 | hours | [S3, high]
- exceedance score for a surveillance window | z_k | (y_k − μ_k) / σ_k | dimensionless | [S4, moderate]

## 17. Computational realization
A `SurveillanceSystem` with event definitions, sources, analysis, thresholds and recipients. RT11 (monitor) runs the collection and exceedance loop; RT06 (event-sourced state store) keeps the time series with provenance (A13); RT05 (semantic validator) refuses a series whose case definition changed without a version mark; RT09 (assurance kernel) routes signals to their action owners. [authoring judgment]

## 18. Predicate roles
No predicate names Surveillance. Its signals are evidence assessed by P006 EvidenceSufficient before action, and a signal of harm from an intervention can trigger P017 ReassessmentRequired for that intervention [S6, high]. [authoring judgment]

## 19. Executable check
`validate_surveillance(x)` refuses a system with no case definition, population or linked action, refuses a trend computed across a case-definition change without adjustment or a version break, and reports missing reporting periods as missing, not as zero (A12).

## 20. Falsifier
If populations covered by functioning surveillance detected outbreaks or harms no earlier and acted no differently than populations without it, the class's "linked to action" claim would fail.

## 21. Competency questions
- Is the count of this event in this population above its expected baseline?
- Has the case definition or reporting changed in the period?
- Who receives the signal and which action does it trigger?

## 22. Axiom bindings
- A12 Uncertainty explicitness: missing reports are not zero cases.
- A13 Provenance requirement: each record keeps source, time and transformation.
- A26 Audit reconstructability: signals and actions taken are reconstructable.
- A42 Measurement determinacy: counts and rates declare denominator, unit and period.
- A45 Reference contextuality: baselines name the population and period they come from.

## 23. Source register
- S1: Thacker SB and Berkelman RL, 1988, Public health surveillance in the United States, Epidemiologic Reviews 10:164 to 190.
- S2: German RR et al., 2001, Updated guidelines for evaluating public health surveillance systems: recommendations from the Guidelines Working Group, MMWR Recommendations and Reports 50(RR-13):1 to 35.
- S3: World Health Organization, 2005, International Health Regulations (2005), 3rd edition 2016, Article 6 (notification).
- S4: Farrington CP, Andrews NJ, Beale AD and Catchpole MA, 1996, A statistical algorithm for the early detection of outbreaks of infectious disease, Journal of the Royal Statistical Society Series A 159(3):547 to 563.
- S5: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S6: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006, P017.

## 24. Known gaps and limitations
Release finding: the definition restricts surveillance to "health events", while its M27 subclasses (Evidence surveillance BCSO:0819, Post-deployment surveillance BCSO:0834) monitor evidence and intervention performance; the parent definition should read "events of interest" or the subclasses strain it. Feeds back to (BCSOR:014) is declared for regulatory entities; the target here is an intervention. Wanted link: BCSOR:105 BCSO:0808 Outbreak, Tier 3 (surveillance detects outbreaks, which trigger response). Wished relation: "detects / detected by" (monitoring process to the event or signal it finds). The exceedance formula is a generic form; Farrington's method (S4) uses a quasi-Poisson regression baseline, not this exact z-score.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
