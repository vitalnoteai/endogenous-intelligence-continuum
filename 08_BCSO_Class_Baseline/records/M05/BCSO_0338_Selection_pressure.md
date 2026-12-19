---
id: BCSO:0338
label: Selection pressure
module: M05
parent: BCSO:0014
constraints: A14, A37, A45, A58
predicates: none
links:
  - BCSOR:024 BCSO:0329 | causes: differential survival of less susceptible variants is how resistance arises
  - BCSOR:002 BCSO:0777 | process of: the process occurs in a population of variants, not in a single organism
  - BCSOR:027 BCSO:0592 | moderated by: the amount and duration of exposure sets how strong the pressure is
  - BCSOR:025 BCSO:0150 | contributes to: enrichment of less susceptible variants ends in nonresponse to the same agent
  - BCSOR:099 BCSO:0415 | mitigated by: narrower spectrum, shorter courses and de-escalation reduce the pressure applied
  - BCSOR:064 BCSO:0351 | maps to: within a host, clonal evolution of a tumour under therapy is the same process at a smaller scale
---
# BCSO:0338 Selection pressure

## 1. Identity
ID BCSO:0338, label Selection pressure, module M05 Stress, Adaptation & Compensation, release parent BCSO:0014 Process, tier 2.
Release definition (RC-3.0 draft): "A process in which an intervention differentially affects variants in a population, enriching those less susceptible."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process, consistent with the parent Process BCSO:0014, occurring in a population over generations rather than in an individual. The shift in composition it produces is a population state; the heritable reduced susceptibility of the enriched variants is Intervention resistance BCSO:0329. Keeping the three apart is what lets a record say whether resistance was selected, acquired or imported. [authoring judgment]

## 3. Scope and distinctions
An instance names the population and its variants, the intervention applied, the differential effect on each variant, the generation time, and the measured change in composition. Instances: antibiotic exposure enriching resistant bacteria; antimalarial and antiviral resistance; herbicide and insecticide resistance; chemotherapy enriching resistant tumour subclones; and, with care, immune pressure selecting escape variants.
- Intervention resistance BCSO:0329: the resulting heritable reduced susceptibility. Selection pressure is the process, resistance is the property of the survivors, and one can exist without the other, since resistant variants can be present without being enriched.
- Adaptation BCSO:0064, Tolerance BCSO:0076 and Desensitization BCSO:0328: changes within one system, reversible on withdrawal. Selection changes which systems there are, and reversion depends on fitness costs rather than on washout, which is the separating test.
- Strategic adaptation BCSO:0294 (M19): an adversary changing its behaviour in response to a defence. Selection pressure requires no agency, only variation, differential effect and heredity (A58 keeps the two distinct).
- Intra-system clonal evolution BCSO:0351 (M06): the same process inside one patient's tumour or microbial population; this class is the general process, and that class is the within-host instance.
- Population BCSO:0777 and Subpopulation BCSO:0800 (M26): the bearers.
- Selection mechanism BCSO:0258 (M15): a statistical selection process generating bias in data, a different thing with an unfortunate name overlap.

## 4. Necessary conditions
- Heritable variation in susceptibility within the population: with no variation there is nothing to select.
- A differential effect of the intervention across variants, which is the pressure itself.
- Reproduction, so that the differential effect changes composition; without replication a differential kill is not selection.
- A declared population boundary and time window, since enrichment is a comparison of compositions (A45).

