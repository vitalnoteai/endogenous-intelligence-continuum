---
id: BCSO:0861
label: Conserved quantity
module: M28
parent: BCSO:0240
constraints: A01, A12, A34, A43
predicates: none
links:
  - BCSOR:066 BCSO:0004 | has boundary condition: a conserved quantity changes in an open system only by exchange across the declared system boundary
  - BCSOR:103 BCSO:0852 | subject of: balance relations for conserved quantities have zero generation and consumption terms, so the account must close on boundary fluxes
  - BCSOR:064 BCSO:0181 | maps to: a conservation law used as a data-validation rule acts as an invariant that a record or model must not violate (functional)
  - BCSOR:067 BCSO:0212 | has counterexample: body water and glucose are not conserved species (metabolism generates water and consumes glucose), only their elements are
  - BCSOR:079 BCSO:0242 | a conserved quantity carries a unit: mol, kg, C, J
---
# BCSO:0861 Conserved quantity

## 1. Identity
ID BCSO:0861, label Conserved quantity, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0240 Quantity kind, tier 2.
Release definition (RC-3.0 draft): "A quantity whose total within an isolated system is invariant over time, changing in an open system only through boundary exchange."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quantity kind with an invariance property. Parent Quantity kind fits. Conservation is a property of the kind (energy, charge, mass of each element) under declared physics, not of a particular measurement. [authoring judgment]

## 3. Scope and distinctions
An instance names the quantity, the physical law or symmetry that conserves it, the system and boundary, and the conditions (non-relativistic, no nuclear reactions). Mass of each element, total energy, electric charge, momentum, and amount of a species that is neither generated nor consumed in the system (sodium in the body, an inert tracer) are instances.
- Balance relation BCSO:0852 (Tier 1): the accounting equation; for a conserved quantity generation and consumption are zero.
- Flux BCSO:0853 (Tier 1): the only way a conserved quantity enters or leaves an open system.
- Resource BCSO:0046 and Resource pool BCSO:0047: many resources are not conserved (ATP, glucose are consumed); their elements are.
- Steady state BCSO:0307 (Tier 1): constancy because inflow equals outflow; conservation holds whether or not the system is at steady state.
- Safety invariant BCSO:0181: a required condition; a conservation law used as a check plays that role for data and models.

## 4. Necessary conditions
- A quantity kind declared conserved under stated physics.
- A system with a declared boundary.
- In an isolated system, no change of the total over time; in an open system, change equals net boundary flux.

## 5. Required attributes
- `quantity_kind`, `conservation_basis` (physical law or symmetry), `validity_conditions`, `unit` (A43), `system_ref` and `boundary_ref` (A01), `tolerance` for closure checks (measurement error), `scope` (species, element, total).

## 6. Connections
- is_a BCSO:0240 Quantity kind (release parent).
- has boundary condition (BCSOR:066) BCSO:0004 System boundary.
- subject of (BCSOR:103) BCSO:0852 Balance relation.
- maps to (BCSOR:064) BCSO:0181 Safety invariant: functional mapping for validation.
- has counterexample (BCSOR:067) BCSO:0212 Counterexample: non-conserved species often treated as conserved.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- Incoming: Reaction BCSO:0868 is constrained by element and charge conservation.

## 7. Domain profile bindings
Not warranted: conservation is a property of physical quantity kinds; no clinical terminology codes a conservation law, though the quantities (sodium, water) carry LOINC codes in a clinical profile.

## 8. Physiological exemplar
Electroneutrality: body fluids hold equal positive and negative charge, so the measured cations and anions must balance with unmeasured ions; the anion gap (Na⁺ − Cl⁻ − HCO3⁻) reveals unmeasured anions such as lactate in shock [S1, high] [S2, high]. Sodium is conserved in the body (neither generated nor consumed), so total body sodium changes only by intake and excretion; plasma sodium concentration changes with water as well [S1, high]. Mass of elements is conserved in metabolism: the carbon in oxidized glucose leaves as CO2, which is the basis of indirect calorimetry. [S1, high]

## 9. Failure and pathophysiology
Conservation does not fail; reasoning with it fails. Treating a non-conserved species as conserved (water, because metabolism generates about 200 to 300 mL/day) or omitting a boundary flux (drain losses, insensible loss) leaves a balance that does not close [S1, high] [authoring judgment]. A record or model that creates or destroys a conserved quantity (more sodium excreted than was ever in the body and taken in) indicates a data or model error. [authoring judgment]

## 10. Observables and measurement
Totals and fluxes of the quantity: intake and output (mmol/day), body content by dilution methods, charge balance from measured electrolytes (mmol/L), energy by calorimetry [S1, high]. The closure residual of a balance for a conserved quantity is an observable of measurement error or a missing flux. [authoring judgment]

## 11. Temporal behaviour
The total in an isolated system is constant at all times; in an open system it changes at the net boundary flux. Conservation holds at every time scale for which the conditions hold. [S3, high]

