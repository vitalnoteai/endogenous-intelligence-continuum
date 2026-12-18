---
id: BCSO:0079
label: Failure mode
module: M06
parent: Information content entity
constraints: A09, A30, A57
predicates: none
links:
  - BCSOR:059 BCSO:0180 | governed by: a failure mode is defined against the requirement it fails to satisfy
  - BCSOR:028 BCSO:0095 | manifests as: each failure mode has its observable effects
  - BCSOR:037 BCSO:0126 | has severity: failure modes are ranked by severity of effect
---
# BCSO:0079 Failure mode

## 1. Identity
ID BCSO:0079, label Failure mode, module M06 Dysfunction & Pathology, frozen parent Information content entity.
Frozen definition: "A defined manner in which a component, process, interface, or system can fail to satisfy a requirement or function."
Development record. RC-2.2 frozen definition controls.

## 2. Ontological category
An information artifact: a description of a way something can fail, held in an FMEA, a hazard log or a clinical differential. Parent Information content entity fits, and it means the class is a type of failing, not an occurrence of failure. [authoring judgment]

## 3. Scope and distinctions
An instance names the item (component, process, interface or system), the requirement or function it fails, and the manner of failing (no output, low output, wrong output, late output, unwanted output). "Tension pneumothorax obstructing venous return" and "infusion pump free-flow" are instances.
- Dysfunction BCSO:0078: an actual state of impairment. A failure mode can be listed for a system that has never failed.
- Failure mechanism BCSO:0082: the causal process that produces the mode. "Obstructive low output" is the mode; raised intrathoracic pressure collapsing the vena cava is the mechanism.
- Hazard BCSO:0288: a source of harm. A failure mode becomes a hazard only when its effect can cause harm.
- Subclasses Latent failure BCSO:0087, Acute failure BCSO:0088, Chronic failure BCSO:0089 and Common-cause failure BCSO:0092 qualify the mode by visibility, onset, persistence or shared cause.

## 4. Necessary conditions
- A named item that can fail.
- A named requirement or function it fails to satisfy.
- A stated manner of failure that can be told apart from other manners.

## 5. Required attributes
- `item_ref`, `requirement_ref` or `function_ref`, `manner` (loss, degradation, wrong value, timing, spurious), `effects[]`, `severity`, `detection_method`, `mechanisms[]`, `version` and provenance.

## 6. Connections
- is_a Information content entity (frozen parent, upper level).
- governed by (BCSOR:059) BCSO:0180 Requirement: a mode is defined only against a requirement, for example "deliver oxygen at least equal to demand".
- manifests as (BCSOR:028) BCSO:0095 Manifestation: the effects by which the mode is recognized.
- has severity (BCSOR:037) BCSO:0126 Severity: FMEA severity ranking, or clinical severity of the effect.
- Incoming: Failure mechanism BCSO:0082 causes it; the four failure-mode subclasses specialize it.

## 7. Domain profile bindings
In an engineering safety profile the class aligns with "failure mode" in IEC 60812 (FMEA and FMECA) [S1, high]. In clinical profiles there is no clean single code. [authoring judgment]

## 8. Physiological exemplar
The shock classes are failure modes of the circulation against the requirement of adequate oxygen delivery: hypovolaemic (haemorrhage), cardiogenic, obstructive (tension pneumothorax, tamponade) and distributive [S2, high]. In a trauma patient the hypotensive differential is a list of failure modes to discriminate [S3, high].

## 9. Failure and pathophysiology
Reasoning failures: an incomplete list of modes (anchoring on haemorrhage and missing tension pneumothorax or tamponade) [S3, high]; treating one manifestation as identifying one mode, when hypotension arises from several (A09) [authoring judgment].

## 10. Observables and measurement
A failure mode is not measured directly. It is recognized by its effects and discriminated by tests: focused ultrasound for pericardial fluid or pneumothorax, response to a fluid bolus, jugular venous distension [S3, high].

## 11. Temporal behaviour
Not warranted: a failure mode is an atemporal description; onset and persistence belong to its subclasses.

## 12. Clinical reasoning use
Question: in what ways can this system be failing, and which mode fits the evidence? Ignoring it narrows the differential too early and misdirects treatment, such as giving fluids for obstructive shock [S3, high].

## 13. Intervention and pharmacological evidence
Not warranted: an information artifact describing a way of failing is not itself a target of drug therapy.

## 14. Non-biological realization
An FMEA row for a ventilator: "loss of supply gas pressure; effect, no ventilation; detection, low-pressure alarm" [S1, high]. Mapping kind: identity/reuse with IEC 60812 usage; TM0 for any physiological transfer. [authoring judgment]

## 15. Mathematical representation
A tuple FM = (item, requirement, manner, effects, severity, detectability). Failure of item i under mode m at time t: requirement predicate Req_i(x_i(t)) = FALSE with the deviation pattern matching manner m.

## 16. Parameters and ranges
- FMEA severity, occurrence and detection rating scale | S, O, D | 1 to 10 each, common practice (scale in IEC 60812 not verified) | ordinal | [authoring judgment]

## 17. Computational realization
A `FailureMode` catalogue entry, versioned, loaded by RT05 as part of the domain profile; RT07 (differential and inference engine) uses the catalogue to keep competing modes representable until excluded (A11). Each entry declares at least one observable effect so it can be discriminated. [authoring judgment]

## 18. Predicate roles
No frozen predicate names Failure mode. Entries feed UncontainedCriticalFailure in P001 Viable when a mode with critical severity is active [S4, high]. [authoring judgment]

## 19. Executable check
A validator refuses a failure-mode entry with no requirement or function reference, refuses one with no observable effect or detection method, and refuses an entry whose manner duplicates another for the same item and requirement.

## 20. Falsifier
If a system fails a declared requirement in a way that no catalogued mode for that item describes, and the miss is not a coding error, the catalogue is incomplete and its claim of coverage is wrong.

## 21. Competency questions
- In which defined ways can this item fail this requirement?
- Which modes remain consistent with the current evidence?
- Which mode has the most severe effect if missed?

## 22. Axiom bindings
- A09 Many-to-many manifestation: one effect can arise from several modes, and one mode from several mechanisms.
- A30 Counterexample obligation: a failure-mode catalogue must state what failure it would not cover.
- A57 Hazard primacy: high-consequence deployments must identify material failure modes and their hazards before optimization.

## 23. Source register
- S1: IEC 60812:2018, Failure modes and effects analysis (FMEA and FMECA), edition 3.0, International Electrotechnical Commission, 2018 (clause not verified); verified 2026-12-18.
- S2: Vincent JL and De Backer D, 2013, Circulatory shock, New England Journal of Medicine 369(18).
- S3: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; shock chapter (chapter/page not verified); verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P001.

## 24. Known gaps and limitations
Frozen-core finding: the parent Information content entity makes Failure mode a description, but its subclasses Latent failure BCSO:0087, Acute failure BCSO:0088, Chronic failure BCSO:0089 and Common-cause failure BCSO:0092 are defined as failure conditions or states ("failure condition present", "persistent failure state"), which are not information entities. The hierarchy mixes type-of-failure descriptions with failure occurrences. The governed by (BCSOR:059) link stretches a governance relation to mean "defined against a requirement"; a relation "fails to satisfy" would be cleaner. The 1 to 10 rating scale is common FMEA practice and varies by organization.
Source check 2026-12-18: the 1 to 10 severity, occurrence and detection scale could not be traced to a clause of IEC 60812:2018, so its field 16 basis was changed from [S1, moderate] to authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
