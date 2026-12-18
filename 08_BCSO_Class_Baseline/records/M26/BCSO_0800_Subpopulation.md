---
id: BCSO:0800
label: Subpopulation
module: M26
parent: BCSO:0777
constraints: A37, A45, A48, A50, A54
predicates: none
links:
  - BCSOR:001 BCSO:0777 | part of: a subpopulation is a proper part of a declared parent population
  - BCSOR:066 BCSO:0213 | a subpopulation is bounded by the shared attribute that defines it (age band, sex, genotype, medication)
  - BCSOR:103 BCSO:0788 | subject of: outcome disparities are stated between subpopulations
  - BCSOR:103 BCSO:0262 | subject of: stratum-specific effect estimates are about a subpopulation
  - BCSOR:094 BCSO:0276 | stratum measures hold at the subpopulation and are not read as parent-population or individual values
---
# BCSO:0800 Subpopulation

## 1. Identity
ID BCSO:0800, label Subpopulation, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0777 Population. Tier 2.
Definition (RC-3.0 additions): "A part of a population defined by a shared attribute, used for stratified analysis, targeting and equity assessment."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An aggregate of systems, itself a population, defined relative to a parent population by an additional attribute. Parent Population fits. It inherits the parent's questioned grandparent (Environment; see the Population record). [authoring judgment]

## 3. Scope and distinctions
An instance names the parent population, the defining attribute and its values, and the size. Examples: trauma patients aged 65 or older within a registry; patients on chronic beta-blockers within an ED shock cohort; deployments of one model version in one region.
- Population BCSO:0777 (parent): a subpopulation always names its parent and attribute. Test: is there a declared parent population?
- Population at risk BCSO:0790: defined by susceptibility to a named outcome, not by any attribute.
- Target population BCSO:0485: where conclusions are meant to apply; may or may not be a subpopulation of the study population.
- Effect modifier BCSO:0257: a variable whose levels define subpopulations in which effects differ; the variable is not the subpopulation.

## 4. Necessary conditions
- A declared parent population.
- A shared attribute that partitions or selects members.
- A purpose (stratified analysis, targeting, equity assessment); without one, slicing has no declared use and invites multiplicity.

## 5. Required attributes
- `parent_population_ref`, `defining_attribute` and value or range, `size`, `purpose` (stratification, targeting, equity), `prespecified` (true or false), `period`, `version`.

## 6. Connections
- is_a BCSO:0777 Population (RC-3.0 parent).
- part of (BCSOR:001) BCSO:0777 Population: the over-65 group is part of all registry trauma patients.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: age 65 years or older at admission.
- subject of (BCSOR:103) BCSO:0788 Outcome disparity: higher mortality at the same injury severity in older patients.
- subject of (BCSOR:103) BCSO:0262 Causal effect estimate: a treatment effect estimated within the older stratum.
- valid at scale (BCSOR:094) BCSO:0276 Scale: subpopulation scale.

## 7. Domain profile bindings
FHIR profile: an HL7 FHIR R4 Group resource with characteristics narrower than its parent Group represents a subpopulation structurally [S5, moderate].

## 8. Physiological exemplar
Older trauma patients, and patients on chronic beta-blockers, form subpopulations in which the heart-rate rise of baroreflex compensation is blunted, so shock index and tachycardia underestimate blood loss; thresholds derived in the whole trauma population need checking in these strata before use [authoring judgment]. The shock index derivation population of 21,853 TraumaRegister DGU patients [S3, moderate] is the parent here (see Population record).

## 9. Failure and pathophysiology
Reasoning failures: post hoc subgroup claims from many unplanned comparisons (multiplicity) [S4, high]; Simpson's paradox, where a pooled association reverses within strata [S1, high]; ignoring a subpopulation's different baseline risk when applying a relative effect; and defining subpopulations by attributes that proxy for unmeasured causes without saying so. [authoring judgment]

## 10. Observables and measurement
Stratum-specific measures (prevalence, incidence, effect estimates with intervals), tests for interaction between stratum and effect, and subgroup credibility criteria (prespecified, few, consistent across studies, biologically plausible) [S4, high].

