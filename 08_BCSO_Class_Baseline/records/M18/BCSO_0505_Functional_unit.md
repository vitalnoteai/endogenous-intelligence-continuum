---
id: BCSO:0505
label: Functional unit
module: M18
parent: BCSO:0003
constraints: A37, A45, A53, A55
predicates: none
links:
  - BCSOR:001 BCSO:0002 | part of: functional units are the repeated parts of the organ or subsystem they constitute
  - BCSOR:004 BCSO:0013 | has function: each unit performs the organ's characteristic function on its own
  - BCSOR:095 BCSO:0277 | aggregated by: organ capacity is obtained from unit capacity by a declared aggregation rule
  - BCSOR:025 BCSO:0048 | contributes to: the number of surviving units sets the organ's capacity
  - BCSOR:064 BCSO:0281 | maps to: many equivalent units are the structural substrate of redundancy
  - BCSOR:094 BCSO:0276 | valid at scale: the unit defines the scale at which reserve and loss are counted
---
# BCSO:0505 Functional unit

## 1. Identity
ID BCSO:0505, label Functional unit, module M18 Multiscale, Network & Regime Dynamics, release parent BCSO:0003 Component, tier 2.
Release definition (RC-3.0 draft): "The smallest repeated structural unit that independently performs an organ's characteristic function."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A material entity, consistent with the parent Component BCSO:0003: an anatomical structure, repeated many times within an organ. The class is relative to a function, so the same tissue can have different functional units for different functions, which is a property of the definition and not a defect in it. [authoring judgment]

## 3. Scope and distinctions
An instance names the organ, the characteristic function, the unit, the approximate number of units, and the aggregation rule from unit to organ. Instances: the nephron for renal filtration and solute handling; the alveolus or the acinus for gas exchange; the sarcomere for contraction; the hepatic lobule or acinus for hepatic clearance; the motor unit for graded force.
- Component BCSO:0003: the parent. A functional unit is the special case that is both repeated and functionally complete, which is what makes counting units equivalent to measuring capacity.
- Subsystem BCSO:0002: a part that performs a distinguishable function but is not repeated in multiples; one kidney is a subsystem, a nephron is a functional unit.
- Self-maintaining unit BCSO:0738 (M24): a unit defined by maintaining itself, which is a different criterion; a cell can be both, and a sarcomere is a functional unit that is not self-maintaining.
- Redundancy BCSO:0281 and Network reserve BCSO:0283: the properties that having many units confers. The units are the substrate, the reserve is the property (A55 governs how reserve over units is read).
- Reserve capacity BCSO:0050: what unaffected units can take on. The unit count is how reserve is quantified in these organs.
- Modularity BCSO:0507: densely connected modules in a network, defined by connection density rather than by repeated structure; repeated units are typically weakly coupled, which is a different claim.

## 4. Necessary conditions
- Repetition: many instances of the same structure within the organ, otherwise it is a subsystem.
- Functional completeness: the unit performs the characteristic function by itself, not merely a step of it, which is what "independently" carries in the definition.
- Minimality: no smaller structure in the same organ performs that function completely; a glomerulus filters but does not reabsorb, so the nephron rather than the glomerulus is the unit for renal function.
- A declared function, since the unit is unit-for-a-function (A45 makes the reference function explicit).

## 5. Required attributes
- `organ_ref`, `function_ref`, `unit_structure`, `unit_count` with population variation, `unit_capacity` with unit of measure, `aggregation_rule_ref`, `recruitment_or_reserve_behaviour`, `regenerative_capacity`, `scale` (A53), `time` where unit number changes with age.

## 6. Connections
- is_a BCSO:0003 Component (release parent).
- part of (BCSOR:001) BCSO:0002 Subsystem: the units are the repeated parts of the organ.
- has function (BCSOR:004) BCSO:0013 Function: each unit bears the organ's characteristic function.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: the rule from unit capacity to organ capacity must be declared, since it is not always a plain sum (A54).
- contributes to (BCSOR:025) BCSO:0048 Capacity: organ capacity is a function of surviving unit number and per-unit capacity.
- maps to (BCSOR:064) BCSO:0281 Redundancy: many equivalent units are what redundancy consists in here.
- valid at scale (BCSOR:094) BCSO:0276 Scale: the unit fixes the scale at which loss and reserve are counted.
- Incoming: Scaling relation BCSO:0509 explains how unit number varies with body size; Regenerative reserve BCSO:0763 in M25 is about whether lost units can be replaced.

## 7. Domain profile bindings
A clinical or anatomical profile binds the structures directly: UBERON carries nephron (UBERON:0001285), alveolus and sarcomere as anatomical entities, and SNOMED CT carries the corresponding body structures, so this is one of the few M18 classes with clean external codes for its instances [S1, moderate]. The class itself, as a role a structure plays relative to a function, has no code.

