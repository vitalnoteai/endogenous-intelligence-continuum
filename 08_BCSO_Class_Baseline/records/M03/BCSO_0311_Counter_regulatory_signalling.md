---
id: BCSO:0311
label: Counter-regulatory signalling
module: M03
parent: Regulatory process
constraints: A04, A05, A38
predicates: none
links:
  - BCSOR:009 BCSO:0027 | regulated by: opposing signals regulate one shared variable
  - BCSOR:013 BCSO:0032 | the two arms act through opposing effectors
  - BCSOR:064 BCSO:0315 | maps to: where no reference signal is compared, the balance yields a settling point
  - BCSOR:025 BCSO:0043 | contributes to: opposed arms give bidirectional correction and tighter stability
  - BCSOR:022 BCSO:0069 | increases burden on: holding a variable by opposed active signalling is energetically costly
  - BCSOR:111 BCSO:0036 | inhibits: opposed signalling limits runaway excursions driven by positive feedback
  - BCSOR:121 BCSO:0312 | modulates: each arm sets the effective gain seen by the other
---
# BCSO:0311 Counter-regulatory signalling

## 1. Identity
ID BCSO:0311, label Counter-regulatory signalling, module M03 Regulation & Control, parent Regulatory process (upper level).
Definition: "Regulatory arrangement in which opposing signals act on the same regulated variable in opposite directions, its value set by their balance."
RC-3.0 draft class, Tier 1. Development record; the release definition controls.

## 2. Ontological category
Named "arrangement" in the definition but placed under Regulatory process; the record reads it as the ongoing process of opposed signalling, with the arrangement as its structural basis. [authoring judgment]

## 3. Scope and distinctions
An instance names one regulated variable, at least two signals acting on it in opposite directions, and the effectors each acts through. Insulin against glucagon on plasma glucose is the canonical instance [S1, high]. Sympathetic against parasympathetic drive on heart rate is a second [S2, high].
- Negative feedback BCSO:0035: deviation-reducing action, which each arm may implement; this class is about two arms pulling opposite ways on one variable.
- Homeostatic regulation BCSO:0039: the regulatory process as a whole; counter-regulation is one architecture for it.
- Settling point BCSO:0315: the value that emerges when opposed processes balance with no explicit reference comparison; counter-regulatory signalling is the usual mechanism behind one.
- Gain modulation BCSO:0631 (Tier 1, M22): multiplicative change to a transfer slope; here the arms act on the variable itself, though each changes the other's effective gain.
- Compensation BCSO:0065: one arm pushing harder against a persisting deficit, which counter-regulation makes possible and makes costly.

## 4. Necessary conditions
- One shared regulated variable (remove the sharing and the signals are independent).
- At least two signals with opposite sign of effect on that variable.
- Both arms capable of being active at the same operating point, so the value is set by balance, not by sequential switching.

## 5. Required attributes
- `regulated_variable_ref`, `arms[]` each with sign, effector, concentration or firing rate, basal tone, and maximum, `balance_point`, `cost` (energy or burden), `time` (A02).

## 6. Connections
- is_a Regulatory process (upper level).
- regulated by (BCSOR:009) BCSO:0027 Regulated variable: the single variable both arms act on.
- acts through (BCSOR:013) BCSO:0032 Effector: hepatic glucose output and peripheral uptake; SA-node sympathetic and vagal terminals.
- maps to (BCSOR:064) BCSO:0315 Settling point: the balance value when no reference comparison is made.
- contributes to (BCSOR:025) BCSO:0043 Stability: push-pull control corrects in both directions and shortens response time.
- increases burden on (BCSOR:022) BCSO:0069 Adaptive burden: opposed tonic activity costs substrate and, in the catecholamine case, myocardial oxygen.
- inhibits (BCSOR:111) BCSO:0036 Positive feedback: an intact opposing arm limits self-amplifying excursions.
- modulates (BCSOR:121) BCSO:0312 Gain: each arm changes the slope of response to the other (accentuated antagonism).
- Incoming: Counter-regulatory failure appears clinically as hypoglycaemia unawareness, a loss of one arm.

