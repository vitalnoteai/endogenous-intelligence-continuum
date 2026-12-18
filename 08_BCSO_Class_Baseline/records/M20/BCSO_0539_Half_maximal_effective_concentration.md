---
id: BCSO:0539
label: Half-maximal effective concentration
module: M20
parent: Information content entity
constraints: A01, A12, A34, A43, A45
predicates: none
links:
  - BCSOR:101 BCSO:0520 | derived from: EC50 is a fitted parameter of a concentration-response relationship
  - BCSOR:102 BCSO:0530 | indicator of: EC50 is the standard quantitative stand-in for potency
  - BCSOR:018 BCSO:0516 | constrained by: affinity sets the concentration scale the midpoint sits on
  - BCSOR:018 BCSO:0521 | constrained by: efficacy, with system amplification, moves the midpoint left of the binding constant
  - BCSOR:079 BCSO:0242 | EC50 has a unit of measure, and its logarithmic form has none
  - BCSOR:103 BCSO:0141 | is about: an EC50 is about the dose or intensity needed for a stated effect
---
# BCSO:0539 Half-maximal effective concentration

## 1. Identity
ID BCSO:0539, label Half-maximal effective concentration, module M20 Pharmacodynamics & Modulation, frozen parent Information content entity.
Frozen definition: "The concentration of an agonist producing 50% of that agent's own maximal effect (EC50)."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
An information content entity: a fitted value with a unit, a system of reference and an uncertainty, not a property of the agent in itself. The frozen parent fits. The crucial content of the definition is "that agent's own maximal effect": EC50 is referred to the agent's own ceiling, so a partial agonist's EC50 is not a point on a full agonist's scale. [authoring judgment]

## 3. Scope and distinctions
An instance is one fitted value: the EC50 of noradrenaline for a rise in systemic vascular resistance in a named preparation, with its unit, confidence interval and conditions.
- Potency BCSO:0530: the quality this value expresses. EC50 is the measure; potency is what it indicates. The frozen Potency definition names EC50 and ED50 together, which this record keeps apart.
- Maximal effect (BCSO:0543, Tier 2): the other fitted parameter of the same curve, and the one EC50 is referred to. A low EC50 says nothing about E_max.
- Affinity BCSO:0516: EC50 equals K_D only where there is no receptor reserve and no amplification; in amplified tissue EC50 lies well below K_D, and treating them as the same quantity is the standing error this class exists to prevent [S1, high] [S2, high].
- Median effective dose (BCSO:0566, Tier 3): a population dose for an all-or-none effect, computed from a quantal relationship, not a concentration in one system.
- Half-maximal inhibitory concentration (BCSO:0562, Tier 3): the inhibitory counterpart, which additionally depends on substrate or agonist concentration in the assay and so needs the Cheng-Prusoff correction before it can be read as an affinity [S3, moderate].
- Occupancy (BCSO:0548, Tier 2): EC50 is the concentration for half-maximal response, not half-maximal occupancy, and the two coincide only in the unamplified case.

## 4. Necessary conditions
- A curve with a demonstrated upper asymptote. Remove the plateau and the "maximal effect" the value is half of is undefined, so a reported EC50 from a curve that never plateaued is not an instance (A12) [S2, high].
- A declared response measure and system, because the same agent has different EC50 values in different tissues (A45).
- A concentration axis, not a dose axis: a value stated per kilogram per minute is an infusion rate and embeds the whole kinetic model, so it is not an EC50 (A43) [authoring judgment].

## 5. Required attributes
- `agent_ref`, `response_measure`, `system_ref`, `value` and `unit` (mol/L) or `pEC50`, `confidence_interval`, `E_max` of the same fit, `E_0` of the same fit, `nH`, `curve_ref` (BCSO:0520), `conditions`, `equilibration_state`, `time` of determination (A02).

