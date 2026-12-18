---
id: BCSO:0384
label: Case definition
module: M08
parent: Information content entity
constraints: A27, A31, A34, A35, A45
predicates: none
links:
  - BCSOR:103 BCSO:0188 | is about: the clinical condition whose cases it classifies
  - BCSOR:118 BCSO:0476 | has member: the explicit criteria and their positivity cut-offs
  - BCSOR:066 BCSO:0213 | has boundary condition: the declared purpose (care, surveillance or research) and population
  - BCSOR:101 BCSO:0822 | derived from: a consensus or guideline development process
  - BCSOR:003 BCSO:0801 | participates in: surveillance counts cases by a fixed definition
  - BCSOR:068 BCSO:0209 | valid in domain profile: the profile in which its use has been validated
---
# BCSO:0384 Case definition

## 1. Identity
ID BCSO:0384, label Case definition, module M08 Diagnostic Reasoning, release parent Information content entity (RC-3.0 draft, Tier 2).
Definition: "An information content entity stating explicit criteria by which an entity is classified as a case of a condition for a declared purpose such as care, surveillance or research."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity (a classification specification), versioned and purpose-bound. It is not the condition and not a diagnosis of an individual. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: Sepsis-3 (suspected infection with an acute rise in SOFA score of 2 points or more); the Sepsis-3 septic shock criteria; the CDC Adult Sepsis Event surveillance definition; the 1991 SIRS-based sepsis definition; a trial's eligibility definition of haemorrhagic shock.
- Clinical condition BCSO:0188: what the definition is about.
- Diagnosis BCSO:0124: a justified conclusion about one case at a time; it may use a case definition but can depart from it on clinical judgement.
- Reference standard (BCSO:0477, Tier 2): a method accepted as best available for establishing the target condition; a case definition may serve as one, but many reference standards are procedures (histology, angiography), not criteria lists.
- Positivity criterion (BCSO:0476, Tier 2): one cut-off; a case definition combines several.
- Guideline BCSO:0822: a set of recommendations; the case definition is a classification, not a recommendation.
- Condition schema BCSO:0386: an experiential knowledge structure used in reasoning; a case definition is explicit and reproducible.

## 4. Necessary conditions
- A named condition.
- Explicit, checkable criteria (not "clinician judgement" alone).
- A declared purpose. Without the purpose, the trade-off between sensitivity and specificity built into the criteria has no referent.

## 5. Required attributes
- `name`, `version` and date (A35), `condition_ref`, `purpose` (care, surveillance, research, eligibility), `criteria[]` each with variable, unit, threshold and time window, `combination_logic`, `population_scope` (A45), `issuing_body`, `superseded_by`.

## 6. Connections
- is_a Information content entity (release parent).
- is about (BCSOR:103) BCSO:0188 Clinical condition.
- has member (BCSOR:118) BCSO:0476 Positivity criterion.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: purpose and population.
- derived from (BCSOR:101) BCSO:0822 Guideline: consensus process.
- participates in (BCSOR:003) BCSO:0801 Surveillance.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile.

## 7. Domain profile bindings
Not warranted: case definitions are versioned documents identified by issuing body and version, not by a terminology code; the condition they classify may carry a SNOMED CT or ICD code.

## 8. Physiological exemplar
Sepsis-3 defines sepsis as life-threatening organ dysfunction caused by a dysregulated host response to infection, operationalised as an acute change in total SOFA score of 2 points or more consequent to infection; septic shock is identified by a vasopressor requirement to maintain MAP of 65 mmHg or more and serum lactate above 2 mmol/L despite adequate volume resuscitation, a group with hospital mortality above 40 percent [S1, high] [S2, high]. It replaced the 1991 definition based on two or more SIRS criteria with suspected infection [S3, high]. For surveillance, the CDC Adult Sepsis Event uses clinical data (blood culture, sustained antimicrobials, organ dysfunction) and gave more stable trends than claims-based coding [S4, moderate].

## 9. Failure and pathophysiology
Case definitions fail when used outside their purpose: a surveillance definition built for reproducibility misses atypical cases at the bedside; a research definition built for specificity excludes early cases; changing the definition changes incidence and mortality without any change in disease (Sepsis-3 versus SIRS-based criteria classify different populations) [S2, high] [S4, moderate]. Applying a definition derived in high-income ICU populations to other settings is a transport problem. [authoring judgment]

