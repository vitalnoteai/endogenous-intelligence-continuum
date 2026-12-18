---
id: BCSO:0789
label: Participation
module: M26
parent: BCSO:0173
constraints: A37, A45, A52, A53
predicates: none
links:
  - BCSOR:110 BCSO:0172 | role of: participation is borne by an agent in its operating ecosystem
  - BCSOR:005 BCSO:0014 | participation is realized in the processes of the ecosystem the agent takes part in (work, family life, delegated workflows)
  - BCSOR:027 BCSO:0783 | moderated by: contextual factors change the extent of participation for a given capacity
  - BCSOR:059 BCSO:0179 | governed by: involvement in many roles is governed by policies (fitness to work, driving rules, delegation rules)
  - BCSOR:094 BCSO:0276 | participation holds at the scale of the agent in its social or operating ecosystem
---
# BCSO:0789 Participation

## 1. Identity
ID BCSO:0789, label Participation, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0173 Role. Tier 2.
Definition (RC-3.0 additions): "Involvement of an agent in the roles and situations of its operating ecosystem, realized through the exercise of roles over time."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A realizable entity of the agent in context: its involvement in roles and situations. The ICF defines participation as involvement in a life situation [S1, high]. The parent Role fits partly: participation is realized through roles, but it is also the involvement itself (being at work, taking part in family life), which is a process or a quality of the agent; field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the life area or role (work, education, family, community), the extent of involvement and the period. Examples: return to full-time work six months after trauma; attending school; an AI agent being delegated tasks in a team's workflow.
- Participation restriction BCSO:0776: the problems in involvement. Test: participation is the positive extent; restriction is its shortfall against what is expected for a comparable agent in that context.
- Role BCSO:0173 (parent): a context-dependent function or responsibility. Test: a person can hold the role of employee while on sick leave, with no current participation in it.
- Activity limitation BCSO:0774: difficulty executing a task. Test: participation concerns involvement in a situation; a person may participate in work with modified tasks despite task difficulty.
- Functional performance BCSO:0025: how well a function is realized. Test: participation is involvement, not task output.

## 4. Necessary conditions
- An agent.
- A named role or life situation in an ecosystem.
- Involvement over a period. Remove the period and only a role assignment remains.

