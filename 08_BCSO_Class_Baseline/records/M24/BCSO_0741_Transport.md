---
id: BCSO:0741
label: Transport
module: M24
parent: BCSO:0014
constraints: A02, A37, A43, A53
predicates: none
links:
  - BCSOR:018 BCSO:0302 | transport across an interface is constrained by the interface's selectivity
  - BCSOR:007 BCSO:0853 | transport is characterized by its flux, the amount moved per unit time and area
  - BCSOR:027 BCSO:0862 | the magnitude of passive transport is moderated by the driving force (concentration, electrochemical or pressure gradient)
  - BCSOR:001 BCSO:0594 | part of: drug distribution is composed of transport steps (convection in blood, diffusion and carrier transport across barriers)
  - BCSOR:001 BCSO:0722 | part of: delivery in supply–demand matching is a transport process adjusted to local demand
---
# BCSO:0741 Transport

## 1. Identity
ID BCSO:0741, label Transport, module M24 Biological Organization & Function, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 2).
Definition: "A process moving matter, energy or information between locations or across an interface, by passive or active means."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process with a source, a destination or interface, a transported quantity and a rate. Parent Process BCSO:0014 fits. [authoring judgment]

## 3. Scope and distinctions
Instances: convective oxygen transport by blood flow, diffusion of oxygen across the alveolar membrane, carrier-mediated glucose uptake, ion channel conduction, axonal transport, renal tubular secretion of drugs.
- Active transport BCSO:0723 (child): moves a quantity against its gradient at an energy or resource cost. Passive transport (diffusion, channels, facilitated carriers, convection driven by an upstream pump) moves it down a gradient.
- Flux BCSO:0853: the rate quantity a transport process has, not the process.
- Distribution BCSO:0594: the pharmacokinetic whole (where an administered agent goes); transport is the step-level process it is built from.
- Signalling process BCSO:0638 and Communication channel BCSO:0858: information transport whose content matters to a receiver; this class covers the movement, not the meaning.
- Transmission BCSO:0804: spread of an agent or condition between hosts in a population, a different scale (A53).

## 4. Necessary conditions
- A transported quantity with a declared kind and unit.
- Two locations or an interface between them.
- A net movement over a declared interval. Remove it and there is exchange at equilibrium, not transport.

## 5. Required attributes
- `quantity_kind` and unit, `source`, `destination` or `interface_ref`, `mode` (passive or active; diffusive, convective or carrier-mediated).
- `flux` with unit, `driving_force`, `capacity` where carrier-mediated, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process.
- constrained by (BCSOR:018) BCSO:0302 Interface selectivity: what crosses a membrane or barrier is limited by its selectivity.
- has state variable (BCSOR:007) BCSO:0853 Flux: transport is described by its flux.
- moderated by (BCSOR:027) BCSO:0862 Driving force: passive flux scales with the gradient (Fick, Ohm, Poiseuille forms).
- part of (BCSOR:001) BCSO:0594 Distribution: drug distribution decomposes into transport steps.
- part of (BCSOR:001) BCSO:0722 Supply–demand matching: the delivery limb of matching is convective transport adjusted by local conductance.

## 7. Domain profile bindings
Gene Ontology carries transport process terms (by substance and membrane), and transporter proteins are catalogued in UniProt and the IUPHAR/BPS Guide to Pharmacology; a molecular profile binds those, identifiers to confirm against the current release [S4, moderate].

## 8. Physiological exemplar
Oxygen transport in haemorrhage: delivery DO2 = cardiac output × arterial oxygen content, about 1000 mL/min at rest, of which about 98 percent is carried bound to haemoglobin [S1, high]. Haemorrhage reduces both terms of the convective step (flow and haemoglobin after dilution), while the diffusive step from capillary to mitochondrion depends on the partial-pressure gradient and diffusion distance, which tissue oedema lengthens [S1, high].

## 9. Failure and pathophysiology
Transport fails by loss of driving force (low perfusion pressure), loss of carrier (anaemia, transporter deficiency), lengthened path or reduced area (pulmonary oedema, fibrosis), or interface dysfunction (capillary leak) [S1, high]. The reasoning error is treating a source concentration as delivered: a normal arterial oxygen saturation says nothing about convective delivery when flow or haemoglobin is low [S1, high].

## 10. Observables and measurement
Flux is usually inferred: cardiac output (L/min) by thermodilution or echocardiography, arterial oxygen content from haemoglobin (g/dL) and saturation, diffusing capacity for carbon monoxide (mL/min/mmHg), tracer clearance [S1, high]. Measured concentrations at source and destination plus a model give a flux estimate, not a direct observation (A03 applies). [authoring judgment]