## 10. Observables and measurement
The criteria's variables (SOFA components, lactate in mmol/L, vasopressor use, MAP in mmHg). The definition itself is evaluated by inter-rater reliability, predictive validity for outcomes (for example AUROC for in-hospital mortality) and stability over time [S2, high].

## 11. Temporal behaviour
Each criterion carries a time window (for example organ dysfunction within a window around suspected infection in surveillance definitions) [S4, moderate]. Definitions are revised every decade or so and must be versioned; trend analyses across a revision are invalid without bridging. [authoring judgment]

## 12. Clinical reasoning use
Question: does this case meet the criteria for this condition, for this purpose? It makes classification reproducible across clinicians, sites and studies. The error from ignoring it is to compare incidence or outcomes across definitions as if they were one condition, or to withhold care because a case falls short of a research definition. [authoring judgment]

## 13. Intervention and pharmacological evidence
The case definition determines who enters trials and so to whom trial evidence transports. Septic shock management recommendations (noradrenaline first-line, MAP target 65 mmHg) are written for patients meeting the guideline's case definition [Evidence: guideline] [S5, high].

## 14. Non-biological realization
A label specification for a failure class ("an outage is any interval of 5 minutes or more with error rate above 5 percent in region X"), executable over logs, with different versions for paging (sensitive) and for SLA reporting (specific). Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A case definition is a Boolean or scored predicate CD_v(x, t) over a feature vector x within time window W, with version v and purpose π: for Sepsis-3, CD(x) = suspected_infection(x) ∧ ΔSOFA(x) ≥ 2 [S1, high]. Two definitions are compared by the agreement table of their classifications on the same records. [authoring judgment]

## 16. Parameters and ranges
- Sepsis-3 organ dysfunction threshold | dSOFA_min | 2 | SOFA points | [S1, high]
- Sepsis-3 septic shock MAP target | MAP_target | 65 | mmHg | [S1, high]
- Sepsis-3 septic shock lactate threshold | Lac_SS | above 2 | mmol/L | [S1, high]
- Sepsis-3 septic shock hospital mortality | m_SS | above 0.40 | proportion | [S2, high]

## 17. Computational realization
A versioned `CaseDefinition` object in RT03 (ontology and profile resolver) with executable criteria. RT07 (reasoning engine) evaluates it over case records in RT06 and returns met, not met or indeterminate (missing data), never "not met" on missing data; RT05 (semantic validator) refuses use of a definition whose purpose does not match the caller's. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0384 in its source basis; case definitions are evaluated as rules, not passed to the state predicates.

## 19. Executable check
`validate_case_definition(cd)` requires name, version, purpose, criteria with units and time windows, and combination logic. It refuses a criterion without a unit or window, refuses evaluation that returns "not met" when a required variable is missing, and refuses trend comparisons across versions without a declared bridge.

## 20. Falsifier
If replacing an explicit case definition with unstructured clinician labelling gave the same inter-site agreement and the same predictive validity, explicit criteria would add no reproducibility and the class would have no function beyond Diagnosis.

## 21. Competency questions
- Does this case meet Sepsis-3 (version, date), and on which criteria?
- Which definition and purpose underlie this incidence figure?
- What changes in classification if the definition version changes?

## 22. Axiom bindings
- A27 External reuse: published definitions are referenced, not reinvented.
- A31 Boundary-condition obligation: purpose and population are declared.
- A34 Semantic determinacy: criteria have units, thresholds and windows.
- A35 Version provenance: the definition version used is recoverable.
- A45 Reference contextuality: thresholds hold for a declared population.

## 23. Source register
- S1: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810.
- S2: Shankar-Hari M et al., 2016, Developing a new definition and assessing new clinical criteria for septic shock: for the Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):775 to 787.
- S3: Bone RC et al., 1992, Definitions for sepsis and organ failure and guidelines for the use of innovative therapies in sepsis, ACCP/SCCM Consensus Conference Committee, Chest 101(6):1644 to 1655.
- S4: Rhee C et al., 2017, Incidence and trends of sepsis in US hospitals using clinical vs claims data, 2009-2014, JAMA 318(13):1241 to 1249.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
Release finding: a case definition often serves as the reference standard for a diagnostic test (Sepsis-3 as reference for qSOFA), but no relation lets an information artifact bear the reference-standard role for a target condition, and Reference standard BCSO:0477 is a Plan specification, not a role; the overlap is stated in field 3 only. Derived from BCSOR:101 to Guideline BCSO:0822 is approximate: Sepsis-3 is a consensus definition, not a guideline. The definition says "an entity is classified as a case"; for surveillance the unit is often an episode, not an entity.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
