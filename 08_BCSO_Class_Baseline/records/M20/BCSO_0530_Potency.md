---
id: BCSO:0530
label: Potency
module: M20
parent: Quality
constraints: A01, A34, A43, A45
predicates: none
links:
  - BCSOR:101 BCSO:0520 | derived from: potency is read off a concentration-response relationship as its midpoint
  - BCSOR:018 BCSO:0516 | constrained by: affinity sets how much binds at a given concentration
  - BCSOR:018 BCSO:0521 | constrained by: efficacy, with system amplification, shifts the midpoint leftward
  - BCSOR:103 BCSO:0141 | is about: potency is what makes one dose or intensity comparable with another
  - BCSOR:102 BCSO:0582 | indicator of: site potency, with a disposition model, indicates where an exposure-response curve will sit
---
# BCSO:0530 Potency

## 1. Identity
ID BCSO:0530, label Potency, module M20 Pharmacodynamics & Modulation, frozen parent Quality.
Frozen definition: "The amount of an agent required to produce a defined effect, expressed by EC50 or ED50; depends on affinity and efficacy and is distinct from maximal effect."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A quality of an agent in a system, expressed as a quantity on the concentration or dose axis. It is inverse in sense: a smaller number means greater potency, which is a standing source of error in automated comparison. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one potency value for one agent, one effect and one system: the EC50 of noradrenaline for a rise in systemic vascular resistance in a given preparation, the ED50 of a drug for a defined clinical endpoint in a population.
- Maximal effect (BCSO:0543, Tier 2) and Efficacy BCSO:0521: how much effect, not at what concentration. The definition says explicitly that potency is distinct from maximal effect, and the standing clinical error is to read "more potent" as "stronger" [S1, high].
- Affinity BCSO:0516: potency's binding determinant; EC50 equals KA only when there is no receptor reserve and no amplification, which is rarely [S2, high].
- Half-maximal effective concentration (BCSO:0539, Tier 2) and Median effective dose (BCSO:0566, Tier 3): the specific measures this class generalises. The definition names both EC50 and ED50 together, although one is a graded-response concentration in one system and the other a population dose for an all-or-none effect; the record keeps them apart.
- Half-maximal inhibitory concentration (BCSO:0562, Tier 3): the inhibitory counterpart, condition-dependent.
- Dose or intensity BCSO:0141: the quantity administered; potency is what makes two such quantities comparable across agents.

## 4. Necessary conditions
- A defined effect and a response measure. "Potent" without an effect named is empty (A34).
- A declared system or population, because both EC50 and ED50 are system- or population-specific (A45).
- A graded relationship over the range in question, so that a midpoint exists.

## 5. Required attributes
- `agent_ref`, `effect_defined`, `measure` (EC50, ED50, IC50, TD50), `value` with unit and uncertainty, `system_ref` or `population_ref`, `route` where the measure is a dose, `curve_ref` (BCSO:0520), `conditions`, `time` of determination.

## 6. Connections
- is_a Quality (upper level, not one of the 300).
- derived from (BCSOR:101) BCSO:0520 Concentration-response relationship: the value is a fitted parameter of that curve and inherits its provenance and uncertainty.
- constrained by (BCSOR:018) BCSO:0516 Affinity: binding sets the concentration scale on which the curve sits.
- constrained by (BCSOR:018) BCSO:0521 Efficacy: with amplification, higher efficacy moves the midpoint left of the binding constant.
- is about (BCSOR:103) BCSO:0141 Dose or intensity: potency is the property that lets one agent's dose be converted into an equivalent dose of another for the same effect.
- indicator of (BCSOR:102) BCSO:0582 Exposure-response relationship: a site potency plus a disposition model predicts where the systemic exposure-response curve will lie.
- Incoming: Affinity BCSO:0516 and Efficacy BCSO:0521 contribute to it; Selectivity BCSO:0531 is a ratio of potencies or affinities.

## 7. Domain profile bindings
Not warranted: external terminologies carry drug strengths and dose units but no concept for a potency estimate tied to a defined effect and system, so a code would name the product rather than the quantity. [authoring judgment]

