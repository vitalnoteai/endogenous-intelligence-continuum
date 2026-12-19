---
id: BCSO:0280
label: Emergent property
module: M18
parent: System quality
constraints: A37, A53, A54
predicates: none
links:
  - BCSOR:026 BCSO:0279 | mediated by: an emergent property arises through couplings among constituents
  - BCSOR:094 BCSO:0276 | valid at scale: an emergent property is asserted at the system scale and has no counterpart at the scale of any single part
  - BCSOR:018 BCSO:0009 | constrained by: which properties emerge depends on the topology of interactions
---
# BCSO:0280 Emergent property

## 1. Identity
ID BCSO:0280, label Emergent property, module M18 Multiscale, Network & Regime Dynamics, RC-3.0 parent System quality.
RC-3.0 definition: "A property of a system-level organization not reducible to a single component and dependent on interactions among constituents."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of a system as organized, not of any of its parts. Parent System quality fits. The definition is compatible with weak emergence (derivable from parts plus interactions, but only by modelling the interactions) and does not commit to strong emergence (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names a system, a property, the constituents and the interactions it depends on, and the scale at which it is asserted. Arterial blood pressure is one: no single vessel or the heart alone has it; it arises from cardiac output acting against vascular resistance and compliance under baroreflex regulation.
- Aggregate property (no BCSO class): a simple sum or mean of part values, such as total blood volume. Test: remove all interactions; if the property is unchanged, it is aggregate, not emergent.
- Functional performance BCSO:0025: how well a function is executed; may or may not be emergent.
- Stability BCSO:0043, Robustness BCSO:0044, Resilience BCSO:0077: system qualities that are typically emergent; this class is the general kind.
- Aggregation rule BCSO:0277: the representation of an emergent property at the higher scale must include interaction terms.

## 4. Necessary conditions
- A declared system with more than one constituent.
- Dependence on interactions: removing or cutting the interactions changes or abolishes the property.
- No single component bears the property alone.

## 5. Required attributes
- `system_ref`, `property`, `constituents[]`, `interactions[]` (coupling refs), `scale` (A53), `representation` (aggregation rule with interaction terms), `time`.

## 6. Connections
- is_a System quality (release parent).
- mediated by (BCSOR:026) BCSO:0279 Coupling: pressure arises through heart-vessel coupling and baroreflex feedback.
- valid at scale (BCSOR:094) BCSO:0276 Scale: blood pressure is an organ-system-scale property; individual myocytes and arteriolar smooth muscle cells do not have it.
- constrained by (BCSOR:018) BCSO:0009 Topology: series and parallel arrangement of vascular beds fixes how regional resistances combine into total resistance.
- Incoming: Aggregation rule BCSO:0277 maps to it.

## 7. Domain profile bindings
Not warranted: emergence is a domain-neutral concept and has no clean external terminology code; particular emergent variables are coded at their own level.

## 8. Physiological exemplar
Mean arterial pressure is approximately cardiac output times systemic vascular resistance plus central venous pressure, and is held near its set point by baroreflex feedback on heart rate, contractility and vascular tone [S1, high]. In class II haemorrhage the pressure is maintained even though blood volume has fallen by 15 to 30 percent, because the interactions among heart, vessels and reflexes compensate [S2, high]. The maintenance of pressure is a property of that organization, not of any one part. [authoring judgment]

## 9. Failure and pathophysiology
Because the property depends on interactions, it can fail abruptly when one interaction fails, even with every component intact: in phase II of haemorrhage, a reflex switch to sympathoinhibition and bradycardia collapses pressure while the heart and vessels are still capable [S3, moderate]. The reasoning failure is reductive: searching for a single failed component to explain a loss of an emergent property. [authoring judgment]

## 10. Observables and measurement
Emergent properties are measured at the system scale (for example, arterial pressure in mmHg by cuff or arterial line), not by summing component measurements [S1, high]. Showing that a property is emergent needs an intervention on interactions, such as blocking a reflex, rather than an observation. [authoring judgment]

## 11. Temporal behaviour
An emergent property persists only while its interactions persist; it can appear or vanish on the time scale of the fastest critical interaction, which for baroreflex-maintained pressure is seconds [S1, high].

## 12. Clinical reasoning use
Question: does this abnormality come from a failed part or from a failed interaction? Ignoring emergence leads to searching for a single failed organ when the loss lies in their coordination, for example sudden hypotension at anaesthetic induction in a compensating patient, when sympathetic tone, not the heart, is removed [S2, high].

## 13. Intervention and pharmacological evidence
Not warranted: interventions act on components or interactions; the emergent property itself is not a target separate from them, so evidence belongs to those classes.

## 14. Non-biological realization
Traffic jams in a road network or congestion collapse in a computer network: properties of interacting flows that no single car or packet has [S4, moderate]. Mapping kind: structural; TM0.

## 15. Mathematical representation
Let a system of n components have states xᵢ and interactions with strengths κᵢⱼ. A property P = Φ(x₁, …, xₙ; κ) is emergent when no single-component function φ(xᵢ) equals P, and P depends on κ (∂P/∂κᵢⱼ ≠ 0 for some interaction), so that P with κ = 0 differs from P with interactions [S5, moderate] [authoring judgment]. Example: MAP ≈ Q · R_total + CVP, where Q and R_total are themselves outputs of coupled regulation [S1, high].

## 16. Parameters and ranges
- normal adult mean arterial pressure | MAP | about 70 to 100 | mmHg | [S1, high]
- blood volume loss usually compensated without hypotension (ATLS class II) | L_II | 15 to 30 | percent of blood volume | [S2, high]

## 17. Computational realization
An `EmergentProperty` record attached to a system node, with references to the couplings it depends on and an aggregation rule that includes interaction terms. RT05 (semantic validator) refuses to represent an emergent property by a linear sum of component values (A54) and refuses to project it onto a single component (A37). RT08 (planner) uses the coupling references to warn that an action on one interaction may abolish the property. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Emergent property in its release source; emergent variables enter predicates such as P001 through the state they evaluate, not as a separate role.

## 19. Executable check
`validate_emergent(p)` refuses a property with fewer than two constituents, with no interactions listed, or whose representation is a sum or mean of component values with no interaction term; such a property is reclassified as aggregate.

## 20. Falsifier
If cutting the declared interactions (for example, pharmacological baroreflex blockade with constant components) left the property unchanged, it is aggregate, not emergent, and the record is wrong for that instance.

## 21. Competency questions
- Which interactions does this system property depend on?
- Can the property be lost while every component is intact?
- At which scale is the property asserted, and how is it represented there?

## 22. Axiom bindings
- A37 Multi-scale consistency: an emergent property is not projected onto a component.
- A53 Scale binding: the scale of the property is stated.
- A54 Aggregation transparency: its higher-scale representation names a rule that includes interactions.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, chapters on arterial pressure regulation; chapter/page not verified; verified 2026-12-18.
- S2: American College of Surgeons, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, shock chapter; chapter/page not verified; verified 2026-12-18.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: Anderson PW, 1972, More is different, Science 177(4047):393 to 396.
- S5: Bedau MA, 1997, Weak emergence, Philosophical Perspectives 11:375 to 399.

## 24. Known gaps and limitations
"Not reducible to a single component" is weaker than "not reducible to components plus interactions"; the release definition supports weak emergence only, and a profile wanting strong emergence would be redefining the class. The test that separates emergent from aggregate requires an intervention on interactions, which is often not available clinically. The RC-2.2 core, carried into RC-3.0 has no relation for "emerges from"; mediated by is the nearest fit.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
