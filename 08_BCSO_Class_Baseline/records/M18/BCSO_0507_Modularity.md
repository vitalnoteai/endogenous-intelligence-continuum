---
id: BCSO:0507
label: Modularity
module: M18
parent: BCSO:0280
constraints: A31, A37, A54, A55
predicates: none
links:
  - BCSOR:117 BCSO:0009 | quality of: modularity is a quality of the network topology, not of any single element
  - BCSOR:101 BCSO:0278 | derived from: a modularity value is computed against a partition, which is a decomposition rule
  - BCSOR:025 BCSO:0296 | contributes to: sparse between-module connection is what lets a failure be contained
  - BCSOR:111 BCSO:0091 | inhibits: few inter-module paths impede the spread of a cascade
  - BCSOR:043 BCSO:0279 | interacts with: modularity is a statement about how coupling is distributed, so the two cannot be set independently
  - BCSOR:025 BCSO:0045 | contributes to: modules can be changed or replaced with limited effect elsewhere, which is the evolvability argument
---
# BCSO:0507 Modularity

## 1. Identity
ID BCSO:0507, label Modularity, module M18 Multiscale, Network & Regime Dynamics, release parent BCSO:0280 Emergent property, tier 2.
Release definition (RC-3.0 draft): "The degree to which a network is partitioned into densely connected modules with sparse connections between them."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality of a network, and through the parent an emergent property: it is defined over the whole edge set and has no meaning for a single node or edge. It is also partition-relative, since a modularity value is always a value for a particular division of the network into modules, which makes the declared partition part of the claim rather than an implementation detail. [authoring judgment]

## 3. Scope and distinctions
An instance names the network (nodes, edges, weights, directedness), the partition, the modularity measure used, its value, and a null model against which it is judged. Instances: community structure in metabolic and protein interaction networks; functional brain networks; contact networks in epidemiology; the compartmental organization of physiological control.
- Emergent property BCSO:0280: the parent; modularity cannot be read off any part.
- Coupling BCSO:0279: the strength of interaction between two elements. Modularity is a statement about how coupling is distributed over the whole network, so it is an aggregate of couplings and not an alternative to them.
- Redundancy BCSO:0281 and Degeneracy BCSO:0282: about having alternatives for a function. Modularity is about where the connections are, and a network can be highly modular with no redundancy inside a module, which is the separating test.
- Hierarchy level BCSO:0010 and Decomposition rule BCSO:0278: the analytic structure imposed on a system. A decomposition rule that follows the modular structure is better supported than one that cuts across it, and that is the main practical use of measuring modularity.
- Containment BCSO:0296 (M19): the safety consequence. Modularity enables containment; it does not constitute it, since containment also requires that the inter-module links be controllable.
- Functional unit BCSO:0505: repeated units performing the same function, which is a different structure; units are typically weakly coupled to each other, modules are internally dense.

## 4. Necessary conditions
- A network with a declared node set, edge set and edge semantics: without edges the term is metaphorical.
- A partition into modules, declared or found by a named algorithm.
- Higher within-module than between-module connection density, assessed against a null model, since any network can be partitioned and every partition has some value (A54 requires the aggregation and comparison basis to be transparent).
- A declared scale, because a network that is modular at one level of aggregation can be homogeneous at another (A37).

## 5. Required attributes
- `network_ref` with node and edge definitions, `directed` and `weighted` flags, `partition` with method, `measure` (for example Newman modularity Q), `value` with the null model used, `resolution_parameter` where applicable, `inter_module_edges[]`, `scale` (A37), `time` where the network changes.

## 6. Connections
- is_a BCSO:0280 Emergent property (release parent).
- quality of (BCSOR:117) BCSO:0009 Topology: modularity inheres in the arrangement of connections.
- derived from (BCSOR:101) BCSO:0278 Decomposition rule: the value depends on the partition, so the rule that produced the partition is part of the provenance.
- contributes to (BCSOR:025) BCSO:0296 Containment: the sparse interfaces are what a containment strategy acts on.
- inhibits (BCSOR:111) BCSO:0091 Cascade: few paths between modules impede propagation, under the spreading model declared in field 15.
- interacts with (BCSOR:043) BCSO:0279 Coupling: modularity and coupling strength are not independent, so a claim about one constrains the other.
- contributes to (BCSOR:025) BCSO:0045 Adaptability: a module can be modified with limited consequence elsewhere, which is the evolvability argument and is weaker evidentially than the containment one.
- Incoming: Fragility BCSO:0284 and Network reserve BCSO:0283 read this class; Functional unit BCSO:0505 is the repeated-unit structure it is most often confused with.

## 7. Domain profile bindings
Not warranted: modularity is a graph-theoretic quantity with no clinical terminology code; the networks it is computed on come from domain data whose elements carry their own codes.

