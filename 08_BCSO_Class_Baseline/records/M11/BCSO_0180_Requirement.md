---
id: BCSO:0180
label: Requirement
module: M11
parent: Information content entity
constraints: A34, A35, A60
predicates: none
links:
  - BCSOR:059 BCSO:0179 | a requirement derives its force from the policy it belongs to
  - BCSOR:066 BCSO:0011 | a requirement holds only within a declared system context
  - BCSOR:031 BCSO:0109 | a requirement carries provenance: source, author, rationale, version
  - BCSOR:068 BCSO:0209 | a requirement is valid in the domain profile for which it was stated
---
# BCSO:0180 Requirement

## 1. Identity
ID BCSO:0180, label Requirement, module M11 Governance & Workflow, RC-3.0 parent Information content entity.
RC-3.0 definition: "Condition that a system, process, action, or record must satisfy."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A normative information content entity stating a condition over a subject (system, process, action or record). Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one verifiable condition on a named subject: "every red cell unit is checked against two patient identifiers at the bedside"; "a transfusion order states the product, volume and rate"; "every authoritative write records the performing agent".
- Policy BCSO:0179: a set of requirements plus scope and priorities.
- Safety invariant BCSO:0181: a subclass that must hold across all permitted states or transitions; a plain requirement may apply only at a point (an order must contain a rate).
- Validation obligation BCSO:0211 (M13): a subclass that gates confidence or permission for a mapping or derived action.
- Precondition BCSO:0144 (M09): a condition that must hold before a specific action executes. Test: is it attached to one action, or to a subject generally?
- Target range BCSO:0019 (M02): a desired region for a state variable, which can be missed without violating a requirement unless a requirement makes it mandatory.

## 4. Necessary conditions
- A subject (system, process, action or record).
- A condition that can be evaluated as satisfied, not satisfied or unknown. A condition that cannot be checked is an aspiration, not a requirement in a computable profile (A34, A60) [S1, high].
- A normative force ("must"). Without it the statement is a recommendation.

## 5. Required attributes
- `req_id`, `version`, `subject_class`, `condition` (machine-evaluable expression), `force` (shall, should), `verification_method` (inspection, analysis, test, demonstration), `source_ref`, `policy_ref`, `context_ref`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- governed by (BCSOR:059) BCSO:0179 Policy: the bedside identity check belongs to the transfusion policy.
- has boundary condition (BCSOR:066) BCSO:0011 System context: the requirement applies to in-hospital transfusion, not to field transfusion by prehospital teams with a separate protocol.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: derived from a national guideline, approved by the transfusion committee.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile: adult inpatient care.
- Incoming: Policy BCSO:0179 has it as part; Failure mode BCSO:0079 (M06) is governed by it; Safety invariant BCSO:0181 and Validation obligation BCSO:0211 are subclasses.

## 7. Domain profile bindings
In a systems-engineering profile, ISO/IEC/IEEE 29148 defines a requirement as a statement that translates or expresses a need and its associated constraints and conditions, and sets characteristics for well-formed requirements (necessary, unambiguous, verifiable, among others) [S1, high]. Mapping kind: equivalence within that profile.

## 8. Physiological exemplar
Not warranted: a requirement is a normative statement; physiological limits become requirements only when a profile adopts them, and those limits live in the target and envelope classes.

## 9. Failure and pathophysiology
Requirement failures: ambiguous conditions that two checkers evaluate differently; unverifiable requirements ("ensure safety"); conflicting requirements with no priority; and requirements that drift from their source after revision. In transfusion practice, omitted or faulty bedside identity checks recur as causes of ABO-incompatible transfusion despite long-standing requirements [S2, moderate], which shows a requirement that was stated but not reliably executed.

## 10. Observables and measurement
Compliance rate (proportion of subjects satisfying the requirement on audit) and the verification method's result per instance are the observables [S1, high]. Bedside transfusion audits measure compliance with identity-checking requirements directly [S2, high].

## 11. Temporal behaviour
Not warranted: a requirement's satisfaction is evaluated at the time its subject exists or acts; versioning over time is covered by its version attribute and A35, not by dynamics.

## 12. Clinical reasoning use
Question: what must be true of this order, action or record before it counts as acceptable? Ignoring the class means safety-relevant conditions remain informal and cannot be checked by a runtime. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a requirement is not an intervention; evidence for the content of a requirement belongs to the intervention or process it constrains.

## 14. Non-biological realization
A software requirement such as "every write to the medication list is logged with user, time and old and new values", verified by test. Mapping kind: identity/reuse; the class is domain-neutral [S1, high].

## 15. Mathematical representation
A requirement is ρ = (subject class C, condition φ, force f, method m, version v). For a subject x ∈ C, Sat(ρ, x) ∈ {TRUE, FALSE, UNKNOWN} is the three-valued evaluation of φ(x); UNKNOWN arises when a variable in φ is missing and is not collapsed to TRUE.

## 16. Parameters and ranges
Not warranted: a requirement as a class carries no numeric parameter; the numbers it contains belong to the condition and its domain record.

## 17. Computational realization
A `Requirement` object with a machine-evaluable condition, resolved by RT03 and evaluated by RT05 (semantic validator) on each subject instance. RT13 exports requirement conditions as properties for model checking and property-based testing; RT11 raises an obligation when a subject fails a "shall" requirement. [authoring judgment]

## 18. Predicate roles
No release predicate names Requirement in its source basis. P001 Viable reads HardInvariantsSatisfied, which ranges over the Safety invariant subclass; P008 ObligationsResolved and P012 MappingEntitled range over the Validation obligation subclass. Requirement is therefore an indirect input through its subclasses [S3, high].

## 19. Executable check
`evaluate_requirement(req, subject)` returns TRUE, FALSE or UNKNOWN. It refuses a requirement whose condition is not machine-evaluable, refuses a requirement with no verification method, refuses evaluation of a subject whose class is not the requirement's subject class, and returns UNKNOWN, never TRUE, when an input to the condition is missing.

## 20. Falsifier
If requirements meeting this record's form (subject, evaluable condition, verification method) were no more consistently evaluated by independent checkers than free-text requirements, the computable form would not be adding determinacy (A34).

## 21. Competency questions
- Which requirements does this order, action or record fail?
- How is this requirement verified, and by which method?
- Which policy and source does this requirement come from?

## 22. Axiom bindings
- A34 Semantic determinacy: a requirement's condition is specified well enough to support deterministic validation.
- A35 Version provenance: the requirement version used to judge a subject is identifiable later.
- A60 Executable validation: requirements are published as machine-testable constraints.

## 23. Source register
- S1: ISO/IEC/IEEE 29148:2018, Systems and software engineering: Life cycle processes: Requirements engineering.
- S2: Robinson S et al., 2018, The administration of blood components: a British Society for Haematology guideline, Transfusion Medicine 28(1):3 to 21.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P001, P008, P012.

## 24. Known gaps and limitations
The release definition does not require verifiability, but A34 and A60 make unverifiable requirements unusable in a computable profile; this record adds verifiability as a necessary condition for profile use. No BCSOR relation expresses "satisfies" or "violates" between a subject and a requirement; satisfaction is held as an evaluation result instead of a graph edge.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
