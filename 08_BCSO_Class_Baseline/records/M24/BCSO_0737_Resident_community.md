---
id: BCSO:0737
label: Resident community
module: M24
parent: Entity aggregate
constraints: A01, A37, A53
predicates: none
links:
  - BCSOR:118 BCSO:0001 | has member: the community's members are semi-autonomous systems (microbial cells of many species)
  - BCSOR:004 BCSO:0013 | has function: colonization resistance, fermentation of fibre, bile acid transformation, vitamin synthesis
  - BCSOR:003 BCSO:0740 | the community participates in symbiotic relations with its host
  - BCSOR:003 BCSO:0589 | the community participates in biotransformation of drugs (digoxin inactivation by Eggerthella lenta)
  - BCSOR:019 BCSO:0061 | the community is perturbed by antibiotic exposure and other perturbations
---
# BCSO:0737 Resident community

## 1. Identity
ID BCSO:0737, label Resident community, module M24 Biological Organization & Function, parent Entity aggregate (RC-3.0 draft addition, Tier 2).
Definition: "A population of heterogeneous semi-autonomous systems living within or on a host's boundary and contributing functions the host lacks."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An aggregate of systems, not itself a system with a single boundary. Parent Entity aggregate fits. [authoring judgment]

## 3. Scope and distinctions
Instances: the gut microbiota, skin and vaginal microbiota, oral flora.
- Symbiotic relation BCSO:0740: the relation between host and member; this class is the population.
- Population BCSO:0777: a population of a single kind in epidemiology; this class is heterogeneous and host-associated.
- Infection BCSO:0758 and Invasive replicator BCSO:0761: an organism causing harm by invasion; a resident member can become invasive (C. difficile overgrowth), which moves it out of this class's contributing role.
- Environment BCSO:0005: what lies outside the boundary; the community lives at the boundary, which makes it host-associated but not host.

## 4. Necessary conditions
- Multiple heterogeneous member systems.
- Residence within or on the host's boundary.
- Contribution of functions the host lacks. Remove contribution and the population is merely colonizing.

## 5. Required attributes
- `host_ref`, `site`, `composition` with method, `diversity` measure, `functions`.
- `perturbations` (antibiotics, diet), `scale` (A53), `time` (A02 via composition sampling time).

## 6. Connections
- is_a Entity aggregate.
- has member (BCSOR:118) BCSO:0001 System: each microbe is a system.
- has function (BCSOR:004) BCSO:0013 Function.
- participates in (BCSOR:003) BCSO:0740 Symbiotic relation.
- participates in (BCSOR:003) BCSO:0589 Biotransformation.
- perturbed by (BCSOR:019) BCSO:0061 Perturbation.

## 7. Domain profile bindings
NCBI Taxonomy identifies member taxa; 16S rRNA and shotgun metagenomic data follow MIxS reporting standards; identifiers to confirm against the current release [S2, moderate].

## 8. Physiological exemplar
Bacterial cells in the human body number about 3.8 × 10^13, roughly the same order as human cells, most in the colon [S3, high]. In a critically ill patient after haemorrhagic shock, gut hypoperfusion, broad-spectrum antibiotics and enteral starvation shift the community, which raises the risk of Clostridioides difficile infection [S4, high] [S1, moderate].

## 9. Failure and pathophysiology
Loss of diversity and colonization resistance after antibiotics, overgrowth of pathobionts, translocation across a damaged gut barrier [S1, high] [S4, high]. The reasoning error is treating the host as a closed system for drug handling: microbial metabolism changes exposure to some drugs (digoxin inactivation) [S5, high].

## 10. Observables and measurement
Stool sequencing (relative abundance, diversity indices), culture for specific organisms, C. difficile toxin testing; composition measures are relative, not absolute, unless a quantitative method is declared (A03 applies) [S2, high] [S4, high].

## 11. Temporal behaviour
Composition shifts within days of antibiotics; partial recovery over weeks to months, sometimes incomplete; the adult community is relatively stable without perturbation [S1, moderate].

