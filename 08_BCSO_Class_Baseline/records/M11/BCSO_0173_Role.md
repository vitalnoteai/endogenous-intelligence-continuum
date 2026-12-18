---
id: BCSO:0173
label: Role
module: M11
parent: Specifically dependent continuant
constraints: A01, A25, A38
predicates: none
links:
  - BCSOR:004 BCSO:0172 | function of: a role exists only as borne by an agent in a declared context
  - BCSOR:005 BCSO:0014 | a role is realized in the processes in which its bearer acts
  - BCSOR:053 BCSO:0174 | the actions a role may take are authorized by the authority attached to it
  - BCSOR:059 BCSO:0179 | roles are defined and assigned under organizational policy
  - BCSOR:092 BCSO:0272 | a role that holds decision authority carries a declared risk tolerance
---
# BCSO:0173 Role

## 1. Identity
ID BCSO:0173, label Role, module M11 Governance & Workflow, frozen parent Specifically dependent continuant.
Frozen definition: "A context-dependent function, responsibility, or participation that can be borne or realized by an agent within a declared process, organization, or governance context."
Development record. RC-2.2 frozen definition controls.

## 2. Ontological category
A realizable dependent entity: it exists only while borne by an agent and is realized in processes. In Basic Formal Ontology a role is a realizable entity that inheres in its bearer because of external circumstances and can be lost without the bearer changing physically, unlike a function, which follows from the bearer's own make-up [S1, high]. The frozen parent Specifically dependent continuant fits. The frozen definition's "function" and "participation" do not fit BFO usage (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is one role borne by one agent in one context: Dr A as trauma team leader for the resuscitation that started at 02:14; the blood bank as issuer of emergency-release group O red cells; the on-call surgeon as escalation recipient.
- Agent BCSO:0172: the bearer. Test: does it outlast the context? The physician does; "team leader for this resuscitation" does not.
- Authority BCSO:0174: the permission attached to a role. Test: a role can exist with no authority to mutate state (an observer); authority cannot be exercised without a bearer.
- Function BCSO:0013: in BCSO a disposition grounded in the bearer's structure (the heart's pumping). Test: would reassigning the context remove it? Then it is a role.
- Policy BCSO:0179: the rule that defines the role. Test: the policy exists with no one assigned; the role instance needs a bearer.

## 4. Necessary conditions
- A bearer agent. Without one there is a vacancy, not a role instance.
- A declared context (process, organization or governance setting). Without it the role is not assignable, and A01 fails.
- A validity interval. A role without a start, or with an end already passed, is not currently borne.

## 5. Required attributes
- `role_type` (from a profile vocabulary), `bearer_ref` (Agent), `context_ref`, `assigned_by`, `valid_from`, `valid_to` (A02).
- `authority_refs[]`: authorities attached to the role.
- `responsibilities[]`: obligations the role carries.

## 6. Connections
- is_a Specifically dependent continuant (frozen parent, upper level).
- function of (BCSOR:004) BCSO:0172 Agent: the role inheres in the agent that bears it.
- realized in (BCSOR:005) BCSO:0014 Process: the team leader role is realized in directing the primary survey and calling for blood.
- authorized by (BCSOR:053) BCSO:0174 Authority: the team leader role carries the authority to activate the massive transfusion protocol.
- governed by (BCSOR:059) BCSO:0179 Policy: the trauma activation policy names which roles attend and who leads.
- has risk tolerance (BCSOR:092) BCSO:0272 Risk tolerance: the role that decides on emergency release accepts the residual risk of uncrossmatched blood.
- Incoming: Agent BCSO:0172 bears it; Escalation BCSO:0177 escalates to a role.

## 7. Domain profile bindings
In an ontology-alignment profile, BFO role (BFO_0000023, ISO/IEC 21838-2:2021) is a clean superclass match: BCSO Role maps as subclass [S1, high]. In an access-control profile, RBAC "role" matches the authority-bearing part of the class but not the participation part; mapping kind structural [S2, high].

## 8. Physiological exemplar
Not warranted: roles in this class are social and organizational, and physiological "roles" such as a hormone's role are functions or causal roles recorded elsewhere (BCSO:0013, BCSO:0251).

## 9. Failure and pathophysiology
Role failures in acute care: no one holds the leader role, so tasks are duplicated or omitted; two people believe they hold it; or a role persists past handover, so an off-shift clinician still receives pages. Team-training literature treats explicit role assignment and closed-loop communication as core to trauma resuscitation [S3, moderate]. The reasoning failure is to attach authority to the person rather than the role, so authority survives the end of the shift. [authoring judgment]

