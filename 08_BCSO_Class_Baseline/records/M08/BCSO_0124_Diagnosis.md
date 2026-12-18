---
id: BCSO:0124
label: Diagnosis
module: M08
parent: Information content entity
constraints: A02, A03, A10, A12, A13, A26
predicates: P006
links:
  - BCSOR:036 BCSO:0078 | diagnoses: the diagnosis classifies a dysfunction of the system
  - BCSOR:040 BCSO:0101 | justified by: the evidence set that supports the conclusion
  - BCSOR:032 BCSO:0125 | has uncertainty: the diagnostic confidence attached to the conclusion
  - BCSOR:037 BCSO:0126 | has severity: the severity graded for the diagnosed condition
  - BCSOR:038 BCSO:0128 | has prognosis: the prognosis that follows from the diagnosed condition
  - BCSOR:031 BCSO:0109 | has provenance: who concluded it, when, and on what basis
  - BCSOR:060 BCSO:0196 | recorded in: the diagnosis is documented in the clinical record
  - BCSOR:061 BCSO:0198 | supports code: the documented diagnosis supports a coding assertion
---
# BCSO:0124 Diagnosis

## 1. Identity
ID BCSO:0124, label Diagnosis, module M08 Diagnostic Reasoning, RC-3.0 parent Information content entity.
RC-3.0 definition: "A justified classification or mechanism-level conclusion about a system condition at a specified time and context."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a conclusion, not the condition. It is about a dysfunction or clinical condition but is not identical to it (A03). Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is an accepted conclusion with its justification, time and context: "haemorrhagic shock from splenic laceration, 14:20, emergency department, based on positive FAST, transient response to blood and CT after stabilization".
- Hypothesis BCSO:0113: a candidate proposition. A diagnosis is a hypothesis that has passed an explicit acceptance step with justification.
- Clinical condition BCSO:0188 and Dysfunction BCSO:0078: the state of the patient. The diagnosis can be wrong; the condition is what it is.
- Diagnostic confidence BCSO:0125: the support attached to the diagnosis.
- Coding assertion BCSO:0198: an administrative code derived from documentation; it supports billing and statistics and may lose clinical nuance.
- Working diagnosis versus final diagnosis are statuses of the same class, distinguished by confidence and acceptance step.

## 4. Necessary conditions
- A classification or mechanism-level content about a system condition.
- A justification: linked evidence and reasoning. A label with no justification is a hypothesis, not a diagnosis.
- A specified time and context (A02, A01).

## 5. Required attributes
- `subject_ref`, `content` (classification code or mechanism description), `level` (classification | mechanism), `evidence_set_ref`, `confidence` on a declared scale, `status` (working | confirmed | refuted | superseded), `time_of_validity`, `context`, `asserted_by`, `asserted_at`, `differential_ref` (alternatives still held), `severity_ref`, `stage_ref` where relevant.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- diagnoses (BCSOR:036) BCSO:0078 Dysfunction.
- justified by (BCSOR:040) BCSO:0101 Evidence set.
- has uncertainty (BCSOR:032) BCSO:0125 Diagnostic confidence.
- has severity (BCSOR:037) BCSO:0126 Severity, and has prognosis (BCSOR:038) BCSO:0128 Prognosis: these attach to the diagnosed condition; the diagnosis carries them.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation.
- supports code (BCSOR:061) BCSO:0198 Coding assertion.
- Incoming: Diagnostic result BCSO:0120 is evidence for it; Diagnostic revision BCSO:0132 updates belief in it.

## 7. Domain profile bindings
HL7 FHIR R4 Condition with `verificationStatus` (provisional, differential, confirmed, refuted, entered-in-error) and `clinicalStatus` carries a diagnosis with status, onset and evidence references [S5, high]. Classification content binds to ICD-10 or SNOMED CT codes in the clinical profile; mapping is structural, and the code alone does not carry the justification this class requires. [authoring judgment]

## 8. Physiological exemplar
In the emergency department, "haemorrhagic shock" is concluded from a bleeding source (positive FAST, pelvic fracture, external loss) plus signs of inadequate perfusion and response pattern to blood; the class of haemorrhage is graded from physiology and base deficit [S1, high] [S4, moderate]. A mechanism-level diagnosis names the source, for example splenic laceration with intraperitoneal bleeding, which determines the treatment (operation or angioembolization) [S1, high].

## 9. Failure and pathophysiology
Diagnoses fail by being wrong, late or missed. Premature closure and anchoring are frequent cognitive contributors, and system factors (poor communication, unavailable results) often combine with them [S2, moderate]. In trauma, the classic missed diagnosis is a second bleeding source or a non-haemorrhagic cause of shock hidden behind an obvious injury [S1, high].

