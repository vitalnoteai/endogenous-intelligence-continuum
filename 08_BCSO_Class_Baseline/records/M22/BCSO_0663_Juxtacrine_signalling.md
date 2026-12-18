---
id: BCSO:0663
label: Juxtacrine signalling
module: M22
parent: BCSO:0638
constraints: A01, A34, A53
predicates: none
links:
  - BCSOR:041 BCSO:0007 | contact-dependent signalling requires a direct connection between the two receivers as its precondition
  - BCSOR:018 BCSO:0009 | which receivers can signal to each other is constrained by the topology of the tissue
  - BCSOR:111 BCSO:0728 | inhibits: lateral inhibition through Notch-Delta suppresses differentiation along the same route in the contacting neighbour
  - BCSOR:097 BCSO:0870 | gap-junction coupling of adjacent receivers produces synchronization of their activity
  - BCSOR:064 BCSO:0512 | maps to: contact-only messaging between topological neighbours corresponds to a network motif constraint on who can signal whom (heuristic)
  - BCSOR:044 BCSO:0647 | precedes: in the general account of range, contact-dependent signalling sits one step below diffusion-based paracrine signalling
---
# BCSO:0663 Juxtacrine signalling

## 1. Identity
ID BCSO:0663, label Juxtacrine signalling, module M22 Signalling & Neuromodulation, parent BCSO:0638 Signalling process (RC-3.0 draft addition, Tier 3).
Definition: "Contact-dependent signalling process in which messenger and receptor remain bound to adjacent receivers' surfaces or pass through direct junctions."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, a subclass of Signalling process, individuated by the requirement of physical contact between emitter and receiver. Parent fits; the differentia is zero diffusion distance. [authoring judgment]

## 3. Scope and distinctions
An instance requires two adjacent cells in contact and a messenger that is either membrane-anchored or passes through a direct junction: Delta on one cell binding Notch on its neighbour, antigen presentation at the immune synapse, ephrin-Eph signalling, and current or small molecules passing through connexin gap junctions between cardiac myocytes or between astrocytes.
- Paracrine signalling BCSO:0647: the messenger is released and diffuses over a short distance; a paracrine signal still reaches a non-contacting neighbour. Test: does physical separation of the two cells by a few micrometres abolish the signal? It does here.
- Autocrine signalling BCSO:0639: emitter and receiver are the same cell.
- Synaptic transmission BCSO:0656: close apposition, but the transmitter is released into a cleft and diffuses across it, so a chemical synapse is not juxtacrine; an electrical synapse (gap junction) is.
- Volume transmission BCSO:0659: the opposite extreme of range.
- Connection BCSO:0007 and Topology BCSO:0009: the structural facts this process depends on, not the process.

## 4. Necessary conditions
- Physical contact or a direct junction between emitter and receiver. Remove contact and the signal stops; this is the defining test.
- A membrane-anchored messenger with a membrane receptor, or a junctional channel through which the messenger passes.
- Two distinct receivers (the emitter is not the receiver).
- A declared tissue context and scale (A53): the class is asserted at the cell-to-cell scale.

## 5. Required attributes
- `emitter_ref`, `receiver_ref`, `contact_ref` (junction or apposition), `messenger_ref` with anchoring state (membrane-bound or junction-permeant).
- `topology` of the contacting set (A01), `scale` (A53).
- `permeability` or `coupling_strength` for junctional instances, with declared unit (A34).

## 6. Connections
- is_a BCSO:0638 Signalling process (parent).
- requires precondition (BCSOR:041) BCSO:0007 Connection: a direct connection between the two receivers must exist.
- constrained by (BCSOR:018) BCSO:0009 Topology: only topological neighbours can take part.
- inhibits (BCSOR:111) BCSO:0728 Differentiation: lateral inhibition suppresses the same differentiation route in the contacting neighbour.
- coupled to (BCSOR:097) BCSO:0870 Synchronization: gap-junction coupling synchronizes adjacent receivers.
- maps to (BCSOR:064) BCSO:0512 Network motif: contact-only messaging is a topological constraint on the signalling graph.
- precedes (BCSOR:044) BCSO:0647 Paracrine signalling: used here as the ordering of ranges in the release's account of signalling distance.

## 7. Domain profile bindings
Gap junction components and ligand-receptor pairs have authoritative identifiers in gene and protein resources (HGNC GJA1 for connexin 43, NOTCH1 to NOTCH4, the ephrin families), and cell types have UBERON and Cell Ontology terms; a profile reuses those rather than minting BCSO children per pair (A27) [S4, high].

