---
id: BCSO:0305
label: Parameter
module: M02
parent: BCSO:0017
constraints: A34, A42, A43
predicates: none
links:
  - BCSOR:118 BCSO:0303 | member of: a parameter belongs to the parameter set of a dynamical model
  - BCSOR:121 BCSO:0013 | modulates: a parameter shapes the rule by which a function is realized, without being a state of it
  - BCSOR:077 BCSO:0240 | a parameter has a declared quantity kind
  - BCSOR:032 BCSO:0104 | a parameter estimate carries estimation uncertainty
  - BCSOR:102 BCSO:0082 | indicator of: a changed parameter stands in for a failure mechanism acting on structure
  - BCSOR:027 BCSO:0312 | moderated by: gain is the parameter class through which modulators act on loops
---
# BCSO:0305 Parameter

## 1. Identity
ID BCSO:0305, label Parameter, module M02 Function & State, parent BCSO:0017 State variable.
Definition: "A quantity held fixed, or varying slowly relative to the modeled dynamics, that shapes the rules of state evolution rather than being a state of it."
RC-3.0 draft class, Tier 1. Development record; the release definition controls.

## 2. Ontological category
An information content entity in practice (a declared quantity of a model), though it often names a physical quality of the system (compliance, clearance). Parent State variable BCSO:0017 is awkward: the definition explicitly says a parameter is not a state of the dynamics, so the class is a sibling of state variables, not a kind of them. Recorded in field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names a symbol, a quantity kind, a value or range, a unit, the model it belongs to, and the time scale on which it is treated as constant. Baroreflex gain, arterial compliance, clearance CL and volume of distribution V are instances [S1, high] [S2, high].
- State variable BCSO:0017: evolves under the model's own rule; a parameter appears in the rule.
- Quantity value BCSO:0241: a value with a unit; a parameter is a role a quantity plays in a model.
- Kinetic parameter BCSO:0603 (Tier 1, M21): a child of this class for agent disposition.
- Gain BCSO:0312: a parameter of a component or loop.
- Reference signal BCSO:0028: an input the controller compares against, not a shaper of the rule, though a constant reference can be modeled as a parameter.
The split is time-scale relative: a parameter in a minutes-long model (receptor density) is a state variable in a days-long one. The declaration must name the model.

## 4. Necessary conditions
- Appears in f of dx/dt = f(x, u, theta), not in x.
- Constant, or slow relative to the model's fastest time constant, over the declared horizon.
- A declared unit or an explicit unitless status (A42).

## 5. Required attributes
- `symbol`, `quantity_kind`, `value_or_range`, `unit`, `model_ref`, `constancy_horizon`, `estimation_method` and `uncertainty`, `population_context` (A45), `time` of estimate.

## 6. Connections
- is_a BCSO:0017 State variable (parent, contested; see field 24).
- member of (BCSOR:118) BCSO:0303 Dynamical model: theta is the model's parameter set.
- modulates (BCSOR:121) BCSO:0013 Function: a parameter sets how, not whether, a function is realized.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: for example volume, time, dimensionless ratio.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: a fitted parameter has a confidence region.
- indicator of (BCSOR:102) BCSO:0082 Failure mechanism: disease often appears as parameter change (reduced compliance, reduced clearance).
- moderated by (BCSOR:027) BCSO:0312 Gain: gain is the parameter through which modulation reaches loops.
- Incoming: Kinetic parameter BCSO:0603 is a child; Dynamical model BCSO:0303 has it as member.

## 7. Domain profile bindings
Not warranted: parameters are model constructs bound per model and per profile, with no external terminology that enumerates them.

## 8. Physiological exemplar
Clearance of noradrenaline is high and its elimination half-life is about 2 to 3 minutes, which is a parameter of the infusion model, not a state of the patient [S3, moderate]. Total arterial compliance and systemic vascular resistance are parameters of a two-element Windkessel model of the arterial tree [S2, high].

## 9. Failure and pathophysiology
Two failures. Treating a parameter change as a state change: a patient whose vascular reactivity has fallen (parameter) does not respond to a pressor dose that previously worked, and the model fitted on the old parameter mispredicts [authoring judgment]. And non-identifiability: in shock, clearance and volume both change, and a single concentration sample cannot separate them [S4, moderate].

## 10. Observables and measurement
Parameters are estimated, not read: by fitting to measured trajectories (regression, Kalman filtering, population PK), by a provocation protocol (baroreflex sensitivity from phenylephrine or from spontaneous sequence analysis, in ms/mmHg) or taken from a population prior [S1, high] [S4, moderate].

## 11. Temporal behaviour
Each parameter carries the horizon over which it is treated as fixed. Receptor density changes over hours; blood volume over minutes; vessel-wall structure over years [authoring judgment]. A parameter whose drift becomes comparable to the model's dynamics must be promoted to a state variable.

