---
id: BCSO:0368
label: Probability distribution
module: M07
parent: Information content entity
constraints: A12, A34, A54
predicates: none
links:
  - BCSOR:103 BCSO:0017 | is about: a distribution assigns probability over the values of a declared variable
  - BCSOR:101 BCSO:0474 | derived from: an empirical or fitted distribution is derived from a dataset
  - BCSOR:117 BCSO:0863 | has quality: every distribution has a Shannon entropy measuring its spread of uncertainty
---
# BCSO:0368 Probability distribution

## 1. Identity
ID BCSO:0368, label Probability distribution, module M07 Observation & Evidence, release parent Information content entity (upper level), tier 2.
Release definition (RC-3.0 draft): "An assignment of probabilities or probability densities over the possible values of a variable or set of variables."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information artifact: a mathematical object stated about a variable. Parent fits. A distribution can represent frequencies in a population or degrees of belief; the record must say which. [authoring judgment]

## 3. Scope and distinctions
An instance names the variable or variables, the support, the family or the empirical form, its parameters, and its interpretation: "posterior distribution over the source of haemorrhage (thorax, abdomen, pelvis, long bones, external) after FAST and chest radiograph".
- Uncertainty BCSO:0104: the state of incomplete confidence; a distribution is one representation of it (others are intervals or sets).
- Prior belief BCSO:0122 and Posterior belief BCSO:0123: belief states, usually represented by distributions; the distribution is the representation, the belief is the state held by an agent.
- Risk BCSO:0129: a probability of harm over a horizon; a functional of a distribution.
- Likelihood BCSO:0121: a function of parameters given data, not a distribution over them.
- Stochastic process BCSO:0869 (Tier 2): a family of random variables indexed by time; its marginals are distributions.

## 4. Necessary conditions
- A declared variable and its support (possible values).
- Non-negative probabilities or densities that sum or integrate to 1 over the support.
- A declared interpretation (frequency or belief) and conditioning context.

## 5. Required attributes
- `variables[]` with units (A34), `support`, `family` (normal, lognormal, categorical, empirical) and parameters, or sample representation, `interpretation`, `conditioning_context`, `source` (fitted from dataset, elicited, derived), `time` of validity.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0017 State variable.
- derived from (BCSOR:101) BCSO:0474 Dataset.
- has quality (BCSOR:117) BCSO:0863 Entropy.
- Incoming (not linked by a release relation): Prior belief BCSO:0122, Posterior belief BCSO:0123 and Risk BCSO:0129 are represented by it (field 24).

## 7. Domain profile bindings
Not warranted: distributions are mathematical objects; statistical standards describe them, but no clinical terminology codes them.

## 8. Physiological exemplar
Pretest probability of active bleeding is updated by test results to a posterior distribution over bleeding sources; a categorical distribution of five sources with probabilities summing to 1 guides whether to go to theatre or angiography [authoring judgment]. Laboratory reference intervals are the central 95% of the distribution of values in a reference population, which is why about 5% of healthy people fall outside them [S1, high].

## 9. Failure and pathophysiology
Reasoning fails when a single point estimate replaces the distribution (hiding a heavy tail of catastrophic outcomes), when a normal distribution is assumed for skewed quantities such as lactate or creatinine, and when a distribution fitted in one population is applied in another [S2, high] [authoring judgment].

## 10. Observables and measurement
Distributions are estimated from data (histograms, kernel density, parametric fit) or elicited; their adequacy is checked by calibration of predicted against observed frequencies and by goodness-of-fit tests [S2, high].

## 11. Temporal behaviour
A belief distribution changes with each new item of evidence (Bayesian update); a population distribution drifts as the population or practice changes and must carry a validity time [authoring judgment].

## 12. Clinical reasoning use
Question: what values are possible and how likely is each? Distributions make tail risk, priors and posterior uncertainty explicit; ignoring them leads to overconfident single numbers. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a probability distribution is a representation; drugs and treatments act on the variables it describes, not on the distribution.

## 14. Non-biological realization
A model's predictive distribution over next tokens or over sensor readings, and a sampling policy that draws from it (temperature changes its entropy) [authoring judgment]. Mapping kind: identity/reuse (the same mathematical object); TM0.

## 15. Mathematical representation
For discrete X: p(x) ≥ 0, Σ_x p(x) = 1. For continuous X: density f(x) ≥ 0, ∫ f(x) dx = 1, P(a ≤ X ≤ b) = ∫_a^b f(x) dx. Bayes' rule: p(h | d) = p(d | h) p(h) / Σ_h' p(d | h') p(h'). Shannon entropy H(p) = −Σ p(x) log p(x) [S2, high] [S3, high].

## 16. Parameters and ranges
- total probability over the support | P_total | 1 | dimensionless | [S2, high]
- central fraction of the reference distribution defining a reference interval | f_RI | 0.95 | fraction | [S1, high]

## 17. Computational realization
A `Distribution` value type `{variables, support, family, params | samples, interpretation, context, source_ref, valid_at}` used wherever the runtime carries uncertainty. RT04 (type and unit checker) refuses distributions that do not normalise or whose units mismatch the variable; RT07 (reasoning engine) performs Bayesian updates on them; RT05 (semantic validator) refuses to collapse a distribution to a point estimate in a decision without recording the loss of information. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Probability distribution; predicates returning UNKNOWN use distributions internally to judge thresholds but do not take them as declared arguments.

## 19. Executable check
`validate_distribution(d)` refuses negative probabilities, refuses a total probability differing from 1 beyond numerical tolerance, refuses a missing interpretation (frequency or belief), and refuses support values outside the variable's declared type.

## 20. Falsifier
If decisions made from full distributions were no better calibrated or no safer than decisions from point estimates in the same tasks, carrying the class would add cost without benefit there.

## 21. Competency questions
- Over which variable is this distribution, and conditioned on what?
- Is it a population frequency or a degree of belief?
- How much probability lies in the harmful tail?

## 22. Axiom bindings
- A12 Uncertainty explicitness: a distribution makes uncertainty explicit instead of hiding it.
- A34 Semantic determinacy: support, units and parameters must be defined.
- A54 Aggregation transparency: pooling distributions must keep their uncertainty.

## 23. Source register
- S1: Clinical and Laboratory Standards Institute, 2008, EP28-A3c Defining, establishing, and verifying reference intervals in the clinical laboratory, 3rd edition (page to confirm).
- S2: Casella G and Berger RL, 2002, Statistical Inference, 2nd edition, Duxbury (edition and page to confirm).
- S3: Shannon CE, 1948, A mathematical theory of communication, Bell System Technical Journal 27(3):379 to 423 and 27(4):623 to 656.

## 24. Known gaps and limitations
No release relation reads "represented by" from a belief state or risk to the distribution that represents it; BCSOR:032 has uncertainty goes from an estimate to an uncertainty representation, not from a belief. Wished relation: "represented by / representation of". Entropy BCSO:0863 has parent Quantity kind, so "has quality" to it stretches BCSOR:117.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
