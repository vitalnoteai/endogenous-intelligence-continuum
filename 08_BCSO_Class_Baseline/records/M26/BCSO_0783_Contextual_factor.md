---
id: BCSO:0783
label: Contextual factor
module: M26
parent: BCSO:0005
constraints: A07, A37, A45, A53
predicates: none
links:
  - BCSOR:025 BCSO:0785 | contextual factors contribute to disability in interaction with the health condition; they are neither necessary nor sufficient alone
  - BCSOR:121 BCSO:0025 | modulates: a contextual factor raises or lowers the functional performance realized from a given capacity
  - BCSOR:025 BCSO:0457 | environmental factors such as services, systems and policies contribute to the access an agent has to needed service
  - BCSOR:094 BCSO:0276 | a contextual factor is asserted at a declared scale (immediate surroundings, service system, society)
---
# BCSO:0783 Contextual factor

## 1. Identity
ID BCSO:0783, label Contextual factor, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0005 Environment. Tier 2.
Definition (RC-3.0 additions): "An environmental or personal feature, external to the health condition, that modifies functioning by acting as a barrier or facilitator."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A feature of the setting or of the agent that is not part of the health condition itself. The WHO ICF names two kinds: environmental factors (physical, social and attitudinal environment) and personal factors (age, sex, coping style, education and the like), and does not classify personal factors [S1, high]. The parent Environment (outside the focal boundary) fits environmental factors but not personal factors, which lie inside the agent; recorded in field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the feature, whether it is environmental or personal, the functioning it modifies and the direction (barrier or facilitator). Examples: a prosthesis (ICF e120, personal mobility products), stairs without a lift, an employer's attitude, a disability benefit rule, the person's age [S1, high].
- Barrier BCSO:0782 and Facilitator BCSO:0786: the two subclasses, by direction of effect. Test: the same feature can be a facilitator for one function and a barrier for another (a wheelchair helps mobility, but not on stairs).
- Environment BCSO:0005 (parent): everything outside the focal boundary. Test: an environmental entity that does not modify the functioning in question is environment but not a contextual factor for it.
- Predisposing factor BCSO:0084 and Etiologic factor BCSO:0083: factors that cause or predispose to the health condition. Test: a contextual factor acts on functioning given the condition; it is "external to the health condition".
- Effect modifier BCSO:0257: a causal variable whose level changes an effect. Test: a contextual factor is a feature of the world; effect modifier is a role a variable plays in a declared causal model.

## 4. Necessary conditions
- A named agent and the functioning (body function, activity or participation) it modifies.
- The feature is not part of the health condition.
- A direction of effect, barrier or facilitator, at least in principle assessable. Remove the link to functioning and it is only environment.

