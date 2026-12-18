---
id: BCSO:0320
label: Buffer
module: M04
parent: BCSO:0047
constraints: A06, A08, A12
predicates: none
links:
  - BCSOR:020 BCSO:0061 | a buffer responds to perturbation by absorbing it, reducing the excursion of the buffered variable
  - BCSOR:018 BCSO:0048 | constrained by: a buffer's protection is limited by its finite capacity
  - BCSOR:117 BCSO:0050 | has quality: the unused buffer capacity is a reserve
  - BCSOR:025 BCSO:0043 | a buffer contributes to the stability of the buffered variable
  - BCSOR:102 BCSO:0099 | indicated by: buffer consumption is indicated by a measured indicator (base deficit, standard bicarbonate)
  - BCSOR:113 BCSO:0052 | defined against: buffer capacity is meaningful only against the load it must absorb (acid load)
---
# BCSO:0320 Buffer

## 1. Identity
ID BCSO:0320, label Buffer, module M04 Resource, Capacity & Reserve, parent BCSO:0047 Resource pool (RC-3.0 Tier 1 addition).
Definition: "A reversible storage or binding reservoir that absorbs perturbation of a variable, reducing its excursion at the cost of finite capacity."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A material entity aggregate (a pool of binding sites or stored quantity) with a disposition to absorb change. Parent Resource pool (BCSO:0047) fits: buffer capacity is consumed and replenished like any resource. [authoring judgment]

## 3. Scope and distinctions
Instances: the bicarbonate-carbon dioxide system and haemoglobin and phosphate buffers for pH; calcium binding by albumin and bone; hepatic glycogen buffering blood glucose; the venous capacitance reservoir buffering preload.
- Resource pool BCSO:0047 (parent): a buffer specifically opposes excursion of a variable, reversibly.
- Reserve capacity BCSO:0050: a quality (spare capacity); the buffer is the bearer and its unused capacity is reserve.
- Compensatory mechanism BCSO:0066: active and controlled (the respiratory response to acidosis); a buffer is passive and acts instantly by mass action. Test: does it need a sensor and controller?
- Compartment BCSO:0301: a kinetic accounting region; a buffer is defined by its damping role.

## 4. Necessary conditions
- A buffered variable whose excursion is reduced. Without it the reservoir is just storage.
- Reversibility: the buffer can take up and release. An irreversible sink is consumption, not buffering.
- Finite capacity. Without it the class becomes an ideal clamp.

## 5. Required attributes
- `buffered_variable_ref`, `capacity` (total), `remaining_capacity`, `buffer_value` β (change in buffered amount per unit change in variable), `operating_point` (for chemical buffers pKa relative to pH), `replenishment_route`, `time`.

## 6. Connections
- is_a BCSO:0047 Resource pool (parent).
- responds to (BCSOR:020) BCSO:0061 Perturbation: lactic acid production in shock.
- constrained by (BCSOR:018) BCSO:0048 Capacity.
- has quality (BCSOR:117) BCSO:0050 Reserve capacity: remaining bicarbonate.
- contributes to (BCSOR:025) BCSO:0043 Stability of pH.
- indicated by (BCSOR:102) BCSO:0099 Indicator: base deficit.
- defined against (BCSOR:113) BCSO:0052 Demand: acid load (A06).

## 7. Domain profile bindings
Not warranted: buffer is a domain-neutral role of a reservoir; specific buffer measurements (bicarbonate, base excess) take LOINC codes in their own measurement records.

## 8. Physiological exemplar
Bicarbonate buffer: pH = 6.1 + log10([HCO3−] / (0.03 × PaCO2)); normal HCO3− about 24 mmol/L and PaCO2 about 40 mmHg give pH about 7.4 [S1, high]. In haemorrhagic shock, lactic acid from anaerobic metabolism consumes bicarbonate, measured as base deficit; a base-deficit classification of hypovolaemic shock uses bands of 2 or less, more than 2 to 6, more than 6 to 10, and more than 10 mmol/L, tracking transfusion need and mortality [S2, moderate].

## 9. Failure and pathophysiology
Buffers fail by depletion: once bicarbonate is consumed, the same acid load produces a much larger pH fall, so decompensation is abrupt [S1, high]. The bicarbonate system is an open buffer whose effectiveness depends on ventilation removing CO2; a patient who cannot raise ventilation loses it [S1, high]. The reasoning failure is reading a near-normal pH as safety while base deficit widens (A08). [authoring judgment]

