---
id: BCSO:0774
label: Activity limitation
module: M26
parent: BCSO:0026
constraints: A07, A37, A45, A53
predicates: none
links:
  - BCSOR:117 BCSO:0172 | quality of: an activity limitation inheres in the agent as a whole, not in a component
  - BCSOR:025 BCSO:0776 | an activity limitation contributes to participation restriction but does not determine it
  - BCSOR:082 BCSO:0247 | difficulty is judged against a declared reference performance for comparable agents in the same context
  - BCSOR:027 BCSO:0005 | moderated by: environmental factors such as assistive devices or barriers change the limitation an impairment produces
  - BCSOR:027 BCSO:0065 | moderated by: compensation (alternative technique, redundant pathways) reduces the limitation an impairment would otherwise cause
  - BCSOR:037 BCSO:0126 | an activity limitation has a severity graded on the ICF qualifier scale
  - BCSOR:094 BCSO:0276 | the claim holds at the scale of the whole agent executing a task
---
# BCSO:0774 Activity limitation

## 1. Identity
ID BCSO:0774, label Activity limitation, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0026 Functional loss. Tier 1.
Definition (RC-3.0 additions): "A functional loss consisting of difficulty an agent has in executing a task or action, judged against a declared reference performance."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A quality of the whole agent relative to a task. Parent Functional loss fits. It is the person-level layer of the WHO ICF, which defines activity limitations as difficulties an individual may have in executing activities [S1, high].

## 3. Scope and distinctions
An instance names the agent, the task, the reference performance and the degree of difficulty. Examples: difficulty walking 500 metres after lower-limb trauma; needing help to dress after a stroke; difficulty climbing stairs in heart failure.
- Impairment BCSO:0775: a component-level deviation. Test: an impairment may exist without limitation (compensated), and a limitation can arise from several impairments or none identified.
- Participation restriction BCSO:0776: problems in involvement in life roles. Test: a person who cannot walk but works from a wheelchair-accessible office has an activity limitation without a work participation restriction.
- Functional performance BCSO:0025: the positive quality; the limitation is its shortfall against reference.
- Dysfunction BCSO:0078: an abnormal system state; activity limitation is about task execution by the agent.

## 4. Necessary conditions
- A named task or action.
- A declared reference performance (age, context, with or without assistance) (A45).
- Difficulty relative to the reference. Remove the reference and the limitation cannot be asserted.

