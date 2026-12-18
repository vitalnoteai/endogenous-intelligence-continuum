---
id: BCSO:0596
label: Effect compartment
module: M21
parent: BCSO:0301
constraints: A03, A31, A39
predicates: none
links:
  - BCSOR:118 BCSO:0591 | member of: the effect compartment is one compartment of a PK/PD compartment model
  - BCSOR:125 BCSO:0609 | has exposure: the effect compartment carries the target-site exposure that drives effect
  - BCSOR:071 BCSO:0227 | the effect compartment has a latency: effect lags plasma concentration with time constant 1/ke0
  - BCSOR:025 BCSO:0520 | effect-compartment concentration is the input to the concentration-response relationship
---
# BCSO:0596 Effect compartment

## 1. Identity
ID BCSO:0596, label Effect compartment, module M21 Pharmacokinetics & Exposure, parent BCSO:0301 Compartment (RC-3.0 Tier 2 addition).
Definition: "Hypothetical compartment of negligible volume linked to the reference compartment by a first-order equilibration constant (keo), whose concentration drives effect."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A model element (information content entity): a hypothetical compartment with no mass of its own. The release parent Compartment (BCSO:0301), a subtype of Subsystem, is a bounded material region; the fit is poor, since the definition itself says "hypothetical". [authoring judgment]

## 3. Scope and distinctions
An instance is the effect compartment of one PK/PD model for one agent and effect: the effect site for d-tubocurarine neuromuscular block, with its ke0.
- Compartment BCSO:0301 (parent): a real kinetically homogeneous region exchanging mass; the effect compartment takes no mass from the central compartment by construction.
- Target-site exposure BCSO:0609: the real exposure at the target; the effect compartment is a model proxy for it.
- Indirect response mechanism BCSO:0600: delay due to the system's turnover of the response variable, not to equilibration. Test: does effect delay change with the agent's input rate (effect compartment) or with the response's turnover (indirect response)?
- Distribution BCSO:0594: real transfer to tissues, which can contribute to effect delay.

## 4. Necessary conditions
- Linked to a reference compartment by a first-order constant ke0.
- Negligible volume (does not change the plasma kinetics).
- A concentration-response relationship taking the effect-compartment concentration as input.

## 5. Required attributes
- `model_ref`, `reference_compartment_ref`, `ke0` (1/time), `t_half_ke0`, `effect_ref`, `concentration_response_ref` (E0, Emax, EC50, Hill n), `population_ref`.

## 6. Connections
- is_a BCSO:0301 Compartment (parent).
- member of (BCSOR:118) BCSO:0591 Compartment model.
- has exposure (BCSOR:125) BCSO:0609 Target-site exposure.
- has latency (BCSOR:071) BCSO:0227 Latency.
- contributes to (BCSOR:025) BCSO:0520 Concentration-response relationship.

## 7. Domain profile bindings
Not warranted: the effect compartment is a modelling construct of PK/PD analysis with no clinical or terminology code.

## 8. Physiological exemplar
The effect-compartment model was introduced for d-tubocurarine, whose neuromuscular block lags plasma concentration; a hypothetical effect compartment linked by ke0 collapsed the hysteresis loop of effect against plasma concentration [S1, high]. For noradrenaline the blood pressure response follows infusion changes within minutes, consistent with a short effect delay; no ke0 value is given here because none was confirmed [authoring judgment]. Effect-site targeting is used in target-controlled infusion of anaesthetic agents [S2, moderate].

## 9. Failure and pathophysiology
Ignoring effect delay produces counterclockwise hysteresis in plots of effect against plasma concentration and leads to over-titration: the dose is raised again before the previous change has taken effect [S2, high] [authoring judgment]. A ke0 estimated in healthy subjects may not hold in low-flow states where target-site perfusion falls. [authoring judgment]

## 10. Observables and measurement
ke0 is estimated by fitting effect and plasma concentration data together, choosing the ke0 that collapses the hysteresis loop; t_half_ke0 = ln2/ke0 [S1, high] [S2, high]. The effect compartment concentration itself is never measured.

