---
id: BCSO:0595
label: Distribution barrier
module: M21
parent: BCSO:0006
constraints: A01, A37, A53
predicates: none
links:
  - BCSOR:117 BCSO:0302 | has quality: the barrier's interface selectivity sets which agents cross and at what rate
  - BCSOR:111 BCSO:0594 | inhibits: the barrier impedes distribution of agents into the protected compartment
  - BCSOR:026 BCSO:0723 | the barrier's restriction is partly mediated by active transport (efflux by P-glycoprotein)
  - BCSOR:027 BCSO:0759 | barrier permeability is moderated by the inflammatory response (meningeal inflammation raises penetration)
  - BCSOR:001 BCSO:0002 | part of: the barrier is a structural part of a subsystem (brain capillary endothelium of the central nervous system)
---
# BCSO:0595 Distribution barrier

## 1. Identity
ID BCSO:0595, label Distribution barrier, module M21 Pharmacokinetics & Exposure, parent BCSO:0006 Interface (RC-3.0 Tier 2 addition).
Definition: "Interface that selectively restricts passage of an agent between compartments by permeability or active efflux."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A relational entity: an interface between compartments, borne by a material structure (endothelium with tight junctions, placenta, testis barrier). Parent Interface (BCSO:0006) fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one barrier with its selectivity for a declared agent: the blood-brain barrier with respect to noradrenaline.
- Administration route BCSO:0587: the entry interface from outside; a distribution barrier is internal.
- Interface selectivity BCSO:0302: the quality of an interface; the barrier is the bearer.
- Barrier BCSO:0782 (M26): a contextual factor limiting participation and functioning, a homonym. Test: does it restrict passage of an agent between compartments?
- System boundary BCSO:0004: an analytic criterion, not a physical restricting interface.

## 4. Necessary conditions
- Two declared compartments it separates.
- Restriction of passage relative to free diffusion, by low permeability or active efflux, for at least one agent.
- Selectivity: some agents cross more than others.

## 5. Required attributes
- `compartments` (from, to), `structure` (tight-junction endothelium, syncytiotrophoblast), `mechanisms[]` (low passive permeability, efflux transporters), `agent_specific_permeability` (PS product or Kp,uu), `state_modifiers` (inflammation, age), `scale`.

## 6. Connections
- is_a BCSO:0006 Interface (parent).
- has quality (BCSOR:117) BCSO:0302 Interface selectivity.
- inhibits (BCSOR:111) BCSO:0594 Distribution.
- mediated by (BCSOR:026) BCSO:0723 Active transport: efflux pumps.
- moderated by (BCSOR:027) BCSO:0759 Inflammatory response.
- part of (BCSOR:001) BCSO:0002 Subsystem: the brain capillary endothelium of the central nervous system.

## 7. Domain profile bindings
In an UBERON anatomy profile the blood-brain barrier has its own anatomical term [S5, low]; other barriers are coded individually, and no class-level code exists.

## 8. Physiological exemplar
Catecholamines such as noradrenaline cross the blood-brain barrier poorly, so at pressor doses their effects are peripheral [S1, moderate]. P-glycoprotein in brain capillary endothelium actively effluxes many drugs; mice lacking mdr1a P-glycoprotein showed raised brain concentrations and toxicity of ivermectin [S2, moderate]. Penetration of penicillins into cerebrospinal fluid is low with intact meninges and increases with meningeal inflammation [S1, moderate].

## 9. Failure and pathophysiology
Barrier disruption (inflammation, sepsis-associated encephalopathy, trauma) admits agents that are normally excluded; efflux inhibition by another drug raises brain exposure; immature barriers in neonates are more permeable [S1, moderate] [authoring judgment]. The reasoning failure is assuming plasma exposure equals exposure behind a barrier. [authoring judgment]

## 10. Observables and measurement
Ratio of concentrations across the barrier (CSF to plasma, brain to plasma unbound ratio Kp,uu), permeability-surface area product, imaging (PET) in research [S3, moderate].

## 11. Temporal behaviour
Equilibration across a restrictive barrier lags plasma by minutes to hours depending on permeability [S3, moderate]; barrier permeability changes over hours to days with inflammation and its resolution [S1, moderate].

