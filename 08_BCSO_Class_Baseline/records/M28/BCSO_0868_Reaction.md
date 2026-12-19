---
id: BCSO:0868
label: Reaction
module: M28
parent: BCSO:0014
constraints: A02, A34, A43, A53
predicates: none
links:
  - BCSOR:003 BCSO:0734 | metabolic pathways are networks of reactions (glycolysis, oxidative phosphorylation, the bicarbonate buffer)
  - BCSOR:015 BCSO:0046 | consumes: a reaction consumes its reactants, which for metabolism are resources such as glucose and oxygen
  - BCSOR:018 BCSO:0861 | stoichiometric proportions are fixed by conservation of each element and of charge
  - BCSOR:117 BCSO:0224 | has quality: the reaction rate is the rate of change of the extent of reaction
  - BCSOR:114 BCSO:0589 | realized by: drug biotransformation (noradrenaline to normetanephrine by COMT) is realized as specific reactions
  - BCSOR:024 BCSO:0610 | a reaction produces its products; in pharmacology these are transformation products (metabolites)
---
# BCSO:0868 Reaction

## 1. Identity
ID BCSO:0868, label Reaction, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0014 Process, tier 2.
Release definition (RC-3.0 draft): "A process converting a set of reactant entities into product entities according to fixed stoichiometric proportions."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process. Parent Process fits. A written chemical equation is an information artifact about the reaction; the record treats the equation as the reaction's specification. [authoring judgment]

## 3. Scope and distinctions
An instance names reactants and products with stoichiometric coefficients, direction (reversible or not), the rate (or rate law reference), the free energy change, any catalyst, and the compartment. CO2 hydration, ATP hydrolysis, glucose oxidation, and the O-methylation of noradrenaline by COMT are instances.
- Catalysis BCSO:0857: changes a reaction's rate, not its stoichiometry.
- Biotransformation BCSO:0589 (Tier 2, M21): the disposition step for a drug; realized as one or more reactions.
- Transport BCSO:0741 (Tier 2): moves an entity without changing its identity; translocation across a membrane is not a reaction, though it can be written in the same formalism.
- Binding BCSO:0519 (Tier 1): a reversible association (L + R ⇌ LR) is a reaction in the chemical sense; the binding record covers its pharmacological reading.
- Metabolism BCSO:0734 (Tier 2): the organized network; a reaction is one step.
- Flux BCSO:0853: the rate of a reaction is a flux through the network node, but flux also includes transport.

## 4. Necessary conditions
- Declared reactant and product entities.
- Fixed stoichiometric coefficients that conserve each element and charge.
- Conversion (at some rate, possibly zero at equilibrium).

## 5. Required attributes
- `reactants[]` and `products[]` with stoichiometric coefficients, `reversible` flag, `rate` or `rate_law_ref`, `delta_G0` and conditions, `catalyst_ref`, `compartment_ref`, `time` (A02), `scale` (A53: single molecule events, cell, tissue).

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- participates in (BCSOR:003) BCSO:0734 Metabolism.
- consumes (BCSOR:015) BCSO:0046 Resource: glucose, oxygen, ATP.
- constrained by (BCSOR:018) BCSO:0861 Conserved quantity: element and charge balance.
- has quality (BCSOR:117) BCSO:0224 Rate of change: reaction rate.
- realized by (BCSOR:114) BCSO:0589 Biotransformation.
- causes (BCSOR:024) BCSO:0610 Transformation product: metabolites.
- Incoming: Catalysis BCSO:0857 modulates reactions; Free energy BCSO:0865 is about the direction of a reaction.

## 7. Domain profile bindings
Not warranted: reaction is a domain-neutral process; specific biochemical reactions are identified in pathway or reaction profiles (for example Rhea or Reactome identifiers), which this release has not adopted.

