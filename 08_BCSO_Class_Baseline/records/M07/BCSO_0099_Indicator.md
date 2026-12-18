---
id: BCSO:0099
label: Indicator
module: M07
parent: Information content entity
constraints: A03, A15, A45
predicates: P018
links:
  - BCSOR:029 BCSO:0113 | an indicator is used as evidence for a hypothesis about state, mechanism, risk or outcome
  - BCSOR:035 BCSO:0115 | an indicator helps separate competing hypotheses
  - BCSOR:010 BCSO:0029 | the indicator's inputs are read by sensors
  - BCSOR:007 BCSO:0017 | an indicator is built from one or more state variables
  - BCSOR:072 BCSO:0223 | an indicator is often read as a trend, not a single value
---
# BCSO:0099 Indicator

## 1. Identity
ID BCSO:0099, label Indicator, module M07 Observation & Evidence, RC-3.0 parent Information content entity.
RC-3.0 definition: "A variable or pattern used as evidence about a state, mechanism, risk, or outcome."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a declared variable or pattern with an evidential use. Parent fits. The indicator is the definition (shock index = heart rate / systolic pressure); its values arrive in measurement records. [authoring judgment]

## 3. Scope and distinctions
An instance is a named variable or pattern together with what it is evidence about: shock index as evidence of hypovolaemic shock and transfusion need; arterial lactate as evidence of inadequate oxygen delivery; base deficit as evidence of shock severity.
- State variable BCSO:0017: characterises state; an indicator is used as evidence about it or about something else. Heart rate is a state variable; heart rate used to flag shock is an indicator.
- Biomarker BCSO:0191: the subclass measured in biological material (lactate, troponin).
- Manifestation BCSO:0095: the consequence in the world; an indicator is the variable chosen to read it.
- Finding BCSO:0098: an interpreted instance; the indicator is the general variable.
- Evidence item BCSO:0100: one value of an indicator offered for a proposition.

## 4. Necessary conditions
- A declared variable or pattern with a computable definition.
- A declared target: the state, mechanism, risk or outcome it is evidence about.
- An evidential relation to that target, at least associational, with known direction. Without a target, it is just a variable.

## 5. Required attributes
- `definition` (formula or pattern rule), `inputs[]` (state variables), `target` (state, mechanism, risk or outcome), `direction`, `thresholds` with their source population (A45), `scale`, `performance` (sensitivity, specificity or calibration where known), `validity_profile` (population and setting), `time` window.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- evidence for (BCSOR:029) BCSO:0113 Hypothesis: a shock index of 1.2 supports the hypothesis of significant haemorrhage.
- discriminates among (BCSOR:035) BCSO:0115 Differential set: lactate with a normal pressure separates occult hypoperfusion from simple tachycardia.
- sensed by (BCSOR:010) BCSO:0029 Sensor: ECG and cuff supply the shock index inputs.
- has state variable (BCSOR:007) BCSO:0017 State variable: heart rate and systolic pressure.
- has trend (BCSOR:072) BCSO:0223 Trend: lactate clearance over hours is more informative than one value.
- Incoming: Biomarker BCSO:0191 is its subclass; Sensor BCSO:0029 distinguishes itself from this class.

## 7. Domain profile bindings
Not warranted: indicators are composite declared variables, and composite indices such as shock index lack a single stable external code.

## 8. Physiological exemplar
Shock index (heart rate divided by systolic pressure) of 1.0 or more marks a sharp rise in transfusion need in trauma patients, and shock index groups were proposed as a simpler alternative to the ATLS vital-sign classes [S1, moderate]. Base deficit classes (2 or less, more than 2 to 6, more than 6 to 10, more than 10 mmol/L) tracked transfusion need in the same registry [S2, moderate]. Arterial lactate above about 2 mmol/L indicates tissue hypoperfusion in shock [S3, high].

## 9. Failure and pathophysiology
Indicators fail when used outside the population that validated them, when the input is masked (beta blockade lowers heart rate and so the shock index), when the indicator is targeted as if it were the state (a proxy treated as the goal), and when association is read as mechanism (A15) [S1, moderate] [authoring judgment]. Heart rate alone is not a valid indicator of control effort: it falls at phase II decompensation near 30 percent loss [S4, moderate]. Lactate also rises with adrenergic stimulation, liver failure and some drugs, so a raised lactate is not proof of hypoperfusion [S3, high].

## 10. Observables and measurement
The indicator's inputs are measured; the indicator is computed. Its performance is measured by discrimination (area under the ROC curve), calibration and threshold-specific sensitivity and specificity in a named population [authoring judgment].

