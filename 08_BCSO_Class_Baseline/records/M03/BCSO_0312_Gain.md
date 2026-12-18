---
id: BCSO:0312
label: Gain
module: M03
parent: BCSO:0240
constraints: A42, A43, A45
predicates: none
links:
  - BCSOR:117 BCSO:0314 | quality of: gain is the local slope of a response function
  - BCSOR:041 BCSO:0021 | requires precondition: a gain value holds only at a stated operating point
  - BCSOR:121 BCSO:0031 | modulates: gain sets how strongly a controller converts error into action
  - BCSOR:025 BCSO:0042 | contributes to: higher gain produces greater control effort for the same error
  - BCSOR:102 BCSO:0029 | indicator of: sensor gain is the slope of a sensor's transfer curve
  - BCSOR:079 BCSO:0242 | gain carries a unit, which is the output unit over the input unit
---
# BCSO:0312 Gain

## 1. Identity
ID BCSO:0312, label Gain, module M03 Regulation & Control, parent BCSO:0240 Quantity kind.
Definition: "The ratio of change in output to change in input of a component or loop at a stated operating point."
RC-3.0 draft class, Tier 1. Development record; the release definition controls.

## 2. Ontological category
As a quantity kind it is the dimensional kind "output per input"; the particular number for a component at an operating point is a quantity value (BCSO:0241) of that kind. Parent fits on that reading, though most uses in the records are of values rather than of the kind. [authoring judgment]

## 3. Scope and distinctions
An instance names a component or loop, an input and an output with units, an operating point, and a value. Baroreflex sensitivity expressed as change in R-R interval per mmHg (ms/mmHg) is an instance [S1, high]. Gain is local: on a sigmoid response function it is maximal at the midpoint and falls to zero at both plateaus [S2, high].
- Loop gain BCSO:0313: gain taken around a closed loop; the child class.
- Response function BCSO:0314: the whole input-output map; gain is its derivative at a point.
- Potency BCSO:0530 (Tier 1, M20) and Efficacy BCSO:0521 (Tier 1, M20): position and maximum of a concentration-response curve; gain is its steepness at a concentration.
- Gain modulation BCSO:0631 (Tier 1, M22): the process of changing gain multiplicatively; this class is the quantity it changes.
- Control effort BCSO:0042: the magnitude of action produced; gain is the conversion factor from error to action.

## 4. Necessary conditions
- Declared input and output quantities with units (A42).
- A stated operating point; without it the number is not interpretable on a nonlinear curve.
- Measured or modeled as a ratio of changes, not of absolute levels.

## 5. Required attributes
- `component_or_loop_ref`, `input_quantity` and unit, `output_quantity` and unit, `operating_point`, `value`, `method` (open or closed loop, provocation or spontaneous), `population_context` (A45), `time`.

## 6. Connections
- is_a BCSO:0240 Quantity kind (parent).
- quality of (BCSOR:117) BCSO:0314 Response function: gain is the local slope dy/du of that function.
- requires precondition (BCSOR:041) BCSO:0021 Operating point: a gain value is defined only at a stated point.
- modulates (BCSOR:121) BCSO:0031 Controller: gain sets the controller's error-to-action conversion.
- contributes to (BCSOR:025) BCSO:0042 Control effort: for a given error, effort scales with gain.
- indicator of (BCSOR:102) BCSO:0029 Sensor: a sensor's gain is the slope of its transfer curve, and a flat region means the sensor is blind there.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: for example ms/mmHg, or dimensionless where input and output share a unit.
- Incoming: Loop gain BCSO:0313 is a child; Gain modulation BCSO:0631 changes it; Modulation BCSO:0525 acts on it.

## 7. Domain profile bindings
Baroreflex sensitivity is reported in published method-specific ways (phenylephrine, sequence, spectral alpha index) rather than through a terminology code; binding is to the method, not to a code [S1, high].

## 8. Physiological exemplar
Baroreflex gain measured as change in R-R interval per mmHg of systolic pressure: healthy adults roughly 10 to 20 ms/mmHg, falling with age and after myocardial infarction, where values below about 3 ms/mmHg mark high risk [S1, high] [S3, moderate]. Carotid sinus baroreceptor firing against pressure is sigmoid, with maximal gain near the normal operating pressure of about 100 mmHg and near-zero gain below about 60 and above about 180 mmHg [S2, high].

## 9. Failure and pathophysiology
Gain falls with age, diabetes and heart failure, so the same disturbance produces a larger excursion [S1, high] [S3, moderate]. Gain reported without its operating point is the commonest technical error: a baroreflex gain measured at MAP 100 mmHg does not apply at MAP 55 mmHg, where the receptors are on the lower plateau and gain is near zero, which is part of why the deep hypotensive patient corrects poorly [S2, high] [authoring judgment]. Excessive gain causes oscillation, which belongs to loop gain BCSO:0313.

## 10. Observables and measurement
Baroreflex: phenylephrine bolus method (slope of R-R interval against rising systolic pressure, ms/mmHg); spontaneous sequence method; spectral alpha index. Methods do not agree numerically, so the method must travel with the number (A44) [S1, high]. For a sensor or effector in general: step or sinusoidal input, slope of output change at the operating point.

## 11. Temporal behaviour
Static gain is the steady-state ratio; dynamic gain varies with input frequency, falling above the loop's bandwidth. Vagal baroreflex gain is expressed within a beat, sympathetic within seconds [S4, high].

