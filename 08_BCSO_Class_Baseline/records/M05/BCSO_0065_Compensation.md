---
id: BCSO:0065
label: Compensation
module: M05
parent: Process
constraints: A07, A08, A23
predicates: P002
links:
  - BCSOR:021 BCSO:0057 | compensates for: compensation offsets an unresolved resource deficit
  - BCSOR:021 BCSO:0078 | compensates for: compensation masks an underlying dysfunction
  - BCSOR:026 BCSO:0066 | mediated by: compensation is produced by compensatory mechanisms
  - BCSOR:016 BCSO:0050 | draws on reserve: compensation mobilizes reserve capacity
  - BCSOR:022 BCSO:0069 | increases burden on: compensation carries an accumulating cost
  - BCSOR:018 BCSO:0067 | constrained by: compensation cannot exceed compensatory capacity
---
# BCSO:0065 Compensation

## 1. Identity
ID BCSO:0065, label Compensation, module M05 Stress, Adaptation & Compensation, RC-3.0 parent Process.
RC-3.0 definition: "A response that preserves or restores an observable function despite unresolved underlying deficit or dysfunction."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process, defined by its relation to two things at once: a preserved observable function and a persisting deficit. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a named observable function held in range, a named deficit still present, and a response that is doing the holding. Baroreflex-driven tachycardia and vasoconstriction holding MAP near 85 mmHg after a 20 percent blood loss is one.
- Homeostatic regulation BCSO:0039: the same loops with no persisting deficit. With a deficit, the record for BCSO:0039 maps it to this class.
- Recovery process BCSO:0157: removes the deficit. Compensation leaves it in place (A07).
- Adaptation BCSO:0064: changes structure or parameters; compensation works harder with the same structure.
- Reserve mobilization BCSO:0068: the drawing on reserve that compensation often uses; one part of it.
- Stress response BCSO:0063: broader, need not preserve any function.

## 4. Necessary conditions
- An observable function within its target (FunctionWithinTarget).
- An underlying deficit or dysfunction that persists (DeficitPersists).
- A response actively holding the function (CompensationActive). Remove the response and the function leaves its target.

## 5. Required attributes
- `function_ref` and its target, `deficit_ref`, `mechanisms[]`, `effort` per mechanism with baseline and maximum, `onset_time`, `time` (A02).

## 6. Connections
- is_a Process (release parent, upper level).
- compensates for (BCSOR:021) BCSO:0057 Resource deficit: the blood volume deficit.
- compensates for (BCSOR:021) BCSO:0078 Dysfunction: in cardiogenic states, a failing pump.
- mediated by (BCSOR:026) BCSO:0066 Compensatory mechanism: baroreflex, RAAS, vasopressin, transcapillary refill.
- draws on reserve (BCSOR:016) BCSO:0050 Reserve capacity: chronotropic, vasoconstrictor and venous reservoir reserve.
- increases burden on (BCSOR:022) BCSO:0069 Adaptive burden: splanchnic and renal ischaemia, oxygen debt.
- constrained by (BCSOR:018) BCSO:0067 Compensatory capacity: the ceiling of the response.
- Incoming: Homeostatic regulation BCSO:0039 maps to it; Reserve mobilization BCSO:0068 participates in it; Decompensation BCSO:0074 follows it.

## 7. Domain profile bindings
Not warranted: "compensated shock" is a clinical phrase without a clean, agreed code that matches this class.

## 8. Physiological exemplar
Haemorrhage of 15 to 30 percent (ATLS class II): systolic pressure normal, pulse pressure narrowed, heart rate normal or raised, mild anxiety; pressure is held by vasoconstriction and tachycardia while the volume deficit persists [S1, high]. Sympathetic reflexes let a person survive loss of about 30 to 40 percent of blood volume, against about 15 to 20 percent without them [S2, high].

## 9. Failure and pathophysiology
Compensation fails by saturation, exhaustion, or a reflex switch (phase II), leading to decompensation [S3, moderate]. The reasoning failure is reading preserved MAP as safety: the deficit is unresolved and the cost is accumulating (A07, A08). A second reasoning failure was found in the case test: heart rate alone is a poor marker of CompensationActive. At the phase II switch, near 30 percent loss, heart rate falls while pressure collapses [S3, moderate] [S4, moderate]; an effort proxy built on heart rate alone then reads "less effort" at the moment compensation fails. [authoring judgment]

## 10. Observables and measurement
No single observable. Evidence of compensation is a function in range plus signs of active response: heart rate rise (beats/min), narrowed pulse pressure (mmHg), cool peripheries and slow capillary refill, oliguria (mL/kg/h), rising lactate (mmol/L), shock index (dimensionless) [S1, high] [S5, moderate]. Heart rate must not be the only effort channel; the response must be read across several effectors. [authoring judgment]

