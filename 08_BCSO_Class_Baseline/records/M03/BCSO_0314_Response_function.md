---
id: BCSO:0314
label: Response function
module: M03
parent: Information content entity
constraints: A31, A34, A43
predicates: none
links:
  - BCSOR:103 BCSO:0032 | is about: a response function describes a component such as an effector
  - BCSOR:117 BCSO:0312 | has quality: the function's local slope is its gain
  - BCSOR:118 BCSO:0305 | has member: its shape parameters (midpoint, maximum, slope) are parameters
  - BCSOR:066 BCSO:0213 | the function holds only over a declared input range
  - BCSOR:102 BCSO:0147 | indicator of: the function is what an expected response is computed from
  - BCSOR:041 BCSO:0021 | requires precondition: reading a response off the curve needs the current operating point
---
# BCSO:0314 Response function

## 1. Identity
ID BCSO:0314, label Response function, module M03 Regulation & Control, parent Information content entity (upper level).
Definition: "A relation mapping input magnitude to output magnitude for a component, e.g. transfer, activation or concentration–response function."
RC-3.0 draft class, Tier 1. Development record; the release definition controls.

## 2. Ontological category
An information content entity: a declared mapping. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance declares an input quantity with unit, an output quantity with unit, a functional form with parameters, and the input range over which it was fitted. Most physiological instances are sigmoid, and sigmoid on a log-input scale for concentration [S1, high].
- Gain BCSO:0312: the derivative of this function at a point, not the function.
- Concentration-response relationship BCSO:0520 (Tier 1, M20): the child class for an agent's concentration against effect in one system; it inherits this class's structure and adds EC50 and E_max.
- Exposure-response relationship BCSO:0582 (Tier 1, M21): relates an exposure metric to effect, parented under Causal model, and typically fitted across subjects rather than within one system.
- Dynamical model BCSO:0303: specifies evolution in time; a response function is static (or quasi-static), with dynamics added separately.
- Expected response BCSO:0147: a prediction for a particular case, read off a response function.

## 4. Necessary conditions
- Declared input and output quantities with units (A34, A43).
- A single-valued mapping over a declared input range (hysteresis requires two branches, which must be declared separately).
- Fitted or specified parameters, with the range of validity (A31).

## 5. Required attributes
- `input` (quantity, unit, scale), `output` (quantity, unit), `form` (Hill, linear, exponential, piecewise), `parameters[]` with uncertainty, `valid_input_range`, `system_context` (preparation, population), `time`.

## 6. Connections
- is_a Information content entity (upper level).
- is about (BCSOR:103) BCSO:0032 Effector: the component whose input-output behaviour it describes (also sensors and controllers).
- has quality (BCSOR:117) BCSO:0312 Gain: the slope at a point.
- has member (BCSOR:118) BCSO:0305 Parameter: E_max, EC50, Hill slope, threshold.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the input range it was fitted over.
- indicator of (BCSOR:102) BCSO:0147 Expected response: predictions are read off it.
- requires precondition (BCSOR:041) BCSO:0021 Operating point: the current input position fixes which part of the curve applies.
- Incoming: Concentration-response relationship BCSO:0520 is its child in M20; Sensor BCSO:0029 and Receptor BCSO:0635 have transfer curves of this kind.

## 7. Domain profile bindings
Not warranted: a response function is a fitted relation declared per component and per preparation, with no terminology code to bind.

## 8. Physiological exemplar
The carotid baroreceptor transfer function: firing rate (and resulting reflex pressure change) against carotid sinus pressure is sigmoid, with threshold near 60 mmHg, maximal slope near the normal operating pressure of about 100 mmHg, and saturation near 180 mmHg [S2, high]. Pharmacological: the vasoconstrictor response of a vessel to noradrenaline is sigmoid in log concentration, with a Hill slope near 1 for simple occupancy-driven responses [S1, high].

## 9. Failure and pathophysiology
Linearizing a sigmoid outside the region where it is nearly linear: a dose step that doubles the input gives little extra output at the plateau and a large one near EC50 [S1, high]. Using a response function from an isolated preparation in a patient whose receptors are desensitized or whose acidaemia has reduced effector responsiveness, without refitting [S3, moderate]. Ignoring that receptor reserve makes the tissue response curve left-shifted relative to the occupancy curve, so an occupancy-based prediction underestimates effect [S1, high].

## 10. Observables and measurement
Measured by stepping the input across its range and recording output at each step after steady state, then fitting the form; reported with E_max, EC50 (or threshold and saturation for a transfer curve), slope, and the preparation used (A44) [S1, high].

## 11. Temporal behaviour
A static curve, valid only once each step has reached steady state; measuring before steady state flattens the apparent curve and biases EC50 upward. For a dynamic component the static curve is complemented by a frequency response [S4, high] [authoring judgment].

## 12. Clinical reasoning use
Question: where on the curve is this patient, and what will the next input step buy? The error from ignoring it is linear thinking about a saturating system, for example expecting the same pressure rise from each successive noradrenaline increment [authoring judgment].

