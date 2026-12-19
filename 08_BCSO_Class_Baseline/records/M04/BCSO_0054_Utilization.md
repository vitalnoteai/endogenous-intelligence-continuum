---
id: BCSO:0054
label: Utilization
module: M04
parent: Quality
constraints: A02, A43
predicates: none
links:
  - BCSOR:066 BCSO:0230 | has boundary condition: utilization holds only over its stated interval
  - BCSOR:025 BCSO:0072 | contributes to: utilization approaching one is saturation
  - BCSOR:080 BCSO:0243 | has scale: utilization is a ratio-scale fraction
---
# BCSO:0054 Utilization

## 1. Identity
ID BCSO:0054, label Utilization, module M04 Resource, Capacity & Reserve, RC-3.0 parent Quality.
RC-3.0 definition: "Fraction or degree of a defined capacity or resource pool being used over a stated interval."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relational quality: a ratio between a usage and a declared capacity or pool, over an interval. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
- Load BCSO:0053: the absolute burden; utilization divides it by capacity. Test: is it dimensionless?
- Slack BCSO:0059: the unused part; slack falls as utilization rises.
- Control effort BCSO:0042: magnitude of regulatory action; effort as a fraction of maximum is the utilization of a control loop.
- Saturation BCSO:0072: the state at full utilization.

## 4. Necessary conditions
- A declared denominator, a capacity or pool.
- A usage in compatible units (A43).
- A stated interval.

## 5. Required attributes
- `denominator_ref` (capacity or pool), `usage`, `interval` (A02), `value` (dimensionless, 0 to 1 for capacity), `method`.

## 6. Connections
- is_a Quality (release parent, upper level).
- has boundary condition (BCSOR:066) BCSO:0230 Observation window: mean utilization over an hour can hide minutes at saturation.
- contributes to (BCSOR:025) BCSO:0072 Saturation: oxygen extraction near its maximum is extraction saturation.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: ratio scale, dimensionless.
- Incoming: Slack BCSO:0059 is moderated by utilization.

## 7. Domain profile bindings
Not warranted: Utilization is a neutral ratio; specific ratios such as oxygen extraction have codes in physiology profiles, not this class.

## 8. Physiological exemplar
Oxygen extraction ratio, consumption divided by delivery, is the utilization of delivered oxygen: about 0.25 at rest, rising as delivery falls during haemorrhage, with mixed venous saturation falling correspondingly from about 75 percent [S1, high]. Heart rate as a fraction of age-predicted maximum is the utilization of chronotropic capacity [S1, moderate].

## 9. Failure and pathophysiology
As utilization of a queue-like resource approaches one, waiting and failure rise steeply rather than linearly; in hospitals, emergency bed crises become frequent when mean occupancy exceeds about 85 percent [S2, high] [S3, moderate]. In physiology, high extraction leaves no room for further falls in delivery. [authoring judgment]

## 10. Observables and measurement
Oxygen extraction from arterial and mixed or central venous saturations (dimensionless); bed occupancy as occupied over available beds [S1, high] [S3, moderate].

## 11. Temporal behaviour
Utilization depends strongly on the averaging window; peaks matter more than means for saturation risk. [authoring judgment]

## 12. Clinical reasoning use
"How close to full is this system running?" A normal-looking output at extraction near maximum signals that the next fall in delivery will cause anaerobic metabolism. Ignoring utilization reads output without its cost (A08). [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no intervention targets utilization itself; interventions change the numerator (demand, load) or the denominator (capacity, pool) and are recorded on those classes.

## 14. Non-biological realization
Server utilization in a queueing system, where mean wait grows as 1/(1 − ρ) [S2, high]. Mapping kind: control; TM0 for transfer of queueing behaviour to physiology.

## 15. Mathematical representation
ρ = usage / capacity over interval T, ρ ∈ [0, 1] for capacity; for a single-server queue with arrival rate λ and service rate μ, ρ = λ/μ and mean time in system W = 1/(μ − λ) [S2, high].

## 16. Parameters and ranges
- resting oxygen extraction ratio | O2ER | about 0.2 to 0.3 | dimensionless | [S1, high]
- mixed venous oxygen saturation at rest | SvO2 | about 65 to 75 | percent | [S1, high]
- bed occupancy above which crises become frequent | ρ_bed | about 0.85 | dimensionless | [S3, moderate]

## 17. Computational realization
A derived dimensionless value computed by RT05 (semantic validator) from usage and a referenced capacity, with the window recorded; RT04 (type and unit checker) refuses a ratio of incompatible quantities; RT11 (monitor) flags sustained high utilization. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Utilization; high utilization feeds P003 only through effort and reserve, which are bound elsewhere.

## 19. Executable check
`utilization(usage, denominator, window)` refuses a missing window, a denominator of zero or unknown, incompatible units, and a value above one against a declared hard capacity.

## 20. Falsifier
If systems at high measured utilization of a declared capacity show no greater sensitivity to further demand than systems at low utilization, the denominator is not the binding capacity.

## 21. Competency questions
- What fraction of oxygen delivery is being extracted?
- Over which window was utilization computed, and does a peak hide behind the mean?

## 22. Axiom bindings
- A02 State-time binding: utilization is stated over an interval.
- A43 Unit compatibility: numerator and denominator must share quantity kind and unit.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, oxygen transport and exercise chapters (chapter/page not verified); verified 2026-12-18.
- S2: Kleinrock L, 1975, Queueing Systems, Volume 1: Theory, Wiley (chapter/page not verified); verified 2026-12-18.
- S3: Bagust A, Place M and Posnett JW, 1999, Dynamics of bed use in accommodating emergency admissions: stochastic simulation model, BMJ 319(7203).

## 24. Known gaps and limitations
The definition allows "degree" as well as fraction, which admits ordinal utilization without a denominator; the record requires a denominator. Nonlinear queueing effects are well established for service systems but only analogical for physiology.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
