---
id: BCSO:0477
label: Reference standard
module: M15
parent: Plan specification
constraints: A10, A44, A49
predicates: none
links:
  - BCSOR:103 BCSO:0188 | is about: the reference standard establishes presence or absence of a target condition
  - BCSOR:118 BCSO:0244 | has member: a composite reference standard lists its component measurement procedures
  - BCSOR:101 BCSO:0387 | derivation of: diagnostic accuracy estimates are derived by comparing the index test with the reference standard
  - BCSOR:025 BCSO:0108 | contributes to: an imperfect or differentially applied reference standard biases accuracy estimates
---
# BCSO:0477 Reference standard

## 1. Identity
ID BCSO:0477, label Reference standard, module M15 Measurement, Quantity & Data Semantics, release parent Plan specification (upper level).
Definition: "A method or composite of methods accepted as the best available for establishing presence or absence of a target condition, against which an index test is evaluated."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
A plan specification: a procedure (or set of procedures and a combination rule) to be carried out, not its result. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the target condition, the method or composite with its combination rule, who applies it and whether blinded to the index test, and known imperfections. Examples: surgical or CT findings for intra-abdominal haemorrhage; an expert panel's adjudicated diagnosis where no single test is definitive; follow-up to a fixed horizon as a reference for a rule-out test [S1, high] [S2, high].
- Measurement procedure BCSO:0244: any procedure; a reference standard is one accepted for a specific target condition in a specific evaluation.
- Diagnostic test BCSO:0119: the index test is evaluated; the reference standard does the evaluating.
- Diagnostic accuracy BCSO:0387: the result of the comparison, defined only relative to the reference.
- Measurement validity BCSO:0250: the reference standard operationalizes validity for the target condition.

## 4. Necessary conditions
- A declared target condition.
- A method or composite with a rule that yields presence or absence.
- Use as the comparator for an index test.

## 5. Required attributes
- `target_condition_ref`, `components` and `combination_rule`, `blinding` to the index test, `applied_to` (all participants or a subset), `time_interval` from index test, `known_imperfections`, `version`.

## 6. Connections
- is_a Plan specification (release parent, upper level).
- is about (BCSOR:103) BCSO:0188 Clinical condition: the target condition.
- has member (BCSOR:118) BCSO:0244 Measurement procedure: components of a composite.
- derivation of (BCSOR:101) BCSO:0387 Diagnostic accuracy: accuracy is computed against the reference [S1, high].
- contributes to (BCSOR:025) BCSO:0108 Bias: imperfect reference, partial verification and differential verification bias accuracy [S2, high] [S3, high].

## 7. Domain profile bindings
Not warranted: reference standards are described in study protocols and reporting checklists, not coded in any named terminology profile.

## 8. Physiological exemplar
Septic shock has no definitive test, so studies of early warning scores use a clinical consensus definition (Sepsis-3 criteria applied by reviewers) as the reference standard [S4, high] [authoring judgment]. For traumatic haemorrhage, CT or operative findings serve as reference for bedside ultrasound, but patients who go straight to theatre and those discharged without CT receive different references, risking differential verification bias [S3, high] [authoring judgment].

## 9. Failure and pathophysiology
Imperfect reference: errors in the reference misclassify the index test's results and bias sensitivity and specificity, often downward when errors are independent [S2, high]. Partial verification: only index-positive patients get the reference. Differential verification: different references by index result. Incorporation: the index test is part of the reference [S3, high].

## 10. Observables and measurement
QUADAS-2 signalling questions on the reference standard domain: is it likely to classify the target condition correctly, and was it interpreted without knowledge of the index test [S3, high]. STARD items on reference standard description and rationale [S1, high].

## 11. Temporal behaviour
The interval between index test and reference must be short enough that the condition has not changed; follow-up references fix a horizon [S3, high].

## 12. Clinical reasoning use
Question: against what was this test's accuracy measured, and could that reference be wrong? Ignoring the reference treats reported accuracy as a fixed property of the test [S2, high].

## 13. Intervention and pharmacological evidence
Not warranted: a reference standard is an evaluation plan; no treatment acts on it, and treatment decisions rest on the index result and thresholds.

## 14. Non-biological realization
The ground-truth labelling procedure or oracle used to score a classifier; label noise in the oracle biases measured accuracy in the same ways. Mapping kind: formal; TM0. [authoring judgment]

## 15. Mathematical representation
With true state D, reference R and index T: observed sensitivity Se_obs = P(T+ | R+). If R has sensitivity Se_R and specificity Sp_R and errors are conditionally independent of T, then P(T+ | R+) = [Se_T·Se_R·π + (1 − Sp_T)(1 − Sp_R)(1 − π)] / [Se_R·π + (1 − Sp_R)(1 − π)], with π the prevalence [S2, moderate].

## 16. Parameters and ranges
- observed index-test sensitivity under an imperfect reference | Se_obs | [Se_T·Se_R·π + (1 − Sp_T)(1 − Sp_R)(1 − π)] / [Se_R·π + (1 − Sp_R)(1 − π)] | dimensionless | [S2, moderate]

## 17. Computational realization
A `ReferenceStandard` specification attached to every accuracy estimate RT05 uses. RT05 refuses to compare accuracy estimates obtained against different references without flagging it, and widens uncertainty when the reference has declared imperfections. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. Under P006 EvidenceSufficient, accuracy evidence is sufficient for a use only if its reference standard is declared and appropriate. [authoring judgment]

## 19. Executable check
`accuracy_estimate(index, reference)` refuses an accuracy figure with no declared reference standard, refuses one where the index test is a component of the reference without an incorporation flag, and refuses pooled estimates across different references without a stated adjustment.

## 20. Falsifier
If accuracy estimates for the same index test were unchanged when the reference standard was replaced by a better one, the claimed reference-dependence would not hold for that test.

## 21. Competency questions
- Against what reference was this accuracy measured?
- Did all patients receive the same reference, blinded to the index test?
- How much could reference error bias this estimate?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: the reference is a procedure for evidence, not the condition itself.
- A44 Procedure dependence: accuracy depends on the reference procedure.
- A49 Estimand declaration: an accuracy estimate must name its reference, population and target condition.

## 23. Source register
- S1: Bossuyt PM, Reitsma JB, Bruns DE et al., 2015, STARD 2015: an updated list of essential items for reporting diagnostic accuracy studies, BMJ 351:h5527, doi:10.1136/bmj.h5527.
- S2: Reitsma JB, Rutjes AWS, Khan KS, Coomarasamy A and Bossuyt PM, 2009, A review of solutions for diagnostic accuracy studies with an imperfect or missing reference standard, Journal of Clinical Epidemiology 62(8):797 to 806, doi:10.1016/j.jclinepi.2009.02.005.
- S3: Whiting PF, Rutjes AWS, Westwood ME et al., 2011, QUADAS-2: a revised tool for the quality assessment of diagnostic accuracy studies, Annals of Internal Medicine 155(8):529 to 536, doi:10.7326/0003-4819-155-8-201110180-00009.
- S4: Singer M, Deutschman CS, Seymour CW et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810, doi:10.1001/jama.2016.0287.

## 24. Known gaps and limitations
Release finding: the definition says "accepted as the best available", a social criterion; a profile must record who accepted it and its known imperfections. The parent Plan specification fits a method, but a composite reference also includes a combination rule and sometimes an expert panel's judgement (an act). Not linked: Target population BCSO:0485 (Tier 2, in scope) for the population in which the reference applies, because no relation runs from a plan specification to a population without forcing.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