## 8. Physiological exemplar
Vasopressor dose equivalence at the bedside. Noradrenaline is titrated in micrograms per kilogram per minute, typically 0.01 to 1 microgram/kg/min in common practice (the US label doses in microgram/min) [authoring judgment], to a mean arterial pressure target of 65 mmHg [S3, moderate] [S4, high]; dopamine is titrated in micrograms per kilogram per minute an order of magnitude higher, and phenylephrine higher again, for comparable pressure effects. Those differences are potency differences, not strength differences: the maximal achievable pressure effect is not ranked the same way, which is why vasopressor equivalence tables are approximations and why guidelines recommend adding a second agent with a different mechanism rather than converting indefinitely along a potency scale [S1, high] [S4, high].

## 9. Failure and pathophysiology
Potency moves with the system. Receptor downregulation and uncoupling after sustained agonist exposure shift EC50 rightward, which at the bedside looks like loss of potency and is read as rising dose requirement [S1, high]. Loss of receptor reserve, from irreversible blockade or target loss, also shifts EC50 rightward before it depresses the maximum [S5, high]. Reasoning failures: comparing potencies measured for different effects or in different systems; quoting an EC50 from a curve whose data do not bracket the half-maximal response; and the standing confusion of potency with efficacy, which leads to choosing an agent that works at a low dose when what is needed is one with a higher ceiling [S1, high].

## 10. Observables and measurement
Observable: the concentration or dose at which the defined effect reaches half its maximum (EC50, ED50), in mol/L or mass per kilogram, often reported as pEC50, the negative logarithm, which is dimensionless and additive. Procedure: nonlinear regression of a concentration-response curve, or probit or logistic analysis of a quantal dose-response relationship for ED50 [S2, high] [S1, high]. Limits: the estimate is only as good as the curve; an EC50 reported without a confidence interval or without evidence of a plateau is not usable, and potency expressed as an infusion rate embeds the whole kinetic model [authoring judgment].

## 11. Temporal behaviour
A potency value is not instantaneous: each point of the curve it comes from requires steady state, so a potency measured during fast titration is biased by distribution and hysteresis [S1, high]. Over hours to days, the value drifts with desensitization and receptor regulation, so a potency recorded at admission should not be assumed at 24 hours in a patient on a continuous infusion [S1, high].

## 12. Clinical reasoning use
Question: how much of this agent is needed for the effect we want, and how does that compare with the alternatives for the same effect? It answers dose selection and agent substitution, and it must be held apart from the ceiling question. The error from ignoring the class, or from conflating it with efficacy, is choosing or escalating an agent on the wrong axis: raising the dose of a potent agent that is already at its ceiling, or dismissing a less potent agent that would reach the needed effect at a higher dose [S1, high] [S4, high].

## 13. Intervention and pharmacological evidence
Guideline-level dosing is written in potency terms: noradrenaline is recommended first-line in septic shock and titrated to a mean arterial pressure target rather than given at a fixed dose, with vasopressin added rather than noradrenaline escalated without limit [Evidence: guideline] [S4, high]. Randomised comparison of dopamine with noradrenaline showed no overall mortality difference but more arrhythmic events with dopamine, which is an argument about mechanism and adverse-effect profile rather than about potency, and is a useful reminder that equipotent is not equivalent [Evidence: RCT] [S6, moderate].

## 14. Non-biological realization
The intervention intensity needed for a target effect: the steering-coefficient magnitude, learning rate or sampling-temperature change at which half the achievable behavioural change appears. A low-potency intervention needing a large coefficient is not thereby a low-ceiling one. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
From the Hill form E = Emax·C^nH/(EC50^nH + C^nH), EC50 is the concentration at half-maximal effect; from the operational model, EC50 = KA/(1 + tau), which states both determinants at once: affinity through KA and efficacy with amplification through tau. pEC50 = -log10(EC50/(1 mol/L)). For a quantal endpoint, ED50 is the 50th percentile of the distribution of individual thresholds, estimated by probit or logistic regression, and the therapeutic index TD50/ED50 is a ratio of two such potencies [S5, high] [S2, high] [S1, high].

