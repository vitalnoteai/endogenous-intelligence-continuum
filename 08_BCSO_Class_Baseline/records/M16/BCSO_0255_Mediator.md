---
id: BCSO:0255
label: Mediator
module: M16
parent: BCSO:0173
constraints: A14, A48, A49
predicates: none
links:
  - BCSOR:084 BCSO:0117 | the mediator role is declared relative to an exposure, an outcome and a model
  - BCSOR:024 BCSO:0253 | under the declared model the mediator transmits influence onward to the outcome
  - BCSOR:001 BCSO:0116 | part of: a mediator is a step within the mechanism through which the exposure acts
  - BCSOR:110 BCSO:0251 | role of: the mediator role is borne by a causal variable, which stays the bearer type
---
# BCSO:0255 Mediator

## 1. Identity
ID BCSO:0255, label Mediator, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent BCSO:0173 Role.
RC-3.0 definition: "A variable lying on a modeled causal pathway through which an exposure affects an outcome."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role: what a causal variable counts as for one exposure-outcome pair on a declared path. RC-3.0 parents it to Role BCSO:0173, asserted relative to a causal model (A48), with Causal variable BCSO:0251 as the bearer type. [authoring judgment]

## 3. Scope and distinctions
An instance is a variable caused by the exposure that in turn causes the outcome under the model. In the haemorrhage model, oxygen delivery mediates the effect of blood loss on lactate; for tranexamic acid, fibrinolytic activity and volume of blood lost mediate the effect on death from bleeding [S3, high] [S4, moderate].
- Confounder BCSO:0254: a cause of exposure, not an effect of it.
- Collider BCSO:0256: caused by both exposure and outcome, not a cause of the outcome.
- Mechanism BCSO:0116: the organized set of entities and activities; a mediator is one variable within it.
- Intervention target BCSO:0139: often a mediator (fibrinolysis for tranexamic acid), but defined by the intervention's design, not by the causal question.
- Surrogate outcome: a mediator measured as if it were the outcome; it is valid only if the whole effect passes through it.

## 4. Necessary conditions
- The exposure influences it under the model.
- It influences the outcome under the model.
- It lies on a directed path from exposure to outcome. Remove the path and the role ends.

## 5. Required attributes
- `variable_ref`, `question_ref`, `path[]` from exposure through mediator to outcome, `time_index` between exposure and outcome, `measured`, `exposure_mediator_interaction` (declared, absent, unknown).

## 6. Connections
- is_a Role BCSO:0173 (RC-3.0 parent): the mediator role is asserted relative to a declared causal model, not held as a type of the variable.
- role of (BCSOR:110) BCSO:0251 Causal variable: the variable that bears the role in that model.
- has causal role (BCSOR:084) BCSO:0117 Causal model: the role is relative to model and question.
- causes (BCSOR:024) BCSO:0253 Outcome variable: the onward edge from mediator to outcome.
- part of (BCSOR:001) BCSO:0116 Mechanism: a mediator is a step within the mechanism.
- Incoming: Exposure variable BCSO:0252 and Causal effect BCSO:0261 are mediated by it.

## 7. Domain profile bindings
Not warranted: mediation is a path relation inside a stated causal question, and no external terminology codes a variable as a mediator.

## 8. Physiological exemplar
Blood loss lowers venous return and cardiac output, lowering oxygen delivery (DO2 = cardiac output × arterial oxygen content); when DO2 falls below the critical level, tissues shift to anaerobic metabolism and lactate rises [S3, high]. Here cardiac output and DO2 are mediators between blood loss and lactate. Heart rate is a node on a compensatory branch, not a faithful mediator of severity: it rises then may fall at the phase II switch near 30 percent loss [S5, moderate].

## 9. Failure and pathophysiology
Mediation reasoning fails by adjusting for a mediator when the total effect is wanted (this removes part of the effect), by reading a "direct effect" estimate as causal when mediator-outcome confounding is unaddressed, and by treating a surrogate mediator as the outcome [S2, high] [S1, high]. Adjusting for haemoglobin when estimating the effect of transfusion on survival would block part of the effect under study. [authoring judgment]

## 10. Observables and measurement
Mediators are observed with time stamps between exposure and outcome: cardiac output (L/min), arterial oxygen content (mL O2/dL), lactate (mmol/L), viscoelastic fibrinolysis measures [S3, high]. Mediation analysis needs the mediator measured before the outcome in each unit. [authoring judgment]

## 11. Temporal behaviour
A mediator is temporally between exposure and outcome; its latency sets when its signal is informative. DO2 changes within minutes of blood loss, lactate within tens of minutes [S3, moderate].

