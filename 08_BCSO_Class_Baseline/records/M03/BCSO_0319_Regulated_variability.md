---
id: BCSO:0319
label: Regulated variability
module: M03
parent: System quality
constraints: A03, A08, A15, A45
predicates: none
links:
  - BCSOR:117 BCSO:0027 | quality of: the structured fluctuation inheres in a regulated variable around its operating point
  - BCSOR:026 BCSO:0039 | mediated by: the fluctuation is produced by intact, interacting homeostatic loops
  - BCSOR:102 BCSO:0045 | indicator of: preserved regulated variability stands in for adaptability; its loss for reduced adaptability
  - BCSOR:028 BCSO:0467 | manifests as: respiratory sinus arrhythmia and other rhythmic components of heart rate
  - BCSOR:111 BCSO:0724 | inhibited by: ageing reduces regulated variability
---
# BCSO:0319 Regulated variability

## 1. Identity
ID BCSO:0319, label Regulated variability, module M03 Regulation & Control, release parent System quality (upper level).
Definition: "Structured, non-random fluctuation of a regulated variable around its operating point that reflects intact multi-loop regulation and adaptability."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
A quality of a regulated variable's time course, measured over a window. Parent System quality fits, though the quality inheres in a variable and the system that regulates it jointly. [authoring judgment]

## 3. Scope and distinctions
An instance names the variable, the window, the metric (time-domain, frequency-domain or nonlinear), and the regulating loops thought to produce it. Heart rate variability is the canonical case: high-frequency power (0.15 to 0.4 Hz) reflects vagally mediated respiratory sinus arrhythmia; low-frequency power (0.04 to 0.15 Hz) mixes sympathetic and vagal baroreflex activity [S1, high].
- Noise BCSO:0107: random, unstructured fluctuation; regulated variability has correlation structure tied to identifiable loops.
- Stability BCSO:0043: a regulated variable can be stable and variable; loss of variability is not gain in stability.
- Critical slowing down BCSO:0502: rising variance and autocorrelation near a tipping point; increased variance there signals loss of resilience, the opposite reading. A profile must say which pattern a change in variance means.
- Oscillation BCSO:0467: one component of regulated variability, not the whole of it.

## 4. Necessary conditions
- A regulated variable with an operating point.
- Fluctuation with structure (spectral peaks, long-range correlation, complexity) not explained by measurement noise.
- Attribution of that structure to regulating loops.

## 5. Required attributes
- `variable_ref`, `window` (A02; 5 min short-term or 24 h long-term for HRV), `metric` (SDNN, RMSSD, HF, LF, entropy, DFA alpha), `recording_conditions` (posture, breathing, drugs), `reference_population` (A45), `artefact_handling`.

## 6. Connections
- is_a System quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0027 Regulated variable.
- mediated by (BCSOR:026) BCSO:0039 Homeostatic regulation: vagal, baroreflex and thermoregulatory loops generate the spectral components [S1, high].
- indicator of (BCSOR:102) BCSO:0045 Adaptability: reduced complexity accompanies ageing and disease [S2, moderate].
- manifests as (BCSOR:028) BCSO:0467 Oscillation: respiratory sinus arrhythmia, Mayer waves.
- inhibited by (BCSOR:111) BCSO:0724 Ageing: HRV and its complexity decline with age [S2, moderate].

## 7. Domain profile bindings
Not warranted: HRV metrics have no stable LOINC codes across devices in any named profile, and the quality itself is not coded.

## 8. Physiological exemplar
Heart rate in a healthy resting adult fluctuates with breathing (respiratory sinus arrhythmia), with baroreflex oscillations near 0.1 Hz, and with slower thermoregulatory and hormonal rhythms [S1, high]. After acute myocardial infarction, 24-hour SDNN below 50 ms was associated with a 5.3-fold higher mortality than SDNN above 100 ms [S3, moderate]. In neonatal sepsis, reduced variability with transient decelerations precedes clinical signs, the basis for heart rate characteristics monitoring [S4, moderate].

## 9. Failure and pathophysiology
Loss: autonomic neuropathy, heart failure, ageing, sepsis and brain death reduce HRV toward a metronomic rhythm [S2, moderate] [S3, moderate]. Misreading: beta-blockade, pacing, ectopic beats and atrial fibrillation alter or invalidate HRV metrics; in haemorrhage, rising sympathetic drive and changing respiration shift spectral power, and a single metric is not a valid compensation signal [S1, high] [authoring judgment].

## 10. Observables and measurement
RR intervals from ECG with ectopy removed; time-domain SDNN, RMSSD; frequency-domain HF and LF power from at least 2 min (HF) or 5 min recordings; nonlinear entropy and detrended fluctuation measures [S1, high].

