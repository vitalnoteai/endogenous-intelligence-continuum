---
id: BCSO:0067
label: Compensatory capacity
module: M05
parent: Quality
constraints: A06, A45, A53
predicates: none
links:
  - BCSOR:018 BCSO:0048 | constrained by: compensatory capacity is bounded by effector capacity
  - BCSOR:018 BCSO:0050 | constrained by: compensatory capacity cannot exceed accessible reserve
  - BCSOR:027 BCSO:0084 | moderated by: age, drugs and disease change compensatory capacity
  - BCSOR:011 BCSO:0030 | estimated by: remaining capacity is a latent quantity estimated by a model
---
# BCSO:0067 Compensatory capacity

## 1. Identity
ID BCSO:0067, label Compensatory capacity, module M05 Stress, Adaptation & Compensation, RC-3.0 parent Quality.
RC-3.0 definition: "Maximum sustainable magnitude or duration of compensatory response available under stated conditions, bounded by the accessible reserve capacity it draws on."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of the system under stated conditions: the ceiling of compensation, in magnitude or in duration. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
- Capacity BCSO:0048: maximum function or work in general; compensatory capacity is the part available for compensation.
- Reserve capacity BCSO:0050: capability beyond current demand. Compensatory capacity is the maximum, and the RC-3.0 definition bounds it by the accessible part of that reserve: a ceiling declared above the accessible reserve is not a compensatory capacity. Remaining compensatory capacity (capacity minus current compensation) is the reserve still available to compensation.
- Control effort BCSO:0042: how much is being used now.
- Resilience BCSO:0077: includes restoring function after the disturbance; compensatory capacity concerns holding it during.

## 4. Necessary conditions
- A declared compensation (function and deficit).
- A maximum, in magnitude or duration, under stated conditions.
- "Sustainable": a peak that cannot be held over the stated horizon does not count.
- A value no greater than the accessible reserve capacity it draws on (BCSO:0050). Reserve that cannot be reached in time, or that is committed elsewhere, does not raise this ceiling.

## 5. Required attributes
- `compensation_ref`, `measure` (deficit tolerated, effort ceiling, duration), `value` with unit, `conditions` (posture, drugs, age, temperature), `horizon`, `scale` (A53), `uncertainty`.

## 6. Connections
- is_a Quality (RC-3.0 parent, upper level).
- constrained by (BCSOR:018) BCSO:0048 Capacity: maximal heart rate and maximal vasoconstriction set the ceiling.
- constrained by (BCSOR:018) BCSO:0050 Reserve capacity: venous reservoir and chronotropic reserve limit what can be mobilized; since RC-3.0 this bound is part of the definition, not only a record-level link.
- moderated by (BCSOR:027) BCSO:0084 Predisposing factor: age, beta blockade, autonomic neuropathy, pregnancy.
- estimated by (BCSOR:011) BCSO:0030 Estimator: remaining capacity cannot be read off one vital sign and is estimated, for example from arterial waveform features.
- Incoming: Compensation BCSO:0065 is constrained by it.

## 7. Domain profile bindings
Not warranted: compensatory capacity has no standard external code; candidate measures such as compensatory reserve are research indices.

## 8. Physiological exemplar
With intact sympathetic reflexes, humans tolerate loss of about 30 to 40 percent of blood volume; without them, about 15 to 20 percent [S1, high]. Tolerance to progressive central hypovolaemia under lower-body negative pressure varies widely between healthy individuals, and standard vital signs at a given stage do not predict who will reach collapse first [S2, moderate].

## 9. Failure and pathophysiology
Reduced capacity: elderly (blunted baroreflex, stiff vessels), beta-blocked or pacemaker-dependent patients (no chronotropic response), autonomic neuropathy, hypothermia and acidosis (reduced vascular and myocardial responsiveness) [S3, high]. Reasoning fails when population capacity (30 percent) is applied to an individual whose capacity is much lower. [authoring judgment]

