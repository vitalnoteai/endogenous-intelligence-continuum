---
id: BCSO:0278
label: Decomposition rule
module: M18
parent: Information content entity
constraints: A37, A54, A12
predicates: none
links:
  - BCSOR:094 BCSO:0276 | valid at scale: a decomposition rule declares the higher and lower scales it connects
  - BCSOR:018 BCSO:0277 | constrained by: the allocated parts must recombine to the whole under the matching aggregation rule
  - BCSOR:032 BCSO:0104 | has uncertainty: a whole usually underdetermines its parts, and the non-identifiability must be represented
  - BCSOR:027 BCSO:0016 | moderated by: allocation fractions change with system state, so a fixed rule fails outside its operating state
---
# BCSO:0278 Decomposition rule

## 1. Identity
ID BCSO:0278, label Decomposition rule, module M18 Multiscale, Network & Regime Dynamics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A rule specifying how a higher-scale construct is allocated or interpreted across lower-scale entities, variables, or processes."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared map from one higher-scale construct to a set of lower-scale allocations or interpretations. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the whole, the parts, the allocation operator (fixed fractions, conductance-weighted, model-based) and its assumptions. Splitting cardiac output into regional flows by fractional conductance is one; attributing a system capacity to component capacities is another.
- Aggregation rule BCSO:0277: the inverse direction. Test: one input and many outputs means decomposition.
- Hierarchy level BCSO:0010: the strata between which the rule moves.
- Causal model BCSO:0117: a decomposition rule allocates or interprets a quantity; it does not by itself assert why the parts take those shares (A14).

## 4. Necessary conditions
- A declared higher-scale construct. Without it nothing is decomposed.
- Declared lower-scale targets. Without them the rule has no codomain.
- A specified allocation operator and its assumptions. An unstated allocation is a guess, not a rule.

## 5. Required attributes
- `whole` with scale and unit, `parts[]` with scale and unit, `operator`, `allocation_fractions` or model reference, `state_conditions` (in which operating state the fractions hold), `non_identifiability`, `consistency_check` against the aggregation rule, `version`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- valid at scale (BCSOR:094) BCSO:0276 Scale: organ-system cardiac output to organ-scale flows.
- constrained by (BCSOR:018) BCSO:0277 Aggregation rule: the regional flows allocated must sum back to measured cardiac output.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: one cardiac output is compatible with many distributions of regional flow.
- moderated by (BCSOR:027) BCSO:0016 System state: in haemorrhage the fractions shift toward brain and heart.
- Incoming: Hierarchy level BCSO:0010 and Capacity BCSO:0048 are decomposed by it (BCSOR:096).

## 7. Domain profile bindings
Not warranted: decomposition rules are profile-specific model components with no clean external code for the neutral class.

## 8. Physiological exemplar
At rest in an adult, cardiac output of about 5 L/min is distributed roughly as brain 14 percent, kidneys 22 percent, liver and splanchnic bed 27 percent, inactive skeletal muscle 15 percent, heart 4 percent and skin 6 percent [S1, high]. In haemorrhage, sympathetic vasoconstriction of splanchnic, renal, skin and muscle beds redistributes the reduced output toward brain and heart [S1, high] [S2, high]. A resting-fraction rule applied to a haemorrhaging patient therefore overestimates renal and gut perfusion. [authoring judgment]

## 9. Failure and pathophysiology
Decomposition fails when the fractions are treated as fixed across states, or when a whole is decomposed without acknowledging that it underdetermines its parts. A normal cardiac output decomposed at resting fractions gives false reassurance about splanchnic perfusion during vasoconstriction [S2, high]. A second failure is attribution: allocating a whole-body risk to one organ because it is the only one measured. [authoring judgment]

## 10. Observables and measurement
Not warranted: the rule is specified, not observed; the whole and the parts each have their own measurements, such as regional Doppler flow or organ-specific markers.

## 11. Temporal behaviour
Allocation fractions are state-dependent and can change within seconds to minutes as vasomotor tone changes; a rule should declare the operating state and time window over which its fractions hold [S1, high] [authoring judgment].

## 12. Clinical reasoning use
Question: given a whole-body value, what can be said about each organ, and how confident can that be? Ignoring the rule leads to reading adequate cardiac output as adequate kidney or gut flow during compensated shock (A37). [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a decomposition rule is representational; interventions change the system's allocation, and that belongs to the vasomotor and resuscitation classes.

## 14. Non-biological realization
Allocating a data-centre power budget across racks, or attributing a model's prediction to input features with a stated attribution method. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A decomposition rule is a map h: Y → X₁ × … × Xₙ, here Q ↦ (f₁(z) Q, …, fₙ(z) Q) with fractions fᵢ(z) ≥ 0, Σ fᵢ(z) = 1, depending on state z. Consistency with aggregation g requires g(h(y)) = y. Because g is not injective, h is a choice among elements of g⁻¹(y), and the rule must say what fixes the choice (A54) [authoring judgment].

## 16. Parameters and ranges
- resting cardiac output, adult | Q | about 5 | L/min | [S1, high]
- resting renal fraction of cardiac output | f_renal | about 0.22 | dimensionless | [S1, high]
- resting cerebral fraction of cardiac output | f_brain | about 0.14 | dimensionless | [S1, high]
- resting splanchnic and hepatic fraction | f_splanch | about 0.27 | dimensionless | [S1, high]

## 17. Computational realization
A `DecompositionRule` object `{whole, parts, operator, fractions_or_model, state_conditions, non_identifiability, consistency_check, version}`. RT05 (semantic validator) refuses a lower-scale value derived from a higher-scale value without a cited rule (A37) and refuses a rule whose parts do not recombine to the whole within tolerance. RT04 (type and unit checker) checks units. RT05 also refuses to apply a rule outside its declared state conditions and returns UNKNOWN instead. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Decomposition rule in its release source; it builds organ-scale inputs that predicates may later read.

## 19. Executable check
`apply_decomposition(rule, whole, state)` refuses when fractions do not sum to one, when the current state lies outside the rule's state conditions, or when the result is returned without its non-identifiability statement; in those cases it returns UNKNOWN rather than a confident allocation (A12).

## 20. Falsifier
If regional flows measured directly during haemorrhage matched resting-fraction allocations of cardiac output within measurement error, the claim that decomposition rules must be state-dependent would be wrong for this system.

## 21. Competency questions
- How is this whole-body value allocated to organs, and in which state does that allocation hold?
- Do the allocated parts recombine to the measured whole?
- What range of organ-level values is compatible with the whole-body value?

## 22. Axiom bindings
- A37 Multi-scale consistency: a lower-scale claim derived from a higher-scale one cites its rule.
- A54 Aggregation transparency: the rule preserves non-identifiability introduced by decomposition.
- A12 Uncertainty explicitness: an allocation outside the rule's state is UNKNOWN, not normal.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, chapters on local and humoral control of blood flow and circulatory shock, table of resting blood flow to organs; chapter/page not verified; verified 2026-12-18.
- S2: American College of Surgeons, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, shock chapter; chapter/page not verified; verified 2026-12-18.

## 24. Known gaps and limitations
The release definition allows "allocated or interpreted", which covers both quantitative allocation and qualitative interpretation; the second is hard to check deterministically (A34). The RC-2.2 core, carried into RC-3.0 has no relation from a rule to the operating state in which it holds; moderated by is used as the nearest fit. Resting flow fractions vary across textbooks and individuals.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
