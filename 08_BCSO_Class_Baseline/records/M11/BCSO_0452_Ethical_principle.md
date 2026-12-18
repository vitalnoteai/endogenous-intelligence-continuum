---
id: BCSO:0452
label: Ethical principle
module: M11
parent: Information content entity
constraints: A32, A51, A52
predicates: none
links:
  - BCSOR:103 BCSO:0179 | is about: policies, which the principle is used to evaluate and justify
  - BCSOR:103 BCSO:0133 | is about: interventions and actions, judged for benefit, harm and respect for the person
  - BCSOR:103 BCSO:0444 | is about: consent, which operationalizes respect for autonomy
  - BCSOR:064 BCSO:0181 | maps to: nonmaleficence is operationalized in an agent as hard safety invariants (functional analogy, TM0)
---
# BCSO:0452 Ethical principle

## 1. Identity
ID BCSO:0452, label Ethical principle, module M11 Governance & Workflow, RC-3.0 parent Information content entity. Tier 2.
Definition (RC-3.0 additions): "A normative principle used to evaluate actions and policies, such as respect for autonomy, beneficence, nonmaleficence or justice."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A normative information content entity, more general than a policy. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
Instances: the four principles of biomedical ethics (respect for autonomy, beneficence, nonmaleficence, justice) [S1, high]; the Belmont principles (respect for persons, beneficence, justice) for research [S2, high].
- Policy BCSO:0179: specific rules for action; principles justify and evaluate policies.
- Safety invariant BCSO:0181: a hard executable constraint; principles are prima facie and must be specified and balanced.
- Objective BCSO:0266: a goal to optimize; principles constrain how goals are pursued.
- Preference BCSO:0271: an agent's ordering; principles are not preferences.

## 4. Necessary conditions
- Normative content (what ought to be done or avoided).
- Generality above specific rules.
- Used to evaluate actions or policies.

## 5. Required attributes
- `principle` (name and statement), `source` (framework), `specification` (how applied in this profile), `weight_or_priority_rule`, `conflicts_with[]`, `version`.

## 6. Connections
- is_a Information content entity (RC-3.0 parent).
- is about (BCSOR:103) BCSO:0179 Policy, BCSO:0133 Intervention and BCSO:0444 Consent.
- maps to (BCSOR:064) BCSO:0181 Safety invariant: an agent-side operationalization of nonmaleficence; a typed analogy (A28).
- Incoming: Equity BCSO:0451 is evaluated under the justice principle.

## 7. Domain profile bindings
Not warranted: ethical principles are frameworks, not coded concepts, and no terminology binds them cleanly.

## 8. Physiological exemplar
Not a physiological class. Clinical example: an adult Jehovah's Witness with capacity refuses transfusion during haemorrhage; respect for autonomy and beneficence conflict, and in most jurisdictions a capable patient's informed refusal prevails [S1, high]. In mass-casualty blood allocation, justice principles shape the criteria [S3, high].

## 9. Failure and pathophysiology
Failures: principles cited without specification so they decide nothing; one principle treated as absolute when it is prima facie; conflicts hidden by a single score (A52). [authoring judgment]

## 10. Observables and measurement
Not directly measurable; observable as stated justifications in decision records and policies, which can be audited for which principles were invoked and how conflicts were resolved. [authoring judgment]

## 11. Temporal behaviour
Stable over long periods; specifications change with law and practice. [authoring judgment]

## 12. Clinical reasoning use
Question: which values are in tension in this decision, and how was the tension resolved? Ignoring the class leaves value conflicts implicit and unreviewable. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: principles evaluate interventions rather than being interventions; no outcome evidence attaches to the class.

## 14. Non-biological realization
Constitution-level principles that constrain an AI agent's policies and are specified into executable rules, with recorded conflict resolution. Mapping kind: identity at the level of normative content; TM0. [authoring judgment]

## 15. Mathematical representation
A set Π of principles π_i, each with a specification σ_i mapping (action, context) to {supports, opposes, neutral}; a declared conflict rule R (lexical priority, weighting, or deferral to authority) yields a judgment. Without R, conflicting σ_i give UNKNOWN.

## 16. Parameters and ranges
Not warranted: ethical principles carry no numeric parameters; weights, where used, are profile choices, not measured values.

## 17. Computational realization
A `Principle` entry in RT03 (ontology and profile resolver) with its specification into rules; RT05 (semantic validator) requires decision records for high-consequence decisions to name principles in tension and the conflict rule; RT09 enforces any principle specified as a hard invariant. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Principles specified as safety invariants enter P001 Viable (HardInvariantsSatisfied) and P007 ActionAdmissible (Safety); others enter only through policies. [authoring judgment]

## 19. Executable check
`principle_review(decision)` refuses a high-consequence decision record that names conflicting principles without a declared conflict rule or authority, and refuses a principle with no specification for the profile.

## 20. Falsifier
If decisions made with explicit principle-conflict recording were no more consistent or reviewable than decisions without it, the class would add nothing operationally.

## 21. Competency questions
- Which ethical principles bear on this decision, and which conflict?
- How was the conflict resolved, and by whom?

## 22. Axiom bindings
- A32 Safety priority: principles specified as prohibitions dominate optimization.
- A51 Decision objective explicitness: normative recommendations name their values.
- A52 Value plurality: principle conflicts are not hidden in one score.

## 23. Source register
- S1: Beauchamp TL and Childress JF, 2019, Principles of Biomedical Ethics, 8th edition, Oxford University Press (chapter/page to confirm).
- S2: National Commission for the Protection of Human Subjects of Biomedical and Behavioral Research, 1979, The Belmont Report: Ethical Principles and Guidelines for the Protection of Human Subjects of Research.
- S3: Persad G, Wertheimer A and Emanuel EJ, 2009, Principles for allocation of scarce medical interventions, Lancet 373(9661):423 to 431.

## 24. Known gaps and limitations
No relation reads "justifies" or "evaluates"; is about (BCSOR:103) is used. Principles conflict with each other, but a self-link to the class is not allowed, so conflicts are represented at instance level only. Wished relation: "justifies / justified by" from principle to policy (BCSOR:040 justified by is restricted to interventions and decisions).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