## 10. Observables and measurement
Not directly observable before it is exhausted. Estimated from LBNP tolerance in research (mmHg reached, or cumulative stress index), and, in research devices, compensatory reserve measured from arterial waveform features by machine learning, scaled 100 percent (supine baseline) to 0 percent (collapse) [S2, moderate] [S4, moderate].

## 11. Temporal behaviour
Not fixed: capacity shrinks with duration of compensation, hypothermia, acidosis and coagulopathy, and with exhaustion of hormonal mediators in prolonged shock [S3, high] [S5, moderate].

## 12. Clinical reasoning use
Question: how much more loss can this patient absorb before decompensating, and for how long? Ignoring it leads to waiting for hypotension, which signals that capacity is already used up. [authoring judgment]

## 13. Intervention and pharmacological evidence
Volume and blood replacement restore capacity by reducing the deficit; vasopressors may add vasoconstrictor capacity transiently but are not a substitute for volume in haemorrhage [Evidence: guideline] [S3, high].

## 14. Non-biological realization
Maximum sustainable ramp and spinning reserve of a grid's generating fleet. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
C_comp = max over admissible u(·) of the deficit D such that y(t) ∈ Y_target for t ∈ [0, H], subject to u ≤ u_max and burden ≤ B_max. Remaining capacity R(t) = C_comp − D(t). [authoring judgment]

## 16. Parameters and ranges
- loss tolerated with intact sympathetic reflexes | C_reflex | about 30 to 40 | percent of blood volume | [S1, high]
- loss tolerated without sympathetic reflexes | C_noreflex | about 15 to 20 | percent of blood volume | [S1, high]
- compensatory reserve index range | CRI | 1 (baseline) to 0 (collapse) | dimensionless | [S4, moderate]

## 17. Computational realization
A per-patient estimate with uncertainty, computed from profile priors adjusted for moderators (age, drugs) and updated from observations. RT04 stores it with its conditions and horizon; RT05 uses remaining capacity in the ReserveAdequate and StrainedCompensation evaluations. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names compensatory capacity; remaining capacity informs the reserve terms of P003 and P005 through BCSO:0050.

## 19. Executable check
`comp_capacity(c)` requires a measure, value, unit, conditions and horizon. It refuses a capacity with no stated conditions or horizon (A06), refuses a value above the accessible reserve capacity declared for the same conditions and horizon, and refuses to transfer a population value to an individual without an uncertainty interval.

## 20. Falsifier
If individuals with a higher estimated compensatory capacity did not tolerate more central hypovolaemia before collapse, the estimate is not tracking this quality.

## 21. Competency questions
- How much more deficit can be absorbed, and for how long?
- What lowers this patient's capacity below the population value?

## 22. Axiom bindings
- A06 Reserve contextuality: capacity is defined relative to function, conditions and horizon.
- A45 Reference contextuality: population tolerance values name their population and method.
- A53 Scale binding: whole-body capacity does not imply capacity of each organ bed.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; circulatory shock (chapter/page not verified); verified 2026-12-18.
- S2: Schiller AM, Howard JT and Convertino VA, 2017, The physiology of blood loss and shock: new insights from a human laboratory model of hemorrhage, Experimental Biology and Medicine 242(8):874 to 883, doi:10.1177/1535370217694099; verified 2026-12-18.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S4: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11:1531 to 1574, doi:10.1002/cphy.c200016; verified 2026-12-18.
- S5: Landry DW and Oliver JA, 2001, The pathogenesis of vasodilatory shock, New England Journal of Medicine 345(8):588 to 595, doi:10.1056/NEJMra002709; verified 2026-12-18.

## 24. Known gaps and limitations
"Magnitude or duration" bundles two different ceilings; a profile must say which. RC-3.0 C066 states the relation to Reserve capacity BCSO:0050 in the definition itself, so the overlap is no longer left to the record; the relation set still has no "bounded by reserve of" relation distinct from constrained by, so the link carries the bound as BCSOR:018. How the shared reserve is apportioned between compensation and recovery reserve BCSO:0051 remains a profile declaration.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
