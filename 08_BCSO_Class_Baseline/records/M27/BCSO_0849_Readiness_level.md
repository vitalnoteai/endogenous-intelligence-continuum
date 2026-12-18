---
id: BCSO:0849
label: Readiness level
module: M27
parent: Information content entity
constraints: A13, A29, A59
predicates: none
links:
  - BCSOR:103 BCSO:0825 | is about: the invention whose maturity is graded
  - BCSOR:101 BCSO:0101 | derived from: the evidence set (demonstrations, tests, studies) assessed against the level criteria
  - BCSOR:080 BCSO:0243 | has scale: an ordinal scale with defined levels, such as TRL 1 to 9
  - BCSOR:031 BCSO:0109 | has provenance: who assessed it, when, against which version of the criteria
---
# BCSO:0849 Readiness level

## 1. Identity
ID BCSO:0849, label Readiness level, module M27 Knowledge Generation & Learning Systems, release parent Information content entity (RC-3.0 draft, Tier 3).
Definition: "An information content entity stating an ordinal maturity grade of an invention against defined evidence criteria (e.g., technology readiness level)."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: an assessment result on an ordinal scale. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: NASA technology readiness levels 1 (basic principles observed) to 9 (actual system proven in operational environment) [S1, high] [S2, high]; the GAO's TRL scale for technology readiness assessments [S3, high]; machine-learning TRLs adapted for ML systems [S4, moderate].
- Invention BCSO:0825: the thing graded.
- Stage-gate decision BCSO:0851: uses the level as one input; the level is not the decision.
- Phase BCSO:0229 of a development pipeline (for example clinical phase I to III): an activity stage; a readiness level states evidence attained, which may lag or lead the phase. [authoring judgment]
- Evidence quality BCSO:0102 and Recommendation strength BCSO:0836: grade the evidence or a recommendation; a readiness level grades the invention's maturity.
- Translation maturity (TM0 to TM5) and claim maturity (CM0 to CM5) in this ontology are readiness-level-like scales for mappings and claims. [authoring judgment]

## 4. Necessary conditions
- An invention as the subject.
- A defined ordinal scale with evidence criteria for each level.
- Evidence assessed against the criteria. Remove the criteria and the grade is an opinion.

## 5. Required attributes
- `invention_ref`, `scale` (TRL NASA, GAO, MLTRL, other) and version, `level`, `criteria_met[]` with evidence refs, `environment` (laboratory, relevant, operational), `assessor`, `date`, `independent_review` (yes or no).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0825 Invention.
- derived from (BCSOR:101) BCSO:0101 Evidence set.
- has scale (BCSOR:080) BCSO:0243 Measurement scale.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- Incoming: Stage-gate decision BCSO:0851 is derived from it.

## 7. Domain profile bindings
Aerospace and defence profile: NASA TRL definitions and GAO Technology Readiness Assessment Guide [S1, high] [S3, high]. Clinical profile: not warranted for a single code; drug development uses phases, not TRLs. [authoring judgment]

## 8. Physiological exemplar
Not a physiological entity. Clinical case: a sepsis early-warning model validated retrospectively at its development site has demonstrated performance in a relevant environment; until prospective deployment and external validation it has not reached the operational levels, however mature its software. [authoring judgment] The Epic Sepsis Model shows the gap: wide deployment without independent validation, with external AUROC 0.63 [S5, high].

## 9. Failure and pathophysiology
Failures: grading the most mature component as if it were the system; self-assessment without evidence; criteria from one domain applied to another (hardware TRLs to software or ML); treating a level as a forecast of success; and "valley of death" stalls in the middle levels where funding shifts [S2, high] [S3, high].

## 10. Observables and measurement
The level and the evidence cited for each criterion; inter-assessor agreement when two teams grade the same invention; the environment of demonstration [S3, high].

## 11. Temporal behaviour
Levels advance in steps as evidence accrues, typically over years; a level can regress if the environment or design changes. [authoring judgment]

## 12. Clinical reasoning use
Question: how far has this invention been shown to work, and in what environment? The error from ignoring it is adopting a tool proven only in the laboratory or at its developer's site as if it were operationally proven [S5, high].

## 13. Intervention and pharmacological evidence
Not warranted: a readiness level grades an invention's maturity and is not itself an intervention or a target of one; drug development's evidence stages are carried by phases and studies.

## 14. Non-biological realization
Maturity grade of an AI capability: MLTRL levels from research prototype to deployed and monitored system, with review gates between levels [S4, moderate]. Mapping kind: identity/reuse (the scale was born outside biology); TM0. [authoring judgment]

## 15. Mathematical representation
Ordinal scale L = {1, …, n} with criteria sets K_l; level(x) = max{l : ∀ l' ≤ l, K_{l'} satisfied by evidence E(x)}. Levels are ordered but not interval: differences between levels are not commensurable. [authoring judgment]

## 16. Parameters and ranges
- NASA technology readiness levels | n_TRL | 9 | levels | [S1, high]
- Epic Sepsis Model external AUROC | AUC_ext | 0.63 | dimensionless | [S5, high]

## 17. Computational realization
A `ReadinessAssessment` record with scale version, level, criteria and evidence links. RT05 (semantic validator) refuses a level whose criteria lack evidence links; RT09 (assurance kernel) can bound the consequence class permitted for an invention by its level, as A59 bounds mappings by TM level. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Readiness level in its source basis; P012 uses translation maturity for mappings, a parallel scale, but does not take invention readiness as an argument.

## 19. Executable check
`validate_readiness(r)` requires scale version, level and evidence for each criterion up to that level. It refuses a level with an unmet lower-level criterion, refuses an operational-environment level without operational evidence, and refuses a level stated without a scale.

## 20. Falsifier
If inventions graded at higher readiness levels were no more likely than lower-graded ones to succeed at the next development stage, the scale would not be grading maturity.

## 21. Competency questions
- What readiness level has this invention reached, on which scale?
- Which evidence supports each criterion?
- In what environment was it last demonstrated?

## 22. Axiom bindings
- A13 Provenance requirement: the level carries its assessor, date and evidence.
- A29 Target-domain validation: operational levels require demonstration in the operational environment.
- A59 Maturity-gated use: permitted use is bounded by maturity, the same logic this class applies to inventions.

## 23. Source register
- S1: Mankins JC, 1995, Technology Readiness Levels: A White Paper, NASA Office of Space Access and Technology.
- S2: Mankins JC, 2009, Technology readiness assessments: a retrospective, Acta Astronautica 65(9 to 10):1216 to 1223.
- S3: US Government Accountability Office, 2020, Technology Readiness Assessment Guide: Best Practices for Evaluating the Readiness of Technology for Use in Acquisition Programs and Projects, GAO-20-48G.
- S4: Lavin A, Gilligan-Lee CM, Visnjic A et al., 2022, Technology readiness levels for machine learning systems, Nature Communications 13:6039.
- S5: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.

## 24. Known gaps and limitations
Release finding: definition and parent fit, but readiness scales are domain-specific; health technologies use phases and evidence levels more than TRLs, so clinical profiles need a mapping. BCSOR:080 has scale is defined for measurement records or variables; a grade is close to a measurement record but the fit is loose. Innovation pipeline BCSO:0824 asked for a grade-of-maturity link; no relation joins a readiness level to the pipeline stage it licenses (wanted relation: "licenses advancement to"). Sources cited from knowledge, not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
