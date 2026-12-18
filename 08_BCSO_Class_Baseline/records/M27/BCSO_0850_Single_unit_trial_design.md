---
id: BCSO:0850
label: Single-unit trial design
module: M27
parent: BCSO:0839
constraints: A14, A48, A49, A53
predicates: none
links:
  - BCSOR:103 BCSO:0261 | is about: the individual causal effect for one unit, not an average over a population
  - BCSOR:118 BCSO:0484 | has member: randomization of the order of treatment periods within the unit
  - BCSOR:118 BCSO:0612 | has member: washout periods between treatment periods to limit carryover
  - BCSOR:118 BCSO:0480 | has member: the comparator (placebo, alternative drug or dose) alternated with the intervention
  - BCSOR:094 BCSO:0276 | valid at scale: conclusions hold at the scale of the single individual unless aggregated across a series
  - BCSOR:001 BCSO:0840 | part of: the design section of an n-of-1 protocol
---
# BCSO:0850 Single-unit trial design

## 1. Identity
ID BCSO:0850, label Single-unit trial design, module M27 Knowledge Generation & Learning Systems, release parent BCSO:0839 Study design (RC-3.0 draft, Tier 3).
Definition: "A study design in which one unit receives repeated, ideally randomised, crossover exposures to estimate its individual effect (n-of-1)."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a study design. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: a double-blind, randomized, multi-period crossover of a drug versus placebo in one patient with a chronic stable condition, used to choose that patient's treatment [S1, high] [S3, high]; a series of n-of-1 trials aggregated to estimate a population effect and its heterogeneity [S2, high].
- Crossover design in a parallel population: each participant has two periods, analysed for an average effect; n-of-1 uses many periods within one unit, analysed for that unit [S3, high].
- Causality assessment BCSO:0479: judges whether an event in one case was caused by an intervention, retrospectively; n-of-1 estimates the effect prospectively by design.
- Adaptive design BCSO:0844: adapts across units; n-of-1 repeats within one.
- Model-informed dose individualization BCSO:0422: individualizes by model from sparse data; n-of-1 by direct experiment.

## 4. Necessary conditions
- One unit as the subject of inference.
- Repeated alternating exposure periods (at least two of each condition) with outcome measured in each.
- A condition and intervention compatible with the design: chronic and stable, rapid onset and offset of effect, limited carryover [S3, high]. Remove repetition and it is a single before-after comparison.

## 5. Required attributes
- `unit_ref`, `conditions[]` (intervention, comparator), `n_periods` and `period_length`, `sequence_generation` (randomized, counterbalanced), `washout`, `masking`, `outcome` (often self-reported) and measurement schedule, `analysis` (paired comparison, Bayesian individual estimate), `decision_criterion` for the unit, `series_ref` if aggregated, `reporting_standard` (CENT).

## 6. Connections
- is_a BCSO:0839 Study design (release parent).
- is about (BCSOR:103) BCSO:0261 Causal effect: the individual effect.
- has member (BCSOR:118) BCSO:0484 Randomization.
- has member (BCSOR:118) BCSO:0612 Washout period.
- has member (BCSOR:118) BCSO:0480 Comparator.
- valid at scale (BCSOR:094) BCSO:0276 Scale: the individual.
- part of (BCSOR:001) BCSO:0840 Study protocol.

## 7. Domain profile bindings
Not warranted: n-of-1 designs are reported under the CENT extension, not identified by a terminology code.

## 8. Physiological exemplar
Guyatt and colleagues introduced randomized trials in individual patients to choose therapy, alternating active drug and placebo in masked pairs of periods and deciding with the patient after enough pairs [S1, high]. Haemorrhagic or septic shock is a counter-example: the state is unstable, the outcome is irreversible and the effect of a vasopressor is not separable from the evolving shock, so n-of-1 does not fit; dose titration to a MAP target is control, not an experiment. [authoring judgment]

## 9. Failure and pathophysiology
Failures: carryover from a long-acting drug contaminating the next period; a progressive or remitting condition (a trend mistaken for an effect); unmasked self-reported outcomes; too few periods for a stable estimate; period effects; dropout before the decision [S3, high] [S4, high].

## 10. Observables and measurement
Outcome per period (often symptom scores or self-reported outcomes), within-unit differences between conditions, autocorrelation across periods, and the posterior probability that the intervention is better for this unit [S3, high]. Reporting follows CENT 2015 [S4, high].

