---
id: BCSO:0234
label: Outcome assessment
module: M02
parent: Information content entity
constraints: A46, A23
predicates: none
links:
  - BCSOR:029 BCSO:0024 | evidence for: an assessment states whether the specification was met
  - BCSOR:055 BCSO:0175 | reviewed by: assessments can be reviewed by humans
  - BCSOR:032 BCSO:0104 | has uncertainty: an assessment carries uncertainty
---
# BCSO:0234 Outcome assessment

## 1. Identity
ID BCSO:0234, label Outcome assessment, module M02 Function & State, RC-3.0 parent Information content entity.
RC-3.0 definition: "An evaluative assertion comparing an outcome realization or trajectory with one or more outcome criteria."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: an evaluative assertion. Parent fits. [authoring judgment]

## 3. Scope and distinctions
- Outcome realization BCSO:0233: the fact assessed.
- Outcome specification BCSO:0024: the criterion.
- Diagnosis BCSO:0124: an assertion about a condition, not about whether an endpoint was met.

## 4. Necessary conditions
- A realization or trajectory.
- One or more criteria.
- A comparison producing a verdict.

## 5. Required attributes
- `realization_ref`, `criteria_refs[]`, `verdict` (met, not met, indeterminate), `assessor`, `time`, `uncertainty`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- evidence for (BCSOR:029) BCSO:0024 Outcome specification: the verdict is evidence on whether the endpoint was met.
- reviewed by (BCSOR:055) BCSO:0175 Human review: an adjudication committee reviews cause of death.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: cause of death can be indeterminate.

## 7. Domain profile bindings
Not warranted: an assessment is a case-level evaluative judgment, and no external terminology codes individual verdicts of this kind.

## 8. Physiological exemplar
Not warranted: an assessment is an evaluative assertion, not a physiological entity; its physiology lies in the realization being assessed.

## 9. Failure and pathophysiology
Assessment errors include declaring recovery when output is preserved only by compensation; A23 forbids inferring recovery under unacceptable compensatory burden [S1, high].

## 10. Observables and measurement
Not warranted: assessments are produced by comparing records with criteria, not by measurement.

## 11. Temporal behaviour
Not warranted: an assessment is made at a time and stays fixed; reassessment creates a new assessment.

## 12. Clinical reasoning use
A verdict of "met" on one criterion (pressure normal at 6 hours) is not global recovery (A46); listing which criteria were and were not met keeps the distinction visible. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: assessments judge interventions after the fact and are not acted on by them.

## 14. Non-biological realization
A post-incident review verdict in grid operations; identity/reuse. [authoring judgment]

## 15. Mathematical representation
A function v = c(m_obs) ∈ {met, not met, indeterminate} with uncertainty, for each criterion c. [authoring judgment]

## 16. Parameters and ranges
Not warranted: assessments produce categorical verdicts and have no continuous parameters of their own.

## 17. Computational realization
An `Assessment` assertion in RT06 with its criteria versions pinned (A35). RT05 refuses a verdict of "met" when any criterion variable is missing (indeterminate instead); RT12 can replay it. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Outcome assessment; recovery predicates in M10 produce verdicts of a similar shape but on recovery criteria.

## 19. Executable check
`assess(realization, criteria)` refuses an assessment without a realization or criteria and refuses "met" when a criterion input is missing.

## 20. Falsifier
If two independent assessors applying the same criteria to the same realization disagree often, the criteria are not determinate.

## 21. Competency questions
- Which criteria were met and which were not?
- Is this a criterion verdict or a claim of global recovery?

## 22. Axiom bindings
- A46 Outcome realization distinction: assessment stays distinct and criterion-specific.
- A23 Recovery burden test: recovery is not asserted under unacceptable compensatory burden.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, A_constraints_v3.0.csv, A23 and A46.

## 24. Known gaps and limitations
The RC-2.2 core, carried into RC-3.0 has no class for inter-assessor agreement, which the falsifier depends on.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
