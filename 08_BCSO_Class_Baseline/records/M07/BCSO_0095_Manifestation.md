---
id: BCSO:0095
label: Manifestation
module: M07
parent: Dependent continuant or process
constraints: A03, A09
predicates: P010
links:
  - BCSOR:010 BCSO:0029 | sensed by: a manifestation becomes data only through a sensor or examiner
  - BCSOR:060 BCSO:0096 | recorded in: a manifestation is documented in an observation record
  - BCSOR:027 BCSO:0065 | moderated by: compensation changes the size of a manifestation, and can hide it
  - BCSOR:072 BCSO:0223 | has trend: a manifestation is read as a pattern over time, not a single value
---
# BCSO:0095 Manifestation

## 1. Identity
ID BCSO:0095, label Manifestation, module M07 Observation & Evidence, RC-3.0 parent Dependent continuant or process.
RC-3.0 definition: "An observable or measurable consequence through which an underlying state, mechanism, or dysfunction is expressed."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A dependent continuant (a pale, cool skin; a raised lactate concentration) or a process (tachycardia, falling urine flow) that inheres in the system and expresses something underneath it. The disjunctive parent fits because both kinds occur; it is not an information artifact, so the record of it is a separate class. [authoring judgment]

## 3. Scope and distinctions
An instance is a real feature of the patient or system that could be observed, tied to a named underlying state, mechanism or dysfunction. Tachycardia expressing hypovolaemia, and a raised arterial lactate expressing inadequate oxygen delivery, are instances.
- Observation record BCSO:0096: the information artifact about a manifestation. Test: does it exist if nobody looks? A manifestation does; a record does not.
- Finding BCSO:0098: an interpreted observation judged relevant. A manifestation is the thing in the world; a finding is the judgement that it matters.
- Indicator BCSO:0099: a variable or pattern used as evidence. A manifestation becomes an indicator only when someone uses it that way.
- Sign BCSO:0189 and Symptom BCSO:0190: clinical findings about manifestations, observed by the clinician or reported by the patient.
- Dysfunction BCSO:0078 and System state BCSO:0016: what is expressed. A03 keeps the two apart.

## 4. Necessary conditions
- It is observable or measurable in principle, with some declared procedure.
- It is linked to at least one underlying state, mechanism or dysfunction. A feature with no proposed source is a raw observation, not a manifestation.
- It is a consequence: the underlying state comes first in the causal story, even if the link is only hypothesised.

## 5. Required attributes
- `bearer` (system or component), `expresses[]` (one or more state, mechanism or dysfunction references, A09), `observable_property` (BCSO:0239), `onset` and `time` or interval (A02), `scale` (whole body, organ, cell; A53).

## 6. Connections
- is_a Dependent continuant or process (release parent, upper level).
- sensed by (BCSOR:010) BCSO:0029 Sensor: baroreceptors, a pulse oximeter, or the examining clinician's hand on cool skin.
- recorded in (BCSOR:060) BCSO:0096 Observation record: the manifestation becomes an artifact only when recorded.
- moderated by (BCSOR:027) BCSO:0065 Compensation: baroreflex vasoconstriction keeps systolic pressure normal in class II haemorrhage, so hypotension is absent although the deficit is present.
- has trend (BCSOR:072) BCSO:0223 Trend: a rising heart rate and narrowing pulse pressure over 20 minutes mean more than one reading.
- Incoming: Resource deficit BCSO:0057, Functional loss BCSO:0026 and Saturation BCSO:0072 manifest as (BCSOR:028) this class.

## 7. Domain profile bindings
Not warranted: Manifestation spans signs, laboratory values and machine behaviour, and no single external code covers that span cleanly.

## 8. Physiological exemplar
In haemorrhage the volume deficit is expressed through tachycardia, narrowed pulse pressure, cool pale skin, delayed capillary refill, anxiety and reduced urine output; hypotension appears only around class III, at roughly 30 to 40 percent loss [S1, high]. Inadequate oxygen delivery is expressed as a rising arterial lactate above about 2 mmol/L [S2, high].

## 9. Failure and pathophysiology
Manifestations fail as guides in three ways. They are masked: compensation, beta blockade or pacing can hold heart rate and pressure near normal while the deficit grows [S1, high]. They are shared: tachycardia also arises from pain, fear, fever and sepsis, so one manifestation does not identify one mechanism (A09) [authoring judgment]. They lag or lead: haemoglobin concentration may not fall until fluid shifts or resuscitation dilute the blood, so an early normal haemoglobin does not exclude major blood loss [S1, high]. The specific trap from the case test: heart rate falls at phase II decompensation near 30 percent loss, so a falling heart rate is a manifestation of failing compensation, not of recovery [S3, moderate].

