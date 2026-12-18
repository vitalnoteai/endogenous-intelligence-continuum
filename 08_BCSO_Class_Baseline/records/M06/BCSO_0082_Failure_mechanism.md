---
id: BCSO:0082
label: Failure mechanism
module: M06
parent: Mechanism
constraints: A09, A10, A14
predicates: none
links:
  - BCSOR:024 BCSO:0079 | causes: a failure mechanism generates the failure mode it explains, under a declared mechanism model
  - BCSOR:024 BCSO:0078 | causes: a failure mechanism generates a dysfunctional state, under a declared mechanism model
  - BCSOR:028 BCSO:0095 | manifests as: a mechanism shows itself only through manifestations
---
# BCSO:0082 Failure mechanism

## 1. Identity
ID BCSO:0082, label Failure mechanism, module M06 Dysfunction & Pathology, RC-3.0 parent Mechanism.
RC-3.0 definition: "The causal structure or pattern that explains how a failure mode or dysfunctional state is generated, as distinct from an occurring process that produces it."
Development record. RC-3.0 definition controls.

## 2. Ontological category
A mechanism: the causal structure or pattern that explains how a failure is generated, which the parent Mechanism BCSO:0116 (upper level "Process or relational structure") allows. Parent fits. RC-3.0 sets the class apart from the occurring process, so even where the explanatory pattern is process-shaped the unfolding occurrence belongs to Pathological process BCSO:0081, not here. A claim that a given mechanism is operating is a Mechanism hypothesis BCSO:0114, kept separate (A10). [authoring judgment]

## 3. Scope and distinctions
An instance names a causal organization and the failure mode or dysfunctional state it generates. Raised intrathoracic pressure compressing the venae cavae and reducing venous return generates obstructive shock in tension pneumothorax; loss of circulating volume reducing preload generates hypovolaemic low output.
- Failure mode BCSO:0079: the manner of failing, described. The mechanism is the causal account of how that manner comes about. One mode can have several mechanisms (A09).
- Pathological process BCSO:0081: an occurring process producing dysfunction. A failure mechanism is the causal pattern, which may be a standing structure (a stenosis) rather than a process.
- Etiologic factor BCSO:0083: what initiates. The mechanism is how the failure unfolds once initiated.
- Compensatory mechanism BCSO:0066: also a mechanism, but it preserves function.

## 4. Necessary conditions
- A named causal structure or pattern, which may be a standing arrangement rather than a process.
- A named failure mode or dysfunctional state whose generation it explains.
- A declared mechanism model linking the two (A14).

## 5. Required attributes
- `mechanism_type` (process or structure), `generates_ref` (failure mode or dysfunction), `causal_model_ref`, `scale` (A53), `hypothesis_ref` with evidence status, `manifestations[]`.

## 6. Connections
- is_a Mechanism (release parent, BCSO:0116 in M08).
- causes (BCSOR:024) BCSO:0079 Failure mode: for example preload loss generates the hypovolaemic low-output mode.
- causes (BCSOR:024) BCSO:0078 Dysfunction: the actual impaired oxygen delivery in this patient.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: flat neck veins and response to fluid in hypovolaemia, distended neck veins in obstruction.

## 7. Domain profile bindings
Not warranted: failure mechanisms are domain-specific causal accounts, without a general external code to align with.

## 8. Physiological exemplar
Hypovolaemia reduces venous return and preload, and by the Frank-Starling relation stroke volume falls; cardiac output falls despite tachycardia [S1, high]. In tension pneumothorax, the mechanism is impaired venous return from raised intrathoracic pressure, which produces hypotension with distended neck veins [S2, high].

## 9. Failure and pathophysiology
Reasoning failures: inferring the mechanism from one manifestation when several mechanisms produce it (hypotension from hypovolaemia, obstruction, pump failure or vasodilation) [S3, high]; treating the mechanism hypothesis as proven and closing the differential (A10, A11) [authoring judgment].

## 10. Observables and measurement
Mechanisms are not observed directly. They are discriminated by tests that predict differently across mechanisms: response to a fluid challenge, point-of-care ultrasound of the heart, pericardium and pleura, central venous pressure trend [S3, high].

## 11. Temporal behaviour
Process mechanisms act on their own time scales (seconds for obstruction of venous return, minutes for hypovolaemia); structural mechanisms persist until repaired. [authoring judgment]

## 12. Clinical reasoning use
Question: how is this failure being produced? The mechanism selects the treatment: decompression for tension pneumothorax, volume and haemorrhage control for hypovolaemia, inotropy for pump failure [S2, high]. Ignoring it leads to treatment matched only to the manifestation.

## 13. Intervention and pharmacological evidence
Mechanism-matched treatment: needle or finger decompression for tension pneumothorax, haemorrhage control and blood products for haemorrhagic hypovolaemia [Evidence: guideline] [S2, high].

## 14. Non-biological realization
Fatigue crack growth producing structural failure of a pressure vessel; or a race condition producing intermittent wrong output. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A causal model M = (V, F, U) in which the failure indicator Y_fail = f(parents) and the mechanism is the subset of structural equations along the paths that make Y_fail TRUE. Generation means intervention do(mechanism inactive) changes Y_fail.

## 16. Parameters and ranges
Not warranted: mechanism parameters belong to the specific causal model of each mechanism, declared per profile.

## 17. Computational realization
A `FailureMechanism` node in the causal model, referenced by mechanism hypotheses in RT07. RT08 (intervention planner) uses it for P018 MechanismMatched checks; RT05 refuses a "causes" link from it without a declared model. [authoring judgment]

## 18. Predicate roles
No release predicate names Failure mechanism. It is the mechanism that P018 MechanismMatched asks an intervention to target [S4, high]. [authoring judgment]

## 19. Executable check
A validator refuses a failure mechanism with no generated failure mode or dysfunction, refuses a causal link from it with no causal model reference, and refuses a mechanism marked established with an empty evidence set.

## 20. Falsifier
If blocking the declared mechanism (for example decompressing a suspected tension pneumothorax) leaves the failure mode unchanged when the intervention was adequately delivered, the mechanism was not generating it.

## 21. Competency questions
- Which mechanisms could generate this failure mode, and which does the evidence favour?
- Which intervention targets the leading mechanism?
- What test would discriminate between the remaining mechanisms?

## 22. Axiom bindings
- A09 Many-to-many manifestation: one manifestation arises from several mechanisms.
- A10 Mechanism/evidence distinction: the mechanism and the evidence for it are separate objects.
- A14 Causal-claim burden: "causes" links need a declared causal model.

## 23. Source register
- S1: Hall JE and Hall ME, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, published June 2020, ISBN 978-0-323-59712-8, chapter 20, Cardiac Output, Venous Return, and Their Regulation (page not verified); verified 2026-12-18.
- S2: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; thoracic trauma and shock chapters (chapter/page not verified); verified 2026-12-18.
- S3: Vincent JL and De Backer D, 2013, Circulatory shock, New England Journal of Medicine 369(18).
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P018.

## 24. Known gaps and limitations
Failure mechanism (M06) and Mechanism hypothesis BCSO:0114 (M08) still need an explicit link type ("hypothesizes") that the relation set does not provide; the causes relation is used here under a declared model. RC-3.0 C082 rewrote this definition as the explanatory structure and Pathological process BCSO:0081 as the occurrence, so that boundary is now stated in the release rather than left to this record.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
