---
id: BCSO:0740
label: Symbiotic relation
module: M24
parent: BCSO:0007
constraints: A01, A02, A48
predicates: none
links:
  - BCSOR:025 BCSO:0354 | a parasitic relation contributes to resource hijacking of the host
  - BCSOR:111 BCSO:0758 | inhibits: mutualistic residents provide colonization resistance against infection
  - BCSOR:097 BCSO:0734 | the relation couples host and symbiont metabolism (fibre fermentation to short-chain fatty acids)
  - BCSOR:117 BCSO:0226 | has quality: persistence is a defining quality of the association
---
# BCSO:0740 Symbiotic relation

## 1. Identity
ID BCSO:0740, label Symbiotic relation, module M24 Biological Organization & Function, parent BCSO:0007 Connection (RC-3.0 draft addition, Tier 2).
Definition: "A persistent association between distinct systems in which each affects the other's function or fitness, classed as mutualistic, commensal or parasitic."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A relational entity between two systems. Parent Connection BCSO:0007 fits. [authoring judgment]

## 3. Scope and distinctions
Instances: host and gut bacteria (mutualistic for fibre fermentation), skin commensals, intestinal helminths (parasitic), the ancestral endosymbiosis that produced mitochondria.
- Resident community BCSO:0737: the population; this class is the relation.
- Infection BCSO:0758: a pathological process of invasion; a parasitic relation can be chronic without acute infection.
- Interaction BCSO:0146: mutually modified effects of interventions; this class relates systems.
- Coupling BCSO:0279: any dependency affecting dynamics; symbiosis is a persistent, fitness-affecting coupling between distinct living systems.

## 4. Necessary conditions
- Two distinct systems.
- Persistence of the association.
- Effect on at least one partner's function or fitness, classified by sign. Remove persistence and it is an encounter.

## 5. Required attributes
- `partner_a`, `partner_b`, `class` (mutualistic, commensal, parasitic) with the context it holds in, `effects` on each partner.
- `duration`, `site`, `time` (A02).

## 6. Connections
- is_a BCSO:0007 Connection.
- contributes to (BCSOR:025) BCSO:0354 Resource hijacking: the parasitic case.
- inhibits (BCSOR:111) BCSO:0758 Infection: colonization resistance.
- coupled to (BCSOR:097) BCSO:0734 Metabolism: shared metabolic pathways.
- has quality (BCSOR:117) BCSO:0226 Persistence.

## 7. Domain profile bindings
Not a clinical coding target; ecological interaction ontologies exist in research, and clinical profiles code infections and parasitic diseases rather than the relation [authoring judgment].

## 8. Physiological exemplar
Colonic bacteria ferment dietary fibre to short-chain fatty acids, which supply a large share of colonocyte energy (butyrate), while the host supplies habitat and substrate: a mutualistic coupling of metabolism [S1, high]. Mitochondria derive from an ancestral bacterial endosymbiont and retain their own small genome, so oxygen use in shock runs on an ancient symbiosis [S2, high] [S3, high].

## 9. Failure and pathophysiology
Shift from mutualism or commensalism to parasitism when context changes: barrier injury in shock allows translocation, and antibiotic disruption allows C. difficile to expand [S1, high] [S4, high]. The reasoning error is treating the class as fixed: the same partner can be commensal in one context and harmful in another, so the classification must carry its context [authoring judgment] (A48).

## 10. Observables and measurement
The relation is inferred from effects on partners: host outcomes in germ-free versus colonized conditions, metabolite levels (short-chain fatty acids), infection markers [S1, moderate].

## 11. Temporal behaviour
From days (transient colonization) to lifetimes (resident flora) to evolutionary time (mitochondria) [S1, moderate] [S3, high].

## 12. Clinical reasoning use
Question: is this association helping or harming the host in the present context, and what would change it? It supports judgments about antibiotic disruption and about when a resident becomes a threat [S4, high].

## 13. Intervention and pharmacological evidence
Restoring a mutualistic community by faecal microbiota transplantation resolved recurrent C. difficile infection more often than vancomycin [Evidence: RCT] [S4, high].

## 14. Non-biological realization
Tool and plugin ecosystems and cooperating or exploiting agents: a plugin that adds value and depends on the host (mutualistic), a passive dependency (commensal), or a malicious extension that drains resources (parasitic) [authoring judgment]. Mapping kind: heuristic; TM0. The three-way classification maps cleanly. It breaks because software relationships can be inspected and revoked, while biological symbioses coevolve, and partners can become inseparable (mitochondria), which has no software counterpart beyond tight coupling.

## 15. Mathematical representation
Two coupled population or fitness equations: dx/dt = x·(r_x + α·y), dy/dt = y·(r_y + β·x); signs of (α, β) classify the relation: (+, +) mutualism, (+, 0) or (0, +) commensalism, (+, −) or (−, +) parasitism.

## 16. Parameters and ranges
- relation sign classification | sign_ab | (α, β) sign pair | dimensionless | [authoring judgment]

## 17. Computational realization
A `SymbioticRelation` `{partner_a, partner_b, class, context, effects, duration}`. RT05 (semantic validator) refuses a classification with no declared context (A48) and refuses carrying a "commensal" label across a declared change in barrier integrity or immune state without reassessment; RT11 (monitor) watches for the shift to harm. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names or reads a relation between distinct living systems, and none of the 18 has a conjunct this class supplies.

## 19. Executable check
`validate_symbiosis(s)` refuses an instance with fewer than two distinct systems, refuses one with no persistence evidence, and refuses a class with no context.

## 20. Falsifier
If separating the partners changed neither partner's function or fitness under any tested condition, the association would not be symbiotic in the sense of this class.

## 21. Competency questions
- Is this association helping or harming the host in the present context?
- What change in context would flip its class?
- Which shared processes couple the partners?

## 22. Axiom bindings
- A01 Contextualized identity: the relation is asserted for two named systems in a context.
- A02 State-time binding: the class can change over time.
- A48 Causal role contextuality: whether a partner is beneficial or harmful is relative to a declared context.

## 23. Source register
- S1: Lynch SV and Pedersen O, 2016, The human intestinal microbiome in health and disease, New England Journal of Medicine 375(24):2369 to 2379.
- S2: Sagan L, 1967, On the origin of mitosing cells, Journal of Theoretical Biology 14(3):225 to 274.
- S3: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; energy conversion: mitochondria chapter; edition and page to confirm.
- S4: van Nood E et al., 2013, Duodenal infusion of donor feces for recurrent Clostridium difficile, New England Journal of Medicine 368(5):407 to 415.

## 24. Known gaps and limitations
The fixed three-way classification in the definition hides context dependence: the record makes context a required attribute. The relation set has no way to state the two partners of a relation entity; the partners are attributes. Wished relation: "relates / relatum of" from a relational entity to its participants.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
