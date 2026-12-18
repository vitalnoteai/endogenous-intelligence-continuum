---
id: BCSO:0160
label: Reconditioning
module: M10
parent: Process
constraints: A06, A22, A56
predicates: none
links:
  - BCSOR:017 BCSO:0050 | replenishes: reconditioning restores reserve capacity lost to inactivity or depletion
  - BCSOR:017 BCSO:0048 | replenishes: reconditioning rebuilds capacity such as aerobic and muscular capacity
  - BCSOR:026 BCSO:0064 | mediated by: gains come through progressive training adaptation
  - BCSOR:018 BCSO:0076 | constrained by: progression is limited by the load the person can tolerate
  - BCSOR:001 BCSO:0159 | part of: reconditioning is often one component of a rehabilitation programme
---
# BCSO:0160 Reconditioning

## 1. Identity
ID BCSO:0160, label Reconditioning, module M10 Response, Recovery & Prevention, RC-3.0 parent Process.
RC-3.0 definition: "Progressive restoration of reserve or capacity after inactivity, depletion, or prolonged dysfunction."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process of gradual restoration, driven by progressive load. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance progressively restores reserve or capacity lost to inactivity, depletion or prolonged dysfunction: after three weeks in bed following haemorrhagic shock and surgery, graded walking and cycling that restore peak oxygen uptake, plasma volume and muscle mass.
- Rehabilitation BCSO:0159: broader, includes participation and adaptation goals and multidisciplinary structure. Reconditioning is the reserve-and-capacity part. Test: is the goal only reserve or capacity?
- Recovery process BCSO:0157: any restoration toward a recovery criterion; reconditioning is the progressive, load-driven kind.
- Replenishment BCSO:0056: restoring a consumable resource (glycogen, plasma volume); reconditioning restores capacity, which takes training adaptation.
- Adaptation BCSO:0064: the mechanism; reconditioning is the process using it toward a previous level.

## 4. Necessary conditions
- A previous loss of reserve or capacity from inactivity, depletion or prolonged dysfunction.
- Progressive loading or graded demand.
- Measured restoration over time.

## 5. Required attributes
- `cause_of_loss` (inactivity, depletion, dysfunction), `capacity_measures[]` with baseline and pre-loss level, `progression_rule`, `tolerance_limits`, `start` (A02), `horizon`.

## 6. Connections
- is_a Process (release parent, upper level).
- replenishes (BCSOR:017) BCSO:0050 Reserve capacity: chronotropic and stroke-volume reserve.
- replenishes (BCSOR:017) BCSO:0048 Capacity: peak oxygen uptake, muscle strength.
- mediated by (BCSOR:026) BCSO:0064 Adaptation.
- constrained by (BCSOR:018) BCSO:0076 Tolerance: progression limited by symptoms, haemodynamics and residual anaemia.
- part of (BCSOR:001) BCSO:0159 Rehabilitation.

## 7. Domain profile bindings
Not warranted: reconditioning is a general restoration process without its own clinical code; the capacity measures it uses are coded in their own profiles.

## 8. Physiological exemplar
In the Dallas bed-rest study, three weeks of bed rest in healthy young men reduced maximal oxygen uptake by roughly a quarter, mainly through reduced stroke volume, and subsequent training restored and then exceeded it [S1, moderate]. In critical illness, skeletal muscle loss is rapid: rectus femoris cross-sectional area fell by about 12 percent over the first week in one cohort [S2, moderate]. After haemorrhage, residual anaemia lowers oxygen-carrying capacity until red cell mass recovers over weeks, which limits reconditioning early on [S3, high].

## 9. Failure and pathophysiology
Reconditioning fails when load progresses faster than tolerance (exertional symptoms, overuse injury), when depletion persists (anaemia, malnutrition), or when the loss was not deconditioning but a structural deficit that training cannot restore [S3, high] [authoring judgment].