## 11. Temporal behaviour
Short-term (5 min) and long-term (24 h) metrics capture different components and are not interchangeable [S1, high]. Loss of variability can precede clinical deterioration by hours, as in neonatal sepsis [S4, moderate].

## 12. Clinical reasoning use
Question: are the regulating loops intact, beyond whether the variable is in range? Ignoring regulated variability reads a normal mean heart rate as normal regulation; over-reading it treats a drug or rhythm effect as autonomic failure [S1, high].

## 13. Intervention and pharmacological evidence
In very low birth weight neonates, displaying a heart rate characteristics index (based on reduced variability and decelerations) reduced mortality in a randomized trial [Evidence: RCT] [S4, moderate]. Beta-blockers alter HRV, so HRV under beta-blockade is not comparable to an untreated reference [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
Healthy variance in an agent's outputs (exploration noise, diversity of generated solutions); collapse of output diversity, as in mode collapse, as a degradation sign. Mapping kind: analogical; TM0. [authoring judgment]

## 15. Mathematical representation
For RR series r_1..r_N: SDNN = sd(r); RMSSD = sqrt(mean((r_{i+1} − r_i)²)); band power P_band = ∫_band S(f) df from the power spectral density S(f) [S1, high]. Complexity by sample entropy or DFA exponent α [S2, moderate].

## 16. Parameters and ranges
- HF band, vagally mediated respiratory component | f_HF | 0.15 to 0.4 | Hz | [S1, high]
- LF band | f_LF | 0.04 to 0.15 | Hz | [S1, high]
- 24 h SDNN marking high post-infarction risk | SDNN_low | below 50 | ms | [S3, moderate]
- relative mortality risk, SDNN below 50 versus above 100 ms after MI | RR_SDNN | about 5.3 | dimensionless | [S3, moderate]

## 17. Computational realization
A `Variability` feature computed by RT04 from a signal window with its metric, window, artefact handling and drug context. RT05 compares it only against a reference matched for window, method and population (A45), and refuses to read it under pacing or atrial fibrillation. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It may be one profile-named input to P009 Recovered (Robustness term) or P003 StrainedCompensation, never the sole channel. [authoring judgment]

## 19. Executable check
`variability(signal, window, metric)` returns a value with its context. It refuses a frequency-domain metric on a window shorter than its band requires, refuses computation on a non-sinus or paced rhythm, and refuses comparison to a reference from a different window length.

## 20. Falsifier
If HRV loss carried no prognostic information after adjustment for heart rate and ejection fraction in independent cohorts, its use as a marker of intact regulation would be wrong for that population.

## 21. Competency questions
- Are the regulating loops intact even though the variable is in range?
- Is this change in variance loss of regulation or approach to a tipping point?
- Is the metric valid under this rhythm and these drugs?

## 22. Axiom bindings
- A03 Observation-state separation: an HRV metric is an observation of regulation, not regulation.
- A08 Health beyond output: a normal mean value does not show intact regulation.
- A15 Association non-equivalence: low HRV predicts mortality; it is not shown to cause it.
- A45 Reference contextuality: references depend on age, window and method.

## 23. Source register
- S1: Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology, 1996, Heart rate variability: standards of measurement, physiological interpretation and clinical use, Circulation 93(5):1043 to 1065, doi:10.1161/01.CIR.93.5.1043.
- S2: Goldberger AL, Amaral LAN, Hausdorff JM, Ivanov PCh, Peng CK and Stanley HE, 2002, Fractal dynamics in physiology: alterations with disease and aging, PNAS 99 Suppl 1:2466 to 2472, doi:10.1073/pnas.012579499.
- S3: Kleiger RE, Miller JP, Bigger JT Jr and Moss AJ, 1987, Decreased heart rate variability and its association with increased mortality after acute myocardial infarction, American Journal of Cardiology 59(4):256 to 262, doi:10.1016/0002-9149(87)90795-8; abstract read in this session (PMID 3812275).
- S4: Moorman JR et al., 2011, Mortality reduction by heart rate characteristic monitoring in very low birth weight neonates: a randomized trial, Journal of Pediatrics 159(6):900 to 906; volume and pages to confirm.

## 24. Known gaps and limitations
Release finding: the definition builds the interpretation ("reflects intact multi-loop regulation and adaptability") into the class, so a fluctuation that does not reflect it is excluded by definition; a profile needs an operational test separating regulated variability from noise and from critical slowing down (BCSO:0502). BCSOR:102 indicator of formally ranges over states and variables, and Adaptability BCSO:0045 is a system quality; the link is a stretch. The LF band is not a clean sympathetic index [S1, high].

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
