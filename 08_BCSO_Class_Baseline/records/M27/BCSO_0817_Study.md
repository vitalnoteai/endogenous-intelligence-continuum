---
id: BCSO:0817
label: Study
module: M27
parent: Planned process
constraints: A13, A26, A40, A49
predicates: none
links:
  - BCSOR:112 BCSO:0113 | tests: the study evaluates a hypothesis or answers a research question
  - BCSOR:001 BCSO:0236 | has part: the observation and measurement acts carried out under the protocol
  - BCSOR:075 BCSO:0474 | has result: the study dataset, with declared schema, population and provenance
  - BCSOR:075 BCSO:0262 | has result: the effect or accuracy estimates the analysis produces
  - BCSOR:053 BCSO:0174 | authorized by: ethics committee or institutional approval
  - BCSOR:059 BCSO:0179 | governed by: the regulations and good-practice policies the study must follow
---
# BCSO:0817 Study

## 1. Identity
ID BCSO:0817, label Study, module M27 Knowledge Generation & Learning Systems, release parent Planned process (RC-3.0 draft, Tier 1).
Definition: "A planned process of inquiry conducted under a protocol to generate evidence answering a research question."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A planned process: it realizes a protocol (a plan specification), has participants and parts (recruitment, measurement, analysis) and produces information artifacts (datasets, estimates, reports). Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: the CRASH-2 randomized trial of tranexamic acid; the Wong et al. retrospective cohort validating the Epic Sepsis Model; a diagnostic accuracy study of FAST; an A/B test of an alert design.
- Experimental study (BCSO:0820, Tier 2): the investigator assigns the intervention; a subkind.
- Model validation BCSO:0814: a study whose question is a model's performance.
- Diagnostic test BCSO:0119: evaluates one patient under a care protocol; a study answers a general question.
- Care episode BCSO:0185: care, not inquiry; data from care become study data only under a protocol (or a declared secondary-use plan).
- Evidence set BCSO:0101: what a study yields, not the study.

## 4. Necessary conditions
- A research question.
- A protocol fixed before results are known (design, population, measurements, analysis).
- Conduct that generates evidence. Without a protocol it is exploration, not a study in this sense.

## 5. Required attributes
- `study_id` and registry number, `question`, `design` (RCT, cohort, case-control, cross-sectional, diagnostic accuracy, validation), `protocol_ref` and version, `population` and setting, `interventions` or exposures, `outcomes` and horizon, `estimand` (A49), `sample_size` and rationale, `approvals`, `start` and `end`, `datasets[]`, `results[]`, `reporting_standard` (CONSORT, STROBE, STARD, TRIPOD), `status`.

## 6. Connections
- is_a Planned process (release parent, upper level).
- tests (BCSOR:112) BCSO:0113 Hypothesis.
- has part (BCSOR:001) BCSO:0236 Observation act.
- has result (BCSOR:075) BCSO:0474 Dataset.
- has result (BCSOR:075) BCSO:0262 Causal effect estimate.
- authorized by (BCSOR:053) BCSO:0174 Authority.
- governed by (BCSOR:059) BCSO:0179 Policy.
- Incoming: BCSO:0816 Safety signal is tested by it.

## 7. Domain profile bindings
Not warranted: studies are identified by trial-registry numbers and described by reporting checklists, not by a terminology code that matches this class cleanly.

## 8. Physiological exemplar
CRASH-2: a randomized, placebo-controlled trial in 274 hospitals in 40 countries that enrolled 20,211 adult trauma patients with, or at risk of, significant bleeding; tranexamic acid reduced all-cause 28-day mortality from 16.0 to 14.5 percent (relative risk 0.91, 95% CI 0.85 to 0.97) [S1, high]. Wong et al. is an observational validation study: retrospective cohort, 38,455 hospitalizations, prespecified sepsis definition, measures AUROC and threshold metrics [S2, high].

## 9. Failure and pathophysiology
Studies fail by bias (selection, confounding, measurement, attrition), by deviation from protocol, by selective outcome reporting, by underpowering, and by fraud; protocol registration and reporting guidelines exist to detect these [S3, high] [S4, high]. The retraction of fraudulent starch trials shows how a failed study propagates into practice. [authoring judgment]

