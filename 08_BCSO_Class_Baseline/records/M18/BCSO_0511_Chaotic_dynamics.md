---
id: BCSO:0511
label: Chaotic dynamics
module: M18
parent: System quality
constraints: A31, A39, A56, A12
predicates: none
links:
  - BCSOR:117 BCSO:0303 | quality of: the dynamical model, and the system it represents, bears this quality over a declared parameter range
  - BCSOR:111 BCSO:0128 | inhibits: long-horizon prognosis, since forecast error grows exponentially whatever the measurement precision
  - BCSOR:108 BCSO:0231 | has horizon: the predictability horizon set by the largest Lyapunov exponent bounds any useful decision horizon
  - BCSOR:064 BCSO:0500 | maps to: the motion is confined to a bounded attractor, which is how chaos is distinguished from divergence
  - BCSOR:032 BCSO:0104 | has uncertainty: exponents estimated from short, noisy physiological series are uncertain and often not distinguishable from stochastic alternatives
  - BCSOR:018 BCSO:0319 | constrained by: in physiology the quality is usually met as regulated variability, a bounded irregularity the controller maintains rather than fails to suppress
---
# BCSO:0511 Chaotic dynamics

## 1. Identity
ID BCSO:0511, label Chaotic dynamics, module M18 Multiscale, Network & Regime Dynamics, release parent System quality (upper level), tier 3.
Release definition (RC-3.0 draft): "Bounded, aperiodic deterministic dynamics with sensitive dependence on initial conditions, limiting long-horizon predictability."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A system quality: a property of a system's dynamics, or strictly of a deterministic model of them over a parameter range. Parent System quality fits. The qualification matters throughout this record: chaos is a property established of models, and attributing it to a physical system is an inference requiring evidence that the system's irregularity is deterministic rather than stochastic. [authoring judgment]

## 3. Scope and distinctions
An instance names the system or model, the parameter range, the evidence for determinism, and the estimated largest Lyapunov exponent with its uncertainty. The three defining features travel together and all three are needed: boundedness, aperiodicity, and sensitive dependence, which in a dissipative system gives a strange attractor of fractal structure [S2, high].
- Dynamical model BCSO:0303: the bearer in the strict reading.
- Attractor BCSO:0500 and Limit cycle BCSO:0506: a chaotic system's trajectory lies on an attractor that is neither a fixed point nor a cycle; the contrast with the limit cycle is the cleanest way to teach the class.
- Regulated variability BCSO:0319: physiological irregularity maintained by control. Much of what is loosely called chaos in physiology is better described this way, and the two should not be conflated.
- Stochastic process BCSO:0869: random dynamics. Distinguishing low-dimensional chaos from noise in a short series is genuinely hard, and failing to is the field's standard error [S4, moderate].
- Regime shift BCSO:0287, Tipping point BCSO:0285 and Hysteresis BCSO:0286: transitions between regimes. Chaos is a regime, not a transition; a system can enter and leave it as a parameter moves (A56).
- Critical slowing down BCSO:0502: an early-warning signature near a bifurcation, not a feature of chaos itself.
- Computational complexity BCSO:0874 and Entropy BCSO:0863: related quantities often reported alongside, measuring different things.

## 4. Necessary conditions
- Deterministic dynamics, at least as modelled: without determinism, aperiodicity is only noise.
- Boundedness: the trajectory remains in a finite region (remove this and the system merely diverges).
- Aperiodicity: no trajectory settles to a fixed point or a periodic orbit.
- Sensitive dependence: nearby trajectories separate exponentially, formally a positive largest Lyapunov exponent.
- A declared parameter range, because chaos in almost every studied system exists only for particular parameter values (A31, A56).

## 5. Required attributes
- `system_or_model_ref`, `state_variables[]`, `parameter_range` over which the quality holds, `lambda_max` with uncertainty, `attractor_dimension` estimate, `evidence_for_determinism` (surrogate data tests, method), `series_length` and sampling rate, `noise_level`, `scale` (A53).

## 6. Connections
- is_a System quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0303 Dynamical model: the model, over a declared parameter range, is what the property is established of.
- inhibits (BCSOR:111) BCSO:0128 Prognosis: long-horizon prediction is defeated in principle, not merely in practice, which is the class's main consequence for clinical reasoning.
- has horizon (BCSOR:108) BCSO:0231 Decision horizon: a decision horizon longer than the predictability horizon is unsupportable whatever the model's quality.
- maps to (BCSOR:064) BCSO:0500 Attractor: the bounded set the trajectory occupies, which in this case is strange.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the exponent and dimension estimates from physiological data carry large uncertainty and often cannot exclude stochastic explanations (A12).
- constrained by (BCSOR:018) BCSO:0319 Regulated variability: in biology the irregularity is usually under control, so the honest reading of physiological irregularity is regulated variability unless determinism is demonstrated.
- Incoming: Regime shift BCSO:0287 can move a system into or out of this regime; Excitability BCSO:0503 and Synchronization BCSO:0870 are neighbouring dynamical properties that interact with it.

