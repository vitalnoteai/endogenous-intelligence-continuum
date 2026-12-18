---
id: BCSO:0172
label: Agent
module: M11
parent: Entity
constraints: A25, A26, A58
predicates: none
links:
  - BCSOR:003 BCSO:0014 | an agent participates in processes as performer, asserter or delegate
  - BCSOR:004 BCSO:0173 | has function: an agent bears roles that a declared context assigns to it
  - BCSOR:018 BCSO:0179 | constrained by: what an agent may do is bounded by the policies that apply to it
  - BCSOR:091 BCSO:0271 | an agent may hold an explicit preference ordering over options or outcomes
  - BCSOR:092 BCSO:0272 | an agent acting as decision authority carries a declared risk tolerance
---
# BCSO:0172 Agent

## 1. Identity
ID BCSO:0172, label Agent, module M11 Governance & Workflow, RC-3.0 parent Entity.
RC-3.0 definition: "A person, organization, software agent, device, or composite entity capable of performing an action, making an assertion, or executing a delegated process. Accountability for the actions of a device or software agent rests with a delegating human or organizational agent."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An independent material entity (person, device), an aggregate (organization, team), or a software process instance treated as an entity. What unites them is a capability to act, assert or execute on delegation, not a shared material kind. The release parent Entity fits as an umbrella but says nothing about that capability, which is carried entirely by the definition. [authoring judgment]

## 3. Scope and distinctions
An instance is anything that can be named as the performer of an action, the author of an assertion, or the executor of a delegated process: the emergency physician, the trauma team, the hospital, the blood bank's issuing software, an infusion pump running a programmed rate.
- Role BCSO:0173: what the agent is doing or answerable for in a context ("trauma team leader"). Test: can the thing persist after the context ends? The agent does; the role does not.
- Authority BCSO:0174: the permission an agent or role holds. Test: can it be granted, revoked or expire? Then it is authority, not the agent.
- Controller BCSO:0031: a functional entity in a control loop. Test: does it carry accountability, assertion or delegation? A baroreceptor-medullary loop controls but asserts nothing and is not an agent.
- Threat actor BCSO:0291: a subclass of Agent defined by adversarial intent toward a focal system.
- Component BCSO:0003: a part of a system analysed for its contribution, not its capacity to act on someone's behalf.

## 4. Necessary conditions
- A stable identifier that lets actions and assertions be attributed to it. Without it nothing can be recorded as "performed by" this agent and A26 cannot be met.
- A capability to perform at least one action, assertion or delegated process. Remove it (a powered-off device, a disbanded committee) and the entity is no longer acting as an agent.
- For a software agent or device: a version identifier, because behaviour depends on the version that acted (A35).

## 5. Required attributes
- `agent_id` (persistent), `agent_kind` (person, organization, software, device, composite).
- `acted_on_behalf_of` (reference to the delegating agent; required for a software or device agent, which does not bear accountability for its own actions).
- `version` for software and devices.
- `roles[]`: references to Role BCSO:0173 assignments, each with a context and a validity interval (A02).
- `members[]` for a composite agent.

## 6. Connections
- is_a Entity (release parent, upper level, not one of the 300).
- participates in (BCSOR:003) BCSO:0014 Process: the emergency physician participates in triage, resuscitation and handoff processes.
- has function (BCSOR:004) BCSO:0173 Role: the same physician bears the role "trauma team leader" during one resuscitation.
- constrained by (BCSOR:018) BCSO:0179 Policy: the hospital's massive transfusion policy limits who may activate the protocol.
- has preference (BCSOR:091) BCSO:0271 Preference: a patient (as an agent) may decline blood products.
- has risk tolerance (BCSOR:092) BCSO:0272 Risk tolerance: the decision-maker's declared tolerance for transfusing before crossmatch.
- Incoming: Human review BCSO:0175, Override BCSO:0176 and Escalation BCSO:0177 are performed by agents; Handoff BCSO:0178 is handed off to an agent; Threat actor BCSO:0291 is a subclass.

## 7. Domain profile bindings
W3C PROV-DM defines prov:Agent as something bearing responsibility for an activity, an entity or another agent's activity, with subtypes Person, Organization and SoftwareAgent and a delegation relation (actedOnBehalfOf) [S1, high]. This is a clean structural match to the release definition, which adds devices and composite entities. Mapping kind in a provenance profile: equivalence for persons, organizations and software agents; devices map to prov:Agent only when they are attributed responsibility. [authoring judgment]

## 8. Physiological exemplar
Not warranted: an agent is a governance construct, not a physiological structure; the clinical example in field 12 replaces a physiological exemplar.

