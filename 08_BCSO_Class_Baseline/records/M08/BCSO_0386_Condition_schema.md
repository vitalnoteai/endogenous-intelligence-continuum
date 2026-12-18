---
id: BCSO:0386
label: Condition schema
module: M08
parent: Information content entity
constraints: A09, A10, A31, A35
predicates: none
links:
  - BCSOR:103 BCSO:0188 | is about: the clinical condition it organizes knowledge of
  - BCSOR:118 BCSO:0084 | has member: enabling conditions (predisposing factors) slot
  - BCSOR:118 BCSO:0116 | has member: the causal mechanism slot
  - BCSOR:118 BCSO:0095 | has member: expected manifestations with their typical time course
  - BCSOR:003 BCSO:0823 | participates in: hypothesis generation, by matching the case to stored schemas
  - BCSOR:003 BCSO:0389 | participates in: pattern-recognition reasoning, which retrieves schemas
---
# BCSO:0386 Condition schema

## 1. Identity
ID BCSO:0386, label Condition schema, module M08 Diagnostic Reasoning, release parent Information content entity (RC-3.0 draft, Tier 2).
Definition: "An information content entity organizing knowledge of a condition as enabling conditions, causal mechanism and expected manifestations with their typical time course."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a structured knowledge representation (in the clinical literature, the "illness script"). In a human it is realized as a memory structure; in a machine as a knowledge-base entry. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: the clinician's schema for haemorrhagic shock (enabling: trauma, anticoagulation, varices; mechanism: blood loss, falling preload, baroreflex compensation; manifestations: tachycardia, narrowed pulse pressure, cool skin, then hypotension and confusion over minutes to hours); a schema for sepsis; a runbook template for a memory-leak failure.
- Case definition BCSO:0384: explicit criteria for classification; a schema is richer, probabilistic and used for recognition and expectation, not classification.
- Causal model BCSO:0117: a formal model with variables and assumptions; a schema is a structured but informal prototype.
- Mechanism BCSO:0116: one slot of the schema.
- Clinical condition BCSO:0188: what the schema is about.
- Internal model (BCSO:0671, Tier 1): a general predictive representation in an agent; a condition schema is a domain-specific knowledge structure about one condition.

## 4. Necessary conditions
- A named condition.
- Enabling conditions, mechanism and manifestations, each present as slots (possibly partly filled).
- A typical time course for the manifestations. Without the slots it is a list of facts, not a schema.

## 5. Required attributes
- `condition_ref`, `enabling_conditions[]` with weights, `mechanism_ref`, `manifestations[]` each with typical frequency and timing (onset, peak), `atypical_variants[]` (older age, beta-blockade, immunosuppression), `discriminating_features` against rival schemas, `source` and `version` (A35), `owner` (individual clinician, knowledge base).

## 6. Connections
- is_a Information content entity (release parent).
- is about (BCSOR:103) BCSO:0188 Clinical condition.
- has member (BCSOR:118) BCSO:0084 Predisposing factor (enabling conditions).
- has member (BCSOR:118) BCSO:0116 Mechanism.
- has member (BCSOR:118) BCSO:0095 Manifestation.
- participates in (BCSOR:003) BCSO:0823 Hypothesis generation.
- participates in (BCSOR:003) BCSO:0389 Diagnostic reasoning mode (pattern recognition).

## 7. Domain profile bindings
Not warranted: condition schemas are cognitive or knowledge-base structures with no terminology code; their slot fillers may be coded individually.

## 8. Physiological exemplar
Haemorrhagic shock schema. Enabling conditions: penetrating or blunt trauma, anticoagulant use, gastrointestinal bleeding sources. Mechanism: loss of circulating volume reduces venous return and stroke volume; the baroreflex raises heart rate and vascular tone to hold pressure. Manifestations by stage: in ATLS classes, tachycardia and narrowed pulse pressure appear before hypotension, which is a late sign of large losses (class III, roughly 30 to 40 percent of blood volume) [S1, high]. The schema includes atypical variants: beta-blocked or older patients may not become tachycardic. [authoring judgment] Illness-script theory holds that experts organize knowledge in this enabling-fault-consequence form [S2, high] [S3, moderate].

## 9. Failure and pathophysiology
Schemas fail by being incomplete (no atypical variant, so the beta-blocked bleeder is not recognized), by being wrong (an outdated mechanism), or by fitting too readily (a good match to a common schema closes the search early). Novices hold thin schemas; experts hold rich ones with variants [S3, moderate]. ATLS class boundaries are themselves an idealization, and observational trauma data show heart rate and blood pressure do not change in the neat stepwise pattern the classes suggest [S4, moderate].

