---
id: BCSO:0101
label: Evidence set
module: M07
parent: Information content entity
constraints: A12, A13
predicates: P006
links:
  - BCSOR:001 BCSO:0100 | has part: an evidence set has evidence items as members
  - BCSOR:029 BCSO:0113 | the set as a whole is weighed for a hypothesis
  - BCSOR:035 BCSO:0115 | the set is assembled to separate competing hypotheses
  - BCSOR:059 BCSO:0179 | an evidence policy says what the set must contain for a given use
  - BCSOR:031 BCSO:0109 | has provenance: who assembled the set, when, and by what selection rule
---
# BCSO:0101 Evidence set

## 1. Identity
ID BCSO:0101, label Evidence set, module M07 Observation & Evidence, RC-3.0 parent Information content entity.
RC-3.0 definition: "A declared collection of evidence items used together for a reasoning task."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a declared collection with a purpose. Parent fits. The set is more than a list because its declaration names the task and the selection rule. [authoring judgment]

## 3. Scope and distinctions
An instance is a named set of items bound to one reasoning task: "massive transfusion activation set: mechanism, FAST, systolic pressure, heart rate, at 14:15".
- Evidence item BCSO:0100: a member. Test: can it be evaluated for sufficiency against a declared use? A set can; an item alone usually cannot.
- Evidence sufficiency BCSO:0103: the quality of the set relative to a use.
- Differential set BCSO:0115: a set of hypotheses, not of evidence.
- Clinical documentation BCSO:0196: contains items but is not declared for a task.

## 4. Necessary conditions
- An explicit declaration: who assembled it and for which task.
- At least one evidence item as member.
- A reasoning task (decision, inference or action) that the set is used for. An undeclared pile of data is not an evidence set.

## 5. Required attributes
- `members[]` (evidence items), `task_ref` (question, decision or proposed action), `selection_rule` (what was sought and what was excluded), `assembled_by`, `assembled_at` (A02), `policy_ref` (BCSO:0179), `missing[]` (expected items not present, BCSO:0105), `conflicts[]` (BCSO:0106), `dependence_groups`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has part (BCSOR:001) BCSO:0100 Evidence item: the members.
- evidence for (BCSOR:029) BCSO:0113 Hypothesis: the combined set supports, for example, the hypothesis that massive transfusion will be needed.
- discriminates among (BCSOR:035) BCSO:0115 Differential set: haemorrhagic versus obstructive versus neurogenic shock.
- governed by (BCSOR:059) BCSO:0179 Policy: an institutional or profile evidence policy sets required content, freshness and provenance.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: assembly and selection are traceable.

## 7. Domain profile bindings
Not warranted: no clinical terminology codes a task-bound evidence collection; FHIR has list-like resources but none with this semantics.

## 8. Physiological exemplar
The Assessment of Blood Consumption (ABC) score uses four items, penetrating mechanism, positive FAST, systolic pressure 90 mmHg or less, and heart rate 120 beats/min or more, as an evidence set for predicting massive transfusion; two or more positive items is the usual activation threshold [S1, moderate]. The set is defined before the patient arrives, so a missing FAST is a declared gap, not a negative.

## 9. Failure and pathophysiology
Evidence sets fail by selection (only confirming items gathered), by omission (an expected item never obtained and silently treated as negative), by double counting (items with a shared source), and by drift (items from different times combined as if simultaneous) [authoring judgment]. P006 exists because sets used without a sufficiency test lead to action on inadequate evidence [S2, high].

## 10. Observables and measurement
The set's completeness (fraction of required items present), freshness spread (oldest to newest item, minutes), and dependence structure can be computed from its declaration [authoring judgment].

## 11. Temporal behaviour
A set is assembled at a time for a decision horizon; it ages as members go stale and must be re-evaluated when new items arrive. A versioned set keeps each assembly reconstructable. [authoring judgment]

