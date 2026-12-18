---
id: BCSO:0304
label: Normal functional state
module: M02
parent: BCSO:0016
constraints: A02, A08, A45
predicates: none
links:
  - BCSOR:102 BCSO:0025 | indicator of: the state is asserted from functional performance within reference ranges
  - BCSOR:082 BCSO:0247 | its variables are read against declared reference intervals
  - BCSOR:113 BCSO:0050 | defined against: normal function requires reserve adequate to the expected demand
  - BCSOR:064 BCSO:0462 | maps to: for one system, the individual baseline state is the practical comparator
  - BCSOR:030 BCSO:0078 | evidence against: holding this state counts against a concurrent dysfunction of the same function
  - BCSOR:018 BCSO:0209 | constrained by: what counts as normal is fixed by the domain profile
---
# BCSO:0304 Normal functional state

## 1. Identity
ID BCSO:0304, label Normal functional state, module M02 Function & State, parent BCSO:0016 System state.
Definition: "A system state in which declared functions are realized within reference ranges with adequate reserve, serving as the comparator for dysfunction and recovery."
RC-3.0 draft class, Tier 1. Development record; the release definition controls.

## 2. Ontological category
A state (dependent continuant), time-indexed. Parent System state BCSO:0016 fits. It is a state with a normative reading, which the definition grounds in reference ranges and reserve rather than in a value judgment. [authoring judgment]

## 3. Scope and distinctions
An instance names the functions in scope, the reference ranges they are read against, the reserve judged adequate, and a time. A resting adult with MAP 90 mmHg, heart rate 70/min, haemoglobin 140 g/L, lactate 1.0 mmol/L and an intact chronotropic and vasoconstrictor reserve is one.
- Compensation BCSO:0065: function in range, but a deficit persists and effort is above baseline; that state is not normal here, because reserve is being spent (A08).
- Steady state BCSO:0307: time-invariance, which a severely abnormal state can also have (stable in shock).
- Recovered state BCSO:0235: reached after dysfunction and judged against recovery criteria; normal functional state is the comparator it is judged against.
- Baseline state BCSO:0462: this individual's pre-intervention state, which may itself be abnormal.
- Operating point BCSO:0021: any state behaviour is evaluated around, normal or not.

## 4. Necessary conditions
- Every declared function realized within its reference range (FunctionWithinReference).
- Reserve adequate for the expected demand class and horizon (A06).
- No active compensation holding a function in range against a persisting deficit (A07).
- A declared population, regime and method for the reference ranges (A45).

## 5. Required attributes
- `functions[]` with measured values and reference intervals, `reserve` per function with demand class and horizon, `population_context`, `compensation_absent` flag, `time` (A02).

## 6. Connections
- is_a BCSO:0016 System state (parent).
- indicator of (BCSOR:102) BCSO:0025 Functional performance: performance within range is the evidence for the state.
- has reference interval (BCSOR:082) BCSO:0247 Reference interval: the ranges the variables are read against.
- defined against (BCSOR:113) BCSO:0050 Reserve capacity: adequacy of reserve is part of the definition.
- maps to (BCSOR:064) BCSO:0462 Baseline state: for an individual, the recorded baseline is the usable comparator, and it may differ from population normal.
- evidence against (BCSOR:030) BCSO:0078 Dysfunction: this class is the comparator dysfunction is defined against.
- constrained by (BCSOR:018) BCSO:0209 Domain profile: the profile declares ranges and reserve floors.
- Incoming: Recovered state BCSO:0235 is assessed against it.

## 7. Domain profile bindings
SNOMED CT has coarse codes for "normal" findings, but no code expresses "functions within range with adequate reserve"; binding is left to each profile's reference-interval table rather than a single code [authoring judgment].

## 8. Physiological exemplar
For the circulation: MAP 70 to 100 mmHg, cardiac index around 2.5 to 4.0 L/min/m2, lactate under 2.0 mmol/L, with chronotropic reserve allowing a rise of heart rate to roughly 170 minus age beats/min on demand [S1, high] [S2, moderate]. A healthy adult can lose about 15 percent of blood volume with little change in these, because reserve absorbs it: in-range values alone therefore do not establish this state [S1, high].

## 9. Failure and pathophysiology
The class fails as reasoning in two ways. Reading in-range output as normal function when compensation is doing the holding (class II haemorrhage with a normal systolic pressure) [S1, high]; and using a population reference range for a patient whose own baseline lies outside it, for example chronic hypertension where MAP 75 mmHg is relative hypoperfusion [S3, moderate].

## 10. Observables and measurement
Each declared function has its own observables and units: MAP in mmHg by arterial line or cuff, lactate in mmol/L on blood gas, haemoglobin in g/L. Reserve is observed only on provocation (exercise, fluid challenge, stress testing), so in a resting measurement it is usually inferred, not measured [authoring judgment] [S2, moderate].

