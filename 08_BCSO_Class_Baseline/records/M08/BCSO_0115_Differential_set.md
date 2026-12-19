---
id: BCSO:0115
label: Differential set
module: M08
parent: Information content entity
constraints: A09, A11, A12
predicates: P017
links:
  - BCSOR:001 BCSO:0113 | has part: the competing hypotheses held in the set
  - BCSOR:001 BCSO:0114 | has part: the mechanism hypotheses held in the set
  - BCSOR:032 BCSO:0104 | has uncertainty: the set carries the unresolved uncertainty among its members
  - BCSOR:018 BCSO:0130 | constrained by: membership is bounded by a declared threshold of plausibility or decision relevance
  - BCSOR:060 BCSO:0196 | recorded in: the maintained differential is written into the clinical record
---
# BCSO:0115 Differential set

## 1. Identity
ID BCSO:0115, label Differential set, module M08 Diagnostic Reasoning, RC-3.0 parent Information content entity.
RC-3.0 definition: "A maintained set of competing hypotheses considered plausible enough to influence testing or action."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a versioned collection of hypotheses with their support and status. It persists while its members change. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the current list of competing hypotheses for one subject at one time, each still plausible enough to change what is tested or done: for a hypotensive trauma patient, haemorrhage (abdomen, chest, pelvis, long bones, external), tension pneumothorax, tamponade, blunt cardiac injury, neurogenic shock.
- Hypothesis BCSO:0113: a single member.
- Diagnosis BCSO:0124: the accepted conclusion. The differential may persist alongside a working diagnosis, with the alternatives held at lower support.
- Posterior belief BCSO:0123: the belief distribution over hypotheses. The differential is the set; the posterior is the weighting over it.
- Diagnostic revision BCSO:0132: the process that changes the set.
- A list of every conceivable cause is not a differential set: members must be plausible enough to influence testing or action.

## 4. Necessary conditions
- At least two competing hypotheses, or one hypothesis plus an explicit "other or unknown" member. A single unchallenged label is a diagnosis, not a differential.
- A subject and time (the set is maintained, so versioned).
- An inclusion criterion tied to influence on testing or action. Remove it and the set becomes an unbounded list.

## 5. Required attributes
- `subject_ref`, `version`, `time`, `members[]` (hypothesis references with support and status), `residual_member` (unlisted causes, with support or UNKNOWN), `inclusion_rule` (test threshold or relevance rule), `exclusions[]` with reason and evidence, `owner`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has part (BCSOR:001) BCSO:0113 Hypothesis and BCSO:0114 Mechanism hypothesis: its members.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the spread of support across members.
- constrained by (BCSOR:018) BCSO:0130 Decision threshold: a hypothesis stays in the set while its probability is above the testing threshold or it could still change action.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation: the differential in the note.
- Incoming: Diagnostic test BCSO:0119 discriminates among its members; Diagnostic question BCSO:0118 and Prior belief BCSO:0122 and Posterior belief BCSO:0123 are constrained by it; Diagnostic revision BCSO:0132 changes it.

## 7. Domain profile bindings
HL7 FHIR R4 Condition resources with `verificationStatus` = differential, grouped under a ClinicalImpression, can carry the members of a differential [S5, high]. Mapping is structural: FHIR has no first-class set object with an inclusion rule or residual member. [authoring judgment]

## 8. Physiological exemplar
For hypotension after trauma, ATLS directs the team to keep haemorrhage and non-haemorrhagic causes (tension pneumothorax, cardiac tamponade, blunt cardiac injury, neurogenic shock) in view and to look for bleeding in chest, abdomen, pelvis, retroperitoneum, long bones and externally [S1, high]. FAST, chest and pelvic radiographs and the response to blood move support among these members within the first minutes.

## 9. Failure and pathophysiology
The differential fails by premature closure (members dropped before they are tested), by never containing the true cause, or by bloat (too many members to direct testing). Premature closure is among the most frequent cognitive contributors to diagnostic error [S2, moderate]. A silent drop, where a member disappears with no recorded reason, is a violation of A11. [authoring judgment]

## 10. Observables and measurement
Observable as a record: the number of active members, the support for each, the residual "other" support, and the time and reason of each exclusion. Support is expressed as probability or ordinal rank on a declared scale [S3, high].

