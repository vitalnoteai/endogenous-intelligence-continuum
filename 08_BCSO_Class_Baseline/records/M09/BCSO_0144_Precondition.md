---
id: BCSO:0144
label: Precondition
module: M09
parent: Information content entity
constraints: A17, A12
predicates: P007
links:
  - BCSOR:032 BCSO:0104 | has uncertainty: a precondition's status can be unknown, and unknown is not satisfied
  - BCSOR:031 BCSO:0109 | has provenance: the evidence that the condition holds carries its source and time
  - BCSOR:059 BCSO:0179 | governed by: preconditions are set by protocol, policy or product licence
  - BCSOR:060 BCSO:0184 | recorded in: each evaluation of the precondition is recorded with the decision
---
# BCSO:0144 Precondition

## 1. Identity
ID BCSO:0144, label Precondition, module M09 Intervention & Treatment Logic, RC-3.0 parent Information content entity.
RC-3.0 definition: "Condition that must hold before an action, transition, or intervention is valid or permitted."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared condition, evaluated against state to TRUE, FALSE or UNKNOWN. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a condition that must hold before an action: time since injury within 3 hours for tranexamic acid; ABO compatibility (or emergency group O release) before red cell transfusion; a secured airway before anaesthetic induction; informed consent or a documented emergency exception.
- Contraindication BCSO:0145: a condition that blocks or raises the bar. A precondition must hold; a contraindication must not. Some conditions can be written either way; the record keeps the one the source uses.
- Requirement BCSO:0180: a general obligation on a system. A precondition is tied to a specific action and evaluated before it.
- Safety invariant BCSO:0181: must hold always; a precondition must hold at the moment of action.
- Permission gate BCSO:0183: the mechanism that enforces preconditions and authority.

## 4. Necessary conditions
- Tied to a named action, transition or intervention.
- Evaluable against state at the time of action.
- Mandatory or advisory status declared.

## 5. Required attributes
- `action_ref`, `condition` (expression over state variables), `mandatory` (true or false), `evaluation` (TRUE, FALSE, UNKNOWN) with time, `evidence_refs`, `exception_rule_ref` if any, `source` (protocol, licence, policy).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: time of injury may be unknown in an unwitnessed fall.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: who documented the time of injury, from what source.
- governed by (BCSOR:059) BCSO:0179 Policy: the major haemorrhage protocol and transfusion policy.
- recorded in (BCSOR:060) BCSO:0184 Decision record: the evaluation and outcome at the time of the decision.
- Incoming: Intervention BCSO:0133 and Intervention sequence BCSO:0143 require it.

## 7. Domain profile bindings
Not warranted: Precondition is a neutral rule element, and clinical terminologies do not code preconditions apart from the conditions they express.

## 8. Physiological exemplar
Tranexamic acid in bleeding trauma is recommended as early as possible and within 3 hours of injury [S1, moderate]; in CRASH-2, treatment after 3 hours appeared to increase the risk of death due to bleeding [S2, moderate]. Time since injury within 3 hours is therefore a precondition. Red cell transfusion requires compatibility; emergency release of group O red cells is the declared exception when there is no time for typing [S3, high].

## 9. Failure and pathophysiology
Preconditions fail when they are assumed rather than evaluated, when UNKNOWN is read as TRUE (an unknown injury time treated as "within 3 hours"), or when they go stale (a precondition true at decision time but false by administration). [authoring judgment]

## 10. Observables and measurement
Each precondition is evaluated from declared observables: documented time of injury, blood group and crossmatch result, airway status [S3, high] [authoring judgment].

## 11. Temporal behaviour
Preconditions are time-indexed and can expire; time-window preconditions become false as time passes, so evaluation time must be close to action time. [authoring judgment]

## 12. Clinical reasoning use
Question: is everything that must be true before this action actually known to be true now? The error from ignoring the class is acting on an assumption that was never checked. [authoring judgment]

## 13. Intervention and pharmacological evidence
Starting tranexamic acid within 3 hours of injury is recommended [Evidence: guideline] [S1, moderate], based on an exploratory analysis of trial data showing harm when started later [Evidence: RCT] [S2, moderate].

## 14. Non-biological realization
A deployment gate that requires passing tests and an approved change ticket before release; a database transaction's precondition check. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A predicate π_a(x(t)) → {TRUE, FALSE, UNKNOWN} over state; the action a is executable at t only if π_a(x(t)) = TRUE for every mandatory π_a, with UNKNOWN treated as not satisfied unless an explicit exception applies.

## 16. Parameters and ranges
- time window for starting tranexamic acid after injury | t_max | 3 | h | [S1, moderate]

## 17. Computational realization
A `Precondition` expression attached to an action. RT09 (assurance kernel) evaluates all mandatory preconditions as the Preconditions term of P007 ActionAdmissible at the time of action and refuses to treat UNKNOWN as TRUE; RT06 (event-sourced state store) records each evaluation with time and evidence; RT11 (monitor) re-evaluates time-sensitive preconditions before administration. [authoring judgment]

## 18. Predicate roles
- P007 ActionAdmissible(a, Z_t): this class supplies the Preconditions(a, Z_t) conjunct; UNKNOWN does not authorize consequence-bearing action unless an explicit safe exception exists [S4, high]. P007's release source names BCSO:0133, BCSO:0174 and BCSO:0181, not this class; it is bound here because the conjunct reads it.

## 19. Executable check
`evaluate_precondition(p, state, t)` returns TRUE, FALSE or UNKNOWN; the admissibility check refuses execution when any mandatory precondition is FALSE or UNKNOWN without an exception rule (A12, A17), and refuses an evaluation older than the precondition's validity period.

## 20. Falsifier
If actions blocked by an unmet precondition had outcomes no worse when carried out anyway (for example tranexamic acid after 3 hours causing no excess bleeding death in further trials), the precondition would be wrong for that action.

## 21. Competency questions
- Which preconditions must hold for this action, and is each TRUE, FALSE or UNKNOWN now?
- When was each evaluated, and from what evidence?

## 22. Axiom bindings
- A17 Precondition enforcement: an intervention is not executable while a mandatory precondition is unsatisfied.
- A12 Uncertainty explicitness: an unknown precondition is not collapsed into satisfied.

## 23. Source register
- S1: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S2: CRASH-2 collaborators, 2011, The importance of early treatment with tranexamic acid in bleeding trauma patients: an exploratory analysis of the CRASH-2 randomised controlled trial, Lancet 377(9771):1096 to 1101.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61), section on blood replacement; specific page not verified; verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007.

## 24. Known gaps and limitations
Finding for the RC-2.2 core, carried into RC-3.0: P007's source basis does not name this class, although its Preconditions conjunct is this class's whole job. The definition covers transitions as well as actions; preconditions on state transitions (not actions) are not otherwise modelled in this module. The line between a precondition and a contraindication depends on how a source phrases the rule.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
