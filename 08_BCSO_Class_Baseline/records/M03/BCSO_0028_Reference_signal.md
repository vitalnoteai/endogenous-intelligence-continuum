---
id: BCSO:0028
label: Reference signal
module: M03
parent: Information content entity
constraints: A04
predicates: none
links:
  - BCSOR:064 BCSO:0019 | maps to: a reference signal expresses a target range as a controller input
  - BCSOR:014 BCSO:0031 | feeds back to: the reference is an input to the controller
  - BCSOR:009 BCSO:0040 | regulated by: allostatic adaptation can reset the reference
---
# BCSO:0028 Reference signal

## 1. Identity
ID BCSO:0028, label Reference signal, module M03 Regulation & Control, RC-3.0 parent Information content entity.
RC-3.0 definition: "A target value, trajectory, or policy input against which a regulated variable is compared."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: the comparison input to a controller. Parent fits. [authoring judgment]

## 3. Scope and distinctions
- Target range BCSO:0019: the admissible set; the reference is the value or path the controller actually compares against.
- Regulated variable BCSO:0027: what is compared.
- Operating point BCSO:0021: where behaviour is evaluated; may differ from the reference.

## 4. Necessary conditions
- A value, trajectory or policy input.
- Compared against a regulated variable by a controller.

## 5. Required attributes
- `variable_ref`, `value_or_path`, `unit`, `source` (intrinsic set point or external policy), `adjustable_by`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- maps to (BCSOR:064) BCSO:0019 Target range: the reference is the controller-facing form of the target.
- feeds back to (BCSOR:014) BCSO:0031 Controller: the medulla compares baroreceptor input with its set point.
- regulated by (BCSOR:009) BCSO:0040 Allostatic adaptation: baroreflex set point resets during exercise and chronic hypertension.

## 7. Domain profile bindings
Not warranted: references are loop specific and have no external code.

## 8. Physiological exemplar
The baroreflex set point: the pressure around which the reflex is centred and most sensitive. It is reset upward during exercise by central command and over days in sustained hypertension [S1, high] [S2, moderate].

## 9. Failure and pathophysiology
A shifted reference makes regulation hold the wrong value: chronic baroreflex resetting in hypertension means the reflex defends the elevated pressure [S1, high].

## 10. Observables and measurement
The set point is inferred from the midpoint of the fitted sigmoid between pressure and reflex output (heart rate or sympathetic nerve activity) [S2, moderate].

## 11. Temporal behaviour
Acute resetting occurs within minutes to hours; chronic resetting over days [S2, moderate].

## 12. Clinical reasoning use
A chronically hypertensive patient may be hypoperfused at a "normal" pressure because their reference is higher; read pressures against the patient's own baseline. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: reference resetting by drugs is not established well enough to record here; antihypertensives act on effectors and resistance, recorded with those classes.

## 14. Non-biological realization
A frequency set point of 50 or 60 Hz in grid control; identity/reuse for the class. [authoring judgment]

## 15. Mathematical representation
r(t), the reference input in e(t) = r(t) − y(t). [S3, high]

## 16. Parameters and ranges
- exemplar resting baroreflex set point (carotid sinus pressure) | P_set | about 90 to 100 | mmHg | [S2, moderate]

## 17. Computational realization
A `Reference` input on each control loop in the runtime model, versioned so that resets are visible. RT05 refuses a loop with no reference; RT06 logs each reset with its cause. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate reads a reference directly; target terms in P002 use Target state and Target range.

## 19. Executable check
`declare_reference(loop, value, unit, source)` refuses a reference in a unit incompatible with the regulated variable or with no source.

## 20. Falsifier
If the regulated variable settles at a value unrelated to the declared reference under steady conditions, the reference was misidentified.

## 21. Competency questions
- What value is this loop actually defending?
- Has the reference been reset?

## 22. Axiom bindings
- A04 Targeted regulation: a regulated variable references a target, expressed to the controller as a reference.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; nervous regulation of the circulation (chapter/page not verified); verified 2026-12-18.
- S2: Kirchheim HR, 1976, Systemic arterial baroreceptor reflexes, Physiological Reviews 56(1).
- S3: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.

## 24. Known gaps and limitations
Whether physiological loops have an explicit reference signal or an emergent equilibrium is debated; the record treats the set point as an inferred reference.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
