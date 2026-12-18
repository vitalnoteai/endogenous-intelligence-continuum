---
id: BCSO:0723
label: Active transport
module: M24
parent: BCSO:0741
constraints: A02, A05, A06
predicates: none
links:
  - BCSOR:015 BCSO:0324 | active transport consumes energy currency (ATP for primary pumps)
  - BCSOR:017 BCSO:0046 | active transport replenishes the ion gradients that secondary transport and excitability draw on
  - BCSOR:018 BCSO:0048 | pump flux is constrained by transporter capacity (saturation at J_max)
  - BCSOR:111 BCSO:0057 | inhibited by: ATP deficit in ischaemia stops primary pumps
  - BCSOR:110 BCSO:0529 | bears role: pumps such as Na+/K+-ATPase and H+/K+-ATPase bear the pharmacological target role
  - BCSOR:003 BCSO:0576 | active transport participates in agent disposition (P-glycoprotein efflux, renal tubular secretion)
---
# BCSO:0723 Active transport

## 1. Identity
ID BCSO:0723, label Active transport, module M24 Biological Organization & Function, parent BCSO:0741 Transport (RC-3.0 draft addition, Tier 2).
Definition: "Transport that moves a quantity against its gradient by consuming energy or another resource."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process: transport whose distinguishing feature is direction against a gradient and an explicit cost. Parent Transport BCSO:0741 fits. [authoring judgment]

## 3. Scope and distinctions
Instances: Na+/K+-ATPase, gastric H+/K+-ATPase, Ca2+-ATPases (SERCA, PMCA), ABC efflux transporters such as P-glycoprotein (primary, ATP-driven); Na+-glucose cotransport (SGLT) and Na+/Ca2+ exchange (secondary, driven by another gradient, the "another resource" of the definition).
- Transport BCSO:0741 (parent): includes passive movement down a gradient, which costs the mover nothing.
- Facilitated diffusion: carrier-mediated and saturable, but downhill; it is passive, not active.
- Convection by blood flow: driven by the heart, but the moved solute travels with bulk flow, not against its own gradient; treated as passive transport.
- Consumption BCSO:0055: active transport consumes a resource, but its product is a gradient, not depletion.

## 4. Necessary conditions
- Net movement of the quantity against its electrochemical (or other) gradient.
- Coupling to an energy source or to a second gradient that is dissipated.
- Remove the coupling and the movement stops or reverses toward equilibrium.

## 5. Required attributes
- `transporter_ref`, `transported_quantity` and stoichiometry, `coupling` (ATP or co-transported ion), `gradient` with unit.
- `flux`, `J_max`, `K_m`, `energy_cost` per cycle, `time` (A02).

## 6. Connections
- is_a BCSO:0741 Transport.
- consumes (BCSOR:015) BCSO:0324 Energy currency: primary pumps hydrolyse ATP.
- replenishes (BCSOR:017) BCSO:0046 Resource: the gradient built is a stored resource used by secondary transport, membrane potential and cell volume control.
- constrained by (BCSOR:018) BCSO:0048 Capacity: pump flux saturates.
- inhibited by (BCSOR:111) BCSO:0057 Resource deficit: ATP depletion halts pumps.
- bears role (BCSOR:110) BCSO:0529 Pharmacological target: digoxin acts at Na+/K+-ATPase, proton pump inhibitors at H+/K+-ATPase.
- participates in (BCSOR:003) BCSO:0576 Agent disposition process: efflux and secretory transporters shape absorption and elimination.

## 7. Domain profile bindings
Pumps and transporters are catalogued with identifiers in the IUPHAR/BPS Guide to Pharmacology and in Gene Ontology molecular function terms for ATPase-coupled transmembrane transport; identifiers to confirm against the current release [S5, moderate].

## 8. Physiological exemplar
Na+/K+-ATPase moves 3 Na+ out and 2 K+ in per ATP hydrolysed, sustaining the gradients behind the resting membrane potential and cell volume [S1, high]. In haemorrhagic shock, falling oxygen delivery cuts ATP production; pumps slow, Na+ and water enter cells, and cell swelling is an early stage of ischaemic injury [S1, high]. Myocardial and renal tubular cells, which spend a large share of their ATP on active transport, are among the first to suffer [S1, moderate].

## 9. Failure and pathophysiology
Failure by energy deficit (ischaemia), by inhibition (digoxin toxicity raising intracellular Na+ and Ca2+), by transporter loss of function, or by overexpression (P-glycoprotein-mediated multidrug resistance) [S1, high] [S4, high]. The reasoning error is assuming a gradient is stable because nothing visibly moves: gradients are actively maintained and collapse when the pumps stop [authoring judgment].

## 10. Observables and measurement
Rarely measured directly in patients: serum and intracellular electrolyte concentrations (mmol/L), gastric pH, drug concentration ratios across barriers; in vitro, ATPase activity and transporter flux assays [S1, high] [S4, moderate].

