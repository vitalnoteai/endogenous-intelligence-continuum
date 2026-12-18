---
id: BCSO:0155
label: Deterioration
module: M10
parent: Transition
constraints: A02, A08, A12
predicates: none
links:
  - BCSOR:028 BCSO:0095 | manifests as: deterioration shows as worsening signs, scores and measurements
  - BCSOR:072 BCSO:0223 | has trend: deterioration is a worsening trend in declared variables
  - BCSOR:073 BCSO:0224 | changes at rate: the rate of worsening sets urgency
  - BCSOR:023 BCSO:0050 | depletes: deterioration includes loss of reserve even when output is held
  - BCSOR:044 BCSO:0074 | precedes: deterioration under compensation can precede decompensation
  - BCSOR:057 BCSO:0177 | escalates to: detected deterioration escalates to a higher level of care
---
# BCSO:0155 Deterioration

## 1. Identity
ID BCSO:0155, label Deterioration, module M10 Response, Recovery & Prevention, RC-3.0 parent Transition.
RC-3.0 definition: "State change in which function, safety margin, reserve, stability, or prognosis worsens according to defined criteria."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process of state change between two time-indexed states, judged worse by a declared criterion. Parent Transition BCSO:0023 fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a change from state S(t0) to S(t1) in which at least one of function, safety margin, reserve, stability or prognosis is worse by a defined criterion. A bleeding patient whose shock index rises from 0.8 to 1.2 over 20 minutes while MAP is still 70 mmHg is deteriorating: reserve and margin are falling though function is held.
- Decompensation BCSO:0074: a specific transition to loss of viability or required function when compensation fails. Deterioration is broader and includes worsening while still compensated. Test: has the required function been lost?
- Progression BCSO:0090: advance of a pathological process. Deterioration is about the system's state, not the disease process. Test: is the claim about the disease or the system's function, margin, reserve, stability or prognosis?
- Nonresponse BCSO:0150: a criterion not met; the patient may be unchanged.
- Hazardous state BCSO:0289: a state, not a change.

## 4. Necessary conditions
- Two time-indexed states. A single state cannot deteriorate (A02).
- A declared criterion for "worse" in one of the five dimensions.
- The criterion met: the change exceeds noise and the declared threshold.

## 5. Required attributes
- `from_state`, `to_state` with times, `dimension` (function, margin, reserve, stability, prognosis), `criterion_ref`, `magnitude`, `rate`, `evidence_refs[]`, `confidence`.

## 6. Connections
- is_a Transition BCSO:0023 (release parent, M02).
- manifests as (BCSOR:028) BCSO:0095 Manifestation: rising heart rate, falling pulse pressure, new confusion, falling urine output.
- has trend (BCSOR:072) BCSO:0223 Trend.
- changes at rate (BCSOR:073) BCSO:0224 Rate of change.
- depletes (BCSOR:023) BCSO:0050 Reserve capacity: worsening often consumes reserve before output falls.
- precedes (BCSOR:044) BCSO:0074 Decompensation.
- escalates to (BCSOR:057) BCSO:0177 Escalation.

## 7. Domain profile bindings
In a ward-monitoring profile, deterioration is operationalized by aggregate early-warning scores such as NEWS2, with defined trigger thresholds [S1, high]. That binding is profile-specific. [authoring judgment]

## 8. Physiological exemplar
Progressive haemorrhage: ATLS class II to class III is marked by rising heart rate, falling systolic pressure, narrowing pulse pressure, falling urine output and worsening mental status [S2, high]. Earlier, during class II, pressure is held while reserve and margin shrink; that too is deterioration under this definition.

## 9. Failure and pathophysiology
Deterioration is the visible face of many failures: continued loss, exhaustion of compensation, a new complication. The main reasoning failure is missing it because output is held (A08). A second, from the hemorrhage case test: heart rate alone is not a valid deterioration or effort signal. At the phase II switch, near 30 percent blood loss, heart rate can fall as sympathetic drive withdraws and pressure collapses [S3, moderate]; a falling heart rate with falling pressure is deterioration, not recovery.

