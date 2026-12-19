---
id: BCSO:0486
label: Intercurrent event
module: M16
parent: Event
constraints: A02, A46, A49
predicates: none
links:
  - BCSOR:118 BCSO:0482 | member of: each anticipated intercurrent event, with its handling strategy, is an attribute of the estimand
  - BCSOR:044 BCSO:0133 | follows: by definition it occurs after the intervention is initiated
  - BCSOR:105 BCSO:0435 | triggered by: an adverse event often triggers discontinuation or a switch of treatment
  - BCSOR:025 BCSO:0105 | contributes to: death or withdrawal can make the outcome unobservable or undefined
  - BCSOR:060 BCSO:0182 | recorded in: the event, its time and its type are logged so the estimand strategy can be applied
---
# BCSO:0486 Intercurrent event

## 1. Identity
ID BCSO:0486, label Intercurrent event, module M16 Causal, Counterfactual & Transport Semantics, release parent Event (upper level), RC-3.0 Tier 3.
Definition: "An event occurring after intervention initiation that affects either the interpretation or the existence of outcome measurements (ICH E9(R1))."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An event in a unit's history, typed by its relation to an estimand. Parent Event fits; whether an occurrence is intercurrent depends on the outcome under study. [authoring judgment]

## 3. Scope and distinctions
Instances: treatment discontinuation, switching, use of rescue medication, death before the outcome is measured, terminal events that make the outcome undefined [S1, high]. In a vasopressor trial: rescue with a second vasopressor, cessation for arrhythmia, death before day 28 when the outcome is vasopressor-free days. [authoring judgment]
- Adverse event BCSO:0435: a harm; it is intercurrent only when it changes treatment or the outcome's existence.
- Missingness BCSO:0105: data not collected; an intercurrent event can cause missing data, but missing data after withdrawal from follow-up without a treatment change is not itself intercurrent [S1, high].
- Override BCSO:0176: an authorized departure from a default; a clinician overriding protocol therapy is one source of intercurrent events.
- Precipitating event BCSO:0085: triggers a condition, before intervention; intercurrent events occur after initiation.

## 4. Necessary conditions
- Occurs after the intervention is initiated.
- Affects the interpretation of the outcome (for example rescue medication) or its existence (for example death).
- Is defined relative to a declared outcome and estimand. Remove the estimand and the event is merely an event.

## 5. Required attributes
- `unit_ref`, `event_type` (discontinuation, switch, rescue, death, other terminal), `time` relative to initiation, `outcome_ref` affected, `estimand_ref`, `strategy` applied (treatment policy, hypothetical, composite variable, while on treatment, principal stratum), `cause` (if known), `source_record`.

## 6. Connections
- is_a Event (release parent, upper level).
- member of (BCSOR:118) BCSO:0482 Estimand.
- follows (BCSOR:044) BCSO:0133 Intervention.
- triggered by (BCSOR:105) BCSO:0435 Adverse event.
- contributes to (BCSOR:025) BCSO:0105 Missingness.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.

## 7. Domain profile bindings
Regulatory trials profile: ICH E9(R1) addendum on estimands [S1, high]. No terminology code identifies the class.

## 8. Physiological exemplar
In a septic-shock trial comparing a vasopressor strategy with usual care, a patient on noradrenaline needs rescue vasopressin on day 2 and dies on day 6. For a 28-day mortality estimand the death is the outcome, and rescue is intercurrent: under treatment policy the death counts against the assigned arm regardless of rescue; under a hypothetical strategy the analysis estimates what would have happened without rescue [S1, high]. For a vasopressor-free-days outcome, death is itself intercurrent and is usually handled by a composite strategy (death scores as zero free days). [authoring judgment]

## 9. Failure and pathophysiology
Failures: intercurrent events handled implicitly by the missing-data method (for example last observation carried forward), so the analysis answers a different question from the one stated; strategies chosen after unblinding; death treated as censoring when the outcome is non-fatal, which estimates an effect in an unreal world [S1, high] [S2, high].