## 10. Observables and measurement
Design features and conduct are reported per CONSORT for trials [S4, high], STROBE for observational studies [S5, high], STARD for diagnostic accuracy [S6, high]; protocol content per SPIRIT [S3, high]. Results are estimates with uncertainty (A49).

## 11. Temporal behaviour
Planning, registration, recruitment, follow-up to the outcome horizon, analysis, reporting. A trial like CRASH-2 ran for years (2005 to 2010) [S1, high]. Results age as practice and populations change. [authoring judgment]

## 12. Clinical reasoning use
Question: what study produced this evidence, with what design, population and protocol, and how much should it count? The error from ignoring the class is treating all evidence as equal regardless of design and conduct. [authoring judgment]

## 13. Intervention and pharmacological evidence
Tranexamic acid within 3 h of injury reduces death in bleeding trauma patients [Evidence: RCT] [S1, high]. Study design determines the evidence tag that later claims carry. [authoring judgment]

## 14. Non-biological realization
An experiment or evaluation campaign run by a learning system: a preregistered A/B test, an ablation study, or a benchmark evaluation with fixed protocol and analysis plan. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Study = ⟨Q, protocol Π (design, population, interventions, outcomes, estimand θ, analysis plan A), conduct C, data D, estimate θ̂ = A(D) with uncertainty⟩, with Π fixed before D is analysed. Evidence weight depends on design and risk of bias, not on θ̂ alone. [authoring judgment]

## 16. Parameters and ranges
- CRASH-2 participants randomized | n_CRASH2 | 20,211 | patients | [S1, high]
- CRASH-2 all-cause mortality, tranexamic acid vs placebo | m_CRASH2 | 0.145 vs 0.160 | proportion | [S1, high]
- Epic Sepsis Model validation hospitalizations | n_Wong | 38,455 | hospitalizations | [S2, high]

## 17. Computational realization
A `Study` record linking protocol version, registration, approvals, datasets and results, stored in RT06 (event-sourced state store). RT05 (semantic validator) refuses results without a protocol reference or estimand declaration; RT12 replays the analysis from pinned data and code; results become evidence items for P006 checks downstream. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0817 in its source basis; studies contribute to predicates only through the evidence items and claims they produce.

## 19. Executable check
`validate_study(s)` requires question, design, protocol version, population, outcomes and approvals. It refuses results dated before the protocol's analysis plan was fixed (unless labelled exploratory), refuses a causal estimate without a declared estimand (A49), and refuses a study record with no approval for human participants.

## 20. Falsifier
If evidence from unprotocolled analyses were found as reliable on replication as evidence from protocolled studies, the protocol condition in this definition would not be doing epistemic work.

## 21. Competency questions
- Which study produced this estimate, with what design and protocol?
- Was the analysis prespecified, and was the protocol followed?
- What population and outcomes does the study cover?

## 22. Axiom bindings
- A13 Provenance requirement: evidence from the study traces to protocol, data and analysis.
- A26 Audit reconstructability: conduct and analysis decisions are reconstructable.
- A40 Falsifiability: a study can show no benefit or harm.
- A49 Estimand declaration: causal results name estimand, population, contrast, outcome and horizon.

## 23. Source register
- S1: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.
- S2: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.
- S3: Chan AW et al., 2013, SPIRIT 2013 statement: defining standard protocol items for clinical trials, Annals of Internal Medicine 158(3):200 to 207.
- S4: Schulz KF, Altman DG and Moher D, 2010, CONSORT 2010 statement: updated guidelines for reporting parallel group randomised trials, BMJ 340:c332.
- S5: von Elm E et al., 2007, The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies, Lancet 370(9596):1453 to 1457.
- S6: Bossuyt PM et al., 2015, STARD 2015: an updated list of essential items for reporting diagnostic accuracy studies, BMJ 351:h5527.

## 24. Known gaps and limitations
Release finding: Experimental study BCSO:0820 is Tier 2 (wanted link: is_a child, Tier 2). The protocol has no in-scope class (Plan specification is upper level); it is an attribute. BCSOR:075 has result is defined for observation acts; a study is a larger planned process, so its use here is a slight stretch. No relation links a study to the knowledge claims it supports except via evidence items (BCSOR:029 from the evidence side).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
