---
id: BCSO:0499
label: Incremental cost-effectiveness ratio
module: M17
parent: Information content entity
constraints: A38, A43, A51, A52
predicates: none
links:
  - BCSOR:101 BCSO:0487 | derived from: the difference in costs between the alternatives
  - BCSOR:101 BCSO:0491 | derived from: the difference in effects, commonly QALYs gained
  - BCSOR:101 BCSO:0488 | derived from: the economic evaluation whose incremental analysis produces the ratio
  - BCSOR:103 BCSO:0480 | is about: the ratio is defined against a named comparator, the next best non-dominated alternative
  - BCSOR:032 BCSO:0104 | has uncertainty: joint uncertainty in incremental cost and effect, shown on the cost-effectiveness plane
---
# BCSO:0499 Incremental cost-effectiveness ratio

## 1. Identity
ID BCSO:0499, label Incremental cost-effectiveness ratio, module M17 Decision, Objective & Value Semantics, release parent Information content entity (upper level), RC-3.0 Tier 3.
Definition: "The difference in cost between two alternatives divided by the difference in their outcomes."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity: a derived quantity with units of currency per unit of outcome. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: cost per QALY gained of a sepsis protocol versus usual care; cost per life-year gained; cost per case detected [S1, high].
- Economic evaluation BCSO:0488: the analysis; the ICER is one of its outputs.
- Cost BCSO:0487: an input.
- Average cost-effectiveness ratio (cost / effect of one option alone) is not incremental and misleads choice [S1, high].
- Net monetary benefit: λ·ΔE − ΔC, a linear transform that avoids ratio problems; equivalent for decisions at a given threshold [S3, high].
- Decision threshold BCSO:0130: the willingness to pay against which the ICER is compared; the threshold is not part of the ratio.

## 4. Necessary conditions
- Two alternatives (one may be usual care or no intervention).
- Costs and outcomes for both, in common units and perspective.
- A non-zero difference in outcomes. When ΔE is near zero or negative the ratio is undefined or misleading, and dominance or net benefit is reported instead [S1, high].

## 5. Required attributes
- `intervention_ref`, `comparator_ref`, `delta_cost` with currency and price year, `delta_effect` with measure (QALY, life-year), `icer` value, `quadrant` (NE, SE dominant, NW dominated, SW), `perspective`, `horizon`, `discount_rates`, `uncertainty` (confidence region, acceptability curve), `evaluation_ref`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- derived from (BCSOR:101) BCSO:0487 Cost, BCSO:0491 Health-adjusted time measure and BCSO:0488 Economic evaluation.
- is about (BCSOR:103) BCSO:0480 Comparator.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.

## 7. Domain profile bindings
Health technology assessment profile: NICE reference case (QALYs, 3.5 percent discounting, £20,000 to £30,000 per QALY range) [S2, high]. Other jurisdictions declare their own reference case.

## 8. Physiological exemplar
Not a physiological quantity. Clinical case: the ProMISe trial's economic evaluation found that protocolised early goal-directed resuscitation for septic shock did not improve outcomes and increased costs compared with usual care, so it was not cost-effective at NICE thresholds; when an intervention costs more with no gain the ICER is not a meaningful number and the option is dominated or nearly so [S4, moderate]. [authoring judgment]

## 9. Failure and pathophysiology
Failures: ratios against a dominated or inappropriate comparator; negative ICERs reported without saying which quadrant (cost-saving and better, or costlier and worse, give the same sign); ratios with ΔE near zero, which explode; point ICERs without uncertainty; mixing price years or currencies [S1, high] [S5, high].

## 10. Observables and measurement
ΔC and ΔE with their joint distribution from probabilistic sensitivity analysis; the cost-effectiveness plane; the cost-effectiveness acceptability curve; net monetary benefit at stated thresholds [S1, high] [S5, high].

## 11. Temporal behaviour
Changes as prices change (for example generic entry), as evidence on effects accrues, and with the horizon and discount rate chosen. [authoring judgment]

## 12. Clinical reasoning use
Question: how much extra does each extra unit of health gained cost, compared with the next best option? It informs adoption and reimbursement policy, not one patient's care. Ignoring it in policy displaces care that would have produced more health per unit spent. [authoring judgment]

## 13. Intervention and pharmacological evidence
Health technology assessment agencies compare ICERs with a threshold range in adoption decisions, for example NICE's £20,000 to £30,000 per QALY [Evidence: guideline] [S2, high].