## 10. Observables and measurement
In humans, measured indirectly by script concordance tests and think-aloud studies [S2, high]. In machines, the schema is inspectable: slot completeness, source, version, and validation of expected manifestations against case data. [authoring judgment]

## 11. Temporal behaviour
The schema encodes a time course for its manifestations (minutes for haemorrhage, hours for sepsis, months for hypothyroidism). The schema itself changes slowly with experience and literature and must be versioned. [authoring judgment]

## 12. Clinical reasoning use
Question: what does this condition usually look like, in whom, and how does it unfold? It supports fast recognition, generates expectations that can be tested ("if this is haemorrhage, the lactate should be up and the pulse pressure narrow"), and flags mismatches as atypical or as a different condition [S2, high]. The error from ignoring it is reasoning from isolated findings without an expected pattern.

## 13. Intervention and pharmacological evidence
The schema carries drug effects as modifiers of the expected manifestations: chronic metoprolol removes the tachycardia slot from the haemorrhage pattern [Evidence: mechanistic] [authoring judgment]. Teaching with illness scripts is common in medical education; evidence that it reduces diagnostic error is limited [Evidence: expert consensus] [S2, moderate].

## 14. Non-biological realization
A fault signature or runbook template in an operations knowledge base: preconditions (recent deploy, load spike), root cause (connection pool exhaustion), symptoms with timing (latency rise, then 5xx errors). Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A schema S_c = (E_c, M_c, {(m_j, P(m_j | c), τ_j)}) with enabling conditions E_c and their prior weights, mechanism M_c, and manifestations m_j with conditional probabilities and expected onset times τ_j. Match score for a case x at time t: log P(c | E) + Σ_j log P(x_j(t) | c, τ_j), compared across schemas. [authoring judgment]

## 16. Parameters and ranges
- ATLS class III estimated blood loss | EBL_III | 30 to 40 | percent of blood volume | [S1, high]

## 17. Computational realization
A `ConditionSchema` record in RT03 (ontology and profile resolver), versioned and sourced. RT07 (reasoning engine) matches case data against schemas to propose hypotheses and computes expected next findings; RT11 (monitor) flags mismatches between expected and observed time course as triggers for reassessment. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0386 in its source basis; schemas feed predicates only through the hypotheses and expectations they generate.

## 19. Executable check
`validate_schema(s)` requires a condition, at least one entry in each slot, timing for each manifestation and a source. It refuses a schema with no mechanism slot, refuses a manifestation without a time course, and refuses use of a schema version marked superseded.

## 20. Falsifier
If experts' diagnostic accuracy and recall were no better organized by enabling conditions, fault and consequences than by unstructured lists of findings, the schema structure would not describe how condition knowledge is held and used.

## 21. Competency questions
- What manifestations and time course does the schema for this condition predict?
- Which atypical variant applies to this patient (age, drugs)?
- Where does this case depart from the schema, and what does that suggest?

## 22. Axiom bindings
- A09 Many-to-many manifestation: schemas share manifestations; discrimination needs the full pattern.
- A10 Mechanism/evidence distinction: the mechanism slot is separate from the manifestation evidence.
- A31 Boundary-condition obligation: atypical variants state where the typical pattern fails.
- A35 Version provenance: schema versions are recoverable.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons; shock chapter, classes of haemorrhage; edition and page to confirm.
- S2: Charlin B, Boshuizen HPA, Custers EJ and Feltovich PJ, 2007, Scripts and clinical reasoning, Medical Education 41(12):1178 to 1184.
- S3: Schmidt HG, Norman GR and Boshuizen HPA, 1990, A cognitive perspective on medical expertise: theory and implications, Academic Medicine 65(10):611 to 621.
- S4: Mutschler M et al., 2013, A critical reappraisal of the ATLS classification of hypovolaemic shock: does it really reflect clinical reality?, Resuscitation 84(3):309 to 313; details to confirm.

## 24. Known gaps and limitations
Release finding: the class merges a cognitive structure (a clinician's illness script) with an explicit knowledge-base artifact; the parent Information content entity fits the second better. Feltovich and Barrows (1984), named in the release row as the origin of illness scripts, is a book chapter whose page range was not confirmed and is not cited here. No relation for "has slot"; has member BCSOR:118 is used for slots.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
