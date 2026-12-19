---
id: BCSO:0104
label: Uncertainty
module: M07
parent: Information content entity
constraints: A12, A39, A54
predicates: P016
links:
  - BCSOR:031 BCSO:0109 | has provenance: how the uncertainty was estimated, by whom and from what data
  - BCSOR:060 BCSO:0184 | unresolved uncertainty is written into the decision record
  - BCSOR:025 BCSO:0275 | uncertainty that bears on a decision gives further information its value
  - BCSOR:095 BCSO:0277 | component uncertainties are combined by a declared propagation rule
---
# BCSO:0104 Uncertainty

## 1. Identity
ID BCSO:0104, label Uncertainty, module M07 Observation & Evidence, RC-3.0 parent Information content entity.
RC-3.0 definition: "Explicit representation of incomplete confidence about state, mechanism, parameter, prediction, or evidence interpretation."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: the explicit representation, not the epistemic condition itself. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is attached to a specific estimate or assertion and declares its form: "estimated blood loss 1.5 L, 90 percent interval 0.8 to 2.4 L"; "intra-abdominal source probability 0.7".
- Measurement uncertainty BCSO:0245: the release subclass for procedure-linked uncertainty of a measured value.
- Noise BCSO:0107: random variation in data, one source of uncertainty, not its representation.
- Bias BCSO:0108: systematic error; an unknown bias is a source of uncertainty, a known bias should be corrected.
- Missingness BCSO:0105: absent information, another source.
- Evidence conflict BCSO:0106: inconsistent evidence, another source.
- Diagnostic confidence BCSO:0125: a quality of a diagnosis; uncertainty is the representation that may express it.
- Risk BCSO:0129: uncertainty about future harm combined with its consequence.

## 4. Necessary conditions
- A bearer: the state, mechanism, parameter, prediction or interpretation it qualifies.
- An explicit form (interval, distribution, probability, qualitative grade, or declared UNKNOWN).
- A declared basis: how it was obtained. An undeclared "about 1.5 L" with no interval is an implicit, not explicit, uncertainty.

## 5. Required attributes
- `bearer_ref`, `kind` (aleatory, epistemic, model inadequacy; A39), `form` (interval, distribution, probability, grade, UNKNOWN), `parameters` (bounds, coverage, distribution parameters), `basis` (method), `sources[]` (noise, bias, missingness, conflict, model), `time` (A02), `scale` (A53, where aggregation is involved).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has provenance (BCSOR:031) BCSO:0109 Provenance record: the method and data behind the stated interval.
- recorded in (BCSOR:060) BCSO:0184 Decision record: unresolved uncertainty at the time of decision is recorded and handed off (A24).
- contributes to (BCSOR:025) BCSO:0275 Value of information: a CT scan has value only when uncertainty about the bleeding source could change the decision.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: component uncertainties are combined by a declared rule, which must not lose them (A54).
- Incoming: Estimator BCSO:0030, Control error BCSO:0041, Safety margin BCSO:0060, Outcome assessment BCSO:0234, Observation record BCSO:0096, Evidence item BCSO:0100, Missingness BCSO:0105, Evidence conflict BCSO:0106 have uncertainty (BCSOR:032) here; Noise BCSO:0107 contributes to it. Measurement uncertainty BCSO:0245 is its subclass.

## 7. Domain profile bindings
In a metrology profile, the JCGM GUM (published as ISO/IEC Guide 98-3) gives standard, combined and expanded uncertainty as clean matches for quantitative uncertainty of measured values [S1, high].

## 8. Physiological exemplar
Visual estimates of external blood loss are inaccurate and commonly underestimate large losses, and ATLS classes are meant as a guide rather than a precise measure of lost volume [S2, moderate] [S3, moderate]. An honest representation of blood loss in the trauma bay is therefore a wide interval, informed by vital signs, shock index and response to fluid, rather than a point value.

## 9. Failure and pathophysiology
Reasoning fails when uncertainty is dropped as a value moves through the system (an interval becomes a point), when unknown is collapsed into normal (A12), when only aleatory noise is represented and model inadequacy is ignored (A39), and when aggregation narrows intervals by assuming independence [S4, moderate] [authoring judgment].