## 10. Observables and measurement
Each manifestation needs its own observable property and procedure: heart rate (beats/min, ECG or oximeter), systolic and diastolic pressure (mmHg, cuff or arterial line), capillary refill (seconds, a procedure-sensitive bedside test), urine output (mL/kg/h, catheter), arterial lactate (mmol/L, blood gas analyser) [S1, high] [S2, high].

## 11. Temporal behaviour
Baroreflex manifestations (tachycardia, vasoconstriction) appear within seconds to minutes; lactate rises over minutes to hours as oxygen debt accumulates; haemoglobin falls over hours as transcapillary refill and infusion dilute the blood [S1, high] [S4, high]. A manifestation can persist after its cause has resolved, as lactate does during clearance. [authoring judgment]

## 12. Clinical reasoning use
Question: what underlying states could produce what I see, and what would I expect to see that I do not? The error from ignoring the class is reading the absence of a manifestation (normal blood pressure) as the absence of the state (no significant bleeding) [S1, high]. P010 ApparentRecovery exists because a normalised manifestation is not recovery. [authoring judgment]

## 13. Intervention and pharmacological evidence
Treat the mechanism, not the manifestation: in haemorrhagic shock, haemorrhage control and blood products are first-line, and vasopressors that raise pressure without restoring volume are not a substitute for volume replacement [Evidence: guideline] [S1, high]. Suppressing a compensatory manifestation (rate-controlling a sinus tachycardia that is supporting output) can precipitate collapse [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
Rising disk queue latency as the manifestation of a failing drive in a storage array; the latency is observable, the failing sector is not. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A manifestation is an observable function y(t) = h(x(t), θ, c(t)) of latent state x(t), parameters θ and context c(t). Many-to-many expression (A09) is a bipartite relation M ⊆ States × Manifestations; masking is the case where a control input u(t) keeps y(t) inside its reference region while x(t) has left its own. [authoring judgment]

## 16. Parameters and ranges
- shock index group without shock | SI_0 | below 0.6 | dimensionless | [S5, moderate]
- shock index at or above which transfusion need rises sharply | SI_1 | 1.0 | dimensionless | [S5, moderate]
- blood loss at which hypotension typically appears | L_hypo | about 30 to 40 | percent of blood volume | [S1, high]
- upper limit of normal arterial lactate | Lac_uln | about 2 | mmol/L | [S2, high]

## 17. Computational realization
A `Manifestation` node in RT06 (event-sourced state store), keyed to its bearer and to the states it expresses, separate from the observation records that describe it. RT05 (semantic validator) refuses to merge a manifestation with the state it expresses (A03) and keeps the expresses[] list open to several mechanisms (A09). RT11 (monitor) tracks its trend; a manifestation that normalises while reserve, burden or deficit terms remain unresolved feeds P010 ApparentRecovery rather than P009 Recovered. [authoring judgment]

## 18. Predicate roles
- P010 ApparentRecovery(Z_t, Profile): its first conjunct, "the visible manifestation or headline function has normalized", takes this class as input; the predicate then requires Recovered(...) to be FALSE or UNKNOWN [S6, high]. The release source basis of P010 does not name BCSO:0095, so this binding is by role.

## 19. Executable check
`validate_manifestation(m)` refuses an instance with no expresses[] reference, refuses one whose bearer is an information artifact rather than the system, and refuses to let a normal value of one manifestation set any underlying state to normal; such a state stays UNKNOWN unless other evidence decides it (A12).

## 20. Falsifier
If the proposed underlying state were shown to be absent while the manifestation persisted, and no other state on its expresses[] list were present, the manifestation was attributed to the wrong source; for example, tachycardia persisting after confirmed full volume replacement with no pain, fever or drug cause.

## 21. Competency questions
- Which underlying states could be producing this manifestation, and which are excluded?
- Is the manifestation absent because the state is absent, or because compensation or a drug is masking it?
- Has the manifestation normalised while the state it expressed persists?

## 22. Axiom bindings
- A03 Observation-state separation: a manifestation is not the state it expresses, and its record is not the manifestation.
- A09 Many-to-many manifestation: one manifestation may express several mechanisms, and one mechanism several manifestations; expresses[] is a list.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, classes of haemorrhage (chapter/page not verified); verified 2026-12-18.
- S2: Vincent JL and De Backer D, 2013, Circulatory shock, New England Journal of Medicine 369(18):1726 to 1734.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S4: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; circulatory shock and capillary fluid exchange (chapter/page not verified); verified 2026-12-18.
- S5: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P009 and P010.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the parent "Dependent continuant or process" is a disjunction with no BCSO class of its own, so the parent cannot be checked as a type. There is no frozen inverse of BCSOR:028 manifests as, so the link from a manifestation back to its source must be written on the source's record; a profile walking from evidence to mechanism has to traverse it backwards. P010 uses manifestations but its source basis names only Recovery process and Recovered state.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