## 7. Domain profile bindings
Not warranted: a dynamical regime has no terminology code; a profile declares the model, the estimation method and the series requirements as part of its model layer.

## 8. Physiological exemplar
Heart rate variability is the standard case and the standard caution. Healthy heart rate fluctuates in a complex, scale-invariant manner, and that complexity decreases with ageing and with disease, so loss of variability carries prognostic information; this much is well established [S3, moderate]. Whether the underlying dynamics are deterministic chaos rather than a stochastically driven nonlinear system is not established, and the claim has been repeatedly challenged, because short, non-stationary, noisy clinical series cannot support the discrimination [S3, moderate] [S4, moderate]. Cardiac arrhythmias give the clearer dynamical examples: the transition from ventricular tachycardia to fibrillation has been described in terms of a breakdown of organized dynamics, with alternans as a period-doubling route studied in experimental preparations [S4, moderate]. In the haemorrhage exemplar the practical content is limited but real: complexity measures of heart rate carry prognostic signal in trauma populations, while the baroreflex and the shock trajectory themselves are better treated as a regulated nonlinear control system than as a chaotic one, and nothing in the resuscitation decisions depends on which it is [S3, moderate] [authoring judgment].

## 9. Failure and pathophysiology
The reasoning failures are the point of including the class. First, inferring chaos from irregularity: an aperiodic series is not evidence of determinism, and surrogate-data tests are the minimum required before the word is used [S4, moderate]. Second, computing a Lyapunov exponent or a correlation dimension from a series far too short for the algorithm and reporting it without its uncertainty, which produced a literature of numbers that did not replicate [S3, moderate] [S4, moderate]. Third, the clinical inversion: "chaos is healthy, regularity is disease" is a slogan that reverses in other systems, since chaotic cardiac dynamics are exactly what defibrillation exists to stop [S4, moderate] [authoring judgment]. Fourth, prediction beyond the horizon: a forecast issued for a time beyond the predictability horizon is not improvable by a better model or a finer measurement, and treating a confident long forecast as a modelling achievement is a category error.

## 10. Observables and measurement
Estimated from time series by the largest Lyapunov exponent, correlation dimension, entropy measures such as approximate, sample and multiscale entropy, and detrended fluctuation analysis; determinism is tested against surrogate series with matched spectrum and distribution [S3, moderate] [S4, moderate]. Each estimate requires a declared embedding, series length, sampling rate and stationarity assessment, and none should be reported without its uncertainty (A12).

## 11. Temporal behaviour
The governing time scale is the predictability horizon: with largest Lyapunov exponent λ and initial uncertainty δ_0, the time until error reaches a tolerance Δ is about (1/λ)·ln(Δ/δ_0), so halving the measurement error buys only a constant additive increment of ln 2 / λ in forecast time [S2, high]. This is the quantitative statement of the class's clinical content, and it is why better monitoring does not extend a long-range prognosis in a chaotic regime.

## 12. Clinical reasoning use
Question: how far ahead can this trajectory be predicted at all, and is the irregularity in front of me signal, noise or dynamics? The error from ignoring the class is the confident long-range prognosis from a short series; the error from over-applying it is labelling every irregular measurement chaotic and abandoning prediction that would have worked. The release row's why_needed, that the class sets predictability limits for prognosis and is relevant to heart-rate variability and neural dynamics, holds, with the caveat that in those very systems the determinism is not established [S1, high] [S3, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: a dynamical regime is not an intervention and has no pharmacological content; the prognostic evidence from complexity measures is cited in field 8 where it belongs.

## 14. Non-biological realization
Reservoir computing near the edge of chaos, and the predictability horizon of a world model, as the release row's translation note has it. Both are genuine computational instances rather than analogies: recurrent networks are tuned near the transition because memory and expressivity are greatest there, and a learned forward model's useful rollout length in a chaotic environment is bounded by the same exponent, not by the model's capacity [S1, high] [S2, high]. Mapping kind: mechanism-preserving, since the mathematics is the same object in both domains; TM0, because no target-domain validation is claimed here. [authoring judgment]

## 15. Mathematical representation
For a flow dx/dt = f(x, μ) or map x_{n+1} = F(x_n, μ), the largest Lyapunov exponent is λ_max = lim_{t→∞} (1/t)·ln(|δx(t)|/|δx(0)|); chaos requires λ_max > 0 with the trajectory confined to a bounded invariant set, and in dissipative systems the attractor has non-integer dimension [S2, high]. The predictability horizon is T_pred ≈ (1/λ_max)·ln(Δ/δ_0). The canonical minimal examples are the logistic map x_{n+1} = r·x_n(1 − x_n), chaotic for r above about 3.57 with periodic windows inside that range, and the Lorenz system, whose aperiodic bounded solutions were the first worked physical example [S2, high] [S5, high]. Distinguishing this from a stochastic process requires rejecting a surrogate null, not merely observing irregularity [S4, moderate].

