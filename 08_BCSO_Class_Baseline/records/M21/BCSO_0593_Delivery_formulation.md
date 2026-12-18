---
id: BCSO:0593
label: Delivery formulation
module: M21
parent: Information content entity
constraints: A27, A34, A35
predicates: none
links:
  - BCSOR:103 BCSO:0574 | is about: the formulation specifies the vehicle and form in which the administered agent is presented
  - BCSOR:025 BCSO:0588 | the formulation contributes to bioavailability through its release and stability
  - BCSOR:118 BCSO:0402 | member of: the formulation is one element of the dosing regimen specification
  - BCSOR:098 BCSO:0288 | the formulation carries hazards: excipient sensitivity (sulfite) and concentration or dilution errors
---
# BCSO:0593 Delivery formulation

## 1. Identity
ID BCSO:0593, label Delivery formulation, module M21 Pharmacokinetics & Exposure, parent Information content entity (RC-3.0 Tier 2 addition).
Definition: "Specification of the vehicle, form and excipient composition in which an agent is presented, which governs its release and stability."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a specification. The physical product made to it (the vial, the tablet) is a material entity that realizes the specification; the definition places the class on the specification side. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one specified presentation: noradrenaline bitartrate concentrate 1 mg/mL in 4 mL ampuls for dilution; metoprolol tartrate immediate-release tablet; metoprolol succinate extended-release tablet.
- Administered agent BCSO:0574: the active entity; the same agent comes in several formulations.
- Administration route BCSO:0587: the entry pathway; a formulation is designed for one or more routes.
- Release profile BCSO:0625 (Tier 3): the time course of release that a formulation produces.
- Dosing regimen BCSO:0402: combines agent, formulation, route, dose and interval.
- Prepared infusion (a diluted bag): a preparation made from a formulation by a declared dilution; this record treats it as a formulation instance with its own concentration. [authoring judgment]

## 4. Necessary conditions
- Names an agent (or agents) and their amount per unit.
- Declares form (solution, tablet, depot) and vehicle or excipients.
- Declares conditions of stability or preparation where they matter.

## 5. Required attributes
- `agent_refs[]` with strength (amount per unit, salt versus base), `dose_form` (from a declared terminology), `excipients[]`, `release_type` (immediate, extended, delayed, depot), `intended_routes[]`, `diluent_compatibility`, `storage_and_stability`, `product_identifier`.

## 6. Connections
- is_a Information content entity (upper-level parent).
- is about (BCSOR:103) BCSO:0574 Administered agent.
- contributes to (BCSOR:025) BCSO:0588 Bioavailability.
- member of (BCSOR:118) BCSO:0402 Dosing regimen.
- has hazard (BCSOR:098) BCSO:0288 Hazard.

## 7. Domain profile bindings
In an EDQM Standard Terms profile, dose forms such as "Concentrate for solution for infusion" and "Prolonged-release tablet" have standard terms [S4, moderate]; SNOMED CT has a dose form hierarchy for the same concepts [S5, moderate].

## 8. Physiological exemplar
Noradrenaline is supplied as a concentrate of 1 mg/mL (as base) for dilution; the label directs dilution in dextrose-containing fluid, which protects against loss of potency by oxidation, for example 4 mg in 1000 mL giving 4 microgram/mL [S1, high]. The product contains sodium metabisulfite, a sulfite that can cause allergic-type reactions in susceptible people [S1, moderate]. Metoprolol is available as tartrate immediate-release tablets dosed twice daily [S2, moderate] and as succinate extended-release tablets dosed once daily [S3, moderate].

## 9. Failure and pathophysiology
Formulation failures: incompatible diluent (loss of potency), wrong concentration in a prepared infusion (tenfold errors), crushing an extended-release tablet (dose dumping), substituting a formulation with different release without re-titration [S6, high] [authoring judgment]. Salt versus base confusion changes the delivered amount (noradrenaline doses are now labelled as base) [S1, moderate].

## 10. Observables and measurement
Formulation identity is read from product labelling and pharmacy records; prepared-infusion concentration is documented and can be checked by assay. Release is measured by in-vitro dissolution testing and by in-vivo Cmax and Tmax [S6, high].

