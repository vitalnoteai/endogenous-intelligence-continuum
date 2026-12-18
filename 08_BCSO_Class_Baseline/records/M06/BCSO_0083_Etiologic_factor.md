---
id: BCSO:0083
label: Etiologic factor
module: M06
parent: BCSO:0173
constraints: A14, A15, A48
predicates: none
links:
  - BCSOR:025 BCSO:0081 | contributes to: an etiologic factor contributes to initiating a pathological process
  - BCSOR:027 BCSO:0084 | moderated by: the effect of an etiologic factor depends on predisposing factors
  - BCSOR:064 BCSO:0252 | maps to: in a causal model an etiologic factor is represented as an exposure variable
---
# BCSO:0083 Etiologic factor

## 1. Identity
ID BCSO:0083, label Etiologic factor, module M06 Dysfunction & Pathology, RC-3.0 parent Role BCSO:0173.
RC-3.0 definition: "A factor that causally contributes to initiation of a pathological or failure process."
Development record. RC-3.0 definition controls.

## 2. Ontological category
A role (a specifically dependent continuant), as the RC-3.0 parent Role BCSO:0173 declares: something counts as an etiologic factor only relative to a particular pathological process and causal model, and the same entity or process holds the status in one context and not another. The bearer, which may be an entity or a process, is attached to the role by bears role (BCSOR:110). [authoring judgment]

## 3. Scope and distinctions
An instance names the factor, the process whose initiation it contributes to, and the causal model under which the contribution holds. Blunt abdominal trauma lacerating the spleen is an etiologic factor for haemorrhage; group A streptococcus for necrotizing fasciitis.
- Predisposing factor BCSO:0084: changes susceptibility; it need not take part in initiation. Anticoagulant therapy predisposes to severe bleeding; the injury initiates it.
- Precipitating event BCSO:0085: the triggering event in a susceptible system. Precipitating events are often etiologic factors, but an etiologic factor can be a standing entity (a pathogen, a toxin).
- Maintaining factor BCSO:0086: sustains after initiation.
- Failure mechanism BCSO:0082: how the failure unfolds, not what started it.

## 4. Necessary conditions
- A named factor.
- A named pathological or failure process.
- A causal contribution to initiation under a declared model (A14); association alone does not qualify (A15).

## 5. Required attributes
- `factor_ref`, `process_ref`, `causal_model_ref`, `contribution_type` (sufficient component, necessary, contributory), `evidence_refs`, `exposure_time`.

## 6. Connections
- is_a Role BCSO:0173 (RC-3.0 parent, M11); the bearer of the role, such as the blunt injury itself, is attached to it by bears role (BCSOR:110) rather than by is_a. No link is written for that here because the bearer is whatever entity or process the case names, not a fixed BCSO class.
- contributes to (BCSOR:025) BCSO:0081 Pathological process: the injury contributes to initiating haemorrhage, together with other component causes.
- moderated by (BCSOR:027) BCSO:0084 Predisposing factor: the same injury bleeds more in an anticoagulated patient.
- maps to (BCSOR:064) BCSO:0252 Exposure variable: mapping kind structural; in a causal analysis the factor becomes the exposure.

## 7. Domain profile bindings
Not warranted: etiologic factors are coded by their own kind (external cause, organism, toxin) in clinical profiles.

## 8. Physiological exemplar
Blunt or penetrating trauma disrupting vessels or solid organs is the etiologic factor of traumatic haemorrhage [S1, high]. In the sufficient-component cause model, the injury is one component of a sufficient cause that also includes host factors [S2, high].

## 9. Failure and pathophysiology
Reasoning failures: calling an associated factor etiologic without a causal model (A15) [S3, high]; stopping the search at one factor when several component causes are needed [S2, high].

## 10. Observables and measurement
Established from history, examination and imaging (mechanism of injury, wounds, CT findings) for trauma; from cultures, toxicology or exposure history in other domains [S1, high].

## 11. Temporal behaviour
Acts at or before initiation; exposure precedes onset, sometimes with a latency (delayed splenic rupture after blunt injury). [authoring judgment]

## 12. Clinical reasoning use
Question: what started this process, and is it still acting? The mechanism of injury in trauma raises the prior probability of specific injuries and guides imaging [S1, high]. Ignoring the class leaves a removable cause unremoved.

## 13. Intervention and pharmacological evidence
Not warranted: interventions are matched to the specific factor and process, not to the role etiologic factor.

## 14. Non-biological realization
A malformed configuration push that initiates a service outage. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
In a structural causal model, X is an etiologic factor for onset O of process P if O depends on X along a causal path: P(O | do(X = x1)) ≠ P(O | do(X = x0)), with X temporally before O. In the sufficient-component model, X is a component of at least one minimal sufficient cause of O.

## 16. Parameters and ranges
Not warranted: effect sizes belong to specific factor and outcome pairs and are not general to this class.

## 17. Computational realization
An `EtiologicFactor` role assignment binding an entity or process to a pathological process within a named causal model. RT07 stores it with its evidence; RT05 refuses the role without a causal model reference (A14, A48). [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes initiating causes as input or produces them as output.

## 19. Executable check
A validator refuses an etiologic-factor assignment with no causal model, refuses one where the factor's exposure time follows the process onset, and refuses one supported only by correlation evidence.

## 20. Falsifier
If preventing or removing the declared factor before onset does not change the probability of initiating the process in the declared population, it is not etiologic under that model.

## 21. Competency questions
- What initiated this pathological process?
- Under which causal model is that claim made, and with what evidence?
- Which other component causes were needed?

## 22. Axiom bindings
- A14 Causal-claim burden: the etiologic claim must name its causal model.
- A15 Association non-equivalence: an associated factor is not etiologic by association alone.
- A48 Causal role contextuality: "etiologic" is a role relative to a declared process and model, not an intrinsic type.

## 23. Source register
- S1: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; initial assessment and abdominal trauma chapters (chapter/page not verified); verified 2026-12-18.
- S2: Rothman KJ, 1976, Causes, American Journal of Epidemiology 104(6).
- S3: Hill AB, 1965, The environment and disease: association or causation?, Proceedings of the Royal Society of Medicine 58(5).

## 24. Known gaps and limitations
RC-3.0 C030 reparented this class to Role BCSO:0173, so the causal role this record argued for (A48) is now declared and the class no longer has a disjunctive upper-level home. No relation still reads "initiates", so contributes to (BCSOR:025) carries initiation here. The maps to link to Exposure variable BCSO:0252 crosses from a pathology class to a causal-variable class with a translation relation, which is a stretch.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
