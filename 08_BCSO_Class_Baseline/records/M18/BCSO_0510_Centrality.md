---
id: BCSO:0510
label: Centrality
module: M18
parent: BCSO:0009
constraints: A31, A34, A53, A55
predicates: none
links:
  - BCSOR:103 BCSO:0003 | is about: the measure is predicated of a component, read as a node, or of a connection, read as an edge
  - BCSOR:102 BCSO:0058 | indicator of: a node of high centrality in a network with no alternative path is a bottleneck and a single point of failure
  - BCSOR:025 BCSO:0284 | contributes to: fragility, because targeted loss of high-centrality nodes degrades a network far faster than random loss
  - BCSOR:066 BCSO:0213 | has boundary condition: a centrality value holds only for the declared graph, its edge definition, its weighting and the measure chosen
  - BCSOR:025 BCSO:0139 | contributes to: ranking candidate intervention targets, which is the main reason the measure is computed in biology and in operations
  - BCSOR:018 BCSO:0283 | constrained by: network reserve, since centrality says nothing about whether an alternative route exists unless the measure accounts for it (A55)
---
# BCSO:0510 Centrality

## 1. Identity
ID BCSO:0510, label Centrality, module M18 Multiscale, Network & Regime Dynamics, release parent BCSO:0009 Topology, tier 3.
Release definition (RC-3.0 draft): "A network measure of the structural importance of a node or edge, such as degree, betweenness or eigenvector centrality."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a computed measure, a function from a graph and a node or edge to a number. Parent Topology BCSO:0009 fits in the sense that centrality is a property of the topology; strictly the instance is a derived quantity about an element of the topology, which field 24 records as a release finding. [authoring judgment]

## 3. Scope and distinctions
An instance names the graph, its node and edge definitions, whether edges are directed and weighted, the measure used, and the value with its rank. The measures are not interchangeable and answer different questions: degree counts immediate connections; betweenness counts shortest paths passing through the element and so measures brokerage; closeness measures mean distance to all others; eigenvector centrality and its variants measure connection to well-connected nodes [S2, high].
- Topology BCSO:0009: the parent, the structure itself.
- Bottleneck BCSO:0058: a role, held when a high-centrality element has no alternative. High betweenness is evidence for the role; it does not constitute it.
- Network reserve BCSO:0283: whether a route remains when an element is lost. A05 and A55 together are why a centrality rank is not a reserve claim.
- Modularity BCSO:0507 and Network motif BCSO:0512: other topological constructs; a motif is a local pattern of connection and centrality is a per-element measure, and the two can disagree about what matters.
- Fragility BCSO:0284 and Redundancy BCSO:0281: system qualities to which centrality contributes evidence.
- Coupling BCSO:0279: a dependency between components; centrality is computed over a graph of such couplings and inherits every arbitrary choice made in drawing it.
- Hierarchy level BCSO:0010 and Scale BCSO:0276: a centrality computed at one scale, over cells, does not transfer to another, over organs (A53).

## 4. Necessary conditions
- A declared graph: what counts as a node, what counts as an edge, whether edges are directed, and how they are weighted (remove this and the number is uninterpretable).
- A named measure with its definition, since the measures rank elements differently.
- A computed value for an element, normally reported with its rank or with a null comparison, because raw values are not comparable across graphs.
- A declared scale and boundary, since the graph is a model of a system at a level (A53).

## 5. Required attributes
- `graph_ref` with node and edge definitions, `directed` and `weighted` flags, `measure` with its exact definition and normalization, `element_ref`, `value`, `rank`, `null_model` used for comparison, `scale` (A53), `provenance` of the graph (how it was constructed and from what evidence).

## 6. Connections
- is_a BCSO:0009 Topology (frozen parent, M01).
- is about (BCSOR:103) BCSO:0003 Component: the measure is predicated of a node, which in a system graph is a component, or of an edge, which is a connection.
- indicator of (BCSOR:102) BCSO:0058 Bottleneck: high centrality with no alternative path is the evidence for the bottleneck role.
- contributes to (BCSOR:025) BCSO:0284 Fragility: the difference between random and targeted removal is a centrality effect, demonstrated for heterogeneous networks.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the value depends on the graph definition, the weighting and the measure, and does not survive changing any of them.
- contributes to (BCSOR:025) BCSO:0139 Intervention target: high-centrality elements are candidate targets, which is why the measure is computed at all.
- constrained by (BCSOR:018) BCSO:0283 Network reserve: centrality counts structural position, not available alternative capacity, so a reserve claim needs more than a rank (A55).
- Incoming: Network motif BCSO:0512 and Modularity BCSO:0507 are the neighbouring topological constructs; Hazard BCSO:0288 and Common-cause failure BCSO:0092 are where a high-centrality element's loss becomes a safety matter.

