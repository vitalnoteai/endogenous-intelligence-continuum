---
id: BCSO:0285
label: Tipping point
module: M18
parent: Information content entity
constraints: A56, A30, A12
predicates: none
links:
  - BCSOR:044 BCSO:0287 | precedes: crossing the tipping point precedes the regime shift it marks
  - BCSOR:007 BCSO:0017 | has state variable: a tipping point is located in the space of named state variables or parameters
  - BCSOR:032 BCSO:0104 | has uncertainty: the location of a tipping point in a given patient is estimated, not known
  - BCSOR:066 BCSO:0020 | has boundary condition: a tipping point lies on or inside the viability envelope and is valid only for the declared regime
---
# BCSO:0285 Tipping point

## 1. Identity
ID BCSO:0285, label Tipping point, module M18 Multiscale, Network & Regime Dynamics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A boundary in state, parameter, or load space beyond which system dynamics undergo a qualitative regime change."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
As declared, an information artifact: a stated boundary in a model's state, parameter or load space. The feature of the dynamics it describes (a bifurcation or basin boundary) exists in the system whether or not anyone states it; the release parent covers the statement, not the feature (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the space (state, parameter or load), the variables that define it, the location of the boundary with uncertainty, the regimes on either side, and the evidence. Critical oxygen delivery, below which oxygen consumption becomes supply-dependent and lactate rises, is one.
- Regime shift BCSO:0287: the transition that happens when the boundary is crossed; the tipping point is the boundary.
- Decision threshold BCSO:0130: a value at which a decision changes; it may be placed before a tipping point for safety, but is a choice, not a property of the dynamics.
- Viability envelope BCSO:0020: the region of acceptable states; a tipping point may lie inside it, and crossing one need not mean loss of viability.
- Hysteresis BCSO:0286: when forward and return tipping points differ.
- Safety margin BCSO:0060: distance to the boundary.

## 4. Necessary conditions
- A declared space and variables.
- Two qualitatively different regimes on either side. A point where a variable merely crosses a reference value without a change in dynamics is a threshold, not a tipping point.
- A boundary location, with uncertainty.

## 5. Required attributes
- `space` (state, parameter, load), `variables[]` with units, `location` with uncertainty, `regime_before`, `regime_after`, `direction` (forward, return), `evidence_basis`, `early_warning_indicators[]`, `scale`, `version`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- precedes (BCSOR:044) BCSO:0287 Regime shift: once oxygen delivery falls below critical, the switch to anaerobic metabolism follows.
- has state variable (BCSOR:007) BCSO:0017 State variable: oxygen delivery (mL/min per kg or per m²) and oxygen consumption.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: critical delivery varies widely between patients and cannot be read off a monitor.
- has boundary condition (BCSOR:066) BCSO:0020 Viability envelope: the critical delivery point applies within the declared population and metabolic state.
- Incoming: Positive feedback BCSO:0036 maps to it.

## 7. Domain profile bindings
Not warranted: tipping points are model features with no clean external terminology code; specific physiological thresholds are coded with their measured variables.

## 8. Physiological exemplar
Oxygen consumption is normally independent of delivery because extraction rises as delivery falls; below a critical delivery, consumption becomes delivery-dependent and anaerobic metabolism raises lactate [S1, high]. Measured critical delivery in anaesthetized patients was about 330 mL/min/m² [S2, moderate], and in critically ill patients it was 3.8 ± 1.5 mL/kg/min in septic and 4.5 ± 1.3 mL/kg/min in nonseptic patients, with no significant difference between the groups [S3, moderate]. In haemorrhage, a second tipping point is the switch to phase II sympathoinhibition near 30 percent blood loss, when heart rate and pressure fall together [S4, moderate]; heart rate falling there is failure, not recovery. [authoring judgment]

## 9. Failure and pathophysiology
Systems near a tipping point lose resilience: small perturbations take longer to decay, and variance and autocorrelation rise ("critical slowing down") [S5, moderate]. The reasoning failure is to extrapolate linear behaviour across the boundary: the gentle fall in central venous saturation above critical delivery does not predict the abrupt rise in lactate below it. A second failure is to treat a population mean as the patient's tipping point (A12). [authoring judgment]

## 10. Observables and measurement
A tipping point is located by observing the change in dynamics (for example, the inflection in the oxygen consumption-delivery relation, or a rise in lactate in mmol/L) or anticipated from early-warning statistics on time series [S1, high] [S5, moderate]. Measuring critical delivery requires paired delivery and consumption measurements and is subject to mathematical coupling when both are derived from the same variables [authoring judgment].

## 11. Temporal behaviour
The boundary can move: critical delivery rises with metabolic rate (fever, shivering) and the phase II switch depends on the rate of blood loss [S1, high] [S4, moderate]. Early-warning signals appear before the crossing, on the time scale of the system's slowest recovery [S5, moderate].