## 11. Temporal behaviour
Pump cycles run on the millisecond scale; after ATP loss, gradients run down over seconds to minutes depending on leak rate; irreversible pump inhibitors (PPIs) act until new pump protein is synthesized, so effect outlasts plasma half-life by days [S2, high] [S6, high].

## 12. Clinical reasoning use
Question: is the gradient this function depends on being maintained, and what limits the pump? Ignoring the class misses why hypoperfusion produces cellular oedema and hyperkalaemia, and why a drug's effect can outlast its concentration [authoring judgment].

## 13. Intervention and pharmacological evidence
Proton pump inhibitors irreversibly inhibit H+/K+-ATPase, and acid suppression persists for days after the last dose because recovery needs new pump synthesis [Evidence: mechanistic] [S6, high]. Digoxin inhibits Na+/K+-ATPase, raising intracellular Ca2+ in cardiac muscle; its narrow therapeutic range requires concentration monitoring [Evidence: guideline] [S3, high]. P-glycoprotein inhibitors raise digoxin exposure, a labelled interaction [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
Work against backpressure: a pump that moves data from a slow tier to a fast one ahead of need (prefetching), or a process that holds a buffer full against continuous drain, at a measurable energy or compute cost [authoring judgment]. Mapping kind: functional; TM0. The useful point is that the maintained state (a full cache, a charged gradient) is a resource that collapses when the work stops. The analogy breaks because data has no thermodynamic gradient: "against the gradient" is a metaphor for priority or locality, not a physical cost law.

## 15. Mathematical representation
Pump flux J = J_max·[S]^n/(K_m^n + [S]^n) per transporter density, bounded by energy supply: J ≤ (ΔG_ATP / ΔG_transport)·rate_ATP. The free-energy condition for one cycle: ΔG_ATP + n·Δμ_ion < 0, with Δμ_ion = RT·ln(C_in/C_out) + zFΔψ.

## 16. Parameters and ranges
- Na+/K+-ATPase stoichiometry, Na+ out per ATP | n_Na | 3 | ions per ATP | [S1, high]
- Na+/K+-ATPase stoichiometry, K+ in per ATP | n_K | 2 | ions per ATP | [S1, high]
- digoxin therapeutic serum range in heart failure | C_digoxin | about 0.5 to 0.9 | ng/mL | [S3, moderate]
- saturable pump flux form | J_pump | J_max·S/(K_m + S) | amount per time | [S2, high]

## 17. Computational realization
An `ActiveTransport` record `{transporter, quantity, stoichiometry, coupling, gradient, J_max, K_m, energy_source, interval}`. RT04 (type and unit checker) refuses a gradient or stoichiometry without units; RT05 (semantic validator) refuses an active transport with no declared coupling and flags any claimed flux when the declared energy source is exhausted; RT08 (planner) reads the transporter-as-target role when listing drug interactions. [authoring judgment]

## 18. Predicate roles
No predicate names Active transport in its source basis. Pump failure under energy deficit is one route to violating P001 Viable at the cellular scale [S7, high]. [authoring judgment]

## 19. Executable check
`validate_active_transport(a)` refuses an instance whose flux runs down the gradient (that is passive transport), refuses one with no coupling source, and refuses a flux above J_max.

## 20. Falsifier
If a quantity were shown to move steadily against its electrochemical gradient across a membrane with ATP depleted and no coupled gradient dissipated, the definition's cost condition (and this record) would be wrong for that transporter.

## 21. Competency questions
- Which gradient does this function depend on, and what maintains it?
- Does this drug act at a pump, and does its effect outlast its plasma concentration?
- Will energy deficit here collapse the gradient, and how fast?

## 22. Axiom bindings
- A02 State-time binding: gradients and fluxes are time indexed and decay after pump failure.
- A05 Action is not success: pump activity does not entail a maintained gradient when leak exceeds pumping.
- A06 Reserve contextuality: the gradient is a reserve defined relative to the functions that draw on it.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; membrane transport and circulatory shock chapters; edition and page to confirm.
- S2: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; membrane transport chapter; edition and page to confirm.
- S3: US prescribing information for digoxin (Lanoxin), DailyMed, https://dailymed.nlm.nih.gov; clinical pharmacology, drug interactions and dosing sections; section text to confirm.
- S4: International Transporter Consortium (Giacomini KM et al.), 2010, Membrane transporters in drug development, Nature Reviews Drug Discovery 9(3):215 to 236.
- S5: IUPHAR/BPS Guide to Pharmacology, transporters and ATPases, https://www.guidetopharmacology.org.
- S6: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; gastric acidity chapter; edition and page to confirm.
- S7: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P001.

## 24. Known gaps and limitations
"Another resource" in the definition admits secondary active transport, which is right, but then the class does not separate primary from secondary transport, which matters pharmacologically (SGLT2 inhibitors act on a secondary transporter). The resource built by active transport (a gradient) has no class of its own; BCSOR:017 points at Resource BCSO:0046 as the nearest. Wished relation: "maintains" from a process to a gradient or state that decays without it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
