---
id: BCSO:0313
label: Loop gain
module: M03
parent: BCSO:0312
constraints: A04, A05, A43
predicates: none
links:
  - BCSOR:117 BCSO:0034 | quality of: loop gain is a quality of a closed feedback loop
  - BCSOR:025 BCSO:0043 | contributes to: loop gain sets the stability margin of the loop
  - BCSOR:111 BCSO:0041 | inhibits: higher loop gain leaves a smaller residual control error
  - BCSOR:024 BCSO:0036 | causes: loop gain above one around the loop produces self-amplifying oscillation
  - BCSOR:018 BCSO:0072 | constrained by: effector saturation collapses effective loop gain to zero
  - BCSOR:027 BCSO:0227 | moderated by: loop delay turns high gain into instability
---
# BCSO:0313 Loop gain

## 1. Identity
ID BCSO:0313, label Loop gain, module M03 Regulation & Control, parent BCSO:0312 Gain.
Definition: "A quality of a feedback loop expressing the ratio of corrective response to the disturbance-induced error, determining correction completeness and stability margin."
RC-3.0 draft class, Tier 1. Development record; the release definition controls.

## 2. Ontological category
The definition says quality; the parent BCSO:0312 Gain is a quantity kind. The record treats loop gain as the value of a dimensionless quantity characterizing a loop, and notes the mismatch in field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names a closed loop, the disturbance it is measured against, the operating point, and a value, usually dimensionless because the loop returns to the same quantity. Guyton's "feedback gain" of the baroreceptor system is the worked physiological instance: the open-loop pressure change divided by the closed-loop change, about 2, meaning the reflex removes roughly two thirds of an imposed pressure disturbance [S1, high].
- Gain BCSO:0312: the parent; applies to a single component as well.
- Stability BCSO:0043: the loop property that loop gain, together with delay, determines.
- Control error BCSO:0041: what remains after correction, 1/(1+L) of the open-loop error.
- Loop gain is not the same as potency or efficacy of any single effector in the loop; it is their product with the sensor and controller gains.

## 4. Necessary conditions
- A closed loop: sensor, controller and effector returning to the regulated variable.
- A declared disturbance and operating point.
- Dimensional consistency around the loop, giving a dimensionless product (A43).

## 5. Required attributes
- `loop_ref` with its components, `disturbance`, `operating_point`, `value` L, `delay` (A27 latency), `method` (open-loop measurement, modelled product of stage gains), `time`.

## 6. Connections
- is_a BCSO:0312 Gain (parent).
- quality of (BCSOR:117) BCSO:0034 Feedback: a loop gain exists only where feedback closes.
- contributes to (BCSOR:025) BCSO:0043 Stability: with delay, L sets the stability margin.
- inhibits (BCSOR:111) BCSO:0041 Control error: residual error is the open-loop error divided by 1 + L.
- causes (BCSOR:024) BCSO:0036 Positive feedback: when the returned signal reinforces rather than opposes and |L| exceeds one at the phase-crossover frequency, the loop oscillates or runs away; asserted under the stated linear model (A14).
- constrained by (BCSOR:018) BCSO:0072 Saturation: a saturated effector contributes zero incremental gain, so effective L collapses.
- moderated by (BCSOR:027) BCSO:0227 Latency: transport and reflex delay convert high gain into instability.
- Incoming: Loop gain is what Gain modulation BCSO:0631 ultimately changes when it acts on a loop component.

## 7. Domain profile bindings
Not warranted: loop gain is a modelled control quantity with no external code; profiles bind the components, not the loop quantity.

## 8. Physiological exemplar
Baroreflex: in the dog, an acute rise in arterial pressure produced by infusion is roughly a third of the rise seen with the reflex interrupted, corresponding to a feedback gain of about 2, so the reflex corrects about two thirds of an acute disturbance [S1, high]. Loop gain is also finite and operating-point dependent: at the plateaus of the baroreceptor curve the sensor contributes near-zero gain, so the loop stops correcting [S1, high]. Periodic breathing and Cheyne-Stokes respiration are the clinical face of excessive ventilatory loop gain with circulatory delay [S2, high].

## 9. Failure and pathophysiology
Too low: incomplete correction and large excursions, as in autonomic failure, where orthostatic pressure falls go uncorrected [S3, moderate]. Too high with delay: oscillation, as in Cheyne-Stokes breathing in heart failure, where prolonged circulation time increases the effective delay of the chemoreflex loop [S2, high]. Collapse to zero: in haemorrhage beyond roughly 30 percent loss, sympathoinhibition and effector saturation end correction, and pressure falls steeply [S4, moderate].

## 10. Observables and measurement
Open-loop gain requires interrupting the loop (experimental vascular isolation, or in ventilatory control the proportional-assist ventilation runaway method), which is rarely possible clinically; otherwise L is estimated from the closed-loop response to a known disturbance, L = (open-loop excursion / closed-loop excursion) − 1 [S1, high] [S2, high].

## 11. Temporal behaviour
L itself is a steady-state ratio; the loop's stability depends on how L falls with frequency against the loop delay. Baroreflex loop delay is of the order of a second for the vagal arm and several seconds for the sympathetic arm; chemoreflex loop delay runs to tens of seconds in heart failure [S2, high] [S5, high].

## 12. Clinical reasoning use
Question: how much of this disturbance will the body itself remove, and will the correction overshoot? The error from ignoring it is attributing an improvement wholly to a drug when the reflex loop removed most of the disturbance, or missing that a loop with high gain and long delay will oscillate rather than settle [authoring judgment].

