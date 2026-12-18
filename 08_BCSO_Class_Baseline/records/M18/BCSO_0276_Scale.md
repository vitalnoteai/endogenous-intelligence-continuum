---
id: BCSO:0276
label: Scale
module: M18
parent: Information content entity
constraints: A37, A53, A54
predicates: none
links:
  - BCSOR:064 BCSO:0010 | maps to: an organizational scale corresponds to a declared hierarchy level
  - BCSOR:066 BCSO:0213 | has boundary condition: a scale has a resolution and an extent outside which claims made at it lose validity
  - BCSOR:064 BCSO:0230 | maps to: a temporal scale is operationalized by the observation window and sampling interval used to see it
---
# BCSO:0276 Scale

## 1. Identity
ID BCSO:0276, label Scale, module M18 Multiscale, Network & Regime Dynamics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A declared level of spatial, temporal, organizational, functional, or abstraction granularity at which a claim or model is evaluated, whose organizational dimension is declared as a hierarchy level."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declaration attached to a claim or model, not a property of the body. The tissues exist at every scale at once; the scale says at which granularity a statement about them is meant to be judged. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names a dimension (spatial, temporal, organizational, functional or abstraction) and a granularity on it, with resolution (smallest distinguishable unit) and extent (largest range covered). "Whole body, minutes" and "renal cortex, seconds" are two scales at which the same haemorrhage can be described.
- Hierarchy level BCSO:0010: a stratum of nested organization, defined by part-whole nesting. A scale can also be temporal, functional or abstraction and those dimensions need not nest. The organizational dimension of a scale is declared as a hierarchy level, so an organizational scale carries a level reference rather than restating the nesting itself.
- Measurement scale BCSO:0243: the interpretation scale of a value (nominal, ordinal, interval, ratio). Test: does it say how to read a number, or at which granularity a claim holds? The first is BCSO:0243.
- Observation window BCSO:0230: the interval actually sampled; a temporal scale is the granularity the claim is about. A window shorter than the scale's time constant cannot see it.
- Aggregation rule BCSO:0277 and Decomposition rule BCSO:0278: the rules that move a claim between scales; the scale is the endpoint, not the move.

## 4. Necessary conditions
- A named dimension. "Fine" or "coarse" without a dimension is not a scale.
- A granularity on that dimension, with at least a resolution or an extent. Remove both and nothing distinguishes one scale from another.
- Attachment to a claim or model. A scale is declared for something; an unattached granularity is a unit, not a scale.

## 5. Required attributes
- `dimension` (spatial, temporal, organizational, functional, abstraction), `resolution` with unit, `extent` with unit, `hierarchy_level_ref`, required where the dimension is organizational, `attached_to` (claim or model id), `version`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- maps to (BCSOR:064) BCSO:0010 Hierarchy level: the organ, organ-system and whole-body levels are organizational scales; the mapping is partial because temporal and functional scales have no level.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: a whole-body pressure claim at minute resolution is not valid for beat-to-beat or regional questions.
- maps to (BCSOR:064) BCSO:0230 Observation window: baroreflex dynamics (seconds) need beat-to-beat sampling; an hourly nursing chart sees only their average.
- Incoming: Hierarchy level BCSO:0010 maps to it; Aggregation rule BCSO:0277, Decomposition rule BCSO:0278, Coupling BCSO:0279 and Emergent property BCSO:0280 declare where they hold through valid at scale (BCSOR:094).

## 7. Domain profile bindings
Not warranted: Scale is a domain-neutral declaration; anatomical granularity vocabularies exist externally but are bound in domain profiles, not here.

## 8. Physiological exemplar
Haemorrhage is described at several scales at once. Organizationally: the cell (anaerobic metabolism producing lactate), the organ (renal and splanchnic perfusion), the organ system (circulation, cardiac output and pressure) and the whole body (blood volume, ATLS class) [S1, high] [S2, high]. Temporally: the baroreflex acts within seconds, renin-angiotensin and vasopressin over minutes to hours, transcapillary refill over hours and red cell replacement over weeks [S1, high]. In the emergency department a further scale applies: the care episode, measured in minutes from arrival to haemorrhage control. [authoring judgment]

## 9. Failure and pathophysiology
The reasoning failure is scale slippage: a claim true at one scale is read at another. A normal whole-body mean arterial pressure is taken as normal organ perfusion, though lactate can rise while pressure is held [S2, high]. In resuscitated shock the macrocirculation can normalize while the microcirculation stays impaired, the loss of haemodynamic coherence [S3, moderate]. Temporal slippage also occurs: a 4-hourly observation chart cannot show a deterioration that develops over 30 minutes. [authoring judgment]