## 8. Physiological exemplar
Bicarbonate buffer: CO2 + H2O ⇌ H2CO3 ⇌ H⁺ + HCO3⁻, the first step catalysed by carbonic anhydrase; pH = 6.1 + log10([HCO3⁻]/(0.03 × PaCO2)), with HCO3⁻ in mmol/L and PaCO2 in mmHg [S1, high]. In haemorrhagic shock, tissue hypoperfusion shifts ATP production toward anaerobic glycolysis, lactate accumulates, and the bicarbonate buffer consumes bicarbonate, giving a metabolic acidosis that blood gases detect [S1, high] [S2, moderate]. Noradrenaline is metabolized by COMT (O-methylation to normetanephrine) and MAO (oxidative deamination) [S3, moderate].

## 9. Failure and pathophysiology
Reactions fail biologically through loss of substrate (hypoxia stops oxidative phosphorylation), loss of catalyst (enzyme deficiency), or product accumulation (lactate, ammonia) [S2, high]. Reasoning failures: writing unbalanced equations (charge omitted), confusing a net pathway equation with an elementary step whose rate law follows mass action, and attributing acidosis to lactate alone without the stoichiometry of ATP hydrolysis and buffering. [authoring judgment]

## 10. Observables and measurement
Concentrations of reactants and products over time (mmol/L), reaction rate (mol/s or mmol/L/min), equilibrium constants, heat released (calorimetry), isotope tracing for flux; clinically, blood gas pH, PaCO2 and bicarbonate, lactate, and drug metabolite levels [S1, high] [S4, high].

## 11. Temporal behaviour
Reaction time scales range from microseconds (catalysed CO2 hydration) to hours (non-enzymatic glycation). A reversible reaction relaxes toward equilibrium with time constant 1/(k_f + k_r) for first-order steps [S4, high]. In living systems most pathway reactions are held away from equilibrium by continuous supply and removal. [authoring judgment]

## 12. Clinical reasoning use
Question: what is converted into what, in what proportions, and which step limits the rate? It underlies acid-base interpretation, drug metabolism and toxic metabolites (paracetamol to NAPQI). Ignoring it leads to unbalanced reasoning (where did the protons come from?) and to missing toxic products of a pathway. [authoring judgment]

## 13. Intervention and pharmacological evidence
N-acetylcysteine in paracetamol overdose replenishes glutathione, which conjugates the reactive metabolite NAPQI; it is the standard antidote [Evidence: guideline] [S5, moderate]. Sodium bicarbonate shifts the bicarbonate buffer equilibrium; the 2021 sepsis guideline suggests against it for hypoperfusion-induced lactic acidaemia with pH at or above 7.2 and suggests it for severe metabolic acidaemia (pH at or below 7.2) with acute kidney injury [Evidence: guideline] [S6, moderate].

## 14. Non-biological realization
A Petri-net transition or a graph rewrite rule that consumes and produces tokens in fixed proportions; a stock-and-flow conversion step in a supply chain [authoring judgment]. Mapping kind: structural; the stoichiometric matrix formalism is the same object (TM1 for formal equivalence of the token accounting), but rate laws do not transfer without validation, TM0 for kinetic claims.

## 15. Mathematical representation
Reaction j: Σ_i α_ij A_i → Σ_i β_ij A_i, with stoichiometric matrix N, N_ij = β_ij − α_ij [S7, high]. Extent ξ: dn_i = N_ij dξ_j; rate v_j = dξ_j/dt; species dynamics dc/dt = N·v(c) [S7, high]. Conservation: element matrix E with E·N = 0, so E·c is constant in a closed system (Conserved quantity BCSO:0861) [S7, high]. Mass action for an elementary step: v = k Π c_i^α_i; equilibrium K = Π c_i^N_i at equilibrium [S4, high]. Direction: ΔG = ΔG° + RT ln Q < 0 for net forward reaction (Free energy BCSO:0865) [S4, high]. Henderson-Hasselbalch: pH = pKa + log10([A⁻]/[HA]) [S1, high].

