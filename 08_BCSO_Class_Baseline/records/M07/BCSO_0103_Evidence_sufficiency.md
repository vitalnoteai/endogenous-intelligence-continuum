---
id: BCSO:0103
label: Evidence sufficiency
module: M07
parent: Quality
constraints: A12, A36
predicates: P006, P016
links:
  - BCSOR:018 BCSO:0180 | sufficiency is judged against declared evidence requirements
  - BCSOR:018 BCSO:0130 | sufficiency depends on the decision threshold for the action
  - BCSOR:027 BCSO:0105 | moderated by: missing required items lower sufficiency
  - BCSOR:027 BCSO:0106 | moderated by: unresolved conflict lowers sufficiency
---
# BCSO:0103 Evidence sufficiency

## 1. Identity
ID BCSO:0103, label Evidence sufficiency, module M07 Observation & Evidence, RC-3.0 parent Quality.
RC-3.0 definition: "Degree to which an evidence set meets declared requirements for a decision, inference, or action."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of an evidence set relative to a declared requirement. Parent fits. It is a degree, which P006 reduces to TRUE, FALSE or UNKNOWN for a given use. [authoring judgment]

## 3. Scope and distinctions
An instance is the degree to which one set meets one requirement: "the massive transfusion set meets the activation rule (ABC score 3 of 4)".
- Evidence quality BCSO:0102: about each item or body of evidence. Test: would adding another item of the same quality change the answer? It changes sufficiency, not quality.
- Evidence set BCSO:0101: the bearer.
- Decision threshold BCSO:0130: the probability or criterion at which action is warranted; sufficiency asks whether the evidence reaches it.
- Diagnostic confidence BCSO:0125: belief in a conclusion; sufficiency is about the evidence relative to a use.
- Information gain BCSO:0131 and Value of information BCSO:0275: whether more evidence would help, not whether current evidence suffices.

## 4. Necessary conditions
- An evidence set.
- A declared requirement for a named decision, inference or action. Without one, sufficiency is undefined.
- An evaluation of the set against each requirement.

## 5. Required attributes
- `set_ref`, `use_ref`, `requirements[]` with policy source, `per_requirement_status` (met, unmet, unknown), `degree` (profile scale), `consequence_class` (A36), `time` (A02).

## 6. Connections
- is_a Quality (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0180 Requirement: the declared evidence requirements for the use.
- constrained by (BCSOR:018) BCSO:0130 Decision threshold: a lower threshold (high harm from waiting, low harm from acting) needs less evidence.
- moderated by (BCSOR:027) BCSO:0105 Missingness: a required but missing item leaves the requirement unknown.
- moderated by (BCSOR:027) BCSO:0106 Evidence conflict: unresolved conflict prevents a requirement being met.
- Incoming: Evidence quality BCSO:0102 contributes to it.

## 7. Domain profile bindings
Not warranted: sufficiency is a profile-relative judgement, and no external terminology codes "evidence meets declared requirement" generically.

## 8. Physiological exemplar
A trauma patient with penetrating abdominal injury, positive FAST and systolic pressure 85 mmHg meets three of four ABC items, which is sufficient for massive transfusion activation under the usual rule of two or more [S1, moderate]. The same set is insufficient to localise the bleeding source for embolisation, which needs imaging; sufficiency depends on the use.

## 9. Failure and pathophysiology
Reasoning fails when missing evidence is read as sufficient by default, when a requirement for a low-consequence action is applied to a high-consequence one (A36), and when waiting for more evidence costs more than acting (sufficiency must be judged against the threshold, not perfection) [S2, high] [authoring judgment].

## 10. Observables and measurement
Computed, not measured: fraction of requirements met, and for probabilistic requirements the posterior probability compared with the treatment threshold [S2, high].

## 11. Temporal behaviour
Sufficiency changes as items arrive, age past their freshness limits, or as the decision horizon shortens and the threshold moves. It must be re-evaluated at each decision point. [authoring judgment]

## 12. Clinical reasoning use
Question: do we have enough to act, or to stop testing? The error from ignoring the class is either acting on inadequate evidence or delaying a time-critical action for evidence the decision does not need. [S2, high]

## 13. Intervention and pharmacological evidence
In bleeding trauma patients, guidelines support activating massive transfusion on a declared clinical prediction rule rather than waiting for laboratory confirmation, which treats the rule as sufficient evidence for that action [Evidence: guideline] [S3, moderate].

## 14. Non-biological realization
A deployment gate that requires all mandatory checks to pass before promotion to production; a missing check is not a pass. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Suff(E, U, Π) ∈ {TRUE, FALSE, UNKNOWN}: TRUE if every requirement r ∈ Π(U) is met by E; FALSE if any is definitively unmet; UNKNOWN otherwise. For a probabilistic requirement, met if P(H | E) ≥ p* where p* is the treatment threshold, p* = C / (C + B) for net harm C of treating the unaffected and net benefit B of treating the affected [S2, high].

## 16. Parameters and ranges
- ABC score activation threshold | ABC_thr | 2 or more | count of positive items | [S1, moderate]
- treatment threshold formula inputs | p_star | C / (C + B), between 0 and 1 | probability | [S2, high]

## 17. Computational realization
RT05 (semantic validator) computes sufficiency per requirement from the evidence set and the policy resolved by RT03 (ontology and profile resolver), returning three-valued P006. RT09 (assurance kernel) uses it to gate consequence-bearing actions; FALSE or UNKNOWN without a safe exception produces P016 abstention or escalation. [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient(E, Use, Profile): this class is the quality that P006 evaluates; P006 is its three-valued output for a use [S4, high]. The release source basis of P006 names BCSO:0101 (the set), not this class, so the binding is by role.
- P016 SafeAbstentionRequired(Z_t, action, Profile): "required evidence ... insufficient" is one trigger; an insufficient or UNKNOWN sufficiency is its input [S4, high].

## 19. Executable check
`sufficiency(E, use, profile)` refuses to return TRUE when any required item is missing or any required conflict is unresolved, refuses to evaluate without a declared use, and refuses to apply a requirement set declared for a lower consequence class than the proposed action.

## 20. Falsifier
If, under the declared requirements, actions taken on sets judged sufficient had no better outcomes than actions taken on sets judged insufficient, the requirements do not define sufficiency for that use.

## 21. Competency questions
- Does the evidence meet each declared requirement for this action?
- Which requirement is unmet or unknown, and what would satisfy it?
- Is the requirement set appropriate to the consequence of the action?

## 22. Axiom bindings
- A12 Uncertainty explicitness: unknown requirements stay UNKNOWN, not met.
- A36 Reversibility awareness: irreversible or high-consequence actions raise the evidence requirement.

## 23. Source register
- S1: Nunez TC et al., 2009, Early prediction of massive transfusion in trauma: simple as ABC (assessment of blood consumption)? Journal of Trauma 66(2):346 to 352.
- S2: Pauker SG and Kassirer JP, 1980, The threshold approach to clinical decision making, New England Journal of Medicine 302(20):1109 to 1117.
- S3: American College of Surgeons Trauma Quality Improvement Program, 2014 (released October 2014), ACS TQIP Massive Transfusion in Trauma Guidelines, American College of Surgeons, Chicago; Triggers for Initiating Massive Transfusion, p. 4; verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P006 and P016.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): P006 names Evidence set BCSO:0101 in its source basis but not this class, although P006 is the operational form of evidence sufficiency. The definition says "degree", but P006 is three-valued; profiles must map the degree to TRUE, FALSE and UNKNOWN. There is no release relation from sufficiency to the specific action it gates; BCSOR:041 requires precondition runs from the action.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