## 13. Intervention and pharmacological evidence
Beta-blockade lowers the chronotropic contribution to baroreflex loop gain, reducing correction of an acute pressure fall [Evidence: mechanistic] [S5, high]. In heart failure with Cheyne-Stokes breathing, treatments that shorten circulatory delay or lower chemoreflex gain reduce the oscillation, consistent with the loop-gain account; adaptive servo-ventilation, by contrast, increased mortality in HFrEF with predominant central sleep apnoea, so lowering the oscillation is not by itself beneficial [Evidence: RCT] [S6, high].

## 14. Non-biological realization
Controller gain in a PID or reinforcement-learning update loop: too high gives oscillation, too low leaves steady-state error. Mapping kind: formal; TM0. [authoring judgment]

## 15. Mathematical representation
For a loop with forward path G and feedback path H, loop gain L = G H (dimensionless). Closed-loop response to a disturbance d: y = d/(1 + L), so residual error is 1/(1 + L) of the uncorrected error and correction completeness is L/(1 + L) [S7, high]. Guyton's feedback gain is defined as (open-loop change / closed-loop change) − 1, so L = 2 means correction of 2/3 [S1, high]. Stability (Nyquist): the loop is unstable when |L(jw)| ≥ 1 at the frequency where the phase of L reaches −180 degrees; a pure delay T contributes phase −wT, so increasing delay destabilizes a loop at fixed |L| [S7, high]. Ventilatory loop gain is the product of controller gain (ventilatory response per unit PaCO2) and plant gain (PaCO2 change per unit ventilation), with oscillation when the product approaches one at the loop's resonant frequency [S2, high].

## 16. Parameters and ranges
- baroreflex feedback gain, acute pressure disturbance (dog) | L_baro | about 2 | dimensionless | [S1, high]
- fraction of an acute disturbance corrected at L = 2 | L/(1+L) | about 0.67 | dimensionless | [S1, high]
- residual fraction of error at loop gain L | 1/(1+L) | 1/(1+L) | dimensionless | [S7, high]
- loop gain at which an oscillating loop is marginally stable | L_crit | 1 at the −180 degree phase crossing | dimensionless | [S7, high]
- vagal arm baroreflex loop delay | T_vagal | under about 1 | s | [S5, high]
- blood loss beyond which baroreflex correction collapses | L_phaseII | about 30 | percent of blood volume | [S4, moderate]

## 17. Computational realization
A `LoopGain` record: loop components and their gains, disturbance, operating point, delay, value, method. RT05 uses L to predict how much of a disturbance the system will self-correct, and flags any loop whose effective L has collapsed because a component saturated; RT07 attributes response between intervention and self-correction using L rather than assuming the whole change is the intervention's (relevant to P018 MechanismMatched). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. L qualifies P004 Decompensated: the transition is in part the collapse of effective loop gain, so a loop-gain estimate is evidence for the transition rather than a separate signal. [authoring judgment]

## 19. Executable check
`loop_gain(loop, operating_point)` returns a dimensionless value with a method and a delay. It refuses a loop gain whose stage units do not cancel around the loop (A43), refuses to report L when a loop component is marked saturated (returns effective L of zero with a flag), and refuses a stability verdict when no delay is declared.

## 20. Falsifier
If a disturbance of known size produced the same excursion with the loop open and with it closed, loop gain is zero for that disturbance, and any declared non-zero value is wrong. If a loop with declared L well above one and a long declared delay never oscillated under repeated disturbance, the linear stability account applied to it is wrong.

## 21. Competency questions
- How much of this disturbance will the loop itself correct, and how much error will remain?
- Is the loop's effective gain intact, or has a component saturated or been blocked?
- Does this loop's combination of gain and delay predict settling or oscillation?

## 22. Axiom bindings
- A04 Targeted regulation: a loop gain presupposes a regulated variable with a target region.
- A05 Action is not success: a high loop gain does not entail that the variable is in range, since saturation and delay can defeat it.
- A43 Unit compatibility: stage gains must compose to a dimensionless product.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; nervous regulation of the circulation, feedback gain of the baroreceptor system; page to confirm.
- S2: White DP, 2005, Pathogenesis of obstructive and central sleep apnea, American Journal of Respiratory and Critical Care Medicine 172(11):1363 to 1370, doi:10.1164/rccm.200412-1631SO.
- S3: Freeman R et al., 2011, Consensus statement on the definition of orthostatic hypotension, neurally mediated syncope and the postural tachycardia syndrome, Clinical Autonomic Research 21(2):69 to 72, doi:10.1007/s10286-011-0119-5.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305.
- S5: Levy MN, 1971, Sympathetic-parasympathetic interactions in the heart, Circulation Research 29(5):437 to 445, doi:10.1161/01.RES.29.5.437.
- S6: Cowie MR et al., 2015, Adaptive servo-ventilation for central sleep apnea in systolic heart failure (SERVE-HF), New England Journal of Medicine 373(12):1095 to 1105, doi:10.1056/NEJMoa1506459.
- S7: Khoo MCK, 2018, Physiological Control Systems: Analysis, Simulation, and Estimation, 2nd edition, Wiley-IEEE Press; closed-loop analysis, stability and loop gain; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the definition calls loop gain "a quality of a feedback loop" while the parent BCSO:0312 Gain is a quantity kind; one of the two should be adjusted. The definition also folds two distinct properties into one quantity, correction completeness (a static property, L/(1+L)) and stability margin (a frequency-domain property that depends on delay as well as L); a profile must say which is meant, and this record keeps both with the delay attribute required. Wanted link: BCSOR:027 moderated by to a dedicated Delay or Transport delay class if one is added; BCSO:0227 Latency is used instead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