## 8. Physiological exemplar
In Notch signalling, the ligand Delta or Jagged on one cell binds the Notch receptor on a cell in direct contact, and the receptor is cleaved so that its intracellular domain enters the nucleus; because ligand and receptor are both membrane-anchored, the signal cannot act at a distance, which is what makes lateral inhibition and boundary formation possible [S1, high] [S2, high]. In the heart, connexin-43 gap junctions couple adjacent myocytes electrically and allow the action potential to propagate as if the tissue were a syncytium, so conduction velocity depends on junctional coupling as well as on membrane excitability [S3, high]. At the immune synapse, antigen recognition requires sustained contact between the antigen-presenting cell and the lymphocyte [S1, high].

## 9. Failure and pathophysiology
Failure is loss of contact or loss of the junction. Gap-junction remodelling after myocardial infarction, with reduced and redistributed connexin 43, slows and disorganizes conduction and creates substrate for re-entrant arrhythmia [S3, moderate]. Mutations in NOTCH3 cause CADASIL, a hereditary small-vessel arteriopathy, and JAG1 mutations cause Alagille syndrome, showing how a contact-dependent pathway's failure appears as a structural, developmental disease rather than as a hormonal one [S2, moderate]. The reasoning failure is modelling a tissue as well-mixed: a contact-dependent mechanism cannot be inferred or corrected from circulating concentrations at all.

## 10. Observables and measurement
Contact dependence is demonstrated by showing that conditioned medium does not reproduce the effect while co-culture does, and that physically separating the cells abolishes it [S1, high]. Junctional coupling is measured by dye transfer or by dual patch clamp, and in tissue is inferred from conduction velocity [S3, moderate]. Clinically there is no direct observable: conduction velocity, QRS duration and activation mapping are organ-level consequences, not measurements of the junction (A03) [authoring judgment].

## 11. Temporal behaviour
Junctional electrical coupling acts within milliseconds, which is why it supports beat-to-beat conduction [S3, high]. Notch signalling from contact to transcriptional output takes tens of minutes to hours and its consequences (fate decisions, boundary formation) unfold over hours to days [S2, moderate]. Contact itself must persist for the duration of the signal: the immune synapse is sustained for minutes to hours [S1, moderate].

## 12. Clinical reasoning use
Question: is this mechanism reachable by a systemic agent at all? The honest clinical use of the class is negative and structural: a contact-dependent mechanism cannot be titrated by plasma concentration, and its failures present as structural or conduction disease rather than as a signalling deficiency correctable by replacement [S3, moderate] [authoring judgment]. In the shock exemplar it matters indirectly: tissue oedema and interstitial expansion increase the distance between cells, so contact-dependent and short-range signalling degrade in ways that circulating messenger levels do not show [authoring judgment].