## 10. Observables and measurement
Peak oxygen uptake (mL/kg/min) by cardiopulmonary exercise test, six-minute walk distance (m), muscle strength (kg or N), muscle cross-sectional area by ultrasound (cm²), resting and exercise heart rate (beats/min), haemoglobin (g/dL) [S1, moderate] [S2, moderate].

## 11. Temporal behaviour
Loss is fast (days to weeks of inactivity) and restoration slower (weeks to months) [S1, moderate] [S2, moderate]. The asymmetry means the recovery horizon must be longer than the period of loss.

## 12. Clinical reasoning use
Question: is the patient's limited exercise tolerance deconditioning that will train back, or a residual deficit? Ignoring the distinction either over-investigates simple deconditioning or misses a structural lesion [authoring judgment].

## 13. Intervention and pharmacological evidence
Progressive exercise training restores aerobic capacity lost to bed rest in healthy volunteers [Evidence: observational] [S1, moderate].

## 14. Non-biological realization
Bringing a cold-standby generator fleet back to rated output after long idle periods, by staged loading, inspection and gradual ramp-up [authoring judgment]. Mapping kind: control; TM0.

## 15. Mathematical representation
Capacity C(t) under training load L(t): dC/dt = k_a·f(L(t), C(t)) − k_d·(C(t) − C_floor) with f increasing in L up to a tolerance limit L_max(C); reconditioning is the phase where C rises from C_low toward C_pre. Loss under inactivity is the same model with L = 0. [authoring judgment]

## 16. Parameters and ranges
- fall in maximal oxygen uptake after three weeks of bed rest, healthy young men | ΔVO2max | roughly 25 to 30 | percent | [S1, moderate]
- fall in rectus femoris cross-sectional area over first ICU week, one cohort | ΔCSA | about 12 | percent | [S2, moderate]
- red cell mass restoration time after haemorrhage | T_rbc | about 3 to 6 | weeks | [S3, high]

## 17. Computational realization
A `Reconditioning` process with a progression rule and tolerance limits. RT08 (planner) proposes the next load step only when the last step was tolerated; RT11 (monitor) tracks capacity measures and flags a plateau below pre-loss level as a candidate residual deficit [S4, high]. [authoring judgment]

## 18. Predicate roles
No release predicate names Reconditioning in its source basis. It feeds P005 ReserveAdequate (restored reserve) and, through it, P009 Recovered [S5, high]. [authoring judgment]

## 19. Executable check
`reconditioning(cause, measures, progression, tolerance)` refuses a process with no prior loss documented, no pre-loss or target level, or a progression step that exceeds the declared tolerance limit.

## 20. Falsifier
If graded progressive loading after documented inactivity restored capacity no faster than continued ordinary activity, the progressive structure claimed for reconditioning is not doing work.

## 21. Competency questions
- How much capacity or reserve was lost, and from what cause?
- Is the load progressing within tolerance?
- Has capacity plateaued below its pre-loss level?

## 22. Axiom bindings
- A06 Reserve contextuality: restored reserve is defined against a demand class and horizon.
- A22 Recovery persistence: restoration is judged over a declared horizon.
- A56 Regime awareness: loss and recovery are asymmetric; the recovery path is not the loss path reversed.

## 23. Source register
- S1: Saltin B et al., 1968, Response to exercise after bed rest and after training, Circulation 38(5 Suppl):VII-1 to VII-78.
- S2: Puthucheary ZA et al., 2013, Acute skeletal muscle wasting in critical illness, JAMA 310(15):1591 to 1600.
- S3: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Philadelphia: Elsevier; chapter/page not verified; verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P005 and P009.

## 24. Known gaps and limitations
The bed-rest and ICU figures come from small or specific cohorts and are graded moderate. There is no relation for "reverses" or "restores toward baseline", so the link to lost capacity uses replenishes. The model in field 15 is illustrative, not fitted.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