## 11. Temporal behaviour
Generated early, within the first minutes of an encounter, and narrowed over minutes to hours as results return [S4, high]. Reopened by nonresponse, adverse response, a response outside the expected window or material new evidence (P017). Each version is kept, so the trajectory of the differential can be replayed. [authoring judgment]

## 12. Clinical reasoning use
Question: what else could this be, and which test or response would separate the candidates? The error from ignoring the class is treating a hypotensive trauma patient only as bleeding and missing a tension pneumothorax or tamponade that fluid and blood will not fix [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: no drug or procedure acts on a set of hypotheses; testing and treatment attach to its members and to the decision threshold.

## 14. Non-biological realization
An incident-response board listing candidate causes of an outage (bad configuration push, upstream dependency failure, capacity exhaustion), each with its owner, status and evidence, and an explicit "unknown" row. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
D_t = {h_1, ..., h_k, h_other}, with support p_t(h_i) on a declared scale and Σ_i p_t(h_i) + p_t(h_other) = 1 under a probabilistic profile [S3, high]. Inclusion rule: h ∈ D_t iff p_t(h) ≥ θ_test(h) or h could change the chosen action. [authoring judgment]

## 16. Parameters and ranges
- residual unlisted-cause probability | p_other | 0 to 1, never silently 0 | dimensionless | [authoring judgment]
- members required to call it a differential | k_min | 2 including the residual member | count | [authoring judgment]

## 17. Computational realization
A versioned `DifferentialSet` object owned by RT05 (semantic validator). RT11 (monitor) opens a new version when P017 fires; RT11 (monitor) keeps open an obligation to test or explicitly exclude each member; RT06 (event-sourced state store) stores each version so a reviewer can see what was considered and when. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): the release definition says it "reopens the maintained differential"; this class is the object P017 reopens. Its source basis names BCSO:0114, a member type of this set, rather than this class.

## 19. Executable check
`validate_differential(D)` requires at least two members (one may be the residual), a time, and an inclusion rule. It refuses a new version in which a previously active member is absent without a recorded exclusion, reason and evidence (A11), and refuses a residual "other" probability left blank and read as zero (A12).

## 20. Falsifier
If recorded differentials that retained an explicit residual member and required justified exclusions showed no lower rate of missed alternative causes than unstructured notes, in a comparable case set, the claim that the maintained set protects against premature closure would fail.

## 21. Competency questions
- What hypotheses are in the differential now, and which were dropped, when and why?
- Which member would most change the next action if it were true?
- What would reopen the differential?

## 22. Axiom bindings
- A09 Many-to-many manifestation: one presentation has many candidate mechanisms, which is why a set is needed.
- A11 Differential preservation: members remain until excluded, made decision-irrelevant or superseded by explicit reasoning.
- A12 Uncertainty explicitness: residual and unknown support are kept explicit.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, shock chapter (chapter numbers and pages not verified); verified 2026-12-18.
- S2: Graber ML, Franklin N and Gordon R, 2005, Diagnostic error in internal medicine, Archives of Internal Medicine 165(13):1493 to 1499.
- S3: Sox HC, Higgins MC and Owens DK, 2013, Medical Decision Making, 2nd edition, Wiley-Blackwell, ISBN 978-0-470-65866-6, chapter 2 (Differential Diagnosis, from p. 7) and chapter 3 (Probability: Quantifying Uncertainty, from p. 27); verified 2026-12-18.
- S4: Elstein AS, Shulman LS and Sprafka SA, 1978, Medical Problem Solving: An Analysis of Clinical Reasoning, Harvard University Press (chapter/page not verified); verified 2026-12-18.
- S5: HL7 International, FHIR Release 4 (4.0.1), 2019, Condition and ClinicalImpression resources.

## 24. Known gaps and limitations
P017's definition names "the maintained differential" as its object but its release source basis lists BCSO:0150 and BCSO:0114, not this class; the binding here is by the predicate's definition, not its source basis. "Plausible enough" is not quantified by the release definition; profiles must state the inclusion rule. Using BCSOR:018 to a decision threshold is the nearest available relation for an inclusion rule.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
