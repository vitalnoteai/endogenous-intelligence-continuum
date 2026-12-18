---
id: BCSO:0676
label: Precision weighting
module: M23
parent: BCSO:0014
constraints: A12, A44
predicates: none
links:
  - BCSOR:121 BCSO:0677 | modulates: precision weighting scales how strongly a prediction error drives belief or parameter change
  - BCSOR:032 BCSO:0104 | the weights are derived from a representation of uncertainty (variances of prior and evidence)
  - BCSOR:025 BCSO:0123 | the relative precisions of prior and evidence set how the posterior belief is formed
  - BCSOR:026 BCSO:0631 | mediated by: in neural accounts, precision is proposed to be implemented as postsynaptic gain on error units (hypothesis)
  - BCSOR:025 BCSO:0632 | estimated precision sets the effective learning rate (in a Kalman filter the gain is a precision ratio)
---
# BCSO:0676 Precision weighting

## 1. Identity
ID BCSO:0676, label Precision weighting, module M23 Cognition & Learning, parent BCSO:0014 Process. Tier 1, RC-3.0 draft addition.
Definition: "A process that scales prediction errors or evidence by their estimated reliability (inverse variance) before they update beliefs."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process applied to a signal (prediction error or evidence) that outputs a scaled signal. Parent Process fits. Mathematically it is the Bayes-optimal combination rule for Gaussian quantities; whether brains implement it as such is a hypothesis. [authoring judgment]

## 3. Scope and distinctions
An instance needs an error or evidence item, an estimate of its reliability (inverse variance), a scaling that uses that estimate, and a belief or parameter that is then updated. A clinician giving an arterial-line pressure more weight than an oscillometric cuff reading in a shivering, vasoconstricted patient is one; a Kalman filter fusing heart-rate sensors of different noise is another.
- Prediction error BCSO:0677: the signal scaled; precision weighting is the scaling.
- Gain modulation BCSO:0631: a multiplicative change of input-output slope in neurons; the proposed neural implementation, which also occurs for reasons unrelated to reliability.
- Learning-rate modulation BCSO:0632: changes update size per unit error according to volatility or uncertainty; precision weighting is its core computation when the update is Bayesian, but learning-rate modulation can also be driven by non-Bayesian signals.
- Attention BCSO:0668: in predictive-processing accounts, attention is precision optimization; other accounts of attention do not need it.
- Measurement uncertainty BCSO:0245: the input for evidence from instruments; the weighting is what is done with it.

## 4. Necessary conditions
- An error or evidence item. Without it nothing is weighted.
- A reliability estimate (variance or precision), explicit or implicit. Without it the scaling is arbitrary gain, not precision weighting.
- Scaling monotonic in reliability before update: more reliable evidence moves belief more.

## 5. Required attributes
- `signal_ref` (error or evidence item) and `belief_ref` being updated.
- `precision_evidence` and `precision_prior` (or variances) with units and how estimated (A44: procedure).
- `weight` (resulting gain) and `time`.

## 6. Connections
- is_a BCSO:0014 Process.
- modulates (BCSOR:121) BCSO:0677 Prediction error: scales its effect.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the variances are the input.
- contributes to (BCSOR:025) BCSO:0123 Posterior belief: sets the prior-evidence balance.
- mediated by (BCSOR:026) BCSO:0631 Gain modulation: proposed neural implementation.
- contributes to (BCSOR:025) BCSO:0632 Learning-rate modulation: precision sets the effective learning rate.
- Incoming: Attention BCSO:0668 is mediated by it in predictive-processing accounts.

## 7. Domain profile bindings
Not warranted: precision weighting is a computational operation with no clinical terminology code; instrument uncertainty standards apply to its inputs, not to it.

## 8. Physiological exemplar
When people judge object size from vision and touch together, they weight each cue by its reliability, and the combined estimate is less variable than either cue, as predicted by maximum-likelihood (inverse-variance) integration [S1, high]. In volatile environments people learn faster and in stable ones slower, consistent with Bayesian adjustment of learning rate to estimated reliability [S2, moderate]. Clinical exemplar: a single point-of-care haemoglobin in early haemorrhage (before haemodilution) carries little information about blood loss; weighting it as precise produces false reassurance, while a rising lactate over two samples may warrant more weight. [authoring judgment]

## 9. Failure and pathophysiology
Aberrant precision has been proposed to explain psychosis: overweighting of low-level prediction errors makes irrelevant events seem significant, and abnormal prior precision gives rise to delusions [S3, moderate] [S4, moderate]. A related account proposes that autism involves high precision of sensory evidence relative to priors [S5, low]. These are hypotheses with mixed empirical support. Clinical reasoning failure: treating all evidence as equally reliable, or anchoring on a high-precision prior (A12). [authoring judgment]

## 10. Observables and measurement
Inferred from behaviour by fitting Bayesian observer models: cue weights in integration tasks [S1, high]; trial-by-trial learning rates in reversal or volatility tasks [S2, moderate]; parameters of hierarchical Gaussian filter models [S6, moderate]. In engineered systems, the gain matrix is directly inspectable. [authoring judgment]

## 11. Temporal behaviour
Precision estimates are updated as evidence about reliability accumulates; under volatility they are revised quickly [S2, moderate]. In a Kalman filter the gain converges to a steady state for stationary noise and rises after a change in process noise [S7, high].

