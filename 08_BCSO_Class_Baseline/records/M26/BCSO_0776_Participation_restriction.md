---
id: BCSO:0776
label: Participation restriction
module: M26
parent: BCSO:0026
constraints: A37, A45, A52, A53
predicates: none
links:
  - BCSOR:117 BCSO:0172 | quality of: a participation restriction inheres in the agent in its life situations, not in a component
  - BCSOR:027 BCSO:0005 | moderated by: environmental facilitators and barriers (workplace, transport, attitudes, law) change the restriction
  - BCSOR:018 BCSO:0179 | constrained by: a restriction may be imposed by policy (a driving ban, a fitness-to-work rule) rather than by inability
  - BCSOR:037 BCSO:0126 | a participation restriction has a severity graded on the ICF qualifier scale
  - BCSOR:094 BCSO:0276 | the claim holds at the scale of the agent in its social or operating ecosystem
---
# BCSO:0776 Participation restriction

## 1. Identity
ID BCSO:0776, label Participation restriction, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0026 Functional loss. Tier 1.
Definition (RC-3.0 additions): "A functional loss consisting of problems an agent experiences in involvement in roles or situations of its operating ecosystem."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A quality of the agent in its context: a shortfall in involvement in roles and life situations. Parent Functional loss fits loosely; the restriction often arises from the environment rather than from any loss in the agent. It is the societal layer of the WHO ICF, which defines participation restrictions as problems an individual may experience in involvement in life situations [S1, high].

## 3. Scope and distinctions
An instance names the agent, the role or life situation, the reference involvement, and the degree of restriction. Examples: unable to return to work as a builder after amputation; unable to drive for six months after a seizure; unable to care for children after a long intensive care stay.
- Activity limitation BCSO:0774: difficulty executing a task. Test: a person who can do every task of a job but is barred by policy or stigma has a participation restriction without an activity limitation.
- Impairment BCSO:0775: component-level.
- Role BCSO:0173: the position; the restriction is about involvement in it.
- Harm BCSO:0270: an assessed bad outcome of an action; a participation restriction can be such a harm but is defined without reference to a cause.

## 4. Necessary conditions
- A named role or life situation.
- A reference level of involvement for comparable agents in that context (A45).
- A shortfall experienced by the agent. Remove the reference and "restriction" cannot be asserted.