## 8. Physiological exemplar
The nephron. Each human kidney contains of the order of a million nephrons, and each performs filtration, reabsorption, secretion and concentration by itself; whole-kidney glomerular filtration rate is the sum of single-nephron filtration rates [S2, high]. Human nephron number varies widely between individuals, with reported ranges spanning roughly an order of magnitude and a mean of the order of 900,000 per kidney, and nephrons are not replaced after loss, so the count only falls after birth [S3, moderate]. The clinical consequences follow from the unit structure: a donor can give one kidney and retain adequate function because the remaining units hypertrophy and raise single-nephron filtration, and serum creatinine stays normal until a large fraction of units is lost, which is the standard illustration of reserve expressed in units [S2, high]. The alveolus is the pulmonary counterpart, with about 480 million alveoli in the adult human lung, a number that scales with lung volume and varies several-fold between individuals [S4, high]. In haemorrhage, the unit reading is what makes acute tubular injury interpretable: ischaemic loss is counted as units lost or injured, and the recovery of filtration depends on how many survive and whether the epithelium regenerates [S2, high] [authoring judgment].

## 9. Failure and pathophysiology
Two failure patterns. Graded loss with compensation: as units are lost the survivors increase their individual load, so the organ output stays near normal until the compensation is exhausted, which both delays detection and accelerates the loss, since hyperfiltration itself damages the remaining nephrons [S2, high]. Loss of the unit's internal coordination: a nephron whose tubule is obstructed or whose glomerulotubular balance is broken is a unit that exists structurally and no longer performs the function, so counting structures overestimates capacity. The reasoning failure is to read a normal output as a normal organ when the unit count is unknown, which is exactly the chronic kidney disease case (A08: health is not output).

## 10. Observables and measurement
Unit number is rarely measured in life: nephron number requires stereology on biopsy or autopsy material, alveolar number likewise, and both carry method-dependent estimates [S3, moderate] [S4, high]. What is measured is aggregate function (glomerular filtration rate, diffusing capacity, force) plus imaging surrogates (cortical volume, lung volume), so the unit count is usually inferred. The measurement discipline is to state whether a reported capacity is per unit or per organ, and which aggregation rule converts between them (A43, A54).

## 11. Temporal behaviour
Unit number is fixed at the end of nephrogenesis for the kidney, at around 36 weeks of gestation, and falls thereafter with age and disease, with reported nephron loss accelerating from middle age; alveolarization continues into childhood [S3, moderate] [S4, high]. Per-unit capacity adapts within hours to days through recruitment and hypertrophy, which is why organ output changes faster than unit number ever could, and why the two must be tracked separately.

## 12. Clinical reasoning use
Question: how much of this organ is left, and how much of the current output is being produced by over-worked survivors? The error from ignoring the class is reading a normal aggregate measure as an intact organ, which is the standard way early chronic kidney disease is missed; the error from over-applying it is assuming that unit loss is always graded and compensable, when unit loss in an organ with a low unit count is not [S2, high].

## 13. Intervention and pharmacological evidence
Interventions that reduce per-unit load slow the loss of remaining units: renin-angiotensin system blockade reduces intraglomerular pressure and slows progression of proteinuric chronic kidney disease [Evidence: RCT] [S5, high]. Lung-protective ventilation with lower tidal volumes reduces mortality in acute respiratory distress syndrome, which is the same logic applied to alveolar units, where the injured lung has fewer available units and a normal tidal volume over-distends those that remain, the "baby lung" account [Evidence: RCT] [S6, high]. Both are examples of treating the unit rather than the aggregate, and both are strong evidence that the unit reading changes management.

## 14. Non-biological realization
The replica, shard or attention head as the repeated unit of a service or model: capacity is counted in units, failure is counted in units lost, and the aggregate hides unit-level loss until the survivors saturate. The pattern that transfers most directly is pathological compensation, where a lost shard's load is redistributed to the rest and brings them closer to their own failure threshold, which is the computing form of hyperfiltration injury. Mapping kind: mechanism-preserving for the redundant-unit-with-load-redistribution structure; TM0. [authoring judgment]

## 15. Mathematical representation
Organ capacity as an aggregation over units: C_organ = sum over i of c_i, or in the homogeneous case C_organ = N * c_unit, where N is surviving unit number and c_unit per-unit capacity. Compensation is the statement that c_unit is itself a function of N: with demand D fixed, each surviving unit carries D/N, so per-unit load rises as 1/N and aggregate output stays at D until per-unit load reaches the per-unit ceiling c_max, which happens at N_crit = D / c_max. Below N_crit the output falls linearly with N. If per-unit damage rate increases with per-unit load, dN/dt = -k * (D/N)^alpha, the loss accelerates as N falls, which is the formal statement of the hyperfiltration spiral and gives a finite time to failure for alpha above zero. The detection problem follows directly: aggregate output is flat for all N above N_crit, so the aggregate measure carries no information about N in exactly the range where intervention would help.

