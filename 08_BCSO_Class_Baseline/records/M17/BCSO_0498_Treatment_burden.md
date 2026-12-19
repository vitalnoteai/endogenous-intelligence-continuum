---
id: BCSO:0498
label: Treatment burden
module: M17
parent: Quality
constraints: A08, A23, A38, A52
predicates: none
links:
  - BCSOR:117 BCSO:0133 | quality of: burden inheres in an intervention regimen as carried out by a particular principal
  - BCSOR:111 BCSO:0400 | inhibits: high treatment burden impedes adherence to the regimen
  - BCSOR:080 BCSO:0243 | has scale: measured on a declared instrument scale, such as the Treatment Burden Questionnaire
  - BCSOR:102 BCSO:0369 | indicated by: burden is usually measured by self-reported outcome instruments
---
# BCSO:0498 Treatment burden

## 1. Identity
ID BCSO:0498, label Treatment burden, module M17 Decision, Objective & Value Semantics, release parent Quality (upper level), tier 2.
Release definition (RC-3.0 draft): "Workload, cost and disruption imposed on the principal by carrying out an intervention regimen."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality of a regimen relative to the principal who carries it out. The same regimen burdens different people differently. Parent Quality fits if the bearer is the regimen-in-use by a principal (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the regimen, the principal, and the components of burden: time, tasks (medication taking, monitoring, appointments), financial cost and life disruption. A post-ICU survivor managing eight drugs, dialysis three times a week and rehabilitation visits is one.
- Adverse effect BCSO:0149 and Harm BCSO:0270: harmful consequences of an intervention. Test: burden is the work of doing the regimen, present even with no adverse effect.
- Cost BCSO:0487: value of resources from a perspective. Test: only the principal's out-of-pocket and time costs are part of burden.
- Adaptive burden BCSO:0069: physiological cost of compensation. Test: a body-level quality, not the workload of treatment.
- Invasiveness BCSO:0419: breach of structure by an intervention. Test: burden concerns workload and disruption over time.

## 4. Necessary conditions
- An intervention regimen being carried out.
- A principal who carries it out or bears it.
- Workload, cost or disruption attributable to the regimen.

## 5. Required attributes
- `regimen_ref`, `principal_ref`, `components` (time per week, number of tasks, appointments, out-of-pocket cost, disruption), `instrument` with score and version, `capacity_context` (support, health literacy), `time` (A02).

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0133 Intervention.
- inhibits (BCSOR:111) BCSO:0400 Adherence.
- has scale (BCSOR:080) BCSO:0243 Measurement scale.
- indicated by (BCSOR:102) BCSO:0369 Self-reported outcome.
- Incoming: Cost BCSO:0487, Intervention cascade BCSO:0350 and Multimorbidity BCSO:0352 contribute to it.

## 7. Domain profile bindings
Not warranted: treatment burden has validated instruments but no single terminology code that cleanly matches the class in a named profile.

## 8. Physiological exemplar
Not a physiological quantity. Clinical case: minimally disruptive medicine argues that treatment burden, the workload of health care on patients, can exceed their capacity and lead to poor adherence and outcomes [S1, high]. The Treatment Burden Questionnaire measures burden in patients with multiple chronic conditions across medication, self-monitoring, appointments, lifestyle changes and administrative tasks [S2, high].

## 9. Failure and pathophysiology
When burden exceeds capacity, patients stop or ration treatment, and the resulting poor control is misread as disease progression or non-compliance [S1, high] [S3, moderate]. Reasoning failure: adding treatments for each guideline target without counting cumulative burden (A38) [authoring judgment].

## 10. Observables and measurement
Self-reported instruments (TBQ, scored 0 to 150 with higher scores meaning more burden), time diaries, counts of medications and appointments [S2, moderate].

## 11. Temporal behaviour
Accumulates as treatments are added and persists as long as the regimen does; tolerance falls when capacity falls (illness, loss of carer) [S3, moderate].

## 12. Clinical reasoning use
Question: can this person carry out this regimen in their life, on top of everything else? It enters option choice, deprescribing and recovery judgments. Ignoring it produces plans that look optimal and are not followed. [authoring judgment]

## 13. Intervention and pharmacological evidence
- For people with multimorbidity, guideline-recommended care reviews treatment burden and seeks to reduce it, for example by stopping low-value medicines and coordinating appointments [Evidence: guideline] [S4, high].

## 14. Non-biological realization
User friction or operational overhead imposed by a mitigation: a security control that adds so many steps that operators bypass it [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Burden B = Σ_k w_k · x_k over components k (time, tasks, cost, disruption) with declared weights, compared with principal capacity K. Adherence probability falls as B/K rises, p_adh = g(B/K) with g decreasing (form to be fitted) [S3, moderate] [authoring judgment].

## 16. Parameters and ranges
- Treatment Burden Questionnaire total score range | TBQ | 0 to 150 | points | [S2, moderate]
- burden-to-capacity ratio | B_over_K | profile-specific | dimensionless | [authoring judgment]

## 17. Computational realization
A `TreatmentBurden` quality attached to the active regimen and principal, updated when interventions are added or removed. RT08 (planner) adds the burden of each candidate option to the option set annotations; RT05 (semantic validator) refuses a recovery assertion when burden exceeds the profile's acceptable ceiling (A23); RT11 (monitor) tracks burden alongside adherence. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Treatment burden in its source basis, though P009 Recovered includes a BurdenAcceptable conjunct that a profile may compute from it.

## 19. Executable check
`check_burden(b)` refuses a burden value with no regimen or principal, refuses an instrument score without instrument name and version, and refuses a recovery claim when burden exceeds the declared ceiling.

## 20. Falsifier
If reducing measured treatment burden, with the same effective treatment, did not change adherence or patient-reported disruption, the measure would not capture burden as defined.

## 21. Competency questions
- What workload, cost and disruption does this regimen impose on this person?
- Does burden exceed the person's capacity?
- Which component of the regimen could be removed with least loss of benefit?

## 22. Axiom bindings
- A08 Health beyond output: good control achieved at unsustainable burden is not health.
- A23 Recovery burden test: recovery is not inferred when maintained only by unacceptable burden.
- A38 Goal plurality: treatment benefit and burden are competing objectives.
- A52 Value plurality: acceptable burden is set by the principal's values.

## 23. Source register
- S1: May C, Montori VM and Mair FS, 2009, We need minimally disruptive medicine, BMJ 339:b2803.
- S2: Tran VT, Montori VM, Eton DT et al., 2012, Development and description of measurement properties of an instrument to assess treatment burden among patients with multiple chronic conditions, BMC Medicine 10:68; score range to confirm.
- S3: Shippee ND, Shah ND, May CR, Mair FS and Montori VM, 2012, Cumulative complexity: a functional, patient-centered model of patient complexity can improve research and practice, Journal of Clinical Epidemiology 65(10):1041 to 1051.
- S4: National Institute for Health and Care Excellence, 2016, Multimorbidity: clinical assessment and management, guideline NG56.

## 24. Known gaps and limitations
Release finding: the bearer is ambiguous; burden is "imposed on the principal" but generated by the regimen, so it is relational (regimen and principal). A Quality parent with one bearer under-represents that, and BCSOR:117 is used to the regimen only. Wanted relation: "borne by" from a quality to the agent who bears it. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
