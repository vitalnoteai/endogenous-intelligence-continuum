---
id: BCSO:0102
label: Evidence quality
module: M07
parent: Quality
constraints: A13, A44
predicates: none
links:
  - BCSOR:025 BCSO:0103 | evidence quality contributes to whether a set is sufficient
  - BCSOR:027 BCSO:0108 | moderated by: systematic bias lowers evidence quality
  - BCSOR:027 BCSO:0107 | moderated by: noise lowers precision and so evidence quality
  - BCSOR:027 BCSO:0110 | moderated by: stale evidence is lower quality for a current decision
---
# BCSO:0102 Evidence quality

## 1. Identity
ID BCSO:0102, label Evidence quality, module M07 Observation & Evidence, RC-3.0 parent Quality.
RC-3.0 definition: "Assessment of reliability, relevance, validity, precision, freshness, independence, or bias of evidence for a stated use."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
The definition says "assessment", which is an information artifact, while the parent is Quality. The record treats evidence quality as a use-relative quality of an evidence item or set, and the graded judgement as its recorded value. [authoring judgment]

## 3. Scope and distinctions
An instance is a graded quality of named evidence for a named use: "SpO2 96 percent by finger probe: low quality as evidence of adequate arterial oxygenation in this patient with cold peripheries".
- Evidence sufficiency BCSO:0103: whether a set meets requirements for a decision; quality is per item or per body of evidence, sufficiency is about the whole set against a threshold. Test: can a single high-quality item be insufficient? Yes.
- Bias BCSO:0108, Noise BCSO:0107, Freshness BCSO:0110: individual dimensions of quality.
- Measurement validity BCSO:0250: whether a measurement measures what it claims; one input to quality.
- Diagnostic confidence BCSO:0125: confidence in a conclusion, not in the evidence.

## 4. Necessary conditions
- A named evidence item or set.
- A stated use; quality without a use is undefined (the same reading is good for trend and poor for a threshold).
- At least one assessed dimension from the definition's list.

## 5. Required attributes
- `evidence_ref`, `use_ref`, `dimensions` (reliability, relevance, validity, precision, freshness, independence, bias; each graded or marked not assessed), `overall_grade`, `method` (for example GRADE), `assessor`, `time` (A02).

## 6. Connections
- is_a Quality (release parent, upper level).
- contributes to (BCSOR:025) BCSO:0103 Evidence sufficiency: higher quality items reduce how much evidence a decision needs.
- moderated by (BCSOR:027) BCSO:0108 Bias: systematic overestimation of SpO2 in darker skin lowers quality for detecting hypoxaemia.
- moderated by (BCSOR:027) BCSO:0107 Noise: motion artefact lowers precision.
- moderated by (BCSOR:027) BCSO:0110 Freshness: a haemoglobin from two hours ago is poor evidence for current volume status in active bleeding.

## 7. Domain profile bindings
In an evidence-synthesis profile, GRADE certainty levels (high, moderate, low, very low) give a clean value set for the overall grade of a body of evidence [S1, high].

## 8. Physiological exemplar
Pulse oximetry overestimated arterial saturation more often in Black than in White patients: occult hypoxaemia (arterial saturation below 88 percent with SpO2 92 to 96 percent) occurred in about 11.7 percent versus 3.6 percent of paired readings [S2, moderate]. In a bleeding patient with vasoconstricted fingers, the oximeter signal may be poor or absent, lowering quality further [S3, moderate].

## 9. Failure and pathophysiology
Reasoning fails when quality is assumed uniform across patients and settings (the oximetry example), when quality is assessed without a use, and when a high-quality item for one purpose is reused for another (a cuff pressure reliable for trend but not for a precise threshold in shock) [S2, moderate] [authoring judgment].

## 10. Observables and measurement
Graded by structured frameworks: GRADE for bodies of research evidence, with downgrading for risk of bias, inconsistency, indirectness, imprecision and publication bias [S1, high]; for single measurements, by agreement studies against a reference method (bias and limits of agreement) [S4, high].

## 11. Temporal behaviour
Quality is not fixed: it falls as evidence ages relative to a changing state, and changes when the use changes. [authoring judgment]

## 12. Clinical reasoning use
Question: how far can I trust this item for this decision? The error from ignoring the class is weighting all evidence equally, so a noisy or biased item carries the same weight as a reliable one. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: evidence quality is an assessment of information; interventions do not act on it.

## 14. Non-biological realization
Data quality scores in an industrial sensor network (completeness, timeliness, consistency) used to weight readings in a control system. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A vector q = (q_rel, q_relev, q_valid, q_prec, q_fresh, q_indep, q_bias) on declared ordinal or numeric scales, conditioned on use U; an overall grade G = f(q, U) with f declared by the profile. For measurement agreement: bias b = mean(d) and limits of agreement b ± 1.96·sd(d) [S4, high].

## 16. Parameters and ranges
- GRADE certainty levels | n_GRADE | 4 | levels | [S1, high]
- occult hypoxaemia definition, arterial saturation | SaO2_occ | below 88 | percent | [S2, moderate]
- occult hypoxaemia definition, SpO2 band | SpO2_occ | 92 to 96 | percent | [S2, moderate]
- multiplier for 95 percent limits of agreement | z_LoA | 1.96 | dimensionless | [S4, high]

## 17. Computational realization
A `QualityAssessment` attached to an evidence item or set in RT06 (event-sourced state store), keyed by use. RT05 (semantic validator) refuses a quality grade with no use and feeds per-dimension grades into P006 evaluation. RT03 (ontology and profile resolver) supplies the profile's grading rules. [authoring judgment]

## 18. Predicate roles
No release predicate names Evidence quality. P006 EvidenceSufficient tests freshness, provenance, integrity and independence, which are dimensions of this class, so it is an indirect input to P006. [authoring judgment]

## 19. Executable check
`grade_quality(e, use, profile)` refuses to grade without a use, refuses to report an overall grade when a dimension the profile marks as required is unassessed (it returns UNKNOWN), and refuses to carry a grade across uses.

## 20. Falsifier
If evidence graded high quality for a use was no more often correct, against a reference, than evidence graded low quality for the same use, the grading scheme does not measure evidence quality.

## 21. Competency questions
- How reliable, valid, fresh and independent is this item for this use?
- Which dimension most lowers its quality?
- Is the item being reused for a purpose it was not graded for?

## 22. Axiom bindings
- A13 Provenance requirement: without provenance, origin and method cannot be assessed, so quality is unknown.
- A44 Procedure dependence: quality depends on the measurement procedure, so the procedure is kept.

## 23. Source register
- S1: Guyatt GH et al., 2008, GRADE: an emerging consensus on rating quality of evidence and strength of recommendations, BMJ 336(7650):924 to 926.
- S2: Sjoding MW, Dickson RP, Iwashyna TJ, Gay SE and Valley TS, 2020, Racial bias in pulse oximetry measurement, New England Journal of Medicine 383(25):2477 to 2478.
- S3: Jubran A, 2015, Pulse oximetry, Critical Care 19:272.
- S4: Bland JM and Altman DG, 1986, Statistical methods for assessing agreement between two methods of clinical measurement, Lancet 327(8476):307 to 310.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the definition says "assessment of" (an information artifact) while the parent is Quality; the two readings differ in type. "Freshness" and "bias" appear both as dimensions here and as separate classes (BCSO:0110, BCSO:0108), and there is no frozen "has quality" or "dimension of" relation to tie them, so this record uses moderated by. The release relation set has no relation from a quality to the evidence it qualifies.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
