---
id: BCSO:0302
label: Interface selectivity
module: M01
parent: Quality
constraints: A01, A44, A53
predicates: none
links:
  - BCSOR:117 BCSO:0006 | quality of: selectivity inheres in an interface (membrane, capillary wall, blood-brain barrier, API gateway)
  - BCSOR:025 BCSO:0594 | selectivity of capillary and cell interfaces contributes to which agents distribute into which compartments
  - BCSOR:025 BCSO:0609 | selectivity of the interface in front of the target contributes to target-site exposure differing from plasma exposure
  - BCSOR:027 BCSO:0759 | moderated by: inflammation and capillary leak reduce selectivity (albumin crosses an inflamed endothelium)
---
# BCSO:0302 Interface selectivity

## 1. Identity
ID BCSO:0302, label Interface selectivity, module M01 Structure & Boundary, release parent Quality (upper level), tier 2.
Release definition (RC-3.0 draft): "A quality of an interface determining which entities or signals may cross and at what relative rate."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality inhering in an interface, relative to a declared set of crossing entities (solutes, cells, agents, messages). Parent Quality fits. It is a relational profile, not a single number: one interface has different permeabilities for different entities. [authoring judgment]

## 3. Scope and distinctions
An instance names the interface, the crossing entities and the relative rates or exclusion: "brain capillary endothelium: high permeability to small lipophilic molecules, low to polar molecules such as catecholamines, active efflux of P-glycoprotein substrates".
- Interface BCSO:0006: the bearer. Test: is it the structure or how discriminating the structure is?
- Distribution barrier BCSO:0595 (Tier 2): an interface that restricts agent passage; it bears this quality.
- Selectivity BCSO:0531 (Tier 1): an agent's preference among targets. Test: is the discrimination done by the interface (which agents pass) or by the agent (which targets it binds)?
- System boundary BCSO:0004: the declared analytic line of a system; selectivity is a physical or logical property of a real interface on or inside it.
- Barrier BCSO:0782 (Tier 2): an ICF contextual factor limiting functioning, a homonym.

## 4. Necessary conditions
- A named interface between two declared sides.
- At least two entity kinds whose crossing rates differ (if every entity crosses equally, there is no selectivity).
- A declared basis for the discrimination (size, charge, lipophilicity, carrier, efflux, schema).

## 5. Required attributes
- `interface_ref`, `entities[]` each with a permeability or crossing rate (unit, for example cm/s) or a reflection coefficient, `mechanism` (passive, carrier, efflux, filter rule), `state` or condition (intact, inflamed; A01), `procedure_ref` for how it was measured (A44), `scale` (molecular, tissue, system; A53).

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0006 Interface.
- contributes to (BCSOR:025) BCSO:0594 Distribution: the brain and fetal compartments receive less of a polar agent.
- contributes to (BCSOR:025) BCSO:0609 Target-site exposure.
- moderated by (BCSOR:027) BCSO:0759 Inflammatory response: inflammation lowers selectivity.
- Incoming: Distribution barrier BCSO:0595 and Administration route BCSO:0587 declare it as their quality.

## 7. Domain profile bindings
Not warranted: selectivity is a domain-neutral quality; terminologies code the anatomical interfaces (UBERON blood-brain barrier) but not their selectivity.

## 8. Physiological exemplar
The blood-brain barrier: tight junctions between brain capillary endothelial cells and efflux transporters such as P-glycoprotein exclude most polar and many large molecules [S1, high]; the large majority of small-molecule drugs do not cross it appreciably [S2, moderate]. Systemic capillaries are leaky to small solutes but largely retain plasma proteins, which is what sustains the oncotic gradient; in sepsis and after haemorrhage with resuscitation, glycocalyx damage lowers the reflection coefficient to albumin and fluid leaks into the interstitium [S3, moderate]. Intravenous noradrenaline acts on vascular receptors without needing to cross the blood-brain barrier, being a polar catecholamine [authoring judgment].

## 9. Failure and pathophysiology
Loss of selectivity: capillary leak in septic shock (oedema, hypovolaemia despite fluid), proteinuria when the glomerular filter loses selectivity, and blood-brain barrier disruption in meningitis, which raises antibiotic penetration and also lets toxins and cells in [S1, high] [S3, moderate]. Excess selectivity (high efflux) is a cause of drug failure at a protected site [S2, moderate].

