---
id: BCSO:0323
label: Efficiency
module: M04
parent: BCSO:0025
constraints: A08, A42, A43
predicates: none
links:
  - BCSOR:101 BCSO:0055 | derived from: the input term is the resource or energy consumed by the process
  - BCSOR:101 BCSO:0327 | derived from: the output term is the useful work completed (throughput over the interval)
  - BCSOR:018 BCSO:0865 | constrained by: thermodynamics bounds the work obtainable from the energy supplied
  - BCSOR:079 BCSO:0242 | efficiency is dimensionless (percent) when output and input share a unit, otherwise output per input unit
  - BCSOR:066 BCSO:0213 | efficiency holds only under its stated conditions (load, operating point, measurement method)
---
# BCSO:0323 Efficiency

## 1. Identity
ID BCSO:0323, label Efficiency, module M04 Resource, Capacity & Reserve, RC-3.0 parent BCSO:0025 Functional performance. Tier 2.
Definition (RC-3.0 additions): "The ratio of useful output to resource or energy input for a process under stated conditions."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A quality of a process (a ratio). Parent Functional performance (BCSO:0025) fits loosely: efficiency is one dimension of how well a function is realized, but it is a cost ratio rather than degree of realization. [authoring judgment]

## 3. Scope and distinctions
Instances: cardiac mechanical efficiency (external work over myocardial energy use) [S1, moderate]; muscle work per unit oxygen; compute per task.
- Utilization BCSO:0054: fraction of capacity in use; a fully utilized process can be inefficient.
- Throughput BCSO:0327: output rate; efficiency divides output by input.
- Functional performance BCSO:0025 (parent): degree of function; a heart can maintain output (performance) at falling efficiency.
- Consumption BCSO:0055: the input term alone.

## 4. Necessary conditions
- A defined useful output and its measure.
- A defined resource or energy input over the same interval.
- Stated conditions; without them two efficiencies cannot be compared.

## 5. Required attributes
- `process_ref`, `output_measure` (quantity kind, unit), `input_measure` (quantity kind, unit), `interval`, `conditions` (load, operating point), `method`, `value`, `uncertainty`.

## 6. Connections
- is_a BCSO:0025 Functional performance (RC-3.0 parent).
- derived from (BCSOR:101) BCSO:0055 Consumption: the input.
- derived from (BCSOR:101) BCSO:0327 Throughput: the output.
- constrained by (BCSOR:018) BCSO:0865 Free energy: thermodynamic ceiling.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: percent or output per input unit.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the stated conditions.

## 7. Domain profile bindings
Not warranted: efficiency is a generic ratio; specific measures (cardiac efficiency, gross muscular efficiency) lack clean terminology codes.

## 8. Physiological exemplar
The maximum efficiency of the normal heart, external work divided by total chemical energy used, is about 20 to 25 percent; in heart failure it can fall to about 5 to 10 percent [S1, moderate]. A failing or ischaemic heart maintaining output during shock does so at higher oxygen cost per unit work. [authoring judgment]

## 9. Failure and pathophysiology
Falling efficiency means more input for the same output, so reserve is consumed faster even while output looks normal (A08). Tachycardia raises myocardial oxygen demand while shortening diastolic perfusion time. [authoring judgment] Reasoning errors: comparing efficiencies measured under different loads or with different output definitions.

## 10. Observables and measurement
Cardiac: external work from pressure-volume data divided by myocardial oxygen consumption (invasive, research setting). Whole body: work rate over oxygen uptake by indirect calorimetry. Units: percent or output per joule. [authoring judgment]

## 11. Temporal behaviour
Varies with operating point (load, rate, substrate) within minutes; declines with chronic disease over months. [authoring judgment]

## 12. Clinical reasoning use
Question: is this output being bought at a sustainable cost? Ignoring efficiency treats preserved output as health when the cost per unit output is rising. [authoring judgment]

## 13. Intervention and pharmacological evidence
Inotropes increase contractile output but also myocardial oxygen consumption, so output gains can come at an energetic cost [Evidence: mechanistic] [S1, moderate].

## 14. Non-biological realization
Energy per inference, compute per solved task, sample efficiency of a learning algorithm (performance gained per training example). Mapping kind: identity (same ratio form); TM0. [authoring judgment]

## 15. Mathematical representation
η = Y_useful / I over interval Δt under conditions C, with Y and I in declared quantity kinds; η ∈ [0, η_max(C)] when Y and I are both energies, η_max < 1 by thermodynamics.

## 16. Parameters and ranges
- maximum mechanical efficiency of the normal heart | η_heart_max | 20 to 25 | percent | [S1, moderate]
- mechanical efficiency of the heart in heart failure | η_heart_HF | about 5 to 10 | percent | [S1, low]

## 17. Computational realization
An `Efficiency` measure object: output and input references, conditions, value with uncertainty. RT11 (monitor) computes it from consumption and throughput streams; RT04 (type and unit checker) refuses comparisons across mismatched conditions or units (A43). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Falling efficiency at preserved output is one input to P003 StrainedCompensation (AdverseSustainabilityTrend) where a profile names it. [authoring judgment]

## 19. Executable check
`efficiency(output, input, conditions)` refuses inputs with incompatible units or intervals, refuses a value above the declared thermodynamic ceiling, and refuses a comparison of two efficiencies with different conditions.

## 20. Falsifier
If output per unit input were constant across load and disease states in the heart, efficiency would add nothing beyond throughput and the field-12 claim would fail.

## 21. Competency questions
- How much input does this process need per unit of useful output, and under what conditions?
- Is preserved output being maintained at falling efficiency?

## 22. Axiom bindings
- A08 Health beyond output: efficiency is one reason output alone does not show health.
- A42 Measurement determinacy: output, input, unit, procedure and conditions must be stated.
- A43 Unit compatibility: the ratio requires compatible units or a declared ratio unit.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; cardiac muscle, efficiency of cardiac contraction (chapter and page to confirm).

## 24. Known gaps and limitations
The parent Functional performance (degree of realizing a function) is not a ratio to input; a Quality parent alongside Utilization would fit better. Heart-failure efficiency values are graded low. No relation reads "ratio of"; derived from (BCSOR:101) is used twice.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
