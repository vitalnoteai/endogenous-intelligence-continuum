---
id: BCSO:0301
label: Compartment
module: M01
parent: BCSO:0002
constraints: A01, A37, A39
predicates: none
links:
  - BCSOR:001 BCSO:0001 | part of: a compartment is a part of the declared system whose quantity is being accounted
  - BCSOR:018 BCSO:0004 | constrained by: the compartment's membership is fixed by a declared boundary
  - BCSOR:018 BCSO:0852 | constrained by: amounts in compartments obey a mass (or quantity) balance
  - BCSOR:073 BCSO:0853 | the amount in the compartment changes at a rate set by the fluxes in and out
  - BCSOR:066 BCSO:0213 | the compartment model holds only while the region is close to well mixed (kinetically homogeneous)
  - BCSOR:125 BCSO:0579 | has exposure: a compartment receives exposure to an agent over a declared interval
---
# BCSO:0301 Compartment

## 1. Identity
ID BCSO:0301, label Compartment, module M01 Structure & Boundary, parent BCSO:0002 Subsystem (RC-3.0 Tier 1 addition).
Definition: "A bounded region treated as kinetically homogeneous for the accounting of a quantity, exchanging with other compartments through defined fluxes."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A declaration over a physical region, like System (BCSO:0001): the fluid exists; treating it as one well-mixed pool is a modelling choice. Parent Subsystem (BCSO:0002) fits the physical region; PK compartments are often not anatomical, see field 24. [authoring judgment]

## 3. Scope and distinctions
Instances: plasma, interstitial fluid and intracellular fluid as body water compartments; the central and peripheral compartments of a pharmacokinetic model; the venous capacitance reservoir in a circulation model; an organelle pool of calcium.
- Subsystem BCSO:0002 (parent): any proper part with internal structure. A compartment adds the homogeneity assumption and flux-only exchange. Test: is the internal distribution ignored?
- Resource pool BCSO:0047 and Buffer BCSO:0320: defined by use as a supply or a damper; a compartment is defined by kinetic accounting. One region can be both.
- Volume of distribution BCSO:0583: a parameter of a compartment model, not a region.
- Component BCSO:0003: a structural part; a compartment can span components (plasma spans all vessels).

## 4. Necessary conditions
- A declared boundary (A01). Without it the accounted quantity has no container.
- A declared accounted quantity (water, sodium, drug amount, blood volume).
- Homogeneity at the declared time scale: mixing much faster than exchange.
- Exchange only through declared fluxes. An unaccounted leak breaks the balance.

