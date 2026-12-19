---
id: BCSO:0796
label: Reproduction number
module: M26
parent: BCSO:0241
constraints: A12, A14, A37, A39, A54
predicates: none
links:
  - BCSOR:103 BCSO:0804 | is about: the reproduction number quantifies transmission, the spread of a condition from case to case
  - BCSOR:103 BCSO:0777 | is about: it is computed for a population, fully susceptible (basic) or as currently constituted (effective)
  - BCSOR:101 BCSO:0303 | derived from: it is a quantity of a transmission model (compartmental, renewal or network)
  - BCSOR:101 BCSO:0474 | derived from: estimated from case-count time series and the serial interval distribution
  - BCSOR:027 BCSO:0779 | the effective number is moderated by the susceptible share of the population
  - BCSOR:032 BCSO:0104 | estimates carry uncertainty from reporting delays, under-ascertainment and model choice
  - BCSOR:080 BCSO:0243 | it is a dimensionless ratio, read against the threshold of one
---
# BCSO:0796 Reproduction number

## 1. Identity
ID BCSO:0796, label Reproduction number, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0241 Quantity value. Tier 2.
Definition (RC-3.0 additions): "The average number of secondary cases produced by one case in a population, either fully susceptible (basic) or as currently constituted (effective)."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An information content entity: a quantity value of a population transmission process, defined within a model. Parent Quantity value fits; the class bundles two quantity kinds (basic R0 and effective R_t), which an instance must separate. [authoring judgment]

## 3. Scope and distinctions
An instance names the condition or agent, the population, which number (basic or effective), the time, the model or estimator, and the value with interval. Examples: measles R0 commonly quoted as 12 to 18 [S3, moderate]; early SARS-CoV-2 in Wuhan R0 about 2.2 [S4, moderate]; a worm's propagation multiplier across a network.
- Incidence BCSO:0787: new cases per population at risk per time; R is new cases per case, independent of the time scale.
- Prevalence BCSO:0778: existing cases; R says whether that number will grow.
- Population immunity BCSO:0791: the state reached when R_eff is held below one by protection; R is the quantity that defines it.
- Growth rate r: speed of growth per unit time; linked to R through the generation interval but not the same quantity.
- Cascade BCSO:0091 and Positive feedback BCSO:0036: within one system; R is between members of a population.

## 4. Necessary conditions
- A transmissible condition and a declared population.
- A model or estimator relating cases to the cases they cause; without it "secondary case" is undefined.
- A statement of which number (basic, effective) and when.

## 5. Required attributes
- `condition_ref`, `population_ref`, `kind` (basic, effective, case or instantaneous), `value`, `interval`, `time` or window (A02), `estimator` (renewal equation, next-generation matrix, growth-rate conversion), `serial_interval` or generation interval used, `data_ref`, `assumptions[]`.

## 6. Connections
- is_a BCSO:0241 Quantity value (RC-3.0 parent).
- is about (BCSOR:103) BCSO:0804 Transmission: measles spread by airborne route.
- is about (BCSOR:103) BCSO:0777 Population: a city's population in a given season.
- derived from (BCSOR:101) BCSO:0303 Dynamical model: an SIR model, R0 = β/γ, or the next-generation matrix for structured populations.
- derived from (BCSOR:101) BCSO:0474 Dataset: daily case counts and a serial interval distribution.
- moderated by (BCSOR:027) BCSO:0779 Susceptibility: R_eff = R0 × S/N in a homogeneous model.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: credible or confidence interval.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: ratio scale, dimensionless.

## 7. Domain profile bindings
Not warranted: no clinical terminology codes the reproduction number as a concept; it is a model parameter reported in epidemiological output, not an observation code.

## 8. Physiological exemplar
Measles, with R0 commonly quoted as 12 to 18, needs about 92 to 94% of the population immune to keep R_eff below one; early SARS-CoV-2 in Wuhan had an estimated R0 of 2.2 (95% CI 1.4 to 3.9) [S3, moderate] [S4, moderate]. The class has no physiological instance within one body; within-host infection models use an analogous within-host reproduction number, which this record does not cover. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning failures: quoting R0 as a fixed property of a pathogen when it depends on contact patterns and population [S1, high]; reading R_t from recent counts affected by reporting delays and testing changes; using a homogeneous-mixing threshold in a heterogeneous population, where a few individuals cause most transmission [S2, high] [S7, high]; and confusing R with the growth rate. [authoring judgment]

## 10. Observables and measurement
Not directly observable. Estimated from case incidence and the serial interval (renewal-equation methods such as Cori et al. for time-varying R) [S5, high], from contact tracing (secondary cases per index case), from the final size of an outbreak, or from the early growth rate with a generation interval distribution [S1, high].

## 11. Temporal behaviour
R0 is defined at the start of an epidemic in a susceptible population; R_t changes as susceptibles are depleted and interventions or behaviour change. Estimates of R_t lag events by the incubation and reporting delays [S5, high].

