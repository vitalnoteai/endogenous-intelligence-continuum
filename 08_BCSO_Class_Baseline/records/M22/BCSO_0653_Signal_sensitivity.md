---
id: BCSO:0653
label: Signal sensitivity
module: M22
parent: Quality
constraints: A02, A42, A56
predicates: none
links:
  - BCSOR:117 BCSO:0635 | quality of: sensitivity inheres in the receiver through its receptors and cascade
  - BCSOR:102 BCSO:0520 | indicator of: the position and slope of the concentration-response relation express the sensitivity
  - BCSOR:111 BCSO:0652 | inhibited by: a resistant state reduces the receiver's sensitivity
  - BCSOR:027 BCSO:0648 | moderated by: a permissive background signal sets how sensitive the receiver is to the other messenger
---
# BCSO:0653 Signal sensitivity

## 1. Identity
ID BCSO:0653, label Signal sensitivity, module M22 Signalling & Neuromodulation, parent Quality (upper-level; RC-3.0 draft addition, Tier 2).
Definition: "Magnitude of receiver response per unit messenger, characterised by the position and slope of the concentration-response relation."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality of a receiver with respect to a named messenger and response. Upper-level parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance names messenger, receiver, response measure, and the EC50 and slope that characterise it: the EC50 of noradrenaline for isolated arterial contraction; the insulin concentration giving half-maximal glucose disposal.
- Potency BCSO:0530: a property of the agent (concentration needed for a given effect). Sensitivity is stated of the receiver; the same EC50 can be read either way, and the record requires the bearer to be named.
- Signal resistance BCSO:0652: a state of reduced sensitivity; this class is the graded quality itself.
- Signal amplification BCSO:0651: a cascade property contributing to sensitivity.
- Gain BCSO:0312: the local slope; sensitivity includes position (EC50) as well as slope.

## 4. Necessary conditions
- A named messenger, receiver and response measure.
- Characterisation by the position (EC50 or threshold) and slope of the relation; a single point is not sensitivity.

## 5. Required attributes
- `messenger_ref`, `receiver_ref`, `response measure` with unit, `EC50` with unit (A42), `Hill slope`, `E_max`, `conditions`, `time` (A02).

## 6. Connections
- quality of (BCSOR:117) BCSO:0635 Receptor: receptor number, affinity and coupling are where sensitivity resides.
- indicator of (BCSOR:102) BCSO:0520 Concentration-response relationship: the relation is the evidence from which sensitivity is read.
- inhibited by (BCSOR:111) BCSO:0652 Signal resistance: a resistant receiver has lower sensitivity.
- moderated by (BCSOR:027) BCSO:0648 Permissive effect: glucocorticoid availability sets vascular sensitivity to catecholamines.

## 7. Domain profile bindings
Not warranted: sensitivity is a quantitative property characterised by parameters rather than a codeable clinical entity in a terminology.

## 8. Physiological exemplar
Vascular sensitivity to catecholamines varies with state: it falls in prolonged shock and with acidosis, and rises with glucocorticoid replacement, so the dose of noradrenaline needed for a given mean arterial pressure differs between patients and over time in one patient [S1, moderate] [S2, moderate]. In septic shock, noradrenaline is titrated to a mean arterial pressure target of 65 mmHg, which is in effect titration against unknown individual sensitivity [S3, high].

## 9. Failure and pathophysiology
Reduced sensitivity gives nonresponse at usual exposures; increased sensitivity (for example receptor upregulation after chronic beta-blockade withdrawal) gives exaggerated responses [S2, high]. Reasoning fails when a dose is transferred between patients or across time without allowing for changed sensitivity [authoring judgment].

## 10. Observables and measurement
Fitted from a concentration-response or dose-response series: EC50 (or ED50) with unit, Hill slope, E_max, with confidence intervals; clinically approximated by the agent dose needed to reach a target [S2, high].

## 11. Temporal behaviour
Sensitivity changes over minutes (desensitization), hours to days (receptor regulation) and with acute conditions such as acidosis and hypoxia, so it must be re-estimated rather than assumed stable [S2, high].

## 12. Clinical reasoning use
Question: how much messenger does this receiver need now for the target response? Ignoring sensitivity converts titration into guessing, and hides that a rising requirement is information about the receiver, not only about severity [S3, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Titration to a physiological target rather than to a fixed dose is the guideline approach for vasopressors, which is the practical consequence of unknown individual sensitivity [Evidence: guideline] [S3, high]. Correcting acidosis and replacing glucocorticoid are interventions aimed at sensitivity rather than at the messenger [Evidence: expert consensus] [S1, moderate].

## 14. Non-biological realization
Per-module responsiveness to a control variable: the effective coefficient on a broadcast hyperparameter, which differs between modules and over training [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
E(c) = E_max·c^n / (c^n + EC50^n); sensitivity is the pair (EC50, n) with E_max, and the local slope at concentration c is dE/dc = n·E_max·EC50^n·c^(n−1)/(c^n + EC50^n)^2. Lower EC50 means higher sensitivity. [S2, high]

## 16. Parameters and ranges
- half-maximal effective concentration of the messenger at this receiver | EC50 | agent- and tissue-specific; fitted from the series | nmol/L | [S2, high]
- Hill slope of the concentration-response relation | n_H | about 1 for a simple one-site system | dimensionless | [S2, high]
- mean arterial pressure target used when titrating noradrenaline in septic shock | MAP_target | 65 | mmHg | [S3, high]

## 17. Computational realization
A parameter set `{messenger, receiver, EC50, n, E_max, conditions, fitted_at}` attached to the receiver. RT04 refuses an EC50 without a unit; RT05 refuses a sensitivity claim fitted from fewer than three concentrations; RT07 recomputes required exposure from the current estimate rather than from a stored default. [authoring judgment]

## 18. Predicate roles
No predicate names Signal sensitivity in its source basis. The estimated sensitivity is what makes an exposure "adequate", so it underlies P017 ReassessmentRequired and the exposure test in P018 MechanismMatched [S4, high]. [authoring judgment]

## 19. Executable check
`validate_sensitivity(s)` refuses an estimate with no unit on EC50, refuses one fitted from a single concentration, and refuses transferring an EC50 across declared conditions (for example normal to acidotic) without a stated adjustment.

## 20. Falsifier
If the fitted relation failed to predict the response at an untested concentration within its stated uncertainty, the sensitivity estimate for that receiver and condition is wrong.

## 21. Competency questions
- What concentration of this messenger gives half the maximal response here?
- Has sensitivity changed since the last estimate, and in which direction?

## 22. Axiom bindings
- A02 State-time binding: sensitivity is time-indexed and re-estimated.
- A42 Measurement determinacy: EC50 and response carry quantity kind, value and unit.
- A56 Regime awareness: sensitivity differs between physiological regimes such as acidosis and normal pH.

## 23. Source register
- S1: Lambden S, Creagh-Brown BC, Hunt J, Summers C, Forni LG, 2018, Definitions and pathophysiology of vasoplegic shock, Critical Care 22(1):174.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter; edition and page to confirm.
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P017 and P018.

## 24. Known gaps and limitations
Sensitivity and potency are two readings of the same fitted parameters differing only in which side is held fixed, which the release does not state; both classes exist and the record resolves the overlap by requiring the bearer. The parent is the upper-level label Quality, so the class reaches the graph only through links. No in-scope relation expresses "has EC50", so the parameter lives in field 16 rather than as a node.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
