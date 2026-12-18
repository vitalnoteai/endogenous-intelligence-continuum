---
id: BCSO:0253
label: Outcome variable
module: M16
parent: BCSO:0173
constraints: A14, A46, A48, A49
predicates: none
links:
  - BCSOR:084 BCSO:0117 | the outcome role is declared in a causal model for a stated causal question
  - BCSOR:069 BCSO:0232 | ends at: the outcome is evaluated at a declared outcome horizon
  - BCSOR:018 BCSO:0024 | the outcome variable's definition, measure and timing are fixed in advance by an outcome specification
  - BCSOR:110 BCSO:0251 | role of: the outcome role is borne by a causal variable, which stays the bearer type
---
# BCSO:0253 Outcome variable

## 1. Identity
ID BCSO:0253, label Outcome variable, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent BCSO:0173 Role.
RC-3.0 definition: "A causal variable representing an outcome whose response to an exposure or mechanism is under study."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role: what a causal variable counts as when a stated question makes its response the one under study. RC-3.0 parents it to Role BCSO:0173, asserted relative to a causal model (A48), with Causal variable BCSO:0251 as the bearer type. [authoring judgment]

## 3. Scope and distinctions
An instance is the variable whose potential values under exposure levels are contrasted: death within 24 hours, death due to bleeding within 28 days, haemostasis achieved, or lactate clearance at 6 hours.
- Outcome specification BCSO:0024: the prespecified document that defines the outcome; the outcome variable is the model node it defines.
- Outcome realization BCSO:0233: what actually happened to a patient; under consistency it equals the counterfactual outcome for the exposure actually received.
- Counterfactual outcome BCSO:0260: the value under a specified exposure, possibly unobserved.
- Mediator BCSO:0255: lies between exposure and outcome. Test: is it the endpoint of the question, or on the way to it?
- Indicator BCSO:0099 or biomarker BCSO:0191 used as a surrogate: may be an outcome variable for one question but is not the clinical outcome.

## 4. Necessary conditions
- A declared causal question naming it as the response (A48).
- A declared horizon at which it is evaluated. Without a horizon, early and late mortality are silently mixed.
- An operational definition traceable to an outcome specification.

## 5. Required attributes
- `variable_ref`, `question_ref`, `outcome_spec_ref` (BCSO:0024), `horizon` (BCSO:0232), `value_domain`, `ascertainment_procedure`, `competing_events_policy`.

## 6. Connections
- is_a Role BCSO:0173 (RC-3.0 parent): the outcome role is asserted relative to a declared causal model, not held as a type of the variable.
- role of (BCSOR:110) BCSO:0251 Causal variable: the variable that bears the role in that model.
- has causal role (BCSOR:084) BCSO:0117 Causal model: the outcome role is model and question relative.
- ends at (BCSOR:069) BCSO:0232 Outcome horizon: 24 hours, 28 days, 6 months.
- constrained by (BCSOR:018) BCSO:0024 Outcome specification: definition fixed in advance.
- Incoming: Exposure variable BCSO:0252, Confounder BCSO:0254 and Mediator BCSO:0255 cause it; Counterfactual outcome BCSO:0260 is a value of it.

## 7. Domain profile bindings
Not warranted: the outcome role carries no code of its own; the clinical events that fill it (death, haemostasis) are coded in their own domain profiles.

## 8. Physiological exemplar
In CRASH-2 the primary outcome was in-hospital death within 4 weeks of injury, with cause of death (bleeding, vascular occlusion, multiorgan failure, head injury, other) as a key secondary classification [S1, high]. In PROPPR the primary outcomes were all-cause mortality at 24 hours and at 30 days [S2, high].

## 9. Failure and pathophysiology
Outcome choice fails when a surrogate is treated as the outcome. In haemorrhage, a heart rate falling back toward normal is not a valid outcome for recovery: heart rate can fall during phase II decompensation near 30 percent loss, so a "heart-rate improved" outcome can reward collapse [S3, moderate]. Horizon choice matters: PROPPR showed fewer exsanguination deaths at 24 hours in the 1:1:1 group without a significant difference in overall 30-day mortality, so different horizons support different claims [S2, moderate]. Competing events (death from head injury preventing death from bleeding) must be handled explicitly [S4, high].

