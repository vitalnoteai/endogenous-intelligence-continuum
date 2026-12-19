---
id: BCSO:0027
label: Regulated variable
module: M03
parent: State variable
constraints: A04, A05
predicates: none
links:
  - BCSOR:008 BCSO:0019 | has target: a regulated variable references a target range
  - BCSOR:009 BCSO:0039 | regulated by: homeostatic regulation acts on it
  - BCSOR:010 BCSO:0029 | sensed by: a sensor acquires it
  - BCSOR:012 BCSO:0031 | controlled by: a controller selects action on it
---
# BCSO:0027 Regulated variable

## 1. Identity
ID BCSO:0027, label Regulated variable, module M03 Regulation & Control, RC-3.0 parent State variable (BCSO:0017).
RC-3.0 definition: "A state variable for which a regulatory process acts to maintain, track, or constrain values relative to a target region."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A state variable with a regulatory process acting on it. Parent State variable fits. [authoring judgment]

## 3. Scope and distinctions
- State variable BCSO:0017: any variable; only some are regulated.
- Reference signal BCSO:0028: the target input; the regulated variable is what is compared with it.
- Control error BCSO:0041: the difference between the two.
- Indicator BCSO:0099: a variable read as a sign; heart rate is an effector output and an indicator in haemorrhage, not the regulated variable.

## 4. Necessary conditions
- A state variable.
- A regulatory process acting on it.
- A target region (A04).

## 5. Required attributes
- `variable_ref`, `target_ref`, `regulator_ref`, `sensor_ref`, `effectors[]`.

## 6. Connections
- is_a BCSO:0017 State variable (release parent).
- has target (BCSOR:008) BCSO:0019 Target range: mean arterial pressure held near its set point.
- regulated by (BCSOR:009) BCSO:0039 Homeostatic regulation: arterial pressure homeostasis.
- sensed by (BCSOR:010) BCSO:0029 Sensor: carotid sinus and aortic arch baroreceptors.
- controlled by (BCSOR:012) BCSO:0031 Controller: medullary cardiovascular centres.

## 7. Domain profile bindings
Not warranted: Regulated variable is a role any variable can take; specific variables are coded in domain profiles.

## 8. Physiological exemplar
Mean arterial pressure is the variable the arterial baroreflex regulates: baroreceptors in the carotid sinus and aortic arch sense stretch, and the medulla adjusts heart rate, contractility, arteriolar resistance and venous tone to hold it [S1, high]. In haemorrhage, MAP is held near normal by the reflex until loss reaches roughly 20 to 30 percent [S2, high].

## 9. Failure and pathophysiology
When a regulated variable is held while others move, the regulated variable stops being informative: in compensated haemorrhage MAP is normal precisely because it is regulated, so the deficit shows in the variables that pay for it (heart rate, peripheral perfusion, lactate) [S3, high].

## 10. Observables and measurement
MAP by arterial line (continuous) or oscillometric cuff (intermittent, less accurate in shock), in mmHg. [authoring judgment]

## 11. Temporal behaviour
Baroreflex correction of MAP begins within one or two heart beats and approaches its new steady state over tens of seconds [S4, moderate].

## 12. Clinical reasoning use
A tightly regulated variable is a late sign of failure: by the time MAP falls in haemorrhage, the regulator is saturated or has switched off. Watch the variables that are paying for the regulation instead. [authoring judgment]

## 13. Intervention and pharmacological evidence
Vasopressors raise MAP by acting on vascular effectors, but in haemorrhage they do not replace volume, and early use in trauma has been associated with higher mortality in observational data [Evidence: observational] [S5, low].

## 14. Non-biological realization
Grid frequency regulated by governor and automatic generation control. Mapping kind: control; TM0 for any claim that frequency behaves like MAP under loss. [authoring judgment]

## 15. Mathematical representation
A coordinate y of the state with a reference r and error e = r − y fed to a controller u = C(e). [S6, high]

## 16. Parameters and ranges
- adult resting MAP set point region | MAP_ref | about 85 to 95 | mmHg | [S1, moderate]

## 17. Computational realization
A `RegulatedVariable` role on a variable, with required target, sensor and controller references. RT05 refuses a regulated variable without a target (A04), and refuses to treat the presence of control action as evidence that regulation succeeded (A05). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Regulated variable; P003 StrainedCompensation reads ControlEffortAboveBaseline, which belongs to the loop regulating it (Control effort BCSO:0042).

## 19. Executable check
`declare_regulated(variable, target, sensor, controller)` refuses a variable without a target or without a regulator, and refuses to infer regulation success from controller output alone.

## 20. Falsifier
If perturbing the variable produces no corrective response from the declared regulator, it is not regulated by that regulator.

## 21. Competency questions
- Which variable is this loop defending?
- If it is normal, which other variables are paying for that?

## 22. Axiom bindings
- A04 Targeted regulation: a regulated variable references a target.
- A05 Action is not success: control action does not entail regulation success.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; nervous regulation of the circulation (chapter/page not verified); verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S3: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11, 1531 to 1574, doi:10.1002/cphy.c200016; verified 2026-12-18.
- S4: Kirchheim HR, 1976, Systemic arterial baroreceptor reflexes, Physiological Reviews 56(1).
- S5: Sperry JL et al., 2008, Early use of vasopressors after injury: caution before constriction, Journal of Trauma 64(1).
- S6: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.

## 24. Known gaps and limitations
The vasopressor evidence is observational and confounded by severity, hence low confidence.
Source check 2026-12-18: Convertino et al. 2021 corrected from issue 11(1) to 11(2), pages 1531 to 1574, DOI added.
Source check 2026-12-18: the oscillometric-cuff accuracy remark in field 10 is not a Guyton and Hall (S1) statement and is now marked authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