## 5. Required attributes
- `agent_ref`, `task_ref` (ICF d code where applicable), `reference_ref`, `qualifier_type` (capacity, without assistance or environment adjustment; or performance, in the current environment), `severity_qualifier` (0 to 4), `assistance` (devices, personal help), `instrument` and `score`, `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0026 Functional loss (RC-3.0 parent).
- quality of (BCSOR:117) BCSO:0172 Agent: the person, not the limb.
- contributes to (BCSOR:025) BCSO:0776 Participation restriction: difficulty walking contributes to inability to return to a manual job.
- has reference interval (BCSOR:082) BCSO:0247 Reference interval: expected walking distance or independence for age.
- moderated by (BCSOR:027) BCSO:0005 Environment: a prosthesis, ramps, a lift.
- moderated by (BCSOR:027) BCSO:0065 Compensation: one-handed techniques after arm injury.
- has severity (BCSOR:037) BCSO:0126 Severity: the ICF qualifier.
- valid at scale (BCSOR:094) BCSO:0276 Scale: person scale.
- Incoming: Impairment BCSO:0775 contributes to it.

## 7. Domain profile bindings
ICF profile: activities and participation chapter codes (d, for example d450 walking, d540 dressing) with capacity and performance qualifiers are a clean match [S1, high]. Instrument scores (Barthel Index, WHODAS 2.0) bind as measurements, not codes [S2, high] [S3, high].

## 8. Physiological exemplar
After haemorrhagic shock from lower-limb trauma and below-knee amputation, the person has difficulty walking (d450). With a fitted prosthesis, performance improves while the structural impairment is unchanged [S1, high]. [authoring judgment]

## 9. Failure and pathophysiology
Activity limitation follows impairment, deconditioning after critical illness, pain, or cognitive change; it can also appear with no identified impairment. The reasoning failure is to infer it directly from impairment, or to infer no impairment from normal task performance; compensation and environment intervene in both directions [S1, high] (A07). [authoring judgment]

## 10. Observables and measurement
Task-level scores against a reference: the Barthel Index of activities of daily living, scored 0 to 100 [S2, high]; WHODAS 2.0, a 36-item instrument across six domains [S3, high]; timed walk tests (metres, seconds). Capacity and performance are recorded separately [S1, high].

## 11. Temporal behaviour
Often greatest after acute illness and improving over weeks to months with rehabilitation; may persist when impairment is permanent, but can keep improving as compensation and devices are learned. [authoring judgment]

## 12. Clinical reasoning use
Question: what can this person do, against what reference, with and without help? Ignoring the class judges recovery by component measures alone (normal haemoglobin, healed wound) while the person cannot walk or wash unaided [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Rehabilitation, assistive products and environmental modification are the main interventions for activity limitation, aiming at functioning rather than the underlying impairment [Evidence: expert consensus] [S4, high].

## 14. Non-biological realization
Agent-level task failure: a degraded success rate on a benchmark task, with or without an identified component fault, measured against a reference model or prior version. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For agent a, task k, observed performance p_a,k and reference distribution P_ref,k: lim(a, k, t) = 1 − p_a,k / p_ref,k (bounded to [0, 1]) or a percentile below reference. Capacity and performance are two functions: lim_cap with standard environment E_0 and lim_perf with current environment E_t; their difference measures environmental effect [S1, high].

## 16. Parameters and ranges
- Barthel Index total score range | BI | 0 to 100 | points | [S2, high]
- WHODAS 2.0 full version item count | n_WHODAS | 36 | items | [S3, high]
- ICF qualifier 2 moderate difficulty band | q2 | 25 to 49 | percent | [S1, high]

## 17. Computational realization
An `ActivityLimitation` quality attached to an agent and a task, with capacity and performance values. RT04 (type and unit checker) checks instrument scale; RT05 (semantic validator) refuses linking it to an impairment as caused without a declared relation and refuses a limitation with no reference; RT11 (monitor) uses it in rehabilitation goal tracking. [authoring judgment]

## 18. Predicate roles
No predicate names Activity limitation. It is one of the functional criteria a profile may use in RecoveryCriteriaMet and ResidualDeficitAcceptable inside P009 Recovered, and its normalization alone is not recovery (P010 ApparentRecovery) [S5, high]. [authoring judgment]

## 19. Executable check
`validate_activity_limitation(l)` refuses one with no named task, refuses one with no reference, refuses mixing capacity and performance qualifiers in one value, and refuses an inference from activity limitation to participation restriction without a declared rule.

## 20. Falsifier
If activity limitation scores added no information beyond impairment measures in predicting participation outcomes such as return to work, the separate activity layer would not be doing work.

## 21. Competency questions
- What tasks does this person have difficulty with, against which reference?
- How much does assistance or environment change performance compared with capacity?
- Is the limitation explained by an identified impairment?

## 22. Axiom bindings
- A07 Compensation distinction: normal task performance can mask a persisting impairment.
- A37 Multi-scale consistency: agent-level limitation is not derived from component faults without a rule.
- A45 Reference contextuality: reference performance names its population and context.
- A53 Scale binding: the claim is bound to the agent scale.

## 23. Source register
- S1: World Health Organization, 2001, International Classification of Functioning, Disability and Health (ICF), Geneva: WHO; activities and participation, capacity and performance qualifiers (page to confirm).
- S2: Mahoney FI and Barthel DW, 1965, Functional evaluation: the Barthel Index, Maryland State Medical Journal 14:61 to 65.
- S3: Üstün TB et al. (eds), 2010, Measuring Health and Disability: Manual for WHO Disability Assessment Schedule (WHODAS 2.0), Geneva: WHO.
- S4: World Health Organization and World Bank, 2011, World Report on Disability, Geneva: WHO.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P009, P010.

## 24. Known gaps and limitations
The ICF uses one list (d codes) for both activities and participation and leaves users to separate them; this release splits them into two classes, so a profile must say which d codes it reads as activity. No relation says "targeted by" from this side; the wanted link is from Rehabilitation BCSO:0159 (targets this class), which this record cannot add. Wanted links: BCSOR:001 BCSO:0785 Disability, Tier 2 (part of); BCSOR:027 BCSO:0783 Contextual factor, Tier 2 (moderated by; the link to Environment BCSO:0005 stands in for it). The parent is Quality-derived; capacity and performance are two qualities, which the class does not split.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0: coherent specification only.