## 10. Observables and measurement
Death and its timing are ascertained from records with time of injury and time of death; cause of death requires adjudication and is less reliable than all-cause death [S1, moderate]. Continuous outcomes (lactate in mmol/L) need procedure, unit and time (A42). [authoring judgment]

## 11. Temporal behaviour
Outcomes in haemorrhage cluster early: most bleeding deaths occur within hours of injury, so the horizon fixes which mechanism dominates [S1, moderate]. A late horizon dilutes an early effect with deaths from other causes. [authoring judgment]

## 12. Clinical reasoning use
Question: what endpoint, at what time, does the evidence speak to? Ignoring the class leads to citing a trial that improved haemostasis as if it improved 30-day survival, or citing a lactate change as if it were a survival benefit. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an outcome variable is the response being measured, and intervention evidence attaches to the exposure and the effect estimate, not to the outcome role.

## 14. Non-biological realization
The primary metric of an online controlled experiment (sessions per user over 14 days), with guardrail metrics as secondary outcomes [S5, high]. Mapping kind: identity/reuse; the outcome role is domain-neutral.

## 15. Mathematical representation
Y is a causal variable with potential values Y^a for each exposure level a, evaluated at horizon τ: Y^a(τ). For time-to-event outcomes, the estimand may be a risk by τ, F^a(τ) = P(T^a ≤ τ), with competing events declared [S4, high].

## 16. Parameters and ranges
- CRASH-2 primary outcome horizon | τ | 4 | weeks from injury | [S1, high]
- PROPPR primary outcome horizons | τ | 24 hours and 30 days | time from admission | [S2, high]

## 17. Computational realization
An `OutcomeRole` assertion `{variable_ref, question_ref, outcome_spec_ref, horizon, competing_events_policy}`. RT05 refuses an effect estimate whose outcome has no horizon or no specification, and refuses to re-label a surrogate as the primary outcome without an explicit surrogate-validity link. RT11 keeps an open obligation when the outcome horizon has not yet elapsed, so that an early value is not reported as final. [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0253. Outcome variables are not arguments of any UBSRL predicate; P009 Recovered and P010 ApparentRecovery assess realized states over a horizon, which is a different object from the outcome node of a causal model. [authoring judgment]

## 19. Executable check
`validate_outcome(y)` refuses an outcome without a horizon, without an outcome specification, or with competing events undeclared when the domain profile lists them. It refuses heart rate alone as a recovery outcome in a haemorrhage profile.

## 20. Falsifier
If effect estimates and decisions in haemorrhage were unchanged by the choice of horizon and by substitution of surrogates for clinical endpoints, the requirement to declare horizon and specification would be shown unnecessary.

## 21. Competency questions
- What endpoint, at what horizon, does this effect estimate refer to?
- Is this outcome a clinical endpoint or a surrogate, and is the surrogate validated?
- How are competing events handled?

## 22. Axiom bindings
- A14 Causal-claim burden: the outcome is defined only inside a declared model.
- A46 Outcome realization distinction: the outcome variable, its specification and its realization are distinct objects.
- A48 Causal role contextuality: outcome is a role relative to a question.
- A49 Estimand declaration: outcome and horizon are mandatory parts of an estimand.

## 23. Source register
- S1: CRASH-2 trial collaborators (Shakur H, Roberts I et al.), 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734), 23 to 32, doi:10.1016/S0140-6736(10)60835-5. Verified 2026-12-18.
- S2: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5), 471 to 482.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2), H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305. Verified 2026-12-18.
- S4: Hernán MA and Robins JM, 2020, Causal Inference: What If, Boca Raton: Chapman and Hall/CRC (citation form recommended by the authors; book available online), chapter 17, causal survival analysis; page not verified. Verified 2026-12-18.
- S5: Kohavi R, Tang D and Xu Y, 2020, Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing, Cambridge University Press, chapter 7, Metrics for Experimentation and the Overall Evaluation Criterion (starts p. 102), and chapter 21 on guardrail metrics (starts p. 219). Verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C031 reparented this class to Role (BCSO:0173), so the role is no longer presented as a type of variable and the tension with A48 is settled in the release; Causal variable (BCSO:0251) is the bearer type. The relation from an outcome variable to its specification has no dedicated BCSOR; BCSOR:018 constrained by is used. Surrogate validity has no class or relation in the release.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