## 9. Failure and pathophysiology
Reasoning about agents fails in three common ways. Attribution failure: an action is logged without a performing agent, so it cannot be reviewed or audited (A26) [S2, high]. Conflation: the agent is recorded where a role is meant, so authority survives the end of a shift. Strategic behaviour treated as noise: an agent that adapts to a detector, such as a user who learns which alerts can be dismissed, is modelled as random variation, which A58 forbids [S3, moderate].

## 10. Observables and measurement
Not warranted: an agent is identified and attributed, not measured; its acts are observed through the records it produces, which belong to Audit trail BCSO:0182.

## 11. Temporal behaviour
Not warranted: agent identity is persistent across contexts, and the time-varying part (which role, which authority, which version) is held by Role, Authority and the agent's version attribute.

## 12. Clinical reasoning use
Question: who did this, on whose behalf, and with which version? In the emergency department a transfusion order may be placed by a resident, authorized by the attending, released by blood bank software, and administered by a nurse with a rapid infuser. Each is a distinct agent. Collapsing them into "the team" hides who verified patient identity, and a failed bedside identity check is a recognized route to ABO-incompatible transfusion [S4, moderate]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an agent is not a target of clinical intervention as such; interventions on agents (training, credentialing) act on their roles and authority and are recorded there.

## 14. Non-biological realization
A service account in a hospital information system, a batch job that releases results, or an autonomous inference service writing draft diagnoses. Mapping kind: identity/reuse, because Agent is domain-neutral; no TM ceiling applies to the class itself, though any claim that a software agent behaves like a clinician is heuristic, TM0. [authoring judgment]

## 15. Mathematical representation
A tuple G = (id, kind, D, V, R), where D ⊆ Agents is the delegation set (agents on whose behalf it may act), V its version, and R a set of time-indexed role assignments (role, context, [t_start, t_end]). Delegation forms a directed graph; responsibility for an act a performed by g is the closure of g under D at the time of a.

## 16. Parameters and ranges
Not warranted: no numeric parameter characterizes agenthood; quantitative limits on agents (caseload, authority scope) belong to Role, Authority and Policy records.

## 17. Computational realization
An `Agent` registry entry `{agent_id, kind, version, acted_on_behalf_of, members[], status}`. RT06 (event-sourced state store) stamps every event with the agent that produced it; RT09 (assurance kernel) resolves the agent's current roles and authority before admitting an action; RT12 replays a decision with the agent and version recorded at the time. A software agent's version change creates a new agent version rather than overwriting the old one. [authoring judgment]

## 18. Predicate roles
No release predicate names Agent in its source basis. P007 ActionAdmissible(a, Z_t) reads the authority of the agent proposing a through its roles and the governance state G_t, so Agent is an indirect input; P016 SafeAbstentionRequired is triggered when that authority is unknown [S5, high].

## 19. Executable check
`register_agent(record)` refuses a record with no persistent identifier, refuses a software or device agent with no version or no delegating agent, refuses a delegation chain that contains a cycle, and refuses an event whose performing agent cannot be resolved in the registry.

## 20. Falsifier
If a governed decision can be fully reconstructed and reviewed (A26) from records that never name a performing agent, then agent attribution is not required for audit and this record overstates its necessity. Conversely, if two entities that cannot act, assert or execute anything are routinely recorded as performers in audited workflows, the definition's capability condition is not doing work.

## 21. Competency questions
- Which agent performed this action, and on whose behalf?
- Which version of a software agent produced this recommendation?
- Is this actor's behaviour adaptive to the system's own detectors (A58)?

## 22. Axiom bindings
- A25 Authority before mutation: actions are gated on the authority held by the agent's roles, so the agent must be resolvable.
- A26 Audit reconstructability: actors must be reconstructable for governed decisions.
- A58 Adversarial distinction: an agent can adapt to the system, so its behaviour is not automatically random disturbance.

## 23. Source register
- S1: Moreau L and Missier P (eds), 2013, PROV-DM: The PROV Data Model, W3C Recommendation, 30 April 2013, sections on Agent and Delegation.
- S2: US Code of Federal Regulations, 21 CFR Part 11, Electronic records; electronic signatures, section 11.10(e), computer-generated time-stamped audit trails.
- S3: Parasuraman R and Riley V, 1997, Humans and automation: use, misuse, disuse, abuse, Human Factors 39(2):230 to 253.
- S4: Robinson S et al., 2018, The administration of blood components: a British Society for Haematology guideline, Transfusion Medicine 28(1):3 to 21.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007, P016.

## 24. Known gaps and limitations
RC-3.0 C050 added the accountability sentence to the definition, so accountability for what a device or software agent does now rests with the delegating human or organizational agent in the release rather than in this record's reading; the record requires the delegation reference for those agent kinds. The parent Entity remains an umbrella that does not encode the capability that defines the class. There is no BCSOR relation for "bears role" or "acts on behalf of"; this record uses BCSOR:004 has function for the role link, which reads Role as a function, and records delegation only as an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
