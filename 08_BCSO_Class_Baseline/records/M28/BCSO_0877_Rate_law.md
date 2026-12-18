---
id: BCSO:0877
label: Rate law
module: M28
parent: Information content entity
constraints: A31, A34, A43, A53
predicates: none
links:
  - BCSOR:103 BCSO:0868 | is about: a rate law gives the rate of a reaction as a function of reactant concentrations, e.g. v = k·[A]·[B] for an elementary bimolecular step
  - BCSOR:103 BCSO:0597 | is about: drug elimination follows a rate law, first order (rate = k·C) for most drugs at therapeutic concentrations and saturable at high concentrations
  - BCSOR:118 BCSO:0620 | has member: the rate constants (k, kcat, Vmax, Km) are the parameters of a rate law
  - BCSOR:101 BCSO:0602 | derivation of: the kinetic order of a process is read off its rate law (the exponent of concentration, or the regime of a saturable form)
  - BCSOR:007 BCSO:0017 | the rate law's arguments are state variables (concentrations, amounts, pressures) of the system whose process it describes
  - BCSOR:066 BCSO:0213 | has boundary condition: mass action holds for elementary steps in well-mixed dilute systems; Michaelis-Menten requires the quasi-steady-state condition (enzyme much less than substrate plus Km)
---
# BCSO:0877 Rate law

## 1. Identity
ID BCSO:0877, label Rate law, module M28 Physical, Chemical & Information Foundations, release parent Information content entity, tier 3.
Release definition (RC-3.0 draft): "A relation giving the rate of a process as a function of state variables such as concentrations, with rate constants, e.g. mass action or saturable forms."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity: a mathematical relation (a model component) stating how fast a process runs given the state. Parent Information content entity fits. The rate itself is a quantity of the process; the law is the representation. [authoring judgment]

## 3. Scope and distinctions
An instance names the process, the functional form (zero order, first order, mass action of order n, Michaelis-Menten, Hill, Arrhenius-temperature-dependent), the state variables it takes, the rate constants with units, and the validity range. First-order elimination of noradrenaline, Michaelis-Menten elimination of phenytoin, and mass-action binding kinetics of a ligand and receptor are instances.
Confusable classes:
- Kinetic order BCSO:0602: a property read from the rate law (zero, first, mixed); the law is the full relation.
- Kinetic rate constant BCSO:0620: a parameter inside the law.
- Capacity-limited kinetics BCSO:0590: the behaviour of a process whose rate law saturates.
- Balance relation BCSO:0852: accumulation = in − out + production; rate laws supply the terms.
- Flux BCSO:0853: the realized rate of transfer; the rate law predicts it from the state.
- Concentration-response relationship BCSO:0520: maps concentration to effect magnitude, not to the rate of a process (although Emax and Michaelis-Menten share a hyperbolic form).

## 4. Necessary conditions
- A declared process whose rate is described.
- A functional relation from state variables (and conditions such as temperature) to rate.
- Rate constants with units consistent with the form (for order n in concentration, k has units concentration^(1−n)·time⁻¹).

## 5. Required attributes
- `process_ref`, `form` (zero, first, mass action order n, Michaelis-Menten, Hill, custom), `state_variables`, `constants` with `units` (A43), `conditions` (temperature, pH), `validity_range` (concentration range, quasi-steady-state assumption), `scale` (molecule, compartment, whole body; A53), `source` (fit, mechanism, literature).

## 6. Connections
- is_a Information content entity (release parent).
- is about (BCSOR:103) BCSO:0868 Reaction.
- is about (BCSOR:103) BCSO:0597 Elimination.
- has member (BCSOR:118) BCSO:0620 Kinetic rate constant.
- derivation of (BCSOR:101) BCSO:0602 Kinetic order.
- has state variable (BCSOR:007) BCSO:0017 State variable.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: mass action and quasi-steady-state conditions.
- Incoming: Activation barrier BCSO:0871 is the derivation source of Arrhenius and Eyring rate constants.

## 7. Domain profile bindings
Not warranted: rate laws are domain-neutral mathematical relations; kinetic models are exchanged in formats such as SBML in a systems biology profile, but no clinical terminology codes a rate law.

## 8. Physiological exemplar
Noradrenaline in shock: plasma noradrenaline is cleared by neuronal and extraneuronal uptake and by COMT and MAO with a half-life of a few minutes (about 2 to 3 minutes) [S1, moderate]; with first-order elimination k = ln 2 / t½, about 0.29 per minute for t½ = 2.4 min, so the plasma level approaches a new steady state within about 10 to 15 minutes of a rate change (4 to 5 half-lives) [S2, high] [authoring judgment]. Phenytoin follows Michaelis-Menten elimination in the therapeutic range, so small dose increases can produce disproportionate rises in concentration [S3, high]. Ethanol elimination is close to zero order at usual blood concentrations because alcohol dehydrogenase is saturated [S3, high]. Enzyme rates follow v = Vmax·[S]/(Km + [S]) [S4, high].

## 9. Failure and pathophysiology
Rate laws change with physiology: hepatic and renal hypoperfusion in shock reduce clearance, so the rate constant of a first-order law falls and drugs accumulate [S3, moderate]; hypothermia lowers rate constants through their temperature dependence [S2, high]. Reasoning failures: applying a first-order law beyond saturation (phenytoin, ethanol, high-dose salicylate); using mass action for a non-elementary step; mixing time units in rate constants [S3, high] [authoring judgment].

## 10. Observables and measurement
Concentration-time series fitted to candidate forms: log-linear decline indicates first order, linear decline zero order, curvature changing with concentration indicates saturable kinetics [S2, high]. Enzyme kinetics: initial rates at several substrate concentrations fitted for Km and Vmax [S4, high]. Temperature series give Arrhenius parameters [S5, high].