## 12. Clinical reasoning use
Question: how far is the patient from the point where the dynamics change, and are we seeing warning signs? Ignoring tipping points leads to expecting a gradual decline that will give time to act, when the decline will be abrupt, and to reading a falling heart rate near 30 percent blood loss as improvement [S4, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: a tipping point is a boundary in a model; interventions act on the variables that set the distance to it, and their evidence belongs to those classes.

## 14. Non-biological realization
The collapse of a lake from clear to turbid water as nutrient load passes a critical value, or the voltage-collapse point of a loaded transmission line [S6, moderate]. Mapping kind: control; TM0.

## 15. Mathematical representation
For dynamics dx/dt = f(x, μ), a tipping point is a parameter value μ* at which the qualitative structure of attractors changes (a bifurcation, for example a saddle-node at which a stable and an unstable equilibrium meet and vanish), or a basin boundary in state space for noise- or perturbation-induced tipping [S7, high]. Near a saddle-node the recovery rate λ → 0 as μ → μ*, which produces critical slowing down [S5, moderate].

## 16. Parameters and ranges
- critical oxygen delivery, anaesthetized adults | DO2crit | about 330 | mL/min/m² | [S2, moderate]
- critical oxygen delivery, critically ill adults | DO2crit_ICU | 3.8 ± 1.5 (septic) to 4.5 ± 1.3 (nonseptic) | mL/kg/min | [S3, moderate]
- blood loss at which phase II sympathoinhibition typically appears | L_phaseII | about 30 | percent of blood volume | [S4, moderate]

## 17. Computational realization
A `TippingPoint` record `{space, variables, location, uncertainty, regime_before, regime_after, direction, early_warning_indicators, evidence_basis}`. RT11 (monitor) computes distance to the boundary and early-warning statistics (rolling variance, lag-1 autocorrelation) and raises an obligation when they rise. RT05 (semantic validator) refuses a model that extrapolates linear dynamics across a declared tipping point (A56). RT08 (planner) treats actions that move the state toward the boundary as high-consequence. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Tipping point in its release source; it bounds the region in which P001 Viable and P004 Decompensated are evaluated, without being a predicate argument.

## 19. Executable check
`validate_tipping_point(t)` refuses a tipping point with no regimes on either side, with a location but no uncertainty, or with a population value applied to an individual without marking it as such; `extrapolate(model, state)` refuses to extrapolate across the boundary.

## 20. Falsifier
If oxygen consumption, lactate and other dynamics varied smoothly and proportionally across the declared critical delivery in a well-measured cohort, with no change in regime, the declared boundary is not a tipping point.

## 21. Competency questions
- Where is the nearest tipping point, in which variables, and how uncertain is its location?
- Are early-warning signs (rising variance, slowed recovery) present?
- Which regime lies beyond it, and is the return path the same?

## 22. Axiom bindings
- A56 Regime awareness: models do not assume reversible local dynamics across the boundary.
- A30 Counterexample obligation: each tipping-point claim states what smooth behaviour would refute it.
- A12 Uncertainty explicitness: an unknown individual tipping point is not replaced by a population mean silently.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, chapters on oxygen transport and circulatory shock; chapter/page not verified; verified 2026-12-18.
- S2: Shibutani K et al., 1983, Critical level of oxygen delivery in anesthetized man, Critical Care Medicine 11(8):640 to 643.
- S3: Ronco JJ, Fenwick JC, Tweeddale MG et al., 1993, Identification of the critical oxygen delivery for anaerobic metabolism in critically ill septic and nonseptic humans, JAMA 270(14):1724 to 1730, doi:10.1001/jama.1993.03510140084034; critical delivery 3.8 ± 1.5 (septic) and 4.5 ± 1.3 (nonseptic) mL/min/kg; verified 2026-12-18.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S5: Scheffer M et al., 2009, Early-warning signals for critical transitions, Nature 461:53 to 59.
- S6: Scheffer M et al., 2001, Catastrophic shifts in ecosystems, Nature 413:591 to 596.
- S7: Strogatz SH, Nonlinear Dynamics and Chaos, 2nd edition, 2015, chapter on bifurcations (page to confirm).

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the parent Information content entity fits a declared or estimated boundary, but the bifurcation the declaration describes is a feature of the dynamics, not an information artifact; a record may need both readings. The RC-2.2 core, carried into RC-3.0 has no relation from a tipping point to the regimes it separates other than precedes Regime shift. Individual critical delivery is not measurable at the bedside, so the class is mostly used with population estimates.
Source check 2026-12-18: S3 (Ronco 1993) values confirmed as 3.8 ± 1.5 (septic) and 4.5 ± 1.3 (nonseptic) mL/kg/min and the grade raised to moderate; the mathematical-coupling remark is not in the S3 abstract and is now marked authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
