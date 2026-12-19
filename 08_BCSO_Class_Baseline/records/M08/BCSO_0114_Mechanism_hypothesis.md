---
id: BCSO:0114
label: Mechanism hypothesis
module: M08
parent: Hypothesis
constraints: A09, A10, A14, A20, A53
predicates: P017, P018
links:
  - BCSOR:001 BCSO:0115 | part of: a mechanism hypothesis is held as a member of the maintained differential
  - BCSOR:086 BCSO:0263 | depends on assumption: a proposed causal process holds only under declared causal assumptions
  - BCSOR:066 BCSO:0213 | has boundary condition: the conditions under which the proposed mechanism is claimed to operate
  - BCSOR:094 BCSO:0276 | valid at scale: the organizational scale at which the mechanism is proposed
  - BCSOR:032 BCSO:0104 | has uncertainty: the proposed mechanism carries declared uncertainty
---
# BCSO:0114 Mechanism hypothesis

## 1. Identity
ID BCSO:0114, label Mechanism hypothesis, module M08 Diagnostic Reasoning, RC-3.0 parent Hypothesis.
RC-3.0 definition: "A hypothesis proposing a causal process or structure responsible for observed findings or system behavior."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a proposition whose content is a causal process or structure. It is about a Mechanism BCSO:0116 but is not one (A10). Parent Hypothesis fits. [authoring judgment]

## 3. Scope and distinctions
An instance names a causal process and the findings it is proposed to explain: "ongoing splenic bleeding is producing the hypotension, tachycardia and positive left-upper-quadrant FAST", or "tension pneumothorax is obstructing venous return and producing hypotension with distended neck veins".
- Hypothesis BCSO:0113 (parent): a state hypothesis ("class III haemorrhage") names a condition but not the process producing it.
- Mechanism BCSO:0116: the causal organization in the world. The hypothesis may be wrong; the mechanism, if real, is not.
- Causal model BCSO:0117: the explicit representation of variables, relations and assumptions in which one or more mechanism hypotheses can be stated and tested.
- Failure mechanism BCSO:0082: a mechanism (not a hypothesis) by which a system fails.
- Intervention rationale BCSO:0140: the argument linking an intervention to a mechanism hypothesis (P018).

## 4. Necessary conditions
- A named causal process or structure (entities and activities), not only a state label.
- Named findings or behaviour it is proposed to produce. A mechanism with nothing to explain is not a hypothesis about this system.
- Declared causal assumptions or model under which the claim is meant to hold (A14).

## 5. Required attributes
- Inherited from Hypothesis BCSO:0113, plus `mechanism_ref` or mechanism description, `explained_findings[]`, `causal_assumptions[]` (A14), `predicted_response_to_intervention` (for P017 and P018), `expected_response_window`, `scale` (A53), `boundary_conditions[]`.

## 6. Connections
- is_a Hypothesis BCSO:0113 (release parent).
- part of (BCSOR:001) BCSO:0115 Differential set: it competes with other hypotheses there.
- depends on assumption (BCSOR:086) BCSO:0263 Identification assumption: the causal claim rests on declared assumptions (A14).
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: for example, "in a patient without spinal cord injury".
- valid at scale (BCSOR:094) BCSO:0276 Scale: organ-level bleeding, not cellular or population (A53).
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- Incoming: Causal model BCSO:0117 has it as a part; P017 and P018 take it as an argument.

## 7. Domain profile bindings
Not warranted: no clinical terminology codes a proposed causal process as a hypothesis object; coded diagnoses name conditions, not proposed mechanisms.

## 8. Physiological exemplar
Hypotension after blunt trauma has several mechanism hypotheses that predict different findings and different responses [S1, high]. Haemorrhage: loss of circulating volume reduces preload and cardiac output, so pressure should rise at least transiently with blood. Tension pneumothorax: raised intrathoracic pressure obstructs venous return, so pressure should rise after decompression and not with fluid. Tamponade: pericardial fluid restricts filling, so pericardial fluid on FAST and response to drainage. Neurogenic shock: loss of sympathetic tone, so warm peripheries and relative bradycardia.

## 9. Failure and pathophysiology
The reasoning failure is mechanism lock-in: one mechanism hypothesis is accepted and every later finding is read through it, so nonresponse to treatment is blamed on dose rather than on the mechanism (anchoring) [S2, moderate]. A second failure is treating a mechanism hypothesis as established because a proxy improved; a rising pressure after vasopressor in haemorrhage does not show that the bleeding mechanism has been addressed. [authoring judgment] The known lesson from the haemorrhage case test applies here: a falling heart rate near 30 percent blood loss is a phase II sympathoinhibitory response, not evidence that the bleeding hypothesis has resolved [S3, moderate].

## 10. Observables and measurement
A mechanism hypothesis is tested by its predicted findings and predicted responses: FAST for intraperitoneal or pericardial fluid, chest radiograph or ultrasound for pneumothorax, response class to initial fluid or blood (rapid, transient, minimal or none), serial lactate (mmol/L) and base deficit (mmol/L) [S1, high].