## 12. Clinical reasoning use
Question: through what does the exposure act, and does improving this intermediate mean improving the outcome? Ignoring the class leads to accepting interventions that normalize an intermediate (a blood pressure target, a lactate value) without evidence that the outcome follows. [authoring judgment]

## 13. Intervention and pharmacological evidence
Tranexamic acid's effect on death was specific to death due to bleeding, consistent with mediation through reduced fibrinolysis and blood loss, with no clear effect on other causes [Evidence: RCT] [S4, moderate]. Intervening on a mediator does not guarantee the outcome effect, because other paths may offset it [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
In a recommender experiment, a new algorithm raises click-through, which raises purchases; click-through mediates the effect on revenue, and a direct path (better items, same clicks) may also exist [authoring judgment]. Mapping kind: identity/reuse; the mediator role is domain-neutral.

## 15. Mathematical representation
With exposure A, mediator M and outcome Y, the natural direct effect is E[Y^{a, M^{a′}}] − E[Y^{a′, M^{a′}}] and the natural indirect effect is E[Y^{a, M^{a}}] − E[Y^{a, M^{a′}}]; they sum to the total effect [S6, high] [S7, high]. Identification requires no unmeasured exposure-outcome, exposure-mediator and mediator-outcome confounding, and no mediator-outcome confounder affected by the exposure [S1, high].

## 16. Parameters and ranges
- critical oxygen delivery threshold (approximate, adult) | DO2_crit | about 4 to 8 | mL O2/kg/min | [authoring judgment]

## 17. Computational realization
A `MediatorRole` assertion `{variable_ref, question_ref, path[], interaction_flag}`. RT05 refuses to include a declared mediator in the adjustment set of a total-effect estimate and refuses to label a direct or indirect effect identified unless the four no-confounding conditions are declared. RT08 uses mediator declarations to warn when a proposed intervention targets an intermediate whose link to the outcome is not established. [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0255. P018 MechanismMatched states that proxy improvement alone is insufficient; a mediator measured as a proxy is exactly the case that predicate guards, so mediator declarations are an indirect input to it. [authoring judgment]

## 19. Executable check
`check_mediator(dag, A, M, Y)` confirms a directed path A → M → Y. It refuses a total-effect adjustment set that contains M, refuses to report natural direct or indirect effects without declared confounding assumptions, and refuses to accept improvement in M as evidence of improvement in Y when the declared model has other paths.

## 20. Falsifier
If intervening to hold the declared mediator fixed left the exposure's effect on the outcome unchanged (for example, tranexamic acid reducing bleeding deaths equally when fibrinolysis was already fully inhibited), the mediator declaration would be wrong.

## 21. Competency questions
- Through which variables does this exposure affect this outcome?
- Has the analysis adjusted for a mediator while claiming a total effect?
- Does improving the intermediate warrant expecting the outcome to improve?

## 22. Axiom bindings
- A14 Causal-claim burden: a mediation claim holds only under a declared model.
- A48 Causal role contextuality: mediator is a role relative to a question.
- A49 Estimand declaration: total, natural direct and natural indirect effects are different estimands and must be named.

## 23. Source register
- S1: VanderWeele TJ, 2015, Explanation in Causal Inference: Methods for Mediation and Interaction, Oxford University Press; chapter/page not verified. Verified 2026-12-18.
- S2: Greenland S, Pearl J and Robins JM, 1999, Causal diagrams for epidemiologic research, Epidemiology 10(1), 37 to 48.
- S3: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, circulatory shock and oxygen transport chapters; chapter/page not verified. Verified 2026-12-18.
- S4: CRASH-2 trial collaborators (Shakur H, Roberts I et al.), 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734), 23 to 32, doi:10.1016/S0140-6736(10)60835-5. Verified 2026-12-18.
- S5: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2), H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305. Verified 2026-12-18.
- S6: Robins JM and Greenland S, 1992, Identifiability and exchangeability for direct and indirect effects, Epidemiology 3(2), 143 to 155.
- S7: Pearl J, 2001, Direct and indirect effects, Proceedings of the Seventeenth Conference on Uncertainty in Artificial Intelligence, 411 to 420.

## 24. Known gaps and limitations
The critical DO2 value is population and method dependent and graded low. RC-3.0 C031 reparented this class to Role (BCSO:0173), asserted relative to a causal model, so mediator status is no longer stated as an intrinsic type and the tension with A48 is settled in the release. BCSOR:001 part of is used for mediator-in-mechanism; a "lies on path of" relation would be more exact.
Source check 2026-12-18: the critical DO2 range (4 to 8 mL O2/kg/min) was not found in Guyton and Hall (S3); its basis is changed from [S3, low] to [authoring judgment] pending a primary source.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