## 12. Clinical reasoning use
Question: how much should this result move my belief, given how reliable it is in this patient and setting? Ignoring it gives two errors: over-updating on a noisy single value, and under-updating on a precise one because it conflicts with the prior. It requires that every result carry its measurement uncertainty (A44). [authoring judgment]

## 13. Intervention and pharmacological evidence
No intervention targets precision weighting as such. In the aberrant-precision account, dopamine D2 antagonists are interpreted as reducing the abnormal precision assigned to prediction errors in psychosis; this is a theoretical interpretation of an established treatment, not a tested mechanism [Evidence: mechanistic] [S3, moderate].

## 14. Non-biological realization
Kalman gain in state estimation [S7, high]; uncertainty-weighted losses (heteroscedastic regression, multi-task weighting by learned variance); inverse-variance weighting in meta-analysis. Mapping kind: control (the same estimation structure); TM0. The engineering operation is exact; the claim that cortex computes it via gain on error units is a contested hypothesis [S8, moderate]. [authoring judgment]

## 15. Mathematical representation
Gaussian prior N(μ_p, σ_p²) and observation y with noise σ_y²; precisions π_p = 1/σ_p², π_y = 1/σ_y². Posterior: μ_post = (π_p·μ_p + π_y·y)/(π_p + π_y) = μ_p + K·ε with ε = y − μ_p and K = π_y/(π_p + π_y); π_post = π_p + π_y [S7, high]. Cue combination: ŝ = Σ_i w_i·s_i, w_i = π_i/Σ_j π_j, σ_ŝ² = 1/Σ_i π_i [S1, high]. Predictive coding: precision-weighted error ξ = Π·ε drives updates of expectations, dμ/dt ∝ ∂g/∂μᵀ·Π·ε [S8, moderate]. Hierarchical Gaussian filter: update of level-i belief ∝ (π̂_{i−1}/π_i)·δ_{i−1} [S6, moderate].

## 16. Parameters and ranges
- precision-weighted update gain, scalar Gaussian case | K | 0 to 1 | dimensionless | [S7, high]
- weight on each of two equally reliable cues | w | 0.5 | dimensionless | [S1, high]
- reduction of combined standard deviation for two equally reliable cues | σ_ŝ/σ | 1/sqrt(2), about 0.71 | dimensionless | [S1, high]

## 17. Computational realization
An `EvidenceWeighting` step in belief update: input result with measurement uncertainty, prior with uncertainty, computed weight, posterior. RT04 (type and unit checker) refuses to combine items whose uncertainties are in incompatible units. RT07 (reasoning engine) applies inverse-variance weighting where Gaussian assumptions are declared, and otherwise uses the declared likelihood. RT05 (semantic validator) refuses an update from evidence lacking uncertainty unless a profile default is declared, and records the default (A12). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P006 EvidenceSufficient applies an uncertainty policy; precision weighting determines how much each sufficient item counts.

## 19. Executable check
Given an instance, verify the signal, belief, and both precisions with procedure. It refuses a weighting where the reliability estimate is missing and no declared default exists, refuses weights that decrease with reliability, and refuses combination of items with incompatible units.

## 20. Falsifier
If, in cue-integration tasks with independently measured single-cue variances, combined estimates were no less variable than the best single cue and weights did not track reliability, the precision-weighting account would be falsified for that domain [S1, high].

## 21. Competency questions
- How reliable is this result, and how much did it move the belief?
- Was the prior given more precision than the evidence warrants?
- Did increasing volatility raise the weight on new evidence?

## 22. Axiom bindings
- A12 Uncertainty explicitness: evidence without declared uncertainty is not silently treated as precise.
- A44 Procedure dependence: the precision of a measurement depends on the procedure (cuff versus arterial line) and must be preserved.

## 23. Source register
- S1: Ernst MO and Banks MS, 2002, Humans integrate visual and haptic information in a statistically optimal fashion, Nature 415(6870):429 to 433.
- S2: Behrens TEJ, Woolrich MW, Walton ME and Rushworth MFS, 2007, Learning the value of information in an uncertain world, Nature Neuroscience 10(9):1214 to 1221.
- S3: Adams RA, Stephan KE, Brown HR, Frith CD and Friston KJ, 2013, The computational anatomy of psychosis, Frontiers in Psychiatry 4:47.
- S4: Sterzer P et al., 2018, The predictive coding account of psychosis, Biological Psychiatry 84(9):634 to 643.
- S5: Lawson RP, Rees G and Friston KJ, 2014, An aberrant precision account of autism, Frontiers in Human Neuroscience 8:302.
- S6: Mathys C, Daunizeau J, Friston KJ and Stephan KE, 2011, A Bayesian foundation for individual learning under uncertainty, Frontiers in Human Neuroscience 5:39.
- S7: Kalman RE, 1960, A new approach to linear filtering and prediction problems, Journal of Basic Engineering 82(1):35 to 45.
- S8: Feldman H and Friston KJ, 2010, Attention, uncertainty, and free-energy, Frontiers in Human Neuroscience 4:215.

## 24. Known gaps and limitations
- Wanted links (Tier 2): BCSOR:003 BCSO:0703 Predictive coding (the scheme it operates in), BCSOR:025 BCSO:0709 Salience, Tier 2.
- The definition assumes inverse variance; for non-Gaussian evidence the reliability weighting is a likelihood ratio, not a variance ratio.
- Neural implementation claims (gain on superficial pyramidal cells, neuromodulatory control) are hypotheses; this record links Gain modulation with "mediated by" only as a hypothesis.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
