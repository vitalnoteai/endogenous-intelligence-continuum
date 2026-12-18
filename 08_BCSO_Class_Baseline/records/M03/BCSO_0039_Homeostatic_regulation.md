---
id: BCSO:0039
label: Homeostatic regulation
module: M03
parent: Regulatory process
constraints: A04, A05, A07
predicates: none
links:
  - BCSOR:008 BCSO:0018 | has target: homeostasis holds critical variables in a target region
  - BCSOR:008 BCSO:0020 | has target: the release definition names viable bounds as what is maintained
  - BCSOR:015 BCSO:0050 | consumes: holding a variable under load uses reserve
  - BCSOR:064 BCSO:0065 | maps to: homeostatic regulation under sustained deficit becomes compensation
---
# BCSO:0039 Homeostatic regulation

## 1. Identity
ID BCSO:0039, label Homeostatic regulation, module M03 Regulation & Control, RC-3.0 parent Regulatory process.
RC-3.0 definition: "Regulation that maintains critical variables or functions within viable bounds despite disturbance."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A regulatory process. Parent "Regulatory process" is upper level. [authoring judgment]

## 3. Scope and distinctions
- Allostatic adaptation BCSO:0040: changes targets to meet anticipated or sustained demand; homeostasis holds them.
- Compensation BCSO:0065: regulation that offsets a persisting deficit; homeostasis becomes compensation when the disturbance is a deficit that does not go away (A07).
- Negative feedback BCSO:0035: the usual mechanism, not the regulation itself.

## 4. Necessary conditions
- Critical variables or functions with viable bounds.
- A disturbance.
- Regulation keeping them within bounds.

## 5. Required attributes
- `regulated_variables[]`, `bounds`, `mechanisms[]`, `disturbance_class`, `cost` (control effort and reserve).

## 6. Connections
- is_a Regulatory process (release parent, upper level).
- has target (BCSOR:008) BCSO:0018 Target state: arterial pressure, oxygen delivery, pH held in range.
- has target (BCSOR:008) BCSO:0020 Viability envelope: the outer bound it must hold, beyond the narrower target state.
- consumes (BCSOR:015) BCSO:0050 Reserve capacity: holding pressure during blood loss consumes chronotropic and vasoconstrictor reserve.
- maps to (BCSOR:064) BCSO:0065 Compensation: with a persisting deficit, homeostatic regulation is compensation.

## 7. Domain profile bindings
Not warranted: Homeostatic regulation is neutral; specific regulatory systems carry codes in domain profiles.

## 8. Physiological exemplar
Arterial pressure homeostasis after haemorrhage uses layered mechanisms: baroreflex (seconds), chemoreceptor and CNS ischaemic responses at low pressures, vasopressin and angiotensin II (minutes), capillary fluid shift (minutes to hours), and renal salt and water retention (hours to days) [S1, high]. The term homeostasis comes from Cannon [S2, high].

## 9. Failure and pathophysiology
Homeostasis fails when disturbance exceeds capacity or when its cost becomes damaging; preserved pressure in compensated shock is homeostatic success bought with peripheral ischaemia (A07, A08) [S3, high].

## 10. Observables and measurement
Homeostasis is visible as a regulated variable staying in range while effector variables move: normal MAP with high heart rate, low urine output and rising lactate [S3, high].

## 11. Temporal behaviour
Mechanisms are layered by speed, so the sequence of their activation is itself diagnostic of how long and how hard the system has been regulating [S1, high].

## 12. Clinical reasoning use
Ask which homeostatic layers are active. If only neural mechanisms are active, the bleed is recent or small; if renal retention and haemodilution are visible, regulation has been running longer and reserves are lower. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: homeostatic regulation is an endogenous process; interventions support or replace its specific mechanisms and are recorded there and in M09.

## 14. Non-biological realization
Frequency regulation in a grid using primary, secondary and tertiary control at increasing time scales. Mapping kind: control; TM0 until tested. [authoring judgment]

## 15. Mathematical representation
A set of regulators keeping x(t) ∈ T ⊆ K (target inside viability kernel) for disturbances d in a class D, at cost J = ∫ |u| dt. [authoring judgment]

## 16. Parameters and ranges
- haemorrhage size typically compensated with normal systolic pressure in healthy adults | L_comp | up to about 30 | percent of blood volume | [S4, high]

## 17. Computational realization
A composite of loops in the runtime model, each with variable, target, mechanism and cost. RT05 evaluates whether variables are in range and, separately, the effort and reserve it costs; it refuses to report "healthy" from in-range variables alone (A08). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Homeostatic regulation; when a deficit persists, its activity is what P002 Compensated's CompensationActive term detects through the M05 classes.

## 19. Executable check
`homeostasis_status(loops)` returns, per variable, in-range status plus effort and reserve. It refuses to output a health verdict if effort or reserve data are missing and material (A08, A12).

## 20. Falsifier
If a variable declared homeostatically regulated drifts freely under disturbances within the declared class, it is not regulated against that class.

## 21. Competency questions
- Which variables are being held, and at what cost?
- Which layers of regulation are active?

## 22. Axiom bindings
- A04 Targeted regulation: regulated variables have targets.
- A05 Action is not success: activity does not mean the variable is held.
- A07 Compensation distinction: in-range output may hide persisting deficit.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; regulation of arterial pressure and circulatory shock (chapter/page not verified); verified 2026-12-18.
- S2: Cannon WB, 1932, The Wisdom of the Body, W. W. Norton.
- S3: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11, 1531 to 1574, doi:10.1002/cphy.c200016; verified 2026-12-18.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; classes of haemorrhage (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
The release definition says "viable bounds" while A04 speaks of targets; the record links both Target state and Viability envelope with has target, leaving their priority to the context (A38).
Source check 2026-12-18: Convertino et al. 2021 corrected from issue 11(1) to 11(2), pages 1531 to 1574, DOI added.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
