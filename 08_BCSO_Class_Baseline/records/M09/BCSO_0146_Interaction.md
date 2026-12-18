---
id: BCSO:0146
label: Interaction
module: M09
parent: Relational entity
constraints: A14, A21, A48
predicates: none
links:
  - BCSOR:027 BCSO:0257 | moderated by: in causal terms the modifying intervention or state plays the effect-modifier role
  - BCSOR:026 BCSO:0116 | mediated by: an interaction works through a named mechanism (pharmacokinetic, pharmacodynamic, physical)
  - BCSOR:098 BCSO:0288 | has hazard: an interaction may create a hazard neither component carries alone
  - BCSOR:032 BCSO:0104 | has uncertainty: the size and direction of the interaction are often uncertain
---
# BCSO:0146 Interaction

## 1. Identity
ID BCSO:0146, label Interaction, module M09 Intervention & Treatment Logic, RC-3.0 parent Relational entity.
RC-3.0 definition: "Relation in which one intervention, process, resource, or state changes the effect, safety, or feasibility of another, instantiated as a class only when the tie carries attributes such as gain, delay, or grade, each instance reifying exactly one interacts with edge."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relation reified as an object, so it can carry a mechanism, direction, size and evidence. Parent Relational entity fits. RC-3.0 makes the BCSOR:043 interacts with relation the default statement of the tie and this class its reification, one instance per edge, used when the tie must carry attributes. [authoring judgment]

## 3. Scope and distinctions
An instance relates two things where one changes the other's effect, safety or feasibility: citrate in transfused blood binding calcium, so massive transfusion causes hypocalcaemia that impairs coagulation and contractility; beta-blockade blunting the tachycardic response to blood loss, which changes what heart rate means; large crystalloid volumes diluting coagulation factors and reducing the effect of haemostatic therapy. Since RC-3.0 C070 the tie itself is stated as the BCSOR:043 interacts with relation; an instance of this class is created only when the tie has to carry attributes such as gain, delay, grade, mechanism or evidence, and each instance reifies exactly one such edge.
- Contraindication BCSO:0145: a rule that blocks an intervention. An interaction may justify a contraindication but is itself the relation.
- Coupling BCSO:0279: a dependency between subsystems that affects dynamics, reified on the same rule from the coupled to relation. An interaction concerns the effect of one intervention, process, resource or state on another intervention's effect.
- Effect modifier BCSO:0257: the causal-model role of the modifying variable; an interaction is the relation.
- Dependency BCSO:0008: a structural need. An interaction changes effect size or safety.

## 4. Necessary conditions
- Two relata, at least one an intervention, process, resource or state.
- A change in effect, safety or feasibility of one attributable to the other.
- A declared direction (who modifies whom) and kind (effect, safety, feasibility).
- Exactly one BCSOR:043 interacts with edge that the instance reifies, and at least one attribute that the edge alone could not carry; without such an attribute the tie stays a relation and no instance is warranted.

## 5. Required attributes
- `modifier_ref`, `affected_ref`, `kind` (effect, safety, feasibility), `direction` (potentiates, attenuates, reverses), `mechanism_ref`, `magnitude` with uncertainty, `evidence_refs`, `causal_model_ref` (A48), `clinical_action` (monitor, adjust dose, avoid), `reified_edge_ref` (the single interacts with edge this instance stands for).

## 6. Connections
- is_a Relational entity (release parent, upper level).
- moderated by (BCSOR:027) BCSO:0257 Effect modifier: beta-blockade modifies the relation between blood loss and heart rate.
- mediated by (BCSOR:026) BCSO:0116 Mechanism: citrate chelation of ionised calcium.
- has hazard (BCSOR:098) BCSO:0288 Hazard: hypocalcaemia worsening coagulopathy and cardiac function during massive transfusion.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the size of the effect depends on transfusion rate and liver function.

## 7. Domain profile bindings
Not warranted: no clean neutral code exists; specific drug interactions are held in proprietary or national drug knowledge bases per pair.

## 8. Physiological exemplar
Citrate anticoagulant in stored blood products binds ionised calcium; during massive transfusion this causes hypocalcaemia, and guidelines recommend monitoring ionised calcium and keeping it in the normal range [S1, moderate]. Beta-blockers and pacemakers can prevent the expected tachycardia of haemorrhage, so a normal heart rate does not exclude major blood loss [S2, high].