## 7. Domain profile bindings
Not warranted: a graph measure has no terminology code; a profile declares the graph construction and the measure definition as part of its model layer, and the elements it ranks carry whatever codes their own classes provide.

## 8. Physiological exemplar
Protein interaction networks gave the measure its best-known biological result: in the yeast interactome, the proteins encoded by essential genes are disproportionately the highly connected ones, so that connectivity and lethality are correlated, which is the empirical basis for treating hubs as high-leverage targets [S3, moderate]. The effect sits alongside the network-structural result that scale-free networks tolerate random node loss well and targeted removal of hubs badly, which is why identifying hubs matters for both attack and repair [S4, high]. In the circulatory exemplar the honest instance is anatomical rather than metaphorical: in a vascular tree the main arterial trunk has high betweenness for perfusion of everything downstream, which is why proximal control of a single vessel stops bleeding from a large territory, while a well-collateralized territory with distributed paths tolerates loss of one vessel; the clinical content of centrality here is exactly the collateral question, which is reserve and not rank [authoring judgment].

## 9. Failure and pathophysiology
Three failures. Measure substitution: degree is cheap and betweenness is expensive, so degree is often reported where brokerage was the question, and the two rank elements differently [S2, high]. Graph artefact: the value reflects how the graph was built, and interaction networks assembled from heterogeneous experiments carry a study bias toward well-studied nodes, so centrality can measure research attention rather than biology [S3, moderate] [authoring judgment]. Importance-by-rank: a high rank is taken as evidence that removing the element will disable the system, which conflates structural position with dynamic consequence; a hub with full redundancy around it can be removed harmlessly, and a peripheral node gating a unique function cannot (A05, A55) [S4, high] [authoring judgment]. The reasoning failure in clinical and operational use is targeting the hub because it is a hub, without asking what flows through it and whether anything else can carry that flow.

## 10. Observables and measurement
Computed from the adjacency structure: degree as a count or a weighted strength; betweenness as the fraction of shortest paths through an element; closeness as the inverse mean geodesic distance; eigenvector centrality as the leading eigenvector of the adjacency matrix, with PageRank and Katz as its damped variants [S2, high]. Values should be reported normalized and against a null model of comparable degree sequence, since in a graph of any heterogeneity some element is always the most central [authoring judgment].

## 11. Temporal behaviour
Centrality is a property of a graph at a time. Networks change, by rewiring, by load shifting and by failure, so a rank computed once can be wrong later, and in a failing system the ranks move fastest precisely when they matter most, as load redistributes onto surviving paths. Temporal network measures exist for this and are not interchangeable with a static rank computed on an aggregated graph [authoring judgment].

## 12. Clinical reasoning use
Question: which element of this network, if it failed or were targeted, would matter most, and why is it that one? The error from ignoring the class is treating every component as equally consequential, which makes prioritization impossible; the error from over-trusting it is ranking by connectivity and intervening on a hub whose function is covered elsewhere. The release row's why_needed, which names hubs, single points of failure and high-leverage intervention targets, holds with the reserve qualification in field 9 [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: centrality is an analytic measure rather than an intervention, and the evidence about its biological correlates sits in field 8 where it is cited with its grade.

## 14. Non-biological realization
Critical services and influential nodes in agent networks or neural graphs, as the release row's translation note has it: a dependency graph's high-betweenness service is where an outage propagates, and the same two cautions apply, that the graph is a model and that redundancy around a hub changes everything. This is a computational realization of the same formalism rather than an analogy, since the mathematics is identical and only the nodes differ [S1, high] [S2, high]. Mapping kind: mechanism-preserving; TM0 in this record, because no validation in the target domain is claimed here. [authoring judgment]

