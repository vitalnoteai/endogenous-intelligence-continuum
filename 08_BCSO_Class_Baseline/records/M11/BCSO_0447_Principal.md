---
id: BCSO:0447
label: Principal
module: M11
parent: BCSO:0173
constraints: A38, A51, A52
predicates: none
links:
  - BCSOR:110 BCSO:0172 | role of: principal is a role borne by an agent (a patient, a payer, an organization, a user)
  - BCSOR:091 BCSO:0271 | the principal holds preferences that the acting agent is meant to serve
  - BCSOR:092 BCSO:0272 | the principal holds a risk tolerance that bounds what the acting agent may trade off
  - BCSOR:088 BCSO:0266 | the principal's goals are the objective the service is declared to pursue
  - BCSOR:006 BCSO:0016 | the principal has a time-indexed state that the service is meant to improve or protect
---
# BCSO:0447 Principal

## 1. Identity
ID BCSO:0447, label Principal, module M11 Governance & Workflow, RC-3.0 parent BCSO:0173 Role. Tier 1.
Definition (RC-3.0 additions): "An agent on whose behalf and in whose interest another agent acts, and whose state or goals the service is meant to serve."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A role, borne by an agent in a relation with an acting agent. Parent Role fits: the same person is principal to their clinician and agent to their employer, and the role ends when the service ends. The definition begins "An agent", which names the bearer rather than the role; this record reads it as the role. [authoring judgment]

## 3. Scope and distinctions
An instance names the bearer, the acting agent, the service, and the interests served. Example: the patient in haemorrhagic shock is principal to the trauma team; the hospital is principal to an AI triage tool it deploys; an insurer is principal to a utilization reviewer.
- Agent BCSO:0172: the bearer. Test: the agent continues when the service ends; the principal role does not.
- Role BCSO:0173 (parent): the general class; principal is the role of being served.
- Authority BCSO:0174: a principal may grant authority, but many principals (an unconscious patient) grant none at the time of service.
- Consent BCSO:0444: one way a principal authorizes action.
- Stakeholder: anyone affected; a principal is the one the service is for. Test: the public is affected by a hospital's antibiotic policy but is not the prescriber's principal.

## 4. Necessary conditions
- An acting agent distinct from the bearer.
- A service or action undertaken on the bearer's behalf.
- Interests, state or goals of the bearer that the service is declared to serve. Remove the declared interest and the relation is mere interaction.

## 5. Required attributes
- `bearer_ref`, `acting_agent_ref`, `service_scope`, `goals_ref`, `preferences_ref`, `risk_tolerance_ref`, `surrogate_ref` (when the bearer cannot express preferences), `valid_from`, `valid_to`.

## 6. Connections
- is_a BCSO:0173 Role (RC-3.0 parent).
- role of (BCSOR:110) BCSO:0172 Agent: the patient, payer, organization or user.
- has preference (BCSOR:091) BCSO:0271 Preference: for example, refusal of blood products, or priority on function over survival.
- has risk tolerance (BCSOR:092) BCSO:0272 Risk tolerance: how much procedural risk the patient accepts for a chance of benefit.
- has objective (BCSOR:088) BCSO:0266 Objective: survival with return to independent living.
- has state (BCSOR:006) BCSO:0016 System state: the patient's physiological state is what the trauma team serves.
- Incoming: Consent BCSO:0444 is authorized by the principal.

## 7. Domain profile bindings
Not warranted: clinical terminologies code the patient or subject of care, not the agency role; payer and AI deployments model principals in contracts rather than codes.

## 8. Physiological exemplar
Not warranted: being served is a role, not a physiological property; the physiological state served is carried by System state BCSO:0016 and its exemplars.

## 9. Failure and pathophysiology
Agency failure arises when the acting agent knows more than the principal and has interests of its own; the gap between what the agent does and what a fully informed principal would want is the agency cost [S2, high]. In medicine the patient cannot judge the quality of care, so trust and professional norms stand in for monitoring [S1, high]. Reasoning failures: serving a proxy (a lab target) rather than the principal's goal; serving the payer or deployer when the declared principal is the patient. [authoring judgment]

