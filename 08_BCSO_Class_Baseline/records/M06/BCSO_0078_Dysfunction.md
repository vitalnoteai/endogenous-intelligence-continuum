---
id: BCSO:0078
label: Dysfunction
module: M06
parent: System state
constraints: A02, A03, A12, A45
predicates: none
links:
  - BCSOR:008 BCSO:0018 | has target: dysfunction is judged against a declared healthy or required target state
  - BCSOR:028 BCSO:0095 | manifests as: dysfunction manifests as observable signs, symptoms and measurements
  - BCSOR:037 BCSO:0126 | has severity: a dysfunction is graded by severity
  - BCSOR:038 BCSO:0128 | has prognosis: a dysfunction carries a forecast of its course
---
# BCSO:0078 Dysfunction

## 1. Identity
ID BCSO:0078, label Dysfunction, module M06 Dysfunction & Pathology, RC-3.0 parent System state.
RC-3.0 definition: "Impairment in a function, regulation, process, or relation relative to a declared healthy or required reference."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A time-indexed state of a system: the condition of being impaired against a reference. Parent System state fits; the quantity of impairment is carried by Functional loss BCSO:0026, which maps to this class. [authoring judgment]

## 3. Scope and distinctions
An instance names what is impaired (a function, a regulation, a process or a relation), the declared reference it is judged against, and a time. Reduced cardiac output against the output required for the current metabolic demand in a bleeding patient is one; loss of baroreflex gain in autonomic neuropathy is another.
- Functional loss BCSO:0026: the quantity lost. Dysfunction is the state that has the loss; a compensated dysfunction can show no functional loss yet.
- Pathological state BCSO:0080: a dysfunction that is sustained or clinically meaningful and has a pathological mechanism. A transient dysfunction (vasovagal fall in pressure) need not be pathological.
- Resource deficit BCSO:0057: a shortfall of a resource. Blood volume deficit is a resource deficit; the impaired pump or impaired oxygen delivery it causes is a dysfunction.
- Failure mode BCSO:0079: an information entity describing a manner of failing. Dysfunction is the state a system is actually in.
- Manifestation BCSO:0095: what is observed. Hypotension is a manifestation; the dysfunction is impaired perfusion (A03).

## 4. Necessary conditions
- A named function, regulation, process or relation.
- A declared healthy or required reference for it (A45). Without a reference there is no impairment to assert.
- A measured or inferred departure from that reference at a stated time (A02).

## 5. Required attributes
- `subject_ref` (what is impaired), `reference_ref` with its population or context (A45), `deviation` with unit or ordinal grade, `time` or interval (A02), `evidence_refs`, `uncertainty` (A12), `scale` (organ, system, patient).

## 6. Connections
- is_a System state (release parent, BCSO:0016 in M02).
- has target (BCSOR:008) BCSO:0018 Target state: the declared healthy or required reference, for example adequate oxygen delivery for current demand.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: hypotension, tachycardia, oliguria, raised lactate.
- has severity (BCSOR:037) BCSO:0126 Severity: graded, for example by ATLS haemorrhage class or SOFA points.
- has prognosis (BCSOR:038) BCSO:0128 Prognosis: expected course with and without treatment.
- Incoming: Compensation BCSO:0065 compensates for it; Maladaptation BCSO:0075 contributes to it; Available capacity BCSO:0049 is moderated by it; Functional loss BCSO:0026 maps to it; Predisposing factor BCSO:0084 contributes to it; Failure mechanism BCSO:0082 causes it.

## 7. Domain profile bindings
Not warranted: dysfunction is domain-neutral here, and specific dysfunctions are coded only in organ-level domain profiles.

## 8. Physiological exemplar
In haemorrhage, the dysfunction is inadequate oxygen delivery for demand: cardiac output falls as venous return falls, and tissue perfusion becomes insufficient, shown by rising lactate [S1, high] [S2, high]. Early on the dysfunction is masked: blood pressure is held by vasoconstriction and tachycardia while the impaired delivery persists (ATLS class II) [S2, high].

## 9. Failure and pathophysiology
Cells are injured by oxygen deprivation, physical and chemical agents, infections, immunologic reactions, genetic defects and nutritional imbalance [S3, high]; grouping the causes of dysfunction as loss of a resource, damage to a component, failed regulation or broken coupling is a generalization from these [authoring judgment]. Reasoning failures: declaring dysfunction absent because one output (pressure) is normal (A08 and Compensation BCSO:0065); judging dysfunction against a population reference that does not fit the patient, such as a "normal" pressure in a chronically hypertensive patient that is relatively hypotensive for them (A45) [authoring judgment].

