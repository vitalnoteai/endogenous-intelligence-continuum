---
id: BCSO:0163
label: Recurrence risk
module: M10
parent: Risk
constraints: A12, A45, A53
predicates: none
links:
  - BCSOR:066 BCSO:0232 | has boundary condition: a recurrence risk holds only for a declared outcome horizon
  - BCSOR:027 BCSO:0084 | moderated by: predisposing factors change the size of the risk
  - BCSOR:027 BCSO:0086 | moderated by: maintaining factors still present raise the risk
  - BCSOR:032 BCSO:0104 | has uncertainty: the risk estimate carries an explicit uncertainty
---
# BCSO:0163 Recurrence risk

## 1. Identity
ID BCSO:0163, label Recurrence risk, module M10 Response, Recovery & Prevention, RC-3.0 parent Risk.
RC-3.0 definition: "Risk specifically concerning recurrence of a previously manifested dysfunction or failure mode."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a probability (or rate) of a specified recurrence over a horizon, for a defined individual or population. Parent Risk BCSO:0129 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the prior dysfunction, the recurrence event, a horizon and the population or individual, with an estimate and its uncertainty: probability of peptic ulcer rebleeding within 72 hours after endoscopic haemostasis of a Forrest IIa ulcer.
- Risk BCSO:0129: risk of any event. Recurrence risk is restricted to recurrence of something already manifested. Test: has this dysfunction already occurred in this system?
- Prognosis BCSO:0128: forecast of the whole course; recurrence risk is one component.
- Recurrence BCSO:0162: the event; recurrence risk is the forecast of it.
- Residual deficit BCSO:0161 and Recovery debt BCSO:0171: contributors to the risk, not the risk.

## 4. Necessary conditions
- A previously manifested dysfunction or failure mode.
- A defined recurrence event (by BCSO:0162's criteria).
- A horizon. Risk without a horizon is not interpretable.
- A reference population or individual model.

## 5. Required attributes
- `prior_dysfunction_ref`, `event_definition`, `horizon`, `estimate` (probability or rate), `uncertainty`, `model_or_source`, `reference_population` (A45), `scale` (individual or population, A53), `modifiers[]`, `assessed_at`.

## 6. Connections
- is_a Risk BCSO:0129 (release parent, M08).
- has boundary condition (BCSOR:066) BCSO:0232 Outcome horizon.
- moderated by (BCSOR:027) BCSO:0084 Predisposing factor: anticoagulation, age, comorbidity.
- moderated by (BCSOR:027) BCSO:0086 Maintaining factor: persistent Helicobacter pylori infection, continued NSAID use.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- Incoming: Recurrence-prevention BCSO:0164 reduces it (BCSOR:052); Residual deficit BCSO:0161 and Recovery debt BCSO:0171 contribute to it.

## 7. Domain profile bindings
Not warranted: recurrence risk is a model output whose codes and scores belong to each condition profile, so no single external code applies to the neutral class.

## 8. Physiological exemplar
Rebleeding risk after peptic ulcer bleeding varies with endoscopic stigmata, from about 55 percent for active bleeding to about 5 percent for a clean base without endoscopic therapy [S1, moderate]. Ongoing Helicobacter pylori infection and continued NSAID use are maintaining factors that raise long-term recurrence; eradication and NSAID avoidance lower it [S2, high].

## 9. Failure and pathophysiology
Estimates fail when the reference population differs from the patient (A45), when the horizon is unstated, or when maintaining factors are not recorded [S2, high] [authoring judgment]. The reasoning failure is treating a population risk as the individual's certain fate, or a low risk as zero.

## 10. Observables and measurement
Not measured directly; estimated from a model or cohort with inputs such as endoscopic stigmata, haemodynamics at presentation, comorbidity scores, H. pylori status, medication use [S1, moderate] [S2, high].

## 11. Temporal behaviour
Usually highest soon after the qualifying period and falling with time; for peptic ulcer rebleeding most risk falls within the first days after haemostasis [S2, high]. The estimate must be updated as modifiers change.

## 12. Clinical reasoning use
Question: how likely is this to come back, over what period, and what drives that? It sets monitoring intensity, length of stay and the strength of prevention. Ignoring it produces uniform discharge plans for very different risks [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: interventions do not act on the risk estimate itself but on its causes; the evidence is recorded in Recurrence-prevention BCSO:0164.

## 14. Non-biological realization
Probability that a closed software defect reopens within 30 days, estimated from module churn and whether the root cause was fixed or only worked around [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
R(H | x) = P(T_rec ≤ H | x, recovered at t_0), with T_rec the time to recurrence after the qualifying period and x the modifiers; estimated by a survival model, h(t | x) = h_0(t)·exp(βᵀx), reported with an interval. [authoring judgment]

## 16. Parameters and ranges
- rebleeding risk without endoscopic therapy, active ulcer bleeding | p_active | about 55 | percent | [S1, moderate]
- rebleeding risk without endoscopic therapy, clean-based ulcer | p_clean | about 5 | percent | [S1, moderate]

## 17. Computational realization
A `RecurrenceRisk` estimate with model, horizon, population and uncertainty. RT05 (semantic validator) refuses an estimate with no horizon or reference population; RT08 (planner) uses it to set surveillance intensity and to weigh prevention options; RT11 (monitor) recomputes it when modifiers change [S3, high]. [authoring judgment]

## 18. Predicate roles
No release predicate names Recurrence risk in its source basis. It sets the surveillance horizon and intensity used when evaluating P011 Recurrence, and can enter P009's Robustness term where a profile defines robustness as low recurrence risk [S4, high]. [authoring judgment]

## 19. Executable check
`recurrence_risk(prior, event, horizon, model)` refuses an estimate with no horizon, no prior manifested dysfunction, or no reference population; it refuses a point estimate with no uncertainty and treats missing modifiers as UNKNOWN, not absent.

## 20. Falsifier
If observed recurrence rates in groups the model ranks as high risk are no higher than in groups it ranks as low risk (no discrimination), or differ widely from the predicted rates (poor calibration), the estimate is not a valid recurrence risk.

## 21. Competency questions
- What is the chance this dysfunction recurs within the declared horizon, and how sure are we?
- Which modifiable factors drive it?
- Does it justify more surveillance or stronger prevention?

## 22. Axiom bindings
- A12 Uncertainty explicitness: missing modifiers and model uncertainty are explicit.
- A45 Reference contextuality: the estimate names the population or model it comes from.
- A53 Scale binding: individual and population risk are kept distinct.

## 23. Source register
- S1: Laine L and Peterson WL, 1994, Bleeding peptic ulcer, New England Journal of Medicine 331(11):717 to 727.
- S2: Laine L, Barkun AN, Saltzman JR, Martel M and Leontiadis GI, 2021, ACG Clinical Guideline: Upper Gastrointestinal and Ulcer Bleeding, American Journal of Gastroenterology 116(5):899 to 917.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P009 and P011.

## 24. Known gaps and limitations
The release relation set has no link from a risk to the event it concerns, so recurrence risk cannot point at BCSO:0162 directly; the tie is carried by the definition. The pooled stigmata figures predate modern endoscopic therapy and are graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
