---
id: BCSO:0254
label: Confounder
module: M16
parent: BCSO:0173
constraints: A12, A14, A15, A48
predicates: none
links:
  - BCSOR:084 BCSO:0117 | the confounder role is declared relative to a specific exposure, outcome and model, not intrinsic to the variable
  - BCSOR:024 BCSO:0252 | under the declared model the confounder influences which exposure level a unit receives
  - BCSOR:024 BCSO:0253 | under the declared model the confounder also influences the outcome by a path not through the exposure
  - BCSOR:025 BCSO:0108 | left unadjusted, a confounder contributes systematic bias to the crude exposure-outcome association
  - BCSOR:110 BCSO:0251 | role of: the confounder role is borne by a causal variable, which stays the bearer type
---
# BCSO:0254 Confounder

## 1. Identity
ID BCSO:0254, label Confounder, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent BCSO:0173 Role.
RC-3.0 definition: "A variable that causally influences both an exposure and an outcome in a way that can bias an unadjusted causal estimate."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role: what a causal variable counts as for one exposure-outcome pair under one model. RC-3.0 parents it to Role BCSO:0173, asserted relative to a causal model (A48), with Causal variable BCSO:0251 as the bearer type. [authoring judgment]

## 3. Scope and distinctions
An instance is a common cause of exposure and outcome. In observational trauma data, injury severity and depth of shock drive both the decision to transfuse aggressively and the risk of death: confounding by indication [S1, high].
- Mediator BCSO:0255: caused by the exposure. Test: does the variable precede and influence the exposure (confounder) or follow from it (mediator)? Adjusting for a mediator removes part of the effect.
- Collider BCSO:0256: caused by both exposure and outcome. Adjusting for a collider induces bias rather than removing it [S2, high].
- Effect modifier BCSO:0257: changes the size of the effect; it need not cause the exposure at all.
- Bias BCSO:0108: the distortion; confounding is one source of it.
- Selection mechanism BCSO:0258: bias from who is included or observed, not from common causes of exposure and outcome.

## 4. Necessary conditions
- It (or a variable on its path) causally influences the exposure under the model.
- It causally influences the outcome by a path not passing through the exposure.
- It is not itself caused by the exposure. Remove any of these and the variable is not a confounder for this question.

## 5. Required attributes
- `variable_ref`, `question_ref` (exposure, outcome), `paths_to_exposure[]`, `paths_to_outcome[]`, `measured`, `adjustment_status` (adjusted, unadjusted, proxy-adjusted), `time_index` preceding exposure.

## 6. Connections
- is_a Role BCSO:0173 (RC-3.0 parent): the confounder role is asserted relative to a declared causal model, not held as a type of the variable.
- role of (BCSOR:110) BCSO:0251 Causal variable: the variable that bears the role in that model.
- has causal role (BCSOR:084) BCSO:0117 Causal model: the role is relative to model and question.
- causes (BCSOR:024) BCSO:0252 Exposure variable: shock severity drives transfusion intensity.
- causes (BCSOR:024) BCSO:0253 Outcome variable: shock severity drives death.
- contributes to (BCSOR:025) BCSO:0108 Bias: unadjusted, it biases the crude estimate.

## 7. Domain profile bindings
Not warranted: confounding is a relation among variables in a stated question, and no external terminology codes a clinical variable as a confounder independent of that question.

## 8. Physiological exemplar
In a registry of bleeding trauma patients, patients in deeper shock (higher shock index, higher lactate, ATLS class III or IV) are both more likely to receive massive transfusion and more likely to die [S3, high]. An unadjusted comparison then shows transfusion "associated with" death even if transfusion is beneficial. Injury Severity Score, systolic pressure on arrival, base deficit and time from injury are commonly adjusted for as measured proxies of this confounding [S1, moderate].

## 9. Failure and pathophysiology
Confounding reasoning fails by omitting an unmeasured common cause, by adjusting for a proxy that captures it only partly (residual confounding), or by adjusting for something that is not a confounder (a mediator or collider) [S2, high]. Time-varying confounding affected by prior treatment (lactate guiding later transfusion, which changes later lactate) cannot be handled by ordinary regression adjustment [S1, high].

## 10. Observables and measurement
Confounders are observed through measured covariates with procedure and time preceding exposure; unmeasured confounding is assessed by sensitivity analysis, for example the E-value, the minimum strength of association an unmeasured confounder would need to explain away an estimate [S4, moderate].

## 11. Temporal behaviour
A confounder must precede exposure in time for the baseline question; in sustained-treatment questions, confounders recur at each decision point and form a time-varying sequence [S1, high].