## 11. Temporal behaviour
Each indicator inherits the time scale of its inputs: shock index changes beat to beat with heart rate and with each pressure reading; lactate changes over tens of minutes to hours; base deficit similarly [S3, high]. Trends usually carry more information than single values. [authoring judgment]

## 12. Clinical reasoning use
Question: what does this number tell me about the state I cannot see directly, and how reliably? The error from ignoring the class is treating the indicator as the state: normalising the indicator becomes the goal, and the underlying deficit is left untreated (proxy improvement). [authoring judgment]

## 13. Intervention and pharmacological evidence
In septic shock, a trial comparing resuscitation targeted at capillary refill time with resuscitation targeted at lactate did not show a statistically significant difference in 28-day mortality, so neither indicator is established as the superior target [Evidence: RCT] [S5, moderate]. Guidelines suggest guiding resuscitation toward lowering an elevated lactate, as a weak recommendation [Evidence: guideline] [S6, moderate].

## 14. Non-biological realization
Error-budget burn rate in site reliability engineering, used as evidence that a service is at risk of breaching its objective. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
I(t) = g(x₁(t), …, x_k(t)) over input state variables; evidential strength for target H at threshold τ given by LR⁺(τ) = sens(τ) / (1 − spec(τ)). Shock index SI = HR / SBP. [S1, moderate]

## 16. Parameters and ranges
- shock index without shock | SI_0 | below 0.6 | dimensionless | [S1, moderate]
- shock index marking moderate to severe shock | SI_1 | 1.0 or more | dimensionless | [S1, moderate]
- base deficit class II lower bound | BD_II | more than 2 | mmol/L | [S2, moderate]
- base deficit class IV lower bound | BD_IV | more than 10 | mmol/L | [S2, moderate]
- arterial lactate upper limit of normal | Lac_uln | about 2 | mmol/L | [S3, high]

## 17. Computational realization
An `Indicator` definition in RT03 (ontology and profile resolver), with its formula, inputs, thresholds and validity population. RT05 (semantic validator) computes values from measurement records and refuses to evaluate an indicator outside its declared validity profile without a flag. RT08 (planner) may not choose an action whose only rationale is moving an indicator (P018). RT11 (monitor) tracks indicator trends. [authoring judgment]

## 18. Predicate roles
- P018 MechanismMatched(intervention, hypothesis, Profile): its last clause, "proxy improvement alone is insufficient", takes indicators as the proxy; an intervention justified only by moving an indicator fails P018 [S7, high]. The release source basis of P018 names BCSO:0133 and BCSO:0114, not this class, so the binding is by role.

## 19. Executable check
`evaluate_indicator(i, records, profile)` refuses to compute when any input lacks a unit or time, refuses to apply a threshold validated in another population unless the profile declares it transportable, and refuses to set a state variable from an indicator value alone (A03).

## 20. Falsifier
If, in the declared validity population, the indicator's value did not differ between instances with and without the target state (area under the ROC curve near 0.5), it is not an indicator of that target.

## 21. Competency questions
- What state, mechanism or outcome is this indicator evidence about, and in which population was that shown?
- Are any inputs masked (drug, pacing, compensation) so that the indicator underreads?
- Is the proposed intervention aimed at the indicator or at the mechanism?

## 22. Axiom bindings
- A03 Observation-state separation: the indicator is evidence about a state, not the state.
- A15 Association non-equivalence: an indicator's association with an outcome does not make it a cause or a target.
- A45 Reference contextuality: thresholds name the population and method that produced them.

## 23. Source register
- S1: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S2: Mutschler M et al., 2013, Renaissance of base deficit for the initial assessment of trauma patients: a base deficit-based classification for hypovolemic shock developed on data from 16,305 patients derived from the TraumaRegister DGU, Critical Care 17(2):R42.
- S3: Vincent JL and De Backer D, 2013, Circulatory shock, New England Journal of Medicine 369(18):1726 to 1734.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S5: Hernández G et al., 2019, Effect of a resuscitation strategy targeting peripheral perfusion status vs serum lactate levels on 28-day mortality among patients with septic shock: the ANDROMEDA-SHOCK randomized clinical trial, JAMA 321(7):654 to 664.
- S6: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S7: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P018.

## 24. Known gaps and limitations
The release definition does not say whether an indicator is the variable or its value; this record takes it as the declared variable and leaves values to measurement records. The release relation set has no "proxy for" or "indicator of" relation that would link an indicator to the specific state it stands for; evidence for (BCSOR:029) targets a hypothesis, not a state, so the link to state is indirect.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
