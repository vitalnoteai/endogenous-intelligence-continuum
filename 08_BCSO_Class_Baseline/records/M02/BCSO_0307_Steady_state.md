---
id: BCSO:0307
label: Steady state
module: M02
parent: BCSO:0016
constraints: A02, A08, A45
predicates: none
links:
  - BCSOR:103 BCSO:0852 | is about: a steady state is the condition in which the balance relation has zero accumulation
  - BCSOR:018 BCSO:0853 | constrained by: the state is held by balanced fluxes and ends when one changes
  - BCSOR:071 BCSO:0228 | approach to steady state takes a multiple of the system time constant
  - BCSOR:041 BCSO:0580 | requires precondition: steady-state exposure metrics are only interpretable once the state is reached
  - BCSOR:064 BCSO:0500 | maps to: a stable steady state is a point attractor of the modeled dynamics
  - BCSOR:030 BCSO:0304 | evidence against: time-invariance alone is not evidence of normal function
---
# BCSO:0307 Steady state

## 1. Identity
ID BCSO:0307, label Steady state, module M02 Function & State, parent BCSO:0016 System state.
Definition: "A system state in which state variables are time-invariant, or repeat each cycle under periodic input, because inflows, outflows and internal production balance; may be sustained by continuous flux."
RC-3.0 draft class, Tier 1. Development record; the release definition controls.

## 2. Ontological category
A state, time-indexed over an interval rather than an instant, since invariance is a property of an interval. Parent System state BCSO:0016 fits. [authoring judgment]

## 3. Scope and distinctions
An instance declares which variables are invariant, over what interval, within what tolerance, and under what input. A noradrenaline infusion held at a fixed rate reaches a steady plasma concentration within a few minutes, because its half-life is about 2 to 3 minutes [S1, moderate]. A patient in a stable shock state is also in a steady state: steadiness does not mean health (A08).
- Normal functional state BCSO:0304: in-range function with reserve; a steady state may be far outside range.
- Stabilized state BCSO:0156: the transition into relative steadiness after deterioration.
- Settling point BCSO:0315: a steady state whose value emerges from opposing processes without any reference signal; this class says nothing about how the value is set.
- Equilibrium in the thermodynamic sense: no flux. A physiological steady state is usually a non-equilibrium state held by continuous flux, which the definition allows explicitly.
- Attractor BCSO:0500 (Tier 1): the limit set a stable steady state corresponds to in a model.

## 4. Necessary conditions
- Declared variables whose change over the declared interval is within a declared tolerance (dx/dt ≈ 0, or cycle-to-cycle repetition under periodic input).
- Balanced inflow, outflow, production and consumption (A balance relation holds with zero accumulation).
- A declared input: a steady state is always relative to constant or periodic driving.

## 5. Required attributes
- `variables[]`, `interval`, `tolerance` per variable, `input_condition` (constant rate, periodic), `stability` (stable, unstable, marginal) where a model exists, `time` (A02).

## 6. Connections
- is_a BCSO:0016 System state (parent).
- is about (BCSOR:103) BCSO:0852 Balance relation: accumulation equals inflow minus outflow plus generation minus consumption, and here equals zero.
- constrained by (BCSOR:018) BCSO:0853 Flux: the state is held by continuous fluxes; a change in one ends it.
- has latency (BCSOR:071) BCSO:0228 Time constant: approach takes about 4 to 5 time constants for roughly 94 to 99 percent of the way.
- requires precondition (BCSOR:041) BCSO:0580 Exposure metric: trough and steady-state AUC are defined only once the state is reached.
- maps to (BCSOR:064) BCSO:0500 Attractor: a stable steady state is a point attractor of the model.
- evidence against (BCSOR:030) BCSO:0304 Normal functional state: time-invariance by itself does not support a normality claim.
- Incoming: Settling point BCSO:0315 is a kind of steady value; Steady state is the timing precondition for therapeutic drug monitoring.

## 7. Domain profile bindings
Not warranted: steady state is a timing condition declared per model and per drug, without a matching terminology code.

## 8. Physiological exemplar
Pharmacokinetic: on a constant intravenous infusion with first-order elimination, concentration approaches C_ss = infusion rate divided by clearance, reaching about 94 percent at 4 half-lives and about 97 percent at 5 [S2, high]. For noradrenaline (half-life about 2 to 3 minutes) this is roughly 10 to 15 minutes, which is why titration steps are spaced minutes apart [S1, moderate] [authoring judgment]. Physiological: a resting adult holds arterial pressure near-constant while cardiac output and venous return balance; the steadiness is sustained by continuous flux, not by absence of flow [S3, high].

## 9. Failure and pathophysiology
Measuring a drug concentration before steady state and reading it as the maintenance level underestimates the eventual value; with a loading dose omitted this is the usual cause of apparent underdosing [S2, high]. In shock, reduced clearance raises C_ss for the same infusion rate and lengthens time to steady state, so a patient titrated on earlier kinetics can drift above target [S4, moderate]. Second failure: calling a stable shock state "stable" in the sense of safe (A08) [authoring judgment].

