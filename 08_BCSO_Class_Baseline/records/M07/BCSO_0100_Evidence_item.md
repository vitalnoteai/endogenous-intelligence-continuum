---
id: BCSO:0100
label: Evidence item
module: M07
parent: Information content entity
constraints: A10, A12, A13
predicates: P017
links:
  - BCSOR:029 BCSO:0113 | an evidence item may support a hypothesis
  - BCSOR:030 BCSO:0113 | an evidence item may weaken a hypothesis
  - BCSOR:001 BCSO:0101 | part of: an evidence item is used as a member of a declared evidence set
  - BCSOR:031 BCSO:0109 | has provenance: origin, method, time and transformation of the item
  - BCSOR:032 BCSO:0104 | has uncertainty: the item's own uncertainty travels with it
---
# BCSO:0100 Evidence item

## 1. Identity
ID BCSO:0100, label Evidence item, module M07 Observation & Evidence, RC-3.0 parent Information content entity.
RC-3.0 definition: "An observation, record, result, model output, or justified assertion offered in support of or against a proposition."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity in an evidential role: what makes something an evidence item is that it is offered for or against a proposition. Parent fits; the role is carried by the evidence-for and evidence-against links. [authoring judgment]

## 3. Scope and distinctions
An instance is one item and one proposition it bears on, with direction: "positive FAST, for intra-abdominal haemorrhage"; "lactate 4.1 mmol/L, for hypoperfusion"; "estimated blood loss from a model, for class III haemorrhage".
- Observation record BCSO:0096 and Measurement record BCSO:0097: may be evidence items, but are not until offered for a proposition. Test: is there a named proposition and direction?
- Finding BCSO:0098: an interpreted observation; one common kind of evidence item.
- Evidence set BCSO:0101: a declared collection used together.
- Diagnostic result BCSO:0120 and Counterexample BCSO:0212: release subclasses.
- Hypothesis BCSO:0113: what the item bears on; kept separate (A10).

## 4. Necessary conditions
- A content: observation, record, result, model output or justified assertion.
- A proposition it is offered for or against, with direction.
- Provenance sufficient for its intended consequence (A13). Remove the proposition and it is just information.

## 5. Required attributes
- `content_ref`, `kind` (observation, record, result, model output, assertion), `proposition_ref`, `direction` (for, against), `strength` (likelihood ratio or qualitative grade), `quality_ref` (BCSO:0102), `provenance_ref` (BCSO:0109), `uncertainty_ref` (BCSO:0104), `time` (A02), `dependence_group` (items sharing a source).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- evidence for (BCSOR:029) BCSO:0113 Hypothesis: a positive FAST supports intra-abdominal haemorrhage.
- evidence against (BCSOR:030) BCSO:0113 Hypothesis: a normal chest radiograph weakens massive haemothorax as the bleeding source.
- part of (BCSOR:001) BCSO:0101 Evidence set: items are used together for a reasoning task.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- Incoming: Diagnostic result BCSO:0120 and Counterexample BCSO:0212 are subclasses (release parents).

## 7. Domain profile bindings
Not warranted: evidence item is a role-defined neutral class; no external terminology codes "offered as evidence" apart from the underlying content.

## 8. Physiological exemplar
A trauma patient with systolic pressure 85 mmHg: a positive FAST scan is an evidence item for intra-abdominal haemorrhage; a clear chest radiograph is an evidence item against a massive haemothorax; a pelvic radiograph showing an open-book fracture is an evidence item for pelvic haemorrhage [S1, high].

## 9. Failure and pathophysiology
Evidence items mislead when two items share one source but are counted as independent (the same cuff reading copied into two notes), when a model output is presented as an observation, when an item's direction is assumed rather than tested, and when items without provenance are used for high-consequence decisions (A13) [authoring judgment]. FAST has limited sensitivity for some injuries such as retroperitoneal bleeding, so a negative FAST is weak evidence against haemorrhage [S1, high].

## 10. Observables and measurement
An item's strength is quantified as a likelihood ratio where a reference standard exists, or graded qualitatively; its quality is assessed by BCSO:0102 [S2, high].

## 11. Temporal behaviour
An item is fixed at its time of observation or generation; its evidential value decays with freshness (BCSO:0110) and can be overturned by new items. [authoring judgment]

## 12. Clinical reasoning use
Question: what supports or weakens this proposition, and how strongly? The error from ignoring the class is reasoning from impressions rather than explicit items, which hides double counting and missing evidence. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an evidence item is an information artifact; it justifies interventions through other classes but is not acted on.

## 14. Non-biological realization
A log entry, sensor reading or test result attached to an incident ticket as support for a root-cause hypothesis. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
An item e with proposition H and direction d updates odds by its likelihood ratio: O(H | e) = O(H) · LR(e), with LR(e) = P(e | H) / P(e | not H); LR > 1 supports H, LR < 1 weakens it. Multiplication of LRs assumes conditional independence, which dependence groups must flag [S2, high].

## 16. Parameters and ranges
- likelihood ratio indicating no evidential value | LR_null | 1 | dimensionless | [S2, high]
- likelihood ratio usually regarded as strong support | LR_strong | 10 or more | dimensionless | [S2, moderate]

## 17. Computational realization
An `EvidenceItem` assertion in RT06 (event-sourced state store) with content, proposition, direction, provenance and dependence group. RT05 (semantic validator) refuses items without a proposition or provenance and keeps hypothesis and evidence as distinct nodes (A10). RT11 (monitor) watches for material new items that trigger P017. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): "material new evidence" reopens the maintained differential, so a new evidence item is a trigger input [S3, high]. The release source basis of P017 names BCSO:0150 and BCSO:0114, so this binding is by role.
- P006 EvidenceSufficient takes evidence sets built from these items; see BCSO:0101. [authoring judgment]

## 19. Executable check
`validate_evidence_item(e)` refuses an item with no proposition, no direction or no provenance; refuses to combine items in the same dependence group as independent; and refuses to label a model output as an observation.

## 20. Falsifier
If an item declared as evidence for H occurs as often when H is false as when it is true in the declared population, it is not evidence for H.

## 21. Competency questions
- Which items support and which weaken this proposition?
- Do any items share a source and so not count twice?
- Which items are model outputs rather than observations?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: the item is represented separately from the hypothesis it bears on.
- A12 Uncertainty explicitness: an item's uncertainty and conflicts are kept, not collapsed.
- A13 Provenance requirement: items used in high-consequence inference carry provenance.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock, thoracic and abdominal trauma chapters (chapter/page not verified); verified 2026-12-18.
- S2: Jaeschke R, Guyatt GH and Sackett DL, 1994, Users' guides to the medical literature III. How to use an article about a diagnostic test. B. What are the results and will they help me in caring for my patients? JAMA 271(9):703 to 707.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P006 and P017.

## 24. Known gaps and limitations
The RC-2.2 core, carried into RC-3.0 has no class for "proposition"; evidence links target Hypothesis BCSO:0113, which is narrower than the definition's "proposition" (an evidence item can bear on a measurement claim or a mapping, not only a hypothesis). There is no release relation for dependence between items, so double counting must be handled by an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