## 12. Clinical reasoning use
Question: where did this quantity go, given that it cannot be created or destroyed here? It catches occult losses (an unmeasured bleed when red cell mass falls), implausible records, and explains the anion gap. Ignoring it leads to accepting balances that cannot close and to errors in electrolyte reasoning. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a conservation law is a constraint on all processes rather than a target; interventions change fluxes of conserved quantities and are recorded with Flux BCSO:0853 and Balance relation BCSO:0852.

## 14. Non-biological realization
Token or budget conservation in accounting and software (double-entry ledgers, rate-limit token buckets), invariants in distributed databases, Kirchhoff's current law in circuits [authoring judgment]. Mapping kind: identity/reuse for physical conserved quantities in engineered systems; functional for ledger invariants (they are conserved by rule, not by physics), TM2 when enforced by the software that defines them.

## 15. Mathematical representation
Isolated system: dQ_total/dt = 0. Open system: dQ/dt = −∮_∂Ω J·n dA (no source term) [S4, high]. Local form: ∂ρ/∂t + ∇·J = 0 (continuity equation) [S4, high]. Noether's theorem: each continuous symmetry of the action gives a conserved quantity (time translation → energy, space translation → momentum, gauge symmetry → charge) [S3, high]. Chemical reaction networks: E·N = 0 for the element matrix E and stoichiometric matrix N, so E·c is constant in a closed system [S5, high]. Electroneutrality: Σ_i z_i c_i = 0 in bulk solution [S2, high].

## 16. Parameters and ranges
- Faraday constant (charge per mole of unit charge) | F | 96485 | C/mol | [S2, high]
- anion gap from measured electrolytes | AG | Na⁺ − (Cl⁻ + HCO3⁻) | mmol/L | [S1, high]
- daily metabolic water production, adult | F_H2O,met | about 200 to 300 | mL/day | [S1, moderate]
- local conservation law | continuity | ∂ρ/∂t + ∇·J = 0 | quantity/(volume·time) | [S4, high]

## 17. Computational realization
A `ConservedQuantity` declaration `{quantity_kind, basis, validity_conditions, unit, scope}` attached to balance relations and models. RT05 (semantic validator) refuses a balance for a conserved quantity with non-zero generation or consumption; RT11 (monitor) flags records whose cumulative balance violates conservation beyond tolerance; RT07 (reasoning engine) infers a missing flux from the closure gap and returns it as a hypothesis rather than a fact (A12). [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Conserved quantity in its source basis; conservation checks act as data-integrity invariants upstream of predicates rather than as predicate arguments.

## 19. Executable check
`check_conserved(q, balance)` refuses a balance for a conserved quantity that includes generation or consumption, or that lacks a boundary declaration; it refuses declaring a species conserved when a known reaction in the system produces or consumes it (water, glucose, lactate).

## 20. Falsifier
If the total of a declared conserved quantity in a well-isolated system (or the total corrected for all measured boundary fluxes) changed beyond measurement error, either the quantity is not conserved under the declared conditions or a flux was missed; for physical laws such as charge conservation no such observation is accepted, so the record would be wrong in its boundary.

## 21. Competency questions
- Does this balance close for a quantity that cannot be created or destroyed here?
- Which unmeasured ions explain this anion gap?
- Is this species actually conserved, or is it generated or consumed by metabolism?

## 22. Axiom bindings
- A01 Contextualized identity: conservation is asserted for a declared system and boundary.
- A12 Uncertainty explicitness: an inferred missing flux is a hypothesis with uncertainty, not a fact.
- A34 Semantic determinacy: quantity kind, scope and validity conditions are declared.
- A43 Unit compatibility: amounts and charges are compared in compatible units (mmol versus mEq).

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on body fluid compartments, renal sodium handling, acid-base regulation and energetics; chapter/page to confirm.
- S2: Stewart PA, 1983, Modern quantitative acid-base chemistry, Canadian Journal of Physiology and Pharmacology 61(12):1444 to 1461.
- S3: Noether E, 1918, Invariante Variationsprobleme, Nachrichten von der Gesellschaft der Wissenschaften zu Göttingen, Mathematisch-Physikalische Klasse 1918:235 to 257.
- S4: Bird RB, Stewart WE and Lightfoot EN, 2002, Transport Phenomena, 2nd edition, John Wiley & Sons; equations of change; chapter/page to confirm.
- S5: Palsson BØ, 2006, Systems Biology: Properties of Reconstructed Networks, Cambridge University Press; chapters on the stoichiometric matrix and conservation pools; page to confirm.

## 24. Known gaps and limitations
Release finding: the definition is sound for physical quantities; the translation note's "token or budget conservation" is conservation by rule, not by physics, and should be marked as a functional mapping. Mass is conserved only to non-relativistic accuracy, and species amounts are conserved only in the absence of reactions; profiles must declare scope (element versus species). Wanted relation: "conserved in" between a quantity kind and a system under stated conditions; BCSOR:066 has boundary condition is the nearest fit. Metabolic water figure (field 16) is graded moderate because textbook values range from about 200 to 350 mL/day.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