## 16. Parameters and ranges
- nephrons per human kidney | N_nephron | of the order of 1,000,000, with reported individual values spanning roughly 200,000 to 2,500,000 | count | [S3, moderate]
- alveoli in the adult human lung | N_alveoli | about 480 million (roughly 270 to 790 million across individuals) | count | [S4, high]
- fraction of nephrons that can be lost before serum creatinine rises above the reference interval | f_hidden | of the order of half or more | fraction | [S2, high]
- completion of human nephrogenesis | T_nephrogenesis | about 36 | weeks of gestation | [S3, moderate]
- critical unit number at which aggregate output starts to fall | N_crit | demand divided by per-unit ceiling capacity | count | [authoring judgment]

## 17. Computational realization
A `FunctionalUnit` record `{organ, function, unit_structure, unit_count estimate with uncertainty, unit_capacity, aggregation_rule, per_unit_load, regenerative_capacity}`. RT05 (semantic validator) refuses to treat a normal aggregate function measure as evidence of intact unit number, and refuses to convert per-unit to organ capacity without a declared aggregation rule (A54); RT07 (reasoning engine) carries per-unit load as a separate quantity from aggregate output, so compensation is visible; RT11 (monitor) tracks trends in both. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It supplies the counting basis for P005 ReserveAdequate, where reserve in these organs is a number of units with the accessibility and topology conditions that A55 requires, and it underwrites P010 ApparentRecovery, since normalized aggregate output over a reduced unit count is the textbook case of apparent rather than real recovery. [authoring judgment]

## 19. Executable check
`validate_functional_unit(record)` refuses a unit declared without the function it is a unit for, refuses a structure that performs only part of that function, requiring the smallest complete one, and refuses an organ capacity computed from unit capacity with no aggregation rule. `assess_reserve(record)` refuses to report reserve as adequate on aggregate output alone when the unit count is unknown, returning UNKNOWN instead.

## 20. Falsifier
If the proposed unit were shown not to perform the organ's characteristic function in isolation, or if a smaller repeated structure within the same organ performed it completely, the unit designation is wrong. If aggregate organ capacity did not fall as surviving unit number fell past the predicted critical number, with demand held constant, the aggregation rule in field 15 is wrong for that organ.

## 21. Competency questions
- What is the unit of this organ for this function, and how many of them does this patient have left?
- How much load is each surviving unit carrying, and is that load itself damaging?
- At what unit number will the aggregate measure start to move?

## 22. Axiom bindings
- A37 Multi-scale consistency: unit-level and organ-level claims are distinct, and a unit-level capacity is not reported as an organ capacity.
- A45 Reference contextuality: the unit is defined relative to a declared function and the counts are relative to a declared population and method.
- A53 Scale binding: every instance declares the scale at which it is asserted, since the same organ has different units for different functions.
- A55 Network reserve semantics: reserve counted in units requires accessibility and load-redistribution conditions, not just a count.

## 23. Source register
- S1: UBERON anatomy ontology and SNOMED International SNOMED CT; nephron (UBERON:0001285), pulmonary alveolus and sarcomere body-structure concepts; versions and identifiers to confirm.
- S2: Yu ASL, Chertow GM, Luyckx VA, Marsden PA, Skorecki K and Taal MW (editors), 2019, Brenner and Rector's The Kidney, 11th edition, Elsevier; nephron number, single-nephron GFR, hyperfiltration and progression; edition and page to confirm.
- S3: Bertram JF, Douglas-Denton RN, Diouf B, Hughson MD and Hoy WE, 2011, Human nephron number: implications for health and disease, Pediatric Nephrology 26(9):1529 to 1533.
- S4: Ochs M, Nyengaard JR, Jung A et al., 2004, The number of alveoli in the human lung, American Journal of Respiratory and Critical Care Medicine 169(1):120 to 124.
- S5: Brenner BM, Cooper ME, de Zeeuw D et al., 2001, Effects of losartan on renal and cardiovascular outcomes in patients with type 2 diabetes and nephropathy (RENAAL), New England Journal of Medicine 345(12):861 to 869.
- S6: Acute Respiratory Distress Syndrome Network, 2000, Ventilation with lower tidal volumes as compared with traditional tidal volumes for acute lung injury and the acute respiratory distress syndrome, New England Journal of Medicine 342(18):1301 to 1308.

## 24. Known gaps and limitations
Release finding: the definition is organ-specific ("an organ's characteristic function"), which excludes the same pattern at other scales, for example repeated units within a cell or repeated hospitals within a health system, although the translation note in the release invites exactly those readings; the record keeps to the organ reading and notes that the non-biological mapping in field 14 is therefore an extension beyond the definition rather than an instance of it. "Independently performs" is also stronger than most real units manage, since a nephron depends on a shared vasculature and a motor unit on shared metabolic supply, so field 4 reads it as functional completeness rather than true independence. The parent Component BCSO:0003 is right. Wanted relation: a "repeated N times in" or cardinality-bearing mereological relation; BCSOR:001 part of carries no multiplicity, so the count lives only in the required attributes and field 16, which is where a case test must look for it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
