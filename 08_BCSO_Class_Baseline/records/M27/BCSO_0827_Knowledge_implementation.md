---
id: BCSO:0827
label: Knowledge implementation
module: M27
parent: Process
constraints: A25, A26, A33, A35
predicates: none
links:
  - BCSOR:044 BCSO:0813 | follows: implementation follows the knowledge update that revised the claim or recommendation
  - BCSOR:039 BCSO:0273 | targets: the decision rules (alerts, order sets, thresholds) that are changed
  - BCSOR:039 BCSO:0179 | targets: the institutional policies and protocols that are changed
  - BCSOR:111 BCSO:0782 | inhibited by: barriers in the practice context that limit uptake
  - BCSOR:059 BCSO:0449 | governed by: the change control plan that prespecifies how a deployed rule or model may be modified and monitored
  - BCSOR:053 BCSO:0174 | authorized by: the authority entitled to change practice rules
  - BCSOR:001 BCSO:0828 | part of: the efferent arm of the learning cycle
---
# BCSO:0827 Knowledge implementation

## 1. Identity
ID BCSO:0827, label Knowledge implementation, module M27 Knowledge Generation & Learning Systems, release parent Process (RC-3.0 draft, Tier 2).
Definition: "A process translating an updated knowledge claim or recommendation into changed decision rules, policies or practice."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process with an organizational participant: it acts on rules, policies and the behaviour of practitioners or software, not on patients directly. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: a hospital revising its sepsis order set and alert after a new guideline version; rolling out a massive transfusion protocol; deploying an updated prediction model into the electronic record; an education and audit-and-feedback programme to raise bundle compliance.
- Knowledge update BCSO:0813: changes the knowledge base; implementation changes practice. A claim can be updated and never implemented (the knowledge-to-practice gap).
- Intervention BCSO:0133: acts on a patient or system state; implementation strategies are interventions on practice, and this class is their organizing process.
- Implementation failure BCSO:0437: failure to deliver one intervention as specified to one system; knowledge implementation can fail without any single delivery failing (the rule was never changed).
- Model updating (BCSO:0831, Tier 2): revises the model; deploying the revised model into decisions is implementation.
- Policy BCSO:0179: one target of the change.

## 4. Necessary conditions
- An updated knowledge claim or recommendation as input.
- A target practice element: decision rule, policy, order set, workflow or deployed model.
- A change to that element that makes practice reflect the update. Dissemination alone (publishing, emailing) without a changed rule or practice is not implementation.

## 5. Required attributes
- `implementation_id`, `source_update_ref` (claim or recommendation and version), `targets[]` (rules, policies, models, workflows, with versions before and after), `strategies[]` (for example audit and feedback, reminders, education, order-set change), `setting`, `authority`, `change_control_ref`, `started_at` and `completed_at` (A02), `fidelity_measures`, `uptake_measures`, `status`.

## 6. Connections
- is_a Process (release parent, upper level).
- follows (BCSOR:044) BCSO:0813 Knowledge update (the wanted link in BCSO:0813 field 24).
- targets (BCSOR:039) BCSO:0273 Decision rule.
- targets (BCSOR:039) BCSO:0179 Policy.
- inhibited by (BCSOR:111) BCSO:0782 Barrier.
- governed by (BCSOR:059) BCSO:0449 Change control plan.
- authorized by (BCSOR:053) BCSO:0174 Authority.
- part of (BCSOR:001) BCSO:0828 Learning cycle.

## 7. Domain profile bindings
Not warranted: implementation strategies have named taxonomies in implementation science, but no terminology code matches the process class cleanly in a named domain profile.

## 8. Physiological exemplar
The Surviving Sepsis Campaign ran an international guideline-based performance improvement programme: bundles derived from the guideline were introduced into participating hospitals with data collection and feedback; over two years bundle compliance rose and unadjusted hospital mortality fell from about 37 to about 31 percent [S5, moderate]. The programme is knowledge implementation: the guideline's recommendations became changed order sets, checklists and practice. Whether the mortality fall was caused by the implementation cannot be settled by that uncontrolled design. [authoring judgment] on causal attribution.

## 9. Failure and pathophysiology
Implementation fails when knowledge never reaches practice (an average lag of about 17 years from research to practice is often cited [S2, moderate]), when barriers in the context defeat uptake [S3, high], when the rule is changed but practitioners override it, when a superseded rule persists in one system, and when a change is deployed without authority or change control. [authoring judgment] on the last two.

