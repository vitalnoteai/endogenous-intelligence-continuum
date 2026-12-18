---
id: BCSO:0315
label: Settling point
module: M03
parent: BCSO:0027
constraints: A04, A14, A31
predicates: none
links:
  - BCSOR:030 BCSO:0028 | evidence against: a settling point is reached without comparison to a reference signal
  - BCSOR:026 BCSO:0311 | mediated by: opposing processes in balance produce the settling value
  - BCSOR:064 BCSO:0307 | maps to: a settling point is the value of a variable at a steady state
  - BCSOR:039 BCSO:0139 | targets: mistaking a settling point for a set point misidentifies the intervention target
  - BCSOR:011 BCSO:0303 | estimated by: the settling value is derived from a model of the opposing processes
  - BCSOR:018 BCSO:0213 | constrained by: the settling value holds only under declared conditions of the balance
---
# BCSO:0315 Settling point

## 1. Identity
ID BCSO:0315, label Settling point, module M03 Regulation & Control, parent BCSO:0027 Regulated variable.
Definition: "An equilibrium value of a variable that emerges from the balance of opposing processes without comparison to an explicit reference signal."
RC-3.0 draft class, Tier 1. Development record; the release definition controls.

## 2. Ontological category
The definition describes a value; the parent BCSO:0027 Regulated variable is a variable. A settling point is better read as the value a variable settles at, that is a quantity value of a regulated variable, and the mismatch is recorded in field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names the variable, the opposing processes, the conditions, and the value they balance at, and makes the negative claim that no reference signal is compared. Two long-standing debates give the clearest instances: body weight, which settling-point accounts explain as the intake-expenditure balance rather than as defence of a stored target [S1, high]; and long-term arterial pressure, which Guyton's renal function-curve account treats as the intersection of pressure natriuresis with intake, that is an emergent balance, against set-point accounts of central resetting [S2, high] [S3, moderate].
- Reference signal BCSO:0028: the explicit target a set-point controller compares against; its absence is what defines this class.
- Target state BCSO:0018 and Target range BCSO:0019: declared by an observer or a profile; a settling point is a property of the system, and a clinician's target may be set at or away from it.
- Steady state BCSO:0307: the state in which variables are time-invariant; a settling point is the value of a variable at such a state, with the added claim about mechanism.
- Operating point BCSO:0021: the state behaviour is evaluated around, regardless of how it was reached.
- Attractor BCSO:0500 (Tier 1): the model-level counterpart; a stable settling point is a point attractor.

## 4. Necessary conditions
- At least two opposing processes acting on the variable (remove one and the value runs away).
- A stable balance: a perturbation away from the value is followed by return, because the opposing rates differ with the variable's own value.
- No comparator against an internally represented reference. This is the hard condition: it is a negative existential claim and must be argued from evidence, not assumed (A14).

## 5. Required attributes
- `variable_ref`, `opposing_processes[]` with their dependence on the variable, `conditions` (diet, activity, sodium intake, temperature), `value` with units, `return_evidence` (perturbation and recovery data), `reference_signal_absent` with its justification, `time`.

## 6. Connections
- is_a BCSO:0027 Regulated variable (parent).
- evidence against (BCSOR:030) BCSO:0028 Reference signal: asserting a settling point is asserting that no reference comparison occurs.
- mediated by (BCSOR:026) BCSO:0311 Counter-regulatory signalling: opposing signals on one variable are the common mechanism of a settling balance.
- maps to (BCSOR:064) BCSO:0307 Steady state: the state at which the settling value is observed.
- targets (BCSOR:039) BCSO:0139 Intervention target: the practical point of the class, since a settling point is moved by changing the balance, not by resetting a target.
- estimated by (BCSOR:011) BCSO:0303 Dynamical model: the value is computed as the root of the balance equation.
- constrained by (BCSOR:018) BCSO:0213 Boundary condition: the value holds under the declared conditions and shifts when they change.
- Incoming: Counter-regulatory signalling BCSO:0311 maps to it.

## 7. Domain profile bindings
Not warranted: settling point is a mechanistic claim about how a value arises, and no terminology distinguishes it from a set point.

