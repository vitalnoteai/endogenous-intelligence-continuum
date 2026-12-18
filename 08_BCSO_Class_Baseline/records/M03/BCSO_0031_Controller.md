---
id: BCSO:0031
label: Controller
module: M03
parent: Functional entity
constraints: A05, A25, A32
predicates: none
links:
  - BCSOR:013 BCSO:0032 | acts through: a controller acts through effectors
  - BCSOR:093 BCSO:0273 | uses decision rule: a controller applies a decision rule
  - BCSOR:018 BCSO:0048 | constrained by: controller output is limited by capacity
  - BCSOR:024 BCSO:0033 | causes: a controller selects control actions
---
# BCSO:0031 Controller

## 1. Identity
ID BCSO:0031, label Controller, module M03 Regulation & Control, RC-3.0 parent Functional entity.
RC-3.0 definition: "An entity or process that selects regulatory action based on targets, estimated state, constraints, and control policy."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A functional entity defined by selecting action. Parent fits. [authoring judgment]

## 3. Scope and distinctions
- Effector BCSO:0032: carries out the action; the controller selects it.
- Estimator BCSO:0030: supplies state; the controller uses it.
- Decision policy BCSO:0274: the governing policy that selects which decision rules apply; the controller executes a rule and is not itself the policy.
- Agent BCSO:0172: may be a controller, but agency adds authority and accountability.

## 4. Necessary conditions
- Inputs: targets, estimated state, constraints.
- A control policy.
- Output: selected regulatory action.

## 5. Required attributes
- `inputs` (reference, estimate), `policy_ref`, `output_range` (saturation limits), `effectors[]`, `authority` where the controller is an agent (A25).

## 6. Connections
- is_a Functional entity (release parent, upper level).
- acts through (BCSOR:013) BCSO:0032 Effector: medullary output acts through sympathetic and vagal efferents.
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule: increase sympathetic outflow when baroreceptor firing falls.
- constrained by (BCSOR:018) BCSO:0048 Capacity: sympathetic outflow saturates.
- causes (BCSOR:024) BCSO:0033 Control action: it selects vasoconstriction and tachycardia.

## 7. Domain profile bindings
Not warranted: Controller is a neutral role; anatomical controllers and clinical protocols carry codes in domain profiles.

## 8. Physiological exemplar
The medullary cardiovascular centres: baroreceptor input reaches the nucleus tractus solitarius, which inhibits sympathetic premotor neurons in the rostral ventrolateral medulla and excites vagal motor neurons in the nucleus ambiguus. A fall in pressure therefore raises sympathetic and lowers vagal output [S1, high] [S2, high].

## 9. Failure and pathophysiology
Controller output saturates: once sympathetic outflow is maximal, further loss cannot be compensated. In severe haemorrhage the controller also switches strategy, producing the sympathoinhibitory, vagally mediated phase II [S3, high].

## 10. Observables and measurement
Controller output is observed indirectly through heart rate, heart rate variability, muscle sympathetic nerve activity (microneurography, research only) and plasma catecholamines [S4, moderate].

## 11. Temporal behaviour
Neural controllers act within a second; their switch to phase II in haemorrhage happens over a few minutes once loss passes about 20 to 30 percent [S3, high].

## 12. Clinical reasoning use
Knowing the controller can switch from "defend pressure" to "slow down" explains a sudden bradycardic collapse in a bleeding patient, which is not recovery. [authoring judgment]

## 13. Intervention and pharmacological evidence
Sedatives and anaesthetic induction agents blunt central sympathetic output and can precipitate collapse in compensated haemorrhage; dose reduction or haemodynamically stable agents are advised [Evidence: expert consensus] [S5, moderate].

## 14. Non-biological realization
A grid automatic generation control system, or a clinician following a massive transfusion protocol. Mapping kind: control; TM0 for any mechanistic transfer. [authoring judgment]

## 15. Mathematical representation
A map u = C(r, x̂, constraints) with saturation u_min ≤ u ≤ u_max; for the baroreflex, a sigmoid from pressure to sympathetic output [S6, high] [S2, moderate].

## 16. Parameters and ranges
- maximal baroreflex gain for heart rate in healthy adults | G_HR | about 1 to 2 | beats/min per mmHg | [S2, moderate]
- blood loss at which central strategy switches (phase II) | L_switch | about 20 to 30 | percent of blood volume | [S3, moderate]

## 17. Computational realization
A `Controller` node in the runtime loop graph with policy, inputs, saturation limits and authority. RT08 (planner) is the runtime's own controller for candidate actions; RT09 gates any action it selects (A25, A32); RT05 refuses to infer success from controller output (A05). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Controller; its outputs affect P003 through ControlEffortAboveBaseline and P007 ActionAdmissible through the actions it proposes.

## 19. Executable check
`declare_controller(inputs, policy, limits, effectors)` refuses a controller with no policy, no effectors or no saturation limits, and refuses an agent-controller without declared authority.

## 20. Falsifier
If manipulating the controller's inputs within range leaves its outputs unchanged, it is not the controller for that loop.

## 21. Competency questions
- Is the controller near saturation?
- Has it switched strategy?

## 22. Axiom bindings
- A05 Action is not success: controller output does not mean the variable is regulated.
- A25 Authority before mutation: agent-controllers need authority for high-consequence actions.
- A32 Safety priority: safety constraints dominate controller optimisation.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; nervous regulation of the circulation (chapter/page not verified); verified 2026-12-18.
- S2: Kirchheim HR, 1976, Systemic arterial baroreceptor reflexes, Physiological Reviews 56(1).
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11, 1531 to 1574, doi:10.1002/cphy.c200016; verified 2026-12-18.
- S5: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; airway and shock chapters (chapter/page not verified); verified 2026-12-18.
- S6: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.

## 24. Known gaps and limitations
The mechanism of the phase II switch (cardiac vagal afferents, opioid pathways) is debated, so the controller's switch rule is described but not modelled mechanistically.
Source check 2026-12-18: Convertino et al. 2021 corrected from issue 11(1) to 11(2), pages 1531 to 1574, DOI added.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
