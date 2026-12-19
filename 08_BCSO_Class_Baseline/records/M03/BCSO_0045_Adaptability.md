---
id: BCSO:0045
label: Adaptability
module: M03
parent: System quality
constraints: A33, A39
predicates: none
links:
  - BCSOR:005 BCSO:0038 | realized in: adaptability is realized in adaptive control
  - BCSOR:005 BCSO:0040 | realized in: adaptability is realized in allostatic adaptation
  - BCSOR:015 BCSO:0046 | consumes: adapting consumes resources
---
# BCSO:0045 Adaptability

## 1. Identity
ID BCSO:0045, label Adaptability, module M03 Regulation & Control, RC-3.0 parent System quality.
RC-3.0 definition: "Ability to modify behavior, structure, policy, or internal state to preserve viability or function under changing conditions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A system quality: capacity to change itself. Parent "System quality" is upper level. [authoring judgment]

## 3. Scope and distinctions
- Robustness BCSO:0044: preserve function without changing; adaptability is preserving it by changing.
- Adaptive control BCSO:0038 and Allostatic adaptation BCSO:0040: processes that realize adaptability.
- Adaptation BCSO:0064: an instance of change; adaptability is the capacity.

## 4. Necessary conditions
- Capacity to modify behaviour, structure, policy or internal state.
- In service of viability or function under changed conditions.

## 5. Required attributes
- `modifiable_elements[]`, `conditions_class`, `rate_limits`, `cost`.

## 6. Connections
- is_a System quality (release parent, upper level).
- realized in (BCSOR:005) BCSO:0038 Adaptive control: baroreflex resetting.
- realized in (BCSOR:005) BCSO:0040 Allostatic adaptation: perfusion reprioritization.
- consumes (BCSOR:015) BCSO:0046 Resource: adaptation costs energy and substrates.

## 7. Domain profile bindings
Not warranted: Adaptability is a neutral capacity with no clinical code.

## 8. Physiological exemplar
After haemorrhage, the body changes its own state over hours to weeks: plasma volume is restored by refill and renal retention, and red cell mass by erythropoietin-driven erythropoiesis, with reticulocytosis appearing within days [S1, high].

## 9. Failure and pathophysiology
Reduced adaptability (chronic kidney disease limiting erythropoietin, frailty) slows recovery and leaves the patient exposed to a second hit for longer [S1, moderate].

## 10. Observables and measurement
Adaptation is tracked through slow variables: reticulocyte count (percent or ×10^9/L), haemoglobin recovery (g/L over days), and weight and fluid balance [S1, high].

## 11. Temporal behaviour
Adaptability works on slower scales than regulation: hours (volume), days to weeks (red cell mass) [S1, high].

## 12. Clinical reasoning use
Planning discharge after a bleed depends on how fast this patient can adapt; a patient with poor marrow or renal function needs longer follow-up of haemoglobin. [authoring judgment]

## 13. Intervention and pharmacological evidence
Iron supplementation supports red cell recovery after blood loss when iron is deficient [Evidence: expert consensus] [S2, moderate].

## 14. Non-biological realization
A software platform that reconfigures capacity under load; mapping kind heuristic, TM0. [authoring judgment]

## 15. Mathematical representation
A system with parameters θ(t) that evolve on a slow time scale, dθ/dt = g(x, θ), to keep x within K under changing conditions. [authoring judgment]

## 16. Parameters and ranges
- time to reticulocyte response after acute blood loss | t_retic | about 3 to 7 | days | [S1, moderate]

## 17. Computational realization
A property of the runtime model: which elements are modifiable and at what rate. RT11 schedules follow-up observations matched to adaptation time scales; any adaptation of the runtime's own policies goes through governance (A33). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Adaptability; its realizations affect reserve and recovery predicates through M04 and M10 classes.

## 19. Executable check
`declare_adaptability(elements, conditions, rates)` refuses an adaptability claim with no modifiable element or no conditions class.

## 20. Falsifier
If the declared modifiable elements do not change when conditions change within the declared class, the system is not adaptable in that respect.

## 21. Competency questions
- How quickly can this patient rebuild what was lost?
- What limits that rate?

## 22. Axiom bindings
- A33 No hidden semantic mutation: adaptation of governed systems is not silent.
- A39 Model-error allowance: adaptation implies changing conditions the model must represent.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; red blood cells and erythropoiesis (chapter/page not verified); verified 2026-12-18.
- S2: Shander A et al., 2023, Recommendations from the International Consensus Conference on Anemia Management in Surgical Patients (ICCAMS), Annals of Surgery 277(4), 581 to 590, doi:10.1097/SLA.0000000000005721 (modified RAND Delphi expert consensus; published online 2022); verified 2026-12-18.

## 24. Known gaps and limitations
The release definition joins structural change and policy change; the record does not separate them.
Source check 2026-12-18: ICCAMS (S2) is a modified Delphi consensus, so its field 13 evidence tag is corrected from guideline to expert consensus; Annals of Surgery 277(4), 581 to 590, DOI added.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