## 8. Physiological exemplar
Body weight: on the settling-point account, weight stabilizes where energy intake equals expenditure, and expenditure itself rises with body mass, which gives a stable balance without any stored target; the observed defence of weight after loss is then explained by the intake and expenditure changes that accompany a lower mass [S1, high]. Long-term arterial pressure: in Guyton's analysis, pressure settles where the renal pressure-natriuresis curve crosses sodium and water intake, so chronic pressure is set by renal function and intake rather than by a neural reference; sustained hypertension requires a shifted renal curve [S2, high]. The opposing account holds that the baroreflex and central circuits do resettle a reference, so the question is empirical, not terminological [S3, moderate].

## 9. Failure and pathophysiology
The reasoning failure is the one the class exists to prevent: treating a settling point as a set point leads to interventions aimed at "resetting the target" rather than at the processes whose balance fixes the value [S1, high]. The reverse error also occurs: assuming no reference exists where one does, for example treating the acute baroreflex as a pure balance when it demonstrably compares pressure against an operating reference that can be reset over days [S3, moderate].

## 10. Observables and measurement
The value is measured as the variable's own observable (kg for weight, mmHg for pressure). The claim that it is a settling point is tested by perturbation: displace the variable, remove the displacement, and show return; then show that the return is explained by the measured dependence of each opposing process on the variable, with no residual needing a reference comparison [S1, high] [authoring judgment].

## 11. Temporal behaviour
Settling points are usually slow: body weight over weeks to months, long-term pressure over days to weeks through renal fluid balance [S1, high] [S2, high]. The slowness matters, because a fast acute reflex may hold a variable near a reference while the slow balance sets the level the reflex operates about.

## 12. Clinical reasoning use
Question: is this value defended against a target, or merely where the balance lies? The error from ignoring the distinction is choosing the wrong intervention target: in obesity, acting as though a stored set point must be overridden rather than changing intake and expenditure; in hypertension, ignoring the renal and sodium balance that fixes the chronic level [S1, high] [S2, high].

## 13. Intervention and pharmacological evidence
Interventions that change the balance change the settling value: sodium restriction and diuretics lower chronic arterial pressure by shifting the renal pressure-natriuresis relation, which is the settling-point mechanism rather than a reset target [Evidence: guideline] [S4, high]. GLP-1 receptor agonists reduce intake and lower the weight at which the energy balance settles, with weight regain after discontinuation, consistent with the balance being shifted while the agent is present rather than a target being rewritten [Evidence: RCT] [S5, high].

## 14. Non-biological realization
An emergent market price, or a load balancer's queue depth with no target; the equilibrium between gradient updates and weight decay in training, which settles at a norm no term explicitly specifies. Mapping kind: formal; TM0. [authoring judgment]

## 15. Mathematical representation
For a variable y driven by an increasing process a(y) and a decreasing process b(y): dy/dt = a(y) − b(y); the settling point y* solves a(y*) = b(y*), and is stable when d/dy (a − b) at y* is negative [S6, high]. Energy balance: dW/dt = (I − E(W)) / k, with intake I, mass-dependent expenditure E(W) and an energy density k, so W* satisfies E(W*) = I [S1, high]. The contrast with a set-point controller is structural, not numerical: a set point appears as dy/dt = f(y, u) with u = K (r − y_hat) for an internally represented r and estimate y_hat (the reference signal of BCSO:0028); a settling point has no such r term. Both can produce the same stable value and the same return after perturbation, so the distinction cannot be made from the time course of one variable alone; it needs evidence about the mechanism (A14) [authoring judgment].

## 16. Parameters and ranges
- stability condition at the settling value | d(a−b)/dy at y* | negative | per unit of y per unit time | [S6, high]
- energy imbalance per unit weight change (energy density of tissue change) | k | about 32 (roughly 7700 kcal/kg) | MJ per kg | [S1, moderate]
- time scale of weight settling after an intake change | T_weight | weeks to months | days | [S1, moderate]
- time scale of renal-fluid pressure settling | T_pressure | days to weeks | days | [S2, high]

