---
id: BCSO:0734
label: Metabolism
module: M24
parent: BCSO:0015
constraints: A02, A03, A43, A53
predicates: none
links:
  - BCSOR:015 BCSO:0046 | metabolism consumes acquired resources (substrates and oxygen)
  - BCSOR:017 BCSO:0324 | metabolism replenishes energy currency (ATP)
  - BCSOR:001 BCSO:0868 | has part: metabolism is composed of individual chemical reactions organized into pathways
  - BCSOR:026 BCSO:0857 | metabolism is mediated by enzymatic catalysis
  - BCSOR:102 BCSO:0191 | indicated by: lactate is a biomarker indicating a shift to anaerobic glycolysis or impaired clearance
  - BCSOR:001 BCSO:0589 | has part: biotransformation of xenobiotics is the drug-handling part of metabolism
---
# BCSO:0734 Metabolism

## 1. Identity
ID BCSO:0734, label Metabolism, module M24 Biological Organization & Function, parent BCSO:0015 System process (RC-3.0 draft addition, Tier 2).
Definition: "The organized set of transformations by which a system converts acquired resources into usable energy, building blocks and waste, comprising anabolic and catabolic processes."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A system process composed of many reactions. Parent System process BCSO:0015 fits. [authoring judgment]

## 3. Scope and distinctions
Instances: glycolysis and oxidative phosphorylation, gluconeogenesis, lipid and protein synthesis and breakdown, urea cycle; at whole-body level, energy expenditure.
- Biotransformation BCSO:0589: chemical modification of administered agents; pharmacology calls this "drug metabolism", a homonym of this class's narrower part.
- Consumption BCSO:0055: use of a resource by any process; metabolism is the organized transformation.
- Reaction BCSO:0868: one transformation; metabolism is the organized set.
- Catalysis BCSO:0857: what speeds reactions; metabolism is what they accomplish.

## 4. Necessary conditions
- Acquired resources as inputs.
- Transformation into usable energy or building blocks, with waste.
- Organization (pathways under regulation). Remove organization and it is chemistry, not metabolism.

## 5. Required attributes
- `system_ref` and scale (A53), `inputs`, `outputs` (energy, building blocks, waste), `pathways`, `mode` (aerobic, anaerobic).
- `rate` (energy expenditure or oxygen consumption) with unit, `regulators`, `time` (A02).

## 6. Connections
- is_a BCSO:0015 System process.
- consumes (BCSOR:015) BCSO:0046 Resource.
- replenishes (BCSOR:017) BCSO:0324 Energy currency.
- has part (BCSOR:001) BCSO:0868 Reaction.
- mediated by (BCSOR:026) BCSO:0857 Catalysis.
- indicated by (BCSOR:102) BCSO:0191 Biomarker: lactate.
- has part (BCSOR:001) BCSO:0589 Biotransformation.

## 7. Domain profile bindings
Gene Ontology "metabolic process" (GO:0008152, to confirm) and pathway databases bind the molecular profile; LOINC codes the clinical metabolic analytes (lactate, glucose, ketones) [S4, moderate] [S5, moderate].

## 8. Physiological exemplar
Complete oxidation of one glucose yields about 30 ATP, while anaerobic glycolysis yields 2 ATP and lactate [S2, high]. In haemorrhagic shock, oxygen delivery falls below need in hypoperfused tissue, ATP production shifts toward glycolysis and lactate rises; lactate above 2 mmol/L is part of the septic shock definition and marks inadequate perfusion or impaired clearance [S1, high] [S3, high]. Resting whole-body oxygen consumption is about 250 mL/min in an adult [S1, high].

## 9. Failure and pathophysiology
Substrate or oxygen limitation (shock, hypoglycaemia), enzyme defects (inborn errors), dysregulation (diabetic ketoacidosis), and failure to clear products (lactate in liver failure) [S1, high] [S2, high]. The reasoning error is reading lactate as a pure marker of tissue hypoxia: adrenergic stimulation (including adrenaline infusion) raises lactate by aerobic glycolysis, and liver dysfunction slows clearance [S3, high] (A03).

## 10. Observables and measurement
Lactate (mmol/L), glucose (mmol/L), ketones, oxygen consumption by indirect calorimetry (mL/min), resting energy expenditure (kcal/day), respiratory quotient [S1, high].

