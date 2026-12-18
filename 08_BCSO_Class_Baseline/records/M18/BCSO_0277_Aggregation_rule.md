---
id: BCSO:0277
label: Aggregation rule
module: M18
parent: Information content entity
constraints: A37, A54, A12
predicates: none
links:
  - BCSOR:094 BCSO:0276 | valid at scale: an aggregation rule declares the lower and higher scales it connects
  - BCSOR:032 BCSO:0104 | has uncertainty: aggregation discards information and its loss must be represented
  - BCSOR:066 BCSO:0213 | has boundary condition: a rule such as a flow-weighted average is valid only while its assumptions about the parts hold
  - BCSOR:064 BCSO:0280 | maps to: a rule that captures interaction terms is how an emergent property is represented at the higher scale
---
# BCSO:0277 Aggregation rule

## 1. Identity
ID BCSO:0277, label Aggregation rule, module M18 Multiscale, Network & Regime Dynamics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A rule specifying how lower-scale variables, entities, or states are combined to form a higher-scale representation."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared function from a set of lower-scale inputs to a higher-scale output. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names its inputs, its output, the operator that combines them (sum, weighted mean, minimum, classifier, nonlinear model) and the conditions under which it holds. Cardiac output as the sum of regional flows is one; the ATLS haemorrhage class as a rule over heart rate, pressure, pulse pressure, respiratory rate, urine output and mental status is another.
- Decomposition rule BCSO:0278: runs the other way, from a whole to parts. Test: does the rule take many values and return one (aggregation) or one and return many (decomposition)?
- Scale BCSO:0276: the endpoints of the rule, not the rule.
- Indicator BCSO:0099: a single sign used for inference; a composite indicator is the output of an aggregation rule, and the rule is a separate object.
- Decision rule BCSO:0273: maps evidence to an action; an aggregation rule maps parts to a representation, with no action implied.

## 4. Necessary conditions
- Declared inputs at a lower scale. Without them the rule has nothing to combine.
- A declared output at a higher scale. Without it the rule is a transformation within one scale.
- A specified operator. "Combined clinically" with no stated operator is not a rule.

## 5. Required attributes
- `inputs[]` with scale and unit, `output` with scale and unit, `operator`, `weights` where used, `assumptions[]`, `information_loss` (what is discarded), `uncertainty_propagation`, `version`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- valid at scale (BCSOR:094) BCSO:0276 Scale: regional flows at organ scale to cardiac output at organ-system scale.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: a normal mixed venous saturation hides which beds are hypoxic.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: flow-weighted averaging of venous saturation assumes the beds are not shunting.
- maps to (BCSOR:064) BCSO:0280 Emergent property: pressure as cardiac output times resistance is an interaction rule, not a sum of parts.
- Incoming: Hierarchy level BCSO:0010, Adaptive burden BCSO:0069 and Allostatic load BCSO:0070 are aggregated by it (BCSOR:095); Decomposition rule BCSO:0278 is constrained by it.

## 7. Domain profile bindings
Not warranted: aggregation rules are model components specific to each profile; there is no clean external code for the neutral class.

## 8. Physiological exemplar
Cardiac output is the sum of parallel regional flows; whole-body oxygen delivery is cardiac output times arterial oxygen content; mixed venous oxygen saturation is the flow-weighted mean of the venous effluents of all beds [S1, high]. In haemorrhage, the ATLS classes aggregate several vital signs and estimated loss into one of four classes [S2, high], and the shock index aggregates two signals as heart rate divided by systolic pressure [S3, moderate].

## 9. Failure and pathophysiology
Aggregation hides heterogeneity. A flow-weighted mixed venous saturation can be normal or high while one bed is ischaemic, because well-perfused or shunting beds dominate the average [S4, moderate]. Inferring individual-level relations from aggregate ones is the ecological fallacy [S5, high]. A class rule over vital signs fails when its inputs are disturbed by something else: beta-blockade blunts tachycardia, so a patient may be assigned a milder class than the volume loss warrants [S2, high].

## 10. Observables and measurement
Not warranted: a rule is specified, not observed; its inputs and output are observables recorded at their own scales.