## 17. Computational realization
A `SettlingPoint` assertion: variable, opposing process models, conditions, computed root, stability sign, and an explicit `reference_signal_absent` justification. RT05 computes y* from the balance model; RT08 uses the distinction to choose intervention targets, refusing an intervention rationale that names "reset the set point" when the record asserts a settling point (P018 MechanismMatched); RT11 keeps both accounts in the differential while the evidence is contested (A11). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. P018 MechanismMatched is where it bites: an intervention rationale must match the mechanism (balance versus reference comparison) and not merely the direction of change. [authoring judgment]

## 19. Executable check
`settling_point(variable, processes)` returns a value, a stability sign, and the justification for the absence of a reference signal. It refuses to assert a settling point when fewer than two opposing processes are declared, refuses when the balance root is unstable, and refuses to assert "no reference signal" without cited evidence, returning UNKNOWN instead (A12, A14).

## 20. Falsifier
If a variable asserted to be a settling point returned to the same value after a perturbation even when one of the declared opposing processes was experimentally fixed, a comparator must exist and the settling-point claim is wrong. For body weight, demonstration of a neural comparator that compares a stored adiposity reference against an estimate, and whose lesioning shifts defended weight without changing intake or expenditure rates, would falsify the settling-point account for that variable.

## 21. Competency questions
- Is this value defended against an internal reference, or is it where opposing processes balance?
- Which processes fix it, and which of them can an intervention change?
- What evidence supports the claim that no reference comparison occurs?

## 22. Axiom bindings
- A04 Targeted regulation: inherited from Regulated variable; here the "target" is a viability constraint declared by the observer, not a reference the system compares against, and the record must say so.
- A14 Causal-claim burden: asserting that the value arises from balance rather than reference comparison is a mechanistic causal claim and must name its model and assumptions.
- A31 Boundary-condition obligation: the settling value holds only under the declared conditions of the balance.

## 23. Source register
- S1: Speakman JR et al., 2011, Set points, settling points and some alternative models: theoretical options to understand how genes and environments combine to regulate body adiposity, Disease Models and Mechanisms 4(6):733 to 745, doi:10.1242/dmm.008698.
- S2: Guyton AC, 1991, Blood pressure control: special role of the kidneys and body fluids, Science 252(5014):1813 to 1816, doi:10.1126/science.2063193.
- S3: Osborn JW, Averina VA and Fink GD, 2009, Current computational models do not reveal the importance of the nervous system in long-term control of arterial pressure, Experimental Physiology 94(4):389 to 396, doi:10.1113/expphysiol.2008.043281.
- S4: Whelton PK et al., 2018, 2017 ACC/AHA/AAPA/ABC/ACPM/AGS/APhA/ASH/ASPC/NMA/PCNA guideline for the prevention, detection, evaluation, and management of high blood pressure in adults, Hypertension 71(6):e13 to e115, doi:10.1161/HYP.0000000000000065.
- S5: Wilding JPH et al., 2021, Once-weekly semaglutide in adults with overweight or obesity (STEP 1), New England Journal of Medicine 384(11):989 to 1002, doi:10.1056/NEJMoa2032183; weight regain after withdrawal reported in the STEP 1 extension, Wilding JPH et al., 2022, Diabetes, Obesity and Metabolism 24(8):1553 to 1564, doi:10.1111/dom.14725.
- S6: Strogatz SH, 2015, Nonlinear Dynamics and Chaos, 2nd edition, Westview Press; fixed points and linear stability analysis; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the definition names a value while the parent BCSO:0027 Regulated variable names a variable; the class would sit better under Quantity value or Operating point, or the definition should be reworded as "a regulated variable whose equilibrium value emerges...". Deeper limitation: the distinguishing clause ("without comparison to an explicit reference signal") is a negative claim that cannot be settled from the behaviour of one variable, since set-point and settling-point models can be observationally equivalent; the record therefore requires cited mechanistic evidence and allows UNKNOWN, and the arterial pressure case remains contested in the literature [S3, moderate]. Relation wished for: "emerges from / gives rise to" between a value and the balance of processes producing it; BCSOR:026 mediated by is used instead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
