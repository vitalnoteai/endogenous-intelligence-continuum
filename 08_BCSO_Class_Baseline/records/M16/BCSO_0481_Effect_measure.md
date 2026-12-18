---
id: BCSO:0481
label: Effect measure
module: M16
parent: Information content entity
constraints: A12, A43, A49
predicates: none
links:
  - BCSOR:080 BCSO:0243 | the measure fixes the scale of contrast: ratio (risk ratio, odds ratio, hazard ratio) or difference (risk difference, mean difference)
  - BCSOR:118 BCSO:0482 | member of: the effect measure is the population-level summary attribute of an estimand
  - BCSOR:103 BCSO:0253 | is about: the outcome variable whose distributions are contrasted
  - BCSOR:103 BCSO:0261 | is about: the causal effect, which the measure expresses on one chosen scale
  - BCSOR:066 BCSO:0213 | has boundary condition: absolute measures (risk difference, number needed to treat) hold only for a stated baseline risk and horizon
---
# BCSO:0481 Effect measure

## 1. Identity
ID BCSO:0481, label Effect measure, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent Information content entity. Tier 2.
Definition (RC-3.0 additions): "An information content entity specifying the scale on which outcomes are contrasted between groups, such as ratio, difference or number-needed-to-treat."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A specification of a contrast function. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
Instances: risk ratio, odds ratio, hazard ratio, risk difference, mean difference, number needed to treat [S2, high] [S3, high].
- Causal effect estimate BCSO:0262: a number on a measure; the measure is the scale.
- Measurement scale BCSO:0243: scale of a single variable; the effect measure is a scale of contrast between groups.
- Estimand BCSO:0482: the full target; the measure is its summary attribute.
- Outcome variable BCSO:0253: what is contrasted.

## 4. Necessary conditions
- An outcome variable.
- Two or more groups or conditions.
- A declared contrast function. Without it, "the effect" has no value.

## 5. Required attributes
- `measure` (RR, OR, HR, RD, MD, NNT), `outcome_ref`, `groups` (intervention, comparator), `horizon`, `baseline_risk` (for absolute measures), `direction_convention`.

## 6. Connections
- is_a Information content entity (RC-3.0 parent).
- has scale (BCSOR:080) BCSO:0243 Measurement scale.
- member of (BCSOR:118) BCSO:0482 Estimand.
- is about (BCSOR:103) BCSO:0253 Outcome variable and BCSO:0261 Causal effect.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition.

## 7. Domain profile bindings
Not warranted: effect measures are statistical constructs; no terminology binds them beyond each trial's reporting.

## 8. Physiological exemplar
CRASH-2: all-cause death within 4 weeks was 14.5 percent with tranexamic acid and 16.0 percent with placebo; relative risk 0.91 (95 percent CI 0.85 to 0.97) [S1, high]. On the difference scale, that is an absolute reduction of 1.5 percentage points, so about 67 patients treated per death avoided over that horizon (1/0.015). [authoring judgment] The same result looks modest as a ratio and meaningful as a number needed to treat at population scale.

## 9. Failure and pathophysiology
Failures: reporting only relative measures, which overstate benefit for low-risk patients; treating odds ratios as risk ratios when outcomes are common; applying an NNT at a different baseline risk; non-collapsibility of the odds ratio across strata [S2, high]. [authoring judgment]

## 10. Observables and measurement
Computed from group outcome data; reported with confidence intervals [S2, high].

## 11. Temporal behaviour
Absolute measures depend on horizon; hazard ratios assume proportional hazards over time. [authoring judgment]

## 12. Clinical reasoning use
Question: how big is the effect for this patient? Relative effects transported to a patient's baseline risk give an absolute benefit; ignoring the scale leads to wrong decisions [S3, high].

## 13. Intervention and pharmacological evidence
Reporting both relative and absolute effect measures for binary outcomes is recommended [Evidence: guideline] [S2, high]. NNT was introduced to express treatment benefit in clinically useful terms [Evidence: expert consensus] [S3, high].

## 14. Non-biological realization
Choice of metric delta (absolute accuracy difference, relative error reduction, log-odds) when comparing models or policies. Mapping kind: identity; TM0. [authoring judgment]

## 15. Mathematical representation
With risks p_1 (intervention) and p_0 (comparator): RD = p_1 − p_0; RR = p_1 / p_0; OR = [p_1/(1−p_1)] / [p_0/(1−p_0)]; NNT = 1 / |RD| [S3, high]. Absolute benefit at baseline risk p_b under constant RR: p_b(1 − RR).

## 16. Parameters and ranges
- CRASH-2 death risk, tranexamic acid | p_TXA_CRASH2 | 14.5 | percent | [S1, high]
- CRASH-2 death risk, placebo | p_PBO_CRASH2 | 16.0 | percent | [S1, high]
- CRASH-2 relative risk of death | RR_CRASH2 | 0.91 (95 percent CI 0.85 to 0.97) | dimensionless | [S1, high]
- number needed to treat | NNT | form: 1 / absolute risk difference, about 67 for CRASH-2 | patients | [authoring judgment]

## 17. Computational realization
An `EffectMeasure` declared on each estimand and estimate. RT04 (type and unit checker) refuses arithmetic across different measures (for example averaging an OR with an RR); RT05 refuses an NNT without baseline risk and horizon. [authoring judgment]

## 18. Predicate roles
No predicate names this class. A missing measure leaves an estimate unusable under P006 EvidenceSufficient. [authoring judgment]

## 19. Executable check
`convert_effect(estimate, target_measure, baseline_risk)` refuses conversion of OR to RR without baseline risk, refuses an NNT without horizon, and refuses pooling estimates on different measures.

## 20. Falsifier
If decisions made from relative and absolute presentations of the same estimate did not differ, the field-12 claim that the scale matters for decisions would be wrong.

## 21. Competency questions
- On what scale is this effect expressed, and what is the absolute effect at this patient's baseline risk?
- Can these two estimates be pooled?

## 22. Axiom bindings
- A12 Uncertainty explicitness: the measure carries its interval.
- A43 Unit compatibility: different measures are not combined without conversion.
- A49 Estimand declaration: the summary measure is part of the estimand.

## 23. Source register
- S1: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2), Lancet 376(9734):23 to 32.
- S2: Higgins JPT et al. (editors), Cochrane Handbook for Systematic Reviews of Interventions, chapter 6, Choosing effect measures and computing estimates of effect (version 6, current revision to confirm).
- S3: Laupacis A, Sackett DL and Roberts RS, 1988, An assessment of clinically useful measures of the consequences of treatment, New England Journal of Medicine 318(26):1728 to 1733.

## 24. Known gaps and limitations
The definition lists NNT beside ratio and difference, but NNT is a transform of the difference scale, not a third scale. The CRASH-2 NNT is computed here, not quoted from the paper.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