## 5. Required attributes
- `quantity` (with quantity kind and unit), `volume` or capacity, `boundary_ref`, `fluxes_in[]`, `fluxes_out[]`, `mixing_time` relative to exchange time, `state` (amount or concentration at time t, A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0002 Subsystem (parent).
- part of (BCSOR:001) BCSO:0001 System: plasma is part of the circulation declared for a volume analysis.
- constrained by (BCSOR:018) BCSO:0004 System boundary: the capillary wall bounds plasma from interstitium.
- constrained by (BCSOR:018) BCSO:0852 Balance relation: dA/dt = inflow − outflow.
- changes at rate (BCSOR:073) BCSO:0853 Flux: transcapillary refill, drug elimination.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: well-mixed assumption.
- has exposure (BCSOR:125) BCSO:0579 Exposure: plasma as the reference compartment for noradrenaline exposure.
- Incoming: BCSO:0583 Volume of distribution is about it.

## 7. Domain profile bindings
Not warranted: Compartment is a modelling declaration; anatomical regions bound to it carry their own UBERON codes in a domain profile, and the kinetic role has no code.

## 8. Physiological exemplar
Body water in a 70 kg adult is about 60 percent of body weight (about 42 L): intracellular about 28 L, extracellular about 14 L, of which plasma about 3 L and interstitial fluid about 11 L [S1, high]. After haemorrhage, transcapillary refill moves fluid from the interstitial compartment into plasma over hours [S1, high]. In pharmacokinetics, noradrenaline is described with a single compartment of 8.8 L [S2, high].

## 9. Failure and pathophysiology
Physiological failure: the boundary leaks (capillary leak in sepsis moves fluid and albumin from plasma to interstitium, so infused crystalloid does not stay intravascular) [S3, moderate]. Reasoning failure: assuming homogeneity where gradients matter, so a plasma value is read as the tissue value; or omitting a compartment (gut lumen in third spacing) so the balance does not close. [authoring judgment]

## 10. Observables and measurement
Compartment volumes are measured by indicator dilution (Evans blue or labelled albumin for plasma, bromide or inulin for ECF, deuterium oxide for total body water) [S1, high]; drug compartments are inferred from concentration-time curves [S4, high].

## 11. Temporal behaviour
A compartment is valid only at time scales longer than its mixing time: plasma mixes in about a minute, so a one-minute-resolution model can treat it as homogeneous; refill between compartments takes hours [S1, high]. [authoring judgment]

## 12. Clinical reasoning use
Question: where is the quantity, and how fast does it move between pools? Ignoring compartments leads to expecting a litre of crystalloid to expand plasma by a litre, when it distributes across the whole extracellular space within an hour or so, leaving roughly a quarter intravascular in health [S1, moderate].

## 13. Intervention and pharmacological evidence
Blood products and colloids are chosen partly because they stay in the plasma compartment longer than crystalloid [Evidence: mechanistic] [S1, high]; balanced crystalloid versus saline choices rest on compartmental chloride and acid-base effects [Evidence: RCT] [S5, high].

## 14. Non-biological realization
A memory tier, cache, buffer or database shard modelled as a single pool with transfer rates between tiers; a reservoir in a water network. Mapping kind: structural (same balance mathematics); TM0. [authoring judgment]

## 15. Mathematical representation
A compartment i has amount A_i(t), volume V_i, concentration C_i = A_i/V_i, and balance dA_i/dt = Σ_j J_ji − Σ_j J_ij + S_i − E_i, with first-order fluxes J_ij = k_ij A_i. A compartmental model is a directed graph of compartments with flux edges; homogeneity requires mixing time τ_mix ≪ 1/k_ij [S4, high].

## 16. Parameters and ranges
- total body water, 70 kg adult | V_TBW | about 42 | L | [S1, high]
- extracellular fluid volume, 70 kg adult | V_ECF | about 14 | L | [S1, high]
- plasma volume, 70 kg adult | V_plasma | about 3 | L | [S1, high]
- noradrenaline one-compartment volume | Vd_NE | 8.8 | L | [S2, high]

## 17. Computational realization
A `Compartment` record `{id, quantity, unit, volume, boundary_ref, fluxes[], mixing_time, scale}` inside a compartmental model. RT04 (type and unit checker) enforces the balance in consistent units; RT05 (semantic validator) refuses a model whose fluxes do not close the balance and flags compartments whose mixing time is not short relative to the model step (A39); RT07 (reasoning engine) integrates the balance equations. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Compartment amounts are state variables in Z_t, so compartments feed P005 ReserveAdequate (blood volume as a reserve compartment) and P001 Viable indirectly. [authoring judgment]

## 19. Executable check
`declare_compartment(quantity, boundary, fluxes)` refuses a compartment without an accounted quantity or boundary, refuses a model whose fluxes do not sum to the declared net change within tolerance, and refuses a compartment whose declared mixing time exceeds the exchange time.

## 20. Falsifier
If concentrations sampled from different sites within a declared compartment differed materially at the model's time scale, the homogeneity assumption would fail and the region would need to be split.

## 21. Competency questions
- Which compartment holds the quantity, and what fluxes move it?
- Is the region mixed fast enough to treat as one compartment at this time scale?
- Does the balance close across the declared compartments?

## 22. Axiom bindings
- A01 Contextualized identity: a compartment exists only within a declared boundary and purpose.
- A37 Multi-scale consistency: compartment-level values are not projected to cells or tissues without a model.
- A39 Model-error allowance: the well-mixed assumption is a model and its inadequacy must be representable.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; body fluid compartments and capillary fluid exchange chapters (chapter/page to confirm).
- S2: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S3: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S5: Semler MW et al., 2018, Balanced crystalloids versus saline in critically ill adults, New England Journal of Medicine 378(9):829 to 839.

## 24. Known gaps and limitations
Release finding: parent Subsystem implies a physical part, but PK compartments (central, peripheral) are often non-anatomical abstractions; a profile must say whether a compartment is anatomical or model-only. The claim of about a quarter of crystalloid remaining intravascular is a textbook approximation, graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