## 11. Temporal behaviour
Effect lags plasma with time constant 1/ke0; after a bolus, time to peak effect depends on ke0 and plasma decline [S2, high]. Lags range from seconds to tens of minutes by agent [S2, moderate].

## 12. Clinical reasoning use
Question: after a dose change, when will the effect be fully expressed? Ignoring it leads to titrating faster than the effect can follow, overshoot and oscillation. [authoring judgment] The blood pressure check interval during vasopressor titration should exceed the effect delay; BCSO:0409 records a 2 to 3 minute check interval. [authoring judgment]

## 13. Intervention and pharmacological evidence
Effect-site-targeted infusion of anaesthetic agents relies on ke0 estimates from PK/PD modelling [Evidence: mechanistic] [S2, moderate].

## 14. Non-biological realization
A latent layer or state in an AI system whose activation follows the input with a lag and drives behaviour, such as a slowly updated running average that gates an output policy. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
dCe/dt = ke0·(Cp(t) − Ce(t)), Ce(0) = 0, with negligible mass transfer. Effect E = E0 + Emax·Ce^n/(EC50^n + Ce^n). At steady state Ce = Cp. Effect half-time t_half_ke0 = ln2/ke0. [S1, high] [S2, high]

## 16. Parameters and ranges
- effect-compartment equilibration rate constant | ke0 | agent-specific | 1/min | [S1, high]
- effect-compartment equilibration half-time | t_half_ke0 | ln2/ke0 | min | [S2, high]
- exposure giving half-maximal effect | EC50 | agent- and population-specific | concentration unit | [S2, high]

## 17. Computational realization
An `EffectCompartment` node in a PK/PD model: `{reference_compartment, ke0, concentration_response}`. RT07 (reasoning engine) predicts effect time courses and flags titration steps shorter than about one to two effect half-times; RT05 (semantic validator) refuses an effect-compartment model with non-negligible volume or without a linked concentration-response, and keeps predicted Ce separate from measured concentrations (A03). [authoring judgment]

## 18. Predicate roles
No predicate names this class. It informs P017 ReassessmentRequired: response is judged only after the effect compartment has equilibrated. [authoring judgment]

## 19. Executable check
`effect_site(Cp_profile, ke0)` refuses a negative or zero ke0, refuses ke0 without a time unit, refuses a reported "measured" Ce, and refuses a nonresponse judgment earlier than about three effect half-times after the last change when ke0 is declared.

## 20. Falsifier
If, for an agent modelled with an effect compartment, effect tracked plasma concentration with no hysteresis during rising and falling concentrations, the effect compartment would be unnecessary for that agent; if the hysteresis were clockwise, the delay model would be wrong (tolerance would be the better explanation).

## 21. Competency questions
- How long after this rate change will the full effect be seen?
- Is the observed hysteresis explained by effect-site equilibration or by an indirect response?
- What titration interval avoids overshoot for this agent?

## 22. Axiom bindings
- A03 Observation-state separation: Ce is a model state, never an observation.
- A31 Boundary-condition obligation: the construct assumes first-order equilibration and negligible volume, and is invalid where those fail.
- A39 Model-error allowance: ke0 from healthy subjects may not hold in shock.

## 23. Source register
- S1: Sheiner LB, Stanski DR, Vozeh S, Miller RD and Ham J, 1979, Simultaneous modeling of pharmacokinetics and pharmacodynamics: application to d-tubocurarine, Clinical Pharmacology and Therapeutics 25(3):358 to 371.
- S2: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: parent Compartment BCSO:0301 is a subtype of Subsystem, a material region, but the effect compartment is explicitly hypothetical with negligible volume; it belongs under a model-element class or under Dynamical model as a component. The definition writes "keo" while BCSO:0582 uses the symbol ke0; this record uses ke0 for the same quantity. No sourced ke0 for noradrenaline was available, so no numeric row is given (the case test should keep using a SYNTHETIC value). Wanted relation: "proxy for" between a model element and the real quantity it stands in for; BCSOR:125 has exposure is used instead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