## 11. Temporal behaviour
Weeks to months: period length is set by onset and offset of effect plus washout; the trial ends when the decision criterion is met or the planned periods finish [S3, high].

## 12. Clinical reasoning use
Question: does this treatment work for this patient? The error from ignoring the design is generalizing an average trial effect to an individual with a heterogeneous response, or trusting an open trial-and-error impression [S1, high].

## 13. Intervention and pharmacological evidence
N-of-1 trials are accepted as a way to choose treatment for individual patients with chronic stable conditions and to estimate heterogeneity of effect when aggregated in series [Evidence: expert consensus] [S2, high] [S3, high].

## 14. Non-biological realization
Per-user or per-instance randomized self-experiments by an agent: alternating two policies for one user or one machine over repeated sessions to estimate that unit's effect, with washout for state carryover. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Periods k = 1..K with assignment A_k ∈ {0, 1} (randomized within pairs), outcome Y_k = μ + τ_i · A_k + γ · A_{k−1} + ε_k, with individual effect τ_i, carryover γ (made small by washout) and autocorrelated error. Estimate τ_i by paired difference or Bayesian model; decide when P(τ_i > δ | data) exceeds a threshold. [authoring judgment]

## 16. Parameters and ranges
- treatment pairs per trial | n_pairs | design-specific, at least 2 by definition of replication | pairs | [authoring judgment]
- individual effect | tau_i | unit-specific | outcome units | [authoring judgment]

## 17. Computational realization
A `SingleUnitTrial` plan with a randomized period schedule, washout constraints and a per-unit decision rule. RT08 (planner) schedules periods; RT06 (event-sourced state store) records period outcomes; RT07 (reasoning engine) updates the individual effect estimate; RT05 (semantic validator) refuses the design for conditions flagged unstable. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Single-unit trial design in its source basis; its result informs the response assessment that P017 reads, but the design is not a predicate argument.

## 19. Executable check
`validate_n_of_1(d)` requires at least two periods of each condition, a sequence-generation method and a washout justified by the intervention's offset. It refuses a design for a condition declared unstable or progressive, refuses one without within-unit replication, and refuses a population claim from a single unit.

## 20. Falsifier
If treatment choices made by n-of-1 trials produced no better individual outcomes or adherence than open trial-and-error for the same chronic conditions, the design's claim to estimate individual effect usefully would be undermined.

## 21. Competency questions
- Is this condition and intervention suitable for an n-of-1 design?
- What is the estimated effect for this unit, and how certain?
- Were carryover and period effects controlled?

## 22. Axiom bindings
- A14 Causal-claim burden: the individual effect rests on declared assumptions (stability, no carryover beyond washout).
- A48 Causal role contextuality: exposure and outcome roles are declared for this unit and question.
- A49 Estimand declaration: the estimand is the individual's effect, stated as such.
- A53 Scale binding: conclusions are bound to the individual scale unless aggregated.

## 23. Source register
- S1: Guyatt G, Sackett D, Taylor DW, Chong J, Roberts R, Pugsley S, 1986, Determining optimal therapy: randomized trials in individual patients, New England Journal of Medicine 314(14):889 to 892.
- S2: Vohra S, Shamseer L, Sampson M et al., 2015, CONSORT extension for reporting N-of-1 trials (CENT) 2015 statement, BMJ 350:h1738.
- S3: Kravitz RL, Duan N, eds, and the DEcIDE Methods Center N-of-1 Guidance Panel, 2014, Design and Implementation of N-of-1 Trials: A User's Guide, AHRQ Publication No. 13(14)-EHC122-EF, Agency for Healthcare Research and Quality.
- S4: Shamseer L, Sampson M, Bukutu C et al., 2015, CONSORT extension for reporting N-of-1 trials (CENT) 2015: explanation and elaboration, BMJ 350:h1793.

## 24. Known gaps and limitations
Release finding: the label "Single-unit trial design" fits the definition, but the wording "ideally randomised, crossover" leaves non-randomized ABAB single-case designs (common in behavioural science) inside the class; the record accepts them with lower evidential weight. BCSOR:103 to BCSO:0261 Causal effect is apt, but BCSO:0261 says "for a declared population, unit"; the individual reading is allowed. No sourced numeric minimum number of periods is given; field 16 carries form rows only. Sources cited from knowledge, not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