## 10. Observables and measurement
Judged from a series, not one point: a declared variable with a slope not significantly different from zero over the interval (for example MAP within 5 mmHg over 30 minutes), or repeated pre-dose troughs within a declared tolerance [S2, high] [authoring judgment].

## 11. Temporal behaviour
Time to steady state is set by the system's own time constant, not by dose: about 1 half-life for 50 percent, 4 for about 94 percent, 5 for about 97 percent [S2, high]. Changing the rate restarts the approach with the same time constant.

## 12. Clinical reasoning use
Question: is this value the system's maintained level, or a point on a rising curve? The error from ignoring the class is both premature escalation (dose raised before the previous step has taken effect) and premature reassurance. [authoring judgment]

## 13. Intervention and pharmacological evidence
Therapeutic drug monitoring is specified relative to steady state: vancomycin AUC-guided dosing uses concentrations with an explicit assumption about whether steady state has been reached, and recommends Bayesian estimation when it has not [Evidence: guideline] [S5, high]. Noradrenaline is titrated in small steps every few minutes because its short half-life makes each step reach steady state quickly [Evidence: expert consensus] [S1, moderate].

## 14. Non-biological realization
Equilibrium between periodic reinforcement and forgetting; a queue whose arrival and service rates balance, so length is constant while throughput is high. Mapping kind: formal; TM0. [authoring judgment]

## 15. Mathematical representation
Continuous: x* with f(x*, u, theta) = 0, so dx/dt = 0; stability from the eigenvalues of A = ∂f/∂x at x* (all real parts negative for asymptotic stability) [S6, high]. One-compartment infusion: dC/dt = R0/V − (CL/V) C, giving C_ss = R0/CL and C(t) = C_ss (1 − e^(−t/tau)) with tau = V/CL = t_half/ln2 [S2, high]. Periodic case: x(t + T) = x(t) for the driving period T (a limit cycle), the correct form for cardiac and respiratory variables.

## 16. Parameters and ranges
- fraction of steady state at 4 half-lives | F_4 | about 0.94 | dimensionless | [S2, high]
- fraction of steady state at 5 half-lives | F_5 | about 0.97 | dimensionless | [S2, high]
- noradrenaline elimination half-life | t_half | about 2 to 3 | min | [S1, moderate]
- steady-state concentration on constant infusion | C_ss | R0 / CL | mass per volume | [S2, high]
- MAP tolerance for declaring a haemodynamic steady state | eps_MAP | 5 | mmHg over 30 min | [authoring judgment]

## 17. Computational realization
A `SteadyState` assertion computed over a window: slope of each declared variable within tolerance, inputs constant or periodic across the window. RT05 computes it; RT07 uses it to gate response assessment, refusing to score a titration step before the step's steady state is reached; RT11 records that an exposure metric asserted before steady state is provisional (A12). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It is a precondition for P017 ReassessmentRequired: a response judged outside the expected temporal window cannot be called nonresponse if steady state had not been reached (adequate exposure, A20). [authoring judgment]

## 19. Executable check
`steady_state(series, tolerance, window)` returns TRUE, FALSE or UNKNOWN. It refuses TRUE when the input changed inside the window, refuses TRUE on a single sample, and returns UNKNOWN when the window is shorter than 4 declared time constants.

## 20. Falsifier
If a variable declared to be at steady state, under unchanged input, drifted beyond its tolerance over the following interval of equal length, the assertion was wrong. If a drug concentration under a constant infusion did not plateau near R0/CL after about 5 half-lives, the first-order kinetic model behind the claim is wrong for that agent.

## 21. Competency questions
- Has this variable reached its maintained level under the current input, or is it still approaching?
- How long must we wait after a rate change before a measurement means anything?
- Is a steady value evidence of stability in the safety sense, or only of balance?

## 22. Axiom bindings
- A02 State-time binding: steadiness is asserted over a declared interval.
- A08 Health beyond output: a steady value does not establish health; it may be a stable pathological state.
- A45 Reference contextuality: tolerance and expected steady-state values depend on population, regime and method.

## 23. Source register
- S1: Smith MD and Maani CV, Norepinephrine, StatPearls, NCBI Bookshelf, NBK537259; last update year to confirm.
- S2: Brunton LL, Knollmann BC and Hilal-Dandan R (editors), 2017, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; pharmacokinetics chapter; edition and page to confirm.
- S3: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; venous return and cardiac output chapters; page to confirm.
- S4: Smith BS et al., 2012, Introduction to drug pharmacokinetics in the critically ill patient, Chest 141(5):1327 to 1336, doi:10.1378/chest.11-1396.
- S5: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious MRSA infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864, doi:10.1093/ajhp/zxaa036.
- S6: Khalil HK, 2002, Nonlinear Systems, 3rd edition, Prentice Hall; equilibrium points and Lyapunov's indirect method; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the why_needed field for this class reads "Required timing for TDM and for judging response", which is one use of the class, not a reason that covers its general dynamical sense; the definition itself is broader and is what this record follows. The class merges the time-invariant and the periodic cases, which need different tests (slope versus cycle-to-cycle comparison); a profile must say which applies. Wanted link: BCSOR:041 requires precondition to Therapeutic drug monitoring, if such a class exists at a later tier.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