## 12. Clinical reasoning use
Question: could the patients who got this treatment have differed from those who did not in ways that also drive the outcome? Ignoring the class leads to the classic error that sicker patients' treatments look harmful, or that treatments given to healthier patients look protective. [authoring judgment]

## 13. Intervention and pharmacological evidence
Randomization removes confounding by design in expectation; this is why the CRASH-2 tranexamic acid effect is not threatened by confounding by indication the way registry comparisons of transfusion are [Evidence: RCT] [S5, high]. Observational estimates adjusted for measured confounders via propensity scores or inverse probability weighting remain conditional on no unmeasured confounding [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
In a software rollout, enterprise customers are both more likely to adopt a new feature early and more likely to renew, so customer tier confounds the feature-renewal association [S6, moderate]. Mapping kind: identity/reuse; the confounder role is domain-neutral.

## 15. Mathematical representation
In a causal DAG G, a set L satisfies the back-door criterion relative to (A, Y) if no node in L is a descendant of A and L blocks every path between A and Y that contains an arrow into A [S7, high]. Then P(Y^a = y) = Σ_l P(Y = y | A = a, L = l) P(L = l). A confounder is a variable on an open back-door path. [S7, high]

## 16. Parameters and ranges
Not warranted: confounder has no class-level numeric parameter; confounding strength is specific to each exposure, outcome and population.

## 17. Computational realization
A `ConfounderRole` assertion `{variable_ref, question_ref, paths[], measured, adjustment_status}`. RT05 computes, from the declared DAG, whether the declared adjustment set blocks all back-door paths and refuses to label an estimate as unconfounded when an unmeasured confounder is declared and no sensitivity analysis is attached. RT07 (reasoning engine) uses the declared confounders to flag registry estimates as conditional on no unmeasured confounding. [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0254. Unadjusted confounding bears indirectly on P006 EvidenceSufficient, whose profile policy can require that causal evidence for a proposed use declare its confounder adjustment; the confounder is not a predicate argument. [authoring judgment]

## 19. Executable check
`check_adjustment(dag, A, Y, L)` returns blocked, open or UNKNOWN. It refuses an adjustment set that contains a descendant of the exposure (a mediator or collider), refuses to mark a confounder "adjusted" when only a weak proxy is present without stating residual confounding, and returns UNKNOWN when the DAG is incomplete (A12).

## 20. Falsifier
If randomized and properly adjusted observational estimates for haemorrhage interventions agreed regardless of whether the declared confounders were adjusted, the confounding structure declared for that question would be shown wrong or immaterial.

## 21. Competency questions
- Which variables open back-door paths between this exposure and outcome?
- Does the declared adjustment set block them without including descendants of the exposure?
- How strong would an unmeasured confounder need to be to explain away this estimate?

## 22. Axiom bindings
- A12 Uncertainty explicitness: an unmeasured or partly measured confounder is represented as such, not as absent.
- A14 Causal-claim burden: confounder status holds only under the declared model.
- A15 Association non-equivalence: a confounded association does not entail causation.
- A48 Causal role contextuality: a variable is a confounder only for a stated question.

## 23. Source register
- S1: Hernán MA and Robins JM, 2020, Causal Inference: What If, Boca Raton: Chapman and Hall/CRC (citation form recommended by the authors; book available online), chapters 7, 12 and 19 to 21; page not verified. Verified 2026-12-18.
- S2: Greenland S, Pearl J and Robins JM, 1999, Causal diagrams for epidemiologic research, Epidemiology 10(1), 37 to 48.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, chapter 3, Shock (page not verified). Verified 2026-12-18.
- S4: VanderWeele TJ and Ding P, 2017, Sensitivity analysis in observational research: introducing the E-value, Annals of Internal Medicine 167(4), 268 to 274.
- S5: CRASH-2 trial collaborators (Shakur H, Roberts I et al.), 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734), 23 to 32, doi:10.1016/S0140-6736(10)60835-5. Verified 2026-12-18.
- S6: Kohavi R, Tang D and Xu Y, 2020, Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing, Cambridge University Press, chapter 11, Observational Causal Studies (starts p. 137). Verified 2026-12-18.
- S7: Pearl J, 2009, Causality: Models, Reasoning, and Inference, 2nd edition, Cambridge University Press, section 3.3, Controlling Confounding Bias (p. 78), and 3.3.1, The Back-Door Criterion (p. 79). Verified 2026-12-18.

## 24. Known gaps and limitations
Release finding: the definition says "causally influences both", which excludes variables that are only proxies for a common cause yet are standardly adjusted as confounders; profiles must say how proxies are tagged. RC-3.0 C031 reparented this class to Role (BCSO:0173), asserted relative to a causal model, so confounder status is no longer stated as an intrinsic type and the tension with A48 is settled in the release. Relation wished: "adjusted for in" linking a variable to an estimate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
