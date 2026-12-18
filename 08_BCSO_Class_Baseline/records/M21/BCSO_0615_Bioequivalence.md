---
id: BCSO:0615
label: Bioequivalence
module: M21
parent: Relational entity
constraints: A12, A31, A45, A43
predicates: none
links:
  - BCSOR:118 BCSO:0593 | has member: the relation holds between two delivery formulations, a test and a reference
  - BCSOR:101 BCSO:0580 | derived from: established from exposure metrics (AUC and Cmax) compared as geometric mean ratios
  - BCSOR:066 BCSO:0213 | equivalence holds only under the compared conditions (population, fed or fasted state, dose) and limits
  - BCSOR:032 BCSO:0104 | the conclusion rests on a 90 percent confidence interval, not on point estimates
  - BCSOR:027 BCSO:0629 | moderated by: within-subject variability sets the sample size needed and, for highly variable drugs, the limits
---
# BCSO:0615 Bioequivalence

## 1. Identity
ID BCSO:0615, label Bioequivalence, module M21 Pharmacokinetics & Exposure, parent Relational entity (RC-3.0 Tier 3 addition).
Definition: "Relation between two formulations whose exposure metrics fall within declared equivalence limits under comparable conditions."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A relation between two formulations, asserted on the basis of a study result. Parent Relational entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the established equivalence of one test and one reference product for declared metrics, limits and conditions: a generic oral metoprolol tablet versus the reference listed product, AUC and Cmax 90 percent CIs within 80 to 125 percent [S1, high].
- Bioavailability BCSO:0588: a property of one formulation; bioequivalence compares two.
- Delivery formulation BCSO:0593: the relata.
- Therapeutic equivalence: a regulatory judgment that adds same active ingredient, strength, dosage form and labelling to bioequivalence. [authoring judgment]
- Pharmacodynamic or clinical equivalence: used when exposure cannot be measured; not covered by this definition.

## 4. Necessary conditions
- Two formulations of the same active moiety.
- Declared exposure metrics and equivalence limits.
- Comparable study conditions (dose, population, fed or fasted state).
- The confidence interval of each test-to-reference ratio lies within the limits.

## 5. Required attributes
- `test_ref`, `reference_ref`, `metrics` (AUC0-t, AUC0-inf, Cmax), `limits`, `ci_level` (90 percent), `design` (crossover, replicate), `conditions`, `analyte` (parent or metabolite), `study_ref`.

## 6. Connections
- is_a Relational entity (parent).
- has member (BCSOR:118) BCSO:0593 Delivery formulation: test and reference.
- derived from (BCSOR:101) BCSO:0580 Exposure metric: AUC and Cmax ratios.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the compared conditions.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the 90 percent CI.
- moderated by (BCSOR:027) BCSO:0629 Within-subject variability.

## 7. Domain profile bindings
In a US regulatory profile, approved products judged therapeutically equivalent carry an "AB" code in the FDA Orange Book, which presupposes bioequivalence [S3, moderate].

## 8. Physiological exemplar
Average bioequivalence: the 90 percent CI of the geometric mean ratio (test/reference) for AUC and Cmax must lie within 80.00 to 125.00 percent [S1, high] [S2, high]. For narrow therapeutic index drugs the EMA tightens the AUC range to 90.00 to 111.11 percent [S2, high]. The shock exemplar has no direct case (noradrenaline is IV, F = 1); switching between oral metoprolol generics in a chronically beta-blocked patient relies on this relation [authoring judgment].

## 9. Failure and pathophysiology
Bioequivalence shown in fasted healthy volunteers may not hold for modified-release forms with food, or in patients with altered gut transit. Equivalence of means does not exclude individual patients who respond differently on switching. [authoring judgment] Narrow-index agents carry more risk from small exposure differences [S2, high].

## 10. Observables and measurement
Crossover study with serial sampling, non-compartmental AUC and Cmax, log-transformed ANOVA and the 90 percent CI of the ratio [S1, high].

## 11. Temporal behaviour
Established once per product pair and conditions; re-established after major formulation or manufacturing changes. [authoring judgment]

## 12. Clinical reasoning use
Question: can this patient switch formulations without re-titration? Bioequivalence supports generic substitution; ignoring its conditions (modified-release, narrow index) risks exposure change on switching. [authoring judgment]

## 13. Intervention and pharmacological evidence
Generic substitution of bioequivalent products is regulatory standard [Evidence: guideline] [S1, high] [S2, high].

## 14. Non-biological realization
Drop-in equivalence of two builds or quantizations of a model, accepted when output-profile metrics differ by less than declared limits on held-out inputs. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
BE(T, R) holds if, for each metric M, the 90 percent CI of exp(mean(ln M_T) − mean(ln M_R)) lies within [L, U], with L = 0.80 and U = 1.25 by default; equivalently, two one-sided tests at alpha 0.05 both reject. [S1, high]

## 16. Parameters and ranges
- bioequivalence acceptance range for AUC and Cmax ratio, 90 percent CI | BE_range | 80 to 125 | percent | [S1, high]
- EMA narrow therapeutic index AUC range | BE_range_NTI | 90.00 to 111.11 | percent | [S2, high]
- confidence level for the ratio | BE_CI | 90 | percent | [S1, high]

## 17. Computational realization
A `BioequivalenceAssertion{test, reference, metrics, limits, ci, conditions, study}`. RT05 (semantic validator) refuses a substitution under conditions not covered (A31) and refuses a point-estimate-only claim (A12); RT07 allows exposure parameters of the reference to be reused for the test product within the conditions. [authoring judgment]

## 18. Predicate roles
No predicate names this class. It supports P007 ActionAdmissible for a formulation switch without re-titration. [authoring judgment]

## 19. Executable check
`is_bioequivalent(ci_auc, ci_cmax, limits)` returns true only if both CIs lie within limits. It refuses a point estimate without CI, refuses mixed metrics or units, and refuses transfer of the assertion to conditions (fed state, other population, modified release) not studied.

## 20. Falsifier
If two products meeting the 80 to 125 percent criteria repeatedly produced systematic clinical exposure differences on switching in the studied population and conditions, the claim that this relation licenses substitution would be wrong for those products.

## 21. Competency questions
- Are these two products bioequivalent for this metric and condition?
- Does a narrow therapeutic index or modified release require tighter limits or monitoring on switching?

## 22. Axiom bindings
- A12 Uncertainty explicitness: the decision uses the confidence interval.
- A31 Boundary-condition obligation: the studied conditions bound the claim.
- A45 Reference contextuality: the reference product and population are named.
- A43 Unit compatibility: metrics are compared as ratios of like quantities.

## 23. Source register
- S1: US Food and Drug Administration, 2001, Guidance for Industry: Statistical Approaches to Establishing Bioequivalence.
- S2: European Medicines Agency, 2010, Guideline on the investigation of bioequivalence, CPMP/EWP/QWP/1401/98 Rev. 1/Corr.
- S3: US Food and Drug Administration, Approved Drug Products with Therapeutic Equivalence Evaluations (Orange Book), preface (edition to confirm).

## 24. Known gaps and limitations
Release finding: the relation set has no "relates" relation for a Relational entity's relata, so the formulations are linked with BCSOR:118 has member, which understates their asymmetric roles (test, reference); BCSOR:101 derived from has an information content entity as domain, which reads the relation as the study's conclusion. The definition restricts equivalence to exposure metrics; pharmacodynamic and clinical-endpoint equivalence (locally acting products) is out of scope and would need a sibling class.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