## 10. Observables and measurement
Arterial or venous blood gas: pH, PaCO2, bicarbonate (mmol/L), base excess or deficit (mmol/L), lactate (mmol/L) [S1, high] [S2, moderate].

## 11. Temporal behaviour
Chemical buffering is near-instant; respiratory compensation acts over minutes; renal bicarbonate regeneration over hours to days [S1, high].

## 12. Clinical reasoning use
Question: how much of the system's protection has been used up? Base deficit answers it in shock, where pH may still look acceptable [S2, moderate]. Ignoring it misses sudden decompensation when the buffer runs out. [authoring judgment]

## 13. Intervention and pharmacological evidence
Treating the cause (restoring perfusion) replenishes the buffer by clearing lactate [Evidence: guideline] [S3, moderate]. SSC 2021 suggests against sodium bicarbonate to improve haemodynamics or reduce vasopressor need in hypoperfusion-induced lactic acidaemia, with an exception for severe metabolic acidaemia (pH 7.2 or less) with acute kidney injury [Evidence: guideline] [S4, high].

## 14. Non-biological realization
A message queue absorbing bursts, a capacitor smoothing voltage, a rate limiter's token bucket, or a replay buffer: each reduces excursion until full. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Buffer value β = dB/dx (amount absorbed per unit change of buffered variable x); excursion for a load L is Δx ≈ L/β while capacity remains. For a chemical buffer β = 2.303·C_T·Ka·[H+]/(Ka + [H+])², maximal at pH = pKa. Remaining capacity R(t) = R_0 − ∫ load dt + ∫ replenishment dt; when R → 0, Δx ≈ L/β_residual, much larger [S1, high].

## 16. Parameters and ranges
- bicarbonate system apparent pKa | pKa_HCO3 | 6.1 | pH units | [S1, high]
- normal plasma bicarbonate | HCO3_normal | 22 to 26 | mmol/L | [S1, high]
- CO2 solubility coefficient | s_CO2 | 0.03 | mmol/L per mmHg | [S1, high]
- base deficit band for class IV hypovolaemic shock | BD_classIV | more than 10 | mmol/L | [S2, moderate]

## 17. Computational realization
A `Buffer` resource with buffered variable, capacity, remaining capacity and β. RT11 (monitor) tracks remaining capacity (base deficit trend) separately from the buffered variable (pH), so a stable pH with falling capacity raises strain; RT05 (semantic validator) refuses health claims based on the buffered variable alone when remaining capacity is low or UNKNOWN (A08, A12). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Remaining buffer capacity is a reserve read by P005 ReserveAdequate and by the ReserveBelowFloor term of P003 StrainedCompensation. [authoring judgment]

## 19. Executable check
`buffer_state(buffer, load)` returns predicted excursion and remaining capacity. It refuses a buffer with no declared capacity, refuses an irreversible sink declared as a buffer, and refuses to report the buffered variable as safe when remaining capacity is unknown.

## 20. Falsifier
If removing or depleting the declared buffer did not increase the excursion of the variable for a standard load, it was not buffering that variable.

## 21. Competency questions
- How much buffer capacity remains, and how fast is it being consumed?
- Will the next load produce a disproportionate excursion?
- Is the variable stable because the system is well or because the buffer is absorbing the load?

## 22. Axiom bindings
- A06 Reserve contextuality: buffer capacity is defined against a load class and horizon.
- A08 Health beyond output: a normal buffered variable does not mean adequate reserve.
- A12 Uncertainty explicitness: unknown remaining capacity is not treated as adequate.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; acid-base regulation chapter (chapter/page to confirm).
- S2: Mutschler M et al., 2013, Renaissance of base deficit for the initial assessment of trauma patients: a base deficit-based classification for hypovolemic shock developed on data from 16,305 patients derived from the TraumaRegister DGU, Critical Care 17(2):R42.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons; shock chapter (chapter/page to confirm).
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Intensive Care Medicine 47(11):1181 to 1247, doi:10.1007/s00134-021-06506-y.

## 24. Known gaps and limitations
The definition calls the buffer "storage or binding"; venous capacitance and glycogen are storage, bicarbonate is binding, and their capacities are measured differently, so a profile must declare which. The base-deficit band boundaries are from one registry derivation, graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