## 10. Observables and measurement
No single observable. Dysfunction is inferred from manifestations measured against a stated reference interval: mean arterial pressure (mmHg), cardiac output (L/min), lactate (mmol/L), urine output (mL/kg/h), organ scores such as SOFA (points) [S2, high] [S4, high].

## 11. Temporal behaviour
Any time scale, from a seconds-long vasovagal dip to a lifelong impairment. The temporal pattern is carried by subclasses and neighbours: Acute failure BCSO:0088, Chronic failure BCSO:0089, Progression BCSO:0090, Residual dysfunction BCSO:0094. [authoring judgment]

## 12. Clinical reasoning use
Question: what is impaired, against which reference, and how badly? The error from ignoring the class is reasoning only on manifestations, so that a corrected number (pressure restored with a vasopressor) is taken as a corrected dysfunction while oxygen delivery is still inadequate [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: interventions target specific dysfunctions and their mechanisms, not the general class of impairment.

## 14. Non-biological realization
A degraded service whose latency exceeds its declared service-level objective; the SLO is the declared required reference. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Dysfunction(s, t) holds when d(x_s(t), R_s) > δ_s, where x_s is the state of subject s, R_s the declared reference set (target state or range), d a declared distance or ordinal comparison, and δ_s the profile tolerance. Severity is a monotone function of d.

## 16. Parameters and ranges
Not warranted: tolerances and references are specific to the impaired function and declared per profile, not by this class.

## 17. Computational realization
A `Dysfunction` state assertion with subject, reference, deviation, time and uncertainty. RT05 (semantic validator) refuses it without a reference and a time; RT11 (monitor) tracks it as the persisting deficit that P002 DeficitPersists reads. A missing reference yields UNKNOWN, not "no dysfunction" (A12). [authoring judgment]

## 18. Predicate roles
No release predicate names Dysfunction in its source basis. It is the natural reading of DeficitPersists in P002 Compensated and of ResidualDeficitAcceptable in P009 Recovered [S5, high]. [authoring judgment]

## 19. Executable check
`dysfunction(subject, reference, x, t)` returns TRUE, FALSE or UNKNOWN. It refuses an assertion with no declared reference or no time index, refuses a manifestation (for example a blood pressure value) given as the dysfunction itself, and returns UNKNOWN when the reference does not apply to the patient's population or regime.

## 20. Falsifier
If a declared dysfunction is present and no measurable function, regulation, process or relation departs from its declared reference beyond tolerance, under repeated adequate observation, the assertion is wrong.

## 21. Competency questions
- What is impaired, and relative to which declared reference?
- Is the dysfunction visible in output, or masked by compensation?
- How severe is it, and what is its expected course?

## 22. Axiom bindings
- A02 State-time binding: a dysfunction is a state and must carry a time or interval.
- A03 Observation-state separation: manifestations are evidence of dysfunction, not the dysfunction.
- A12 Uncertainty explicitness: an unknown reference or missing evidence is not "no dysfunction".
- A45 Reference contextuality: the healthy or required reference must name the population or regime it applies to.

## 23. Source register
- S1: Vincent JL and De Backer D, 2013, Circulatory shock, New England Journal of Medicine 369(18).
- S2: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; shock chapter (chapter/page not verified); verified 2026-12-18.
- S3: Kumar V, Abbas AK and Aster JC, Robbins and Cotran Pathologic Basis of Disease, 10th edition, Elsevier, ISBN 978-0-323-53113-9 (first printing year 2020 not verified; Elsevier's current listing for this ISBN shows 2025), chapter on cell injury, cell death and adaptations (chapter number and page not verified); verified 2026-12-18.
- S4: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8).
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P002 and P009.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): no BCSOR relation reads "deviates from reference"; has target (BCSOR:008) is used for the declared reference, but its domain is a regulated variable or process, not a state. The definition covers impairment of a "relation", which no other class or relation operationalizes. The RC-2.2 core, carried into RC-3.0 does not say whether DeficitPersists in P002 means Dysfunction, Resource deficit BCSO:0057, or both.
Source check 2026-12-18: S3 (Robbins) was cited for a four-way taxonomy of dysfunction that the textbook does not state; the claim now cites S3 only for the causes of cell injury and marks the taxonomy as authoring judgment; the cited chapter 1 was replaced by an unnumbered reference to the cell injury chapter.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
