---
id: BCSO:0002
label: Subsystem
module: M01
parent: System
constraints: A01, A37, A53
predicates: none
links:
  - BCSOR:001 BCSO:0001 | part of: a subsystem is a proper part of an enclosing system (inverse reading of has part)
  - BCSOR:018 BCSO:0004 | constrained by: a subsystem exists only while the enclosing boundary is active
  - BCSOR:094 BCSO:0010 | valid at scale: a subsystem is declared at a hierarchy level below its parent
  - BCSOR:097 BCSO:0006 | coupled to: a subsystem meets its siblings through interfaces
  - BCSOR:004 BCSO:0013 | has function: a subsystem carries a function allocated within the parent
---
# BCSO:0002 Subsystem

## 1. Identity
ID BCSO:0002, label Subsystem, module M01 Structure & Boundary, RC-3.0 parent System (BCSO:0001).
RC-3.0 definition: "A system that is a proper part of another system under the active boundary definition."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
Same kind as its parent: a declaration over a physical whole, nested inside a larger declaration. The release parent System fits exactly. [authoring judgment]

## 3. Scope and distinctions
An instance must satisfy every System condition by itself (its own members, interactions and purpose) and also sit wholly inside a declared enclosing system.
- Component BCSO:0003: not analysed for its own purpose at this level. Test: does it have its own declared purpose and internal interactions? If not, it is a component.
- Hierarchy level BCSO:0010: a stratum, not a part. Test: a level contains many subsystems; a subsystem is one bounded thing.
- Interface BCSO:0006: the site where a subsystem meets another, not the subsystem itself.

## 4. Necessary conditions
- An enclosing System with an active boundary. Withdraw the parent boundary and the subsystem becomes a free-standing system.
- Its member set is a proper subset of the parent's. If it equals the parent, it is the parent.
- It satisfies the System conditions on its own (boundary, interaction, purpose, context).

## 5. Required attributes
- `parent_system`: reference to the enclosing System and its boundary version.
- `boundary`, `purpose`, `members`: as for System.
- `level`: hierarchy level relative to the parent (A53).

## 6. Connections
- is_a BCSO:0001 System (release parent).
- part of (BCSOR:001) BCSO:0001 System: the arterial baroreflex arc is part of the cardiovascular system.
- constrained by (BCSOR:018) BCSO:0004 System boundary: it exists only under the parent's active boundary.
- valid at scale (BCSOR:094) BCSO:0010 Hierarchy level: declared one level below its parent.
- coupled to (BCSOR:097) BCSO:0006 Interface: the baroreflex meets the heart and vessels through autonomic efferents.
- has function (BCSOR:004) BCSO:0013 Function: the baroreflex's function is short-term pressure buffering.

## 7. Domain profile bindings
Not warranted: Subsystem is a structural role relative to a declared parent, and external codes name specific anatomical subsystems, which belong in domain profiles rather than in the neutral class.

## 8. Physiological exemplar
The arterial baroreflex inside the cardiovascular system: stretch receptors in the carotid sinus and aortic arch, afferents in the glossopharyngeal and vagus nerves, integration in the nucleus tractus solitarius and medulla, and sympathetic and vagal efferents to heart and vessels [S1, high]. It has its own purpose (buffer arterial pressure over seconds) and its own internal interactions, so it is a subsystem rather than a component.

## 9. Failure and pathophysiology
A subsystem can fail while the parent survives on others: after baroreceptor denervation, resting pressure is roughly preserved but its moment-to-moment variability rises sharply [S1, moderate]. The reasoning failure is treating a subsystem as the whole, for example judging circulatory adequacy from heart rate (a baroreflex output) alone. [authoring judgment]

## 10. Observables and measurement
Not warranted: a subsystem is observed through its own state variables, recorded in their classes; there is no measurement of subsystemhood itself.

## 11. Temporal behaviour
Subsystems usually run on characteristic time scales that differ from their siblings, which is what makes them separable: the baroreflex acts within seconds, the renin-angiotensin system over minutes to hours [S1, high] [S2, high].

## 12. Clinical reasoning use
Decomposing the circulation into subsystems lets a clinician ask which defence is active and which is spent. A bleeding patient whose heart rate has risen is using the baroreflex; one whose urine output has fallen is also using the renal-hormonal subsystem. Missing the second hides how far compensation has gone. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: Subsystem is a structural role, and drugs act on specific subsystems (for example beta blockade blunting baroreflex tachycardia), which are recorded in those subsystems' domain records, not in the neutral role class.

## 14. Non-biological realization
A distillation column inside a refinery, or the frequency-control loop inside a grid control area. Mapping kind: identity/reuse (the neutral class applies unchanged). [authoring judgment]

## 15. Mathematical representation
A nested partition: members M_sub ⊂ M_parent, with interactions between sibling subsystems counted as internal to the parent. In a near-decomposable system, the interaction matrix is block-diagonal plus small off-block terms, and each block is a subsystem [S2, high].

## 16. Parameters and ranges
- sibling coupling ratio | ε_sib | below about 0.1 supports treating the block as a subsystem | dimensionless | [authoring judgment]
- exemplar baroreflex response latency | τ_br | about 0.5 to 2 | s | [S1, moderate]

## 17. Computational realization
A `SystemDeclaration` with a non-null `parent_ref`, forming a tree of declarations. RT03 resolves the parent chain; RT05 rejects a subsystem whose parent boundary version is not active; RT06 versions the tree so a subsystem cannot silently outlive a withdrawn parent. Control loops are owned at the subsystem level, so the baroreflex loop's sensor, controller and effector are members of the baroreflex subsystem. [authoring judgment]

## 18. Predicate roles
No release predicate names Subsystem. Predicates such as P002 Compensated can be evaluated on a subsystem's own Z_t scope, which lets a model say the baroreflex is compensating while the renal subsystem is not [S3, high]. [authoring judgment]

## 19. Executable check
`declare_subsystem(parent, members, ...)` verifies members ⊂ parent members and that the parent boundary is active. It refuses a member set equal to the parent's, any member outside the parent, or a parent whose boundary has been withdrawn.

## 20. Falsifier
If coupling between the proposed subsystem and a sibling is as strong and as fast as coupling inside it, the proposed decomposition is wrong and the two belong to one subsystem.

## 21. Competency questions
- Which subsystem produced this change in a shared output?
- Is a subsystem exhausted while the parent still looks stable?

## 22. Axiom bindings
- A01 Contextualized identity: a subsystem inherits or declares context.
- A37 Multi-scale consistency: subsystem claims are not projected to the parent without a model.
- A53 Scale binding: the level at which the subsystem is declared must be stated.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 18 (nervous regulation of the circulation); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S2: Simon HA, 1962, The architecture of complexity, Proceedings of the American Philosophical Society 106(6).
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv.

## 24. Known gaps and limitations
Shares the coupling-threshold problem of BCSO:0001 and BCSO:0010. The release registry has no "part of" relation distinct from BCSOR:001 "has part / part of", so the inverse is expressed with the same ID; the graph cannot tell direction from the ID alone and relies on the subject.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
