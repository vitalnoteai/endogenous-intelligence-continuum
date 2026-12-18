---
id: BCSO:0025
label: Functional performance
module: M02
parent: Quality
constraints: A08, A45
predicates: none
links:
  - BCSOR:077 BCSO:0240 | has quantity kind: performance is expressed as a quantity
  - BCSOR:027 BCSO:0042 | moderated by: the same performance can cost different control effort
  - BCSOR:064 BCSO:0026 | maps to: reduced performance relative to reference is functional loss
---
# BCSO:0025 Functional performance

## 1. Identity
ID BCSO:0025, label Functional performance, module M02 Function & State, RC-3.0 parent Quality.
RC-3.0 definition: "Degree to which a system realizes a specified function under stated conditions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of the system at a time: how much of a function is being realized. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
- Function BCSO:0013: the capacity; performance is its degree of realization now.
- Functional loss BCSO:0026: reduction relative to reference.
- Control effort BCSO:0042: what it costs to achieve the performance.
- Reserve capacity BCSO:0050: how much more performance is available.

## 4. Necessary conditions
- A specified function.
- Stated conditions (rest, exercise, after loss).
- A measure of degree.

## 5. Required attributes
- `function_ref`, `measure`, `value`, `unit`, `conditions`, `time`.

## 6. Connections
- is_a Quality (release parent, upper level).
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: cardiac output is a volume flow rate.
- moderated by (BCSOR:027) BCSO:0042 Control effort: the same output may need maximal sympathetic drive after haemorrhage.
- maps to (BCSOR:064) BCSO:0026 Functional loss: performance below the reference is functional loss.

## 7. Domain profile bindings
Not warranted: performance measures are function specific; individual measures (cardiac output, urine output) are coded in domain profiles.

## 8. Physiological exemplar
Cardiac output as the performance measure of the heart's pumping function: about 5 L/min at rest, rising to 20 L/min or more in exercise in fit adults [S1, high]. In compensated haemorrhage, cardiac output may be partly held while stroke volume falls, because heart rate rises [S2, moderate].

## 9. Failure and pathophysiology
The reasoning failure is equating maintained performance with health: performance can be maintained by compensation while underlying deficit persists (A07, A08) [S3, high].

## 10. Observables and measurement
Cardiac output: thermodilution, pulse contour analysis or echocardiography, L/min, with measurement error commonly cited around 10 to 20 percent between methods [S4, moderate]. Urine output: mL/kg/h by catheter.

## 11. Temporal behaviour
Performance changes on the time scale of the realizing process; cardiac output responds within beats to heart rate changes [S1, high].

## 12. Clinical reasoning use
Report performance together with the effort behind it: "cardiac output preserved, heart rate 130" is not the same as "cardiac output preserved, heart rate 80". [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: performance is what interventions are judged by, but no intervention targets "performance" as a class; specific measures belong to specific functions.

## 14. Non-biological realization
Generator active power output relative to rating; identity/reuse. [authoring judgment]

## 15. Mathematical representation
A scalar or vector y = h(x, u) giving degree of function realization under stated conditions. [authoring judgment]

## 16. Parameters and ranges
- resting adult cardiac output | Q_rest | 4 to 6 | L/min | [S1, high]
- adult urine output target in shock resuscitation | UO | at least 0.5 | mL/kg/h | [S5, moderate]

## 17. Computational realization
A `Performance` measurement linked to a function and conditions. RT05 requires the conditions field so that rest and stress performance are never compared directly; RT05 also refuses a health claim based on performance alone when reserve, burden or effort is relevant (A08). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Functional performance as a source, but P002 Compensated reads FunctionWithinTarget, which is evaluated on this class.

## 19. Executable check
`performance(function, measure, conditions)` refuses a value without stated conditions or without a link to a function.

## 20. Falsifier
If the chosen performance measure stays normal in patients known to be losing the function, it is the wrong measure for that function.

## 21. Competency questions
- How much of this function is being realized now?
- At what effort is that performance being bought?

## 22. Axiom bindings
- A08 Health beyond output: performance alone does not establish health.
- A45 Reference contextuality: performance is compared with a reference for stated conditions.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 20 (cardiac output and venous return); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S2: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11:1531 to 1574, doi:10.1002/cphy.c200016; verified 2026-12-18.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, A_constraints_v3.0.csv, A07 and A08.
- S4: Critchley LA and Critchley JA, 1999, A meta-analysis of studies using bias and precision statistics to compare cardiac output measurement techniques, Journal of Clinical Monitoring and Computing 15(2).
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11).

## 24. Known gaps and limitations
Urine output target is borrowed from sepsis guidance and is moderate confidence for haemorrhage.
Source check 2026-12-18: Convertino et al. 2021: PubMed lists issue 1 and the publisher issue 2, so it is cited by volume and pages, 11:1531-1574 (doi:10.1002/cphy.c200016).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