## 13. Intervention and pharmacological evidence
- Gamma-secretase inhibitors block Notch signalling and have been developed as anticancer agents in Notch-driven disease; their mechanism is interruption of a contact-dependent pathway at the receptor-cleavage step rather than at a circulating ligand [Evidence: mechanistic] [S2, moderate].
- Anti-arrhythmic management after myocardial infarction treats the consequences of junctional remodelling (re-entry) rather than the junction itself, since no licensed agent restores gap-junction coupling [Evidence: expert consensus] [S3, moderate].
- No vasoactive drug used in shock acts through a juxtacrine pathway, which is a reason the class is marked low-yield for the pressor exemplar [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
Point-to-point messaging restricted to topological neighbours: a mesh or grid in which a node can only send to adjacent nodes, with lateral inhibition realized as a local winner-take-all rule and gap junctions as shared state between neighbouring cells of a cellular automaton [authoring judgment]. Mapping kind: functional; TM0. The mapping carries adjacency restriction and local competition; it does not carry the physical requirement of sustained contact, since an engineered neighbour link does not break when the nodes move.

## 15. Mathematical representation
Signalling is represented on a graph G = (V, E) where an edge exists only between cells in contact: s_j = Σ_{i: (i,j) ∈ E} w_ij·m_i, with w_ij zero for non-adjacent pairs. Lateral inhibition is the coupled system dN_i/dt = f(Σ_{j∈adj(i)} D_j) − N_i and dD_i/dt = g(N_i) − D_i with g decreasing, whose stable states are alternating high-Delta and high-Notch neighbours. Junctional coupling appears in cable form as a conductance g_j between adjacent elements, with conduction velocity increasing with g_j up to the membrane-limited ceiling.

## 16. Parameters and ranges
- maximum distance between emitter and receiver for an instance | d_contact | 0, direct apposition or junction | micrometre | [S1, high]
- longitudinal conduction velocity in healthy ventricular myocardium (gap-junction dependent) | v_cond | about 0.3 to 1 | m/s | [S3, moderate]
- time scale of gap-junctional electrical coupling | t_gap | milliseconds | ms | [S3, high]
- time from Notch ligand engagement to transcriptional output | t_notch | tens of minutes to hours | min | [S2, moderate]

## 17. Computational realization
An adjacency-restricted message bus: `JuxtacrineLink {emitter, receiver, contact_type, messenger, coupling}` with a validator that rejects a message between non-adjacent nodes. RT03 resolves cell types and junction components; RT05 refuses a juxtacrine claim between receivers with no declared contact and refuses to infer a juxtacrine mechanism from a circulating messenger concentration; RT06 (graph) keeps the contact graph so that the reachable set of a signal is computable; RT11 monitors conduction-level consequences rather than the junction. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. The class bears on P012 MappingEntitled: a well-mixed compartment model is not an entitled mapping for a contact-dependent mechanism, so a profile that represents tissue as a single compartment must declare the boundary condition. It also bears on P016 SafeAbstentionRequired, because a plan to modulate a contact-dependent mechanism with a systemic agent should abstain rather than proceed on an unsupported mapping.

## 19. Executable check
`validate_juxtacrine(e, contact_graph)` requires two distinct receivers, an edge between them in the contact graph, and a messenger declared as membrane-anchored or junction-permeant. It refuses an instance whose messenger is declared soluble and released (that is paracrine), refuses a pair with no edge in the contact graph, refuses an emitter identical to the receiver, and returns UNKNOWN when the contact graph is not supplied.

## 20. Falsifier
If conditioned medium from the emitter cells reproduced the effect on receiver cells that were never in contact with them, the mechanism would not be juxtacrine and the instance would be misclassified. If cardiac conduction velocity were unchanged by a verified large reduction in functional gap-junction coupling, the junctional exemplar would be wrong.

## 21. Competency questions
- Can this signal reach a cell that is not touching the emitter?
- Which receivers are in the reachable set of this signal, given the tissue topology?
- Is a systemic agent capable of modulating this mechanism at all?

## 22. Axiom bindings
- A01 Contextualized identity: the process is declared with its emitter, receiver and contact.
- A34 Semantic determinacy: messenger anchoring state and coupling units are declared for validation.
- A53 Scale binding: the claim is made at the cell-to-cell scale, and tissue-level consequences are aggregated explicitly.

## 23. Source register
- S1: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W W Norton; cell signalling chapter, contact-dependent signalling; edition and page to confirm.
- S2: Bray SJ, 2016, Notch signalling in context, Nature Reviews Molecular Cell Biology 17(11):722 to 735.
- S3: Kléber AG and Rudy Y, 2004, Basic mechanisms of cardiac impulse propagation and associated arrhythmias, Physiological Reviews 84(2):431 to 488.
- S4: HUGO Gene Nomenclature Committee, gene symbols GJA1, NOTCH1 to NOTCH4, JAG1, https://www.genenames.org.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
The definition folds two mechanisms into one class: membrane-anchored ligand to membrane receptor (Notch, ephrin, immune synapse) and direct passage through a junction (gap junctions, plasmodesmata). They share only contact dependence; their messengers, time scales and failure modes differ, and a later release may want to split them. "Adjacent receivers' surfaces" also leaves a chemical synapse ambiguous, since apposition is close but the transmitter still diffuses across a cleft; this record resolves that by excluding chemical synapses and including electrical ones, and the row should say so. Release findings on relations: BCSOR:044 precedes was used for the range ordering against Paracrine signalling BCSO:0647 because the release has no "shorter range than / longer range than" relation, and that use is an authoring convention rather than a temporal fact; a relation "has spatial range" (process to a range specification) would let the signalling-range family (juxtacrine, synaptic, paracrine, endocrine, volume) be ordered honestly. Wanted link, no relation available: this class and BCSO:0659 Volume transmission are the two extremes of the same scale and nothing in BCSOR expresses that.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
