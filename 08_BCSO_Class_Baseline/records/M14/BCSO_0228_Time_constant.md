---
id: BCSO:0228
label: Time constant
module: M14
parent: Quality
constraints: A31, A39, A56
predicates: none
links:
  - BCSOR:011 BCSO:0030 | estimated by: a time constant is fitted from data by a declared estimator
  - BCSOR:066 BCSO:0213 | has boundary condition: a time constant holds only where its model is valid
  - BCSOR:094 BCSO:0276 | valid at scale: a time constant is stated for one timescale and level
---
# BCSO:0228 Time constant

## 1. Identity
ID BCSO:0228, label Time constant, module M14 Temporal Semantics, RC-3.0 parent Quality.
RC-3.0 definition: "Characteristic timescale describing rate of response or decay in a specified dynamic model."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A temporal quality defined inside a model: a parameter with unit of time. Parent Quality fits, and is the parent the sibling temporal qualities Rate of change BCSO:0224 and Persistence BCSO:0226 already use, with the caveat that this quality exists only relative to the "specified dynamic model". [authoring judgment]

## 3. Scope and distinctions
An instance names the model, the variable, τ with unit, and the regime in which it holds. The arterial Windkessel diastolic decay τ = R·C, and a drug's elimination constant with half-life t½ = τ·ln 2, are instances.
- Latency BCSO:0227: pure delay before any response; τ describes how fast the response proceeds once it has begun.
- Rate of change BCSO:0224: varies through a first-order response; τ is constant for the model.
- Duration BCSO:0222: an observed length; τ is a model parameter.
- Hysteresis BCSO:0286: path dependence; a system with hysteresis may have different τ in each direction.

## 4. Necessary conditions
- A specified dynamic model (first-order or a dominant mode of a higher-order model).
- A variable whose response or decay the model describes.
- A regime in which the model holds; outside it τ is undefined.

## 5. Required attributes
- `model_ref`, `variable_ref`, `value`, `unit`, `fit_method`, `fit_uncertainty`, `validity_regime`, `direction` (rise or decay, if they differ).

## 6. Connections
- is_a Quality (release parent, upper level), as for the sibling temporal qualities Rate of change BCSO:0224 and Persistence BCSO:0226.
- estimated by (BCSOR:011) BCSO:0030 Estimator: exponential fit to a decay curve.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: linear, single-compartment behaviour; fails with saturable elimination.
- valid at scale (BCSOR:094) BCSO:0276 Scale: a beat-to-beat τ and an hours-long refill τ describe different levels.

## 7. Domain profile bindings
Not warranted: a time constant is a model parameter without external codes; drug half-lives appear in pharmacology profiles as properties of named drugs, not of this class.

## 8. Physiological exemplar
In the two-element Windkessel model, aortic pressure in diastole decays exponentially with τ = R·C, peripheral resistance times arterial compliance [S1, high]; in healthy adults τ is on the order of one to two seconds [S1, low]. In first-order pharmacokinetics, half-life equals 0.693 times τ, and about 97 percent of a drug is eliminated after five half-lives [S2, high].

## 9. Failure and pathophysiology
Failures are model failures: applying a first-order τ to saturable (zero-order) elimination, to multi-compartment kinetics, or across a regime shift where the dynamics change [S2, high] [authoring judgment]. In haemorrhage, vasoconstriction raises R while volume loss changes effective C, so a τ fitted at baseline does not hold during shock. [authoring judgment]

## 10. Observables and measurement
Fitted from a step or decay response: time to 63 percent of a step change, or slope of the log-linear decay. Requires a clean response free of new inputs during the fit window. [authoring judgment]

## 11. Temporal behaviour
Constant within a regime by definition; changes when the model's parameters change (for example renal failure lengthens drug half-lives). [authoring judgment]

## 12. Clinical reasoning use
Question: how long until this response settles or this drug is gone? Dosing intervals, time to steady state, and the time to wait before reassessing a titration all follow from τ [S2, high]. The error from ignoring the class is reassessing before the system has reached its new level.

## 13. Intervention and pharmacological evidence
Time to steady state under constant infusion is about four to five half-lives, which is why loading doses are used when a target concentration is needed quickly [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
RC circuit time constant, and the exponential smoothing constant of a monitoring filter. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
First-order model τ·dx/dt + x = K·u. Step response x(t) = K·u·(1 − e^(−t/τ)); decay x(t) = x₀·e^(−t/τ). Half-life t½ = τ·ln 2. Windkessel: τ = R·C. [S1, high] [S2, high]

## 16. Parameters and ranges
- fraction of final change reached at one time constant | f_τ | 63.2 | percent | [S2, high]
- half-lives to reach about 97 percent of steady state or elimination | n_ss | 5 | dimensionless | [S2, high]
- Windkessel diastolic decay constant, healthy adult | τ_wk | about 1 to 2 | s | [S1, low]

## 17. Computational realization
A `TimeConstant` parameter {model_ref, variable_ref, value, unit, fit_uncertainty, validity_regime}. RT06 stores it with its model version; RT05 uses it to set reassessment times and to project responses; outside the declared validity regime RT05 marks projections as model-inadequate (A39). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Time constant in its release source basis or takes a model parameter as a direct argument.

## 19. Executable check
`validate_time_constant(tc)` requires a model reference, a unit of time, a fit method and a validity regime. It refuses a time constant with no model (the definition requires one), refuses use of the value outside its declared regime, and refuses a first-order τ for a drug flagged with saturable elimination.

## 20. Falsifier
If diastolic pressure decays in a given profile were systematically non-exponential, the single-τ Windkessel representation used here would be shown inadequate for that profile.

## 21. Competency questions
- In which model, and over which regime, is this time constant defined?
- How long until the response is effectively complete?
- Does the current state still lie inside the regime where τ was fitted?

## 22. Axiom bindings
- A31 Boundary-condition obligation: τ is valid only within its model and regime.
- A39 Model-error allowance: projections from τ need an inadequacy term.
- A56 Regime awareness: τ fitted in one regime must not be carried across a regime shift.

## 23. Source register
- S1: Westerhof N, Lankhaar JW and Westerhof BE, 2009, The arterial Windkessel, Medical and Biological Engineering and Computing 47(2), 131 to 141.
- S2: Rowland M and Tozer TN, 2010, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams and Wilkins, ISBN 978-0-7817-5009-7; elimination and half-life (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C036 reparented this class from "Temporal quality", which was not a class in the registry, to Quality, the parent its sibling temporal qualities Rate of change and Persistence already used, so the unexplained split is gone. The Windkessel τ value is graded low pending a confirmed population source.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