## 16. Parameters and ranges
- largest Lyapunov exponent in a chaotic regime | lambda_max | above 0 | per unit time | [S2, high]
- predictability horizon given initial uncertainty and tolerance | T_pred | (1/lambda_max)·ln(tolerance/initial uncertainty) | time unit of the model | [S2, high]
- logistic map parameter at the onset of chaos | r_chaos | about 3.57 | dimensionless | [S2, high]
- attractor dimension in a dissipative chaotic system | D_attractor | non-integer, below the state space dimension | dimensionless | [S2, high]

## 17. Computational realization
A `DynamicalRegime` annotation on a model or a measured series: regime label, parameter range, estimated exponent with uncertainty, determinism evidence, and a derived predictability horizon. RT05 (semantic validator) refuses a chaos label on a series with no surrogate-data test, and refuses an exponent reported without uncertainty (A12); RT07 refuses a forecast whose horizon exceeds the declared predictability horizon, returning UNKNOWN rather than a value (A39); RT08 (planner) shortens the decision horizon to the predictability horizon rather than planning past it; RT11 treats entry into or exit from the regime as a regime shift requiring re-evaluation (A56). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, though it bounds every predicate evaluated over a horizon, since a horizon longer than the predictability horizon makes the evaluation unsupportable.

## 19. Executable check
`regime_label(series_or_model)` refuses a chaos label when determinism has not been tested against matched surrogates, refuses an exponent or dimension estimate from a series shorter than the method's declared requirement, refuses to report either without an uncertainty interval, and refuses a forecast request whose horizon exceeds the estimated predictability horizon, returning UNKNOWN instead.

## 20. Falsifier
If a series classified here as chaotic were indistinguishable from phase-randomized surrogates with matched spectrum and distribution, the determinism claim for it would be refuted and the label should be withdrawn in favour of a stochastic description. More strongly: if forecast error in a system with a positive estimated exponent grew only linearly rather than exponentially with horizon, the predictability-horizon formula on which this record's clinical content rests would be wrong for that system.

## 21. Competency questions
- How far ahead can this system's trajectory be predicted, given current measurement precision?
- Is the observed irregularity deterministic, and what test established that?
- Does the system remain in this regime over the parameter range of interest, or does it leave it?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the parameter range over which the regime holds is declared, since chaos is parameter-dependent.
- A39 Model-error allowance: the regime is established of a model, and model inadequacy is an alternative explanation of apparent chaos.
- A56 Regime awareness: entry to and exit from the regime are not reversible local dynamics and must be represented as regime changes.
- A12 Uncertainty explicitness: exponent and dimension estimates carry intervals, and an untestable determinism claim is UNKNOWN rather than TRUE.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0511.
- S2: Strogatz SH, 2015, Nonlinear Dynamics and Chaos: With Applications to Physics, Biology, Chemistry, and Engineering, 2nd edition, Westview Press; chapters on the logistic map, the Lorenz equations and Lyapunov exponents; page to confirm.
- S3: Goldberger AL, Amaral LAN, Hausdorff JM, Ivanov PC, Peng CK and Stanley HE, 2002, Fractal dynamics in physiology: alterations with disease and aging, Proceedings of the National Academy of Sciences 99(suppl 1):2466 to 2472.
- S4: Glass L, 2001, Synchronization and rhythmic processes in physiology, Nature 410(6825):277 to 284.
- S5: Lorenz EN, 1963, Deterministic nonperiodic flow, Journal of the Atmospheric Sciences 20(2):130 to 141.

## 24. Known gaps and limitations
Release finding: the definition is the textbook one and is correct, but it describes a property of deterministic systems while the release's own why_needed applies it to heart-rate variability and neural dynamics, where determinism is precisely what is unestablished; a user following the why_needed will attribute the quality on evidence the definition does not support. The record keeps the definition and puts the warning in fields 2, 8 and 9. Release finding: the parent is the upper-level label System quality, which is right, but the bearer in practice is a model over a parameter range rather than a system simpliciter, and nothing in the release records the parameter-range dependence that A31 and A56 both require; field 5 carries it as a required attribute. Release finding: Regulated variability BCSO:0319 at tier 2 in M03 covers most physiological irregularity more honestly than this class, and nothing connects them; BCSOR:018 constrained by is used here as the nearest fit. The author did not run any surrogate-data analysis or open the cited texts in this session; the physiological claims are graded moderate and the mathematical ones high because they are textbook results.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