## 8. Physiological exemplar
Metabolic and protein interaction networks show statistically significant community structure, with groups of reactions or proteins that interact densely within functional pathways and sparsely across them, and the communities found by partitioning correspond with annotated functional groupings [S1, high] [S2, moderate]. Functional brain networks are modular, with modules corresponding to recognized systems (visual, somatomotor, default mode), and reduced modularity is reported in ageing and in several disease states, although the measurement is sensitive to preprocessing and to the parcellation used [S3, moderate]. In infection control, modular contact structure is the formal basis of cohorting: a ward divided into groups with few contacts between them limits the size of an outbreak, and the quantity that matters is the number and weight of between-module contacts [S4, moderate]. In the haemorrhage case the application is to the clinical system rather than to the patient: a trauma team is organized into modules with defined interfaces (airway, circulation, imaging, blood bank), and failures propagate through the interfaces, which is where handoff rules sit [authoring judgment].

## 9. Failure and pathophysiology
Three failures. Loss of modularity: inter-module links proliferate and a local failure spreads, which is the network reading of multiple organ dysfunction, where inflammatory signalling couples subsystems that are ordinarily separated. Excess modularity: too few inter-module links and the modules cannot coordinate, which is the clinical-system failure of siloed teams. Measurement failure: the resolution limit of Newman modularity means that modules smaller than a scale set by the total number of edges cannot be detected, and the maximum of Q will merge them, so a reported partition can be an artefact of the algorithm rather than a property of the network [S5, high]. The reasoning failure is to treat a high Q as good: Q is partition-relative and null-model-relative, and random graphs have non-zero maximum Q, so a value without a null comparison says nothing [S5, high].

## 10. Observables and measurement
Newman modularity Q is the standard measure: the fraction of edges within modules minus the fraction expected in a degree-preserving random graph with the same partition, with values from below zero to near 1 and empirical networks commonly between about 0.3 and 0.7 [S1, high] [S6, high]. Alternatives include the map equation and stochastic block models, which do not share Q's resolution limit in the same form. The reported value must come with the partition method, the resolution parameter, the null model and, because most partitioning algorithms are stochastic and degenerate, the stability of the partition across runs [S5, high].

## 11. Temporal behaviour
Modularity is a property of a network snapshot. Biological networks are modular on the time scale over which their edges are stable, which for metabolic networks is long and for functional brain networks is seconds to minutes, so a brain-network modularity value is a statement about a window and changes with task and state [S3, moderate]. Contact networks change daily. Any instance must declare the window over which the edges were aggregated, since aggregating a dynamic network over a long window destroys modular structure by accumulating rare inter-module contacts.

## 12. Clinical reasoning use
Question: will a failure here stay here, and which connections would carry it elsewhere? The error from ignoring the class is managing a local problem without looking at the interfaces through which it propagates; the error from over-applying it is treating a computed partition as a real structure when the algorithm, resolution and window chose it [S5, high] [S4, moderate].

## 13. Intervention and pharmacological evidence
Interventions act on the inter-module links rather than on modularity as a quantity. Cohorting and isolation in infection control reduce transmission by cutting between-group contacts, and the evidence base is observational and modelling work rather than randomized trials [Evidence: observational] [S4, moderate]. Network-informed vaccination and contact-tracing strategies that target bridging individuals outperform uniform strategies in models [Evidence: mechanistic] [S6, high]. No pharmacological intervention acts on this class, and claims that a drug "restores network modularity" in neuroimaging studies should be read as changes in a derived statistic, not as a mechanism [Evidence: observational] [S3, moderate].

## 14. Non-biological realization
Modular software architectures, mixture-of-experts models and microservices: dense interaction inside a bounded context and a narrow declared interface across it, with the explicit aim that a failure or a change stay local. The engineering case adds something the biological case lacks, which is that the interfaces are declared rather than discovered, so modularity can be enforced rather than measured. Mapping kind: identity or reuse for the graph-theoretic object, with the declared-versus-discovered interface difference stated; TM0. [authoring judgment]

## 15. Mathematical representation
For an undirected network with adjacency matrix A, total edge weight m, node degrees k_i and a partition assigning node i to community c_i, Newman modularity is
Q = (1 / (2m)) * sum over i, j of [A_ij - k_i * k_j / (2m)] * delta(c_i, c_j),
the within-community edge weight minus its expectation under a degree-preserving null model [S6, high]. Q ranges from below 0 to below 1, and its maximum over partitions is non-zero even for random graphs, which is why a null distribution is required. The resolution limit follows from the null term: communities whose internal edge count is below about the square root of 2m cannot be resolved by maximizing Q and will be merged [S5, high], which the resolution-parameter generalization Q_gamma addresses by scaling the null term.
For the containment claim, take a susceptible-infected spreading process with within-module transmission rate beta_in and between-module rate beta_out over n_bridge bridging edges. The expected number of secondary modules infected from one infected module is approximately beta_out * n_bridge * tau, where tau is the infectious period, so containment is a statement about that product and not about Q: a high-Q network with a single high-traffic bridge is not contained. That distinction is the reason field 6 reads the Containment link as "contributes to" rather than as "causes".

