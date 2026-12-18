---
id: BCSO:0273
label: Decision rule
module: M17
parent: Information content entity
constraints: A17, A18, A31, A35, A51
predicates: none
links:
  - BCSOR:088 BCSO:0266 | has objective: a rule exists to serve a declared objective
  - BCSOR:001 BCSO:0130 | has part: a threshold rule contains its decision threshold
  - BCSOR:040 BCSO:0101 | justified by: the rule rests on the evidence set from its derivation and validation
  - BCSOR:018 BCSO:0181 | constrained by: a rule may not recommend an action that violates a safety invariant
  - BCSOR:053 BCSO:0174 | authorized by: a rule is adopted for use by a named authority
  - BCSOR:066 BCSO:0213 | has boundary condition: a rule is valid only in the population and setting where it was validated
  - BCSOR:031 BCSO:0109 | has provenance: the rule version, source and derivation are traceable
---
# BCSO:0273 Decision rule

## 1. Identity
ID BCSO:0273, label Decision rule, module M17 Decision, Objective & Value Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A rule mapping declared evidence, state, objectives, and constraints to a recommended choice or action for a single decision, without itself permitting or forbidding that action."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a specification of a mapping from inputs to a recommended choice. It is not the process that applies it and not the action that follows. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance declares its inputs (evidence, state, objectives, constraints), its output (a choice or recommendation), the mapping, and its validity conditions. "Activate the massive transfusion protocol when the ABC score is 2 or more" is one.
- Decision policy BCSO:0274: a state- and context-dependent strategy for repeated or sequential decisions. A policy uses one or more rules over time; a rule maps one situation to one recommendation.
- Decision threshold BCSO:0130: the cut-off inside a threshold rule. A rule has a threshold as a part; the threshold alone does not say what to do.
- Stopping rule BCSO:0153 and Escalation criterion BCSO:0154: specific rule types for ending or escalating an intervention. They are rules in this broad sense but have their own frozen classes in M09.
- Policy BCSO:0179: a governance artifact stating what is permitted or required. A decision rule recommends; a governance policy authorizes or forbids.
- Controller BCSO:0031: a functional entity that applies a rule in a control loop. The rule is the content; the controller is what runs it.

## 4. Necessary conditions
- Declared inputs.
- A declared output space of choices or recommendations.
- A mapping from inputs to outputs that a second party could apply and get the same answer (A34).
- A single decision. The mapping yields a recommendation for one decision and does not itself permit or forbid the action; permitting and forbidding belong to Policy BCSO:0179, and strategies over a series of decisions to Decision policy BCSO:0274.

## 5. Required attributes
- `inputs[]` with types and units, `output_space`, `mapping` (logic, table, score and threshold, or model), `objective_ref`, `constraints_ref[]`, `loss_or_threshold_basis`, `evidence_ref`, `validity_conditions` (population, setting), `version`, `authorized_by`, `missing_input_behaviour` (A12).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has objective (BCSOR:088) BCSO:0266 Objective: get blood to patients who need massive transfusion without delay.
- has part (BCSOR:001) BCSO:0130 Decision threshold: an ABC score of 2 or more.
- justified by (BCSOR:040) BCSO:0101 Evidence set: the derivation and validation cohorts of the score.
- constrained by (BCSOR:018) BCSO:0181 Safety invariant: the rule triggers release of group O or group-specific blood, never untested incompatible units.
- authorized by (BCSOR:053) BCSO:0174 Authority: the hospital transfusion committee adopts the rule.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: validated in adult trauma in centres with FAST available; not validated in children or in obstetric haemorrhage.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: rule version and source publication.
- Incoming: Controller BCSO:0031 links here with uses decision rule (BCSOR:093); Decision policy BCSO:0274 does too.

## 7. Domain profile bindings
Not warranted: decision rules are encoded in clinical decision support artifacts, which are formats rather than concept codes matching this class.

## 8. Physiological exemplar
The ABC score gives one point each for penetrating mechanism, positive focused assessment with sonography for trauma (FAST), arrival systolic pressure of 90 mmHg or less, and arrival heart rate of 120 beats/min or more; a score of 2 or more predicts the need for massive transfusion [S1, moderate]. A shock index (heart rate divided by systolic pressure) of 1 or more is associated with rising transfusion requirement [S2, moderate]. Both rules use heart rate, which rises in early haemorrhage but can fall at the phase II switch near 30 percent loss and is blunted in older or beta-blocked patients [S3, moderate] [S4, high].

## 9. Failure and pathophysiology
Rules fail outside their validated population, when inputs are missing and silently treated as normal, and when an input does not behave as the rule assumes. A heart-rate criterion scores a point in early compensation but can lose it during phase II sympathoinhibition, so a falling heart rate can lower the score while the patient deteriorates [S3, moderate]. Rules derived for accuracy may embed equal loss for both errors, which does not fit massive transfusion. [authoring judgment]