## 10. Observables and measurement
Quantitative uncertainty is evaluated by Type A (statistical) or Type B (other information) methods and combined by the law of propagation of uncertainty [S1, high]. Calibration of probabilistic predictions is checked by comparing stated probabilities with observed frequencies [authoring judgment].

## 11. Temporal behaviour
Uncertainty about a state grows between observations as the state evolves and shrinks when new evidence arrives; in a Kalman filter the covariance grows in the prediction step and shrinks in the update step [S5, high].

## 12. Clinical reasoning use
Question: how wrong could this estimate be, and would that change what we do? The error from ignoring the class is false precision: treating an estimate as exact and failing to seek the information that would change the decision. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: uncertainty is a representation; it informs whether to act or test but is not a target of drugs or procedures.

## 14. Non-biological realization
Prediction intervals on a demand forecast in a power grid, used to size spinning reserve. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
A distribution p(θ | data, model) or interval [θ_L, θ_U] with coverage. Combined standard uncertainty for y = f(x₁, …, x_n) with independent inputs: u_c²(y) = Σ (∂f/∂x_i)² u²(x_i); expanded uncertainty U = k·u_c [S1, high]. Three-valued logic carries UNKNOWN where no representation exists.

## 16. Parameters and ranges
- coverage factor for about 95 percent coverage | k | 2 | dimensionless | [S1, high]
- coverage factor for about 99 percent coverage | k_99 | about 3 | dimensionless | [S1, high]

## 17. Computational realization
An `Uncertainty` object attached to every estimate in RT06 (event-sourced state store). RT04 (type and unit checker) gives the uncertainty the same unit as its bearer. RT05 (semantic validator) propagates it through derivations and refuses to drop it. RT09 (assurance kernel) treats uncertainty that straddles a decision threshold as UNKNOWN, feeding P016. [authoring judgment]

## 18. Predicate roles
- P016 SafeAbstentionRequired(Z_t, action, Profile): when required evidence or state is UNKNOWN, abstention or escalation is required; this class carries the UNKNOWN and the width that make a term undecidable [S6, high]. The release source basis of P016 names BCSO:0174 and BCSO:0181, so this binding is by role.
- Every predicate evaluated in three-valued logic (P001 to P018) reads uncertainty to decide between a definite value and UNKNOWN. [authoring judgment]

## 19. Executable check
`validate_uncertainty(u)` refuses an uncertainty without a bearer or form, refuses an interval whose unit differs from the bearer's, and refuses a derivation that outputs a point value from uncertain inputs without propagating the uncertainty.

## 20. Falsifier
If stated 90 percent intervals contained the true value far less or far more than 90 percent of the time over a representative set of cases, the uncertainty representation is miscalibrated and the record's method is wrong for that use.

## 21. Competency questions
- How uncertain is this estimate, and from which sources?
- Does the uncertainty straddle a decision threshold?
- Was uncertainty preserved through every derivation and aggregation?

## 22. Axiom bindings
- A12 Uncertainty explicitness: unknown and low confidence are represented, not collapsed into normal.
- A39 Model-error allowance: model inadequacy is a declared kind of uncertainty.
- A54 Aggregation transparency: aggregation preserves known uncertainty.

## 23. Source register
- S1: JCGM 100:2008, Evaluation of measurement data: Guide to the expression of uncertainty in measurement (GUM), sections 4 to 6.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S3: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S4: Der Kiureghian A and Ditlevsen O, 2009, Aleatory or epistemic? Does it matter? Structural Safety 31(2):105 to 112.
- S5: Kalman RE, 1960, A new approach to linear filtering and prediction problems, Journal of Basic Engineering 82(1):35 to 45.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P016.

## 24. Known gaps and limitations
The claim that visual estimates underestimate large losses is graded moderate and should be checked against the ATLS edition. BCSOR:095 aggregated by is a multiscale relation; using it for uncertainty propagation stretches its domain, and a dedicated "propagated by" relation would be cleaner. There is no release relation from uncertainty to its sources (noise, bias, missingness), so those appear as attributes.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
