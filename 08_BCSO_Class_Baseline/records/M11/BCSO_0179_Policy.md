---
id: BCSO:0179
label: Policy
module: M11
parent: Information content entity
constraints: A32, A35, A38, A51, A52
predicates: none
links:
  - BCSOR:001 BCSO:0180 | has part: a policy is made of individual requirements
  - BCSOR:088 BCSO:0266 | a policy serves a declared objective
  - BCSOR:053 BCSO:0174 | a policy is issued under the authority of a body entitled to make it
  - BCSOR:031 BCSO:0109 | each policy version carries provenance: author, approver, date, source
  - BCSOR:068 BCSO:0209 | a policy is valid in the domain profile for which it was written
  - BCSOR:092 BCSO:0272 | a policy encodes a declared tolerance for the risks it accepts
---
# BCSO:0179 Policy

## 1. Identity
ID BCSO:0179, label Policy, module M11 Governance & Workflow, RC-3.0 parent Information content entity.
RC-3.0 definition: "Normative rule or set of rules governing which action, priority, access, or process is permitted, forbidden, or required, and under which decision rules and decision policies operate."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A normative information content entity: it says what may, must or must not be done, by whom and in what order. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a versioned rule or rule set: a hospital massive transfusion protocol, a blood-release policy, an access-control policy for the electronic record, a policy that AI-generated findings require radiologist confirmation.
- Requirement BCSO:0180: a single condition that must be satisfied. A policy is usually a set of requirements plus priorities and scope. Test: does it contain priorities or role assignments as well as conditions?
- Decision rule BCSO:0273 (M17): maps evidence and state to a recommended choice for a single decision, without permitting or forbidding it. Test: does it recommend what is best, or govern what is permitted?
- Decision policy BCSO:0274 (M17): a strategy that selects among permitted actions over sequential decisions; the word "policy" there is a control-theory term. Both classes operate under a Policy in the sense of this class.
- Coverage rule BCSO:0200 (M12): a subclass of Policy for payer coverage.
- Authority BCSO:0174: a grant to a holder that a policy confers.

## 4. Necessary conditions
- Normative content (permission, obligation, prohibition, priority). Purely descriptive guidance is not a policy.
- A scope: to which agents, actions and settings it applies.
- An issuing authority. A rule no one is entitled to issue does not govern.
- A version. Without one, decisions cannot be tied to the policy in force (A35).

## 5. Required attributes
- `policy_id`, `version`, `issuer_ref`, `authority_ref`, `scope`, `rules[]` (requirements), `priorities` among rules and objectives (A38), `effective_from`, `superseded_at`, `objective_refs[]`, `risk_tolerance_ref`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has part (BCSOR:001) BCSO:0180 Requirement: "two patient identifiers checked at the bedside" is one requirement of the transfusion policy.
- has objective (BCSOR:088) BCSO:0266 Objective: get blood to the bleeding patient fast while preventing ABO-incompatible transfusion.
- authorized by (BCSOR:053) BCSO:0174 Authority: the hospital transfusion committee's mandate.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: version history, approvers, evidence cited.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile: adult trauma care in a given institution.
- has risk tolerance (BCSOR:092) BCSO:0272 Risk tolerance: accepting uncrossmatched group O release under emergency conditions.
- Incoming: Agent BCSO:0172 is constrained by it; Role BCSO:0173, Authority BCSO:0174, Human review BCSO:0175, Handoff BCSO:0178, Requirement BCSO:0180, Safety invariant BCSO:0181, Audit trail BCSO:0182 and Permission gate BCSO:0183 are governed by it; Target state BCSO:0018 and Objective BCSO:0266 point to it as well; Decision rule BCSO:0273 and Decision policy BCSO:0274 operate under it.

## 7. Domain profile bindings
In an access-control profile, OASIS XACML 3.0 Policy and PolicySet are clean structural matches for machine-executable policies [S1, high]. Mapping kind: structural; XACML covers access decisions, not clinical priority rules.

## 8. Physiological exemplar
Not warranted: a policy is a normative artifact with no physiological counterpart; the clinical example of a massive transfusion protocol is given in fields 3 and 12.

## 9. Failure and pathophysiology
Policy failures: conflicting policies with no declared priority (A38), stale policies still applied after revision, policies that cannot be executed in the time the situation allows, and policies encoded in software that silently diverge from the approved text. Each produces decisions that cannot be justified after the fact. [authoring judgment]