## 11. Temporal behaviour
A rule is static unless versioned. If inputs are sampled at different times, the rule needs an alignment window, or it combines states that never coexisted. [authoring judgment]

## 12. Clinical reasoning use
Question: what does this composite number or class actually combine, and what did it throw away? Ignoring the rule leads to treating a normal mixed venous saturation as proof of adequate regional perfusion, or a "class I" label as reassurance in a beta-blocked patient (A54). [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an aggregation rule is a representational device; no intervention acts on the rule itself.

## 14. Non-biological realization
A service-level indicator computed as a 99th-percentile latency over many requests, or a power grid's system frequency as an inertia-weighted average across generators. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
An aggregation rule is a map g: X₁ × … × Xₙ → Y with Y at a higher scale, together with its information loss: generally g is not injective, so the preimage g⁻¹(y) is the set of lower-scale configurations indistinguishable at the higher scale. Linear examples: Q = Σ qᵢ; S̄vO₂ = Σ qᵢ SvO₂,ᵢ / Σ qᵢ [S1, high]. Uncertainty propagates as Var(Y) ≈ ∇gᵀ Σ_X ∇g for smooth g. [authoring judgment]

## 16. Parameters and ranges
- shock index, healthy adult | SI | about 0.5 to 0.7 | dimensionless | [S3, moderate]
- ATLS haemorrhage class I upper bound | L_I | up to 15 | percent of blood volume | [S2, high]
- ATLS class IV lower bound | L_IV | more than 40 | percent of blood volume | [S2, high]

## 17. Computational realization
An `AggregationRule` object `{inputs, output, operator, weights, assumptions, information_loss, uncertainty_propagation, version}`. RT05 (semantic validator) refuses any higher-scale value whose derivation from lower-scale values names no rule (A37) and refuses an output with no uncertainty representation when the inputs carry one (A54, A12). RT04 (type and unit checker) checks unit compatibility of inputs and output. RT06 (event-sourced state store) records the rule version with each derived value. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Aggregation rule in its release source; it is applied before predicates are evaluated, when their inputs are built from lower-scale data.

## 19. Executable check
`apply_aggregation(rule, inputs)` refuses inputs whose scale or unit differ from the rule's declaration, refuses to run when an input is UNKNOWN unless the rule declares how missing inputs are handled, and refuses to emit an output without the declared information loss and propagated uncertainty.

## 20. Falsifier
If higher-scale outputs computed by a declared rule repeatedly disagree with direct higher-scale measurement beyond the rule's stated uncertainty (for example, summed regional flows far from measured cardiac output), the rule or its boundary conditions are wrong.

## 21. Competency questions
- Which lower-scale values produced this higher-scale number, by which rule?
- What heterogeneity does the rule hide, and could it hide regional ischaemia here?
- Does the propagated uncertainty of the aggregate permit the decision being made?

## 22. Axiom bindings
- A37 Multi-scale consistency: a higher-scale claim built from lower-scale data cites its rule.
- A54 Aggregation transparency: the rule is specified and keeps the loss and uncertainty it introduces.
- A12 Uncertainty explicitness: missing or conflicting inputs are not silently aggregated as normal.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, chapters on cardiac output and oxygen transport; chapter/page not verified; verified 2026-12-18.
- S2: American College of Surgeons, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, shock chapter, classes of haemorrhage; chapter/page not verified; verified 2026-12-18.
- S3: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S4: Ince C, 2015, Hemodynamic coherence and the rationale for monitoring the microcirculation, Critical Care 19(Suppl 3):S8.
- S5: Robinson WS, 1950, Ecological correlations and the behavior of individuals, American Sociological Review 15(3):351 to 357.

## 24. Known gaps and limitations
The RC-2.2 core, carried into RC-3.0 has aggregated by (BCSOR:095) into this class but no relation from the rule to its output construct; maps to is used for the link to Emergent property, which is loose. The definition does not require the rule to declare its information loss; A54 adds that obligation from outside the definition. The ATLS class boundaries are teaching categories whose correspondence to measured volume loss is imperfect.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
