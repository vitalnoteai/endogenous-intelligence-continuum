---
id: BCSO:0502
label: Critical slowing down
module: M18
parent: BCSO:0095
constraints: A30, A31, A42, A56
predicates: none
links:
  - BCSOR:102 BCSO:0285 | indicator of: rising recovery time, variance and autocorrelation indicate that a tipping point is being approached
  - BCSOR:102 BCSO:0074 | indicator of: in a patient it is used as an early-warning indicator of impending decompensation
  - BCSOR:101 BCSO:0097 | derived from: the statistics are computed from a time series of measurement records
  - BCSOR:101 BCSO:0500 | derived from: it is the observable signature of an attractor whose return rate is going to zero
  - BCSOR:066 BCSO:0213 | has boundary condition: the inference needs a long enough stationary window and unchanged measurement conditions
  - BCSOR:032 BCSO:0104 | has uncertainty: the trend statistics are estimates with wide intervals and a high false-positive rate
  - BCSOR:064 BCSO:0379 | maps to: operationally it is used as a red flag in a monitoring plan
---
# BCSO:0502 Critical slowing down

## 1. Identity
ID BCSO:0502, label Critical slowing down, module M18 Multiscale, Network & Regime Dynamics, release parent BCSO:0095 Manifestation, tier 2.
Release definition (RC-3.0 draft): "Increased recovery time, variance and autocorrelation of fluctuations as a system approaches a bifurcation or tipping point."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A manifestation, as the release parent states: an observable pattern in the fluctuations of a system, produced by an underlying change in the dynamics (the dominant eigenvalue approaching zero). It is not the loss of stability itself, and it is not the statistic used to detect it; keeping the manifestation, the mechanism and the estimator apart is what makes the false-positive problem in field 9 statable. [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the state variable observed, the observation window, the statistics computed (recovery time after perturbation, variance, lag-1 autocorrelation, and in spatial systems correlation length), their trend, and the transition they are claimed to anticipate. Instances: rising variance and autocorrelation in lake, climate and ecosystem records before a shift; slowed recovery of physiological variables before clinical deterioration; rising autocorrelation in mood records before a depressive transition.
- Tipping point BCSO:0285: the bifurcation itself. This class is what is seen on the approach to it, which is why one is a manifestation and the other a boundary in parameter space.
- Attractor BCSO:0500 and Fixed point BCSO:0504: the objects losing stability; the return rate that slows is theirs.
- Stability BCSO:0043: the quality. Critical slowing down is the time-resolved loss of it, observable without knowing the model.
- Fragility BCSO:0284: a standing susceptibility to large loss from a small perturbation. Critical slowing down is a dynamic trend, measurable in a window, not a standing property.
- Deterioration BCSO:0155: an actual worsening of the state. Critical slowing down can be present with the mean state unchanged, which is its whole clinical appeal and the reason the mean must not be used to rule it out.
- Red flag BCSO:0379 and Alert BCSO:0373 (M08): what it becomes operationally once a threshold is set on it.
- Noise BCSO:0107: measurement fluctuation. Here the fluctuation carries the signal, so a filter that removes it destroys the indicator, which is the opposite of the usual handling.

## 4. Necessary conditions
- A fluctuating system observed repeatedly, with sampling fast relative to the recovery time being estimated.
- A change in the statistics over a window: a single high variance value is not slowing down, the trend is the phenomenon.
- A mechanism that could produce a bifurcation, since the inference from statistics to impending transition requires the system to be of the right kind (A56).
- Stationary observation conditions: constant sampling rate, unchanged instrument and unchanged perturbation regime, because all three produce the same statistical signature spuriously (A42).

## 5. Required attributes
- `system_ref`, `variable_ref` with unit, `sampling_interval`, `window_length`, `statistics[]` (recovery time, variance, lag-1 autocorrelation, with detrending method), `trend_estimate` with uncertainty, `claimed_transition`, `forcing_changes` over the window, `scale` (A37 through M18), `time` (A02).

## 6. Connections
- is_a BCSO:0095 Manifestation (release parent).
- indicator of (BCSOR:102) BCSO:0285 Tipping point: the statistical trend stands in for proximity to the bifurcation, which cannot be observed directly.
- indicator of (BCSOR:102) BCSO:0074 Decompensation: the clinical use is as an early-warning indicator of loss of compensation.
- derived from (BCSOR:101) BCSO:0097 Measurement record: the statistics are computed from a series, so the series' provenance and sampling are part of the claim.
- derived from (BCSOR:101) BCSO:0500 Attractor: the phenomenon is the signature of an attractor whose return rate approaches zero.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: window length, stationarity and unchanged measurement are the declared limits.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: trend estimates are noisy and the false-positive rate is substantial.
- maps to (BCSOR:064) BCSO:0379 Red flag: its operational form in a monitoring plan.
- Incoming: Fixed point BCSO:0504 and Basin of attraction BCSO:0501 supply the dynamics; Monitoring plan BCSO:0406 in M09 is where a threshold on it would live.

## 7. Domain profile bindings
Not warranted: the phenomenon is a statistical signature of a dynamical system with no clinical terminology code; the underlying observations carry LOINC codes and the derived statistics live in the model layer of a profile.

## 8. Physiological exemplar
The strongest general statement is from dynamical systems and ecology: as a system approaches a fold bifurcation the dominant eigenvalue approaches zero, so recovery from small perturbations slows, and variance and lag-1 autocorrelation of the fluctuations rise, a set of signatures found across models and in lake, climate and ecosystem data [S1, high] [S2, moderate]. Dakos and colleagues reported slowing down, measured as rising autocorrelation, before each of eight abrupt climate shifts in palaeoclimate records [S3, moderate]. In clinical medicine the application is explicit but less mature: slowing of recovery has been proposed as a generic risk marker before acute severe events, with the argument that resilience can be probed by small standardized perturbations and the recovery time measured [S4, moderate]. In psychiatry, rising autocorrelation and variance in daily mood ratings preceded transitions into and out of depression in an intensively measured cohort [S5, moderate]. In the haemorrhage case the natural probe is the fluid challenge or passive leg raise: a progressively slower and smaller return of blood pressure to its prior level after an identical challenge is the bedside form of this class, and distinguishing it from a simple fall in mean pressure is the point [authoring judgment].

## 9. Failure and pathophysiology
The dominant failure is false positives. Variance and autocorrelation rise for many reasons that have nothing to do with an approaching bifurcation: a change in sampling interval, a change in instrument or filtering, a slow drift in the forcing, or a shift in the perturbation regime, and all of them mimic the signature [S2, moderate] [S6, moderate]. Second, not every transition is preceded by slowing down: noise-induced transitions and transitions driven by a sudden large perturbation give no warning at all, so absence of the signal is weak evidence of safety [S2, moderate]. Third, the lead time is often short relative to the window needed to estimate the trend, which can leave the indicator detectable only in hindsight [S6, moderate].

## 10. Observables and measurement
Three families. Recovery time after a standardized perturbation, which is the most direct and requires that the perturbation be identical each time. Variance of the detrended residuals over a rolling window. Lag-1 autocorrelation of the detrended residuals, estimated over the same window, often summarized by the Kendall tau trend of the statistic across windows [S2, moderate] [S3, moderate]. All three require a declared detrending method, since detrending choices change the result, and a declared window length, since the estimate is only as good as the number of independent fluctuations inside it (A42, A44).

## 11. Temporal behaviour
The underlying quantity is the return rate: T_R is approximately 1 divided by the absolute value of the dominant eigenvalue, and as the bifurcation is approached the eigenvalue goes to zero, so T_R diverges [S1, high]. The practical consequence is a resolution trade-off: close to the transition the signal is strong but the window needed to measure a slow process is long, so useful lead time is bounded. In physiology the relevant return times range from seconds (baroreflex response to a postural change) to days (mood, weight, inflammatory markers), and the sampling must be matched to the one being probed.

## 12. Clinical reasoning use
Question: is this patient's apparent stability becoming brittle, before any mean value has moved? The error from ignoring the class is reading a stable set of vital signs as a stable patient when each perturbation is taking longer to correct; the error from over-applying it is raising alarms from statistics computed on short, non-stationary, irregularly sampled clinical data, where the false-positive rate will swamp the signal [S4, moderate] [S6, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: no intervention acts on critical slowing down itself; interventions act on the parameters that move the system towards or away from the bifurcation, and their evidence belongs with those interventions and with Regime shift BCSO:0287. What exists is evidence about monitoring strategies, which belongs with Monitoring plan BCSO:0406 and Alert BCSO:0373.

## 14. Non-biological realization
Early-warning monitoring of training instability or service collapse through fluctuation statistics: rising variance and autocorrelation of queue depth or latency before a saturation collapse, growing gradient-noise autocorrelation before a training divergence. The underlying mathematics is identical, so the mapping is not an analogy at the level of the statistic; what does not transfer is the assumption that the system is autonomous and slowly forced, since an engineered system's forcing changes abruptly and often. Mapping kind: identity or reuse for the mathematical object, with the stationarity boundary condition carried over; TM0. [authoring judgment]

## 15. Mathematical representation
Linearize near a stable fixed point x*: dx/dt = lambda * x + sigma * dW, with lambda negative. The stationary solution is an Ornstein-Uhlenbeck process with variance Var(x) = sigma^2 / (2 * |lambda|) and lag-h autocorrelation rho(h) = exp(lambda * h), so the discrete lag-1 autocorrelation at sampling interval dt is rho_1 = exp(lambda * dt). As lambda approaches 0 from below, Var diverges and rho_1 approaches 1, and the recovery time T_R = 1 / |lambda| diverges, which is the whole content of the class in one line. Two practical corollaries follow. First, variance and autocorrelation are not independent evidence: both are functions of lambda and sigma, and a rise in sigma alone raises variance without raising rho_1, which is the test that separates increased noise from lost stability. Second, estimating lambda from rho_1 requires dt to be known and constant, which is why irregular clinical sampling is the main obstacle to using this class at the bedside.

## 16. Parameters and ranges
- relation between recovery time and the dominant eigenvalue | T_R | approximately 1 divided by the absolute value of lambda | time | [S1, high]
- lag-1 autocorrelation of a linearized system at sampling interval dt | rho_1 | exp(lambda * dt); approaches 1 as lambda approaches 0 | dimensionless | [S1, high]
- stationary variance of the linearized system | Var_x | sigma squared divided by (2 times the absolute value of lambda) | squared units of x | [S1, high]
- trend statistic conventionally reported for rolling estimates | tau_Kendall | Kendall rank correlation of the statistic against time, reported with a surrogate-data null | dimensionless | [S2, moderate]
- number of abrupt climate shifts in which slowing down was detected in palaeorecords | N_shifts | 8 of 8 examined | count | [S3, moderate]

## 17. Computational realization
A `CriticalSlowingDown` record `{system, variable, sampling_interval, window, detrending, statistics with trend and interval, forcing_changes, claimed_transition}`. RT11 (monitor) computes rolling variance, lag-1 autocorrelation and probe recovery time, and raises an obligation only when the trend survives a surrogate-data null and the sampling and instrument were unchanged; RT05 (semantic validator) refuses the claim when the sampling interval changed inside the window or when detrending is undeclared; RT07 (reasoning engine) combines it with the mean-state trajectory rather than replacing it, since the two carry different information. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It is the natural evidence term for P003 StrainedCompensation, where function is held and the system is becoming brittle, and it bears on P009 Recovered, since a system whose return rate is still falling has not met a resilience-based recovery criterion even if its values are normal. [authoring judgment]

## 19. Executable check
`validate_csd(series, claim)` refuses a slowing-down claim when the sampling interval is irregular or changed within the window, refuses it when the detrending method is undeclared, refuses it on a window containing fewer than a declared minimum number of independent fluctuations, and refuses it when variance rose while lag-1 autocorrelation did not, returning increased noise as the explanation instead. It returns UNKNOWN when a change in forcing over the window is documented.

## 20. Falsifier
If the declared statistics rose steadily and the system neither approached nor underwent the claimed transition over the stated horizon, while the forcing continued in the same direction, the indicator is not predictive for that system. If the rise disappeared when the series was resampled at a constant interval with the instrument held fixed, the signal was an artefact of measurement, not a manifestation of the dynamics.

## 21. Competency questions
- Is this system losing stability while its mean values are still normal?
- How long does it now take to recover from a standardized perturbation, compared with earlier in the same admission?
- Could the rise in variance be increased noise rather than a falling return rate, and which statistic distinguishes them?

## 22. Axiom bindings
- A30 Counterexample obligation: the class states the transitions that occur without warning, which are its counterexamples, rather than claiming universal early warning.
- A31 Boundary-condition obligation: window length, sampling regularity and stationarity of forcing are declared limits of the inference.
- A42 Measurement determinacy: a change in instrument, filtering or sampling produces the same signature and must be excluded before the claim is made.
- A56 Regime awareness: the inference from statistics to an impending transition presupposes a system with alternative regimes and a slowly changing parameter.

## 23. Source register
- S1: Strogatz SH, 2015, Nonlinear Dynamics and Chaos, 2nd edition, Westview Press; linear stability, eigenvalues and behaviour near bifurcations; chapter and page to confirm.
- S2: Scheffer M, Bascompte J, Brock WA et al., 2009, Early-warning signals for critical transitions, Nature 461(7260):53 to 59.
- S3: Dakos V, Scheffer M, van Nes EH, Brovkin V, Petoukhov V and Held H, 2008, Slowing down as an early warning signal for abrupt climate change, Proceedings of the National Academy of Sciences USA 105(38):14308 to 14312.
- S4: Olde Rikkert MGM, Dakos V, Buchman TG et al., 2016, Slowing down of recovery as generic risk marker for acute severe events in complex systems, Critical Care Medicine 44(3):601 to 606.
- S5: van de Leemput IA, Wichers M, Cramer AOJ et al., 2014, Critical slowing down as early warning for the onset and termination of depression, Proceedings of the National Academy of Sciences USA 111(1):87 to 92.
- S6: Boettiger C and Hastings A, 2012, Quantifying limits to detection of early warning for critical transitions, Journal of the Royal Society Interface 9(75):2527 to 2539.

## 24. Known gaps and limitations
Release finding: the definition names three observables (recovery time, variance, autocorrelation) as if they were one phenomenon, but they are different estimators of one underlying quantity and they dissociate: a rise in noise amplitude raises variance without raising autocorrelation, and only the combination is informative; the record has to add that test in field 15 because the definition does not. The parent Manifestation BCSO:0095 is a good fit and is better than placing the class with the statistics, but it does mean a record about a mathematical phenomenon inherits a clinical-flavoured parent. The clinical evidence for this class is much weaker than the ecological and mathematical basis, and the record grades it accordingly; any runtime use at the bedside should treat it as CM0 and hypothesis-generating. Wanted relation: a "precedes transition by" or lead-time relation from an indicator to a transition with a horizon attached; BCSOR:102 indicator of carries no horizon and BCSOR:108 has horizon would have to be stacked on top of it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
