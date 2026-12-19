---
id: BCSO:0352
label: Multimorbidity
module: M06
parent: BCSO:0080
constraints: A09, A11, A38, A52
predicates: none
links:
  - BCSOR:118 BCSO:0188 | has member: two or more clinical conditions present in the same person at the same time
  - BCSOR:028 BCSO:0095 | manifests as altered or atypical manifestations, because one condition or its treatment masks or mimics another
  - BCSOR:025 BCSO:0411 | multimorbidity contributes to agent-condition interactions, where a drug for one condition worsens another
  - BCSOR:025 BCSO:0350 | multimorbidity contributes to intervention cascades through polypharmacy
  - BCSOR:025 BCSO:0498 | multimorbidity contributes to treatment burden as regimens for each condition accumulate
  - BCSOR:037 BCSO:0126 | has severity: burden is graded by an index such as the Charlson comorbidity index
---
# BCSO:0352 Multimorbidity

## 1. Identity
ID BCSO:0352, label Multimorbidity, module M06 Dysfunction & Pathology, release parent BCSO:0080 Pathological state, tier 2.
Release definition (RC-3.0 draft): "Co-occurrence of two or more pathological states in one system whose interactions alter manifestation, progression and intervention response; comorbidity is the index-condition-relative view."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A composite state of one system: the joint presence of two or more pathological states plus their interactions. Parent Pathological state fits, though the class is a state of states (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the member conditions, their time interval of co-occurrence, and at least one interaction that alters manifestation, progression or intervention response. Heart failure with chronic kidney disease and type 2 diabetes is one.
- Comorbidity: the same co-occurrence viewed from one index condition; it is a role of the other conditions relative to the index [S4, high].
- Multiple subsystem dysfunction BCSO:0353: concurrent dysfunction of coupled subsystems from one systemic insult. Test: one shared cause and one trajectory (MODS) versus independent or partly independent conditions.
- Secondary dysfunction BCSO:0093: one condition downstream of another. Test: a consequence is not a co-occurring condition unless it is managed as one.
- Common-cause failure BCSO:0092: several failures from one cause; multimorbidity does not require a shared cause.

## 4. Necessary conditions
- Two or more pathological states in one system during a shared interval.
- At least one interaction among the conditions or their treatments that changes manifestation, progression or response; mere listing of diagnoses is not enough under this definition.

## 5. Required attributes
- `system_ref`, `conditions[]` with onset and status, `interval` (A02), `interactions[]` (condition-condition, condition-drug, drug-drug) with evidence, `index_condition_ref` if the comorbidity view is used, `burden_index` with name and version.

## 6. Connections
- is_a BCSO:0080 Pathological state (release parent).
- has member (BCSOR:118) BCSO:0188 Clinical condition.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: altered presentation.
- contributes to (BCSOR:025) BCSO:0411 Agent-condition interaction.
- contributes to (BCSOR:025) BCSO:0350 Intervention cascade.
- contributes to (BCSOR:025) BCSO:0498 Treatment burden.
- has severity (BCSOR:037) BCSO:0126 Severity: Charlson index.

## 7. Domain profile bindings
Not warranted: multimorbidity is recorded as a set of separately coded conditions; there is no single clean code for the interacting composite in a named profile.

## 8. Physiological exemplar
A patient on long-term metoprolol for heart failure, with chronic kidney disease, presents in haemorrhagic shock: beta-blockade blunts the heart-rate rise of baroreflex compensation and masks shock index, and reduced renal function alters drug clearance and contrast risk [authoring judgment]. In a Scottish primary-care population of 1.75 million people, about a quarter had multimorbidity and most people over 65 did [S1, high]. Applying single-disease guidelines to a hypothetical 79-year-old woman with five common conditions produced a regimen of 12 medications with interactions and a high treatment burden [S2, high].

## 9. Failure and pathophysiology
Conditions interact through shared mechanisms (inflammation, vascular disease), through the treatment of one worsening another (NSAIDs for arthritis worsening heart failure and kidney function), and through competing demands on the person [S3, high]. The reasoning failure is to treat each condition by its own guideline, summing regimens without assessing interactions or the person's priorities (A38, A52) [S2, high].

## 10. Observables and measurement
Count of conditions from a declared list, or weighted indices such as the Charlson comorbidity index (weights 1 to 6 per condition, predicting mortality) [S5, high]; the result depends heavily on which condition list is used [S1, moderate].

## 11. Temporal behaviour
Accumulates with age and deprivation, and onset is earlier in more deprived populations [S1, high]. Interactions change as conditions and treatments change, so the state needs periodic review [S3, high].

## 12. Clinical reasoning use
Question: how do this person's conditions and treatments interact, and what matters most to them? It replaces summed single-disease plans with a prioritized plan. Ignoring it produces polypharmacy, cascades and missed atypical presentations. [authoring judgment]

## 13. Intervention and pharmacological evidence
- For people with multimorbidity and high treatment burden or polypharmacy, an individualized approach to care that reviews medicines, burden and the person's goals is recommended [Evidence: guideline] [S3, high].

## 14. Non-biological realization
Concurrent interacting faults in one system (a memory leak and a misconfigured retry policy) where fixing each by its own runbook worsens the other, so diagnosis and remediation must be joint [authoring judgment]. Mapping kind: structural; TM0.

## 15. Mathematical representation
A set C = {c_1 … c_k}, k ≥ 2, of conditions active over interval T, with an interaction graph G on C ∪ A (A the active interventions), edges labelled by effect on manifestation, progression or response. The state is multimorbid when k ≥ 2 and G has at least one edge. A weighted index is W = Σ w_i 1[c_i ∈ C] for declared weights w_i [S5, high] [authoring judgment].

## 16. Parameters and ranges
- minimum number of co-occurring conditions | k_min | 2 | count | [S3, high]
- Charlson weight per condition | w_Charlson | 1 to 6 | points | [S5, high]

## 17. Computational realization
A `Multimorbidity` composite on the case state: condition list, interaction graph and burden index. RT07 (reasoning engine) checks every proposed intervention against all active conditions, not only its indication; RT08 (planner) merges plans and flags conflicts; RT05 (semantic validator) refuses to apply a single-condition protocol without an interaction check. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Multimorbidity in its source basis; it bears on P007 ActionAdmissible through the contraindications each member condition contributes.

## 19. Executable check
`check_multimorbidity(case)` refuses a multimorbidity record with fewer than two conditions or no interaction assessment, and refuses a burden index without its name and version.

## 20. Falsifier
If, for the conditions recorded, manifestation, progression and treatment response were each the same as in people with that condition alone, there were no interactions and the record describes co-occurrence only.

## 21. Competency questions
- Which conditions are active together, and how do they and their treatments interact?
- Does any proposed intervention for one condition worsen another?
- What does the person prioritize among their conditions?

## 22. Axiom bindings
- A09 Many-to-many manifestation: one sign can arise from several conditions in one person.
- A11 Differential preservation: atypical presentation in multimorbidity keeps more hypotheses alive.
- A38 Goal plurality: objectives for different conditions conflict and need declared priorities.
- A52 Value plurality: a single score cannot settle trade-offs among conditions without the person's preferences.

## 23. Source register
- S1: Barnett K, Mercer SW, Norbury M, Watt G, Wyke S and Guthrie B, 2012, Epidemiology of multimorbidity and implications for health care, research, and medical education: a cross-sectional study, Lancet 380(9836):37 to 43.
- S2: Boyd CM, Darer J, Boult C et al., 2005, Clinical practice guidelines and quality of care for older patients with multiple comorbid diseases: implications for pay for performance, JAMA 294(6):716 to 724.
- S3: National Institute for Health and Care Excellence, 2016, Multimorbidity: clinical assessment and management, guideline NG56.
- S4: Feinstein AR, 1970, The pre-therapeutic classification of co-morbidity in chronic disease, Journal of Chronic Diseases 23(7):455 to 468.
- S5: Charlson ME, Pompei P, Ales KL and MacKenzie CR, 1987, A new method of classifying prognostic comorbidity in longitudinal studies: development and validation, Journal of Chronic Diseases 40(5):373 to 383.

## 24. Known gaps and limitations
Release finding: the definition builds interaction into membership, while the common epidemiological definition (two or more chronic conditions) does not; counts from the literature therefore overstate this class. Comorbidity is a role relative to an index condition and would be cleanest as BCSOR:110 bears role from a condition to a Role, which this record cannot express from the composite. Parent Pathological state is a state of one mechanism; a composite of states may need its own parent. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