## 10. Observables and measurement
Not warranted: a policy is not measured; compliance with it is measured through actions and records, and those measures belong to Audit trail BCSO:0182 and to the processes governed.

## 11. Temporal behaviour
Policies are versioned and have effective and superseded dates; a decision is judged against the version in force at the time of the decision, not the current one (A35). Review cycles are institutional. [authoring judgment]

## 12. Clinical reasoning use
Question: what does the governing policy permit, require or prioritize here? Massive transfusion protocols pre-specify product ratios and release steps so that the bedside team does not negotiate each unit during haemorrhage; the PROPPR trial compared 1:1:1 with 1:1:2 plasma, platelet and red cell ratios within such protocols [S2, high]. Ignoring the class means each decision is made ad hoc and cannot be audited against an agreed rule.

## 13. Intervention and pharmacological evidence
In PROPPR, a 1:1:1 ratio did not significantly change 24-hour or 30-day all-cause mortality compared with 1:1:2, though more patients in the 1:1:1 group achieved haemostasis and fewer died of exsanguination by 24 hours [Evidence: RCT] [S2, high]. This is evidence about a policy's content, not about policy as a class.

## 14. Non-biological realization
An XACML or Open Policy Agent policy that permits or denies API calls [S1, high]; a power-system operating procedure that sets load-shedding priorities. Mapping kind: structural; the class is domain-neutral.

## 15. Mathematical representation
A policy is Π = (S, R, ≻, v) with scope predicate S over (agent, action, context), rule set R where each r maps a context to {permit, deny, oblige, not applicable}, a priority order ≻ over rules and objectives, and version v. Combination under ≻ (for example deny-overrides) yields a single decision per request, as in XACML combining algorithms [S1, high].

## 16. Parameters and ranges
Not warranted: a policy's numeric content (ratios, thresholds) belongs to the specific rules and their domain records, not to policy as a class.

## 17. Computational realization
A versioned `Policy` object resolved by RT03 (ontology and profile resolver). RT09 (assurance kernel) evaluates admissibility against the version in force; RT05 (semantic validator) refuses a policy set whose rules conflict with no declared priority; RT12 replays decisions against the policy version recorded at the time; RT13 can export the rules for model checking. [authoring judgment]

## 18. Predicate roles
No release predicate names Policy in its source basis. P007 ActionAdmissible evaluates its safety and authority terms against policy; P008 ObligationsResolved accepts cancellation "by authorized policy"; P014 VersionClosed requires the policy version to be resolvable [S3, high].

## 19. Executable check
`load_policy(policy)` refuses a policy with no version, no issuer or no scope; refuses a policy set in which two rules give conflicting decisions for the same request with no declared priority or combining rule; and refuses a decision trace that references a policy version not in the registry.

## 20. Falsifier
If decisions made under explicit, versioned policies were no more reproducible on replay and no easier to justify on audit than decisions made under unwritten local practice, the claim that policy must be an explicit versioned object would be unsupported.

## 21. Competency questions
- Which policy version governed this action at the time?
- When two policies conflict, which takes priority and on whose authority?
- What objective and risk tolerance does this policy encode?

## 22. Axiom bindings
- A32 Safety priority: legal constraints and explicit prohibitions in policy dominate performance optimization.
- A35 Version provenance: the policy version used in a decision is identifiable later.
- A38 Goal plurality: conflicting objectives are resolved by declared priorities or authority in the policy.
- A51 Decision objective explicitness: a policy names its objective, constraints and authority.
- A52 Value plurality: a policy that aggregates stakeholder values makes its aggregation rule and authority explicit.

## 23. Source register
- S1: OASIS, 2013, eXtensible Access Control Markup Language (XACML) Version 3.0, OASIS Standard, 22 January 2013.
- S2: Holcomb JB et al. (PROPPR Study Group), 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5):471 to 482.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007, P008, P014.

## 24. Known gaps and limitations
RC-3.0 C064 separated the three classes in the release: Policy permits, forbids or requires and governs the decision rules and decision policies used in its scope, Decision rule recommends for a single decision without authorizing it, and Decision policy selects among permitted actions over a series, so the criterion this record had to supply is now stated in the definitions. BCSOR:092 has risk tolerance is used because the relation's domain explicitly includes policy.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
