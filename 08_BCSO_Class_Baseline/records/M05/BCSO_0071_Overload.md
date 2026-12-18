---
id: BCSO:0071
label: Overload
module: M05
parent: System state
constraints: A02, A06
predicates: none
links:
  - BCSOR:007 BCSO:0052 | has state variable: overload is characterized by demand
  - BCSOR:007 BCSO:0048 | has state variable: overload is characterized against feasible capacity
  - BCSOR:070 BCSO:0222 | persists for: overload is judged over a stated time horizon
  - BCSOR:025 BCSO:0026 | contributes to: sustained overload leads to functional loss
  - BCSOR:044 BCSO:0073 | precedes: sustained overload precedes exhaustion
---
# BCSO:0071 Overload

## 1. Identity
ID BCSO:0071, label Overload, module M05 Stress, Adaptation & Compensation, RC-3.0 parent System state.
RC-3.0 definition: "Condition in which demand or burden exceeds feasible capacity for the required function or time horizon."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A time-indexed system state defined by a comparison: demand or burden above feasible capacity. Parent System state fits. [authoring judgment]

## 3. Scope and distinctions
- Saturation BCSO:0072: an effector or loop at its limit, so more input gives no more response. Overload is demand above capacity for a function; saturation is often its mechanism but can occur without overload (a loop pinned at a limit by a sensor fault).
- Exhaustion BCSO:0073: reserve critically depleted after sustained consumption; overload sustained long enough leads to it.
- Resource deficit BCSO:0057: required minus available resource; overload is the state in which that deficit cannot be covered by capacity.
- Fluid overload (clinical): a different, everyday sense (excess body water); a profile must not confuse the clinical term with this class. [authoring judgment]

## 4. Necessary conditions
- A declared required function and horizon.
- Demand or burden that exceeds feasible capacity over that horizon (A06).

## 5. Required attributes
- `function_ref`, `demand` with unit, `capacity` with unit, `horizon`, `time` (A02), `ratio` demand/capacity.

## 6. Connections
- is_a System state (release parent, in M02 as BCSO:0016).
- has state variable (BCSOR:007) BCSO:0052 Demand: tissue oxygen demand.
- has state variable (BCSOR:007) BCSO:0048 Capacity: oxygen delivery achievable with the remaining volume and haemoglobin.
- persists for (BCSOR:070) BCSO:0222 Duration: brief overload is absorbed by stores; sustained overload is not.
- contributes to (BCSOR:025) BCSO:0026 Functional loss: organ function falls.
- precedes (BCSOR:044) BCSO:0073 Exhaustion: sustained overload uses up reserve.

## 7. Domain profile bindings
Not warranted: overload in this sense is a demand-capacity state, and clinical "fluid overload" codes mean something different.

## 8. Physiological exemplar
In haemorrhage, when oxygen delivery falls below a critical value (about 330 mL/min/m² in anaesthetised adults undergoing cardiac surgery), oxygen consumption becomes supply-dependent and lactate rises: tissue demand exceeds what the circulation can deliver [S1, moderate] [S2, moderate]. The myocardium is a second instance: tachycardia raises myocardial oxygen demand while falling diastolic pressure and shorter diastole lower supply [S3, high].

## 9. Failure and pathophysiology
Overload leads to anaerobic metabolism, lactic acidosis and, if sustained, organ injury and exhaustion of compensation. Myocardial overload in shock weakens the pump, one of the positive feedback loops of progressive shock [S3, high].

## 10. Observables and measurement
Oxygen delivery (mL/min/m²) when cardiac output and arterial oxygen content are measured; lactate (mmol/L) as a sign of supply dependence; ischaemic ECG changes for the myocardium [S2, moderate].

## 11. Temporal behaviour
Can be brief (absorbed by oxygen and phosphocreatine stores) or sustained; the horizon in the definition makes the same ratio overload for a long horizon but not for a short one [S3, high].

## 12. Clinical reasoning use
Question: is demand now above what the system can deliver, and for how long? Ignoring the horizon leads to treating a sustained supply deficit as tolerable because it was tolerable for minutes. [authoring judgment]

## 13. Intervention and pharmacological evidence
Restoring delivery (haemorrhage control, blood products) and reducing demand (analgesia, warming to prevent shivering, ventilation when breathing work is high) are standard measures [Evidence: guideline] [S4, high].

## 14. Non-biological realization
A transmission line carrying more than its thermal rating. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Overload(t, H) iff ∫_t^{t+H} D(τ) dτ > ∫_t^{t+H} C_feasible(τ) dτ, or pointwise D(t)/C(t) > 1 for a sustained interval. [authoring judgment]

## 16. Parameters and ranges
- critical oxygen delivery, anaesthetised adults | DO2_crit | about 330 | mL/min/m² | [S1, moderate]
- normal resting oxygen delivery, adult | DO2 | about 1000 | mL/min | [S3, high]

## 17. Computational realization
A derived state flag per function from demand and capacity estimates with uncertainty, evaluated over the profile horizon. RT05 raises it; RT11 opens an obligation to reduce demand or restore capacity. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names overload; it is a precursor to the reserve and viability terms of P003 and P001.

## 19. Executable check
`overload(demand, capacity, horizon)` returns TRUE, FALSE or UNKNOWN. It refuses comparison when demand and capacity have incompatible units (A43) or when no horizon is declared.

## 20. Falsifier
If states flagged as overload (demand above capacity over the horizon) were not followed by functional loss or reserve depletion more often than unflagged states, the flag is not capturing overload.

## 21. Competency questions
- Does demand exceed feasible capacity, and over what horizon?
- Which lever is available: lower demand or raise capacity?

## 22. Axiom bindings
- A02 State-time binding: overload is a time-indexed state over a horizon.
- A06 Reserve contextuality: feasible capacity is defined relative to function and horizon.

## 23. Source register
- S1: Shibutani K et al., 1983, Critical level of oxygen delivery in anesthetized man, Critical Care Medicine 11(8).
- S2: Vincent JL and De Backer D, 2013, Circulatory shock, New England Journal of Medicine 369(18).
- S3: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; circulatory shock and oxygen transport (chapter/page not verified); verified 2026-12-18.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
Capacity is rarely measured in real time; overload is usually inferred after the fact from lactate. The everyday clinical term "fluid overload" collides with this label.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