## 10. Observables and measurement
Serial vital signs, early-warning scores (NEWS2 aggregate 0 to 20), shock index, lactate (mmol/L), urine output (mL/kg/h) [S1, high] [S4, moderate]. Detection needs serial measurement at a frequency matched to the expected rate; a single value cannot show deterioration.

## 11. Temporal behaviour
Rate ranges from minutes (haemorrhage) to days (sepsis on a ward). Trajectory matters more than level: a slow rise in respiratory rate and heart rate often precedes ward cardiac arrest by hours [S1, high].

## 12. Clinical reasoning use
Question: is this patient getting worse, in which dimension, and how fast? Ignoring the class means waiting for a threshold of failure (hypotension) instead of acting on the trend [S1, high] [S2, high].

## 13. Intervention and pharmacological evidence
NEWS2 links score bands to escalating response: a score of 5 or more prompts urgent clinical review and 7 or more an emergency response [Evidence: guideline] [S1, high].

## 14. Non-biological realization
A storage cluster whose error-correction rate rises and whose spare capacity falls while it still serves all reads: deterioration in reserve and margin before function is lost [authoring judgment]. Mapping kind: control; TM0.

## 15. Mathematical representation
D(t0, t1) = ∃ k ∈ {f, m, r, s, p}: g_k(S(t1)) − g_k(S(t0)) < −δ_k, with g_k the declared goodness score for dimension k and δ_k its threshold above noise; rate = Δg_k/(t1 − t0). [authoring judgment]

## 16. Parameters and ranges
- NEWS2 aggregate prompting urgent review | NEWS2_urgent | 5 or more | points | [S1, high]
- NEWS2 aggregate prompting emergency response | NEWS2_emerg | 7 or more | points | [S1, high]
- shock index associated with rising transfusion need | SI | above about 1.0 | dimensionless | [S4, moderate]

## 17. Computational realization
A `Deterioration` transition event emitted by RT11 (monitor) when a declared criterion on trend or rate is met. RT05 (semantic validator) refuses to emit it from a single time point, and treats a falling heart rate as deterioration-compatible when pressure or perfusion also falls. RT11 opens an escalation obligation; RT06 (event-sourced state store) records the transition with both states [S5, high]. [authoring judgment]

## 18. Predicate roles
No release predicate names Deterioration in its source basis. It is related to P003 StrainedCompensation (an adverse sustainability trend is a deterioration of reserve or burden) and to P004 Decompensated (a deterioration that reaches loss of function) [S6, high]. [authoring judgment]

## 19. Executable check
`deterioration(states, criterion)` refuses fewer than two time-indexed states, refuses a criterion with no declared dimension, and refuses to classify a heart-rate fall as improvement when MAP or a perfusion marker is falling at the same time.

## 20. Falsifier
If patients flagged as deteriorating by the declared criteria had no higher rate of later decompensation, escalation or death than unflagged patients, the criteria do not measure deterioration.

## 21. Competency questions
- In which dimension is the system worse, by how much, and how fast?
- Is function still held while reserve falls?
- Does a falling heart rate here mean relief or collapse?

## 22. Axiom bindings
- A02 State-time binding: deterioration compares states at two times.
- A08 Health beyond output: worsening of reserve, margin or stability counts though output is held.
- A12 Uncertainty explicitness: missing serial data gives UNKNOWN, not "stable".

## 23. Source register
- S1: Royal College of Physicians, 2017, National Early Warning Score (NEWS) 2: Standardising the assessment of acute-illness severity in the NHS, report of a working party.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61), Table 3-1 classification of haemorrhage; specific page not verified; verified 2026-12-18.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S4: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P003 and P004.

## 24. Known gaps and limitations
No release predicate captures deterioration directly, although the runtime needs it as a trigger. The five dimensions in the definition have no shared scale; combining them is profile work. NEWS2 is validated in adult non-pregnant ward populations, not in trauma resuscitation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