## 7. Domain profile bindings
Not warranted: the arrangement spans several hormone systems and has no single code; profiles bind the individual hormones and variables instead.

## 8. Physiological exemplar
Glucose: insulin lowers and glucagon raises plasma glucose; as glucose falls, insulin secretion is suppressed first (at about 4.6 mmol/L), glucagon and adrenaline are released next (around 3.6 to 3.9 mmol/L), and symptoms appear lower still [S1, high] [S3, high]. Heart rate: vagal and sympathetic drives converge on the SA node, and their interaction is non-additive, vagal effects being larger at high sympathetic tone (accentuated antagonism) [S2, high]. In haemorrhage, withdrawal of vagal tone and rise of sympathetic tone act together on heart rate; at the phase II switch, sympathetic withdrawal reverses this, and heart rate falls while pressure collapses [S4, moderate].

## 9. Failure and pathophysiology
Losing one arm leaves unopposed regulation. In long-duration type 1 diabetes the glucagon response to hypoglycaemia is lost and the adrenaline response is attenuated, producing hypoglycaemia-associated autonomic failure and unawareness [S3, high]. Pharmacological arm removal: non-selective beta-blockade removes the sympathetic chronotropic arm, so heart rate cannot rise in haemorrhage, and the compensatory tachycardia that would mark the state is absent [S5, low] [authoring judgment].

## 10. Observables and measurement
Each arm is measured separately: plasma insulin (pmol/L), glucagon (ng/L), adrenaline (nmol/L); heart-rate variability indices for autonomic balance (high-frequency power for vagal, dimensionless or ms2). Balance itself is inferred from the regulated variable plus at least one arm, never from the variable alone [S1, high] [S2, high].

## 11. Temporal behaviour
Neural arms act within one to a few heartbeats (vagal within a beat, sympathetic over several seconds), hormonal arms within minutes, and counter-regulatory hormones such as cortisol over tens of minutes to hours [S2, high] [S3, high].

## 12. Clinical reasoning use
Question: is the variable in range because both arms are balanced, or because one arm is absent or blocked? The error from ignoring it is reading a normal heart rate in a beta-blocked bleeding patient as absence of compensation [S5, low] [authoring judgment].

## 13. Intervention and pharmacological evidence
Beta-blockade blunts the heart-rate rise of baroreflex compensation and can mask the tachycardia used to recognize shock; pre-injury beta-blockade in trauma is associated with worse outcome in older patients and with an attenuated heart-rate response, so tachycardia cannot be required as a sign of compensation in these patients [Evidence: observational] [S5, low]. Glucagon is given for severe hypoglycaemia precisely as replacement of the missing opposing arm [Evidence: guideline] [S6, high]. Adding noradrenaline in shock drives one arm of the cardiovascular pair harder; it does not restore the other [Evidence: guideline] [S7, high].

## 14. Non-biological realization
Push-pull controllers or opponent channels: a heater and a chiller both active on one temperature loop, giving fast bidirectional control at higher energy cost than either alone. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
For a regulated variable y with opposed arms a (raising) and b (lowering): dy/dt = k_a * a(t) − k_b * b(t) − d(t), with a and b each a response function of y (a = A(y), b = B(y)). The balance value y* solves k_a A(y*) = k_b B(y*) + d; implicit differentiation gives the disturbance sensitivity dy*/dd = 1 / (k_b B'(y*) − k_a A'(y*)), so opposed slopes add in the denominator and reduce the excursion per unit disturbance — this is the formal content of push-pull control [S8, high] [authoring judgment]. Loss of one arm (k_a -> 0) multiplies that sensitivity.