## 11. Temporal behaviour
Begins within seconds (baroreflex) and builds over minutes (hormones) to hours (transcapillary refill, renal retention) [S2, high]. Sustainable only while effort stays below capacity and burden below its ceiling; it ends in recovery (deficit corrected), in decompensation, or in a strained plateau.

## 12. Clinical reasoning use
Question: is the function in range because the system is well, or because it is compensating? The error from ignoring the class is the "normal blood pressure" false reassurance in class II haemorrhage, and in elderly or beta-blocked patients a missed compensation because heart rate does not rise [S1, high].

## 13. Intervention and pharmacological evidence
Treat the deficit, not the compensation: haemorrhage control and blood-product replacement remove the need for compensation [Evidence: guideline] [S1, high]. Suppressing a compensatory response (for example, rate control of a compensatory sinus tachycardia) removes the support for the function and can precipitate collapse [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
A degraded RAID array serving reads from parity, or a grid holding frequency with spinning reserve after losing a generator. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Compensated(t) = [y(t) ∈ Y_target] ∧ [deficit(t) > 0] ∧ [∃ i : u_i(t) − u_i,0 > ε_i], where y is the observable function, u_i the effector outputs, u_i,0 their baselines [S6, high]. The function holds only while Σ effects of u_i(t) ≥ effect of deficit(t). [authoring judgment]

## 16. Parameters and ranges
- class II haemorrhage, usually compensated | L_comp | 15 to 30 | percent of blood volume | [S1, high]
- loss survivable with intact sympathetic reflexes | L_reflex | about 30 to 40 | percent of blood volume | [S2, high]
- loss survivable without sympathetic reflexes | L_noreflex | about 15 to 20 | percent of blood volume | [S2, high]
- loss at which phase II sympathoinhibition typically appears | L_phaseII | about 30 | percent of blood volume | [S3, moderate]

## 17. Computational realization
A `Compensation` assertion attached to a function and a deficit, computed per time step. It produces the CompensationActive term of P002 Compensated [S6, high]. RT05 evaluates CompensationActive from at least two effector channels (for example heart rate and a vasoconstriction marker such as pulse pressure, skin perfusion or SVR), never heart rate alone. A fall in effort counts as relief only if the function stays in range and the deficit is reduced; a fall in effort with a falling function is passed to the P004 evaluator as possible decompensation. RT11 keeps the deficit obligation open while compensation is asserted (A07). [authoring judgment]

## 18. Predicate roles
- P002 Compensated(Z_t, Profile): this class supplies CompensationActive, one of three conjuncts with FunctionWithinTarget and DeficitPersists; P002 names BCSO:0065 in its release source [S6, high].
- P003 StrainedCompensation takes P002 as a conjunct, and P004 Decompensated is a transition out of it, so compensation is an indirect input to both [S6, high].

## 19. Executable check
`compensated(z, profile)` returns TRUE, FALSE or UNKNOWN. It refuses to return TRUE without a declared persisting deficit (that is homeostasis), refuses to derive CompensationActive from heart rate alone, and returns UNKNOWN, not FALSE, when the deficit term is missing (A12).

## 20. Falsifier
If removing the declared compensatory response (for example by ganglionic blockade in an experimental model) did not move the function out of its target while the deficit persisted, the response was not compensating.

## 21. Competency questions
- Is the function in range because of compensation, and against which deficit?
- Which effectors carry the compensation, and how close is each to its ceiling?
- Does a falling heart rate mean relief or failure?

## 22. Axiom bindings
- A07 Compensation distinction: compensation preserves output while the deficit persists, and does not entail recovery.
- A08 Health beyond output: in-range output under compensation is not health.
- A23 Recovery burden test: recovery is not inferred while output depends on compensatory burden.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, classes of haemorrhage (chapter/page not verified); verified 2026-12-18.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; circulatory shock (chapter/page not verified); verified 2026-12-18.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S4: Barcroft H, Edholm OG, McMichael J and Sharpey-Schafer EP, 1944, Posthaemorrhagic fainting: study by cardiac output and forearm flow, Lancet 243(6294):489 to 491, doi:10.1016/S0140-6736(00)74173-0; verified 2026-12-18.
- S5: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P002, P003, P004.

## 24. Known gaps and limitations
Finding from the case test: the gate run used heart rate above baseline as the CompensationActive and effort proxy, and at the phase II point (t = 35 min) the proxy fell to 11 percent, flipping P003 to FALSE while the patient decompensated. This record requires multi-channel effort; a profile must name the channels and thresholds. Finding for the RC-2.2 core, carried into RC-3.0: P002's source basis lists BCSO:0092 Common-cause failure alongside this class, which looks unrelated to compensation and may be a transcription error. "Preserves or restores" lets the class include partial restoration, which profiles must bound.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