## 5. Required attributes
- `agent_ref`, `life_area` (ICF d code chapter 6 to 9 or a role reference), `extent` (hours, frequency, satisfaction), `period`, `perspective` (observed or self-reported), `contextual_factors[]`, `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0173 Role (RC-3.0 parent; partial fit, field 24).
- role of (BCSOR:110) BCSO:0172 Agent: the person returning to work.
- realized in (BCSOR:005) BCSO:0014 Process: shifts worked, meetings attended, tasks delegated.
- moderated by (BCSOR:027) BCSO:0783 Contextual factor: modified duties, transport.
- governed by (BCSOR:059) BCSO:0179 Policy: a fitness-to-work rule or a driving licence rule.
- valid at scale (BCSOR:094) BCSO:0276 Scale.
- Incoming: Barrier BCSO:0782 inhibits it; Facilitator BCSO:0786 contributes to it.

## 7. Domain profile bindings
ICF profile: activities and participation codes, especially chapters d6 domestic life, d7 interpersonal interactions, d8 major life areas (for example d850 remunerative employment) and d9 community, social and civic life, read with the performance qualifier [S1, high].

## 8. Physiological exemplar
A warehouse worker who survived haemorrhagic shock and below-knee amputation returns to work at seven months in a seated dispatch role arranged by the employer: participation in remunerative employment (d850) is restored through a changed role, while walking capacity remains limited [S1, high]. [authoring judgment]

## 9. Failure and pathophysiology
Participation fails when impairment, limitation or barriers prevent involvement, or when policy excludes a capable agent. Reasoning failures: equating participation with task capacity; and judging it against one's own values rather than the agent's (A52) [S2, high]. [authoring judgment]

## 10. Observables and measurement
Return to work (yes or no, hours), WHODAS 2.0 participation domain [S3, high], ICF d codes with performance qualifiers [S1, high]; self-reported participation and satisfaction differ from observed involvement and are recorded separately. [authoring judgment]

## 11. Temporal behaviour
After injury participation falls at once and returns over months to years, often to changed roles; it may not return even when capacity has recovered, if barriers or role loss persist. [authoring judgment]

## 12. Clinical reasoning use
Question: is this person involved in the life roles that matter to them? Rehabilitation BCSO:0159 names participation in its definition; ignoring the class judges rehabilitation complete at independent walking while the person has lost their job [S2, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Vocational rehabilitation and workplace accommodation support participation in employment after injury or illness [Evidence: expert consensus] [S2, high]. No drug targets participation directly.

## 14. Non-biological realization
An agent's realized role in a multi-agent or human organizational workflow: deployed, trusted, delegated to, consulted. An agent can be capable and still withdrawn from roles (sandboxed). Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Part(a, r, T) = involvement of agent a in role or situation r over period T, as a measure m(a, r, T) (time fraction, frequency, or ordinal performance qualifier), compared with an expected level m_ref(r, context). Participation restriction = max(0, m_ref − m) / m_ref [S1, high].

## 16. Parameters and ranges
- WHODAS 2.0 participation in society domain item count | n_WHODAS_D6 | 8 | items | [S3, moderate]

## 17. Computational realization
A `Participation` record per agent and role over a period. RT06 (event-sourced state store) holds role exercise events; RT11 (monitor) tracks return to roles against goals; RT05 (semantic validator) refuses inferring participation from capacity alone. [authoring judgment]

## 18. Predicate roles
No predicate names Participation. A participation goal can be one of the RecoveryCriteriaMet in P009 Recovered; restoring a physiological function without restoring participation can be P010 ApparentRecovery when the profile names participation as a criterion [S4, high]. [authoring judgment]

## 19. Executable check
`validate_participation(p)` refuses one with no role or life area, refuses one with no period, refuses inferring participation from capacity or task scores without an observation of involvement, and refuses mixing self-reported and observed participation in one value.

## 20. Falsifier
If participation measures added nothing beyond activity and impairment measures in predicting outcomes people value, such as quality of life or return to work, the separate class would not be doing work.

## 21. Competency questions
- In which roles is this person or agent involved now, and to what extent?
- What prevents involvement in roles they held before?
- Which policy or context changes would allow involvement?

## 22. Axiom bindings
- A37 Multi-scale consistency: participation at agent scale is not derived from component function without a rule.
- A45 Reference contextuality: the expected participation names its population and context.
- A52 Value plurality: which roles matter is a preference of the agent, not of the assessor.
- A53 Scale binding: the claim holds at agent-in-ecosystem scale.

## 23. Source register
- S1: World Health Organization, 2001, International Classification of Functioning, Disability and Health (ICF), Geneva: WHO; definitions of participation, activities and participation chapters (page to confirm).
- S2: World Health Organization and World Bank, 2011, World Report on Disability, Geneva: WHO.
- S3: Üstün TB et al. (eds), 2010, Measuring Health and Disability: Manual for WHO Disability Assessment Schedule (WHODAS 2.0), Geneva: WHO; domain 6 participation (item count to confirm).
- S4: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P009, P010.

## 24. Known gaps and limitations
Release finding: the parent BCSO:0173 Role partly fits; participation is involvement realized through roles, not the role itself, so a reasoner would wrongly infer that holding a role is participating. A parent "Process" or a quality of involvement would fit better. No relation links participation to Participation restriction BCSO:0776 as its shortfall; wished relation "shortfall of" (or "restricts involvement in", as the Tier 1 record asked). Wanted link from Rehabilitation BCSO:0159: BCSOR:039 targets BCSO:0789, which this record cannot add. The ICF uses one list for activities and participation; a profile must say which d codes it reads as participation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
