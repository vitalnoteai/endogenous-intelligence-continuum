---
id: BCSO:0245
label: Measurement uncertainty
module: M15
parent: Uncertainty
constraints: A12, A42, A54
predicates: P006
links:
  - BCSOR:001 BCSO:0107 | has part: random error (noise) is one component of the uncertainty budget
  - BCSOR:001 BCSO:0108 | has part: the uncertainty of an uncorrected or estimated systematic error is another component
  - BCSOR:095 BCSO:0277 | aggregated by: components are combined into a combined standard uncertainty by a declared rule
---
# BCSO:0245 Measurement uncertainty

## 1. Identity
ID BCSO:0245, label Measurement uncertainty, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Uncertainty.
RC-3.0 definition: "A quantified or qualified representation of uncertainty attributable to a measurement result and its procedure."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity representing doubt about a value; a narrower kind of Uncertainty BCSO:0104 confined to the measurement result and its procedure. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is "standard uncertainty 0.1 mmol/L" for a lactate result, "expanded uncertainty ± 5 mmHg (k = 2)" for an arterial pressure, or a qualified statement such as "estimated, low confidence" for a visual blood loss estimate.
- Uncertainty BCSO:0104: the parent; includes model, diagnostic and decision uncertainty beyond measurement.
- Noise BCSO:0107 and Bias BCSO:0108: sources of error; uncertainty is the representation of doubt they produce.
- Measurement validity BCSO:0250: whether the result supports an interpretation; a precise value can still be invalid for a use.
- Detection limit BCSO:0246: a boundary derived from uncertainty near zero.
- Error versus uncertainty: error is the unknown difference from the true value; uncertainty characterizes the dispersion of values that could reasonably be attributed to the measurand [S1, high].

## 4. Necessary conditions
- It is attributed to a specific measurement result or to a procedure under stated conditions.
- It is either quantified (standard or expanded uncertainty with coverage factor) or explicitly qualified (an ordinal confidence grade).

## 5. Required attributes
- `result_or_procedure_ref`, `type` (standard, expanded, qualitative), `value` and `unit` (same kind as the result), `coverage_factor` k or coverage probability, `components[]` (Type A, Type B), `evaluation_method`.

## 6. Connections
- is_a Uncertainty (release parent, BCSO:0104).
- has part (BCSOR:001) BCSO:0107 Noise: repeatability of the analyser, beat-to-beat variation in a pressure reading.
- has part (BCSOR:001) BCSO:0108 Bias: uncertainty of the correction for a known bias, such as a cuff-versus-arterial offset.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: the GUM law of propagation of uncertainty (root sum of squares for independent components).
- Incoming: Quantity value BCSO:0241 and Measurement procedure BCSO:0244 have uncertainty; Measurement record BCSO:0097 has measurement uncertainty (BCSOR:081), expected from M07.

## 7. Domain profile bindings
The GUM (JCGM 100) defines the evaluation and expression of measurement uncertainty, and ISO 15189 requires medical laboratories to evaluate and maintain the measurement uncertainty of measured quantity values for their intended use, where relevant [S1, high] [S2, high].

## 8. Physiological exemplar
In the haemorrhage case, lactate rising from 4.6 to 4.8 mmol/L over 20 minutes may be within measurement uncertainty and not a trend; a rise from 2.5 to 4.8 mmol/L is not [authoring judgment]. Visual estimation of blood loss by emergency physicians has been reported as inaccurate (in one simulation study only 8 percent of estimates fell within 20 percent of the true volume), so an estimated blood loss is a value with large, qualitatively graded uncertainty [S3, low].

## 9. Failure and pathophysiology
Reasoning fails when uncertainty is dropped and every change is read as real, or when an uncertain value is collapsed into normal (A12). A combined uncertainty computed as if components were independent understates doubt when they are correlated, as when two measurements share one calibration [S1, high].

## 10. Observables and measurement
Type A evaluation from repeated measurements (standard deviation of the mean); Type B from calibration certificates, manufacturer specifications and prior data [S1, high]. Laboratories commonly estimate it from internal quality control imprecision and bias data [authoring judgment].

