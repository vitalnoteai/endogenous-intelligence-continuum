---
id: BCSO:0174
label: Authority
module: M11
parent: Information content entity
constraints: A12, A25, A32, A36
predicates: P007, P016
links:
  - BCSOR:059 BCSO:0179 | authority is conferred and bounded by a governing policy
  - BCSOR:031 BCSO:0109 | every grant carries provenance: who granted it, when, under which policy version
  - BCSOR:066 BCSO:0213 | an authority holds only within a declared scope of actions, settings and subjects
  - BCSOR:070 BCSO:0222 | an authority grant persists for a declared validity period
  - BCSOR:060 BCSO:0182 | grants, uses and revocations are recorded in the audit trail
---
# BCSO:0174 Authority

## 1. Identity
ID BCSO:0174, label Authority, module M11 Governance & Workflow, RC-3.0 parent Information content entity.
RC-3.0 definition: "Permission or mandate for an agent or role to make a decision, perform an action, or mutate authoritative state."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A deontic information content entity: a statement that a holder may (permission) or must (mandate) do something within a scope. It is about actions, not itself an action, so the release parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one grant: holder (agent or role), action class, scope, validity, grantor. Examples: the trauma team leader role may activate the massive transfusion protocol; the blood bank medical director may authorize emergency release of uncrossmatched group O red cells; a decision-support service may write draft (non-authoritative) problem-list entries but not signed ones.
- Role BCSO:0173: the bearer of authority. Test: remove the grant; the role still exists.
- Policy BCSO:0179: the general rule from which grants derive. Test: a policy speaks of classes of actor; an authority names a holder.
- Permission gate BCSO:0183: the control that checks authority at run time. Test: authority is the content checked, the gate is the checker.
- Authorization BCSO:0201 (M12): a decision record granting or denying a specific healthcare service under payer policy; narrower and episode-specific.

## 4. Necessary conditions
- A holder (agent or role). Without one it is a policy clause, not a grant.
- An action class or state class it covers. Without one nothing can be checked against it.
- A grantor with provenance. An authority no one granted cannot be verified and must be treated as UNKNOWN (A12).
- A scope and validity. Unbounded authority is not representable in a profile that requires deterministic validation (A34).

## 5. Required attributes
- `holder_ref` (Agent or Role), `action_classes[]`, `scope` (setting, patient set, consequence class), `kind` (permission or mandate), `granted_by`, `policy_ref` with version, `valid_from`, `valid_to`, `revoked_at`, `delegable` (boolean).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- governed by (BCSOR:059) BCSO:0179 Policy: the hospital transfusion policy confers emergency-release authority on named roles.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: credentialing committee approval, date, policy version.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: valid in the emergency department and operating theatres, not on general wards.
- persists for (BCSOR:070) BCSO:0222 Duration: a shift, an episode, or a credentialing period.
- recorded in (BCSOR:060) BCSO:0182 Audit trail: each use and each revocation is logged.
- Incoming: Role BCSO:0173, Human review BCSO:0175, Override BCSO:0176, Policy BCSO:0179 and Decision record BCSO:0184 are authorized by it; Permission gate BCSO:0183 is constrained by it.

## 7. Domain profile bindings
Not warranted: no external clinical terminology code expresses a holder-scoped permission grant; access-control standards express it structurally, which is recorded in field 14 rather than as a code binding.

## 8. Physiological exemplar
Not warranted: authority is a normative information object with no physiological counterpart; the clinical example of emergency-release authority is given in fields 3 and 12.

## 9. Failure and pathophysiology
Failures: authority missing when needed (the only person allowed to release blood is unreachable during massive haemorrhage); authority present but stale (a revoked credential still accepted); authority inferred from silence (no rule forbids it, so the system acts). The last is the failure P016 and P007 exist to block: UNKNOWN authority does not authorize consequence-bearing action [S1, high]. [authoring judgment]

## 10. Observables and measurement
Not warranted: authority is resolved by lookup against grants, not measured; its use is observed through audit-trail entries recorded under BCSO:0182.

## 11. Temporal behaviour
Grants start, may be suspended, and end by expiry or revocation. Emergency authority is typically short (one episode); credentialing authority runs for a renewal period set by local policy. The validity check must use the time of the act, not the time of review. [authoring judgment]