## 10. Observables and measurement
A rule is not measured; its performance is: sensitivity, specificity, predictive values and calibration in a validation cohort, and the net benefit across thresholds [S5, high]. Inputs carry their own units (mmHg, beats/min) and measurement procedures. [authoring judgment]

## 11. Temporal behaviour
A rule is applied at a time point (arrival values) or repeatedly; a score taken once on arrival can miss later deterioration. Rules age as practice and populations change and need revalidation. [authoring judgment]

## 12. Clinical reasoning use
Question: given these findings, what does our agreed rule recommend, and is this patient inside the rule's validity? The error from ignoring the class is unexplained variation, and the opposite error is following a rule outside the population it was built for. [authoring judgment]

## 13. Intervention and pharmacological evidence
Early activation of a massive transfusion protocol, guided by such rules, is recommended in guidelines for bleeding trauma patients [Evidence: guideline] [S6, high]; the evidence for specific scores comes from cohort derivation and validation studies [Evidence: observational] [S1, moderate].

## 14. Non-biological realization
A credit approval rule (approve when score exceeds a cut-off and no hard exclusion applies), or an autoscaling rule that adds capacity when utilization exceeds a threshold. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A function δ: E × S × O × C → A (or to a distribution over A), from evidence, state, objectives and constraints to an action space. In statistical decision theory, a Bayes rule chooses δ(x) = argmin_a E[L(a, θ) | x] for a declared loss L [S7, high]. A threshold rule is δ(x) = act if s(x) ≥ τ, else do not act, with τ set from the loss ratio or a declared risk tolerance [S5, high].

## 16. Parameters and ranges
- ABC score activation threshold | τ_ABC | 2 or more | points (0 to 4) | [S1, moderate]
- ABC systolic pressure criterion | SBP_ABC | 90 or less | mmHg | [S1, moderate]
- ABC heart rate criterion | HR_ABC | 120 or more | beats/min | [S1, moderate]
- shock index level associated with rising transfusion need | SI_crit | 1.0 or more | dimensionless | [S2, moderate]

## 17. Computational realization
A versioned `DecisionRule` artifact: typed inputs, mapping, threshold, validity conditions, missing-input behaviour and authority. RT05 evaluates it against the current state and evidence; RT09 checks preconditions and contraindications before any recommendation is shown as executable (A17, A18); RT12 records the rule version and inputs with each output so the decision can be replayed (A35). A missing input returns UNKNOWN with the missing field named, never a default "normal". [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names decision rule in its source basis or takes it directly as an argument.

## 19. Executable check
`apply_rule(rule, inputs, context)` confirms every input is present with compatible units and the context lies within the rule's validity conditions. It refuses to return a recommendation when an input is missing (returns UNKNOWN), refuses to apply the rule outside its declared population without a flag, refuses a rule whose output purports to permit or forbid an action rather than recommend one, and refuses to mark an action executable when a mandatory precondition fails or a hard contraindication is active.

## 20. Falsifier
If a rule applied in a new validation cohort within its declared boundary conditions performed no better than chance, or worse than clinician judgement at the same threshold, the rule as declared would be refuted for that setting.

## 21. Competency questions
- What does the rule recommend for these inputs, and which input drove the recommendation?
- Is this patient within the rule's validated population and setting?
- Which version of the rule was applied, and could the output be replayed?

## 22. Axiom bindings
- A17 Precondition enforcement: a rule's recommendation is not executable while a mandatory precondition is unmet.
- A18 Contraindication precedence: a hard contraindication blocks the recommended action.
- A31 Boundary-condition obligation: the rule states its validity limits.
- A35 Version provenance: the rule version used in a decision stays identifiable.
- A51 Decision objective explicitness: a rule names its objective, constraints and authority.

## 23. Source register
- S1: Nunez TC, Voskresensky IV, Dossett LA, Shinall R, Dutton WD and Cotton BA, 2009, Early prediction of massive transfusion in trauma: simple as ABC (assessment of blood consumption)?, Journal of Trauma 66(2):346 to 352.
- S2: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; shock chapter (chapter/page not verified); verified 2026-12-18.
- S5: Vickers AJ and Elkin EB, 2006, Decision curve analysis: a novel method for evaluating prediction models, Medical Decision Making 26(6):565 to 574.
- S6: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S7: Berger JO, Statistical Decision Theory and Bayesian Analysis, 2nd edition, 1985, Springer, New York, doi:10.1007/978-1-4757-4286-2, chapter 4 Bayesian Analysis (page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): BCSOR:093 uses decision rule is defined from a decision process, and the M03 Controller record uses it from a functional entity; the relation domain may need widening. There is no relation from a rule to the loss it minimizes, so the loss basis is an attribute. Heart-rate inputs in widely used haemorrhage rules carry the known phase II weakness; a profile should pair them with a non-heart-rate channel (for example lactate or base deficit) and should never read a falling heart rate as improvement.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