## 11. Temporal behaviour
Each mechanism hypothesis carries an expected response window. In haemorrhage, a transient or absent response to the first units of blood within minutes points to ongoing bleeding and the need for operative or angiographic control [S1, high]. A response outside the declared window reopens the differential (P017).

## 12. Clinical reasoning use
Question: which causal process is producing these findings, and what does each candidate predict? The error from ignoring the class is treating the state ("shock") rather than the mechanism, for example giving fluid for obstructive shock from tension pneumothorax, where needle or finger decompression is the treatment [S1, high].

## 13. Intervention and pharmacological evidence
Mechanism-matched treatment in trauma shock: haemorrhage control and blood products for bleeding, decompression for tension pneumothorax, pericardial drainage for tamponade [Evidence: guideline] [S1, high]. Early tranexamic acid in bleeding trauma patients reduced all-cause mortality (14.5 percent versus 16.0 percent) in a large randomized trial, which matches a fibrinolysis mechanism hypothesis [Evidence: RCT] [S4, high].

## 14. Non-biological realization
A root-cause hypothesis in an industrial control incident: "a stuck-open relief valve is causing the pressure loss", which predicts a temperature signature at the valve and recovery when it is isolated. Mapping kind: causal/mechanistic as an aim, but held at heuristic; TM0. [authoring judgment]

## 15. Mathematical representation
A mechanism hypothesis is a tuple m = (G_m, F_m, A_m, Y_m), where G_m is a causal graph over variables, F_m the structural relations, A_m the assumptions and Y_m the predicted findings and intervention responses [S5, high]. It predicts P(Y | do(a), m) for each intervention a. [authoring judgment]

## 16. Parameters and ranges
- blood loss at which phase II sympathoinhibition typically appears | L_phaseII | about 30 | percent of blood volume | [S3, moderate]
- tranexamic acid all-cause mortality, treated versus placebo | m_TXA | 14.5 versus 16.0 | percent | [S4, high]

## 17. Computational realization
A `MechanismHypothesis` object extending `Hypothesis`, with a pointer to a causal model, predicted findings and predicted intervention responses with time windows. RT05 evaluates P018 MechanismMatched before an intervention is admitted; RT08 (planner) reads the mechanism target; RT11 (monitor) evaluates P017 ReassessmentRequired when the observed response is compared with the prediction, and holds the reassessment obligation. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): BCSO:0114 is named in its release source. The maintained mechanism hypothesis supplies the expected response and window; nonresponse, adverse or paradoxical response, or a response outside the window reopens the differential that holds this hypothesis.
- P018 MechanismMatched(intervention, hypothesis, Profile): BCSO:0114 is named in its release source and is the `hypothesis` argument. The intervention target and rationale must be explicitly linked to a maintained mechanism hypothesis whose evidence meets the action threshold; proxy improvement alone does not satisfy it.

## 19. Executable check
`validate_mechanism_hypothesis(m)` requires a causal process, explained findings, declared assumptions, predicted responses and a response window. It refuses a hypothesis that names only a state label, refuses one with no declared assumptions (A14), and refuses to mark it confirmed on a proxy improvement such as pressure rising after vasopressor alone.

## 20. Falsifier
If the predicted responses that distinguish competing mechanism hypotheses (for example, response to blood versus response to decompression) did no better than chance at separating haemorrhage from obstructive shock in recorded trauma cases, the claim that these hypotheses are testable by their predictions would be wrong for this profile.

## 21. Competency questions
- Which causal process is proposed, and which findings does it explain?
- What response to which intervention, within what window, does it predict?
- Does the planned intervention target this mechanism, or only a proxy?

## 22. Axiom bindings
- A09 Many-to-many manifestation: hypotension arises from several mechanisms, so several mechanism hypotheses must coexist.
- A10 Mechanism/evidence distinction: the hypothesis is stored apart from the findings that support it.
- A14 Causal-claim burden: the causal assumptions are declared.
- A20 Nonresponse reassessment: nonresponse after adequate exposure reopens this hypothesis.
- A53 Scale binding: the mechanism is stated at a declared scale.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, shock and thoracic trauma chapters (chapter numbers and pages not verified); verified 2026-12-18.
- S2: Croskerry P, 2003, The importance of cognitive errors in diagnosis and strategies to minimize them, Academic Medicine 78(8):775 to 780.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2), Lancet 376(9734):23 to 32.
- S5: Pearl J, 2009, Causality: Models, Reasoning, and Inference, 2nd edition, Cambridge University Press, ISBN 978-0-521-89560-6 (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
No BCSOR relation links a mechanism hypothesis to the Mechanism BCSO:0116 it proposes ("proposes" or "is about"), so that pointer lives in attributes. P017 names this class and Nonresponse BCSO:0150, but the predicate acts on the differential, so the M08 records also bind P017 on Differential set BCSO:0115 and Diagnostic revision BCSO:0132.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