## 12. Clinical reasoning use
Question: may this agent, in this role, take this action now? In exsanguinating haemorrhage, group O red cells may be given before crossmatch or type-specific blood is available [S2, high]; restricting that emergency release to specified roles under a protocol, because delay carries more risk than unexpected antibodies, is local practice [authoring judgment]. Ignoring authority leads either to unsafe action by an unauthorized agent or to delay while authority is sought that the protocol already granted. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: authority is not itself an intervention; it is a precondition on interventions, and the evidence for specific emergency protocols is held with those interventions.

## 14. Non-biological realization
A permission assignment in RBAC [S3, high] or an attribute-based policy decision ("permit if subject.role = pharmacist and resource.type = order and action = verify") as in NIST ABAC guidance [S4, high]. Mapping kind: structural; the class is domain-neutral and reused as is.

## 15. Mathematical representation
A grant is a tuple α = (h, C, σ, k, [t0, t1], g, π), with holder h, action-class set C, scope predicate σ over context, kind k ∈ {permit, mandate}, validity interval, grantor g, and policy π. Authority(a, G_t) = ∃ α ∈ G_t : h(α) ∈ holders(agent(a), t) ∧ class(a) ∈ C ∧ σ(context(a)) ∧ t ∈ [t0, t1] ∧ ¬revoked(α, t). Evaluation is three-valued: if any term is unknown, the result is UNKNOWN, not FALSE or TRUE.

## 16. Parameters and ranges
Not warranted: authority has no universal numeric parameters; validity periods and consequence thresholds are profile and local-policy settings recorded with the policy.

## 17. Computational realization
An `AuthorityGrant` record in the governance state G_t held by RT06 (event-sourced state store). RT09 (assurance kernel) evaluates Authority(a, G_t) as one conjunct of P007 and triggers P016 when the result is UNKNOWN; RT10 executes only actions RT09 admits [S1, high]. RT12 replays decisions against the grants in force at the time, not the current ones. Higher-consequence or irreversible action classes require a grant whose scope explicitly includes that consequence class (A36). [authoring judgment]

## 18. Predicate roles
- P007 ActionAdmissible(a, Z_t): Authority supplies the Authority(a, G_t) conjunct; P007 names BCSO:0174 in its release source [S1, high].
- P016 SafeAbstentionRequired(Z_t, action, Profile): unknown or insufficient authority, with no explicit safe exception, forces abstention or escalation; P016 names BCSO:0174 [S1, high].

## 19. Executable check
`authority(a, G_t)` returns TRUE, FALSE or UNKNOWN. It refuses to return TRUE when the grant has no provenance, when the act time falls outside the validity interval, when the grant was revoked before the act, or when the action's consequence class exceeds the grant's scope; it returns UNKNOWN, never TRUE, when the holder's role at time t cannot be resolved.

## 20. Falsifier
If a runtime that treats UNKNOWN authority as permission produced no more unauthorized consequence-bearing actions under fault injection than one that abstains, the abstention rule of P016 would add cost without safety benefit for that profile.

## 21. Competency questions
- Who granted this authority, under which policy version, and was it valid at the time of the act?
- Does this grant cover this consequence class?
- When authority is unknown, did the system abstain or escalate?

## 22. Axiom bindings
- A12 Uncertainty explicitness: unknown authority is not collapsed into permitted.
- A25 Authority before mutation: authoritative state mutation and high-consequence action are gated on authority.
- A32 Safety priority: authority dominates performance optimization; a faster path without authority is not admissible.
- A36 Reversibility awareness: irreversible action classes require correspondingly stronger grants.

## 23. Source register
- S1: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007, P016, including runtime_crossref.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), chapter 3 Shock, blood replacement section; page not verified; verified 2026-12-18.
- S3: Sandhu RS, Coyne EJ, Feinstein HL and Youman CE, 1996, Role-based access control models, IEEE Computer 29(2):38 to 47.
- S4: Hu VC et al., 2014, Guide to Attribute Based Access Control (ABAC) Definition and Considerations, NIST Special Publication 800-162.

## 24. Known gaps and limitations
Finding for the RC-2.2 core, carried into RC-3.0: the definition does not require scope, validity or grantor, yet P007 evaluates Authority against a time-indexed governance state G_t, so a profile must add them. "Permission or mandate" joins two deontic modes that behave differently (a mandate creates an obligation, which belongs with P008 ObligationsResolved). Delegation of authority has no BCSOR relation and is held as an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