## 5. Required attributes
- `agent_ref`, `kind` (environmental or personal), `icf_code` (e code where environmental), `functioning_ref`, `direction` (barrier or facilitator), `qualifier` (ICF 0 to 4 or +0 to +4), `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0005 Environment (RC-3.0 parent; fit questioned for personal factors, field 24).
- contributes to (BCSOR:025) BCSO:0785 Disability: ICF disability is the outcome of condition and contextual factors together.
- modulates (BCSOR:121) BCSO:0025 Functional performance: the gap between ICF capacity (standard environment) and performance (current environment) is the contextual effect.
- contributes to (BCSOR:025) BCSO:0457 Access: transport, services and policy shape whether a person can get rehabilitation.
- valid at scale (BCSOR:094) BCSO:0276 Scale: the ICF separates individual and societal levels of environmental factors.
- Incoming: Barrier BCSO:0782 and Facilitator BCSO:0786 are subclasses; Accommodation BCSO:0780 modifies it; Participation BCSO:0789 and Disability BCSO:0785 are moderated by it.

## 7. Domain profile bindings
ICF profile: the environmental factors component, chapters e1 products and technology, e2 natural environment and human-made changes, e3 support and relationships, e4 attitudes, e5 services, systems and policies, with barrier and facilitator qualifiers, is a clean match for the environmental kind [S1, high]. Personal factors have no ICF codes [S1, high].

## 8. Physiological exemplar
After haemorrhagic shock from lower-limb trauma and below-knee amputation, a fitted prosthesis (e120), a step-free home and an employer willing to adapt duties are facilitators; a third-floor flat without a lift and a long wait for limb fitting are barriers. The amputation is the same in both settings; functioning differs [S1, high]. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning failures: attributing all loss of function to the agent's condition and missing a removable barrier; treating a contextual factor as a fixed property of the person; and confusing a personal factor (age) with an impairment. The World Report on Disability documents environmental barriers (inaccessible buildings and transport, lack of services, negative attitudes) as major contributors to disability [S2, high]. [authoring judgment]

## 10. Observables and measurement
Environmental factors are coded with ICF e codes and qualifiers by a clinician or by self-report; capacity and performance qualifiers recorded side by side estimate the contextual effect [S1, high]. Environmental questionnaires exist but are not standardized across settings. [authoring judgment]

## 11. Temporal behaviour
Contextual factors change on their own time scales: a device arrives in weeks, a policy over years, attitudes slowly; personal factors such as age change continuously. [authoring judgment]

## 12. Clinical reasoning use
Question: what in this person's surroundings or circumstances is helping or hindering function, and can it be changed? Ignoring the class sends all effort to the impairment while a fixable barrier keeps the person housebound [S2, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Modifying environmental factors (assistive products, accessible environments, services) is a main route to better functioning, alongside rehabilitation of the person [Evidence: expert consensus] [S2, high]. No drug acts on a contextual factor; drugs act on the health condition.

## 14. Non-biological realization
Deployment environment features of an AI agent: tool availability, interface design, data access, permissions and operator practice; and agent-internal non-fault traits such as context-window size. The same model performs differently in two deployments because of them. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For agent a, function f and environment E: performance p(a, f, E). With E_0 a declared standard environment, the contextual effect of feature c is Δ_c = p(a, f, E with c) − p(a, f, E without c); c is a facilitator for f if Δ_c > 0 and a barrier if Δ_c < 0. The capacity-performance gap p(a, f, E_t) − p(a, f, E_0) sums the effects of all contextual factors present [S1, high].

## 16. Parameters and ranges
- number of chapters in the ICF environmental factors component | n_ICF_e | 5 | chapters | [S1, high]
- ICF environmental qualifier range, barrier or facilitator | q_env | 0 to 4 | ordinal points | [S1, high]

## 17. Computational realization
A `ContextualFactor` object attached to an agent and a function, with kind and direction. RT03 (ontology and profile resolver) maps it to ICF e codes; RT05 (semantic validator) refuses a contextual factor that is part of the health condition and refuses one with no target functioning; RT08 (planner) offers modifiable environmental factors as intervention targets. [authoring judgment]

## 18. Predicate roles
No predicate names Contextual factor. Contextual factors bear on ResidualDeficitAcceptable within P009 Recovered (a residual deficit may be acceptable once accommodated) and on Preconditions within P007 ActionAdmissible for actions that need a supportive environment [S3, high]. [authoring judgment]

## 19. Executable check
`validate_contextual_factor(c)` refuses one with no agent or no target functioning, refuses one recorded as part of the health condition, refuses a direction (barrier or facilitator) asserted without the function it applies to, and refuses an ICF e code on a personal factor.

## 20. Falsifier
If ICF performance in the current environment never differed from capacity in a standard environment for the same people, contextual factors as defined would add nothing to functioning assessment.

## 21. Competency questions
- Which features of this person's environment are barriers or facilitators, and for which functions?
- How large is the gap between capacity and performance?
- Which contextual factors are modifiable?

## 22. Axiom bindings
- A07 Compensation distinction: a supportive environment can make performance normal while the impairment persists.
- A37 Multi-scale consistency: societal-level factors (policy) are not read as individual-level factors without a rule.
- A45 Reference contextuality: the standard environment for capacity is declared.
- A53 Scale binding: the factor's scale is stated.

## 23. Source register
- S1: World Health Organization, 2001, International Classification of Functioning, Disability and Health (ICF), Geneva: WHO; contextual factors, environmental factors chapters and qualifiers (page to confirm).
- S2: World Health Organization and World Bank, 2011, World Report on Disability, Geneva: WHO.
- S3: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P009.

## 24. Known gaps and limitations
Release finding: the parent BCSO:0005 Environment ("outside the focal boundary") fits environmental factors but not personal factors, which the definition includes and which lie inside the agent; a parent such as "Entity or quality" with environmental and personal subclasses would fit better. BCSOR:027 moderated by runs from the effect to the context, so this class cannot state "moderates" from its own side; BCSOR:121 modulates is used for the effect on functional performance, which is a stretch from its pharmacological origin. Wished relation: "moderates" as the inverse of BCSOR:027.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
