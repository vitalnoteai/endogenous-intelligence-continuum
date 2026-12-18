---
id: BCSO:0106
label: Evidence conflict
module: M07
parent: Information content entity
constraints: A11, A12
predicates: none
links:
  - BCSOR:001 BCSO:0100 | has part: a conflict involves at least two evidence items
  - BCSOR:032 BCSO:0104 | has uncertainty: an unresolved conflict widens uncertainty about the proposition
  - BCSOR:057 BCSO:0175 | an unresolved material conflict escalates to human review
  - BCSOR:031 BCSO:0109 | has provenance: the provenance of each side is needed to adjudicate
---
# BCSO:0106 Evidence conflict

## 1. Identity
ID BCSO:0106, label Evidence conflict, module M07 Observation & Evidence, RC-3.0 parent Information content entity.
RC-3.0 definition: "A recorded assessment that evidence items support incompatible or materially inconsistent propositions, instantiated as a class only when the conflict carries attributes such as status or resolution, each instance reifying exactly one conflicts with edge."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
The definition says "condition", but the parent is Information content entity. The record treats the class as the explicit representation of that condition: a conflict object that names the items and the incompatible propositions, carries its status and resolution, and reifies exactly one conflicts with edge. [authoring judgment]

## 3. Scope and distinctions
An instance names at least two items and why they cannot both be right as stated: "SpO2 98 percent versus arterial PaO2 52 mmHg on the same sample time"; "cuff systolic 110 mmHg versus arterial-line systolic 78 mmHg".
- Uncertainty BCSO:0104: incomplete confidence; conflict is one source of it, but two items can agree and still be uncertain.
- Missingness BCSO:0105: absent items; conflict needs items present.
- Noise BCSO:0107: random scatter; a conflict is material, beyond what declared uncertainty explains.
- BCSOR:033 conflicts with: the relation between two items, which RC-3.0 C070 made the default way to state a conflict. This class is used only when the conflict needs its own status and resolution, and each instance reifies exactly one such edge.

## 4. Necessary conditions
- At least two evidence items.
- Propositions they support that are incompatible, or values that differ by more than their combined declared uncertainty.
- Materiality: the difference matters for some declared use.
- Exactly one BCSOR:033 conflicts with edge that the instance reifies, and an attribute the edge cannot carry (status, resolution); without one the conflict stays a relation and no instance is warranted.

## 5. Required attributes
- `items[]`, `propositions[]`, `discrepancy` (with units, where quantitative), `combined_uncertainty`, `materiality_use`, `status` (open, explained, resolved, escalated), `resolution` (which item preferred, why, by whom), `time` (A02), `conflicts_with_edge_ref` (the single conflicts with edge this instance stands for).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has part (BCSOR:001) BCSO:0100 Evidence item: the items in conflict.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: until resolved, the proposition stays uncertain.
- escalates to (BCSOR:057) BCSO:0175 Human review: a material conflict that the system cannot resolve goes to a clinician.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: method, device and time of each item decide which to trust.
- Incoming: Evidence sufficiency BCSO:0103 is moderated by it.

## 7. Domain profile bindings
Not warranted: no clinical terminology codes a conflict between evidence items as such, apart from device-specific alarms.

## 8. Physiological exemplar
In a shocked, vasoconstricted patient, an oscillometric cuff can disagree with an intra-arterial pressure; the arterial line can itself be falsely low if overdamped or falsely high if underdamped [S1, moderate]. A conflict object records both values, the damping check result, and the decision about which to use. A pulse oximeter reading in the normal range can conflict with a low arterial saturation, notably in patients with darker skin [S2, moderate].

## 9. Failure and pathophysiology
Reasoning fails when one side of a conflict is silently dropped (often the inconvenient one), when the conflict is averaged away, or when it is treated as noise although it exceeds declared uncertainty (A12) [authoring judgment]. Unresolved conflicts that are not escalated persist across handoffs. [authoring judgment]