## 10. Observables and measurement
Not warranted: a scale is declared, not measured; the observables live at each scale and are recorded with their own units.

## 11. Temporal behaviour
A declared scale is fixed for an analysis and versioned if changed. Temporal scales separate when processes differ in time constant by about an order of magnitude or more, which is what makes nearly decomposable hierarchies analysable [S4, high].

## 12. Clinical reasoning use
Question: at which scale is this claim meant to hold, and is the evidence from the same scale? Ignoring scale produces the "pressure is normal, so perfusion is fine" error in compensated haemorrhage and the use of population thresholds for an individual patient without saying so (A37, A53). [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a scale is an analytic declaration; interventions act on the system described at a scale, not on the scale.

## 14. Non-biological realization
Spatial and temporal resolution in a climate or traffic model, or the granularity (per second, per hour) at which a server-cluster metric is evaluated. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A scale is a tuple σ = (d, r, e), where d is a dimension, r the resolution and e the extent, with r ≤ e and both in units compatible with d. A claim c carries σ(c); two claims are comparable only if σ(c₁) = σ(c₂) or an aggregation or decomposition rule maps one to the other (A37, A54). [authoring judgment]

## 16. Parameters and ranges
- baroreflex response time scale | τ_baro | seconds | s | [S1, high]
- transcapillary refill time scale | τ_refill | hours | h | [S1, high]
- red cell mass replacement time scale | τ_rbc | weeks | week | [S1, high]
- minimum time-scale separation for near-decomposability | k_sep | about one order of magnitude | dimensionless | [S4, moderate]

## 17. Computational realization
A `Scale` record `{dimension, resolution, extent, hierarchy_level_ref, version}` referenced by every claim, model and mapping that carries `valid_at_scale`. RT04 (type and unit checker) checks the units of resolution and extent. RT05 (semantic validator) refuses a comparison, threshold or inference that joins two claims at different scales without a declared aggregation or decomposition rule (A37). RT03 (ontology and profile resolver) resolves the scale vocabulary of a domain profile. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Scale in its release source; it is a qualifier carried by the arguments of P005 and other predicates, not a predicate input in its own right.

## 19. Executable check
`validate_scale(s)` refuses a scale with no dimension, with neither resolution nor extent, with resolution larger than extent, with units incompatible with its dimension, or with an organizational dimension and no hierarchy level reference (BCSO:0010). `compare(c1, c2)` refuses to compare claims at different scales unless an aggregation or decomposition rule linking them is cited.

## 20. Falsifier
If claims made at different declared scales could be routinely interchanged without changing their truth value or decision consequence (for example, whole-body pressure reliably predicted every organ's perfusion), declaring scale would add nothing and the class would be idle.

## 21. Competency questions
- At which scale does this assertion hold, and at which scale was its evidence gathered?
- Is the observation window fine enough to see the process at the declared temporal scale?
- Which rule is needed to move this claim to the scale where the decision is made?

## 22. Axiom bindings
- A37 Multi-scale consistency: claims at one scale are not projected to another without a rule; the scale is what makes that testable.
- A53 Scale binding: mechanistic, reserve and risk claims identify their scale.
- A54 Aggregation transparency: moving between scales names a rule and keeps the uncertainty it introduces.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, chapters on nervous regulation of the circulation and circulatory shock; chapter/page not verified; verified 2026-12-18.
- S2: American College of Surgeons, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, shock chapter; chapter/page not verified; verified 2026-12-18.
- S3: Ince C, 2015, Hemodynamic coherence and the rationale for monitoring the microcirculation, Critical Care 19(Suppl 3):S8.
- S4: Simon HA, 1962, The architecture of complexity, Proceedings of the American Philosophical Society 106(6):467 to 482.

## 24. Known gaps and limitations
The release definition joins five dimensions (spatial, temporal, organizational, functional, abstraction) under one class; a claim may need a scale on several at once, so profiles should allow a scale vector. RC-3.0 C078 stated the relation from both sides: the organizational dimension of a scale is declared as a hierarchy level, and Hierarchy level BCSO:0010 is itself defined as the organizational dimension of scale, so the overlap is resolved in the release. The RC-2.2 core, carried into RC-3.0 has valid at scale (BCSOR:094) into Scale but no relation from Scale to an observation window or sampling interval; maps to is used as the nearest fit.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