## 10. Observables and measurement
Adoption (proportion of sites or clinicians using the changed rule), fidelity, penetration, sustainability, time from update to rule change, and adherence to the recommendation in practice. Context factors are assessed with frameworks such as CFIR [S3, high]; strategies are named from compilations such as ERIC [S4, high]. [authoring judgment] on metric selection.

## 11. Temporal behaviour
Starts after an update; lag to practice ranges from days (a software rule change) to years [S2, moderate]. Uptake curves often rise and then decay without sustainment. [authoring judgment]

## 12. Clinical reasoning use
Question: does the protocol or alert I am following reflect current knowledge, and if a recommendation changed, has practice here changed? The error from ignoring the class is assuming that publication of new knowledge changes care. [S1, high]

## 13. Intervention and pharmacological evidence
A guideline-based performance improvement programme was associated with higher bundle compliance and lower hospital mortality in sepsis [Evidence: observational] [S5, moderate].

## 14. Non-biological realization
Deployment of an updated model or policy into production: a staged rollout of new decision rules to an AI agent under a change control plan, with monitoring of uptake (how often the new rule fires) and fidelity. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Given updated claim κ' (version v'), target rule set R with version r, implementation I maps (κ', R_r) → R_{r+1} such that consistent(R_{r+1}, κ'). Implementation gap at time t: g(t) = 1 − (fraction of decisions in scope made under rules consistent with κ'). [authoring judgment]

## 16. Parameters and ranges
- commonly cited average lag from research evidence to practice | T_lag_translation | about 17 | years | [S2, moderate]
- unadjusted hospital mortality before vs after two years of the sepsis improvement programme | m_SSC_PI | about 0.37 vs 0.31 | proportion | [S5, moderate]
- maximum allowed interval from released update to implemented rule change | T_impl_max | profile-defined | days | [authoring judgment]

## 17. Computational realization
An `Implementation` record in RT06 (event-sourced state store) linking a knowledge update to rule, policy or model versions before and after. RT09 (assurance kernel) refuses a rule change without authority or outside the change control plan (A25, A33); RT05 (semantic validator) flags rules still citing a superseded claim; RT11 (monitor) tracks uptake and fidelity after deployment. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0827 in its source basis; implemented rules enter P007 and P018 as decision rules, not as implementation events.

## 19. Executable check
`validate_implementation(i)` requires source update, targets with before and after versions, authority and change control reference. It refuses a rule change with no source update or no authority, refuses deployment outside the change control plan, and flags any active rule that cites a claim version superseded more than the profile's maximum interval ago.

## 20. Falsifier
If tracking knowledge implementation explicitly (source update, target rule versions, uptake) did not shorten the interval from updated recommendation to changed practice compared with dissemination alone, the class would not be doing the work claimed.

## 21. Competency questions
- Which rules and policies changed in response to update U, and when?
- Which active rules still reflect a superseded claim?
- What barriers limited uptake of this change?

## 22. Axiom bindings
- A25 Authority before mutation: practice rules change only under the required authority.
- A26 Audit reconstructability: which rule version applied at each decision is reconstructable.
- A33 No hidden semantic mutation: automated propagation of updates into rules requires review where governance says so.
- A35 Version provenance: rules cite the claim and guideline versions they implement.

## 23. Source register
- S1: Graham ID et al., 2006, Lost in knowledge translation: time for a map?, Journal of Continuing Education in the Health Professions 26(1):13 to 24.
- S2: Morris ZS, Wooding S and Grant J, 2011, The answer is 17 years, what is the question: understanding time lags in translational research, Journal of the Royal Society of Medicine 104(12):510 to 520.
- S3: Damschroder LJ et al., 2009, Fostering implementation of health services research findings into practice: a consolidated framework for advancing implementation science, Implementation Science 4:50.
- S4: Powell BJ et al., 2015, A refined compilation of implementation strategies: results from the Expert Recommendations for Implementing Change (ERIC) project, Implementation Science 10:21.
- S5: Levy MM et al., 2010, The Surviving Sepsis Campaign: results of an international guideline-based performance improvement program targeting severe sepsis, Critical Care Medicine 38(2):367 to 374.

## 24. Known gaps and limitations
Release finding: Barrier BCSO:0782 is defined in disability terms ("limits functioning and creates or worsens disability"); implementation science uses "barrier" for any contextual factor limiting uptake, so the link is a homonym stretch (wanted class: implementation barrier, or widen BCSO:0782). There is no relation for "changes" from a process to the rule it revises; BCSOR:039 targets is used. Implementation failure BCSO:0437 is defined for one intervention's delivery and does not cover failure of knowledge implementation (wanted class or widened definition). The Levy mortality figures are graded moderate because I cite them from memory.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
