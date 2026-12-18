---
id: BCSO:0042
label: Control effort
module: M03
parent: Quality
constraints: A08, A06
predicates: P003
links:
  - BCSOR:023 BCSO:0050 | depletes: sustained effort depletes reserve
  - BCSOR:022 BCSO:0069 | increases burden on: effort carries adaptive burden
  - BCSOR:018 BCSO:0072 | constrained by: effort is bounded by saturation
---
# BCSO:0042 Control effort

## 1. Identity
ID BCSO:0042, label Control effort, module M03 Regulation & Control, RC-3.0 parent Quality.
RC-3.0 definition: "Magnitude, cost, or intensity of regulatory action required to maintain or move toward a target state."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of the regulation at a time: how hard the loops are working. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
- Control action BCSO:0033: the act; effort is its magnitude or cost.
- Control error BCSO:0041: what drives the loop; effort is what it spends.
- Reserve capacity BCSO:0050: how much effort is still available.
- Adaptive burden BCSO:0069: the accumulated cost; effort is instantaneous.

## 4. Necessary conditions
- Regulatory action.
- A measure of its magnitude, cost or intensity relative to a target.

## 5. Required attributes
- `loop_ref`, `measure`, `value`, `baseline`, `maximum` (saturation), `time`.

## 6. Connections
- is_a Quality (release parent, upper level).
- depletes (BCSOR:023) BCSO:0050 Reserve capacity: sustained tachycardia and vasoconstriction use up reserve.
- increases burden on (BCSOR:022) BCSO:0069 Adaptive burden: effort adds to burden.
- constrained by (BCSOR:018) BCSO:0072 Saturation: effort cannot exceed maximal outflow.

## 7. Domain profile bindings
Not warranted: Control effort is a neutral quality; specific measures (heart rate, catecholamine levels) are coded in domain profiles.

## 8. Physiological exemplar
In haemorrhage, control effort shows as heart rate above baseline, peripheral vasoconstriction, and plasma catecholamine, vasopressin and renin levels rising with loss [S1, high] [S2, moderate]. The compensatory reserve concept tracks how much of maximal effort is already in use [S3, moderate].

## 9. Failure and pathophysiology
When effort reaches its ceiling, any further loss causes decompensation; effort near maximum is the state P003 StrainedCompensation describes [S4, high].

## 10. Observables and measurement
Heart rate rise from baseline (beats/min), shock index (dimensionless), and, in research, the compensatory reserve measurement derived from arterial waveform features by machine learning [S3, moderate].

## 11. Temporal behaviour
Effort rises within seconds of loss and stays high while the deficit persists; it falls only when the deficit is corrected or when the controller fails. [authoring judgment]

## 12. Clinical reasoning use
Always report effort with output. A normal pressure at high effort is the warning; the same pressure at baseline effort is reassurance (A08). [authoring judgment]

## 13. Intervention and pharmacological evidence
Volume and blood replacement reduce control effort by removing the deficit; falling heart rate after transfusion is the expected response [Evidence: expert consensus] [S5, high]. Beta blockers lower visible effort without lowering need, masking strain [Evidence: expert consensus] [S5, high].

## 14. Non-biological realization
Spinning reserve deployed and generator ramp rates in grid frequency control. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Instantaneous |u(t)| or normalized u/u_max; cumulative cost J = ∫ |u(t)| dt. [S6, high]

## 16. Parameters and ranges
- shock index in healthy adults at rest | SI | about 0.5 to 0.7 | dimensionless | [S7, moderate]
- shock index flag for strain | SI | at least 0.9 to 1.0 | dimensionless | [S7, moderate]

## 17. Computational realization
A derived quantity per loop from effector outputs, normalized to baseline and maximum. It is the ControlEffortAboveBaseline term of predicate P003 [S4, high]. RT05 refuses to evaluate system health without effort when effort is material (A08). [authoring judgment]

## 18. Predicate roles
- P003 StrainedCompensation(Z_t, Profile): this class supplies the ControlEffortAboveBaseline input term [S4, high]. RC-3.0 adds BCSO:0042 to the P003 source basis and states that effort is read on the channels the domain profile names, and that a falling effort proxy during Decompensated must not be read as strain resolving, because effector failure also lowers measured effort. [authoring judgment]

## 19. Executable check
`effort(loop)` returns value, baseline and fraction of maximum. It refuses a value without a baseline or without a known maximum.

## 20. Falsifier
If patients with higher measured effort at equal output do not have smaller margins to decompensation, the measure is not capturing control effort.

## 21. Competency questions
- How hard is the system working to hold this output?
- How close is effort to its ceiling?

## 22. Axiom bindings
- A08 Health beyond output: effort is material to any health claim.
- A06 Reserve contextuality: effort uses reserve defined against demand and horizon.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; circulatory shock (chapter/page not verified); verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S3: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11, 1531 to 1574, doi:10.1002/cphy.c200016; verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P003.
- S5: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S6: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.
- S7: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.

## 24. Known gaps and limitations
Finding for the RC-2.2 core, carried into RC-3.0: P003 uses ControlEffortAboveBaseline but its RC-2.2 source basis omits BCSO:0042; the RC-3.0 draft adds it (RC-2.3 change). No validated universal effort scale exists across loops.
Source check 2026-12-18: Convertino et al. 2021 corrected from issue 11(1) to 11(2), pages 1531 to 1574, DOI added.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