## 12. Clinical reasoning use
Question: has the patient's state moved, or have the rules changed? The error from ignoring the distinction is escalating a dose against a state that is not the problem, when the parameter (sensitivity, clearance, receptor number) has shifted [authoring judgment].

## 13. Intervention and pharmacological evidence
Dose individualization is parameter estimation: population pharmacokinetic models with individual Bayesian estimates of CL and V are the basis of therapeutic drug monitoring, for example for vancomycin AUC-guided dosing [Evidence: guideline] [S5, high]. In shock, hepatic and renal hypoperfusion lowers clearance and changes volume of distribution, so population parameters are unreliable [Evidence: observational] [S4, moderate].

## 14. Non-biological realization
Network weights and hyperparameters versus activations; configuration constants of a service. The weight/activation split is exactly the parameter/state split with the training loop as the slow dynamics. Mapping kind: formal; TM0. [authoring judgment]

## 15. Mathematical representation
theta ∈ Θ ⊆ R^p in dx/dt = f(x, u, theta); dtheta/dt ≈ 0 over the declared horizon, formally |dtheta/dt| * T_fast << |theta| where T_fast is the model's fastest time constant. Sensitivity of state to parameter: S_ij = ∂x_i/∂theta_j, computed along the trajectory. Local structural identifiability requires the sensitivity matrix to have full column rank at the operating point [S6, high]. A bifurcation is a qualitative change of the solution set of f(x*, theta) = 0 at a critical theta [S6, high].

## 16. Parameters and ranges
- parameter vector dimension | p | 1 to tens | count | [authoring judgment]
- noradrenaline elimination half-life (a parameter of the infusion model) | t_half | about 2 to 3 | min | [S3, moderate]
- baroreflex sensitivity, healthy adult | BRS | about 10 to 20 (wide, method dependent) | ms/mmHg | [S1, moderate]
- quasi-static ratio required to treat theta as fixed | T_fast/T_theta | below 0.1 | dimensionless | [authoring judgment]

## 17. Computational realization
A `Parameter` record (symbol, quantity kind, value, unit, model, horizon, uncertainty, provenance). RT03 resolves parameter versions and population priors; RT05 reads them when projecting state; RT12 pins them for replay (A35). A parameter whose measured drift breaks the quasi-static ratio is escalated to the model owner rather than silently refitted (A33). [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. P013 ReplayValid depends on it: pinned parameter versions are part of what must reproduce the output. P012 MappingEntitled depends on parameters whose population context is declared. [authoring judgment]

## 19. Executable check
`validate_parameter(p, model)` checks unit compatibility with the equation it enters (A43), a declared constancy horizon, and either a value or a prior with uncertainty. It refuses a parameter with no unit and no explicit unitless declaration, and refuses to use a population parameter in a profile that requires individual estimation (for example AUC-guided dosing) without a flag.

## 20. Falsifier
If, in a system where only a declared parameter was changed and all states held fixed, the modeled evolution did not change, that quantity was not a parameter of the model. Conversely, if a quantity declared as a parameter is found to vary on the time scale of the modeled dynamics, the declaration is wrong.

## 21. Competency questions
- Is this quantity a state or a parameter in the model being used, and over what horizon?
- Which parameters is the prediction most sensitive to, and are they identifiable from the available data?
- Did the patient's rules change, rather than their state?

## 22. Axiom bindings
- A34 Semantic determinacy: units, value domains and cardinality must be declared for a computable profile.
- A42 Measurement determinacy: an estimated parameter must carry quantity kind, value, unit, procedure and time.
- A43 Unit compatibility: a parameter entering an equation must have units compatible with it.

## 23. Source register
- S1: La Rovere MT, Pinna GD and Raczak G, 2008, Baroreflex sensitivity: measurement and clinical implications, Annals of Noninvasive Electrocardiology 13(2):191 to 207, doi:10.1111/j.1542-474X.2008.00219.x.
- S2: Westerhof N, Lankhaar JW and Westerhof BE, 2009, The arterial Windkessel, Medical and Biological Engineering and Computing 47(2):131 to 141, doi:10.1007/s11517-008-0359-2.
- S3: Smith MD and Maani CV, Norepinephrine, StatPearls, NCBI Bookshelf, NBK537259; last update year to confirm.
- S4: Smith BS et al., 2012, Introduction to drug pharmacokinetics in the critically ill patient, Chest 141(5):1327 to 1336, doi:10.1378/chest.11-1396.
- S5: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious MRSA infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864, doi:10.1093/ajhp/zxaa036.
- S6: Strogatz SH, 2015, Nonlinear Dynamics and Chaos, 2nd edition, Westview Press; bifurcation chapters; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the parent BCSO:0017 State variable contradicts the definition, which says a parameter shapes the rules "rather than being a state of it". A parameter is better placed under Information content entity or Quality, with a note that it is not a state variable. The record keeps the release parent and flags the tension. The parameter/state split is also time-scale relative, and nothing in the class row requires the declaring model to be named, although field 5 here does.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