## 10. Observables and measurement
Permeability coefficient P (cm/s) or permeability-surface area product PS; reflection coefficient σ (0 to 1) for each solute; brain-to-plasma or CSF-to-plasma concentration ratio for drugs; urinary albumin-to-creatinine ratio for the glomerulus [S1, high] [S3, moderate]. Each value is specific to the solute and the measurement method.

## 11. Temporal behaviour
Intact selectivity is stable over days; inflammation lowers it within hours, and recovery after resolution takes hours to days [authoring judgment].

## 12. Clinical reasoning use
Question: can this agent or substance get from where it is to where it must act? Ignoring selectivity leads to choosing an antibiotic that does not reach the CSF, to expecting colloid to stay intravascular in a leaky septic circulation, or to reading a normal plasma level as adequate exposure at a protected site [S2, moderate] [S3, moderate].

## 13. Intervention and pharmacological evidence
In bacterial meningitis, inflamed meninges allow higher CSF penetration of beta-lactams, and penetration falls as inflammation resolves, one reason high doses are used throughout [Evidence: mechanistic] [S1, moderate]. Drug design for central targets selects lipophilic, small molecules that are not efflux substrates [Evidence: mechanistic] [S2, moderate].

## 14. Non-biological realization
An API gateway or firewall: a schema and rule set decide which requests cross and at what rate limit, and a prompt or context filter decides which inputs reach a model [authoring judgment]. Mapping kind: functional (comparable role of discriminating passage); TM0, heuristic.

## 15. Mathematical representation
Selectivity of interface I is a map from entity kinds to crossing parameters, S_I : e → (P_e, σ_e). Revised Starling flux of water: J_v = L_p · A · [(P_c − P_i) − σ (π_c − π_i)], where σ = 1 means the interface excludes the solute and σ = 0 means it does not discriminate [S3, high]. Relative selectivity between entities a and b: P_a / P_b.

## 16. Parameters and ranges
- reflection coefficient of a solute | sigma | 0 to 1 | dimensionless | [S3, high]
- transcapillary water flux | J_v | L_p · A · [(P_c − P_i) − sigma (pi_c − pi_i)] | mL/min | [S3, high]
- permeability of an interface to an entity | P_e | entity- and interface-specific | cm/s | [authoring judgment]

## 17. Computational realization
A `Selectivity` profile attached to each `Interface` in the system graph: `{interface_ref, entries[{entity_ref, P, sigma, mechanism}], condition, procedure_ref, valid_from}`. RT03 (ontology and profile resolver) supplies the profile for the declared condition; RT07 (reasoning engine) uses it to propagate agent exposure between compartments; RT05 (semantic validator) refuses a target-site exposure claim inferred from plasma exposure across an interface with no declared selectivity. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Interface selectivity in its source basis; it feeds exposure reasoning upstream of P018 MechanismMatched rather than being an argument.

## 19. Executable check
`crossing_rate(interface, entity, condition)` returns the declared rate or UNKNOWN; it refuses a value measured for a different entity, refuses an intact-state profile when the interface is declared inflamed or damaged, and refuses σ outside 0 to 1.

## 20. Falsifier
If agent concentrations on the two sides of an interface equilibrated at the same rate for entities the profile declares to differ, the selectivity profile is wrong for that interface.

## 21. Competency questions
- Does this agent cross this interface, and how fast relative to others?
- Has the patient's condition changed the interface's selectivity?
- Is a plasma value a valid proxy for exposure behind this interface?

## 22. Axiom bindings
- A01 Contextualized identity: selectivity holds for an interface in a declared condition.
- A44 Procedure dependence: permeability values depend on the method and must keep it.
- A53 Scale binding: selectivity at a membrane does not equal selectivity of an organ.

## 23. Source register
- S1: Abbott NJ, Patabendige AAK, Dolman DEM, Yusof SR and Begley DJ, 2010, Structure and function of the blood-brain barrier, Neurobiology of Disease 37(1):13 to 25.
- S2: Pardridge WM, 2005, The blood-brain barrier: bottleneck in brain drug development, NeuroRx 2(1):3 to 14.
- S3: Woodcock TE and Woodcock TM, 2012, Revised Starling equation and the glycocalyx model of transvascular fluid exchange: an improved paradigm for prescribing intravenous fluid therapy, British Journal of Anaesthesia 108(3):384 to 394.

## 24. Known gaps and limitations
The meningitis penetration claim in field 13 is graded moderate on S1, which reviews barrier biology rather than antibiotic pharmacokinetics; a dedicated pharmacokinetic source is wanted. The release has no relation from a quality to the entity kinds it discriminates among, so the entity list is an attribute. Wished relation: "permeable to / restricts" (interface to agent).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
