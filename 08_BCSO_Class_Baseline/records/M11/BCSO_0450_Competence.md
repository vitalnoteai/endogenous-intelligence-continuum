---
id: BCSO:0450
label: Competence
module: M11
parent: Disposition
constraints: A02, A12, A25
predicates: none
links:
  - BCSOR:004 BCSO:0172 | function of: competence is a disposition borne by an agent
  - BCSOR:005 BCSO:0014 | competence is realized in performance of the role's tasks
  - BCSOR:113 BCSO:0173 | defined against: competence is judged against the tasks and standard of a role
  - BCSOR:104 BCSO:0187 | assessed by: competence is evidenced by assessment (observed performance, examination)
  - BCSOR:115 BCSO:0133 | gates: verified competence gates performing a procedure without supervision
  - BCSOR:070 BCSO:0222 | competence evidence persists for a declared interval before reassessment
---
# BCSO:0450 Competence

## 1. Identity
ID BCSO:0450, label Competence, module M11 Governance & Workflow, RC-3.0 parent Disposition. Tier 2.
Definition (RC-3.0 additions): "A disposition of an agent to perform the tasks of a role to a declared standard, evidenced by assessment."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A disposition of an agent. Parent Disposition fits: competence exists whether or not it is being exercised, and is known only through assessment. [authoring judgment]

## 3. Scope and distinctions
Instances: a trauma team leader's competence to lead a resuscitation; a resident entrusted to place central lines unsupervised [S3, moderate]; a model's evaluated capability for a task scope.
- Authority BCSO:0174: permission to act; competence is capability. A competent clinician may lack privileges, and authority can be held without current competence.
- Role BCSO:0173: the set of tasks and responsibilities; competence is defined against it.
- Decision-making capacity BCSO:0445: a patient's ability to decide for themselves; competence is task performance for a role. In law "competence" sometimes means capacity; here it does not.
- Functional performance BCSO:0025: realized performance; competence is the disposition behind it.

## 4. Necessary conditions
- An agent.
- A role's tasks and a declared standard.
- Assessment evidence. Without evidence, competence is a presumption, not a recorded disposition.

## 5. Required attributes
- `agent_ref`, `role_ref`, `task_scope`, `standard`, `assessment_refs[]` (method, assessor, date, result), `level` (for example entrustment level), `valid_until` (A02), `conditions` (supervision).

## 6. Connections
- is_a Disposition (RC-3.0 parent).
- function of (BCSOR:004) BCSO:0172 Agent: the bearer.
- realized in (BCSOR:005) BCSO:0014 Process: task performance.
- defined against (BCSOR:113) BCSO:0173 Role.
- assessed by (BCSOR:104) BCSO:0187 Assessment.
- gates (BCSOR:115) BCSO:0133 Intervention: unsupervised performance requires it.
- persists for (BCSOR:070) BCSO:0222 Duration: revalidation interval.

## 7. Domain profile bindings
Not warranted: competency frameworks (ACGME milestones, entrustable professional activities) are programme-specific and have no shared code system.

## 8. Physiological exemplar
Not a physiological class. Clinical example: in haemorrhagic shock, the team leader must recognize class of haemorrhage, activate massive transfusion and direct haemorrhage control; competence is evidenced by simulation assessment and supervised practice before unsupervised leadership. [authoring judgment] Miller's framework distinguishes knows, knows how, shows how and does, with workplace assessment at the top [S1, high].

## 9. Failure and pathophysiology
Failures: competence presumed from seniority or credential alone; decay with infrequent practice; assessment of knowledge standing in for performance [S2, moderate]; over-confidence (self-assessment correlates poorly with external assessment). [authoring judgment]

## 10. Observables and measurement
Workplace-based assessment, simulation scores, case logs and outcomes, entrustment decisions; units are ordinal levels or pass/fail against a standard [S2, moderate] [S3, moderate].

## 11. Temporal behaviour
Acquired over months to years; decays without practice; reassessed at declared intervals. [authoring judgment]

## 12. Clinical reasoning use
Question: can this agent safely do this task now, at what level of supervision? Ignoring it conflates permission with ability. [authoring judgment]

## 13. Intervention and pharmacological evidence
Competency-based education with entrustment decisions is widely recommended for graduate medical training [Evidence: expert consensus] [S3, moderate].

## 14. Non-biological realization
An evaluated capability certificate for a model or agent over a task scope (benchmark and red-team results against a declared standard, with expiry on model change). Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Competent(a, r, s, t) ⇔ ∃ assessments e with result ≥ s for task scope of r, and t ≤ t_e + validity. Level ℓ ∈ ordinal scale (for example entrustment 1 to 5). Unknown evidence ⇒ UNKNOWN, not FALSE or TRUE.

## 16. Parameters and ranges
Not warranted: standards, levels and revalidation intervals are set by each credentialing body and differ by task.

## 17. Computational realization
A `Competence` record per agent and task scope with evidence and expiry. RT09 (assurance kernel) checks competence alongside authority before assigning or executing a high-consequence task; RT11 (monitor) flags expired competence; RT12 replays which evidence supported an assignment. [authoring judgment]

## 18. Predicate roles
No predicate names this class. It is an input to P007 ActionAdmissible (Authority term, where the profile requires competence for authority) and to P016 SafeAbstentionRequired when competence is UNKNOWN for a high-consequence task. [authoring judgment]

## 19. Executable check
`competent(agent, task, time)` refuses a claim with no assessment evidence, refuses expired evidence, and refuses to treat authority (privileges) as evidence of competence.

## 20. Falsifier
If assessed competence levels did not predict performance or outcomes on the role's tasks, the assessments would not be measuring this disposition.

## 21. Competency questions
- Is this agent assessed as competent for this task, by whom and when?
- At what level of supervision may they perform it?

## 22. Axiom bindings
- A02 State-time binding: competence is time-indexed and expires.
- A12 Uncertainty explicitness: unassessed competence is UNKNOWN.
- A25 Authority before mutation: competence is a condition for granting authority to act.

## 23. Source register
- S1: Miller GE, 1990, The assessment of clinical skills/competence/performance, Academic Medicine 65(9 Suppl):S63 to S67.
- S2: Epstein RM and Hundert EM, 2002, Defining and assessing professional competence, JAMA 287(2):226 to 235.
- S3: ten Cate O, 2005, Entrustability of professional activities and competency-based training, Medical Education 39(12):1176 to 1177.

## 24. Known gaps and limitations
The relations for a disposition and its bearer are borrowed from function relations (BCSOR:004, 005); defined against (BCSOR:113) is a Resource-family relation used for role standards. Wished relation: "disposition of / has disposition".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