## 12. Clinical reasoning use
Question: is transmission of this condition growing or declining in this population, and what coverage or contact reduction would stop it? Ignoring the class leads to vaccination or control targets that are too low, or to declaring control when R_t is still above one [S3, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Interventions act on the components of R: vaccination reduces the susceptible fraction, isolation and contact reduction reduce contacts, treatment and masks reduce infectiousness or duration; transmission declines when their combined effect brings R_eff below one [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
Propagation multiplier of a failure, malware or content across an agent network: the mean number of further nodes a compromised or failing node affects; in scale-free networks the epidemic threshold can vanish, so patching hubs matters more than average coverage [S7, high]. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
SIR model: R0 = β / γ (transmission rate over recovery rate), equivalently R0 = c × p × D (contacts per unit time, transmission probability per contact, infectious duration) [S1, high]. Structured populations: R0 is the dominant eigenvalue of the next-generation matrix K [S2, high]. Effective: R_eff = R0 × S/N (homogeneous mixing). Renewal equation: I_t = R_t × Σ_s w_s × I_(t−s), with w the serial interval distribution [S5, high]. Herd immunity threshold HIT = 1 − 1/R0.

## 16. Parameters and ranges
- threshold separating growth from decline | R_threshold | 1 | dimensionless | [S1, high]
- basic reproduction number of measles, commonly quoted | R0_measles | about 12 to 18 | dimensionless | [S3, moderate]
- basic reproduction number of SARS-CoV-2, early Wuhan estimate | R0_SARS2_Wuhan | about 2.2 (95% CI 1.4 to 3.9) | dimensionless | [S4, moderate]
- herd immunity threshold, homogeneous mixing | HIT | 1 − 1/R0 | proportion | [S3, high]

## 17. Computational realization
A `ReproductionNumber` value object with kind, population, window, estimator and interval. RT05 (semantic validator) refuses an R value without kind and population; RT04 (type and unit checker) refuses arithmetic that treats R as a rate per time; RT08 (planner) uses R_eff and HIT to size coverage or contact-reduction targets, and reports R_t as UNKNOWN when data are too sparse rather than carrying forward an old value (A12). [authoring judgment]

## 18. Predicate roles
No predicate names Reproduction number. An R_t estimate is evidence whose freshness and scope P006 EvidenceSufficient assesses before it drives a population-level action [S6, high]. [authoring judgment]

## 19. Executable check
`validate_reproduction_number(r)` refuses a value with no stated kind (basic or effective) or population, refuses a negative value, refuses a basic number applied to a population with substantial immunity without conversion to R_eff, and refuses an R_t without an estimation window.

## 20. Falsifier
If populations with estimated R_eff persistently below one showed sustained growth in incidence after correcting for reporting artefacts, the estimation or the threshold interpretation in the record would be wrong.

## 21. Competency questions
- Is R_eff for this condition in this population above or below one now?
- What share of the population must be protected to keep it below one?
- Which component of R does a proposed intervention reduce?

## 22. Axiom bindings
- A12 Uncertainty explicitness: R_t with sparse or delayed data is reported with its interval or as UNKNOWN.
- A14 Causal-claim burden: R is defined within a transmission model whose assumptions are stated.
- A37 Multi-scale consistency: a population R is not read as each case's number of secondary cases (heterogeneity).
- A39 Model-error allowance: homogeneous-mixing models are flagged where contact heterogeneity matters.
- A54 Aggregation transparency: averaging over heterogeneous cases is stated, with dispersion where known.

## 23. Source register
- S1: Anderson RM and May RM, 1991, Infectious Diseases of Humans: Dynamics and Control, Oxford University Press (chapters on R0; page to confirm).
- S2: Diekmann O, Heesterbeek JAP and Metz JAJ, 1990, On the definition and the computation of the basic reproduction ratio R0 in models for infectious diseases in heterogeneous populations, Journal of Mathematical Biology 28(4):365 to 382.
- S3: Fine P, Eames K and Heymann DL, 2011, "Herd immunity": a rough guide, Clinical Infectious Diseases 52(7):911 to 916.
- S4: Li Q et al., 2020, Early transmission dynamics in Wuhan, China, of novel coronavirus-infected pneumonia, New England Journal of Medicine 382(13):1199 to 1207.
- S5: Cori A, Ferguson NM, Fraser C and Cauchemez S, 2013, A new framework and software to estimate time-varying reproduction numbers during epidemics, American Journal of Epidemiology 178(9):1505 to 1512.
- S6: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006.
- S7: Pastor-Satorras R and Vespignani A, 2001, Epidemic spreading in scale-free networks, Physical Review Letters 86(14):3200 to 3203.

## 24. Known gaps and limitations
Release finding: one class carries two quantity kinds (basic and effective) that are used differently; separate subclasses or a required `kind` attribute would prevent misuse. The definition's "average" hides dispersion (superspreading), which matters for control. Moderated by Susceptibility (BCSOR:027) is the nearest relation for R_eff = R0 × S/N; a wished relation is "function of" (quantity to the variables that determine it). No link from R to Population immunity BCSO:0791 is made, because the relation "defines threshold for" does not exist; Population immunity's own record can link back.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