## 16. Parameters and ranges
- half-maximal effective concentration | EC50 | K_A/(1 + tau); agent- and system-specific | mol/L | [S5, high]
- negative log half-maximal effective concentration | pEC50 | commonly 4 to 11 for agents of clinical interest | dimensionless | [S2, high]
- median effective dose for a quantal endpoint | ED50 | population- and endpoint-specific | mg/kg or microgram/kg | [S1, high]
- therapeutic index as a ratio of potencies | TI | TD50/ED50; larger is safer, with no universal threshold | dimensionless | [S1, high]
- noradrenaline infusion rate range, the bedside potency scale for this exemplar (weight-based bedside range from common practice, not stated on the US label, which doses 8 to 12 then 2 to 4 microgram/min) | D_NA | 0.01 to 1 | microgram/kg/min | [authoring judgment]
- mean arterial pressure target defining the effect against which potency is judged here | MAP_target | 65 | mmHg | [S4, high]

## 17. Computational realization
A `Potency` record `{agent_ref, effect_defined, measure_type, value, unit, uncertainty, system_ref, route, curve_ref, conditions}`. RT04 (type and unit checker) enforces concentration or dose units and refuses to compare a pEC50 with an EC50 (A43); RT05 (semantic validator) refuses a potency with no defined effect or system (A45), refuses to compare potencies for different effects, and refuses to treat an EC50 and an ED50 as the same quantity; RT07 uses it to compute dose-equivalence proposals, which are always flagged as approximate; RT11 (monitor) refits potency from accumulating titration data and reports a rightward drift as a desensitization candidate. The runtime must store potency so that smaller is more potent is handled explicitly, since naive ranking inverts it. [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. Potency sets the expected dose and window against which P017 ReassessmentRequired judges whether exposure was adequate before declaring nonresponse, and a potency estimate transported from another population or preparation is a mapping-entitlement question for P012 MappingEntitled [S7, high].

## 19. Executable check
`potency_valid(record)` and `dose_equivalent(agent_a, agent_b, effect)` operate on potency records. The validator refuses a value with no defined effect, no system and no unit; refuses an EC50 derived from a curve that does not bracket the half-maximal response; and refuses a comparison between potencies for different effects or routes. The equivalence function refuses to return a conversion when the two agents' maximal effects differ materially, because equipotent doses are not equieffective there, and refuses to extrapolate a conversion beyond the range in which both curves were measured.

## 20. Falsifier
If, in the declared system, half the maximal effect occurred at a concentration far from the recorded EC50 while the curve's shape was otherwise as described, the value is wrong for that system. At class level: if two agents with very different EC50 values for the same effect in the same system required the same dose to produce that effect, potency as defined would not be doing the work the definition assigns it.

## 21. Competency questions
- What dose or concentration of this agent is needed for the defined effect in this patient's system?
- Is a rising dose requirement a potency shift, an efficacy loss or an exposure problem?
- Are these two agents equipotent, and if so are they also equieffective?

## 22. Axiom bindings
- A01 Contextualized identity: a potency value inherits the system, effect and conditions in which it was obtained.
- A34 Semantic determinacy: the measure type, unit and value domain must be declared for deterministic validation.
- A43 Unit compatibility: EC50, ED50, IC50 and their logarithmic forms are not interchangeable without declared conversion.
- A45 Reference contextuality: the effect definition and population or preparation are part of the value.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, dose-response, therapeutic index and adrenergic agents (chapter and page to confirm); not verified online in this pass.
- S2: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S3: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; dosage and administration section (label version and revision date to confirm); not verified online in this pass.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S6: De Backer D et al., 2010, Comparison of dopamine and norepinephrine in the treatment of shock, New England Journal of Medicine 362(9):779 to 789.
- S7: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P012 and P017.

## 24. Known gaps and limitations
Release finding: the definition joins EC50 and ED50 in one class, but EC50 is a graded-response concentration in one system while ED50 is a population dose for an all-or-none response; they belong to different parents in this very module (Concentration-response relationship BCSO:0520 versus Quantal dose-response relationship BCSO:0556) and a profile that treats them as one quantity will compare incomparable numbers. A later release should either split Potency or require the measure type to be part of the identity, which this record does by attribute. Second finding: potency is inverse-ordered, and no axiom or relation in the release carries direction of merit, so a runtime ranking "higher is better" silently inverts it; a comparison-direction field would be worth adding. Wanted links: BCSOR:065 BCSO:0539 Half-maximal effective concentration, Tier 2; BCSOR:065 BCSO:0566 Median effective dose, Tier 3; BCSOR:033 BCSO:0543 Maximal effect, Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
