---
id: BCSO:0476
label: Positivity criterion
module: M15
parent: Information content entity
constraints: A43, A44, A45
predicates: none
links:
  - BCSOR:103 BCSO:0119 | is about: the criterion converts the results of a diagnostic test into categories
  - BCSOR:025 BCSO:0374 | contributes to: moving the cutoff trades sensitivity against specificity
  - BCSOR:025 BCSO:0375 | contributes to: the same cutoff fixes the test's specificity in a given population
  - BCSOR:101 BCSO:0247 | derived from: some criteria are set at a reference-interval limit (troponin 99th percentile upper reference limit)
---
# BCSO:0476 Positivity criterion

## 1. Identity
ID BCSO:0476, label Positivity criterion, module M15 Measurement, Quantity & Data Semantics, release parent Information content entity (upper level).
Definition: "An information content entity specifying the cutoff or rule that converts a continuous or multilevel result into a categorical test result."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
An information content entity: a rule, versioned, attached to a test and method. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the test, method and unit, the cutoff or rule, the resulting categories, the population and the basis. Examples: serum lactate above 2 mmol/L as one criterion of septic shock in Sepsis-3 [S1, high]; cardiac troponin above the 99th percentile upper reference limit of a healthy population, assay-specific, as myocardial injury [S2, high].
- Decision threshold BCSO:0130: the probability at which action is taken; a positivity criterion acts on the result scale before any probability is computed.
- Reference interval BCSO:0247: the central range of a reference population; a positivity criterion may borrow one of its limits but can be set elsewhere (by ROC analysis or outcome).
- Case definition BCSO:0384: may combine several positivity criteria.

## 4. Necessary conditions
- A test producing a continuous or multilevel result.
- A rule mapping result values to categories.
- A declared unit and method; a number without unit and assay is not a criterion (A43, A44).

## 5. Required attributes
- `test_ref`, `method` or assay, `unit`, `rule` (cutoff, direction, inclusive or not, multi-level bands), `categories`, `population` (A45), `basis` (reference limit, ROC optimum, outcome-based, consensus), `version`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0119 Diagnostic test.
- contributes to (BCSOR:025) BCSO:0374 Diagnostic sensitivity and (BCSOR:025) BCSO:0375 Diagnostic specificity: each cutoff is one point on the ROC curve [S3, high].
- derived from (BCSOR:101) BCSO:0247 Reference interval: when the criterion is a reference limit [S2, high].

## 7. Domain profile bindings
Not warranted: interpretation flags (HL7 abnormal flags) code the categorical output, but no terminology codes the cutoff rule itself with its basis.

## 8. Physiological exemplar
Sepsis-3 defines septic shock clinically by vasopressor requirement to maintain MAP at or above 65 mmHg and serum lactate above 2 mmol/L despite adequate volume resuscitation [S1, high]. In haemorrhage, lactate rises as oxygen delivery fails; the same 2 mmol/L cutoff applied to a trauma patient is a borrowed criterion whose accuracy in that population must be declared, not assumed [authoring judgment].

## 9. Failure and pathophysiology
Wrong unit or assay: a troponin cutoff applied to a different assay misclassifies [S2, high]. Cutoff chosen in the same data used to report accuracy: optimistic sensitivity and specificity [S4, high]. Dichotomizing a continuous result discards information near the cutoff [authoring judgment].

## 10. Observables and measurement
The cutoff, its unit and assay, the ROC curve from which it was chosen, and sensitivity and specificity at the cutoff with confidence intervals [S3, high] [S4, high].

## 11. Temporal behaviour
Criteria change with assay generations and guideline revisions; a result interpreted under one version must keep its version [authoring judgment].

## 12. Clinical reasoning use
Question: which cutoff turned this number into "positive", and was it set for this assay and population? Ignoring the criterion treats a categorical label as the measurement and loses the distance from the cutoff [S4, high].

## 13. Intervention and pharmacological evidence
Not warranted: a positivity criterion is an interpretive rule; treatments act on the patient, not on the cutoff, and treatment decisions belong to the decision threshold.

## 14. Non-biological realization
A classifier's operating threshold or an alert cutoff on a monitored metric; moving it trades missed detections against false alarms. Mapping kind: formal; TM0. [authoring judgment]

## 15. Mathematical representation
For result y and cutoff c with direction "above": T(y) = positive if y > c, else negative. Sensitivity(c) = P(y > c | D+), specificity(c) = P(y ≤ c | D−); the ROC curve is {(1 − Sp(c), Se(c))}; Youden's index J(c) = Se(c) + Sp(c) − 1 gives one choice of c [S3, high].

## 16. Parameters and ranges
- serum lactate criterion for septic shock (Sepsis-3) | c_lactate_shock | above 2 | mmol/L | [S1, high]
- cardiac troponin positivity criterion | c_cTn | 99th percentile upper reference limit, assay-specific | ng/L | [S2, high]
- Youden index at cutoff c | J | Se(c) + Sp(c) − 1 | dimensionless | [S3, high]

## 17. Computational realization
A `PositivityCriterion` object, versioned and keyed to test, assay and unit. RT05 applies it to results and stores both the value and the category with the criterion version; it refuses to apply a criterion to a result from another assay or unit. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. Under P006 EvidenceSufficient, a categorical result is sufficient only if the criterion applied is valid for the assay and population. [authoring judgment]

## 19. Executable check
`apply_criterion(result, criterion)` returns a category. It refuses when the result's unit or assay differs from the criterion's, refuses a criterion without direction and inclusivity, and refuses accuracy claims for a cutoff chosen on the same data.

## 20. Falsifier
If results just above and just below the cutoff carried no difference in the target condition's probability across validation samples, the cutoff would be arbitrary for that test.

## 21. Competency questions
- Which cutoff, assay and version made this result positive?
- What sensitivity and specificity does this cutoff give in this population?
- How far from the cutoff is the actual value?

## 22. Axiom bindings
- A43 Unit compatibility: a cutoff applies only in its unit.
- A44 Procedure dependence: cutoffs are assay-specific.
- A45 Reference contextuality: the population that set the cutoff must be identified.

## 23. Source register
- S1: Singer M, Deutschman CS, Seymour CW et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810, doi:10.1001/jama.2016.0287.
- S2: Thygesen K, Alpert JS, Jaffe AS et al., 2018, Fourth universal definition of myocardial infarction (2018), Circulation 138(20):e618 to e651, doi:10.1161/CIR.0000000000000617.
- S3: Youden WJ, 1950, Index for rating diagnostic tests, Cancer 3(1):32 to 35.
- S4: Bossuyt PM, Reitsma JB, Bruns DE et al., 2015, STARD 2015: an updated list of essential items for reporting diagnostic accuracy studies, BMJ 351:h5527, doi:10.1136/bmj.h5527.

## 24. Known gaps and limitations
Release finding: the definition and why_needed are sound and the distinction from BCSO:0130 and BCSO:0247 holds. Multi-level rules (bands, combined criteria) blur into Case definition BCSO:0384. Relation wished for: "applies to assay" from a criterion to the measurement procedure it is valid for; BCSOR:103 is about is used for the test instead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