## 14. Non-biological realization
Marginal compute or engineering cost per unit capability or safety gain when choosing between model versions: (cost_B − cost_A) / (score_B − score_A), compared with a declared willingness to pay, with the same failures when the gain is near zero. Mapping kind: identity/reuse (the same arithmetic object); TM0. [authoring judgment]

## 15. Mathematical representation
ICER = (C_1 − C_0) / (E_1 − E_0) = ΔC / ΔE, defined for ΔE ≠ 0 [S1, high]. Adopt option 1 if ΔE > 0 and ICER < λ, equivalently NMB = λ·ΔE − ΔC > 0 [S3, high]. Quadrant by sign of (ΔE, ΔC). Over several options, compute ICERs sequentially along the efficiency frontier after removing dominated and extendedly dominated options [S1, high].

## 16. Parameters and ranges
- NICE cost-effectiveness threshold range | lambda_NICE | 20000 to 30000 | GBP per QALY | [S2, high]
- NICE discount rate for costs and health effects | r_NICE | 3.5 | percent per year | [S2, high]
- historically cited US threshold, argued by its source to be outdated | lambda_US_hist | 50000 | USD per QALY | [S6, moderate]

## 17. Computational realization
An `ICER` value object `{delta_cost, currency, price_year, delta_effect, effect_unit, quadrant, comparator_ref, psa_samples}`. RT04 (type and unit checker) refuses ratios mixing currencies, price years or effect measures; RT05 (semantic validator) refuses an ICER against a dominated comparator or with ΔE = 0 and refuses a negative ICER without quadrant; RT12 (provenance and replay) pins model and input versions. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names the incremental cost-effectiveness ratio in its source basis; it feeds policy-level decision rules outside the 18 runtime predicates.

## 19. Executable check
`validate_icer(x)` requires both alternatives, currency, price year and effect unit. It refuses ΔE = 0, refuses a negative ratio without a quadrant label, refuses a comparator that is dominated, and refuses comparison with a threshold in a different currency or effect unit.

## 20. Falsifier
If, for some pair of options, adopting the one with ICER below λ yielded lower net monetary benefit at λ than the alternative (with ΔE > 0), the record's decision equivalence would be wrong; this can happen only through a calculation error, so the falsifier tests computation, not concept.

## 21. Competency questions
- What is the incremental cost per QALY of this option versus the next best, and in which quadrant?
- Is the comparator dominated?
- How likely is the option to be cost-effective at the declared threshold?

## 22. Axiom bindings
- A38 Goal plurality: cost and health are distinct objectives combined by a declared rule.
- A43 Unit compatibility: currency, price year and effect unit must match across the ratio and the threshold.
- A51 Decision objective explicitness: perspective, objective and threshold are explicit.
- A52 Value plurality: a single ICER is not value-neutral; equity and other values sit outside it.

## 23. Source register
- S1: Drummond MF, Sculpher MJ, Claxton K, Stoddart GL, Torrance GW, 2015, Methods for the Economic Evaluation of Health Care Programmes, 4th edition, Oxford University Press; page to confirm.
- S2: National Institute for Health and Care Excellence, 2022, NICE health technology evaluations: the manual, process and methods guide PMG36.
- S3: Stinnett AA, Mullahy J, 1998, Net health benefits: a new framework for the analysis of uncertainty in cost-effectiveness analysis, Medical Decision Making 18(2 Suppl):S68 to S80.
- S4: Mouncey PR, Osborn TM, Power GS et al., 2015, Protocolised Management In Sepsis (ProMISe): a multicentre randomised controlled trial of the clinical effectiveness and cost-effectiveness of early, goal-directed, protocolised resuscitation for emerging septic shock, Health Technology Assessment 19(97); figures to confirm.
- S5: Black WC, 1990, The CE plane: a graphic representation of cost-effectiveness, Medical Decision Making 10(3):212 to 214.
- S6: Neumann PJ, Cohen JT, Weinstein MC, 2014, Updating cost-effectiveness: the curious resilience of the $50,000-per-QALY threshold, New England Journal of Medicine 371(9):796 to 797.

## 24. Known gaps and limitations
Release finding: the definition says "two alternatives" and "their outcomes" without saying that the comparator should be the next best non-dominated option, or that the ratio is undefined when outcomes do not differ; the record adds both. No relation joins the ratio to the threshold it is compared with (BCSO:0130 Decision threshold); wanted relation "compared against / comparison basis for". BCSOR:101 derived from BCSO:0488 points at a process (Economic evaluation's release parent is Process, itself a release finding in that record). The US threshold figures are conventions, not policy, graded moderate. Sources cited from knowledge, not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
