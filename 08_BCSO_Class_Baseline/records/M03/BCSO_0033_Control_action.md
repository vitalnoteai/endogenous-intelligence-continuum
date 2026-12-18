---
id: BCSO:0033
label: Control action
module: M03
parent: Process
constraints: A05, A16
predicates: none
links:
  - BCSOR:039 BCSO:0027 | targets: a control action targets a regulated variable
  - BCSOR:046 BCSO:0147 | expected to produce: a control action has an expected response
  - BCSOR:013 BCSO:0032 | acts through: a control action is carried by an effector
  - BCSOR:071 BCSO:0227 | has latency: there is delay before effect
---
# BCSO:0033 Control action

## 1. Identity
ID BCSO:0033, label Control action, module M03 Regulation & Control, RC-3.0 parent Process.
RC-3.0 definition: "An action generated or selected to influence a regulated variable or system trajectory."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process, selected rather than spontaneous. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
- System process BCSO:0015: any process; control actions are selected to influence a regulated variable.
- Intervention BCSO:0133: an action applied from outside (clinician); internal reflex actions are control actions but not interventions. A clinical intervention is also a control action from the care system's point of view.
- Control effort BCSO:0042: the magnitude or cost of control actions.

## 4. Necessary conditions
- Generated or selected (by a controller).
- Aimed at a regulated variable or trajectory.

## 5. Required attributes
- `controller_ref`, `effector_ref`, `target_variable`, `magnitude`, `time`, `expected_response`.

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- targets (BCSOR:039) BCSO:0027 Regulated variable: vasoconstriction targets arterial pressure.
- expected to produce (BCSOR:046) BCSO:0147 Expected response: a rise in total peripheral resistance holding MAP.
- acts through (BCSOR:013) BCSO:0032 Effector: arteriolar smooth muscle.
- has latency (BCSOR:071) BCSO:0227 Latency: seconds for neural actions.

## 7. Domain profile bindings
Not warranted: Control action is neutral; specific clinical actions are coded as procedures in domain profiles.

## 8. Physiological exemplar
Reflex tachycardia and vasoconstriction after haemorrhage; venoconstriction shifting blood from capacitance veins to the central circulation [S1, high].

## 9. Failure and pathophysiology
Actions can be maladaptive: intense splanchnic vasoconstriction holds pressure but causes gut ischaemia, which is thought to contribute to later organ dysfunction [S2, moderate].

## 10. Observables and measurement
Observed through effector outputs: heart rate rise, skin pallor and cooling, capillary refill prolongation [S3, high].

## 11. Temporal behaviour
Neural control actions take effect in seconds; hormonal actions (vasopressin, angiotensin II) in minutes; renal retention over hours [S1, high].

## 12. Clinical reasoning use
Count the actions the body is already taking. Each one that is active is margin already spent. [authoring judgment]

## 13. Intervention and pharmacological evidence
Clinical control actions in haemorrhage: haemorrhage control and blood-product transfusion [Evidence: guideline] [S4, moderate]; tranexamic acid within 3 hours of injury reduced death due to bleeding in CRASH-2 [Evidence: RCT] [S5, high].

## 14. Non-biological realization
A generator ramp ordered by automatic generation control; identity/reuse. [authoring judgment]

## 15. Mathematical representation
A control input u(t) entering dx/dt = f(x, u). [S6, high]

## 16. Parameters and ranges
- tranexamic acid timing window in CRASH-2 benefit | t_TXA | within 3 | h from injury | [S5, high]

## 17. Computational realization
An `Action` event with target, effector, expected response and monitoring criterion (A16). RT08 proposes actions, RT09 authorizes or blocks, RT10 executes or recommends, RT11 watches for the expected response and raises a reassessment obligation on nonresponse (P017). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Control action as a source; P007 ActionAdmissible and P018 MechanismMatched take interventions (M09) as their action arguments, which clinical control actions instantiate.

## 19. Executable check
`declare_action(controller, effector, target, expected_response, monitor)` refuses an action without a target, an expected response or a monitoring criterion (A16).

## 20. Falsifier
If the regulated variable's course is the same with and without the action, the action did not influence it as declared.

## 21. Competency questions
- What actions are already being taken, by the body and by the team?
- What response is each expected to produce, and by when?

## 22. Axiom bindings
- A05 Action is not success: taking an action does not mean it worked.
- A16 Intervention rationale: actions name target, rationale, expected response and monitoring.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; circulatory shock (chapter/page not verified); verified 2026-12-18.
- S2: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11, 1531 to 1574, doi:10.1002/cphy.c200016; verified 2026-12-18.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S4: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23(98).
- S5: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2), Lancet 376(9734).
- S6: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.

## 24. Known gaps and limitations
The release registry has both Control action (M03) and Intervention (M09) without a declared relation between them; the record treats clinical interventions as control actions of the care system.
Source check 2026-12-18: Convertino et al. 2021 corrected from issue 11(1) to 11(2), pages 1531 to 1574, DOI added.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