## 13. Intervention and pharmacological evidence
Titration protocols assume a monotone response function and small steps: the Surviving Sepsis Campaign recommends noradrenaline as first-line vasopressor titrated to a MAP of 65 mmHg, with vasopressin added rather than escalating noradrenaline indefinitely, which is a response-function argument about the plateau of the first agent [Evidence: guideline] [S5, high]. Adding an agent with a different target shifts the achievable curve rather than climbing the same one [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
Activation functions of a network, and the transfer functions of modules: the logistic activation is the same Hill function with n = 1 in logit form. Mapping kind: formal; TM0. [authoring judgment]

## 15. Mathematical representation
y = R(u; theta) with u the input magnitude and theta the shape parameters. Hill/sigmoid form: E(C) = E0 + (E_max − E0) C^n / (EC50^n + C^n), with n the Hill slope and EC50 the input giving half-maximal effect; on a log-concentration axis this is a symmetric sigmoid with maximal slope at C = EC50 [S1, high]. Logistic transfer form, used for baroreceptor curves: y(P) = y_min + (y_max − y_min) / (1 + exp(k (P − P_50))), with gain dy/dP maximal at P = P_50 and equal to −k (y_max − y_min)/4 there [S2, high] [S4, high]. Linearization at an operating point u0: y ≈ R(u0) + G (u − u0), with G the gain of BCSO:0312, valid only where the second derivative is small (A31).

## 16. Parameters and ranges
- half-maximal effective concentration | EC50 | agent and tissue specific | concentration (for example nmol/L) | [S1, high]
- maximal effect of the system to this input | E_max | agent and tissue specific | output unit of the component | [S1, high]
- Hill slope | n | about 1 for simple occupancy; commonly 0.8 to 2 | dimensionless | [S1, moderate]
- baroreceptor curve midpoint pressure | P_50 | about 100 | mmHg | [S2, high]
- baroreceptor curve threshold | P_thr | about 60 | mmHg | [S2, high]
- baroreceptor curve saturation | P_sat | about 180 | mmHg | [S2, high]

## 17. Computational realization
A `ResponseFunction` object: form, parameters with uncertainty, input and output units, validity range, preparation. RT05 evaluates it to predict effect; RT07 compares observed with predicted response; RT03 refuses extrapolation outside the validity range unless the caller accepts a flag (A31, A39). The same object serves pharmacodynamic and reflex curves, so a dose-response case test and a baroreflex test read one structure. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It supplies the expected-response term used by P017 ReassessmentRequired (a response outside the expected window or magnitude) and by P018 MechanismMatched (the rationale's predicted direction and size). [authoring judgment]

## 19. Executable check
`evaluate(response_function, u)` returns a predicted output with units and an uncertainty. It refuses an input outside the declared validity range without an out-of-range flag, refuses a unit-incompatible input (A43), and refuses to fit a curve from points taken before each step reached steady state.

## 20. Falsifier
If measured outputs across the declared input range departed from the fitted curve by more than its stated uncertainty, with the system otherwise unchanged, the function is wrong for that component. If a component's output depended on the path of the input rather than only its current value, the single-valued requirement fails and the component needs a hysteresis representation, not a response function.

## 21. Competency questions
- What output does this input predict for this component, with what uncertainty?
- Where on the curve is the current operating point: threshold, steep region or plateau?
- Was the curve fitted in a preparation and population that this patient resembles?

## 22. Axiom bindings
- A31 Boundary-condition obligation: a fitted function must declare the input range over which it holds.
- A34 Semantic determinacy: input and output quantities, units and value domains must be declared.
- A43 Unit compatibility: inputs must match the units the function was fitted in.

## 23. Source register
- S1: Brunton LL, Knollmann BC and Hilal-Dandan R (editors), 2017, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; pharmacodynamics, concentration-effect relationships and receptor reserve; edition and page to confirm.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; baroreceptor reflex, pressure-firing relation; page to confirm.
- S3: Smith BS et al., 2012, Introduction to drug pharmacokinetics in the critically ill patient, Chest 141(5):1327 to 1336, doi:10.1378/chest.11-1396.
- S4: Khoo MCK, 2018, Physiological Control Systems: Analysis, Simulation, and Estimation, 2nd edition, Wiley-IEEE Press; static characteristics and the logistic baroreflex curve; edition and page to confirm.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143, doi:10.1097/CCM.0000000000005337.

## 24. Known gaps and limitations
The class is the parent of Concentration-response relationship BCSO:0520 (M20), written concurrently; the two records must agree that EC50, E_max and Hill slope are parameters of this form, and the symbols here are chosen to be readable by a dose-response case test. The definition says "for a component", which excludes whole-organism exposure-response relations; BCSO:0582 is therefore parented elsewhere, and the boundary between the two should be stated in the release notes. Hysteresis is excluded by the single-valued requirement added in field 4, which the definition does not mention.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