## 12. Clinical reasoning use
Question: how much output change will this input change buy, here, now? The error from ignoring it is expecting a reflex or a drug to correct a large deviation when the system sits on a flat part of its curve [S2, high].

## 13. Intervention and pharmacological evidence
Drugs change gain: beta-blockade reduces the sympathetic chronotropic gain of the baroreflex, so the heart-rate response per mmHg of pressure fall is smaller [Evidence: mechanistic] [S4, high]. Noradrenaline raises vascular tone by alpha-1 agonism; its effect per dose step depends on where on the concentration-response curve the vessel sits, which is why titration is in small increments against a MAP target of 65 mmHg [Evidence: guideline] [S5, high].

## 14. Non-biological realization
Learning rate, attention temperature, or an amplifier's stage gain; a neuromodulatory gain term in a network architecture. Mapping kind: formal; TM0. [authoring judgment]

## 15. Mathematical representation
G = Δy/Δu at operating point u0, formally G = dy/du evaluated at u0 for a response function y = R(u). For a sigmoid of Hill form y = E_max u^n / (EC50^n + u^n), the slope is dy/du = E_max n EC50^n u^(n−1) / (EC50^n + u^n)^2, maximal near u = EC50 and tending to zero as u -> 0 or u >> EC50 [S6, high]. In the frequency domain G(jw) = |Y(jw)/U(jw)|, with static gain G(0) [S7, high]. Multiplicative (modulatory) gain change is y = g * R(u), which scales the slope without changing the input at which half-maximum occurs.

## 16. Parameters and ranges
- baroreflex sensitivity, healthy adult (method dependent) | G_BRS | about 10 to 20 | ms/mmHg | [S1, moderate]
- baroreflex sensitivity marking high post-infarction risk | G_BRS,low | below about 3 | ms/mmHg | [S3, moderate]
- carotid baroreceptor operating pressure of maximal gain | P_mid | about 100 | mmHg | [S2, high]
- pressure below which baroreceptor gain is near zero | P_floor | about 60 | mmHg | [S2, high]
- Hill slope of a concentration-response function | n | about 1 (commonly 0.8 to 2) | dimensionless | [S6, moderate]

## 17. Computational realization
A `Gain` record: component, input and output quantities with units, operating point, value, method, uncertainty. RT05 reads it to predict the effect of a control action; RT03 refuses a gain whose units do not match the equation it enters (A43); RT07 attaches the operating point to any gain used in a response prediction, so a gain measured at one point is never silently reused at another. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. Gain enters P003 StrainedCompensation indirectly: an effort channel's reading must be interpreted against the gain at the current operating point, otherwise a low output is misread as low effort. [authoring judgment]

## 19. Executable check
`gain(component, operating_point)` returns a value with units and an operating point. It refuses to return a gain without a declared operating point, refuses to apply a gain outside the range where it was measured, and refuses a unit-incompatible composition of gains (A43).

## 20. Falsifier
If measured output change per unit input change at a stated operating point did not match the declared gain within its uncertainty, in a system where no other input changed, the gain value is wrong. If gain measured at one operating point predicted response equally well at every point of a sigmoid curve, the operating-point clause would be unnecessary and this record's central claim wrong.

## 21. Competency questions
- What is the gain of this component at the current operating point, in what units, by what method?
- How much will the output move if the input moves by one unit, here?
- Has a drug or modulator changed the gain rather than the input?

## 22. Axiom bindings
- A42 Measurement determinacy: a gain value must carry quantity kinds, units, procedure and time.
- A43 Unit compatibility: composing gains around a loop requires compatible units.
- A45 Reference contextuality: normal gain ranges depend on population, age and method.

## 23. Source register
- S1: La Rovere MT, Pinna GD and Raczak G, 2008, Baroreflex sensitivity: measurement and clinical implications, Annals of Noninvasive Electrocardiology 13(2):191 to 207, doi:10.1111/j.1542-474X.2008.00219.x.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; nervous regulation of the circulation, baroreceptor reflex; page to confirm.
- S3: La Rovere MT, Bigger JT, Marcus FI, Mortara A and Schwartz PJ, 1998, Baroreflex sensitivity and heart-rate variability in prediction of total cardiac mortality after myocardial infarction (ATRAMI), Lancet 351(9101):478 to 484, doi:10.1016/S0140-6736(97)11144-8.
- S4: Levy MN, 1971, Sympathetic-parasympathetic interactions in the heart, Circulation Research 29(5):437 to 445, doi:10.1161/01.RES.29.5.437.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143, doi:10.1097/CCM.0000000000005337.
- S6: Motulsky H and Christopoulos A, 2004, Fitting Models to Biological Data Using Linear and Nonlinear Regression, Oxford University Press; dose-response models; edition and page to confirm.
- S7: Khoo MCK, 2018, Physiological Control Systems: Analysis, Simulation, and Estimation, 2nd edition, Wiley-IEEE Press; frequency-domain analysis; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the parent BCSO:0240 Quantity kind fits "gain" as a dimensional kind, but every use in these records is of a gain value at an operating point, which is BCSO:0241 Quantity value. The class row would be clearer if it either named the kind explicitly or were parented under Quality. The definition says "component or loop", which makes Loop gain BCSO:0313 a restriction rather than a new idea; that is consistent but means the parent-child pair carries little information. Relation wished for: "slope of / has slope" tying a gain value to the response function and point it was taken at, expressed here as BCSOR:117 plus BCSOR:041.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