## 15. Mathematical representation
For a graph G = (V, E) with adjacency matrix A: degree centrality of node i is k_i = Σ_j A_ij; betweenness is C_B(i) = Σ_{s≠i≠t} σ_st(i)/σ_st, where σ_st is the number of shortest s-t paths and σ_st(i) the number passing through i; closeness is C_C(i) = (n − 1)/Σ_j d_ij for geodesic distances d_ij; eigenvector centrality solves Ax = λ_max·x with x the leading eigenvector, and PageRank is its damped, column-normalized variant [S2, high]. Edge betweenness is defined identically over edges. For weighted graphs the shortest path uses a declared cost, which is a modelling choice and not a property of the system (A34).

## 16. Parameters and ranges
- degree centrality of a node | k_i | sum over j of A_ij | count of edges | [S2, high]
- normalized betweenness centrality | C_B_norm | 0 to 1 | dimensionless | [S2, high]
- eigenvector centrality as the leading eigenvector of the adjacency matrix | x_eig | solves Ax = lambda_max x | dimensionless | [S2, high]
- degree exponent of a scale-free network, the regime in which targeted hub removal is most damaging | gamma | about 2 to 3 | dimensionless | [S4, high]

## 17. Computational realization
A `CentralityMeasure` computation over a `Graph` object: node and edge definitions, measure, normalization, null model, value and rank per element. RT03 (profile loader) carries the graph construction rules; RT04 (type and unit checker) refuses comparison of values computed with different measures or normalizations, or across different graphs (A43); RT05 (semantic validator) refuses a single-point-of-failure assertion derived from rank alone without a reserve or alternative-path check (A55); RT08 (planner) may rank candidate targets by centrality only when the graph's provenance and scale are declared (A53). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, and it bears on P005 ReserveAdequate only indirectly, through the topology and accessibility terms that predicate already requires.

## 19. Executable check
`centrality(graph, element, measure)` refuses a graph with undeclared node or edge semantics, refuses to compare values across measures or across graphs without normalization, refuses to return a "critical node" verdict without an alternative-path or capacity check, and refuses a rank computed on an aggregated graph when the input data are time-stamped and the question concerns a specific time.

## 20. Falsifier
If, in a network of heterogeneous degree, removal of the highest-centrality nodes degraded function no faster than removal of random nodes, the fragility link this record asserts would be wrong for that network. For the biological claim specifically, if essential genes were distributed independently of connectivity in interaction networks built without study bias, the hub-lethality correlation cited in field 8 would not hold.

## 21. Competency questions
- Which elements of this network are most structurally important, under which measure and which graph definition?
- Does a high-centrality element have an alternative path or spare capacity behind it?
- Would targeting it change the system's behaviour, or only its diagram?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the graph definition, weighting and measure are the declared limits of any centrality value.
- A34 Semantic determinacy: node and edge semantics, normalization and the measure's definition are typed so the value is reproducible.
- A53 Scale binding: a centrality computed at one organizational scale is not projected to another without an explicit rule.
- A55 Network reserve semantics: accessibility, routing and alternative paths are what turn a rank into a claim about consequence.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0510.
- S2: Freeman LC, 1978, Centrality in social networks: conceptual clarification, Social Networks 1(3):215 to 239.
- S3: Jeong H, Mason SP, Barabási AL and Oltvai ZN, 2001, Lethality and centrality in protein networks, Nature 411(6833):41 to 42.
- S4: Albert R, Jeong H and Barabási AL, 2000, Error and attack tolerance of complex networks, Nature 406(6794):378 to 382.

## 24. Known gaps and limitations
Release finding: the definition names three measures as examples without recording that they are not interchangeable and frequently disagree, which is the single most important thing a user of the class needs to know; field 3 and field 9 carry it. Release finding: the parent Topology BCSO:0009 makes centrality a kind of topology, whereas an instance is a derived numeric quantity about an element of a topology; Information content entity, or a measure class, would fit the instance better, and the current parent makes field 5's attributes read oddly against the parent's. Release finding: the release gives no way to say that a centrality value is computed on a graph at a time, although networks rewire and load redistributes during failure; the record carries the time index as provenance. Release finding: Centrality and Network reserve BCSO:0283 are the two halves of the question "does losing this matter", and nothing in the release connects them; BCSOR:018 constrained by is used here as the nearest fit. The hub-lethality result is graded moderate because interaction-network construction carries a study bias the original analysis could not fully exclude.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
