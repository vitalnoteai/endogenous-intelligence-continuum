---
id: BCSO:0866
label: Mutual information
module: M28
parent: BCSO:0240
constraints: A12, A15, A34, A43
predicates: none
links:
  - BCSOR:103 BCSO:0858 | is about: the mutual information between a channel's input and output measures what the channel conveys
  - BCSOR:103 BCSO:0854 | is about: the information a signal carries about its source is I(S;Y)
  - BCSOR:101 BCSO:0131 | derivation of: the expected information gain of a test equals the mutual information between test result and diagnosis
  - BCSOR:103 BCSO:0119 | is about: I(D;T) rates how much a diagnostic test can tell about the disease state at a given prevalence
  - BCSOR:079 BCSO:0242 | mutual information carries a unit: bit (log base 2) or nat (natural log)
---
# BCSO:0866 Mutual information

## 1. Identity
ID BCSO:0866, label Mutual information, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0240 Quantity kind, tier 2.
Release definition (RC-3.0 draft): "A measure of statistical dependence between two variables, equal to the expected reduction in entropy of one given knowledge of the other."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quantity kind of the information reading: a functional of a joint probability distribution. Parent Quantity kind fits. It has no thermodynamic counterpart except through the physical cost of acquiring or erasing correlations (Entropy BCSO:0863, field 3). [authoring judgment]

## 3. Scope and distinctions
An instance names the two variables, the joint distribution (known or estimated), the estimator, the unit and the value. The information a test result carries about disease, the information a cell's NF-κB response carries about TNF dose, the information baroreceptor firing carries about arterial pressure are instances.
- Entropy BCSO:0863: uncertainty of one variable; MI is the shared part, I(X;Y) = H(X) − H(X|Y).
- Information gain BCSO:0131: the realized reduction after one result (can be negative for a surprising result); MI is its expectation over results, always ≥ 0.
- Correlation coefficient: measures linear dependence only; MI is zero only under independence and detects non-linear dependence. For jointly Gaussian variables they are tied by I = −½ log2(1 − ρ²).
- Causal effect BCSO:0261: MI is symmetric and does not imply causation (A15).
- Signal-to-noise ratio BCSO:0370 (Tier 2, M07): a power ratio; it sets MI only for a declared channel model (Gaussian).
- Value of information BCSO:0275: decision-theoretic value in utility units; MI is in bits and ignores what the decision is worth.

## 4. Necessary conditions
- Two declared random variables with a joint distribution.
- A logarithm base.
- An estimator and sample size, if estimated from data.

## 5. Required attributes
- `variable_x`, `variable_y`, `joint_distribution_ref` or data reference, `estimator` (plug-in, bias-corrected, k-nearest-neighbour), `n_samples`, `unit` (bit, nat; A43), `value` and confidence interval (A12), `conditioning_set` (for conditional MI), `population` or context (prevalence changes MI of a test).

## 6. Connections
- is_a BCSO:0240 Quantity kind (release parent).
- is about (BCSOR:103) BCSO:0858 Communication channel: input-output MI; capacity is its maximum.
- is about (BCSOR:103) BCSO:0854 Signal: information about the source.
- derivation of (BCSOR:101) BCSO:0131 Information gain: expected gain = MI.
- is about (BCSOR:103) BCSO:0119 Diagnostic test.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- Incoming: Entropy BCSO:0863 is the derivation source of MI.

## 7. Domain profile bindings
Not warranted: mutual information is a domain-neutral quantity kind with no clinical terminology code; studies that report it identify the estimator in their own methods.

## 8. Physiological exemplar
Single-cell signalling: the NF-κB response of individual cells conveyed only about 1 bit (about 0.92 bit) about TNF concentration, enough to tell presence from absence but not graded dose, because of cell-to-cell noise [S1, moderate]. Diagnostic test (worked example): with prevalence 0.1, sensitivity 0.9 and specificity 0.9, H(D) ≈ 0.469 bit and I(D;T) ≈ 0.211 bit; a positive result leaves P(D|T+) = 0.5 (1 bit of residual entropy) [S2, high] [authoring judgment]. Baroreceptor firing carries information about arterial pressure across its operating range; its MI falls at the extremes of the range where firing saturates [S3, moderate] [authoring judgment].

## 9. Failure and pathophysiology
Reasoning failures: treating MI as causal (A15); estimating MI from small samples with plug-in estimators (biased upward for MI); comparing MI values from different estimators or units; forgetting that a test's MI depends on prevalence, so the same test is less informative in a low-prevalence population [S2, high] [S4, high]. In physiology, loss of signal pathway fidelity (noise, saturation) lowers the MI between stimulus and response. [authoring judgment]

## 10. Observables and measurement
Computed from joint distributions: plug-in on discretized data, bias-corrected estimators, or k-nearest-neighbour estimators for continuous data [S4, high]. Reported with unit and confidence interval. [S2, high]

## 11. Temporal behaviour
MI between a signal at time t and its source at time t − τ falls with lag as the source changes; information rate (bits per second) accounts for time [S2, high]. Data processing inequality: processing cannot increase MI about the source, so each stage of a pipeline can only lose information [S2, high].

