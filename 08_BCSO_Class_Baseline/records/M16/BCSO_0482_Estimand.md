---
id: BCSO:0482
label: Estimand
module: M16
parent: Information content entity
constraints: A14, A48, A49
predicates: none
links:
  - BCSOR:103 BCSO:0261 | is about: the causal effect the estimand defines precisely
  - BCSOR:118 BCSO:0485 | has member: the population attribute, the target population to which the effect applies
  - BCSOR:118 BCSO:0253 | has member: the variable (endpoint) attribute
  - BCSOR:118 BCSO:0252 | has member: the treatment condition of interest, the exposure contrast
  - BCSOR:118 BCSO:0480 | has member: the comparator against which the treatment condition is contrasted
  - BCSOR:108 BCSO:0232 | has horizon: the time point or interval at which the variable is measured
---
# BCSO:0482 Estimand

## 1. Identity
ID BCSO:0482, label Estimand, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent Information content entity. Tier 2.
Definition (RC-3.0 additions): "An information content entity precisely defining the effect to be estimated: population, variable, intercurrent-event strategies, and population-level summary (ICH E9(R1))."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A specification (information content entity) of the target of estimation. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
Instances: "difference in 28-day all-cause mortality in adults with septic shock, between vasopressor strategy A and B, regardless of rescue therapy (treatment policy strategy), as a risk difference" [authoring judgment]. ICH E9(R1) attributes: treatment, population, variable, handling of intercurrent events, population-level summary [S1, high].
- Causal effect BCSO:0261: the quantity; the estimand is its precise specification.
- Causal effect estimate BCSO:0262: a number from an estimator; it targets an estimand.
- Effect measure BCSO:0481: the population-level summary attribute.
- Study protocol BCSO:0840: the estimand should be stated in it.

## 4. Necessary conditions
- Treatment condition and comparator.
- Population.
- Variable (endpoint) with horizon.
- Strategy for each intercurrent event.
- Population-level summary. Missing one, different analyses estimate different things.

## 5. Required attributes
- `treatment`, `comparator_ref`, `population_ref`, `variable_ref`, `horizon`, `intercurrent_events[]` with strategy (treatment policy, hypothetical, composite, while on treatment, principal stratum), `summary_measure`, `protocol_ref`.

## 6. Connections
- is_a Information content entity (RC-3.0 parent).
- is about (BCSOR:103) BCSO:0261 Causal effect.
- has member (BCSOR:118) BCSO:0485 Target population, BCSO:0253 Outcome variable, BCSO:0252 Exposure variable, BCSO:0480 Comparator.
- has horizon (BCSOR:108) BCSO:0232 Outcome horizon.
- Incoming: Effect measure BCSO:0481 is a member.

## 7. Domain profile bindings
Regulatory trials profile: ICH E9(R1) addendum on estimands and sensitivity analysis [S1, high].

## 8. Physiological exemplar
In a vasopressor trial in septic shock, intercurrent events include death before the endpoint, rescue with a second vasopressor and treatment discontinuation. "Effect on 90-day mortality regardless of rescue" (treatment policy) and "effect had rescue not been available" (hypothetical) are different estimands; the first answers the clinician's policy question. [authoring judgment] ICH E9(R1) lists these strategies [S1, high].

## 9. Failure and pathophysiology
Failures: analysis chosen before the question, so the estimate answers an unasked question; intercurrent events handled implicitly by the missing-data method; population of the estimand not the population analysed [S1, high]. [authoring judgment]

## 10. Observables and measurement
Not measured; declared in protocol and statistical analysis plan, and audited against the analysis performed. [authoring judgment]

## 11. Temporal behaviour
Declared before data collection; may be revised only with documented rationale. [authoring judgment]

## 12. Clinical reasoning use
Question: exactly which effect does this number estimate? Without it, two trials of the same drug can disagree because they estimated different estimands. [authoring judgment]

## 13. Intervention and pharmacological evidence
ICH E9(R1) requires trial objectives to be translated into estimands that align design, conduct, analysis and interpretation [Evidence: guideline] [S1, high].

## 14. Non-biological realization
Formal specification of an evaluation target for an AI system: population of inputs, metric, handling of edge cases (timeouts, refusals, crashes) and summary statistic. Mapping kind: identity; TM0. [authoring judgment]

## 15. Mathematical representation
θ = g(E[Y^{a=1}_S | P], E[Y^{a=0}_S | P]) where P is the population, Y the variable at horizon τ, S the intercurrent-event strategy (which modifies Y or the potential outcomes, for example composite Y' = max(Y, death)), a the treatment contrast and g the summary (difference, ratio) [S2, high].

## 16. Parameters and ranges
Not warranted: an estimand is a specification; its numeric attributes (horizon, thresholds) belong to each study.

## 17. Computational realization
An `Estimand` object referenced by each causal effect estimate. RT05 (semantic validator) refuses an estimate whose analysis does not match its estimand's population or strategy; RT12 replays the analysis from pinned data and estimand version. [authoring judgment]

## 18. Predicate roles
No predicate names this class. An estimand mismatched with the decision's question fails the scope condition of P006 EvidenceSufficient. [authoring judgment]

## 19. Executable check
`check_estimand(estimand)` refuses an estimand missing any attribute, refuses an intercurrent event with no strategy, and refuses an estimate linked to an estimand whose population differs from the analysis set without a declared transport.

## 20. Falsifier
If trials with explicit estimands showed no less discordance between question, analysis and interpretation than trials without, the class would not be doing its declared job.

## 21. Competency questions
- Which population, variable, treatment contrast, intercurrent-event strategies and summary define this effect?
- Does this estimate match the estimand of my decision?

## 22. Axiom bindings
- A14 Causal-claim burden: the estimand specifies the causal question.
- A48 Causal role contextuality: variable roles are relative to the declared estimand.
- A49 Estimand declaration: this class realizes A49.

## 23. Source register
- S1: ICH, 2019, E9(R1) Addendum on estimands and sensitivity analysis in clinical trials to the guideline on statistical principles for clinical trials.
- S2: Hernán MA and Robins JM, 2020, Causal Inference: What If, Chapman & Hall/CRC (open online edition).

## 24. Known gaps and limitations
Release finding: the definition lists four attributes and omits the treatment condition, which ICH E9(R1) names as an attribute; this record adds it. Wanted link: BCSOR:118 BCSO:0486 Intercurrent event, Tier 3. Release finding: Causal effect estimate BCSO:0262 cannot point to this class by has estimand (BCSOR:085), whose range is Causal effect BCSO:0261; the RC-2.2 record notes the estimand is "referenced but absent".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