## 5. Required attributes
- `agent_ref`, `role_or_situation_ref` (ICF d code where applicable), `reference_ref`, `severity_qualifier` (0 to 4), `barriers[]` (environmental, policy), `facilitators[]`, `self_report` (the agent's own view), `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0026 Functional loss (RC-3.0 parent).
- quality of (BCSOR:117) BCSO:0172 Agent: the person in their life situations.
- moderated by (BCSOR:027) BCSO:0005 Environment: an employer's adaptations, accessible transport.
- constrained by (BCSOR:018) BCSO:0179 Policy: driving and fitness-to-work rules.
- has severity (BCSOR:037) BCSO:0126 Severity: the ICF qualifier.
- valid at scale (BCSOR:094) BCSO:0276 Scale: person-in-society scale.
- Incoming: Activity limitation BCSO:0774 contributes to it.

## 7. Domain profile bindings
ICF profile: participation-oriented d codes, for example d850 remunerative employment and d920 recreation and leisure, with the performance qualifier, match this class; the ICF leaves the split between activity and participation to the user [S1, high].

## 8. Physiological exemplar
After haemorrhagic shock and below-knee amputation, a builder walks well with a prosthesis but cannot return to work at height (d850 restricted), while an office worker with the same impairment returns to work [S1, high]. The restriction depends on role and environment, not on the impairment alone. [authoring judgment]

## 9. Failure and pathophysiology
Restrictions arise from activity limitations, from environmental barriers, from policy and from attitudes. Reasoning failures: assuming participation follows from activity scores; ignoring the person's own view of their involvement; treating a policy-imposed restriction as a sign of incapacity [S1, high] [S2, high]. [authoring judgment]

## 10. Observables and measurement
Self-reported and observed involvement: return to work (yes, no, reduced hours), the participation domain of WHODAS 2.0 [S3, high], and the ICF performance qualifier on participation codes [S1, high]. Self-report is essential, since the definition is about problems the agent experiences.

## 11. Temporal behaviour
Often lags activity recovery by months, because return to roles depends on employers, benefits and confidence as well as function; can persist after activity limitation resolves. [authoring judgment]

## 12. Clinical reasoning use
Question: can this person take part in the roles that matter to them, and what stands in the way? Ignoring the class declares a good outcome when the patient walks again but has lost their job, and misses environmental changes that would restore participation [S2, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Removing environmental barriers, vocational rehabilitation and policy change are the main levers on participation, alongside clinical rehabilitation [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
An AI agent withdrawn from a role, sandboxed or denied delegation although it can perform the tasks, for example because of a policy or loss of trust after an incident. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For agent a and role ρ in environment E_t: restr(a, ρ, t) = 1 − involvement(a, ρ, E_t) / involvement_ref(ρ, E_ref). A decomposition separates the part predicted by activity limitation from the part attributable to E_t and policy constraints; a profile declares the rule (A37).

## 16. Parameters and ranges
- ICF qualifier 3 severe restriction band | q3 | 50 to 95 | percent | [S1, high]
- WHODAS 2.0 number of domains, including participation | n_dom | 6 | domains | [S3, high]

## 17. Computational realization
A `ParticipationRestriction` quality attached to an agent and a role, with barriers and self-report. RT05 (semantic validator) refuses one with no role or reference and refuses deriving it from activity scores without a rule; RT08 (planner) can target environmental or policy barriers as well as the agent; RT11 (monitor) tracks it as a long-horizon outcome. [authoring judgment]

## 18. Predicate roles
No predicate names Participation restriction. A profile may include participation in RecoveryCriteriaMet inside P009 Recovered for rehabilitation goals; headline improvement with persisting restriction is a case for P010 ApparentRecovery [S4, high]. [authoring judgment]

## 19. Executable check
`validate_participation(r)` refuses one with no named role or situation, refuses one with no reference, refuses one without a self-report field (recorded as UNKNOWN if not obtained), and refuses reading a policy-imposed restriction as an activity limitation.

## 20. Falsifier
If participation outcomes were fully predicted by activity limitation scores, with no added effect of environment or policy, the separate participation layer would be redundant.

## 21. Competency questions
- Which roles or life situations is this person restricted in, and against what reference?
- How much of the restriction comes from the environment or policy rather than from activity limitation?
- What does the person report about their own involvement?

## 22. Axiom bindings
- A37 Multi-scale consistency: societal-level restriction is not projected from person-level scores without a rule.
- A45 Reference contextuality: the reference level of involvement names its population and setting.
- A52 Value plurality: which roles matter is the agent's valuation, not a single score.
- A53 Scale binding: the claim is bound to the agent-in-society scale.

## 23. Source register
- S1: World Health Organization, 2001, International Classification of Functioning, Disability and Health (ICF), Geneva: WHO; activities and participation, environmental factors (page to confirm).
- S2: World Health Organization and World Bank, 2011, World Report on Disability, Geneva: WHO.
- S3: Üstün TB et al. (eds), 2010, Measuring Health and Disability: Manual for WHO Disability Assessment Schedule (WHODAS 2.0), Geneva: WHO.
- S4: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P009, P010.

## 24. Known gaps and limitations
The parent Functional loss suggests a loss in the agent, but many participation restrictions are imposed by the environment on a fully capable agent; a parent such as "Relational quality" would fit better. The definition's "operating ecosystem" is broader than the ICF's "life situations", which helps the non-biological translation. No relation links the restriction to the Role BCSO:0173 it concerns; the role is held as an attribute. Wished relation: "restricts involvement in" (to Participation BCSO:0789, Tier 2). Wanted links: BCSOR:001 BCSO:0785 Disability, Tier 2 (part of); BCSOR:027 BCSO:0783 Contextual factor and BCSO:0782 Barrier, Tier 2 (moderated by; the link to Environment BCSO:0005 stands in for them).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0: coherent specification only.