## 10. Observables and measurement
For quantitative items, conflict is detected when |x₁ − x₂| exceeds k·√(u₁² + u₂²) for declared standard uncertainties and coverage factor k [S3, high]. For categorical items, when the propositions are logically incompatible. [authoring judgment]

## 11. Temporal behaviour
A conflict opens when the second item arrives and stays open until explained, resolved or escalated; a resolution may be reopened by new evidence. [authoring judgment]

## 12. Clinical reasoning use
Question: which of these disagreeing items should I believe, and why? The error from ignoring the class is acting on whichever item came first or looked most reassuring, and losing the disagreement from the record. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a conflict is a property of the evidence; resolving it is a measurement or review action, not a drug or treatment.

## 14. Non-biological realization
Two redundant airspeed sensors disagreeing on an aircraft, with a voting monitor flagging the discrepancy to the crew. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Conflict(e₁, e₂, U) holds if the propositions are incompatible, or if |x₁ − x₂| > k·√(u₁² + u₂²) and the difference crosses a threshold material to use U [S3, high]. Status is a state machine open → explained | resolved | escalated. [authoring judgment]

## 16. Parameters and ranges
- coverage factor used to call a quantitative discrepancy material | k | 2 | dimensionless | [S3, high]

## 17. Computational realization
A `Conflict` object in RT06 (event-sourced state store) created by RT05 (semantic validator) when it detects incompatible items. RT11 (monitor) tracks open conflicts; RT09 (assurance kernel) treats propositions under an open material conflict as UNKNOWN. Escalation to human review follows the profile. [authoring judgment]

## 18. Predicate roles
No release predicate names Evidence conflict. P006 EvidenceSufficient includes integrity and uncertainty policy, which an open conflict violates, and P017 ReassessmentRequired can be triggered by material new evidence that conflicts with the working hypothesis; the class is an indirect input to both. [authoring judgment]

## 19. Executable check
`detect_conflict(e1, e2, use)` flags a conflict when values differ beyond combined uncertainty or propositions are incompatible; the evaluator refuses to resolve a conflict by averaging without a declared rule, refuses to instantiate the class for a conflict that reifies no conflicts with edge or more than one, and refuses to close a conflict without a recorded resolution and resolver.

## 20. Falsifier
If items flagged as in conflict turned out, on reference measurement, to agree within their declared uncertainties as often as unflagged items, the detection rule or the declared uncertainties are wrong.

## 21. Competency questions
- Which items disagree, by how much, and is the difference beyond their uncertainty?
- Which item should be preferred, and on what grounds?
- Is the conflict still open at handoff?

## 22. Axiom bindings
- A11 Differential preservation: hypotheses supported by either side stay representable until the conflict is resolved.
- A12 Uncertainty explicitness: conflicting evidence is not collapsed into a single value.

## 23. Source register
- S1: Saugel B, Kouz K, Meidert AS, Schulte-Uentrop L and Romagnoli S, 2020, How to measure blood pressure using an arterial catheter: a systematic 5-step approach, Critical Care 24:172.
- S2: Sjoding MW, Dickson RP, Iwashyna TJ, Gay SE and Valley TS, 2020, Racial bias in pulse oximetry measurement, New England Journal of Medicine 383(25):2477 to 2478.
- S3: JCGM 100:2008, Evaluation of measurement data: Guide to the expression of uncertainty in measurement (GUM), section 6.

## 24. Known gaps and limitations
Finding, still open at RC-3.0: the definition calls the class a "condition" while the parent is Information content entity. RC-3.0 C049 fixed this by restating it as "a recorded assessment", but C070, applied after it to the same field, rewrote the definition from the RC-2.2 text and brought "condition" back, so the mismatch with the parent stands in the canonical text; this record continues to read the class as the recorded representation of that condition. C070 did settle the other half: the conflicts with relation is the default and an instance of this class reifies exactly one edge, so a profile no longer has to say which is authoritative. BCSOR:057 escalates to targets an agent, role or authority; Human review is a process, which fits the semantics ("higher authority/capability process") better than the range.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