## 11. Temporal behaviour
Must be asserted over an interval, not an instant; a profile declares how long values must stay in range (for example 30 minutes of stable observations) before the state is asserted [authoring judgment].

## 12. Clinical reasoning use
Question: against what do we call this abnormal, and whose normal is it? The error from ignoring the class is comparing a patient against the wrong comparator, and the error from using it too loosely is calling compensated shock normal [S1, high].

## 13. Intervention and pharmacological evidence
Restoring the normal functional state, not just a normal number, is the aim: in septic shock, noradrenaline titrated to a MAP of 65 mmHg is the pressure target, and a higher target did not reduce mortality overall, so the number is a threshold for perfusion, not a definition of normality [Evidence: guideline] [S4, high]; [Evidence: RCT] [S5, high].

## 14. Non-biological realization
The nominal operating baseline or golden-state profile of a service, used for drift and fault detection: request latency, error rate and headroom all inside declared service objectives. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Normal(t) = ∧_j [ y_j(t) ∈ R_j ] ∧ ∧_j [ r_j(t) ≥ r_j,min ] ∧ ¬Compensated(Z_t, Profile), where y_j are declared function outputs, R_j their reference intervals and r_j reserve measures against demand class. A near-equilibrium reading: the state lies in a neighbourhood of a steady state x* with f(x*) = 0 whose Jacobian is stable and whose distance to the viability boundary exceeds a declared margin [S6, high].

## 16. Parameters and ranges
- mean arterial pressure, resting adult | MAP | 70 to 100 | mmHg | [S2, moderate]
- arterial lactate, normal | Lac | below 2.0 | mmol/L | [S4, high]
- cardiac index, resting adult | CI | 2.5 to 4.0 | L/min/m2 | [S2, moderate]
- blood loss absorbed without change in standard vitals | L_0 | up to about 15 | percent of blood volume | [S1, high]
- minimum stable observation interval before asserting the state | T_norm | 30 | min | [authoring judgment]

## 17. Computational realization
A `NormalFunctionalState` predicate over a profile: for each declared function, value inside reference interval, reserve above floor, and P002 Compensated FALSE. RT05 evaluates it each step; RT11 blocks a recovery assertion that rests on in-range output alone while compensation is active (A07, A23); RT03 resolves which reference table applies to this population (A45). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It is the negative comparator for P002 Compensated and a precondition term for P009 Recovered, which already requires reserve adequacy and a sustainable compensation band. [authoring judgment]

## 19. Executable check
`normal_functional_state(z, profile)` returns TRUE, FALSE or UNKNOWN. It refuses TRUE when any declared function lacks a reference interval for this population, refuses TRUE while P002 Compensated is TRUE, and returns UNKNOWN rather than TRUE when reserve has not been assessed (A12).

## 20. Falsifier
If a cohort asserted to be in this state, by in-range outputs and documented reserve, showed on provocation no more functional margin than a matched compensated cohort, the reserve clause would carry no information and the record's distinction from BCSO:0065 would be wrong.

## 21. Competency questions
- Which comparator is this patient judged against: population normal or their own baseline?
- Are declared functions in range because of adequate reserve or because of active compensation?
- What reserve evidence exists, and when was it obtained?

## 22. Axiom bindings
- A02 State-time binding: the assertion is time-indexed over a declared interval.
- A08 Health beyond output: in-range output alone does not establish the state; reserve and effort are material.
- A45 Reference contextuality: the reference ranges must name population, regime and method.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, classes of haemorrhage; chapter and page to confirm.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; cardiac output and arterial pressure chapters; page to confirm.
- S3: Strandgaard S, 1976, Autoregulation of cerebral blood flow in hypertensive patients, Circulation 53(4):720 to 727, doi:10.1161/01.CIR.53.4.720.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143, doi:10.1097/CCM.0000000000005337.
- S5: Asfar P et al., 2014, High versus low blood-pressure target in patients with septic shock (SEPSISPAM), New England Journal of Medicine 370(17):1583 to 1593, doi:10.1056/NEJMoa1312173.
- S6: Khoo MCK, 2018, Physiological Control Systems: Analysis, Simulation, and Estimation, 2nd edition, Wiley-IEEE Press; stability and steady-state analysis; edition and page to confirm.

## 24. Known gaps and limitations
The definition packs three claims (in-range function, adequate reserve, comparator role) into one state class; a profile must say how reserve is evidenced when it cannot be provoked, otherwise the reserve clause is unfalsifiable in routine care. The why_needed text calls this a "healthy reference", but health (A08) is broader than this class, which is deliberately restricted to declared functions. Relation wished for: "comparator for / compared against", used here as BCSOR:064 maps to and BCSOR:030 evidence against, neither of which reads naturally.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