## 11. Temporal behaviour
Characteristic of the procedure and its calibration state; it grows as calibration drifts and is reset at recalibration. [authoring judgment]

## 12. Clinical reasoning use
Question: is this change, or this distance from a threshold, larger than the measurement uncertainty? Ignoring it leads to chasing noise, and to treating a value just below a threshold as clearly negative. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: measurement uncertainty is a property of evidence, and no drug or treatment acts on it.

## 14. Non-biological realization
The uncertainty budget of a flow meter in a custody-transfer pipeline, or the confidence interval on a latency percentile from a load test [S1, high]. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
For y = f(x₁, …, x_N), the combined standard uncertainty is u_c²(y) = Σ_i (∂f/∂x_i)² u²(x_i) + 2 Σ_i<j (∂f/∂x_i)(∂f/∂x_j) u(x_i, x_j), and the expanded uncertainty is U = k·u_c(y) [S1, high].

## 16. Parameters and ranges
- coverage factor for about 95 percent coverage, normal distribution | k | 2 | dimensionless | [S1, high]
- smallest lactate change read as real when standard uncertainty is about 0.1 mmol/L | Δlac_min | about 0.3 | mmol/L | [authoring judgment]

## 17. Computational realization
An `Uncertainty` object attached to each quantity value or inherited from the procedure. RT04 (type and unit checker) requires the same kind and unit as the value. RT05 (semantic validator) refuses trend or threshold decisions that ignore uncertainty when the profile demands it, and propagates uncertainty through derived measures such as shock index. [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient(E, Use, Profile): measurement uncertainty is one input to the profile's uncertainty policy; evidence whose uncertainty exceeds the policy for the proposed use is not sufficient. Bound here as an input, not because the release source basis names this class [S4, high].

## 19. Executable check
`decide_change(v1, v2)` returns "within uncertainty" when |v2 − v1| < k·√(u1² + u2²) and refuses to label the change a trend. The check refuses an uncertainty whose unit differs from its value's, and refuses a missing uncertainty to be read as zero.

## 20. Falsifier
If decisions that ignored measurement uncertainty made no more false-trend or threshold errors than decisions that used it, the requirement to carry it would not be justified for that profile.

## 21. Competency questions
- Is this lactate change larger than measurement uncertainty?
- How uncertain is this estimated blood loss, and how was that uncertainty expressed?
- How does uncertainty in heart rate and systolic pressure propagate into shock index?

## 22. Axiom bindings
- A12 Uncertainty explicitness: uncertain values are not silently collapsed into normal or exact.
- A42 Measurement determinacy: uncertainty is part of the relevant context of a quantitative result.
- A54 Aggregation transparency: combining components or deriving measures preserves and propagates uncertainty.

## 23. Source register
- S1: JCGM 100:2008, Evaluation of measurement data, Guide to the expression of uncertainty in measurement (GUM 1995 with minor corrections), section 4 evaluating standard uncertainty (Type A and Type B); subsection numbers not verified. Verified 2026-12-18.
- S2: ISO 15189:2022, Medical laboratories, requirements for quality and competence, 4th edition, clause 7.3.4 evaluation of measurement uncertainty. Verified 2026-12-18.
- S3: Ashburn JC, Harrison T, Ham JJ and Strote J, 2012, Emergency physician estimation of blood loss, Western Journal of Emergency Medicine 13(4):376 to 379, doi:10.5811/westjem.2011.9.6669, PMID 22942938 (page range not independently verified). Verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P006.

## 24. Known gaps and limitations
Measurement uncertainty in GUM sense rarely accompanies bedside vital signs; profiles will need procedure-level defaults. The record binds P006 although its release source basis names only BCSO:0101 Evidence set; this is an addition, not a requirement. BCSOR:001 (mereological) is used for components of an uncertainty budget, which are information parts, not material parts. The blood-loss estimation source should be checked for its exact findings before reliance.
Source check 2026-12-18: S3 (Ashburn 2012) checked against its abstract (mean error 116 percent, 8 percent of estimates within 20 percent); the ISO 15189 claim was corrected to the wording of clause 7.3.4, and the quality-control estimation claim was downgraded to authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
