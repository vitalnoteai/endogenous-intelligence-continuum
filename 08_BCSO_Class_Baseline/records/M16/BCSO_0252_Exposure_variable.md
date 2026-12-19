---
id: BCSO:0252
label: Exposure variable
module: M16
parent: BCSO:0173
constraints: A14, A15, A48, A49
predicates: none
links:
  - BCSOR:084 BCSO:0117 | the exposure role is declared in a causal model for a stated causal question, not intrinsic to the variable
  - BCSOR:024 BCSO:0253 | under the declared model the exposure is the hypothesized cause of the outcome; the effect may be null and is asserted only with model and assumptions (A14)
  - BCSOR:026 BCSO:0255 | the exposure's influence on the outcome may be carried through declared mediators
  - BCSOR:069 BCSO:0220 | starts at: the exposure has a declared time zero (onset) from which follow-up and eligibility are aligned
  - BCSOR:110 BCSO:0251 | role of: the exposure role is borne by a causal variable, which stays the bearer type
---
# BCSO:0252 Exposure variable

## 1. Identity
ID BCSO:0252, label Exposure variable, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent BCSO:0173 Role.
RC-3.0 definition: "A causal variable representing an intervention, treatment, input, condition, or exposure whose effect is under study."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role: what a causal variable counts as when a stated causal question makes its contrast the one under study. RC-3.0 parents it to Role BCSO:0173, asserted relative to a causal model (A48), with Causal variable BCSO:0251 as the bearer type. [authoring judgment]

## 3. Scope and distinctions
An instance is a causal variable whose alternative values define the contrast of interest: tranexamic acid versus placebo within 8 hours of injury, a 1:1:1 versus 1:1:2 plasma:platelet:red cell ratio, or prehospital versus in-hospital first transfusion.
- Intervention BCSO:0133: the deliberate action itself. Test: the exposure variable is the variable whose values encode the action (or a non-manipulable condition), not the act.
- Intervention target BCSO:0139: what an intervention is designed to modify (fibrinolysis), often a mediator, not the exposure.
- Outcome variable BCSO:0253: the variable whose response is studied.
- Confounder BCSO:0254: a cause of both exposure and outcome. Test: is the variable's contrast the question, or a nuisance to be adjusted?
- Effect modifier BCSO:0257: changes the effect of the exposure across its levels; it is not the contrast itself.

## 4. Necessary conditions
- A declared causal question naming this variable as the contrast of interest (A48). Remove the question and the role disappears.
- At least two well-defined values (versions) to compare. A single value gives no contrast.
- A time zero at which exposure is assigned or begins. Without it, follow-up cannot be aligned and immortal-time bias can enter.

## 5. Required attributes
- `variable_ref` (BCSO:0251), `question_ref`, `levels[]` with operational definitions (drug, dose, route, timing), `time_zero`, `assignment_mechanism` (randomized, protocol, observed), `scale`.

## 6. Connections
- is_a Role BCSO:0173 (RC-3.0 parent): the exposure role is asserted relative to a declared causal model, not held as a type of the variable.
- role of (BCSOR:110) BCSO:0251 Causal variable: the variable that bears the role in that model.
- has causal role (BCSOR:084) BCSO:0117 Causal model: the exposure role is declared relative to a model and question.
- causes (BCSOR:024) BCSO:0253 Outcome variable: the hypothesized causal edge under study; it may turn out null.
- mediated by (BCSOR:026) BCSO:0255 Mediator: tranexamic acid acts on death through reduced fibrinolysis and blood loss.
- starts at (BCSOR:069) BCSO:0220 Onset: time zero of exposure.
- Incoming: Confounder BCSO:0254 causes it.

## 7. Domain profile bindings
Not warranted: an exposure is a role relative to a causal question, and the drugs or procedures that fill it are coded in their own domain profiles, not as exposures.

## 8. Physiological exemplar
In CRASH-2, the exposure was tranexamic acid (1 g over 10 minutes then 1 g over 8 hours) versus placebo, started within 8 hours of injury in adult trauma patients with, or at risk of, significant bleeding [S2, high]. The proposed mechanism is inhibition of fibrinolysis, reducing blood loss and so death from bleeding [S2, high].

## 9. Failure and pathophysiology
Exposure definitions fail when versions differ in ways that matter: "tranexamic acid" given at 1 hour and at 5 hours are different exposures, as the exploratory CRASH-2 timing analysis suggested [S3, moderate]. Misaligned time zero produces immortal-time and survival bias: in observational massive-transfusion data, patients must survive long enough to receive a high plasma ratio, which made high ratios look protective [S4, moderate].

## 10. Observables and measurement
Recorded as administration events with drug, dose, route, start time and stop time, or as protocol assignment; in randomized studies the assignment itself is the exposure for intention-to-treat estimands [S1, high]. Time from injury to exposure in minutes is an essential observable for haemorrhage interventions [S3, moderate].

## 11. Temporal behaviour
An exposure may be a point event (a single bolus), sustained (an infusion) or time-varying (repeated transfusion decisions). Time-varying exposures affected by earlier outcomes need g-methods rather than standard adjustment [S1, high].

## 12. Clinical reasoning use
Question: what exactly is being compared, starting when? Ignoring the class leads to comparisons such as "patients who got plasma versus those who did not" without a time zero, which build survival into the exposure [S4, moderate].