## 12. Clinical reasoning use
Question: is what we have, taken together, enough for this decision, and what is missing? The error from ignoring the class is deciding on whichever items happen to be visible rather than on a declared set, with gaps unrecorded. [authoring judgment]

## 13. Intervention and pharmacological evidence
Early massive-transfusion activation based on a declared prediction set, rather than waiting for laboratory confirmation, is recommended in trauma guidelines [Evidence: guideline] [S3, moderate].

## 14. Non-biological realization
A change-approval bundle in software release management: test results, code review, security scan and rollback plan declared as the evidence required before deployment. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
E = (M, T, ρ, t, Π) with members M, task T, selection rule ρ, assembly time t and policy Π. Sufficiency is a predicate S(E, T, Π) ∈ {TRUE, FALSE, UNKNOWN} (P006). Under conditional independence the combined likelihood ratio is Π_i LR(e_i); with dependence, combination must use a joint model. [S2, high] [authoring judgment]

## 16. Parameters and ranges
- ABC score items | n_ABC | 4 | count | [S1, moderate]
- ABC score threshold for massive transfusion prediction | ABC_thr | 2 or more | count of positive items | [S1, moderate]
- systolic pressure item threshold in ABC score | SBP_ABC | 90 or less | mmHg | [S1, moderate]
- heart rate item threshold in ABC score | HR_ABC | 120 or more | beats/min | [S1, moderate]

## 17. Computational realization
An `EvidenceSet` object in RT06 (event-sourced state store), versioned at each assembly. RT05 (semantic validator) evaluates P006 EvidenceSufficient over it against the policy resolved by RT03 (ontology and profile resolver). RT09 (assurance kernel) uses the P006 result when gating consequence-bearing actions; an insufficient or UNKNOWN set leads to P016 abstention or escalation. [S2, high] [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient(E, Use, Profile): this class is the E argument. The predicate tests that required evidence exists and meets profile freshness, scope, provenance, integrity, independence and uncertainty policy for the use; its release source basis names BCSO:0101 [S2, high].
- P016 SafeAbstentionRequired takes an insufficient result of P006 as one of its triggers, so this class is an indirect input. [authoring judgment]

## 19. Executable check
`evidence_sufficient(E, use, profile)` returns TRUE, FALSE or UNKNOWN. It refuses to return TRUE when any required item is missing (missing is not negative, A12), when any member lacks provenance for a high-consequence use (A13), or when members in one dependence group are counted separately.

## 20. Falsifier
If decisions taken on sets judged sufficient by the declared policy performed no better than decisions on sets judged insufficient, across a representative sample, the policy that defines the set's requirements is wrong.

## 21. Competency questions
- Which items make up the set, for which task, and who declared it?
- Which required items are missing, stale or conflicting?
- Does the set meet the profile's sufficiency policy for the proposed action?

## 22. Axiom bindings
- A12 Uncertainty explicitness: missing, conflicting and stale members are declared, not collapsed into normal.
- A13 Provenance requirement: members and the assembly itself carry provenance.

## 23. Source register
- S1: Nunez TC et al., 2009, Early prediction of massive transfusion in trauma: simple as ABC (assessment of blood consumption)? Journal of Trauma 66(2):346 to 352.
- S2: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P006 and P016.
- S3: American College of Surgeons Trauma Quality Improvement Program, 2014 (released October 2014), ACS TQIP Massive Transfusion in Trauma Guidelines, American College of Surgeons, Chicago; Triggers for Initiating Massive Transfusion, p. 4; verified 2026-12-18.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): P006's source basis names this class but the predicate's semantics (freshness, provenance, independence) are equally about Evidence sufficiency BCSO:0103, Freshness BCSO:0110 and Provenance record BCSO:0109, which it does not name. The release relation set has no relation from a set to the task or decision it serves; BCSOR:040 justified by points the other way, from decision to rationale, and must be written on the decision's record.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