## 11. Temporal behaviour
Diffusion over a cell width takes milliseconds; convective circulation of the blood volume takes about one minute at rest; axonal transport moves cargo at millimetres to hundreds of millimetres per day [S2, moderate] [S1, high].

## 12. Clinical reasoning use
Question: which step limits delivery of this quantity to its destination: driving force, carrier, path or interface? Ignoring the class merges a source value with a delivered value, the error behind treating oxygen saturation as oxygen delivery [authoring judgment].

## 13. Intervention and pharmacological evidence
Transfusion in haemorrhagic shock restores carrier capacity for oxygen transport [Evidence: guideline] [S3, high]. Transporter-mediated drug handling (P-glycoprotein efflux, OATP and OCT uptake) determines exposure and drug interactions, which regulators require developers to test [Evidence: guideline] [S5, high].

## 14. Non-biological realization
Data movement between memory tiers, over networks or between services: a transfer with a source, destination, bandwidth (capacity), latency and a driving demand [authoring judgment]. Mapping kind: functional; TM0. The analogy holds for capacity limits and bottleneck reasoning; it breaks where biological passive transport needs no scheduler (it runs down a physical gradient), and copying data leaves the source intact, while moving matter depletes it.

## 15. Mathematical representation
Flux J = −D·dC/dx for diffusion (Fick), J = Q·C for convection, and J = J_max·C/(K_m + C) for saturable carrier transport; across an interface, J = P·A·ΔC with permeability P and area A. Conservation links source and destination: dN_dest/dt = J·A − losses.

## 16. Parameters and ranges
- resting whole-body oxygen delivery, 70 kg adult | DO2 | about 1000 | mL/min | [S1, high]
- fraction of arterial oxygen carried bound to haemoglobin | f_HbO2 | about 0.97 to 0.98 | dimensionless | [S1, high]
- fast axonal transport velocity | v_axon_fast | about 200 to 400 | mm/day | [S2, moderate]
- carrier transport form | J | J_max·C/(K_m + C) | amount per time | [S1, high]

## 17. Computational realization
A `TransportProcess` record `{quantity_kind, unit, source, destination, interface, mode, flux, driving_force, capacity, interval}`. RT04 (type and unit checker) refuses a flux whose unit does not match the quantity kind and refuses adding fluxes across incompatible units (A43); RT05 (semantic validator) refuses inferring delivered amount from source concentration alone; RT11 (monitor) tracks the limiting step. [authoring judgment]

## 18. Predicate roles
No predicate names Transport in its source basis. Delivery of critical resources feeds the CriticalResourcesAboveFloor conjunct of P001 Viable [S6, high]. [authoring judgment]

## 19. Executable check
`validate_transport(t)` refuses an instance with no declared quantity kind or unit, refuses a passive transport whose declared flux runs against its gradient, refuses a carrier-mediated flux above declared J_max, and refuses a delivered-amount claim derived only from a source concentration.

## 20. Falsifier
If a quantity were shown to accumulate at a destination at a rate that no measured gradient, carrier or convective flow could account for, the transport model of that case (and its decomposition into the listed modes) would be wrong.

## 21. Competency questions
- Which step limits delivery of this quantity?
- Is the movement passive (down a gradient) or active (against it)?
- Does a source value establish a delivered value here?

## 22. Axiom bindings
- A02 State-time binding: flux is defined over a declared interval.
- A37 Multi-scale consistency: whole-body delivery is not projected to a tissue without a distribution model.
- A43 Unit compatibility: fluxes and concentrations are compared only in compatible units.
- A53 Scale binding: molecular, cellular and organ transport claims declare their scale.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; membrane transport, capillary exchange and respiratory gas transport chapters; edition and page to confirm.
- S2: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; membrane transport and cytoskeleton chapters; edition and page to confirm.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition; shock chapter; edition and page to confirm.
- S4: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.
- S5: International Transporter Consortium (Giacomini KM et al.), 2010, Membrane transporters in drug development, Nature Reviews Drug Discovery 9(3):215 to 236.
- S6: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P001.

## 24. Known gaps and limitations
The definition spans matter, energy and information; information transport overlaps Communication channel BCSO:0858 and Signalling process BCSO:0638, and the record treats only the movement, not the content. No relation says what is transported: the quantity is carried as an attribute, not a link. Wished relation: "transports / transported by" from a process to a quantity kind or resource.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
