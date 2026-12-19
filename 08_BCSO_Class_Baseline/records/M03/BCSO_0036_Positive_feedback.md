---
id: BCSO:0036
label: Positive feedback
module: M03
parent: Feedback
constraints: A56
predicates: none
links:
  - BCSOR:025 BCSO:0091 | contributes to: positive feedback drives cascades
  - BCSOR:064 BCSO:0285 | maps to: positive feedback produces tipping points
  - BCSOR:025 BCSO:0074 | contributes to: positive feedback accelerates decompensation
---
# BCSO:0036 Positive feedback

## 1. Identity
ID BCSO:0036, label Positive feedback, module M03 Regulation & Control, RC-3.0 parent Feedback (BCSO:0034).
RC-3.0 definition: "Feedback whose action tends to amplify a deviation or process under the modeled conditions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A feedback flow with amplifying sign. Parent fits. [authoring judgment]

## 3. Scope and distinctions
- Negative feedback BCSO:0035: corrects deviation.
- Cascade BCSO:0091: a chain of failures; positive feedback is one engine of cascades.
- Not always harmful: coagulation amplification is useful positive feedback.

## 4. Necessary conditions
- A feedback flow.
- Its action amplifies deviation or process under the modeled conditions.

## 5. Required attributes
- As Feedback, plus `loop_gain`, `operating_range`, `limiting_mechanism` (what stops it).

## 6. Connections
- is_a BCSO:0034 Feedback (release parent).
- contributes to (BCSOR:025) BCSO:0091 Cascade: the lethal triad feeds itself.
- maps to (BCSOR:064) BCSO:0285 Tipping point: beyond some loss, amplification overwhelms correction.
- contributes to (BCSOR:025) BCSO:0074 Decompensation: falling coronary perfusion weakens the heart, which lowers pressure further.

## 7. Domain profile bindings
Not warranted: Positive feedback is a neutral control concept with no clinical code.

## 8. Physiological exemplar
Late haemorrhagic shock: falling arterial pressure lowers coronary perfusion, depressing cardiac contractility and lowering pressure further [S1, high]. The trauma lethal triad links hypothermia, acidosis and coagulopathy, each worsening the others [S2, high].

## 9. Failure and pathophysiology
Positive feedback is how compensated shock turns into irreversible shock: once amplifying loops dominate correcting ones, deterioration accelerates [S1, high].

## 10. Observables and measurement
Observed as accelerating deterioration: rising rate of fall in pressure, base deficit worsening faster despite treatment, temperature and coagulation tests worsening together [S2, moderate].

## 11. Temporal behaviour
Positive feedback produces accelerating, roughly exponential change until a limit is reached. [authoring judgment]

## 12. Clinical reasoning use
Recognizing an amplifying loop means intervening at its weakest link (warming, stopping bleeding, correcting coagulopathy together) rather than chasing one variable. [authoring judgment]

## 13. Intervention and pharmacological evidence
Damage control resuscitation targets the lethal triad simultaneously: haemorrhage control, warming and balanced blood products [Evidence: guideline] [S3, moderate].

## 14. Non-biological realization
Voltage collapse in a power system, where falling voltage raises current demand from constant-power loads and lowers voltage further. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
A loop with gain L where the closed-loop pole moves into the right half-plane (dx/dt = a x with a > 0 locally), giving exponential growth until nonlinear limits act. [S4, high]

## 16. Parameters and ranges
- core temperature below which trauma coagulopathy risk rises | T_core | below about 35 | °C | [S2, moderate]

## 17. Computational realization
A loop object with sign +1. RT05 flags any active positive loop whose limiting mechanism is not in place; RT11 raises an escalation obligation when the rate of deterioration is accelerating. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Positive feedback; it drives transitions that P004 Decompensated detects.

## 19. Executable check
`loop_sign(perturbation, response)` classifies as positive only when the response increases deviation within the declared range. It refuses a positive loop record with no declared limiting mechanism.

## 20. Falsifier
If the proposed amplifying loop is interrupted and deterioration continues at the same rate, the loop was not driving it.

## 21. Competency questions
- Is deterioration accelerating?
- Which amplifying loop is driving it, and where can it be broken?

## 22. Axiom bindings
- A56 Regime awareness: amplifying dynamics can cross regime boundaries that are not reversible.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; circulatory shock (chapter/page not verified); verified 2026-12-18.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S3: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23(98).
- S4: Strogatz SH, 2015, Nonlinear Dynamics and Chaos, 2nd edition, Westview Press.

## 24. Known gaps and limitations
The coronary-perfusion loop in shock is a textbook model; its quantitative importance in human haemorrhage is not well measured.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