## 11. Temporal behaviour
A formulation governs input kinetics (immediate versus extended release over hours) [S6, high]; prepared infusions have limited stability after dilution, stated on the label [S1, moderate].

## 12. Clinical reasoning use
Question: in what form and concentration is this agent being given, and does that change exposure or hazard? Ignoring it leads to substitution errors (extended to immediate release at the same total dose), dilution errors with vasopressors, and missed excipient reactions. [authoring judgment]

## 13. Intervention and pharmacological evidence
Standardized infusion concentrations are recommended to reduce dilution errors, and label preparation instructions are followed for noradrenaline [Evidence: expert consensus] [S1, high]. Interchange between formulations of different release type requires dose and interval change [Evidence: guideline] [S2, moderate] [S3, moderate].

## 14. Non-biological realization
The packaging of an input to an AI system: a compressed embedding, a prompt template, a quantized adapter. The same content in a different package is released into the system at a different rate and fidelity. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A formulation f is a record (agent, strength s_f, form, excipients, release function r_f(t)), where r_f(t) is the rate of agent made available for absorption, with ∫ r_f(t) dt = s_f·n_units. Immediate release: r_f approximates an impulse; zero-order extended release: r_f = s_f·n_units/T over duration T. Prepared concentration C_bag = amount added / final volume. [S6, high]

## 16. Parameters and ranges
- noradrenaline concentrate strength (as base) | C_conc_NE | 1 | mg/mL | [S1, high]
- noradrenaline label dilution concentration | C_bag_NE | 4 | microgram/mL | [S1, high]
- prepared infusion concentration | C_bag | amount added / final volume | mass/volume | [S6, high]
- in-vivo release function of a formulation | r_f | formulation-specific | amount/time | [S6, high]

## 17. Computational realization
A `Formulation` record referenced by product identifier from orders and administration events. RT04 (type and unit checker) refuses a rate in mL/h without a declared concentration and refuses salt-base mixing without conversion; RT05 (semantic validator) refuses substitution between formulations of different release type without a regimen change (A34); RT06 (event-sourced state store) keeps the formulation version used for each administration (A35). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Formulation and diluent checks feed P007 ActionAdmissible through the order and administration event. [authoring judgment]

## 19. Executable check
`validate_formulation(f, route)` refuses a formulation without strength and unit, refuses a route not in its intended routes, refuses a diluent declared incompatible, and refuses a prepared infusion with no recorded concentration.

## 20. Falsifier
If two formulations of the same agent with different declared release types produced indistinguishable concentration-time profiles in the same subjects, the claim that formulation governs release (and thus exposure) would be wrong for that pair.

## 21. Competency questions
- What concentration is this infusion, and is it the standard one?
- Can this extended-release formulation be replaced by the immediate-release one at the same dose?
- Does any excipient pose a hazard for this patient?

## 22. Axiom bindings
- A27 External reuse: dose forms are referenced to established terminologies (EDQM, SNOMED CT) rather than redefined.
- A34 Semantic determinacy: strength, unit, salt or base and concentration are explicit.
- A35 Version provenance: the formulation used in each administration is identifiable later.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, sections 2, 3, 5 and 11.
- S2: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, dosage section (revision to confirm).
- S3: AstraZeneca, TOPROL-XL (metoprolol succinate) extended-release tablets, US prescribing information, dosage section (revision to confirm).
- S4: European Directorate for the Quality of Medicines and HealthCare (EDQM), Standard Terms database, pharmaceutical dose forms (version to confirm).
- S5: SNOMED International, SNOMED CT, pharmaceutical dose form hierarchy (release to confirm).
- S6: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
The class is a specification, but clinical statements usually concern the physical product (the vial given); the release has no "realizes specification" relation, so product and specification cannot be linked. The route constraint (a formulation intended for IV use) has no relation and is carried as an attribute. The sulfite content and label section numbers in S1 are given from knowledge and should be checked against the current label. Wanted link: BCSO:0625 Release profile and BCSO:0615 Bioequivalence (Tier 3).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