## 11. Temporal behaviour
Glycolytic flux changes in seconds; lactate rises within minutes of hypoperfusion; lactate clearance after restored perfusion takes hours; whole-body energy balance changes body composition over weeks [S1, high] [S3, high].

## 12. Clinical reasoning use
Question: is energy production meeting demand, and is a metabolic marker reporting supply failure, increased production or failed clearance? Ignoring the class leads to chasing lactate with fluid when the cause is adrenergic or hepatic [S3, high].

## 13. Intervention and pharmacological evidence
Measuring lactate in suspected sepsis and remeasuring when raised is recommended, and lactate-guided resuscitation is suggested [Evidence: guideline] [S3, high]. Insulin and fluids correct the metabolic derangement of diabetic ketoacidosis [Evidence: guideline] [S1, moderate].

## 14. Non-biological realization
A resource processing pipeline that converts raw inputs (power, data) into usable capacity and discarded output, such as a data centre's power-to-compute chain with waste heat [authoring judgment]. Mapping kind: functional; TM0. The analogy holds for conservation (input = usable output + waste) and for efficiency trade-offs (a fast, inefficient mode versus a slow, efficient one). It breaks because metabolism also builds the machinery that runs it (anabolism), and a pipeline does not manufacture its own servers.

## 15. Mathematical representation
A stoichiometric network S·v = dx/dt with S the stoichiometric matrix, v reaction fluxes and x metabolite concentrations; at steady state S·v = 0, and energy yield is the ATP-weighted sum of fluxes. Whole-body: VO2 = Q·(C_a − C_v) (Fick).

## 16. Parameters and ranges
- ATP yield per glucose, complete oxidation | Y_ATP_ox | about 30 | ATP per glucose | [S2, high]
- ATP yield per glucose, anaerobic glycolysis | Y_ATP_glyc | 2 | ATP per glucose | [S2, high]
- resting whole-body oxygen consumption | VO2 | about 250 | mL/min | [S1, high]
- lactate threshold in the septic shock definition | L_lactate | above 2 | mmol/L | [S3, high]

## 17. Computational realization
A `Metabolism` process `{system, inputs, outputs, pathways, mode, rate, regulators}` and a lactate interpretation rule. RT04 (type and unit checker) refuses mixing mmol/L and mg/dL without conversion (A43); RT05 (semantic validator) refuses interpreting lactate as hypoperfusion without considering adrenergic and hepatic causes (A03); RT11 (monitor) tracks lactate trend rather than a single value. [authoring judgment]

## 18. Predicate roles
No predicate names Metabolism in its source basis. Energy production below demand at a critical unit violates CriticalResourcesAboveFloor in P001 Viable [S6, high]. [authoring judgment]

## 19. Executable check
`validate_metabolism(m)` refuses a lactate value without units, refuses an energy-balance claim whose inputs and outputs are not in compatible units, and refuses attributing a raised lactate to hypoxia when an adrenaline infusion or liver failure is declared and not considered.

## 20. Falsifier
If restoring oxygen delivery to a tissue with raised lactate production did not lower lactate production while no adrenergic or hepatic cause was present, the supply-limited metabolic account of that case would be wrong.

## 21. Competency questions
- Is energy production meeting demand here?
- Is a raised lactate due to supply failure, adrenergic drive or poor clearance?
- Which part of "metabolism" is meant: whole-body energy, or drug biotransformation?

## 22. Axiom bindings
- A02 State-time binding: metabolic markers are time indexed and trend-interpreted.
- A03 Observation-state separation: lactate is an observation, not tissue hypoxia itself.
- A43 Unit compatibility: metabolite concentrations are compared in compatible units.
- A53 Scale binding: cellular and whole-body metabolism are distinct claims.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; metabolism, energetics and circulatory shock chapters; edition and page to confirm.
- S2: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; energy conversion chapter; edition and page to confirm.
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.
- S5: Regenstrief Institute, LOINC, analyte entries for lactate and glucose, https://loinc.org.
- S6: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P001.

## 24. Known gaps and limitations
Homonym: pharmacology's "drug metabolism" is Biotransformation BCSO:0589; the record links it as a part, but agents should not resolve the label "metabolism" in a pharmacokinetic context to this class. The lactate threshold belongs to the Sepsis-3 definition, which S3 restates; the original definition paper is not in the register.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