## 10. Observables and measurement
Not warranted: the principal role is declared, not measured; what can be measured are the principal's preferences and goals, recorded under Preference BCSO:0271 and Objective BCSO:0266.

## 11. Temporal behaviour
Starts with the service relation, ends with it; when the principal loses capacity a surrogate expresses the principal's preferences but does not become the principal. [authoring judgment]

## 12. Clinical reasoning use
Question: whose interests is this action for, and what does that person want? Ignoring the class allows optimizing a measurable target that the patient did not choose, or an organization's metric, while calling it patient care [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Patient decision aids, which make the principal's options and values explicit, increase knowledge and the proportion of choices consistent with patients' values, compared with usual care [Evidence: RCT] [S3, high].

## 14. Non-biological realization
The user or organization an AI agent acts for; principal-agent alignment asks whether the agent's objective and behaviour serve the principal's actual goals rather than a proxy reward [S2, high]. Mapping kind: functional; TM0.

## 15. Mathematical representation
A principal-agent pair (P, A) with principal utility U_P(o) over outcomes o and agent policy π_A. Agency loss L = max_π E[U_P | π] − E[U_P | π_A]. A profile declares U_P (or a surrogate's estimate of it) and the constraint set imposed by P's risk tolerance.

## 16. Parameters and ranges
Not warranted: the principal role has no numeric parameters; preferences and risk tolerance carry their own representations in M17 classes.

## 17. Computational realization
A `Principal` role binding attached to a service or plan. RT08 (planner) takes the principal's objective, preferences and risk tolerance as the declared utility and constraints; RT09 (assurance kernel) refuses a plan whose objective is not traceable to the declared principal; RT05 (semantic validator) flags a decision record that names no principal. [authoring judgment]

## 18. Predicate roles
No predicate names Principal. It supplies the subject of consent within the Authority conjunct of P007 ActionAdmissible, and the objective against which P018 MechanismMatched and recovery criteria in P009 are judged [S4, high]. [authoring judgment]

## 19. Executable check
`validate_principal(p, service)` refuses a principal identical to the acting agent, refuses a service with no declared principal, refuses a surrogate recorded as the principal, and flags a decision whose objective conflicts with the principal's recorded preferences.

## 20. Falsifier
If decisions made with an explicit principal binding were no more consistent with the principal's later stated preferences than decisions made without it, the role would not be doing work in the model.

## 21. Competency questions
- Who is the principal of this service, and what are their goals and preferences?
- If the principal cannot speak, who expresses their preferences?
- Does the plan's objective trace to the principal or to someone else?

## 22. Axiom bindings
- A38 Goal plurality: when principal, payer and clinician objectives conflict, the profile must declare priority and authority.
- A51 Decision objective explicitness: the objective a recommendation serves must be named, which is the principal's.
- A52 Value plurality: a single utility score does not stand for the principal's values unless they endorse it.

## 23. Source register
- S1: Arrow KJ, 1963, Uncertainty and the welfare economics of medical care, American Economic Review 53(5):941 to 973.
- S2: Jensen MC and Meckling WH, 1976, Theory of the firm: managerial behavior, agency costs and ownership structure, Journal of Financial Economics 3(4):305 to 360.
- S3: Stacey D et al., 2017, Decision aids for people facing health treatment or screening decisions, Cochrane Database of Systematic Reviews 2017(4):CD001431.
- S4: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P009, P018.

## 24. Known gaps and limitations
The definition begins "An agent on whose behalf", which describes the bearer, while the parent is Role; a cleaner wording would be "A role of an agent on whose behalf...". No relation links an acting agent to its principal ("acts on behalf of"); the acting agent is held as an attribute. Wished relation: "acts on behalf of / represented by". The has objective link (BCSOR:088) is declared for decision systems; it is stretched here to a role.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0: coherent specification only.