## 12. Clinical reasoning use
Question: does the resident community contribute to this problem or to this drug's handling, and has it been disrupted? It explains recurrent C. difficile after antibiotics and some unexpected drug-exposure differences [S4, high] [S5, high].

## 13. Intervention and pharmacological evidence
Faecal microbiota transplantation resolved recurrent C. difficile infection in more patients than vancomycin in a randomized trial [Evidence: RCT] [S4, high]. Antibiotic stewardship limits community disruption [Evidence: guideline] [S1, moderate].

## 14. Non-biological realization
Third-party dependencies, plugins or sub-agents hosted inside a system that supply functions the host does not implement [authoring judgment]. Mapping kind: structural; TM0. The analogy holds for dependence on functions not in the host's own specification, for supply-chain risk (a dependency turning harmful) and for disruption by updates. It breaks because dependencies are chosen and pinned, while a microbial community assembles itself, evolves on its own, and cannot be fully enumerated.

## 15. Mathematical representation
Generalized Lotka-Volterra dynamics for member abundances x_i: dx_i/dt = x_i·(r_i + Σ_j a_ij·x_j) + u_i(t), with u_i perturbations (antibiotics); diversity H = −Σ p_i·ln(p_i) on relative abundances p_i.

## 16. Parameters and ranges
- bacterial cells in a reference adult human | N_bact | about 3.8 × 10^13 | cells | [S3, high]
- Shannon diversity form | H | −Σ p_i·ln(p_i) | nats | [S2, moderate]

## 17. Computational realization
A `ResidentCommunity` `{host, site, composition, method, diversity, functions, perturbations}` attached to the patient. RT05 (semantic validator) refuses comparing relative abundances across methods, and refuses closed-system drug exposure predictions for agents with declared microbial metabolism; RT11 (monitor) flags C. difficile risk after antibiotic exposure. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names or reads a host-associated community, and none of the 18 has a conjunct that takes this class as input.

## 19. Executable check
`validate_community(c)` refuses an instance with one member kind (that is a population), refuses relative-abundance comparisons across incompatible methods, and refuses listing a member as contributing when it is declared invasive.

## 20. Falsifier
If removing the community entirely (germ-free conditions) left every host function the record attributes to it unchanged, those functions would not be contributed by the community.

## 21. Competency questions
- Has the resident community been disrupted, and by what?
- Does it change this drug's exposure?
- Is a member now acting as an invader rather than a resident?

## 22. Axiom bindings
- A01 Contextualized identity: a community is asserted for a host and site.
- A37 Multi-scale consistency: member-level and community-level properties need an aggregation rule.
- A53 Scale binding: microbial cell, community and host claims are distinct.

## 23. Source register
- S1: Lynch SV and Pedersen O, 2016, The human intestinal microbiome in health and disease, New England Journal of Medicine 375(24):2369 to 2379.
- S2: Human Microbiome Project Consortium, 2012, Structure, function and diversity of the healthy human microbiome, Nature 486(7402):207 to 214.
- S3: Sender R, Fuchs S and Milo R, 2016, Revised estimates for the number of human and bacteria cells in the body, PLoS Biology 14(8):e1002533.
- S4: van Nood E et al., 2013, Duodenal infusion of donor feces for recurrent Clostridium difficile, New England Journal of Medicine 368(5):407 to 415.
- S5: Haiser HJ et al., 2013, Predicting and manipulating cardiac drug inactivation by the human gut bacterium Eggerthella lenta, Science 341(6143):295 to 298.

## 24. Known gaps and limitations
"Contributing functions the host lacks" makes membership depend on contribution, so a resident that contributes nothing or harms (a pathobiont) falls out of the class while still being resident; Symbiotic relation BCSO:0740 admits parasitic relations, so the two classes disagree on whether harmful residents belong. Wished relation: "resides at / site of residence" from a community to a host boundary or interface.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
