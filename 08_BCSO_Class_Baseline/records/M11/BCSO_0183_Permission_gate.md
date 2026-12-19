---
id: BCSO:0183
label: Permission gate
module: M11
parent: BCSO:0116
constraints: A12, A17, A18, A25, A33
predicates: P007, P016
links:
  - BCSOR:018 BCSO:0174 | constrained by: the gate opens only when the required authority is present
  - BCSOR:018 BCSO:0181 | constrained by: the gate stays closed when the action would violate a safety invariant
  - BCSOR:041 BCSO:0144 | the gate checks that every mandatory precondition of the action holds
  - BCSOR:042 BCSO:0145 | the gate blocks when an active hard contraindication applies
  - BCSOR:045 BCSO:0175 | where policy requires it, the gate opens only after a human review has completed
  - BCSOR:059 BCSO:0179 | which actions are gated and on what conditions is set by policy
  - BCSOR:060 BCSO:0182 | every gate decision, open or closed, is recorded in the audit trail
---
# BCSO:0183 Permission gate

## 1. Identity
ID BCSO:0183, label Permission gate, module M11 Governance & Workflow, RC-3.0 parent Mechanism (BCSO:0116).
RC-3.0 definition: "A control that prevents an action or authoritative state mutation unless required authority and conditions are satisfied."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A control mechanism: a causally organized check realized by a component (software check, physical interlock, procedural sign-off) that stands between a proposed action and its execution. The RC-3.0 parent Mechanism BCSO:0116 fits that reading, as it does for Defense mechanism BCSO:0295. [authoring judgment]

## 3. Scope and distinctions
An instance is one gate on one class of action: the blood bank system refusing to issue crossmatched units until a valid group and screen sample is registered, unless emergency release is invoked by an authorized role; a pharmacy verification gate on high-risk medication orders; a write gate that keeps decision-support output as draft until signed.
- Authority BCSO:0174: the content the gate checks. Test: the gate is the checker, authority is what is checked.
- Precondition BCSO:0144 (M09): a condition on an action. The gate enforces it.
- Human review BCSO:0175: a human judging content; the gate may require that a review has completed, but it does not judge.
- Safety invariant BCSO:0181: a rule over states; the gate is one way of enforcing it at the action boundary.
- Controller BCSO:0031 (M03): regulates a variable toward a target. A gate does not regulate; it admits or blocks.

## 4. Necessary conditions
- A gated action class (or class of state mutation).
- A decision function over authority and conditions with outcome open or closed.
- Placement before execution: a check after the fact is an audit, not a gate.
- Default closed: on UNKNOWN the gate does not open unless an explicit safe exception exists (P016, A12).

## 5. Required attributes
- `gate_id`, `action_class`, `required_authority`, `preconditions[]`, `invariants[]`, `contraindication_checks[]`, `required_reviews[]`, `exception_rules[]` with authority, `policy_ref` with version, `default` (closed).

## 6. Connections
- is_a Mechanism (release parent, BCSO:0116): the entities and activities through which an action is admitted or blocked.
- constrained by (BCSOR:018) BCSO:0174 Authority: only the emergency-release role can open the uncrossmatched-issue gate.
- constrained by (BCSOR:018) BCSO:0181 Safety invariant: no issue of red cells ABO-incompatible with the recorded recipient group.
- requires precondition (BCSOR:041) BCSO:0144 Precondition: a valid, correctly labelled sample registered for crossmatched issue.
- contraindicated by (BCSOR:042) BCSO:0145 Contraindication: a documented refusal of blood products blocks issue for that patient.
- requires prior completion of (BCSOR:045) BCSO:0175 Human review: radiologist confirmation before an AI finding is filed as final.
- governed by (BCSOR:059) BCSO:0179 Policy: the transfusion and medication-safety policies.
- recorded in (BCSOR:060) BCSO:0182 Audit trail: each open and close with reasons.

## 7. Domain profile bindings
Not warranted: a permission gate is an enforcement mechanism; the XACML policy enforcement point is the nearest engineering construct, but it is an architecture role rather than a terminology code.

## 8. Physiological exemplar
Not warranted: a permission gate is a governance mechanism with no physiological counterpart; the blood bank issue gate in fields 3 and 6 is the clinical example.

## 9. Failure and pathophysiology
Gate failures: fail-open on error or timeout (the check service is down, so the action proceeds); gates with no emergency path, which staff bypass outside the system; too many low-value gates, producing the same fatigue as low-value alerts [S1, moderate]; and gates placed after execution. In haemorrhage, a gate that blocks issue until a crossmatch is complete without an emergency-release path would delay life-saving transfusion, which is why emergency release with group O red cells exists [S2, high]. [authoring judgment]

## 10. Observables and measurement
Gate decision counts by outcome, time added per gated action (seconds), exception-rule use rate, and fail-open events (should be zero) are measurable from logs [authoring judgment].