## 16. Parameters and ranges
- plasma glucose at which insulin secretion is suppressed | G_insulin | about 4.6 | mmol/L | [S3, high]
- plasma glucose at which glucagon and adrenaline are released | G_counter | about 3.6 to 3.9 | mmol/L | [S3, high]
- vagal effect latency at the SA node | tau_vagal | under 1 (within a beat) | s | [S2, high]
- sympathetic chronotropic effect latency | tau_symp | about 5 | s | [S2, high]
- disturbance sensitivity of the balance value | dy*/dd | 1 / (k_b B' − k_a A') | variable per unit disturbance | [authoring judgment]

## 17. Computational realization
A `CounterRegulatory` structure: one regulated variable with a list of signed arms, each with tone, maximum and effector. RT05 evaluates balance and flags any arm whose contribution is pinned at zero or at maximum; RT07 must not infer absence of compensation from the regulated variable when a declared arm is pharmacologically blocked (the beta-blocker case); RT11 raises an obligation to re-read compensation on multi-channel evidence when an arm is blocked (P003's channel rule). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It qualifies P003 StrainedCompensation: the effort channels the profile names must not all sit on one arm, or a blocked arm reads as low effort. [authoring judgment]

## 19. Executable check
`counter_regulatory_balance(v, arms)` returns the signed contribution of each arm and a balance residual. It refuses to report balance when fewer than two arms are declared, and refuses to conclude "no compensation" when an arm is marked blocked or absent, returning UNKNOWN instead (A12).

## 20. Falsifier
If removing or blocking one arm left the regulated variable's disturbance sensitivity unchanged, the arrangement was not counter-regulatory for that variable. The glucagon-deficient and beta-blocked cases show the opposite, so the claim is testable and currently holds.

## 21. Competency questions
- Which signals act in opposite directions on this variable, and what is each one's current tone?
- Is one arm blocked, absent or saturated, and what does that do to the excursion after a disturbance?
- Does a normal value here mean balance or mean one arm missing?

## 22. Axiom bindings
- A04 Targeted regulation: the shared regulated variable must reference a target or viability constraint, even when the balance yields a settling point rather than a set point.
- A05 Action is not success: tonic activity in both arms does not entail that the variable is held where it should be.
- A38 Goal plurality: opposed arms may serve different objectives (glucose supply against storage), so the profile must declare priority.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; insulin, glucagon and glucose regulation chapter; page to confirm.
- S2: Levy MN, 1971, Sympathetic-parasympathetic interactions in the heart, Circulation Research 29(5):437 to 445, doi:10.1161/01.RES.29.5.437.
- S3: Cryer PE, 2013, Mechanisms of hypoglycemia-associated autonomic failure in diabetes, New England Journal of Medicine 369(4):362 to 372, doi:10.1056/NEJMra1215228.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305.
- S5: Neideen T, Lam M and Brasel KJ, 2008, Preinjury beta blockers are associated with increased mortality in geriatric trauma patients, Journal of Trauma 65(5):1016 to 1020, doi:10.1097/TA.0b013e3181897eac; volume and page to confirm.
- S6: American Diabetes Association Professional Practice Committee, 2024, Standards of Care in Diabetes, Diabetes Care 47(Supplement 1); glycemic goals and hypoglycaemia section; page to confirm.
- S7: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143, doi:10.1097/CCM.0000000000005337.
- S8: Khoo MCK, 2018, Physiological Control Systems: Analysis, Simulation, and Estimation, 2nd edition, Wiley-IEEE Press; static analysis of closed-loop systems; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the definition calls the class a "regulatory arrangement" while the parent is Regulatory process; arrangement and process are different categories and the mismatch should be resolved, either by rewording the definition as a process or by reparenting under a structural class. Relation wished for: "opposes / opposed by" between the two arms, which here has to be expressed through BCSOR:111 inhibits and BCSOR:121 modulates, neither of which says that the two signals act on one variable with opposite sign. Source S5's first entry is cited with low confidence in its bibliographic details.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