## 10. Observables and measurement
A diagnosis is observed as a record: its content, status, confidence and evidence. Diagnostic accuracy at system level is measured by comparison with a later reference standard (operative findings, imaging, autopsy) and by rates of revision [S2, moderate].

## 11. Temporal behaviour
A diagnosis is valid at a specified time: "hypovolaemic shock, compensated" at 14:00 may be "decompensated" at 14:30. Working diagnoses in trauma are made within minutes and refined over hours as imaging and operative findings arrive [S1, high].

## 12. Clinical reasoning use
Question: what is wrong, at what level of explanation, how sure are we, and on what basis? The error from ignoring the class is treating a working label as settled and stopping the search, or acting on a coded diagnosis that lost its context [S2, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: interventions act on the diagnosed condition and mechanism, not on the diagnosis itself; intervention evidence belongs to those records.

## 14. Non-biological realization
A root-cause determination in a post-incident review ("outage caused by expired TLS certificate on the load balancer"), with evidence, confidence and the time it was concluded. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A diagnosis is d = (c, t, ctx, E, s, σ): content c, time t, context ctx, evidence set E, status s and confidence σ. Under a probabilistic profile, acceptance requires P(c | E, M) ≥ θ_accept, or c being the option that crosses the decision threshold, with the rule declared [S3, high]. [authoring judgment]

## 16. Parameters and ranges
Not warranted: a diagnosis has no characteristic numeric range; numeric acceptance thresholds belong to Decision threshold BCSO:0130 and confidence values to BCSO:0125.

## 17. Computational realization
A `Diagnosis` object with content, status, time, context, evidence set, confidence and authorship. RT05 evaluates P006 EvidenceSufficient on its evidence set before a consequence-bearing use; RT06 (event-sourced state store) holds it as authoritative only after the required review (A25 through RT09); RT06 records every status change. [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient(E, Use, Profile): a diagnosis used to justify action is a `Use`, and its evidence set must satisfy the profile's freshness, scope, provenance and uncertainty policy before it can be relied on. P006 names Evidence set BCSO:0101, not this class; the binding records that a diagnosis consumes P006.

## 19. Executable check
`validate_diagnosis(d)` requires content, a time, a context, an evidence set and a confidence on a declared scale. It refuses a diagnosis with no linked evidence, refuses one without a time of validity (A02), and refuses a status of confirmed when P006 returns FALSE or UNKNOWN for the declared use.

## 20. Falsifier
If diagnoses recorded with explicit evidence links, confidence and time were revised or found wrong at the same rate as unstructured diagnostic labels, in a comparable case set, the claim that justification is a useful required part of the class would fail.

## 21. Competency questions
- What is the current diagnosis, at what level, and since when?
- Which evidence justifies it, and is that evidence sufficient for the intended use?
- Which alternatives are still held, and what would revise the diagnosis?

## 22. Axiom bindings
- A02 State-time binding: a diagnosis is about a condition at a specified time.
- A03 Observation-state separation: the diagnosis is not the condition.
- A10 Mechanism/evidence distinction: the conclusion and its evidence are separate objects.
- A12 Uncertainty explicitness: confidence is explicit, and a working diagnosis is not presented as confirmed.
- A13 Provenance requirement: author, time and evidence are recorded.
- A26 Audit reconstructability: the path to the diagnosis can be reconstructed.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, shock and abdominal trauma chapters (chapter numbers and pages not verified); verified 2026-12-18.
- S2: Graber ML, Franklin N and Gordon R, 2005, Diagnostic error in internal medicine, Archives of Internal Medicine 165(13):1493 to 1499.
- S3: Pauker SG and Kassirer JP, 1980, The threshold approach to clinical decision making, New England Journal of Medicine 302(20):1109 to 1117.
- S4: Mutschler M et al., 2013, Renaissance of base deficit for the initial assessment of trauma patients: a base deficit-based classification for hypovolemic shock developed on data from 16,305 patients derived from the TraumaRegister DGU, Critical Care 17(2):R42.
- S5: HL7 International, FHIR Release 4 (4.0.1), 2019, Condition resource.

## 24. Known gaps and limitations
RC-3.0 C085 repaired the broken hyphenation ("mechanism- level"), so the definition quoted here reads "mechanism-level"; no other wording changed. BCSOR:037 has severity and BCSOR:038 has prognosis are defined from a "state, mechanism, or condition"; a diagnosis is an information entity about the condition, so these links are an approximation and might better sit on Clinical condition BCSO:0188. P006 is bound by role, not because its source basis names this class.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