## 5. Required attributes
- `population_ref` with boundary, `variants[]` with susceptibility values, `intervention_ref` with exposure intensity and duration, `generation_time`, `composition_before` and `composition_after`, `fitness_cost` of the resistant variant, `migration_or_import`, `scale` (A37: within-host, ward, community), `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- causes (BCSOR:024) BCSO:0329 Intervention resistance: asserted under the evolutionary model in field 8 with the population and time window declared (A14).
- process of (BCSOR:002) BCSO:0777 Population: the process occurs in a population, which is why it cannot be read off a single organism.
- moderated by (BCSOR:027) BCSO:0592 Cumulative exposure: dose, duration and breadth of exposure set the strength of the pressure.
- contributes to (BCSOR:025) BCSO:0150 Nonresponse: the clinical endpoint of enrichment is an agent that no longer works.
- mitigated by (BCSOR:099) BCSO:0415 De-escalation: narrowing spectrum and shortening courses reduce the pressure, which is the content of stewardship.
- maps to (BCSOR:064) BCSO:0351 Intra-system clonal evolution: the within-host oncological and microbiological instance.
- Incoming: Cross-tolerance BCSO:0331 is its within-system counterpart and is explicitly not this class; Susceptibility BCSO:0779 in M26 is the property being selected on.

## 7. Domain profile bindings
A clinical profile binds the observable consequence rather than the process: antimicrobial susceptibility results carry LOINC codes and organism and resistance mechanisms carry SNOMED CT concepts, with resistance genes in dedicated reference databases [S1, moderate]. The selection process itself is not codable, which is why surveillance systems record resistance prevalence and antimicrobial consumption separately and join them in analysis.

## 8. Physiological exemplar
Antimicrobial resistance is the canonical instance. Individual-level exposure measurably raises the probability of carrying a resistant organism: a systematic review and meta-analysis of antibiotic prescribing in primary care found that resistance in the individual patient was higher after treatment, with the effect greatest in the month after exposure and detectable for up to about 12 months [S2, high]. At population level, consumption and resistance prevalence track each other across countries and over time, which is the basis of the WHO global action plan and of national stewardship programmes [S3, high]. The mechanism is ordinary selection: variants carrying a resistance determinant survive an exposure that kills the susceptible majority, and replicate into the vacated niche. In oncology the same process runs within a patient, with resistant subclones present before treatment and enriched by it [S4, moderate]. In the shock case the link is indirect but real: broad empirical antimicrobials are started early in septic shock, and the Surviving Sepsis Campaign pairs that recommendation with daily assessment for de-escalation precisely to limit the pressure applied [S5, high].

## 9. Failure and pathophysiology
The reasoning failures are characteristic. First, individualizing a population process: a clinician assesses the benefit of a broad agent for the patient in front of them and the cost falls on a population, which is a structural misalignment rather than a knowledge gap [S3, high]. Second, treating resistance as created by the agent rather than enriched by it, which hides the fact that the variant was already there and that reducing exposure changes composition only as fast as fitness costs and replacement allow [S4, moderate]. Third, ignoring scale: within-host selection, ward-level transmission and community prevalence are different processes with different time constants, and an intervention effective at one scale may do nothing at another (A37).

## 10. Observables and measurement
Composition is measured as the proportion of resistant isolates, or variant allele frequency in a tumour or viral population, before and after exposure; the pressure is measured through consumption metrics such as defined daily doses per 1000 inhabitants per day or days of therapy per 1000 patient-days [S3, high]. The quantitative selection parameter is the selection coefficient, the difference in per-generation growth rate between variants under the exposure. Limits: sampling bias (only cultured isolates are seen), detection limits for minority variants, and the long lag between exposure change and prevalence change.

## 11. Temporal behaviour
Set by generation time and selection coefficient. Bacterial generation times of tens of minutes allow measurable enrichment within days of exposure; individual-level resistance after a primary-care course is greatest in the first month and wanes over about 12 months [S2, high]. Population prevalence responds over months to years, and reversal after reduced consumption is slower than the rise and sometimes does not occur, because resistance determinants carry low fitness costs or are genetically linked to others (A36 applies through M05's adaptation family) [S3, high].

## 12. Clinical reasoning use
Question: what does this exposure do to the population of variants, and over what horizon does that cost fall? The error from ignoring the class is prolonged broad-spectrum therapy that is individually defensible and collectively harmful; the error from over-applying it is withholding or narrowing therapy in a patient with septic shock, where delay is lethal and the guideline is explicit that empirical broad cover comes first and de-escalation follows [S5, high].

## 13. Intervention and pharmacological evidence
Antimicrobial stewardship programmes reduce inappropriate prescribing and antibiotic consumption and reduce resistance and Clostridioides difficile infection, with a Cochrane review supporting the effect on prescribing and length of stay [Evidence: RCT] [S6, high]. The Surviving Sepsis Campaign recommends daily assessment for de-escalation and the use of procalcitonin with clinical judgement to shorten duration in adults with sepsis [Evidence: guideline] [S5, high]. Shorter courses are non-inferior for several common infections, which reduces exposure without reducing cure [Evidence: RCT] [S3, high]. Combination therapy to prevent resistance emergence is established in tuberculosis and HIV and is the direct therapeutic application of the class [Evidence: guideline] [S3, high].

## 14. Non-biological realization
Optimization pressure shaping a population of models, prompts or adversaries: a spam filter enriches the message templates it fails to catch, a benchmark enriches the model architectures that score on it, a defence enriches the attacks that evade it. The variants here are not organisms and the heredity is copying rather than reproduction, which is a weakening of the mapping; what transfers is the structure of differential survival plus replication. Mapping kind: analogy; TM0. [authoring judgment]

## 15. Mathematical representation
Two-variant replicator dynamics. With susceptible frequency p and resistant frequency q = 1 - p, growth rates r_S and r_R under exposure, the resistant fraction evolves as dq/dt = s * q * (1 - q), with selection coefficient s = r_R - r_S. Under exposure s is positive and q rises logistically; with exposure removed s becomes negative by the fitness cost c of the resistance determinant, so q falls at rate c, which is usually much smaller than s. The time to a given resistant fraction from a starting frequency q_0 is t = (1/s) * ln[(q(1 - q_0)) / (q_0 (1 - q))], which makes the two policy levers explicit: reduce s by using an agent the variant is not selected by, or reduce the time under exposure. Mutation supply adds a term mu * N, so a large population under sub-inhibitory exposure both generates and selects variants, which is the argument for adequate dosing as well as short duration.

## 16. Parameters and ranges
- bacterial generation time under favourable conditions | T_gen | about 20 to 60 | min | [S3, high]
- window of greatest individual-level resistance after a primary-care antibiotic course | T_window | about 1 (detectable up to about 12) | months | [S2, high]
- selection coefficient under exposure | s | positive under exposure, negative by the fitness cost after removal | per generation | [authoring judgment]
- fitness cost of a resistance determinant without exposure | c | typically small and sometimes near zero after compensatory mutation | per generation | [S3, high]
- consumption metric used to quantify applied pressure | DDD | defined daily doses per 1000 inhabitants per day | DDD/1000/day | [S3, high]

## 17. Computational realization
A `SelectionPressure` record `{population, variants with susceptibility, intervention, exposure_metric, composition_before, composition_after, s_estimate, scale, window}`. RT05 (semantic validator) refuses to attribute a change in composition to selection when no variation existed before exposure or when import and transmission were not considered; RT07 (reasoning engine) carries the population-level cost of an agent choice alongside the individual benefit so that the trade-off is visible rather than implicit; RT11 (monitor) raises a de-escalation obligation on each day of broad-spectrum therapy (A20-adjacent, through the stewardship rule). [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It belongs to the context of P007 ActionAdmissible, where the admissibility of a broad agent depends on a population-level cost the individual-level check does not see, and it bears on P012 MappingEntitled when a susceptibility result from one population is applied to another (A50 transportability, handled in M15). [authoring judgment]

## 19. Executable check
`validate_selection(record)` refuses to assert selection without pre-exposure variation data or a declared assumption about it, refuses to infer selection from a single post-exposure composition with no before value, and refuses to assert it at a scale other than the one measured (A37). It returns UNKNOWN rather than TRUE when import or transmission could explain the composition change.

## 20. Falsifier
If a population with documented variation in susceptibility was exposed for many generations and the composition did not shift towards the less susceptible variants, the intervention applies no selection pressure in that setting. If the enriched variants proved not to be heritably less susceptible on retesting, the change is not selection and must be re-classified, for example as a reversible tolerance state.

## 21. Competency questions
- Does this exposure enrich less susceptible variants, in what population, and over what horizon?
- Can the same clinical effect be achieved with less pressure, by narrowing, shortening or changing the agent?
- Was the resistance in front of us selected here, imported, or present before treatment?

## 22. Axiom bindings
- A14 Causal-claim burden: the claim that exposure caused resistance is made under a declared evolutionary model with the population and window stated, since import and transmission are rival explanations.
- A37 Multi-scale consistency: within-host, ward and community selection are not interchangeable and a claim at one scale is not projected to another.
- A45 Reference contextuality: enrichment is a comparison against a declared baseline composition in a declared population.
- A58 Adversarial distinction: selection requires no agency, and must not be described as the organism strategically adapting.

## 23. Source register
- S1: Regenstrief Institute LOINC and SNOMED International SNOMED CT, antimicrobial susceptibility observations and organism resistance concepts; versions and identifiers to confirm.
- S2: Costelloe C, Metcalfe C, Lovering A, Mant D and Hay AD, 2010, Effect of antibiotic prescribing in primary care on antimicrobial resistance in individual patients: systematic review and meta-analysis, BMJ 340:c2096.
- S3: World Health Organization, 2015, Global action plan on antimicrobial resistance, WHO; sections on consumption, resistance and stewardship; page to confirm.
- S4: Burrell RA, McGranahan N, Bartek J and Swanton C, 2013, The causes and consequences of genetic heterogeneity in cancer evolution, Nature 501(7467):338 to 345.
- S5: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S6: Davey P, Marwick CA, Scott CL et al., 2017, Interventions to improve antibiotic prescribing practices for hospital inpatients, Cochrane Database of Systematic Reviews, CD003543.

## 24. Known gaps and limitations
Release finding: the definition names "an intervention" as the selecting factor, which excludes natural selection pressures (immune pressure, nutrient limitation, competition) that are the same process without a clinician; the record keeps to the intervention reading and notes that M24 and M25 will need the broader case, or that this class should be re-worded as "a process in which a differential effect on variants enriches those less susceptible, for example under an intervention". Placing the class in M05 alongside within-system adaptation invites the exact confusion field 3 has to spend a paragraph dispelling, and a reviewer may prefer it in M26 with Population BCSO:0777 and Susceptibility BCSO:0779. The label also collides with Selection mechanism BCSO:0258 in M15, which is statistical selection; the two should be cross-referenced in any glossary. Wanted relation: an "enriches / enriched by" relation between a process and a subpopulation; BCSOR:024 causes and BCSOR:002 process of are used instead and lose the composition change.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