## 16. Parameters and ranges
- apparent pKa of the bicarbonate buffer in plasma | pKa_HCO3 | 6.1 | dimensionless | [S1, high]
- CO2 solubility coefficient in plasma | s_CO2 | 0.03 | mmol/L per mmHg | [S1, high]
- normal arterial pH | pH_a | 7.35 to 7.45 | dimensionless | [S1, high]
- species dynamics of a reaction network | dc/dt | N·v(c) | concentration/time | [S7, high]

## 17. Computational realization
A `Reaction` record `{reactants[], products[], stoichiometry, reversible, rate_law_ref, delta_G0, catalyst_ref, compartment_ref}` assembled into a stoichiometric matrix. RT05 (semantic validator) refuses reactions that fail element or charge balance; RT07 (reasoning engine) simulates dc/dt = N·v(c) or runs flux balance under steady-state constraints; RT04 (type and unit checker) enforces concentration and rate units. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Reaction in its source basis; reactions are mechanism content beneath predicates such as P018 MechanismMatched, not predicate arguments.

## 19. Executable check
`check_reaction(r)` refuses a reaction whose element counts or net charge differ between sides, whose stoichiometric coefficients are not fixed numbers, or whose catalyst appears in the net equation; it refuses a mass-action rate law for a reaction declared non-elementary without a fitted rate law.

## 20. Falsifier
If products appeared in proportions to consumed reactants that varied with conditions beyond measurement error, the process is not a single reaction with fixed stoichiometry, and the record's equation for it is wrong (it is a mixture of reactions).

## 21. Competency questions
- What are the products of this drug's metabolism, and are any active or toxic?
- Does the acid-base picture balance: which reactions produced and consumed protons?
- Which reaction in this pathway is rate-limiting under hypoxia?

## 22. Axiom bindings
- A02 State-time binding: concentrations and rates are indexed to time.
- A34 Semantic determinacy: species, coefficients and units are declared.
- A43 Unit compatibility: rates and concentrations use compatible units.
- A53 Scale binding: single-molecule stochastic reaction events and tissue-level rates are distinct scales.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapter on acid-base regulation; chapter/page to confirm.
- S2: Berg JM, Tymoczko JL, Gatto GJ and Stryer L, 2019, Biochemistry, 9th edition, W.H. Freeman; chapters on glycolysis and inborn errors; page to confirm.
- S3: Levophed (norepinephrine bitartrate) injection, US prescribing information (DailyMed); clinical pharmacology section; wording to confirm against current label.
- S4: Atkins P, de Paula J and Keeler J, 2018, Atkins' Physical Chemistry, 11th edition, Oxford University Press; chapters on chemical equilibrium and rate laws; page to confirm.
- S5: Heard KJ, 2008, Acetylcysteine for acetaminophen poisoning, New England Journal of Medicine 359(3):285 to 292.
- S6: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S7: Palsson BØ, 2006, Systems Biology: Properties of Reconstructed Networks, Cambridge University Press; chapters on the stoichiometric matrix; page to confirm.

## 24. Known gaps and limitations
Release finding: "fixed stoichiometric proportions" is true of a reaction as written, but many clinically named "reactions" (glycolysis, drug metabolism) are pathways whose overall proportions vary with branch fluxes; profiles must declare whether an instance is an elementary step, a net equation or a lumped pathway. The word "reaction" is a homonym with immunological and adverse drug reactions, which are not this class. Wanted link: Rate law BCSO:0877 (Tier 3) for the rate expression; Thermodynamic equilibrium BCSO:0880 (Tier 3). Wanted relation: "has reactant / has product" with stoichiometric coefficient; BCSOR:015 consumes and BCSOR:024 causes are the nearest fits. Source S6 concerns sepsis; its bicarbonate recommendation (against use for hypoperfusion lactic acidaemia with pH at or above 7.2, with a weak suggestion for use in severe acidaemia with AKI) is paraphrased and should be checked against the text.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