## 13. Intervention and pharmacological evidence
Tranexamic acid as an exposure reduced all-cause death and death due to bleeding in bleeding trauma patients when given within 8 hours [Evidence: RCT] [S2, high]; the benefit appeared concentrated in early treatment, with possible harm after 3 hours, in an exploratory analysis [Evidence: RCT] [S3, moderate]. A 1:1:1 versus 1:1:2 ratio exposure did not significantly change 24-hour or 30-day mortality, though more patients in the 1:1:1 group achieved haemostasis [Evidence: RCT] [S5, moderate].

## 14. Non-biological realization
The treatment arm in an online controlled experiment (new ranking algorithm versus control), or a configuration flag whose effect on latency is studied [S6, high]. Mapping kind: identity/reuse; the exposure role is domain-neutral. TM ceiling applies to transporting a specific effect, not to the role.

## 15. Mathematical representation
For exposure A with levels a and a′, the potential outcomes Y^a and Y^{a′} are defined; in an SCM the intervention do(A = a) replaces A's structural equation by the constant a [S1, high] [S7, high].

## 16. Parameters and ranges
- CRASH-2 tranexamic acid loading dose | d_load | 1 | g over 10 min | [S2, high]
- CRASH-2 tranexamic acid maintenance dose | d_maint | 1 | g over 8 h | [S2, high]
- CRASH-2 eligibility window from injury | t_elig | up to 8 | h | [S2, high]

## 17. Computational realization
An `ExposureRole` assertion `{variable_ref, question_ref, levels[], time_zero, assignment_mechanism}`. RT05 refuses an effect estimate whose exposure lacks levels or time zero; RT08 (intervention planner) uses the exposure definition to check that a proposed action matches the version for which evidence exists, for example refusing to carry an under-3-hours effect to a 5-hour administration. [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0252. P018 MechanismMatched evaluates an intervention against a maintained mechanism; the exposure definition behind the supporting evidence is an indirect input to that judgement, not an argument of the predicate. [authoring judgment]

## 19. Executable check
`validate_exposure(e)` refuses an exposure with fewer than two levels, no time zero, or no question reference; refuses a level defined only by a label without dose, route and timing when the domain profile requires them; and refuses to pair an estimate with a proposed action whose version lies outside the estimate's exposure definition.

## 20. Falsifier
If effect estimates for haemorrhage interventions proved invariant to time zero and version definition (for example, if the tranexamic acid effect were the same at all treatment delays), the requirement that versions and time zero be declared would be shown unnecessary for this domain.

## 21. Competency questions
- What are the levels of the exposure, and when does each begin?
- Is the version proposed for this patient the version for which the evidence holds?
- Could the exposure definition have built survival into the comparison?

## 22. Axiom bindings
- A14 Causal-claim burden: the hypothesized edge to the outcome holds only under the declared model.
- A15 Association non-equivalence: an observed association between exposure and outcome is not by itself the effect.
- A48 Causal role contextuality: exposure is a role relative to a question.
- A49 Estimand declaration: the exposure contrast is a mandatory part of any estimate.

## 23. Source register
- S1: Hernán MA and Robins JM, 2020, Causal Inference: What If, Boca Raton: Chapman and Hall/CRC (citation form recommended by the authors; book available online), chapter 3 (observational studies, consistency) and chapter 19 (time-varying treatments); page not verified. Verified 2026-12-18.
- S2: CRASH-2 trial collaborators (Shakur H, Roberts I et al.), 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734), 23 to 32, doi:10.1016/S0140-6736(10)60835-5. Verified 2026-12-18.
- S3: CRASH-2 collaborators (Roberts I, Shakur H et al.), 2011, The importance of early treatment with tranexamic acid in bleeding trauma patients: an exploratory analysis of the CRASH-2 randomised controlled trial, Lancet 377(9771), 1096 to 1101, doi:10.1016/S0140-6736(11)60278-X. Verified 2026-12-18.
- S4: Snyder CW, Weinberg JA, McGwin G et al., 2009, The relationship of blood product ratio to mortality: survival benefit or survival bias?, Journal of Trauma 66(2), 358 to 364 including published discussion, doi:10.1097/TA.0b013e318196c3ac, PMID 19204508. Verified 2026-12-18.
- S5: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5), 471 to 482.
- S6: Kohavi R, Tang D and Xu Y, 2020, Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing, Cambridge University Press; chapter/page not verified. Verified 2026-12-18.
- S7: Pearl J, 2009, Causality: Models, Reasoning, and Inference, 2nd edition, Cambridge University Press, chapter 3 (starts p. 65). Verified 2026-12-18.

## 24. Known gaps and limitations
Release finding: the RC-3.0 definition still includes "condition" (a non-manipulable state such as sex or genotype), for which interventions and counterfactuals are contested; profiles must say whether non-manipulable exposures are allowed. RC-3.0 C031 reparented this class to Role (BCSO:0173), asserted relative to a causal model, so the role-as-type tension with A48 is settled in the release rather than left to the record; Causal variable (BCSO:0251) is the bearer type. Relation wished: an "assigned at" or "has time zero" relation; BCSOR:069 starts at is used for time zero.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