## 6. Connections
- is_a Information content entity (upper level, not one of the 300).
- derived from (BCSOR:101) BCSO:0520 Concentration-response relationship: the value is one of that curve's fitted parameters and inherits its provenance and uncertainty, which is why an EC50 cannot be quoted apart from the fit it came from.
- indicator of (BCSOR:102) BCSO:0530 Potency: the value stands in for the quality, and because the scale is inverse, a smaller EC50 indicates greater potency.
- constrained by (BCSOR:018) BCSO:0516 Affinity: binding sets the concentration range in which any response can occur, so EC50 cannot be arbitrarily far from K_D without amplification to explain the gap.
- constrained by (BCSOR:018) BCSO:0521 Efficacy: in the operational model EC50 = K_A/(1 + tau), so efficacy and amplification together determine how far left of K_A the midpoint lies.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: EC50 carries a concentration unit while pEC50 is dimensionless, and the two must not be compared without conversion (A43).
- is about (BCSOR:103) BCSO:0141 Dose or intensity: the value is the bridge between an intended effect and the exposure needed to produce it.
- Incoming: Potency BCSO:0530 is expressed by it; Biased agonist BCSO:0535 and Partial agonist BCSO:0528 are characterised partly by it; Concentration-response relationship BCSO:0520 yields it.

## 7. Domain profile bindings
Not warranted: no terminology in a named domain profile carries a fitted pharmacodynamic constant with its system and response measure, and a code for the substance would discard everything that makes the value meaningful. [authoring judgment]

## 8. Physiological exemplar
In the shock case the operating point is set by titration rather than by a published EC50, and the record is explicit that it does not have a sourced human EC50 for noradrenaline-induced vasoconstriction to quote. What the case does supply is the structure: noradrenaline is titrated against a mean arterial pressure target of 65 mmHg in septic shock, which fixes a point on the agent's concentration-response curve, and the infusion rate that achieves it in a given patient is the clinical surrogate for the curve's position [S4, high] [S5, moderate]. Because EC50 = K_A/(1 + tau), the dense beta-1 receptor population of the healthy myocardium puts the chronotropic EC50 well below the catecholamine affinity constant, while in a down-regulated failing heart the same response needs a far higher concentration; the number changes with the patient, not only with the drug [S1, high] [S2, high].

## 9. Failure and pathophysiology
The commonest failures are of the value rather than of the physiology. An EC50 read from a curve without a plateau is an extrapolation and may be wrong by an order of magnitude [S2, high]. An EC50 compared with a K_D as if the two were the same quantity ignores receptor reserve, which is precisely what separates them [S1, high] [S6, high]. An EC50 from a different response measure, tissue or species transported into a clinical model is a mapping claim, not a constant [S2, high]. Physiologically, the value drifts: desensitization and receptor down-regulation shift it rightward over hours to days, which at the bedside appears as a rising dose requirement and is read, often wrongly, as disease progression rather than as a pharmacodynamic shift [S1, high].

## 10. Observables and measurement
Observable: the concentration at which the response reaches half of the same agent's maximum. Procedure: measure response at several concentrations spanning the plateau at both ends, fit the Hill form by nonlinear regression, and report EC50 with its confidence interval, together with E_0, E_max and nH from the same fit; pEC50, the negative base-10 logarithm of the molar value, is preferred for averaging because the error is approximately normal on the log scale [S2, high] [S7, moderate]. Units: mol/L, usually nmol/L; pEC50 dimensionless. Limits: equilibrium is assumed; with a short exposure or a slowly equilibrating agent the fitted value is biased, and in an intact system with uptake or metabolism the concentration at the receptor is not the concentration applied [S2, high].

## 11. Temporal behaviour
An EC50 is a steady-state quantity, so each point of the curve it is fitted from requires equilibration; a value obtained during rapid titration is biased by distribution and hysteresis [S1, high]. Over hours to days the value itself moves with receptor regulation, so an EC50 recorded at admission should not be assumed at 24 hours in a patient on a continuous infusion, and the drift is the measurable form of tolerance in this module [S1, high].