## 9. Failure and pathophysiology
Interactions are missed when interventions are assessed one at a time, when the modifying state is undocumented (unknown beta-blocker use), or when an observable's meaning changes because of an interaction (a blunted heart rate read as stability). [authoring judgment] Drug interaction checking systems are often criticised for many low-value alerts, which leads to overrides [S3, low].

## 10. Observables and measurement
The interaction is observed through the affected effect: ionised calcium (mmol/L) during transfusion, a heart rate response smaller than expected for the estimated loss [S1, moderate] [S2, high].

## 11. Temporal behaviour
An interaction is active while both relata overlap in time and may persist beyond (a long-acting beta-blocker); the onset depends on the mechanism (rapid for citrate during fast transfusion). [authoring judgment]

## 12. Clinical reasoning use
Question: does anything else present change what this intervention will do, or what this observable means? The error from ignoring the class is misreading a blunted response as stability, or missing a harm created by the combination. [authoring judgment]

## 13. Intervention and pharmacological evidence
Monitoring and correction of ionised calcium during massive transfusion is recommended [Evidence: guideline] [S1, moderate]. Blunted tachycardia in patients on beta-blockers is a recognized limit of heart rate as a shock sign [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
Two configuration changes that are each safe but together exhaust a connection pool; a library upgrade that changes the behaviour of another dependency. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
For effect E of intervention a in the presence of modifier m: interaction on the chosen scale is E(a, m) − E(a, ¬m) ≠ 0, or in a regression model y = β0 + β1 a + β2 m + β3 a·m with β3 ≠ 0. The scale (additive or multiplicative) must be declared, because interaction can exist on one and not the other [S4, high].

## 16. Parameters and ranges
Not warranted: magnitudes are specific to each interacting pair and context, so no general range applies to the class.

## 17. Computational realization
An `Interaction` object linking two relata with kind, direction, mechanism and magnitude. RT08 (planner) checks proposed interventions against active interventions and states; RT09 (assurance kernel) treats an interaction whose expected harm exceeds tolerance as a contraindication; RT05 (semantic validator) adjusts the interpretation of affected observables (heart rate under beta-blockade) and refuses to read a blunted signal as normal. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes Interaction as an argument; its effect reaches P007 only through contraindications and safety terms.

## 19. Executable check
`validate_interaction(i)` refuses an interaction with no direction or kind, refuses one with no stated scale when a magnitude is given, refuses an instance that reifies no interacts with edge or more than one, refuses an instance that carries no attribute beyond the edge itself, and refuses a state assessment that reads an observable known to be modified by an active interaction as if unmodified.

## 20. Falsifier
If the effect of the affected intervention, or the value of the affected observable, was the same with and without the declared modifier across comparable patients, the interaction does not exist on the declared scale.

## 21. Competency questions
- Does any active intervention, resource or state change the effect or safety of this one?
- Is any observable's meaning changed by an active interaction?

## 22. Axiom bindings
- A14 Causal-claim burden: an interaction is a causal claim tied to a model and evidence.
- A21 Adverse response monitoring: interactions creating harm are monitored with benefit.
- A48 Causal role contextuality: the effect-modifier role is relative to a declared causal question.

## 23. Source register
- S1: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61); specific page not verified; verified 2026-12-18.
- S3: van der Sijs H, Aarts J, Vulto A and Berg M, 2006, Overriding of drug safety alerts in computerized physician order entry, Journal of the American Medical Informatics Association 13(2):138 to 147.
- S4: Rothman KJ, Greenland S and Lash TL, 2008, Modern Epidemiology, 3rd edition, Philadelphia: Lippincott Williams and Wilkins, chapter on concepts of interaction; chapter/page not verified; verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C070 settled the duplication between this class and the BCSOR:043 interacts with relation: the relation is the default, an instance reifies exactly one edge, and the class is used only for ties that carry attributes. What remains is expressive: the reified edge is held as an attribute, because no BCSOR relation links an instance to the edge it reifies. The definition includes states and resources as modifiers, which makes it overlap with Effect modifier BCSO:0257 and Coupling BCSO:0279.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