## 11. Temporal behaviour
A gate decision is evaluated at the moment the action is proposed; its inputs (authority validity, preconditions) must be current at that time. The time a gate adds must fit the action's decision horizon, which is why emergency paths are pre-authorized rather than requested at the bedside. [authoring judgment]

## 12. Clinical reasoning use
Question: is anything stopping this action from executing that should, and is anything stopping it that should not? Ignoring the class leaves enforcement to memory and individual vigilance, which a gate replaces with a check that cannot be skipped silently. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a gate is a governance control, not a clinical intervention; evidence for specific gated checks, such as bedside verification, belongs to the intervention records they protect.

## 14. Non-biological realization
A policy enforcement point in an access-control architecture, which intercepts requests and enforces the decision of a policy decision point [S3, high]; an execution monitor that halts a program before it violates a safety property [S4, high]. Mapping kind: identity/reuse; the class is domain-neutral.

## 15. Mathematical representation
A gate is a function γ: (a, Z_t, G_t) → {open, closed} with γ = open iff Authority(a, G_t) = TRUE ∧ ∀ p ∈ Pre(a): p(Z_t) = TRUE ∧ ∀ I ∈ Inv: I(next(Z_t, a)) = TRUE ∧ ¬HardContra(a, Z_t) ∧ ∀ r ∈ Rev(a): done(r), or an authorized exception rule e applies with its residual conditions met. Any UNKNOWN term yields closed. Execution monitors can enforce exactly properties of this prefix-closed safety kind [S4, high].

## 16. Parameters and ranges
Not warranted: the time a gate may add and the acceptable exception rate depend on the action class and setting, and no general range is supported by sources.

## 17. Computational realization
The admission step of RT09 (assurance kernel), which evaluates P007 ActionAdmissible and P016 SafeAbstentionRequired before RT10 executes anything [S5, high]. The gate is default-closed, records every decision through RT06, and exposes its exception rules as explicit, authority-bearing paths. RT13 exports gate logic for model checking. [authoring judgment]

## 18. Predicate roles
- P007 ActionAdmissible(a, Z_t): the gate is the mechanism in which the predicate's authority, precondition and hard-contraindication terms are evaluated before execution, and its default-closed outcome is where a FALSE or UNKNOWN term stops the action; P007 names BCSO:0183 in its source basis [S6, high].
- P016 SafeAbstentionRequired(Z_t, action, Profile): the gate is where an UNKNOWN or insufficient authority, evidence, integrity, monitoring or mapping term is converted into abstention or escalation, since it opens only on an explicit safe exception; P016 names BCSO:0183 in its source basis [S6, high].

## 19. Executable check
`gate(a, Z_t, G_t)` refuses (returns closed) when authority is FALSE or UNKNOWN, when any mandatory precondition is not TRUE, when the resulting state would violate an invariant, when a hard contraindication is active, or when a required review is incomplete, unless a named exception rule with valid authority applies. It also refuses to be configured fail-open.

## 20. Falsifier
If fault injection showed that actions blocked by the gate were executed anyway through paths the gate does not see, or that the gate opens on UNKNOWN inputs, the record's claim that the gate prevents unauthorized mutation would be false for that runtime.

## 21. Competency questions
- Why was this action blocked or admitted, and by which gate condition?
- Which exception rule was used, and by whom?
- Has any gate opened with an UNKNOWN input?

## 22. Axiom bindings
- A12 Uncertainty explicitness: UNKNOWN inputs keep the gate closed rather than being read as satisfied.
- A17 Precondition enforcement: an action whose mandatory precondition is unsatisfied is not executable.
- A18 Contraindication precedence: a hard contraindication blocks unless an authorized exception rule applies.
- A25 Authority before mutation: authoritative mutation and high-consequence action are gated on authority.
- A33 No hidden semantic mutation: automated proposals do not reach authoritative state without passing the gate.

## 23. Source register
- S1: van der Sijs H, Aarts J, Vulto A and Berg M, 2006, Overriding of drug safety alerts in computerized physician order entry, Journal of the American Medical Informatics Association 13(2):138 to 147.
- S2: Robinson S et al., 2018, The administration of blood components: a British Society for Haematology guideline, Transfusion Medicine 28(1):3 to 21.
- S3: OASIS, 2013, eXtensible Access Control Markup Language (XACML) Version 3.0, OASIS Standard, 22 January 2013, section 3.1 Data-flow model (policy enforcement point and policy decision point); verified 2026-12-18.
- S4: Schneider FB, 2000, Enforceable security policies, ACM Transactions on Information and System Security 3(1):30 to 50.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007, P016, including runtime_crossref.
- S6: BCSO-UBSRL RC-3.0 release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007 and P016 definitions and source_basis.

## 24. Known gaps and limitations
RC-3.0 C029 moved the parent to Mechanism BCSO:0116, so the gate is no longer read as a relation, and RC-3.0 added this class to the source basis of P007 and P016, so field 18 states both roles rather than noting their absence. No BCSOR relation reads "gates" or "checks" from a gate to the action class it controls, so the gated action class is held as an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
