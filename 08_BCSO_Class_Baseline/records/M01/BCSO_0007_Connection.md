---
id: BCSO:0007
label: Connection
module: M01
parent: Relational entity
constraints: A55
predicates: none
links:
  - BCSOR:001 BCSO:0009 | part of: connections make up a topology
  - BCSOR:097 BCSO:0003 | coupled to: a connection links components
  - BCSOR:071 BCSO:0227 | has latency: transfer along a connection takes time
---
# BCSO:0007 Connection

## 1. Identity
ID BCSO:0007, label Connection, module M01 Structure & Boundary, RC-3.0 parent Relational entity.
RC-3.0 definition: "A persistent relation enabling transfer, influence, coordination, or dependency between system entities."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relational entity: a persistent link between two system entities. Parent Relational entity fits. [authoring judgment]

## 3. Scope and distinctions
- Dependency BCSO:0008: a requirement; a connection permits transfer without implying one side needs the other.
- Interface BCSO:0006: a site on one side; a connection spans both.
- Transient interaction (no class): a one-off event is not persistent and is not a connection.

## 4. Necessary conditions
- Two existing endpoints.
- Persistence over the analysis horizon.
- Enables transfer, influence, coordination or dependency.

## 5. Required attributes
- `endpoints` (two), `kind`, `direction`, `latency` and `capacity` where known.

## 6. Connections
- is_a Relational entity (release parent, upper level).
- part of (BCSOR:001) BCSO:0009 Topology: the set of connections makes up the topology.
- coupled to (BCSOR:097) BCSO:0003 Component: the sympathetic nerve to an arteriole connects the medulla and the vessel.
- has latency (BCSOR:071) BCSO:0227 Latency: neural connections carry signals in tens to hundreds of milliseconds.

## 7. Domain profile bindings
Not warranted: Connection is a neutral relational class; specific nerves or vessels are coded in domain profiles.

## 8. Physiological exemplar
Sympathetic postganglionic fibres connecting the vasomotor centre to arteriolar smooth muscle, releasing noradrenaline onto alpha-1 receptors [S1, high]. Vascular conduits are also connections: the aorta connects the left ventricle to the arterial tree [S1, high].

## 9. Failure and pathophysiology
Loss of a connection removes a path: spinal cord injury above T6 interrupts sympathetic outflow and produces neurogenic shock with hypotension and bradycardia, because the baroreflex can no longer reach the vessels [S2, high].

## 10. Observables and measurement
Not warranted: connections are inferred from structure or from transfer between endpoints; there is no direct bedside measure of a connection as such.

## 11. Temporal behaviour
Connections persist by definition; what varies is transfer latency, from milliseconds for neural conduction to seconds for circulatory transit [S1, high].

## 12. Clinical reasoning use
In a hypotensive trauma patient with a normal or slow heart rate, a broken connection (cord injury, beta blockade) explains the missing tachycardia; assuming the connection is intact leads to underestimating blood loss [S2, high].

## 13. Intervention and pharmacological evidence
Not warranted: drugs act on the endpoints or the transmitters carried along a connection, not on the connection as a neutral class; those claims belong to receptor and effector records.

## 14. Non-biological realization
A transmission line between substations, or a network link. Mapping kind: identity/reuse. [authoring judgment]

## 15. Mathematical representation
An edge (u, v) in a directed or undirected graph, optionally weighted by capacity and delay; an entry in an adjacency matrix [S3, high].

## 16. Parameters and ranges
- sympathetic postganglionic conduction velocity (unmyelinated C fibres) | v | about 0.5 to 2 | m/s | [S1, moderate]

## 17. Computational realization
An `Edge` `{id, source, target, kind, direction, latency, capacity}` in the runtime graph. RT05 rejects dangling edges; RT08 uses edge latency when ordering interventions; network reserve calculations read connections for routing (A55). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes a connection directly; P005 ReserveAdequate reads accessibility, which connections determine, through the reserve classes.

## 19. Executable check
`declare_edge(source, target)` requires both endpoints to exist. It refuses a dangling edge or a self loop declared as a connection.

## 20. Falsifier
Cut the connection in a model or an experiment. If transfer between the endpoints continues unchanged, it was not the path.

## 21. Competency questions
- Is the path from controller to effector intact?
- How long does a signal take to arrive?

## 22. Axiom bindings
- A55 Network reserve semantics: reserve in networks accounts for routing and connection constraints.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 61 (autonomic nervous system); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), Spine and Spinal Cord Trauma chapter; page not verified; verified 2026-12-18.
- S3: Newman MEJ, 2010, Networks: An Introduction, Oxford University Press.

## 24. Known gaps and limitations
Directionality, delay and capacity are not required by the release definition, so two records can describe the same connection with different detail. Persistence has no stated minimum.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
