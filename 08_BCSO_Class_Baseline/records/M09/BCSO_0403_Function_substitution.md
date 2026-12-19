---
id: BCSO:0403
label: Function substitution
module: M09
parent: BCSO:0136
constraints: A07, A08, A23, A36
predicates: P002, P009
links:
  - BCSOR:039 BCSO:0026 | targets: the substitution is aimed at a functional loss the host cannot currently cover
  - BCSOR:015 BCSO:0046 | consumes: substitution consumes external resources (circuits, oxygen, staff time, blood products)
  - BCSOR:018 BCSO:0049 | constrained by: it can only be offered where the device, team and bed are available
  - BCSOR:098 BCSO:0288 | has hazard: the external system carries its own hazards (ventilator-induced lung injury, ECMO bleeding and thrombosis, line infection)
  - BCSOR:111 BCSO:0160 | inhibits: prolonged substitution can impede reconditioning of the host's own function (ventilator-induced diaphragm dysfunction)
---
# BCSO:0403 Function substitution

## 1. Identity
ID BCSO:0403, label Function substitution, module M09 Intervention & Treatment Logic, release parent BCSO:0136 Supportive intervention.
Release definition (RC-3.0 draft, Tier 1): "A supportive intervention in which an external system performs a function the host cannot currently sustain."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: an intervention during which an external system realizes a function on behalf of the host. Parent Supportive intervention fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the function, the external system, the fraction of the function it carries, and the host's own residual capacity: mechanical ventilation carrying gas exchange in ARDS; continuous renal replacement therapy carrying solute and fluid clearance in AKI; VA-ECMO carrying cardiac output in refractory cardiogenic shock; temporary pacing carrying rate.
- Compensation BCSO:0065: internal response of the host. Substitution is external; P002 states that external support does not count as compensation unless a profile says so [S5, high].
- Supportive intervention BCSO:0136 (parent): includes support that helps the host perform the function (vasopressors raise the host's own vascular tone). Substitution performs the function itself. Test: if the host's own effector stopped completely, would the function still be delivered? Dialysis yes; noradrenaline no.
- Corrective intervention BCSO:0135: removes the cause. Substitution removes nothing.
- Recovery process BCSO:0157: function restored in the host; under substitution the host may be no better.

## 4. Necessary conditions
- A function the host cannot currently sustain to its target.
- An external system that realizes that function.
- The host's own residual contribution is declared separately (possibly zero).

## 5. Required attributes
- `function_ref`, `external_system` and its settings, `fraction_supported` or the host's residual function, `start` and planned `destination` (recovery, transplant, palliation), `weaning_criteria`, `hazards[]`, `time` (A02).

## 6. Connections
- is_a Supportive intervention BCSO:0136 (release parent, M09).
- targets (BCSOR:039) BCSO:0026 Functional loss: loss of gas exchange, renal clearance or pump function.
- consumes (BCSOR:015) BCSO:0046 Resource: ECMO circuits, oxygen, staff, blood products.
- constrained by (BCSOR:018) BCSO:0049 Available capacity: ECMO-capable centres and beds.
- has hazard (BCSOR:098) BCSO:0288 Hazard: ventilator-induced lung injury, anticoagulation bleeding.
- inhibits (BCSOR:111) BCSO:0160 Reconditioning: disuse atrophy of the diaphragm under controlled ventilation.

## 7. Domain profile bindings
Not warranted: each substitution modality (ventilation, dialysis, ECMO) has its own procedure codes in a clinical profile, and the neutral class has no single code.

## 8. Physiological exemplar
VA-ECMO drains venous blood, oxygenates it and returns it to the arterial circulation, carrying both gas exchange and part or all of cardiac output; VV-ECMO carries gas exchange only and depends on the host's heart [S2, high]. In haemorrhagic or septic shock with ARDS, mechanical ventilation substitutes for the work of breathing and part of gas exchange, while the host's lungs remain injured [authoring judgment].

## 9. Failure and pathophysiology
Substitution fails by device failure, by its own harms (lung injury from high tidal volumes, bleeding and thrombosis on ECMO) [S2, high] [S3, high], and by masking: a normal PaO2 on ECMO says nothing about the host's lung. Prolonged controlled ventilation causes rapid diaphragm fibre atrophy, which then impedes weaning [S4, high]. The reasoning failure is reading the substituted function as the host's function, and so reading recovery where there is only support (A07, A23).

## 10. Observables and measurement
Two channels must be kept apart: delivered function by the device (ECMO blood flow L/min, sweep gas, ventilator minute ventilation, dialysis effluent mL/kg/h) and the host's native function (native cardiac output or pulsatility, spontaneous breathing trial, urine output and creatinine off dialysis) [S2, high] [authoring judgment].

## 11. Temporal behaviour
Substitution is a bridge with a declared destination: recovery, transplant or long-term device, or decision. It starts within minutes to hours, may last days to weeks, and ends through weaning trials that test native function [authoring judgment] [S2, high].

## 12. Clinical reasoning use
Question: which part of this function is the host doing, and which part is the machine doing? Ignoring the class reads supported function as recovery and delays recognizing that the host is not improving [authoring judgment].

## 13. Intervention and pharmacological evidence
Lung-protective ventilation with tidal volume about 6 mL/kg predicted body weight reduced mortality compared with 12 mL/kg in ARDS [Evidence: RCT] [S3, high]. ECMO for severe ARDS is a rescue substitution with substantial hazards, used in selected patients at experienced centres [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
A standby database replica taking over writes after the primary fails, or a human operator taking manual control when an autopilot disengages. The function is delivered, but the failed module is no better. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Delivered function y(t) = y_host(t) + y_ext(t), with y_ext ≥ 0 the externally realized part. Substitution fraction φ(t) = y_ext(t) / y(t). Recovery assessments use y_host, never y; a weaning trial estimates y_host by setting y_ext → 0 for a bounded interval [authoring judgment].

## 16. Parameters and ranges
- lung-protective tidal volume in ARDS | V_T | about 6 | mL/kg predicted body weight | [S3, high]
- tidal volume of the control arm that increased mortality | V_T,trad | 12 | mL/kg predicted body weight | [S3, high]

## 17. Computational realization
A `FunctionSubstitution` intervention that carries the function, the external system, the substitution fraction and the host's residual function as separate state variables. RT05 (semantic validator) refuses to feed substituted function into FunctionWithinTarget for P009 Recovered or into CompensationActive for P002; RT11 (monitor) tracks native function and weaning criteria; RT09 (assurance kernel) treats the external system's hazards as active hazards. [authoring judgment]

## 18. Predicate roles
- P002 Compensated: P002 says external support (BCSO:0136) does not count as CompensationActive unless the profile says so [S5, high]. Function substitution is the strongest case: it is input that must be excluded from CompensationActive, and it may make FunctionWithinTarget TRUE while the host is not compensating at all.
- P009 Recovered: recovery requires viability and criteria met without unacceptable dependence; a function delivered by substitution must not satisfy RecoveryCriteriaMet [S5, high]. Neither predicate names this class in its source basis; binding by authoring judgment.

## 19. Executable check
`substitution(intervention)` refuses an instance with no declared host residual function; refuses any recovery or compensation assessment that uses the total delivered function instead of the host's own; and refuses to close the intervention without a weaning trial result or a declared destination.

## 20. Falsifier
If the host's native function, measured by a weaning trial, were systematically equal to the total delivered function during substitution, the separation of host and external channels would be unnecessary for that modality.

## 21. Competency questions
- What fraction of this function is being done by the external system?
- Is the host improving underneath the support?
- What is the destination of this support, and what are its hazards?

## 22. Axiom bindings
- A07 Compensation distinction: function preserved by support is not recovery.
- A08 Health beyond output: in-range delivered function under substitution is not health.
- A23 Recovery burden test: recovery is not inferred while the function depends on the external system.
- A36 Reversibility awareness: some substitutions (ECMO cannulation) are high-consequence and hard to reverse; thresholds should reflect that.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/source/class_additions.csv, row BCSO:0403.
- S2: Brodie D and Bacchetta M, 2011, Extracorporeal membrane oxygenation for ARDS in adults, New England Journal of Medicine 365(20):1905 to 1914.
- S3: Acute Respiratory Distress Syndrome Network, 2000, Ventilation with lower tidal volumes as compared with traditional tidal volumes for acute lung injury and the acute respiratory distress syndrome, New England Journal of Medicine 342(18):1301 to 1308.
- S4: Levine S, Nguyen T, Taylor N et al., 2008, Rapid disuse atrophy of diaphragm fibers in mechanically ventilated humans, New England Journal of Medicine 358(13):1327 to 1335.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P002 and P009.

## 24. Known gaps and limitations
Release finding: the why_needed draft [S1, high] says earlier records flagged the undefined status of external support; P002 now settles it for compensation, but no class holds the state of depending on support. Support dependence BCSO:0440 (Tier 2) is that state (wanted link: BCSOR:024 causes or BCSOR:006 has state BCSO:0440, Tier 2); Bridging intervention BCSO:0413 and Weaning BCSO:0442 (Tier 2) are the natural neighbours (wanted links: BCSOR:044 precedes BCSO:0442; is_a overlap with BCSO:0413). Where the line falls between substitution and support (high-dose vasopressor, partial-support modes of ventilation) is a profile decision; the test in field 3 is authoring judgment. Relation wished for: "substitutes for / substituted by" between an external system and the host function.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
