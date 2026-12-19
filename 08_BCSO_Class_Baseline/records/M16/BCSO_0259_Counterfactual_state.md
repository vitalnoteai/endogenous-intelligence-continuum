---
id: BCSO:0259
label: Counterfactual state
module: M16
parent: Information content entity
constraints: A02, A03, A12, A14, A39
predicates: none
links:
  - BCSOR:018 BCSO:0117 | a counterfactual state is defined only relative to a declared causal model and is no more valid than that model
  - BCSOR:007 BCSO:0251 | a counterfactual state is characterized by the values of causal variables under the alternative
  - BCSOR:020 BCSO:0133 | the counterfactual state is the state that would follow a specified alternative intervention
  - BCSOR:032 BCSO:0104 | a counterfactual state is a model output and carries explicit uncertainty
---
# BCSO:0259 Counterfactual state

## 1. Identity
ID BCSO:0259, label Counterfactual state, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A modeled state that would obtain under a specified alternative intervention, exposure, policy, or condition."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a model-generated description of a state that did not (or has not yet) occurred. It is not a System state BCSO:0016, which is a configuration of the real system. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a modelled whole-state description under a named alternative: the predicted MAP, cardiac output, lactate and blood volume of a bleeding patient at 30 minutes had a 1:1:1 transfusion been started at 10 minutes instead of crystalloid.
- System state BCSO:0016: the actual, time-indexed configuration; a counterfactual state is about it, not it (A03 in spirit).
- Counterfactual outcome BCSO:0260: one outcome variable's value under the alternative; the state covers the declared set of variables.
- Prognosis BCSO:0128: prediction under the current course (no intervention change specified); a counterfactual state requires a specified alternative.
- Expected response BCSO:0147: the predicted change if a hypothesized mechanism is right; often derived from a counterfactual state, but tied to an intervention plan and monitoring.
- Target state BCSO:0018: a desired state, not a modelled consequence of an alternative.

## 4. Necessary conditions
- A declared causal model generating it. Without a model, it is speculation.
- A specified alternative (intervention, exposure, policy or condition) with timing.
- A time index for the state (A02).
- A representation of uncertainty (A12).

## 5. Required attributes
- `model_ref` and version, `alternative` (what is set, to what, when), `reference_world` (actual history conditioned on), `time_index`, `variables{}` with values, `uncertainty`, `assumptions_ref[]`, `validity_domain`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0117 Causal model: the state is only as valid as the model.
- has state variable (BCSOR:007) BCSO:0251 Causal variable: the variables whose values it gives.
- responds to (BCSOR:020) BCSO:0133 Intervention: the alternative action whose consequence it describes.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the model output's uncertainty.
- Incoming: Counterfactual outcome BCSO:0260 is part of it.

## 7. Domain profile bindings
Not warranted: a counterfactual state is a model output, and no external clinical terminology codes hypothetical states under alternative interventions.

## 8. Physiological exemplar
A mechanistic circulatory model (heart, arterial and venous compartments, baroreflex) fitted to a patient's observed course after haemorrhage can generate the state that would follow a transfusion or a vasopressor started at a given time: MAP, cardiac output, venous volume and an oxygen-delivery estimate [S1, moderate]. The baroreflex arm of such a model must reproduce the non-monotone heart-rate response, including the fall at the phase II switch near 30 percent loss, or its counterfactual heart rates will be wrong [S2, moderate].

## 9. Failure and pathophysiology
Counterfactual states fail when the model omits a mechanism that the alternative would engage (a model without dilutional coagulopathy will overstate the benefit of large crystalloid volumes), when the alternative lies outside the conditions the model was fitted to, or when model uncertainty is dropped and a single trajectory is presented as fact [S3, high] [authoring judgment].

## 10. Observables and measurement
Not warranted: a counterfactual state is by definition unobserved; only its later partial realization, if the alternative is actually taken, can be measured, and that belongs to Outcome realization BCSO:0233.

## 11. Temporal behaviour
A counterfactual state is indexed both to the time the alternative would begin and to the time at which the state is evaluated; uncertainty usually widens with horizon. [authoring judgment]