## 10. Observables and measurement
Each event's type, time and relation to treatment, ascertained from case report forms, drug administration records and vital status; counts and timing by arm [S1, high].

## 11. Temporal behaviour
Occurs at any time between initiation and outcome horizon; its timing relative to outcome assessment determines whether a while-on-treatment strategy captures a useful interval. [authoring judgment]

## 12. Clinical reasoning use
Question: what happened after treatment started that changes what the outcome means, and how did the analysis handle it? The error from ignoring it is reading a hypothetical-strategy estimate as what a treatment policy achieves, or the reverse [S1, high].

## 13. Intervention and pharmacological evidence
Rescue medication, discontinuation for adverse effects and switching are the usual intervention-related intercurrent events; guidance requires their handling to be specified in the estimand before analysis [Evidence: guideline] [S1, high].

## 14. Non-biological realization
In an evaluated episode of an AI system: abstention, fallback to a rule-based system or a human override occurring after the system started acting, which changes what the episode's success metric means; the evaluation must state whether it scores the deployed policy including fallbacks (treatment policy) or the model alone (hypothetical). Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For unit i with initiation at t_0, event E_i at time t_E with t_0 < t_E ≤ t_H affects Y_i(t_H). Strategy s maps (E_i, Y_i) to an analysed variable: treatment policy Y_i; composite g(E_i, Y_i); while on treatment Y_i(min(t_E, t_H)); hypothetical Y_i^{no E} (counterfactual); principal stratum restricts to {i : E_i(a) = E_i(a') = 0} [S1, high].

## 16. Parameters and ranges
- ICH E9(R1) intercurrent-event strategies | n_strategies | 5 | strategies | [S1, high]
- time of event from initiation | t_E | event-specific, between 0 and outcome horizon | days | [authoring judgment]

## 17. Computational realization
An `IntercurrentEvent` in RT06 (event-sourced state store) typed against the estimand's declared list. RT05 (semantic validator) refuses an analysis whose handling of an event type differs from the estimand's strategy; RT11 (monitor) flags an event type that occurs but was not anticipated in the estimand. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Intercurrent event in its source basis; it can reopen reassessment under P017 through the adverse or nonresponse events that cause it, not directly.

## 19. Executable check
`classify_intercurrent(event, estimand)` returns the strategy to apply. It refuses an event dated before initiation, refuses an event type with no strategy in the estimand, and refuses death treated as censoring for a non-fatal outcome unless the estimand says hypothetical.

## 20. Falsifier
If analyses of the same trial under different intercurrent-event strategies always gave the same estimate, the distinction among strategies, and so the class, would carry no information.

## 21. Competency questions
- Which intercurrent events occurred, when and in which arm?
- Which strategy did the estimand specify for each, and did the analysis follow it?
- Does the reported effect answer a treatment-policy or a hypothetical question?

## 22. Axiom bindings
- A02 State-time binding: the event's time relative to initiation and outcome defines it.
- A46 Outcome realization distinction: the event changes the outcome realization or its assessment, which stay distinct from the outcome specification.
- A49 Estimand declaration: the estimand declares how each intercurrent event is handled.

## 23. Source register
- S1: International Council for Harmonisation, 2019, E9(R1) Addendum on Estimands and Sensitivity Analysis in Clinical Trials to the Guideline on Statistical Principles for Clinical Trials (Step 4, November 2019).
- S2: National Research Council, 2010, The Prevention and Treatment of Missing Data in Clinical Trials, National Academies Press.

## 24. Known gaps and limitations
Release finding: definition and parent fit; Estimand BCSO:0482 asked for has member BCSO:0486, written here as member of. The class is relational (an event is intercurrent only for a given outcome), which the parent Event does not express; the record makes the estimand reference a required attribute. No relation says an event "affects the interpretation of" an outcome (wanted relation, event to outcome specification). BCSOR:025 contributes to Missingness reads causally into an information entity, loosely. Sources cited from knowledge, not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