## 10. Observables and measurement
Not warranted: a role is assigned and recorded rather than measured; whether it was realized is seen in the actions logged by Audit trail BCSO:0182.

## 11. Temporal behaviour
Roles have an assignment start and end, often bounded by shift or episode; a trauma team leader role typically spans one resuscitation, while a department-level role spans months. Gaps between end and the next start are when responsibility is most often lost, which is why handoff is defined around transfer of responsibility (BCSO:0178). [authoring judgment]

## 12. Clinical reasoning use
Question: who is responsible for this decision now? In a haemorrhaging patient the answer must be a single named role at each moment (who calls for blood, who decides on theatre). Ignoring the class leads to diffuse responsibility and delayed escalation [S3, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: no pharmacological intervention acts on a role; organizational interventions on roles (team training) are evaluated as process changes and recorded with the processes they change.

## 14. Non-biological realization
An RBAC role in a hospital information system ("pharmacist verifier") that confers permissions to whoever is assigned it, independent of the person's identity [S2, high]. Mapping kind: structural for the permission part; the class itself is domain-neutral (identity/reuse).

## 15. Mathematical representation
A role assignment is a tuple ρ = (type, g, c, [t0, t1], A), where g is the bearer agent, c the context, and A the attached authority set. The RBAC core relations are user assignment UA ⊆ Users × Roles and permission assignment PA ⊆ Permissions × Roles; an agent's permissions at time t are ⋃ {A(ρ) : ρ ∈ UA(g), t ∈ [t0, t1]} [S2, high].

## 16. Parameters and ranges
Not warranted: role semantics carry no universal numeric parameter; limits such as maximum concurrent assignments are local policy settings recorded in the governing policy.

## 17. Computational realization
A `RoleAssignment` record `{role_type, bearer_ref, context_ref, assigned_by, valid_from, valid_to, authority_refs[]}` held in RT06 (event-sourced state store), so assignments are appended and closed, never overwritten. RT09 (assurance kernel) resolves an agent's active roles at decision time to evaluate the authority term of P007; RT11 (monitor) raises an obligation when a mandatory role in an active context has no bearer. [authoring judgment]

## 18. Predicate roles
No frozen predicate names Role in its source basis. P007 ActionAdmissible reads Authority(a, G_t), which is resolved through the role assignments active at time t, so Role is an indirect input [S4, high].

## 19. Executable check
`assign_role(record)` refuses an assignment with no bearer, no context or no start time; refuses a second concurrent bearer for a role type that the profile declares single-occupancy (such as team leader); and refuses an action attributed to a role whose assignment had ended.

## 20. Falsifier
If attaching authority to persons instead of roles produced no more authority-after-handover errors in an audited workflow than role-based attachment, the claim that role is the right carrier of authority would be weakened.

## 21. Competency questions
- Which agent holds this role in this context at time t?
- Which authorities does this role confer, and since when?
- Is any mandatory role in an active resuscitation unfilled?

## 22. Axiom bindings
- A01 Contextualized identity: a role exists only relative to a declared context.
- A25 Authority before mutation: authority is attached to roles and resolved through them before state mutation.
- A38 Goal plurality: when objectives conflict, the profile must name the role holding decision authority.

## 23. Source register
- S1: Arp R, Smith B and Spear AD, 2015, Building Ontologies with Basic Formal Ontology, MIT Press (Cambridge, MA), treatment of roles as realizable entities, chapter/page not verified; and ISO/IEC 21838-2:2021, Information technology, Top-level ontologies (TLO), Part 2: Basic Formal Ontology (BFO), edition 1; verified 2026-12-18.
- S2: Sandhu RS, Coyne EJ, Feinstein HL and Youman CE, 1996, Role-based access control models, IEEE Computer 29(2):38 to 47.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), optional chapter ATLS and Trauma Team Resource Management; page not verified; verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P007.

## 24. Known gaps and limitations
Finding for the frozen core: the definition lists "function, responsibility, or participation". In BFO a function is intrinsic and a role extrinsic, and participation is a relation between a continuant and a process rather than a dependent continuant, so two of the three alternatives do not sit under the frozen parent. This record treats Role as extrinsic responsibility and reads "participation" as the realization of the role. There is no "bears role" relation; BCSOR:004 function of is used for the bearer link.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
