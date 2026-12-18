---
id: BCSO:0732
label: Growth
module: M24
parent: BCSO:0014
constraints: A02, A45, A53
predicates: none
links:
  - BCSOR:015 BCSO:0046 | growth consumes resources: substrate, energy and building blocks
  - BCSOR:121 BCSO:0643 | modulated by: growth hormone, IGF-1, thyroid hormone and sex steroids set growth rate
  - BCSOR:025 BCSO:0048 | growth contributes to capacity (more or larger functional units)
  - BCSOR:115 BCSO:0725 | gated by: proliferative growth passes through cell-cycle checkpoints
---
# BCSO:0732 Growth

## 1. Identity
ID BCSO:0732, label Growth, module M24 Biological Organization & Function, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 2).
Definition: "A process increasing the size, number of units or capacity of a system through net synthesis or proliferation."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process defined by a net increase. Parent Process BCSO:0014 fits. [authoring judgment]

## 3. Scope and distinctions
Instances: childhood linear growth, cardiac hypertrophy under pressure load, skeletal muscle hypertrophy with training, hyperplasia of the endometrium, compensatory renal growth after nephrectomy.
- Autonomous proliferation BCSO:0345: growth escaped from control; this class covers regulated growth.
- Developmental process BCSO:0727: includes growth plus patterning and specialization.
- Adaptation BCSO:0064 and Remodeling BCSO:0764: change in structure or function; hypertrophy is growth that is also adaptation, so the two overlap.
- Turnover BCSO:0742: renewal at constant amount; growth is net increase.

## 4. Necessary conditions
- Net increase in size, unit number or capacity over a declared interval.
- By synthesis or proliferation, not by fluid accumulation or fusion. Remove net synthesis and an increase in mass is oedema, not growth.

## 5. Required attributes
- `subject_ref` and scale (A53), `measure` (length, mass, unit number, capacity) with unit, `mode` (hypertrophy, hyperplasia, linear growth).
- `rate`, `reference_standard` (A45), `drivers`, `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process.
- consumes (BCSOR:015) BCSO:0046 Resource.
- modulated by (BCSOR:121) BCSO:0643 Hormone: the GH/IGF-1 axis, thyroid hormone, sex steroids, insulin.
- contributes to (BCSOR:025) BCSO:0048 Capacity.
- gated by (BCSOR:115) BCSO:0725 Checkpoint.

## 7. Domain profile bindings
Gene Ontology "growth" (GO:0040007, to confirm) binds the molecular profile; clinical growth is measured against WHO Child Growth Standards with SNOMED CT and LOINC codes for anthropometric observations [S2, high] [S5, moderate].

## 8. Physiological exemplar
Pressure overload (chronic hypertension) produces concentric left ventricular hypertrophy: myocytes grow by synthesis of contractile protein without dividing, which reduces wall stress but stiffens the ventricle [S1, high]. For the shock exemplar, a hypertrophied, stiff ventricle depends more on filling pressure, so the same haemorrhage reduces stroke volume more [S1, moderate].

## 9. Failure and pathophysiology
Insufficient growth (growth hormone deficiency, malnutrition, faltering), excessive regulated growth (acromegaly), maladaptive hypertrophy leading to heart failure, and escape from control (cancer, represented by BCSO:0345) [S1, high] [S3, high]. The reasoning error is reading growth as gain of function: hypertrophy can increase mass while reducing reserve [authoring judgment].

## 10. Observables and measurement
Length or height (cm) and weight (kg) against age- and sex-specific standards (z-scores or centiles), growth velocity (cm/year), ventricular mass index on echocardiography (g/m2), organ volume on imaging [S2, high] [S1, high].

## 11. Temporal behaviour
Childhood linear growth over years with pubertal spurt; hypertrophy over weeks to months of load; reversal (regression) over months after load removal [S1, high] [S2, high].

## 12. Clinical reasoning use
Question: is this increase growth, of which mode, and is it adaptive or maladaptive? Ignoring the class misreads oedema as growth, or maladaptive hypertrophy as strength [authoring judgment].

## 13. Intervention and pharmacological evidence
Recombinant growth hormone increases growth velocity and adult height in growth hormone deficiency [Evidence: guideline] [S4, high]. Blood pressure lowering produces regression of left ventricular hypertrophy [Evidence: RCT] [S1, moderate].

## 14. Non-biological realization
Scaling a model, a dataset or an agent population: capacity grows by adding units or parameters [authoring judgment]. Mapping kind: heuristic; TM0. The analogy holds for resource cost and for the point that more capacity can come with less flexibility. It breaks because software scaling is chosen and reversible at will, while biological growth is regulated from inside and its regression is slow and partial.

## 15. Mathematical representation
Net growth dM/dt = k_syn(M, h) − k_deg·M, with h the hormonal or load drive; for proliferation dN/dt = (k_div − k_death)·N; bounded forms (logistic or Gompertz) cap size: dM/dt = r·M·(1 − M/K).

## 16. Parameters and ranges
- childhood growth reference | z_height | z-score against WHO standard | standard deviations | [S2, high]
- bounded growth form | M | dM/dt = r·M·(1 − M/K) | mass | [authoring judgment]

## 17. Computational realization
A `GrowthProcess` `{subject, measure, mode, rate, reference_standard, drivers, interval}`. RT04 (type and unit checker) refuses growth velocity without a time base; RT05 (semantic validator) refuses a growth claim from mass increase when fluid accumulation is not excluded, and refuses comparison against a reference for the wrong age or sex (A45). [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names growth or reads a net-increase process, and growth does not enter any of the 18 predicate definitions.

## 19. Executable check
`validate_growth(g)` refuses an increase with no declared measure or unit, refuses a growth rate with no interval, and refuses classifying a mass increase as growth when oedema is the declared cause.

## 20. Falsifier
If a recorded increase in size occurred with no net synthesis or proliferation (e.g., entirely accounted for by water), it was not growth.

## 21. Competency questions
- Is this increase growth, and by hypertrophy, hyperplasia or linear growth?
- Is it adaptive or maladaptive?
- Against which reference is the growth rate normal?

## 22. Axiom bindings
- A02 State-time binding: growth is a change over a declared interval.
- A45 Reference contextuality: growth references are age- and sex-specific.
- A53 Scale binding: cell, organ and organism growth are distinct claims.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; heart muscle, hypertension and growth hormone chapters; edition and page to confirm.
- S2: WHO Multicentre Growth Reference Study Group, 2006, WHO Child Growth Standards based on length/height, weight and age, Acta Paediatrica Supplement 450:76 to 85.
- S3: Hanahan D and Weinberg RA, 2011, Hallmarks of cancer: the next generation, Cell 144(5):646 to 674.
- S4: Grimberg A et al., 2016, Guidelines for growth hormone and insulin-like growth factor-I treatment in children and adolescents, Hormone Research in Paediatrics 86(6):361 to 397.
- S5: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.

## 24. Known gaps and limitations
"Capacity" in the definition lets non-structural increases (enzyme induction, training) count as growth, which blurs the line with Adaptation BCSO:0064; the record restricts growth to net synthesis or proliferation, following the definition's second clause. The LVH regression claim is from textbook knowledge, not a cited trial. Wanted link (Tier 3): BCSOR:001 has part BCSO:0743 Division cycle for proliferative growth.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