## 12. Clinical reasoning use
Question: what would this patient's circulation look like in 30 minutes under each option? Ignoring the class leads to comparing options by intuition or by the observed course of a different patient, without declaring the model or the uncertainty. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a counterfactual state informs intervention choice but is not itself an intervention target; evidence on interventions attaches to the effect estimates that validate the model.

## 14. Non-biological realization
A digital twin of a power grid computes the grid state that would follow tripping a line, used in contingency analysis (N−1 security) [S4, moderate]. Mapping kind: identity/reuse for the counterfactual construct; any claim that a physiological model's counterfactual logic transfers to the grid is heuristic, TM0. [authoring judgment]

## 15. Mathematical representation
Given SCM M and evidence e about the actual world, the counterfactual state at time t under do(A = a) is the distribution P(V_t^{a} | e), computed by abduction (update P(U | e)), action (replace A's equation by a) and prediction [S3, high]. In a dynamical model ẋ = f(x, u, θ), it is the trajectory x^{u′}(t) from the estimated state x(t0) under the alternative input u′ [authoring judgment].

## 16. Parameters and ranges
Not warranted: a counterfactual state takes its parameters from the generating model, and no class-level numeric parameter exists.

## 17. Computational realization
A `CounterfactualState` object `{model_ref, model_version, alternative, reference_world, t_start, t_eval, variables{}, uncertainty, assumptions_ref[], validity_domain}`. RT07 (reasoning engine) or a simulation adapter generates it; RT05 refuses to store it in the authoritative state store as an observed state and refuses one with no alternative, no model version or no uncertainty; RT12 replays it from pinned model and inputs. It never overwrites Z_t (A03, A33 in spirit). [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0259. State-level predicates such as P001 Viable could in principle be evaluated on a counterfactual Z_t to compare options, but the release predicates are defined on actual state, so any such use must be marked hypothetical. [authoring judgment]

## 19. Executable check
`validate_counterfactual_state(cs)` refuses a state with no declared model and version, no specified alternative, no time index or no uncertainty; refuses a request to write it into the actual state store; and refuses an alternative outside the model's declared validity domain unless flagged out-of-distribution (A39).

## 20. Falsifier
If, when the alternative is actually taken, observed states repeatedly fall outside the counterfactual state's declared uncertainty, the generating model, and so the record's claim that the state is adequately represented, is refuted for that domain.

## 21. Competency questions
- Under which declared model and alternative was this state computed?
- How uncertain is it, and does the alternative lie inside the model's validity domain?
- Is this state being mistaken for an observed one?

## 22. Axiom bindings
- A02 State-time binding: a counterfactual state is indexed to start and evaluation times.
- A03 Observation-state separation: a modelled state is neither an observation nor the actual state.
- A12 Uncertainty explicitness: its uncertainty must be explicit.
- A14 Causal-claim burden: it holds only under the declared causal model.
- A39 Model-error allowance: alternatives outside the fitted conditions must be marked out-of-distribution.

## 23. Source register
- S1: Guyton AC, Coleman TG and Granger HJ, 1972, Circulation: overall regulation, Annual Review of Physiology 34, 13 to 46.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2), H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305. Verified 2026-12-18.
- S3: Pearl J, 2009, Causality: Models, Reasoning, and Inference, 2nd edition, Cambridge University Press, chapter 7, The Logic of Structure-Based Counterfactuals (starts p. 201). Verified 2026-12-18.
- S4: Wood AJ, Wollenberg BF and Sheblé GB, 2014, Power Generation, Operation, and Control, 3rd edition, Wiley (library imprint year 2014), chapter Power System Security; page not verified. Verified 2026-12-18.

## 24. Known gaps and limitations
The release definition includes "condition", so counterfactuals over non-manipulable conditions are in scope and their meaning is contested. There is no release relation for "computed under" an alternative; BCSOR:020 responds to and BCSOR:018 constrained by are used. No UBSRL predicate distinguishes hypothetical from actual state arguments.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