## 11. Temporal behaviour
A first-order law produces exponential decay with constant half-life; a zero-order law produces linear decline with a half-life that shortens as concentration falls; a saturable law moves between the two as concentration changes [S2, high]. Rate constants themselves change over hours to days with induction, inhibition, organ function and temperature [S3, moderate].

## 12. Clinical reasoning use
Question: how fast will this concentration or quantity change, and does that speed depend on the level? Rate laws predict time to steady state after dose changes, time to wash out, and the risk of non-linear accumulation. Ignoring the form leads to dose predictions that are linear where kinetics saturate. [authoring judgment]

## 13. Intervention and pharmacological evidence
Dosing of drugs with saturable elimination (phenytoin) is adjusted in small increments with concentration monitoring because the rate law is non-linear in the therapeutic range [Evidence: mechanistic] [S3, high]. Continuous infusion of short half-life drugs such as noradrenaline is titrated to effect because first-order elimination brings concentration to a new steady state within minutes of a rate change [Evidence: mechanistic] [S1, moderate] [S2, high].

## 14. Non-biological realization
Service curves giving throughput as a function of load (saturating like Michaelis-Menten), queueing rate laws, and learning-rate update rules [authoring judgment]. Mapping kind: identity/reuse for chemical kinetics outside biology; structural for service curves (same saturable form, different mechanism), TM0.

## 15. Mathematical representation
Zero order: dC/dt = −k0 (k0 in concentration/time) [S2, high]. First order: dC/dt = −k·C, C(t) = C0·exp(−k·t), t½ = ln 2 / k [S2, high]. Mass action for an elementary step aA + bB → products: v = k·[A]^a·[B]^b [S5, high]. Michaelis-Menten: v = Vmax·C/(Km + C), first order (v ≈ (Vmax/Km)·C) for C ≪ Km and zero order (v ≈ Vmax) for C ≫ Km [S4, high] [S2, high]. Hill form: v = Vmax·C^n/(K^n + C^n) [S5, high]. Temperature dependence of any rate constant: k(T) = A·exp(−E_a/(RT)) [S5, high]. Clearance relation for first order: CL = k·V [S2, high].

## 16. Parameters and ranges
- plasma half-life of noradrenaline | t_half_NE | about 2 to 3 | min | [S1, moderate]
- first-order elimination rate constant of noradrenaline at t½ = 2.4 min | k_NE | about 0.29 | min⁻¹ | [authoring judgment]
- time to about 94 to 97 % of steady state after a rate change | t_ss | 4 to 5 half-lives | half-lives | [S2, high]
- first-order rate law | v_1 | k·C | concentration/time | [S2, high]
- Michaelis-Menten rate law | v_MM | Vmax·C/(Km + C) | concentration/time | [S4, high]

## 17. Computational realization
A `RateLaw` object `{process_ref, form, state_variables, constants, units, conditions, validity_range, scale}` used inside dynamical and compartment models. RT04 (type and unit checker) refuses constants whose units do not match the declared order; RT07 (reasoning engine) integrates rate laws to predict concentrations and times to steady state, and switches to the saturable form when declared concentrations approach Km; RT05 (semantic validator) refuses a first-order prediction outside the law's declared validity range. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Rate law in its source basis; rate laws feed exposure and dynamical models whose outputs reach predicates, not the predicates themselves.

## 19. Executable check
`check_rate_law(r)` refuses an instance whose constants have units inconsistent with its order, a mass-action law asserted for a declared non-elementary step without justification, a Michaelis-Menten law without Km and Vmax units, and any prediction at state values outside the declared validity range.

## 20. Falsifier
If concentration-time data for a process declared first order showed a half-life that changed systematically with concentration, or if a saturable process continued to scale linearly far above its declared Km, the rate law assigned to that process would be wrong.

## 21. Competency questions
- Is this elimination first order, zero order or saturable at the current concentration?
- How long after an infusion rate change will the concentration reach its new steady state?
- What happens to this rate constant in shock, hypothermia or enzyme inhibition?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the validity range (well-mixed, elementary step, quasi-steady state, concentration range) is stated.
- A34 Semantic determinacy: the form, arguments and constants are declared.
- A43 Unit compatibility: rate constants carry units consistent with the order.
- A53 Scale binding: enzyme-level constants are not read as whole-body clearance without aggregation.

## 23. Source register
- S1: Levophed (norepinephrine bitartrate) injection, US prescribing information (DailyMed); clinical pharmacology section; half-life wording to confirm against current label.
- S2: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams and Wilkins; chapters on elimination kinetics, constant-rate infusion and non-linear kinetics; page to confirm.
- S3: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; chapters on pharmacokinetics, ethanol and antiseizure drugs; edition and page to confirm.
- S4: Michaelis L and Menten ML, 1913, Die Kinetik der Invertinwirkung, Biochemische Zeitschrift 49:333 to 369; English translation: Johnson KA and Goody RS, 2011, Biochemistry 50(39):8264 to 8269.
- S5: Atkins P, de Paula J and Keeler J, 2018, Atkins' Physical Chemistry, 11th edition, Oxford University Press; chapters on rate laws and reaction mechanisms; page to confirm.

## 24. Known gaps and limitations
Release finding: the definition is sound; "saturable forms" covers Michaelis-Menten and Hill, but the record adds temperature dependence (Arrhenius) as a condition of the constants, which the definition does not mention. The noradrenaline half-life (about 2 to 3 min) is the brief's value and is graded moderate pending a check of the current Levophed label wording, which was not opened in this session; the 2.4 min point value used for k_NE is illustrative. Wanted relation: "has rate law / rate law of" from a process to its rate law; BCSOR:103 is about is used instead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 3. CM0: coherent specification only, not independently reviewed or tested.