## 12. Clinical reasoning use
Question: what concentration, and hence what exposure, does this effect need in this system? EC50 answers it and also bounds the answer, because concentrations far above it buy little additional effect while continuing to buy off-target exposure [S2, high]. The error from ignoring the class is to treat a rising requirement as a new disease rather than a rightward shift, and to compare two agents' EC50 values measured for different effects or in different systems, which compares nothing (A45) [S1, high].

## 13. Intervention and pharmacological evidence
Guideline vasopressor practice is written as titration to a physiological target rather than to a concentration, which is an implicit statement that the clinically relevant EC50 is patient-specific and not transportable [Evidence: guideline] [S4, high]. The randomised comparison of a higher with a lower mean arterial pressure target found no overall mortality difference but more atrial fibrillation in the higher-target group, which is the outcome-level consequence of choosing a point further along the same curve [Evidence: RCT] [S5, moderate]. The operational model, which derives EC50 = K_A/(1 + tau) and so explains the separation of EC50 from affinity, is the mechanistic basis for the class [Evidence: mechanistic] [S6, high].

## 14. Non-biological realization
The intervention intensity at which half the achievable effect is reached: the steering-coefficient magnitude, learning rate or sampling-temperature change at which half the attainable behavioural change appears. The transferable discipline is that the value is referred to that intervention's own ceiling, so two interventions with the same half-point can have very different ceilings, and the half-point must be fitted from a curve that actually saturates. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
From the Hill form E = E_0 + (E_max - E_0)·C^nH/(EC50^nH + C^nH), EC50 is the concentration at which E = E_0 + (E_max - E_0)/2, by construction independent of nH. In the operational model EC50 = K_A/(1 + tau), which states the two determinants: the agonist's dissociation constant and its operational efficacy with system amplification. On the log scale pEC50 = -log10(EC50/(1 mol/L)), and the maximum slope of the curve at the midpoint is (E_max - E_0)·nH·ln10/4 per log10 unit of concentration, which is how far a given fold change in exposure moves the response near the operating point [S2, high] [S6, high] [S7, moderate].

## 16. Parameters and ranges
- half-maximal effective concentration | EC50 | K_A/(1 + tau); agent- and system-specific | mol/L | [S6, high]
- negative log half-maximal effective concentration | pEC50 | commonly 4 to 11 for agents of clinical interest | dimensionless | [S2, high]
- agonist dissociation constant, the quantity EC50 departs from under amplification | K_D | per agonist-target pair, in concentration units | mol/L | [S2, high]
- operational efficacy with system amplification | tau | >> 1 in amplified tissue, pushing EC50 far below K_D | dimensionless | [S6, high]
- response fraction at C = EC50, the value's definition | E_frac | 0.5 | dimensionless | [S2, high]
- maximal effect of the same fit, to which the 50% is referred | E_max | agent- and system-specific; mandatory in the same record | response units of the declared measure | [S2, high]
- Hill slope of the same fit | nH | about 1 for simple mass action; EC50 is independent of nH by construction | dimensionless | [S2, high]
- mean arterial pressure target that fixes the clinical operating point on the curve in septic shock | MAP_target | 65 | mmHg | [S4, high]

## 17. Computational realization
An `EC50` value object `{agent_ref, response_measure, system_ref, value, unit, ci, E_0, E_max, nH, curve_ref, conditions, equilibration_state, time}`, stored as a child of the curve rather than as an attribute of the agent. RT04 (type and unit checker) enforces concentration units, refuses to compare a pEC50 with an EC50 and refuses to accept a mass-per-weight-per-time infusion rate as an EC50 (A43); RT05 (semantic validator) refuses a value with no response measure or system, refuses one whose source curve has no attained plateau, and refuses to equate an EC50 with a K_D unless the record declares no receptor reserve; RT06 (event-sourced state store) versions successive estimates so that a rightward drift is visible; RT07 (plan composer) uses the value and the curve slope to size a dose change rather than doubling blindly; RT11 (monitor) refits from accumulating titration data and reports drift as a desensitization candidate. The runtime must handle the inverse scale explicitly, because a naive "larger is better" ranking inverts potency. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The value sets the exposure window against which P017 ReassessmentRequired judges whether exposure was adequate before nonresponse is declared; it is an input to P006 EvidenceSufficient, since a value from a curve without a plateau does not support a dosing inference; and transporting it between populations, species or preparations is exactly the claim P012 MappingEntitled governs [S8, high].