## 12. Clinical reasoning use
Question: how much does knowing this tell me about that, regardless of linearity? It ranks tests by expected information about the diagnosis at the current prior, and quantifies information loss across handoffs and transformations. Ignoring it leads to choosing tests by sensitivity alone without regard to prior, and to over-reading correlations. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: mutual information is a measure of dependence between variables; drugs change the joint distributions it is computed from but do not act on the measure itself.

## 14. Non-biological realization
Representation learning objectives (InfoNCE and other MI bounds), feature selection by MI with the label, and communication efficiency of links [S2, high] [authoring judgment]. Mapping kind: identity/reuse; MI in a neural network and in a signalling pathway is the same quantity, though estimators differ.

## 15. Mathematical representation
I(X;Y) = Σ_x Σ_y p(x,y) log2[p(x,y)/(p(x)p(y))] = H(X) − H(X|Y) = H(Y) − H(Y|X) = H(X) + H(Y) − H(X,Y) [S5, high] [S2, high]. Properties: I ≥ 0, equality iff X and Y are independent; symmetric; invariant under invertible transformations of X or Y; I(X;Y) ≤ min(H(X), H(Y)) [S2, high]. Kullback-Leibler form: I(X;Y) = D_KL(p(x,y) ‖ p(x)p(y)). Conditional MI: I(X;Y|Z) = H(X|Z) − H(X|Y,Z). Data processing inequality: X → Y → Z implies I(X;Z) ≤ I(X;Y) [S2, high]. Jointly Gaussian: I = −½ log2(1 − ρ²) [S2, high]. Channel capacity: C = max_{p(x)} I(X;Y) [S5, high].

## 16. Parameters and ranges
- MI between TNF dose and single-cell NF-κB response | I_TNF-NFκB | about 0.92 | bit | [S1, moderate]
- MI of a test with prevalence 0.1, sensitivity 0.9, specificity 0.9 | I_DT,example | about 0.211 | bit | [authoring judgment]
- MI of jointly Gaussian variables with correlation 0.8 | I_ρ0.8 | about 0.737 | bit | [authoring judgment]
- Gaussian MI as a function of correlation | I_gauss | −½ log2(1 − ρ²) | bit | [S2, high]

## 17. Computational realization
A `MutualInformation` quantity `{x_ref, y_ref, conditioning_set, estimator, n_samples, unit, value, ci}`. RT07 (reasoning engine) computes expected information gain of candidate tests from the current posterior and test characteristics; RT04 (type and unit checker) refuses mixing bits and nats; RT05 (semantic validator) refuses using an MI value as evidence of causal direction (A15) and returns UNKNOWN when sample size is below the estimator's declared floor (A12). [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Mutual information in its source basis; expected information gain guides which evidence to acquire before P006 EvidenceSufficient is evaluated, without being its argument.

## 19. Executable check
`check_mi(m)` refuses a value with no estimator or unit, a negative MI, an MI exceeding min(H(X), H(Y)), or an MI estimate reported without sample size; it refuses a causal claim whose only support is MI.

## 20. Falsifier
If two variables declared to have I(X;Y) = 0 for a population were shown to have a conditional distribution of Y that changes with X beyond sampling error, the record's MI value for that pair is wrong (zero MI is equivalent to independence).

## 21. Competency questions
- Which available test is expected to tell me most about the diagnosis at the current prior?
- How much information about the stimulus survives this signalling pathway or handoff?
- Is this dependence non-linear and missed by correlation?

## 22. Axiom bindings
- A12 Uncertainty explicitness: MI estimates carry confidence intervals; too few samples yield UNKNOWN.
- A15 Association non-equivalence: MI measures association, not causation.
- A34 Semantic determinacy: variables, estimator and unit are declared.
- A43 Unit compatibility: bits and nats are converted before comparison.

## 23. Source register
- S1: Cheong R, Rhee A, Wang CJ, Nemenman I and Levchenko A, 2011, Information transduction capacity of noisy biochemical signaling networks, Science 334(6054):354 to 358.
- S2: Cover TM and Thomas JA, 2006, Elements of Information Theory, 2nd edition, Wiley-Interscience; chapters 2, 7 and 8; page to confirm.
- S3: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapter on nervous regulation of the circulation (baroreceptor response curve); chapter/page to confirm.
- S4: Kraskov A, Stögbauer H and Grassberger P, 2004, Estimating mutual information, Physical Review E 69(6):066138.
- S5: Shannon CE, 1948, A mathematical theory of communication, Bell System Technical Journal 27:379 to 423 and 623 to 656.

## 24. Known gaps and limitations
Release finding: the definition is sound; the why_needed note says MI "defines information gain", but RC-2.2 Information gain BCSO:0131 is a Quality and may refer to a realized (not expected) reduction; the two coincide only in expectation. The baroreceptor MI statement (field 8) is an inference from the saturating response curve, not a measured MI; graded low-to-moderate accordingly. Wanted link: Channel capacity BCSO:0872 (Tier 3), defined as the supremum of MI. Wanted relation: "conveys information about (with quantity)" from a signal or test to a variable, carrying the MI value; BCSOR:103 is about is the nearest fit.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
