---
id: BCSO:0049
label: Available capacity
module: M04
parent: Quality
constraints: A06, A55
predicates: none
links:
  - BCSOR:018 BCSO:0048 | constrained by: available capacity can never exceed capacity under the same conditions
  - BCSOR:018 BCSO:0008 | constrained by: access to capacity depends on upstream dependencies such as preload
  - BCSOR:027 BCSO:0078 | moderated by: dysfunction removes part of capacity as a loss
---
# BCSO:0049 Available capacity

## 1. Identity
ID BCSO:0049, label Available capacity, module M04 Resource, Capacity & Reserve, RC-3.0 parent Quality.
RC-3.0 definition: "Portion of capacity currently accessible after existing commitments, constraints, and losses are considered."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A time-indexed quality: the part of a capacity that can actually be used now. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
- Capacity BCSO:0048: the ceiling under declared conditions; available capacity subtracts commitments, constraints and losses. Test: does the value change when a competing demand is added?
- Reserve capacity BCSO:0050: available capacity minus current demand, within a horizon and constraints.
- Slack BCSO:0059: uncommitted capacity or timing margin; slack is the part of available capacity not yet assigned to any demand.
- Utilization BCSO:0054: the fraction used; available capacity is the amount accessible.

## 4. Necessary conditions
- A declared capacity.
- An accounting of commitments, constraints and losses at a time. Without it, available equals capacity by default, which is the error the class exists to prevent.

## 5. Required attributes
- `capacity_ref`, `commitments[]`, `constraints[]`, `losses[]`, `value` with unit, `time`, `access_route` (A55).

## 6. Connections
- is_a Quality (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0048 Capacity: available maximal cardiac output cannot exceed maximal cardiac output.
- constrained by (BCSOR:018) BCSO:0008 Dependency: cardiac output depends on venous return, so lost preload makes ventricular capacity inaccessible.
- moderated by (BCSOR:027) BCSO:0078 Dysfunction: myocardial ischaemia or arrhythmia removes part of capacity.
- Incoming: Reserve capacity BCSO:0050 and Slack BCSO:0059 are constrained by available capacity.

## 7. Domain profile bindings
Not warranted: Available capacity is a neutral derived quality, and no clinical terminology codes it apart from specific measured observables.

## 8. Physiological exemplar
A healthy heart capable of 20 L/min, in a patient who has lost 30 percent of blood volume, cannot reach that output: with reduced venous return the Frank-Starling mechanism has less preload to work with, so the accessible portion of capacity is much smaller [S1, high]. Beta blockade further removes the chronotropic part of capacity [S1, high].

## 9. Failure and pathophysiology
Available capacity shrinks through commitments (fever and shivering raise baseline output), constraints (beta blockade, pacing limits) and losses (hypovolaemia, ischaemia, tamponade), often without any change in nominal capacity [S1, high]. The reasoning failure is assuming nominal capacity is available. [authoring judgment]

## 10. Observables and measurement
Not directly measured; inferred from fluid responsiveness tests (stroke volume rise after passive leg raising or a fluid bolus suggests preload-limited access to capacity) and from heart-rate response [S2, moderate].

## 11. Temporal behaviour
Changes within minutes as volume is lost or restored and as drugs act; it moves much faster than capacity itself. [authoring judgment]

## 12. Clinical reasoning use
"How much of this heart's capability can be used right now?" An athlete's heart in a bleeding patient has little available capacity until preload is restored. Ignoring this leads to expecting a tachycardic response that a beta-blocked patient cannot mount. [authoring judgment]

## 13. Intervention and pharmacological evidence
Restoring preload with blood products makes ventricular capacity accessible again; fluid responsiveness testing is used to decide whether further volume will raise output [Evidence: guideline] [S2, moderate].

## 14. Non-biological realization
Usable generation capacity after units on maintenance and transmission limits are subtracted [authoring judgment]. Mapping kind: identity/reuse; TM0.

## 15. Mathematical representation
C_avail(t) = C − Σ commitments(t) − Σ losses(t), clipped by constraints g_k(C_avail) ≤ 0 and by 0 ≤ C_avail(t) ≤ C.

## 16. Parameters and ranges
- stroke volume rise defining fluid responsiveness | ΔSV | about 10 to 15 | percent | [S2, moderate]
- blood loss above which compensation commonly fails | L_crit | about 30 to 40 | percent of blood volume | [S3, high]

## 17. Computational realization
A derived quantity computed by RT05 (semantic validator) from capacity, commitments and losses in RT06 (event-sourced state store); RT08 (planner) uses available rather than nominal capacity when evaluating whether an action can be supported. [authoring judgment]

## 18. Predicate roles
No release predicate names Available capacity. P005 ReserveAdequate requires accessible reserve, which is computed from available capacity, so this class is an indirect input to P005 [S4, high]. [authoring judgment]

## 19. Executable check
`available(capacity, commitments, losses, t)` refuses a result above capacity, a result with no time index, and a computation with no losses or commitments declared (an explicit empty list is required).

## 20. Falsifier
If a patient is observed reaching an output above the computed available capacity without any change in commitments, constraints or losses, the accounting is wrong.

## 21. Competency questions
- How much of the nominal capacity is accessible now, and what is blocking the rest?
- Would restoring preload increase available capacity?

## 22. Axiom bindings
- A06 Reserve contextuality: available capacity is the base from which reserve is computed against demand and horizon.
- A55 Network reserve semantics: access routes and dependencies limit what is usable.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, cardiac output and venous return chapters (chapter/page not verified); verified 2026-12-18.
- S2: Monnet X, Marik PE and Teboul JL, 2016, Prediction of fluid responsiveness: an update, Annals of Intensive Care 6:111.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, shock chapter (page not verified); verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P005.

## 24. Known gaps and limitations
The boundary between "constraint" and "loss" is not defined in the RC-2.2 core, carried into RC-3.0; a profile must decide whether beta blockade is a constraint or a loss. The class has no release relation to Demand.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
