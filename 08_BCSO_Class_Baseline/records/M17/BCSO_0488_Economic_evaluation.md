---
id: BCSO:0488
label: Economic evaluation
module: M17
parent: BCSO:0014
constraints: A38, A50, A51, A52
predicates: none
links:
  - BCSOR:088 BCSO:0266 | has objective: for example maximizing health gain from a fixed budget
  - BCSOR:093 BCSO:0273 | uses decision rule: compare the incremental cost-effectiveness ratio with a willingness-to-pay threshold
  - BCSOR:101 BCSO:0487 | derived from: costs of each alternative
  - BCSOR:101 BCSO:0491 | derived from: consequences measured as a health-adjusted time measure such as QALYs
  - BCSOR:103 BCSO:0493 | is about: the set of alternatives compared, including no intervention or usual care
  - BCSOR:086 BCSO:0264 | depends on assumption: costs and effects transfer from the trial or model setting to the decision setting
  - BCSOR:027 BCSO:0497 | results are moderated by the temporal discount factor applied to future costs and outcomes
  - BCSOR:025 BCSO:0835 | the evaluation contributes to a recommendation, alongside evidence and values
---
# BCSO:0488 Economic evaluation

## 1. Identity
ID BCSO:0488, label Economic evaluation, module M17 Decision, Objective & Value Semantics, release parent BCSO:0014 Process, tier 2.
Release definition (RC-3.0 draft): "A comparative analysis of alternative interventions in terms of both their costs and their consequences."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process (an analysis) that produces an information artifact, such as an incremental cost-effectiveness ratio and its uncertainty. Parent Process fits the activity. The record uses information relations (derived from, is about) because the definition reads as the analysis artifact (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names at least two alternatives, the costs and consequences of each, the perspective, the horizon, the discount rates and the decision rule. A cost-utility analysis of a sepsis resuscitation protocol versus usual care is one.
- Partial evaluations (cost analysis, outcome description of one option): not comparative, or not both costs and consequences [S1, high].
- Cost BCSO:0487: an input.
- Value of information BCSO:0275: the expected value of reducing uncertainty in the evaluation. Test: VOI is a downstream analysis of an evaluation.
- Decision rule BCSO:0273: the rule applied to the evaluation's output.

## 4. Necessary conditions
- Two or more alternatives (one may be no intervention or usual care).
- Costs of each alternative.
- Consequences of each alternative.
- A comparison of both together (incremental analysis).

## 5. Required attributes
- `alternatives[]`, `costs[]`, `consequences[]` with measure (QALY, life-years, natural units), `type` (cost-effectiveness, cost-utility, cost-benefit, cost-minimization), `perspective`, `horizon`, `discount_rates`, `decision_rule` and threshold, `uncertainty_analysis` (deterministic, probabilistic), `data_sources`.

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- has objective (BCSOR:088) BCSO:0266 Objective.
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule.
- derived from (BCSOR:101) BCSO:0487 Cost and BCSO:0491 Health-adjusted time measure.
- is about (BCSOR:103) BCSO:0493 Intervention option set.
- depends on assumption (BCSOR:086) BCSO:0264 Transportability assumption.
- moderated by (BCSOR:027) BCSO:0497 Temporal discount factor.
- contributes to (BCSOR:025) BCSO:0835 Recommendation.

## 7. Domain profile bindings
Not warranted: economic evaluation has reporting standards (CHEERS) but no terminology code; jurisdiction-specific reference cases belong in a health-economics profile.

## 8. Physiological exemplar
Not a physiological process. Clinical case: the ProMISe trial of early goal-directed therapy for septic shock found no mortality benefit and higher costs than usual care, so EGDT was not cost-effective [S4, moderate]. The incremental cost-effectiveness ratio ICER = ΔC / ΔE is compared with a threshold; NICE generally uses a range of £20,000 to £30,000 per QALY gained [S3, high].

## 9. Failure and pathophysiology
Reasoning failures: comparing against an inappropriate or dominated comparator; reporting average rather than incremental ratios; omitting uncertainty; transferring results across health systems with different prices and practice (A50) [S1, high]. A single ICER hides distributional and ethical trade-offs (A52) [authoring judgment].

## 10. Observables and measurement
Outputs: incremental costs and effects, ICER, net monetary benefit, cost-effectiveness acceptability curve from probabilistic sensitivity analysis [S1, high]. Reporting follows the CHEERS checklist [S5, high].

## 11. Temporal behaviour
The horizon should capture all relevant differences, often lifetime. Results depend on discount rates and change as prices fall (generic entry) or evidence accrues [S2, high].

## 12. Clinical reasoning use
Question: does the extra benefit justify the extra cost compared with the next best option? It informs adoption and reimbursement, not bedside choice for one patient. Ignoring it in policy displaces more valuable care. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Trial-based economic evaluation alongside ProMISe found protocolized early goal-directed therapy not cost-effective compared with usual care [Evidence: RCT] [S4, moderate].

## 14. Non-biological realization
Cost-benefit comparison of model or architecture alternatives: accuracy gain per unit of inference cost against a declared willingness to pay [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Alternatives a_i with expected cost C_i and effect E_i. Remove dominated options (higher C and lower E), and extendedly dominated ones. Then ICER_i = (C_i − C_{i−1}) / (E_i − E_{i−1}) along the frontier. Net monetary benefit NMB_i = λ · E_i − C_i for willingness to pay λ; choose argmax_i E[NMB_i] [S1, high].

## 16. Parameters and ranges
- NICE cost-effectiveness threshold range | lambda_NICE | 20000 to 30000 | GBP per QALY | [S3, high]
- NICE discount rate for costs and health effects | r_NICE | 3.5 | percent per year | [S3, high]

## 17. Computational realization
An `EconomicEvaluation` artifact `{alternatives, costs, effects, perspective, horizon, discount, frontier, ICERs, NMB, PSA_samples, provenance}`. RT04 (type and unit checker) refuses ICERs mixing currencies or effect measures; RT05 (semantic validator) refuses an ICER against a dominated comparator; RT12 (provenance and replay) stores model and input versions. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Economic evaluation in its source basis, and its output informs policy objectives rather than any predicate argument.

## 19. Executable check
`check_evaluation(e)` refuses an evaluation with one alternative, refuses one with costs but no consequences or the reverse, and refuses an ICER computed against a dominated option.

## 20. Falsifier
If an evaluation's recommended option, under its own inputs, rule and threshold, had lower expected net monetary benefit than another option, the evaluation was computed wrongly.

## 21. Competency questions
- Which alternatives are compared, and is any dominated?
- What is the incremental cost per unit of effect, and how uncertain is it?
- Do the costs and effects transfer to this setting?

## 22. Axiom bindings
- A38 Goal plurality: health gain and cost are distinct objectives combined by a declared rule.
- A50 Transportability burden: results from one setting need stated assumptions to apply elsewhere.
- A51 Decision objective explicitness: the objective, perspective and threshold must be explicit.
- A52 Value plurality: a single ICER is not value-neutral; equity and other values sit outside it.

## 23. Source register
- S1: Drummond MF, Sculpher MJ, Claxton K, Stoddart GL and Torrance GW, 2015, Methods for the Economic Evaluation of Health Care Programmes, 4th edition, Oxford University Press; page to confirm.
- S2: Sanders GD, Neumann PJ, Basu A et al., 2016, Recommendations for conduct, methodological practices, and reporting of cost-effectiveness analyses: Second Panel on Cost-Effectiveness in Health and Medicine, JAMA 316(10):1093 to 1103.
- S3: National Institute for Health and Care Excellence, 2022, NICE health technology evaluations: the manual, process and methods guide PMG36.
- S4: Mouncey PR, Osborn TM, Power GS et al., 2015, Trial of early, goal-directed resuscitation for septic shock (ProMISe), New England Journal of Medicine 372(14):1301 to 1311; economic findings to confirm.
- S5: Husereau D, Drummond M, Augustovski F et al., 2022, Consolidated Health Economic Evaluation Reporting Standards 2022 (CHEERS 2022) statement, BMJ 376:e067975.

## 24. Known gaps and limitations
Release finding: parent Process conflicts with the definition, which describes "a comparative analysis" (more naturally an information content entity). The record uses information relations BCSOR:101 and BCSOR:103 from a process. "Alternative interventions" excludes comparison against no intervention unless no action counts as an intervention; the Intervention option set BCSO:0493 definition includes no action, which resolves this. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