## 12. Clinical reasoning use
Question: will the agent reach the protected compartment where the target or toxicity lies? Ignoring it leads to failed therapy of CNS infection with poorly penetrating drugs and to unexpected CNS toxicity when the barrier is disrupted or efflux inhibited. [authoring judgment]

## 13. Intervention and pharmacological evidence
High-dose regimens and agents with good penetration are chosen for meningitis because of barrier restriction [Evidence: guideline] [S4, moderate]. Efflux transporter interactions are evaluated in drug development on transporter mechanism evidence [Evidence: mechanistic] [S2, moderate].

## 14. Non-biological realization
A sandbox, permission boundary or isolation layer between subsystems of an AI system: it restricts which inputs pass from the user context into a privileged tool or memory, by low permeability (filters) and active efflux (stripping content). Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Flux across the barrier J = PS·(C_u,1 − C_u,2) − CL_efflux·C_u,2 for passive permeability with active efflux from compartment 2. At steady state Kp,uu = C_u,2/C_u,1 = PS_in/(PS_out + CL_efflux): about 1 for passive diffusion, below 1 with net efflux. Equilibration time constant about V_2/(PS + CL_efflux). [S3, moderate] [authoring judgment]

## 16. Parameters and ranges
- permeability-surface area product | PS | agent- and barrier-specific | mL/min | [S3, moderate]
- unbound partition ratio across the barrier | Kp_uu | PS_in/(PS_out + CL_efflux) | dimensionless | [authoring judgment]
- active efflux clearance | CL_efflux | agent- and transporter-specific | mL/min | [S2, moderate]

## 17. Computational realization
A `BarrierInterface` linking two compartments in a disposition model: `{from, to, PS, efflux_transporters[], Kp_uu per agent, state_modifiers}`. RT07 (reasoning engine) computes behind-barrier exposure; RT05 (semantic validator) refuses a target-site exposure behind a declared barrier inferred from plasma alone (A37, A53) and flags efflux inhibitors on the medication list. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Behind-barrier exposure affects P018 MechanismMatched when the target lies behind a barrier. [authoring judgment]

## 19. Executable check
`barrier_exposure(agent, barrier, plasma_profile)` refuses a barrier without two declared compartments, refuses Kp,uu without an unbound-concentration basis, and refuses a behind-barrier exposure claim when no permeability or partition value is declared.

## 20. Falsifier
If CSF-to-plasma unbound concentration ratios for P-glycoprotein substrates were unchanged by efflux inhibition or knockout, active efflux would not contribute to that barrier's restriction, contradicting the definition's mechanism for those agents.

## 21. Competency questions
- Does this agent reach the protected compartment where its target is?
- Is the barrier disrupted in this patient (inflammation), changing penetration?
- Is another drug inhibiting efflux at the barrier?

## 22. Axiom bindings
- A01 Contextualized identity: a barrier is defined relative to the two compartments it separates.
- A37 Multi-scale consistency: plasma exposure is not projected behind a barrier without a model.
- A53 Scale binding: barrier permeability is a tissue-scale claim distinct from whole-body volume.

## 23. Source register
- S1: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; pharmacokinetics, adrenergic agonists and penicillin chapters (edition and page to confirm).
- S2: Schinkel AH, Smit JJ, van Tellingen O et al., 1994, Disruption of the mouse mdr1a P-glycoprotein gene leads to a deficiency in the blood-brain barrier and to increased sensitivity to drugs, Cell 77(4):491 to 502 (author list and pages to confirm).
- S3: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S4: Tunkel AR, Hartman BJ, Kaplan SL et al., 2004, Practice guidelines for the management of bacterial meningitis, Clinical Infectious Diseases 39(9):1267 to 1284 (pages to confirm).
- S5: UBERON multi-species anatomy ontology, blood-brain barrier term (identifier and release to confirm).

## 24. Known gaps and limitations
The homonym with Barrier BCSO:0782 (participation barrier in M26) needs a disambiguating label in the release. The part-of link to Subsystem BCSO:0002 is the nearest RC-2.2 anchor; Compartment BCSO:0301 is a closer target but a barrier lies between compartments, not inside one. Sources S2, S4 and S5 were cited from knowledge and not opened in this session; the UBERON identifier is deliberately not given. The shared shock exemplar touches this class only through noradrenaline's poor CNS penetration.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
