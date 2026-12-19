---
id: BCSO:0041
label: Control error
module: M03
parent: Information content entity
constraints: A03, A12
predicates: none
links:
  - BCSOR:064 BCSO:0028 | maps to: error is computed against the reference signal
  - BCSOR:014 BCSO:0031 | feeds back to: error drives the controller
  - BCSOR:032 BCSO:0104 | has uncertainty: error inherits measurement and estimation uncertainty
---
# BCSO:0041 Control error

## 1. Identity
ID BCSO:0041, label Control error, module M03 Regulation & Control, RC-3.0 parent Information content entity.
RC-3.0 definition: "The defined difference or discrepancy between a reference condition and an observed or estimated system condition."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a computed difference. Parent fits. [authoring judgment]

## 3. Scope and distinctions
- Control effort BCSO:0042: what the controller spends; error is what drives it.
- Functional loss BCSO:0026: shortfall of ability; error is a shortfall of a variable from reference.
- Residual deficit BCSO:0161: what is left after recovery; error is momentary.

## 4. Necessary conditions
- A reference condition.
- An observed or estimated system condition.
- A defined difference measure.

## 5. Required attributes
- `reference_ref`, `measured_or_estimated_ref`, `difference_function`, `unit`, `uncertainty`, `time`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- maps to (BCSOR:064) BCSO:0028 Reference signal: error is defined relative to the reference.
- feeds back to (BCSOR:014) BCSO:0031 Controller: error drives sympathetic output.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: cuff pressure error at low pressures adds to it.

## 7. Domain profile bindings
Not warranted: Control error is a computed quantity specific to a loop and has no external code.

## 8. Physiological exemplar
Arterial pressure error during haemorrhage stays small while compensation is effective: MAP may sit within a few mmHg of baseline even as volume falls substantially, because a high-gain loop keeps the error small [S1, high] [S2, moderate].

## 9. Failure and pathophysiology
Small error does not mean small disturbance; it means the loop is working hard. Reading low error as low risk is the error this record exists to prevent (A08). [authoring judgment]

## 10. Observables and measurement
Computed from measured MAP and the patient's baseline or target; its uncertainty is at least the uncertainty of the pressure measurement [S3, moderate].

## 11. Temporal behaviour
Error is transient after a step disturbance and settles to a residual set by loop gain; a rising residual error over time signals saturation. [authoring judgment]

## 12. Clinical reasoning use
Pair the error with the effort: small error plus high effort means compensated; small error plus low effort means truly stable. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: control error is a computed signal, not an intervention target; interventions act on the system to change the variables from which it is computed.

## 14. Non-biological realization
Area control error in power system frequency control; identity/reuse. [authoring judgment]

## 15. Mathematical representation
e(t) = r(t) − ŷ(t), with var(e) ≥ var(ŷ) under independent reference. [S4, high]

## 16. Parameters and ranges
- oscillometric cuff accuracy standard (mean difference and SD versus reference) | — | within 5 ± 8 | mmHg | [S3, moderate]

## 17. Computational realization
A derived signal computed per loop from X_t and the reference; RT04 checks unit compatibility; RT05 marks error as UNKNOWN rather than zero when its input is missing (A12). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Control error; the predicates read target satisfaction directly from Target state and Functional performance.

## 19. Executable check
`control_error(reference, measurement)` refuses incompatible units or a missing measurement (returns UNKNOWN, not zero).

## 20. Falsifier
If controller output does not vary with the computed error, the error is not the signal driving that controller.

## 21. Competency questions
- How far is the regulated variable from target?
- Is the small error reassuring, or a sign of hard work?

## 22. Axiom bindings
- A03 Observation-state separation: error built on observations is not the true deviation.
- A12 Uncertainty explicitness: missing inputs produce UNKNOWN error.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; nervous regulation of the circulation (chapter/page not verified); verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S3: Stergiou GS et al., 2018, A universal standard for the validation of blood pressure measuring devices: AAMI/ESH/ISO collaboration statement, Hypertension 71(3).
- S4: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.

## 24. Known gaps and limitations
Physiological "reference" is often an inferred set point, so error itself is partly inferred.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
