---
id: BCSO:0037
label: Feedforward control
module: M03
parent: Control process
constraints: A39
predicates: none
links:
  - BCSOR:020 BCSO:0061 | responds to: feedforward acts on a predicted perturbation
  - BCSOR:011 BCSO:0030 | estimated by: it depends on a prediction of the disturbance
  - BCSOR:024 BCSO:0033 | causes: it generates anticipatory control actions
---
# BCSO:0037 Feedforward control

## 1. Identity
ID BCSO:0037, label Feedforward control, module M03 Regulation & Control, RC-3.0 parent Control process.
RC-3.0 definition: "Anticipatory action based on predicted disturbance, demand, or context before an error is fully manifested."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A control process acting on prediction rather than measured error. The release parent "Control process" is upper level, not one of the 300. [authoring judgment]

## 3. Scope and distinctions
- Negative feedback BCSO:0035: corrects measured error after it appears.
- Allostatic adaptation BCSO:0040: resets targets for anticipated demand; feedforward acts on the actuators directly.
- Adaptive control BCSO:0038: changes the controller itself.

## 4. Necessary conditions
- A predicted disturbance, demand or context change.
- Action before error is fully manifest.

## 5. Required attributes
- `predictor`, `disturbance_model`, `action`, `lead_time`, `fallback` when prediction fails.

## 6. Connections
- is_a Control process (release parent, upper level).
- responds to (BCSOR:020) BCSO:0061 Perturbation: anticipated blood loss at surgery.
- estimated by (BCSOR:011) BCSO:0030 Estimator: the prediction comes from a model or pattern.
- causes (BCSOR:024) BCSO:0033 Control action: pre-emptive actions.

## 7. Domain profile bindings
Not warranted: Feedforward control is a neutral control concept with no clinical code.

## 8. Physiological exemplar
Central command at exercise onset: heart rate and ventilation rise before metabolic error develops [S1, high]. The anticipatory "fight or flight" sympathetic surge at injury is a related response [S1, moderate].

## 9. Failure and pathophysiology
Feedforward is only as good as its prediction; wrong predictions produce unneeded action (anticipatory tachycardia without demand) or none when needed. [authoring judgment]

## 10. Observables and measurement
Identified by response preceding measurable error, for example heart rate and arterial pressure rising at the onset of voluntary exercise, before blood gases change [S1, high].

## 11. Temporal behaviour
Leads the disturbance by its lead time; in exercise, the response begins at or immediately after onset, within seconds [S1, moderate].

## 12. Clinical reasoning use
Clinical feedforward is activating a massive transfusion protocol on predicted need rather than waiting for laboratory evidence of loss; scores such as shock index support that prediction [S2, moderate].

## 13. Intervention and pharmacological evidence
Early tranexamic acid given on the prediction of significant bleeding, before coagulopathy is measured, reduced death due to bleeding when given within 3 hours [Evidence: RCT] [S3, high].

## 14. Non-biological realization
Scheduling generation ahead of a forecast demand peak; mapping kind control, TM0 for transfer. [authoring judgment]

## 15. Mathematical representation
u = C_fb(e) + C_ff(d̂), with d̂ a predicted disturbance; ideal C_ff inverts the disturbance path [S4, high].

## 16. Parameters and ranges
- shock index threshold used to predict transfusion need | SI | at least 1.0 | dimensionless | [S2, moderate]

## 17. Computational realization
A `FeedforwardRule` in RT08 that proposes actions from predictions (RT07 adapters). RT09 requires a fallback feedback path and refuses feedforward actions above a consequence level without a validated predictor (A39). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Feedforward control; its actions are checked by P007 ActionAdmissible like any other.

## 19. Executable check
`declare_feedforward(predictor, action, fallback)` refuses a rule with no predictor or no feedback fallback.

## 20. Falsifier
If anticipatory actions occur no earlier than feedback actions would have, there is no feedforward component.

## 21. Competency questions
- Are we acting on prediction or on measured error?
- What happens if the prediction is wrong?

## 22. Axiom bindings
- A39 Model-error allowance: predictive control must represent model inadequacy.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; regulation during exercise (chapter/page not verified); verified 2026-12-18.
- S2: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S3: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2), Lancet 376(9734).
- S4: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.

## 24. Known gaps and limitations
The release parent "Control process" is not among the 300 classes even though Controller and Control action are.
Source check 2026-12-18: the sub-second lead time attributed to Guyton and Hall (S1) could not be confirmed; fields 10 and 11 softened to onset within seconds.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