## 19. Executable check
`ec50_valid(record)` and `concentration_for_effect(record, target_fraction)` operate on the value with its curve. The validator refuses a value with no unit, no response measure or no system; refuses one whose source curve has no demonstrated upper asymptote; refuses an EC50 reported without E_max from the same fit, because the definition is relative to that maximum; refuses a point estimate with no interval where a dosing decision depends on it; and refuses to convert between EC50 and pEC50 without a declared molar basis. `concentration_for_effect` refuses to return a concentration for a target fraction above the agent's own E_max.

## 20. Falsifier
If, in the declared system and at equilibrium, half of the agent's own maximal response occurred at a concentration far from the recorded value while the curve was otherwise as described, the value is wrong for that system. At class level: if an agent's response reached half its maximum at concentrations that varied without pattern across repeated determinations in one unchanged system, the quantity would not be the stable curve parameter the definition assumes.

## 21. Competency questions
- What concentration of this agent is needed for half its attainable effect in this system, and with what uncertainty?
- Did the curve this value came from actually reach a plateau, and what was the maximal effect it is referred to?
- Is a rising requirement a rightward shift of this value, a fall in maximal effect, or an exposure problem?

## 22. Axiom bindings
- A01 Contextualized identity: the value carries the system, response measure and conditions it was obtained in.
- A12 Uncertainty explicitness: a fitted parameter without an interval is not usable for a dosing inference.
- A34 Semantic determinacy: measure type, unit and value domain are declared so validation is deterministic.
- A43 Unit compatibility: EC50, pEC50 and infusion rates are not interchangeable without declared conversion.
- A45 Reference contextuality: the agent's own maximum, the preparation and the response measure are part of the value.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, dose-response and desensitization (chapter and page to confirm); not verified online in this pass.
- S2: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S3: Cheng Y and Prusoff WH, 1973, Relationship between the inhibition constant (Ki) and the concentration of inhibitor which causes 50 per cent inhibition (I50) of an enzymatic reaction, Biochemical Pharmacology 22(23):3099 to 3108.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Asfar P et al., 2014, High versus low blood-pressure target in patients with septic shock, New England Journal of Medicine 370(17):1583 to 1593.
- S6: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S7: Goutelle S et al., 2008, The Hill equation: a review of its capabilities in pharmacological modelling, Fundamental and Clinical Pharmacology 22(6):633 to 648; page range not independently verified.
- S8: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P006, P012 and P017.

## 24. Known gaps and limitations
Release finding: the definition says "of an agonist", which excludes the half-maximal effective concentration of a modulator, an activator or any non-agonist agent, although the same fitted quantity is reported for all of them; the module then has no class for those, since Half-maximal inhibitory concentration BCSO:0562 is Tier 3 and covers only inhibition. A later release should widen the definition to "of an agent" or add the missing siblings. Second finding: the class sits under Information content entity while Potency BCSO:0530 sits under Quality, which is the right split, but the frozen Potency definition names EC50 and ED50 inside it, so the same quantity is both a class here and a definitional component there. Third finding: nothing in the definition requires the curve to have reached a plateau, which is the condition that makes "50% of that agent's own maximal effect" meaningful; the record makes it a necessary condition, and it should be in the definition or in an axiom binding. Wanted links: BCSOR:101 BCSO:0543 Maximal effect, Tier 2, since the two are parameters of one fit and this value is defined against that one, better asserted once both records are gated together; BCSOR:065 BCSO:0562 Half-maximal inhibitory concentration, Tier 3, the inhibitory counterpart with its Cheng-Prusoff correction.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
