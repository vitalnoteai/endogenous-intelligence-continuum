---
id: BCSO:0777
label: Population
module: M26
parent: BCSO:0005
constraints: A37, A45, A49, A50, A54
predicates: none
links:
  - BCSOR:118 BCSO:0001 | has member: the members of a population are systems (patients, devices, deployed agents)
  - BCSOR:066 BCSO:0213 | a population is bounded by its declared inclusion characteristic, place and period
  - BCSOR:095 BCSO:0277 | member-level values are combined into population measures by a declared aggregation rule
  - BCSOR:094 BCSO:0276 | population measures hold at population scale and are not read as individual properties
---
# BCSO:0777 Population

## 1. Identity
ID BCSO:0777, label Population, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0005 Environment. Tier 1.
Definition (RC-3.0 additions): "A defined aggregate of systems that share a declared characteristic and over which frequencies, distributions and effects are computed."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An aggregate of systems defined by a membership criterion. The RC-3.0 parent Environment (an entity aggregate around a system) does not fit well: a population is the aggregate of the systems themselves, not their surroundings. A parent "Entity aggregate" would fit. Recorded in field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names the membership criterion, place, period and size. Examples: adult trauma patients in a national trauma registry over a decade; residents of a country aged 30 to 79; all deployed instances of a model version.
- Environment BCSO:0005 (parent): the surroundings of one system. Test: a population can be the object of study with no focal system.
- System BCSO:0001: a member. Test: a population has no boundary-crossing function of its own; it is a set over which measures are computed.
- Resource pool BCSO:0047: an aggregate of resources available to a process.
- Dataset BCSO:0474: records about members of a population; the dataset is an information artifact, the population is the set of systems.

## 4. Necessary conditions
- A declared membership characteristic. Without one, frequencies have no denominator.
- Members that are systems (A01 context applies to each).
- A place and period, or an explicit statement that the population is open or dynamic.

## 5. Required attributes
- `inclusion_criteria`, `exclusion_criteria`, `place`, `period`, `size` (N or person-time), `open_or_closed`, `sampling_frame_ref`, `characteristics` (age, sex, comorbidity, medication distributions), `version`.

## 6. Connections
- is_a BCSO:0005 Environment (RC-3.0 parent; fit questioned in field 24).
- has member (BCSOR:118) BCSO:0001 System: each patient or each deployed agent.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: for example adults with major trauma admitted to registry hospitals in a stated period.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: count, proportion, mean, person-time.
- valid at scale (BCSOR:094) BCSO:0276 Scale: population scale (A53).

## 7. Domain profile bindings
FHIR profile: HL7 FHIR R4 Group resource (characteristic, member, quantity) is a structural match for a defined population [S4, moderate].

## 8. Physiological exemplar
The shock index thresholds used to estimate transfusion need were derived in 21,853 patients from a German trauma registry [S2, moderate]. Applying them to an elderly population with frequent chronic beta-blocker use, where heart rate does not rise in compensation, transports a result to a population the derivation may not represent (A50). [authoring judgment]

## 9. Failure and pathophysiology
Reasoning failures: undefined denominators; applying a population average to an individual (ecological fallacy); transporting an effect estimate or a reference interval to a population with a different distribution of effect modifiers; and selection, where the studied population is not the target population [S1, high]. [authoring judgment]

## 10. Observables and measurement
Size (count or person-time), composition (distributions of characteristics), and the measures computed over it (prevalence, incidence, mean values); each requires the membership rule and period [S1, high].

## 11. Temporal behaviour
Closed populations (a cohort) fix membership at entry and shrink; open populations gain and lose members, and measures are expressed per person-time [S1, high].

## 12. Clinical reasoning use
Question: over which group was this frequency, threshold or effect measured, and does my patient belong to it? Ignoring the class lets a predictive value, a reference interval or a treatment effect be used outside the population that produced it [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Population-wide prevention, shifting the distribution of a risk factor in the whole population, can prevent more cases than targeting high-risk individuals, because many cases come from the larger number at moderate risk [Evidence: expert consensus] [S3, high].

## 14. Non-biological realization
A fleet of model instances, agents or deployments sharing a version and configuration, over which failure rates and drift are computed. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A population is a set Π = {s ∈ U : φ(s, t) for t in period T}, where φ is the membership predicate over a universe U of systems. Population measures are functionals M(Π) = agg({x_s : s ∈ Π}) with a declared aggregation rule; for open populations, person-time PT = Σ_s time_s in Π.

## 16. Parameters and ranges
- size of the trauma registry population used to derive shock index classes | N_TR | 21853 | patients | [S2, moderate]

## 17. Computational realization
A `Population` object with membership predicate, period and version. RT03 (ontology and profile resolver) resolves which population a reference interval, threshold or effect estimate belongs to; RT05 (semantic validator) flags a patient or agent outside that population when the result is applied (A50); RT04 (type and unit checker) checks denominators (count versus person-time). [authoring judgment]

## 18. Predicate roles
No predicate names Population. It supplies the target population required for P012 MappingEntitled when a mapping or estimate is transported, and the evidence scope assessed in P006 EvidenceSufficient [S5, high]. [authoring judgment]

## 19. Executable check
`validate_population(p)` refuses a population with no membership criterion or period, refuses a measure computed over it without a declared aggregation rule, and refuses applying a population measure to an individual as if it were that individual's property.

## 20. Falsifier
If results derived in one population transported to differently composed populations without loss of accuracy as a rule, declaring the population would add nothing to evaluating evidence.

## 21. Competency questions
- Over which population was this threshold, frequency or effect estimated?
- Does this patient or agent meet that population's membership criteria?
- Is the population closed or open, and is the denominator a count or person-time?

## 22. Axiom bindings
- A37 Multi-scale consistency: population measures are not projected to members without a rule.
- A45 Reference contextuality: reference intervals and baselines name their population.
- A49 Estimand declaration: a causal estimate names its target population.
- A50 Transportability burden: moving a result to another population requires declared assumptions.
- A54 Aggregation transparency: the rule aggregating members to population measures is explicit.

## 23. Source register
- S1: Rothman KJ, Greenland S and Lash TL, 2008, Modern Epidemiology, 3rd edition, Lippincott Williams and Wilkins; chapters on measures of occurrence and validity (page to confirm).
- S2: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S3: Rose G, 1985, Sick individuals and sick populations, International Journal of Epidemiology 14(1):32 to 38.
- S4: HL7 International, FHIR Release 4, Group resource, hl7.org/fhir/R4/group.html.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006, P012.

## 24. Known gaps and limitations
Release finding: the parent BCSO:0005 Environment is a poor fit; a population is an aggregate of systems, not the surroundings of a system. The upper-level label "Entity aggregate" (the parent of Environment) would fit better. Under the current parent, a reasoner would infer that every population is some system's environment. No relation links a population to the datasets drawn from it; wished relation: "sampled from / sampling frame of". Tier 2 subclasses Subpopulation BCSO:0800 and Population at risk BCSO:0790 will hang from this class.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0: coherent specification only.