## 11. Temporal behaviour
Membership may be fixed (sex, genotype) or change with time (age band, medication use), so a member can move between subpopulations; analyses state the time at which the attribute is measured [S1, high].

## 12. Clinical reasoning use
Question: does the evidence or threshold differ in the subgroup this patient belongs to? Ignoring the class applies an average effect or threshold to a stratum where it fails; overusing it chases spurious subgroup effects [S4, high]. Rose's high-risk strategy targets a subpopulation; the population strategy targets the whole [S2, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Credible subgroup effects are rare; most claimed subgroup effects in trials fail credibility criteria and should not drive individual treatment without corroboration [Evidence: expert consensus] [S4, high].

## 14. Non-biological realization
User segment, deployment region or model-version cohort over which failure rates or accuracy are stratified, for example a classifier's accuracy reported separately for each language. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Given population Π and attribute a with value set V, subpopulation Π_v = {s ∈ Π : a(s) = v}; the strata {Π_v} partition Π when a is total. Stratum measure M(Π_v); pooled M(Π) = Σ_v w_v M(Π_v) only under a declared weighting (A54). Interaction: effect θ_v differs across v.

## 16. Parameters and ranges
- stratum weight in a pooled measure | w_v | N_v / N, members of stratum over members of parent (or declared standard weights) | proportion | [S1, high]

## 17. Computational realization
A `Subpopulation` object with parent reference, attribute predicate and prespecification flag. RT03 (ontology and profile resolver) returns stratum-specific thresholds and estimates where they exist; RT05 (semantic validator) flags use of a post hoc subgroup estimate as decision evidence; RT04 (type and unit checker) checks that pooling uses declared weights. [authoring judgment]

## 18. Predicate roles
No predicate names Subpopulation. Moving an estimate from a parent population to a subpopulation, or the reverse, is a transport assessed by P012 MappingEntitled where it is a cross-domain use, and by P006 EvidenceSufficient for scope [S6, high]. [authoring judgment]

## 19. Executable check
`validate_subpopulation(x)` refuses one with no parent population or defining attribute, refuses a member whose attribute value falls outside the definition, and refuses a pooled measure over strata with no declared weighting.

## 20. Falsifier
If stratifying by declared attributes never changed estimates, thresholds or targeting decisions in any domain, the class would add no reasoning value beyond Population.

## 21. Competency questions
- Which subpopulations does this patient or agent belong to, and was a stratum-specific estimate prespecified?
- Does the effect differ across strata beyond chance?
- Which outcome disparities between subpopulations are present?

## 22. Axiom bindings
- A37 Multi-scale consistency: stratum and parent measures are not interchanged without a rule.
- A45 Reference contextuality: thresholds name the subpopulation they were derived in.
- A48 Causal role contextuality: the defining attribute is an effect modifier only relative to a stated causal question.
- A50 Transportability burden: moving an estimate between strata declares assumptions.
- A54 Aggregation transparency: pooling across strata states its weights.

## 23. Source register
- S1: Rothman KJ, Greenland S and Lash TL, 2008, Modern Epidemiology, 3rd edition, Lippincott Williams and Wilkins (stratified analysis and effect modification; page to confirm).
- S2: Rose G, 1985, Sick individuals and sick populations, International Journal of Epidemiology 14(1):32 to 38.
- S3: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S4: Sun X, Briel M, Walter SD and Guyatt GH, 2010, Is a subgroup effect believable? Updating criteria to evaluate the credibility of subgroup analyses, BMJ 340:c117.
- S5: HL7 International, FHIR Release 4, Group resource, hl7.org/fhir/R4/group.html.
- S6: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006, P012.

## 24. Known gaps and limitations
Release finding: no relation links a subpopulation to the attribute or variable that defines it (has boundary condition is used for the membership criterion); a wished relation is "stratified by / defines stratum" (population to causal variable, for example Effect modifier BCSO:0257). Part of (BCSOR:001) duplicates the is_a parent in a different sense (mereological part versus subclass); both are true and kept. The class inherits the poor fit of Population's parent Environment. S3 supports the parent population size only; the blunted heart-rate claim for beta-blocked and older patients is authoring judgment here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