## 16. Parameters and ranges
- Newman modularity of empirical networks with meaningful community structure | Q | commonly about 0.3 to 0.7 | dimensionless | [S6, high]
- maximum Q of a comparable random graph | Q_null | non-zero and must be computed as the comparison baseline | dimensionless | [S5, high]
- resolution limit of Q maximization | m_res | communities with internal edge weight below about the square root of twice the total edge weight are not resolved | edges | [S5, high]
- expected number of secondary modules infected from one | R_module | beta_out multiplied by the number of bridging edges multiplied by the infectious period | dimensionless | [authoring judgment]

## 17. Computational realization
A `Modularity` record `{network_ref, directed, weighted, partition with method and seed, measure, value, null_distribution, resolution_parameter, window, inter_module_edges}`. RT05 (semantic validator) refuses a modularity value reported without a partition method and a null comparison, and refuses to compare values computed with different resolutions or windows; RT07 (reasoning engine) uses the inter-module edge list rather than the scalar Q when reasoning about containment; RT11 (monitor) tracks inter-module traffic, which is the actionable quantity, rather than the aggregate score. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It qualifies P005 ReserveAdequate through A55, since reserve held in another module is only accessible if an inter-module path exists, and it informs the containment element of any safety case read by P001 Viable in a profile that declares containment a hard invariant. [authoring judgment]

## 19. Executable check
`validate_modularity(record)` refuses a value with no declared partition method, refuses one with no null-model comparison, since a bare Q is uninterpretable, refuses to compare values across different resolutions, windows or parcellations, and refuses a containment claim supported by Q alone when the bridging-edge weights are available. It returns UNKNOWN when the partition is unstable across algorithm runs.

## 20. Falsifier
If, with the declared partition, the within-module connection density were no greater than the null expectation, the network is not modular under that partition. If a failure introduced inside one module propagated to others at a rate indistinguishable from a non-modular control network with the same degree distribution, the containment claim attached to the modularity value is wrong.

## 21. Competency questions
- Is this network modular against a null model, and under which partition?
- Which connections bridge the modules, and what traffic do they carry?
- Would a failure introduced in this module stay inside it?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the partition, resolution, window and null model are the declared conditions under which the value holds.
- A37 Multi-scale consistency: modularity at one level of node aggregation is not projected to another.
- A54 Aggregation transparency: Q is an aggregate over all edges against an explicit null, and both the aggregation and the comparison must be visible.
- A55 Network reserve semantics: reserve in a neighbouring module counts only when a path exists and can carry the load, which modularity by itself does not guarantee.

## 23. Source register
- S1: Newman MEJ, 2006, Modularity and community structure in networks, Proceedings of the National Academy of Sciences USA 103(23):8577 to 8582.
- S2: Ravasz E, Somera AL, Mongru DA, Oltvai ZN and Barabasi AL, 2002, Hierarchical organization of modularity in metabolic networks, Science 297(5586):1551 to 1555.
- S3: Sporns O and Betzel RF, 2016, Modular brain networks, Annual Review of Psychology 67:613 to 640.
- S4: Siegel JD, Rhinehart E, Jackson M and Chiarello L for the Healthcare Infection Control Practices Advisory Committee, 2007, Guideline for isolation precautions: preventing transmission of infectious agents in healthcare settings, US Centers for Disease Control and Prevention; cohorting and transmission-based precautions; page to confirm.
- S5: Fortunato S and Barthelemy M, 2007, Resolution limit in community detection, Proceedings of the National Academy of Sciences USA 104(1):36 to 41.
- S6: Newman MEJ and Girvan M, 2004, Finding and evaluating community structure in networks, Physical Review E 69(2):026113.

## 24. Known gaps and limitations
Release finding: the definition describes a structural property as if it were absolute, but every modularity value is relative to a partition, a null model and a resolution, and a network can be maximally modular under one partition and not under another; the record carries those as required attributes and as refusal conditions, and the definition should be amended to say "relative to a declared partition". The parent Emergent property BCSO:0280 is a good fit. The translation note in the release points at microservices and mixture-of-experts, where interfaces are declared rather than discovered, which is a different epistemic situation from measuring Q on a biological network, and field 14 states that difference rather than eliding it. Wanted relation: a "bridges / bridged by" relation to name the inter-module connections that actually matter for containment; BCSOR:025 contributes to and BCSOR:111 inhibits carry the consequence but not the bridging structure, which is where every intervention acts. Wanted link: to Safety case BCSO:0300 and to Rollback BCSO:0298 in M19, which would make the containment argument explicit; neither was linked because the honest relation runs from the safety case to this class, not from this class to it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
